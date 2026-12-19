import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import type { Frame, Page } from "playwright";
import { TARGET_URL } from "./constants.js";
import { redactText, safeErrorMessage, safeUrl } from "./redact.js";
import type {
  ActionControl,
  DependencyRelationship,
  DependencySignal,
  FieldInventory,
  FieldKind,
  FieldOption,
  FormInventory,
  InspectionStatus,
  InventoryField,
  InventorySummary,
  ManualMappingItem,
  NavigationOutcome,
} from "./types.js";

interface RawOption {
  value: string;
  label: string;
  optionId: string | null;
}

interface RawSignal {
  event: "onchange" | "onclick" | "oninput" | "data-attribute" | "script-change";
  referencedIds: string[];
  referencedNames: string[];
  attributeName: string | null;
  handlerWasTruncated: boolean;
}

interface RawControl {
  tag: string;
  inputType: string | null;
  id: string | null;
  name: string | null;
  label: string | null;
  labelSource: string | null;
  contextLabel: string | null;
  requiredSignals: string[];
  disabled: boolean;
  readOnly: boolean;
  multiple: boolean;
  /** Value attribute of a radio or checkbox. Never the live value of a text control. */
  choiceAttribute: string | null;
  options: RawOption[];
  optionsTotal: number;
  domOrder: number;
  dependencySignals: RawSignal[];
  buttonText: string | null;
}

interface RawForm {
  outsideForm: boolean;
  id: string | null;
  name: string | null;
  method: string | null;
  actionPath: string | null;
  controls: RawControl[];
  hiddenInputCount: number;
  hiddenFromViewCount: number;
}

interface RawFrameInventory {
  framePath: string;
  forms: RawForm[];
}

/**
 * Load the plain page script. Playwright serializes function source into the page,
 * so this must not pass through the TypeScript loader's function rewriting.
 */
function loadCollector(): () => RawForm[] {
  const source = readFileSync(fileURLToPath(new URL("./collect-frame.js", import.meta.url)), "utf8");
  const collector = new Function(`${source}\nreturn collectFrameInventory;`)() as () => RawForm[];
  if (typeof collector !== "function" || collector.toString().includes("__name")) {
    throw new Error("The page collector was rewritten and cannot run inside Chromium.");
  }
  return collector;
}

const collectFrameInventory = loadCollector();

function kindFor(control: RawControl): FieldKind | "action" | "hidden-skip" {
  if (control.tag === "button") {
    return "action";
  }
  const type = control.inputType ?? "";
  if (type === "hidden") {
    return "hidden-skip";
  }
  if (type === "submit" || type === "button" || type === "reset" || type === "image") {
    return "action";
  }
  if (type === "textarea" || control.tag === "textarea") {
    return "textarea";
  }
  if (type === "select" || control.tag === "select") {
    return "select";
  }
  if (type === "radio") {
    return "radio";
  }
  if (type === "checkbox") {
    return "checkbox";
  }
  if (type === "file") {
    return "file";
  }
  if (
    type === "text" ||
    type === "email" ||
    type === "number" ||
    type === "password" ||
    type === "search" ||
    type === "tel" ||
    type === "url" ||
    type === "date" ||
    type === "datetime-local" ||
    type === "time" ||
    type === "month" ||
    type === "week" ||
    type === "color" ||
    type === "range"
  ) {
    return "text";
  }
  return "other";
}

function sanitizeOption(option: RawOption): FieldOption {
  return {
    value: redactText(option.value),
    label: redactText(option.label),
    optionId: option.optionId,
  };
}

function sanitizeSignals(signals: RawSignal[]): DependencySignal[] {
  return signals.map((signal) => ({
    event: signal.event,
    referencedIds: signal.referencedIds.map((id) => redactText(id)).filter((id) => id.length > 0),
    referencedNames: signal.referencedNames.map((name) => redactText(name)).filter((name) => name.length > 0),
    attributeName: signal.attributeName,
    handlerWasTruncated: signal.handlerWasTruncated,
  }));
}

function stableSelectors(id: string | null, name: string | null): string[] {
  const selectors: string[] = [];
  if (id) {
    selectors.push(`#${cssEscape(id)}`);
  }
  if (name) {
    selectors.push(`[name="${escapeAttribute(name)}"]`);
  }
  return selectors;
}

function cssEscape(value: string): string {
  if (typeof CSS !== "undefined" && typeof CSS.escape === "function") {
    return CSS.escape(value);
  }
  return value.replace(/[^a-zA-Z0-9_-]/g, "\\$&");
}

function escapeAttribute(value: string): string {
  return value.replace(/\\/g, "\\\\").replace(/"/g, '\\"');
}

function fieldKey(field: { id: string | null; name: string | null; kind: FieldKind; domOrder: number }): string {
  if (field.id) {
    return `#${field.id}`;
  }
  if (field.name) {
    return `${field.kind}[name=${field.name}]`;
  }
  return `${field.kind}@${field.domOrder}`;
}

function toField(control: RawControl, kind: FieldKind, options: FieldOption[]): InventoryField {
  const id = control.id;
  const name = control.name;
  return {
    kind,
    inputType: control.inputType,
    id,
    name,
    label: control.label ? redactText(control.label) : null,
    labelSource: control.labelSource,
    contextLabel: control.contextLabel ? redactText(control.contextLabel) : null,
    required: control.requiredSignals.length > 0,
    requiredSignals: control.requiredSignals,
    disabled: control.disabled,
    readOnly: control.readOnly,
    multiple: control.multiple,
    options,
    optionsTotal: kind === "select" ? control.optionsTotal : options.length,
    optionsTruncated: kind === "select" && control.optionsTotal > control.options.length,
    dependencySignals: sanitizeSignals(control.dependencySignals),
    stableSelectors: stableSelectors(id, name),
    needsManualMapping: false,
    manualMappingReasons: [],
    domOrder: control.domOrder,
  };
}

function groupByName(controls: RawControl[], kind: "radio" | "checkbox"): InventoryField[] {
  const groups = new Map<string, RawControl[]>();
  for (const control of controls) {
    const key = control.name ?? `__missing_name__${control.id ?? control.domOrder}`;
    const existing = groups.get(key) ?? [];
    existing.push(control);
    groups.set(key, existing);
  }
  return [...groups.values()].map((group) => {
    const first = group[0];
    if (!first) {
      throw new Error("Encountered an empty control group.");
    }
    const options = group.map((control) => ({
      value: redactText(control.choiceAttribute ?? ""),
      label: redactText(control.label ?? control.contextLabel ?? ""),
      optionId: control.id,
    }));
    const contexts = [
      ...new Set(group.map((control) => control.contextLabel).filter((value): value is string => Boolean(value))),
    ];
    const everyChoiceHasOwnLabel = group.every((control) => Boolean(control.label));
    let groupLabel: string | null = null;
    let groupLabelSource: string | null = null;
    if (contexts.length === 1 && everyChoiceHasOwnLabel) {
      groupLabel = contexts[0] ?? null;
      groupLabelSource = "shared-context";
    } else if (kind === "checkbox" && group.length === 1) {
      groupLabel = first.label ?? first.contextLabel;
      groupLabelSource = first.label ? first.labelSource : first.contextLabel ? "table-cell" : null;
    }
    const signals = group.flatMap((control) => control.requiredSignals);
    const dependencySignals = group.flatMap((control) => control.dependencySignals);
    const field = toField(
      {
        ...first,
        label: groupLabel,
        labelSource: groupLabelSource,
        contextLabel: null,
        requiredSignals: [...new Set(signals)],
        dependencySignals,
        options: [],
        optionsTotal: options.length,
      },
      kind,
      options,
    );
    if (!first.name) {
      field.manualMappingReasons.push("Control has no name attribute, so the group cannot be identified stably.");
    }
    if (kind === "radio" && !groupLabel) {
      field.manualMappingReasons.push(
        "No shared group label was detected. Each choice label is recorded, and the group still needs a confirmed mapping.",
      );
    }
    if (group.some((control) => control.choiceAttribute === null)) {
      field.manualMappingReasons.push("One or more choices have no value attribute.");
    }
    return field;
  });
}

function buildFields(controls: RawControl[]): { fields: InventoryField[]; actionControls: ActionControl[] } {
  const fields: InventoryField[] = [];
  const actionControls: ActionControl[] = [];
  const radios: RawControl[] = [];
  const checkboxes: RawControl[] = [];

  for (const control of controls) {
    const kind = kindFor(control);
    if (kind === "action") {
      actionControls.push({
        tag: control.tag,
        type: control.inputType ?? "submit",
        id: control.id,
        name: control.name,
        text: redactText(control.buttonText ?? "").slice(0, 80),
      });
      continue;
    }
    if (kind === "hidden-skip") {
      continue;
    }
    if (kind === "radio") {
      radios.push(control);
      continue;
    }
    if (kind === "checkbox") {
      checkboxes.push(control);
      continue;
    }
    const options = kind === "select" ? control.options.map(sanitizeOption) : [];
    fields.push(toField(control, kind, options));
  }

  fields.push(...groupByName(radios, "radio"));
  fields.push(...groupByName(checkboxes, "checkbox"));
  fields.sort((left, right) => left.domOrder - right.domOrder);
  return { fields, actionControls };
}

function annotateFields(fields: InventoryField[]): void {
  const idCounts = new Map<string, number>();
  const nameCounts = new Map<string, number>();
  const labelCounts = new Map<string, number>();
  for (const field of fields) {
    if (field.id) {
      idCounts.set(field.id, (idCounts.get(field.id) ?? 0) + 1);
    }
    if (field.name && field.kind !== "radio" && field.kind !== "checkbox") {
      nameCounts.set(field.name, (nameCounts.get(field.name) ?? 0) + 1);
    }
    if (field.label) {
      labelCounts.set(field.label, (labelCounts.get(field.label) ?? 0) + 1);
    }
  }

  for (const field of fields) {
    const reasons = new Set(field.manualMappingReasons);
    if (!field.id && !field.name) {
      reasons.add("No id or name attribute was found.");
    }
    if (field.id && (idCounts.get(field.id) ?? 0) > 1) {
      reasons.add("The id is duplicated on another inventoried field.");
    }
    if (!field.id && field.name && (nameCounts.get(field.name) ?? 0) > 1) {
      reasons.add("The name is duplicated and there is no id.");
    }
    if (!field.label) {
      reasons.add("No label, accessible name, table header, or placeholder was found.");
    } else if (!field.id && !field.name && (labelCounts.get(field.label) ?? 0) > 1) {
      reasons.add("The label is shared by another field and there is no unique attribute.");
    }
    if (field.kind === "select" && field.optionsTotal === 0) {
      reasons.add("The dropdown has no options in the DOM that was inspected.");
    }
    if (
      field.kind === "select" &&
      field.options.length > 0 &&
      field.options.every((option) => option.value.trim() === "")
    ) {
      reasons.add("The dropdown has no selectable option yet. Its choices were not in the DOM at inspection time.");
    }
    if (field.kind === "select" && field.dependencySignals.length > 0 && field.optionsTotal <= 1) {
      reasons.add("The dropdown looks dependent and its options were not populated at inspection time.");
    }
    if (field.inputType === "password") {
      reasons.add("Password fields are never filled by this tool.");
    }
    field.manualMappingReasons = [...reasons];
    field.needsManualMapping = field.manualMappingReasons.length > 0;
  }
}

function relationshipsFor(forms: FormInventory[]): DependencyRelationship[] {
  const knownIds = new Set<string>();
  const knownNames = new Set<string>();
  for (const form of forms) {
    for (const field of form.fields) {
      if (field.id) {
        knownIds.add(field.id);
      }
      if (field.name) {
        knownNames.add(field.name);
      }
    }
  }

  const relationships: DependencyRelationship[] = [];
  for (const form of forms) {
    for (const field of form.fields) {
      for (const signal of field.dependencySignals) {
        const targetIds = signal.referencedIds.filter((id) => knownIds.has(id) && id !== field.id);
        const targetNames = signal.referencedNames.filter((name) => knownNames.has(name) && name !== field.name);
        const missingIds = signal.referencedIds.filter((id) => !knownIds.has(id));
        if (targetIds.length === 0 && targetNames.length === 0 && signal.event !== "data-attribute") {
          if (signal.referencedIds.length === 0 && signal.referencedNames.length === 0) {
            relationships.push({
              sourceKey: fieldKey(field),
              sourceLabel: field.label,
              event: signal.event,
              targetKeys: [],
              evidence: "inline-handler",
              note: "An inline handler is present, but it does not name another inventoried control.",
            });
          }
          continue;
        }
        relationships.push({
          sourceKey: fieldKey(field),
          sourceLabel: field.label,
          event: signal.event,
          targetKeys: [...targetIds.map((id) => `#${id}`), ...targetNames.map((name) => `[name=${name}]`)],
          evidence:
            signal.event === "data-attribute"
              ? "data-attribute"
              : signal.event === "script-change"
                ? "script-change"
                : "inline-handler",
          note:
            missingIds.length > 0
              ? "The handler also references an id that was not found among inventoried controls."
              : null,
        });
      }
    }
  }
  return relationships;
}

function summarize(forms: FormInventory[], relationships: DependencyRelationship[]): InventorySummary {
  const fields = forms.flatMap((form) => form.fields);
  return {
    formCount: forms.length,
    textInputs: fields.filter((field) => field.kind === "text").length,
    textareas: fields.filter((field) => field.kind === "textarea").length,
    selects: fields.filter((field) => field.kind === "select").length,
    radioGroups: fields.filter((field) => field.kind === "radio").length,
    checkboxes: fields.filter((field) => field.kind === "checkbox").length,
    otherFields: fields.filter((field) => field.kind === "file" || field.kind === "other").length,
    requiredFields: fields.filter((field) => field.required).length,
    fieldsNeedingManualMapping: fields.filter((field) => field.needsManualMapping).length,
    dependencyRelationships: relationships.length,
    hiddenInputsOmitted: forms.reduce((total, form) => total + form.hiddenInputCount, 0),
  };
}

function manualMapping(forms: FormInventory[]): ManualMappingItem[] {
  return forms.flatMap((form) =>
    form.fields
      .filter((field) => field.needsManualMapping)
      .map((field) => ({
        formIndex: form.formIndex,
        kind: field.kind,
        id: field.id,
        name: field.name,
        label: field.label,
        reasons: field.manualMappingReasons,
      })),
  );
}

async function readFrame(frame: Frame): Promise<RawFrameInventory> {
  const forms = await frame.evaluate(collectFrameInventory);
  return { framePath: safeUrl(frame.url()), forms };
}

export async function inspectReviewForm(page: Page, navigation: NavigationOutcome): Promise<FieldInventory> {
  const failures: string[] = [];
  const notes = [
    "Pre-filled text, selected options, and checked states were not collected.",
    "Hidden input values were not collected.",
    "No field was filled and the form was not submitted.",
  ];
  const rawFrames: RawFrameInventory[] = [];

  for (const frame of page.frames()) {
    if (frame.isDetached()) {
      continue;
    }
    const frameUrl = frame.url();
    if (frame !== page.mainFrame() && (!frameUrl || frameUrl === "about:blank")) {
      continue;
    }
    let include = frame === page.mainFrame();
    try {
      include = include || new URL(frameUrl).hostname.endsWith("metric.comviva.com");
    } catch {
      include = false;
    }
    if (!include) {
      continue;
    }
    try {
      rawFrames.push(await readFrame(frame));
    } catch (error) {
      failures.push(`Could not inspect a frame at ${safeUrl(frameUrl)}: ${safeErrorMessage(error)}`);
    }
  }

  const forms: FormInventory[] = [];
  for (const rawFrame of rawFrames) {
    rawFrame.forms.forEach((rawForm, formIndex) => {
      const built = buildFields(rawForm.controls);
      annotateFields(built.fields);
      forms.push({
        framePath: rawFrame.framePath,
        formIndex,
        outsideForm: rawForm.outsideForm,
        id: rawForm.id,
        name: rawForm.name,
        method: rawForm.method,
        actionPath: rawForm.actionPath,
        fields: built.fields,
        actionControls: built.actionControls,
        hiddenInputCount: rawForm.hiddenInputCount,
        hiddenFromViewCount: rawForm.hiddenFromViewCount,
      });
    });
  }

  const dependencyRelationships = relationshipsFor(forms);
  const fieldCount = forms.reduce((total, form) => total + form.fields.length, 0);
  let status: InspectionStatus = "success";
  if (fieldCount === 0) {
    status = "form-not-found";
    failures.push("The page loaded, but no visible data-entry controls were inventoried.");
  }

  return {
    phase: 1,
    valuesEntered: false,
    submitted: false,
    inspectedAt: new Date().toISOString(),
    targetUrl: TARGET_URL,
    finalUrl: navigation.finalUrl,
    pageTitle: navigation.pageTitle,
    status,
    notes,
    failures,
    summary: summarize(forms, dependencyRelationships),
    forms,
    dependencyRelationships,
    manualMapping: manualMapping(forms),
  };
}

export function inventoryFromNavigationFailure(navigation: NavigationOutcome): FieldInventory {
  const status: InspectionStatus =
    navigation.status === "ready" ? "inspection-failed" : navigation.status;
  return {
    phase: 1,
    valuesEntered: false,
    submitted: false,
    inspectedAt: new Date().toISOString(),
    targetUrl: TARGET_URL,
    finalUrl: navigation.finalUrl,
    pageTitle: navigation.pageTitle,
    status,
    notes: [
      "No form values were entered.",
      "The form was not submitted.",
      "Field names were not guessed.",
    ],
    failures: [navigation.message, navigation.pageHint ? `Visible heading: ${navigation.pageHint}` : ""].filter(
      (line) => line.length > 0,
    ),
    summary: emptySummary(),
    forms: [],
    dependencyRelationships: [],
    manualMapping: [],
  };
}

function emptySummary(): InventorySummary {
  return {
    formCount: 0,
    textInputs: 0,
    textareas: 0,
    selects: 0,
    radioGroups: 0,
    checkboxes: 0,
    otherFields: 0,
    requiredFields: 0,
    fieldsNeedingManualMapping: 0,
    dependencyRelationships: 0,
    hiddenInputsOmitted: 0,
  };
}

export function assertInventoryMatchesLocatorCount(inventory: FieldInventory, locatorCount: number): void {
  const inventoried =
    inventory.summary.textInputs +
    inventory.summary.textareas +
    inventory.summary.selects +
    inventory.summary.radioGroups +
    inventory.summary.checkboxes +
    inventory.summary.otherFields;
  if (locatorCount === 0 && inventoried === 0) {
    throw new Error("Locator check found no data controls and the inventory is empty.");
  }
  if (inventoried === 0 && locatorCount > 0) {
    throw new Error(
      `Locator check found ${locatorCount} controls, but the inventory did not record any data fields.`,
    );
  }
}
