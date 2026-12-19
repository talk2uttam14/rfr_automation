import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import type { Page } from "playwright";
import type { FormDataConfig, SelectRequest } from "./form-config.js";

export interface SelectOption {
  value: string;
  label: string;
}

export interface SelectSnapshot {
  ok: boolean;
  reason: string | null;
  options: SelectOption[];
  selectedValue: string;
  selectedLabel: string;
}

export interface AppliedSelect {
  id: string;
  label: string;
  requested: string;
  value: string;
  optionLabel: string;
}

export interface FillFailure {
  field: string;
  message: string;
  candidates: string[];
}

interface PageFns {
  readSelectOptions: (selectId: string) => SelectSnapshot;
  applySelectValue: (request: { selectId: string; value: string }) => {
    ok: boolean;
    reason: string | null;
    selectedValue?: string;
    selectedLabel?: string;
  };
  readOutcome: () => { title: string; alertText: string; pageText: string };
  ensureReviewDate: () => { ok: boolean; value: string; set: boolean };
}

const OPTION_WAIT_MS = 25_000;

export function loadPageFns(): PageFns {
  const source = readFileSync(fileURLToPath(new URL("./page-actions.js", import.meta.url)), "utf8");
  const readSelectOptions = new Function(`${source}\nreturn readSelectOptions;`)() as PageFns["readSelectOptions"];
  const applySelectValue = new Function(`${source}\nreturn applySelectValue;`)() as PageFns["applySelectValue"];
  const readOutcome = new Function(`${source}\nreturn readOutcome;`)() as PageFns["readOutcome"];
  const ensureReviewDate = new Function(`${source}\nreturn ensureReviewDate;`)() as PageFns["ensureReviewDate"];
  if ([readSelectOptions, applySelectValue, readOutcome, ensureReviewDate].some((fn) => fn.toString().includes("__name"))) {
    throw new Error("Page actions were rewritten and cannot run inside Chromium.");
  }
  return { readSelectOptions, applySelectValue, readOutcome, ensureReviewDate };
}

export function normalizeKey(value: string): string {
  return value.toLowerCase().replace(/[^a-z0-9]+/g, "");
}

export function matchOption(
  options: SelectOption[],
  query: string,
): { option: SelectOption } | { option: null; candidates: string[] } {
  const trimmed = query.trim();
  const folded = trimmed.toLowerCase();
  const normalized = normalizeKey(trimmed);
  const usable = options.filter((option) => option.value.trim() !== "");
  const exact = usable.filter(
    (option) => option.value === trimmed || option.label === trimmed || option.value.toLowerCase() === folded || option.label.toLowerCase() === folded,
  );
  if (exact.length === 1 && exact[0]) {
    return { option: exact[0] };
  }
  const normalizedHits = usable.filter(
    (option) => normalizeKey(option.value) === normalized || normalizeKey(option.label) === normalized,
  );
  if (normalizedHits.length === 1 && normalizedHits[0]) {
    return { option: normalizedHits[0] };
  }
  const prefixHits = usable.filter(
    (option) =>
      option.label.toLowerCase().startsWith(folded) ||
      option.value.toLowerCase().startsWith(folded) ||
      normalizeKey(option.label).startsWith(normalized),
  );
  if (prefixHits.length === 1 && prefixHits[0]) {
    return { option: prefixHits[0] };
  }
  const pool = exact.length > 1 ? exact : normalizedHits.length > 1 ? normalizedHits : prefixHits;
  return { option: null, candidates: uniqueLabels(pool.length > 0 ? pool : nearby(usable, normalized)).slice(0, 8) };
}

export function latestNumericOption(options: SelectOption[]): SelectOption | null {
  const ranked = options.flatMap((option) => {
    const source = option.value.trim() || option.label.trim();
    const match = source.match(/^(?:RFR-)?(\d+)$/i);
    if (!match?.[1]) {
      return [];
    }
    return [{ option, number: Number(match[1]) }];
  });
  if (ranked.length === 0) {
    return null;
  }
  const highest = Math.max(...ranked.map((entry) => entry.number));
  const winners = ranked.filter((entry) => entry.number === highest);
  return winners.length === 1 && winners[0] ? winners[0].option : null;
}

export async function fillConfiguredForm(
  page: Page,
  config: FormDataConfig,
): Promise<{ applied: AppliedSelect[]; failures: FillFailure[]; notices: string[] }> {
  const fns = loadPageFns();
  const applied: AppliedSelect[] = [];
  const failures: FillFailure[] = [];
  const notices: string[] = [];
  const reloadNotes = new Map<string, string>();

  for (const request of config.selects) {
    const snapshot = await readSnapshot(page, fns, request.id);
    if (!snapshot.ok) {
      failures.push({ field: request.label, message: `${request.id} is not a select element.`, candidates: [] });
      continue;
    }
    const chosen =
      request.strategy === "latest-numeric"
        ? chooseLatest(snapshot.options)
        : matchFromQuery(snapshot.options, request);
    if (!chosen.option) {
      const reloadNote = reloadNotes.get(request.id);
      failures.push({
        field: request.label,
        message: `${reloadNote ? `${reloadNote} ` : ""}${
          request.strategy === "latest-numeric"
            ? "The RFR list has no numeric option, so the latest value was not chosen."
            : `No unique option matched "${request.query ?? ""}".`
        }`,
        candidates: chosen.candidates,
      });
      continue;
    }

    const dependents = config.selects.filter((candidate) => candidate.dependsOn?.includes(request.id));
    const baselines = new Map<string, string>();
    for (const dependent of dependents) {
      baselines.set(dependent.id, await signature(page, fns, dependent.id));
    }
    const result = await page.evaluate(fns.applySelectValue, { selectId: request.id, value: chosen.option.value });
    if (!result.ok || result.selectedValue !== chosen.option.value) {
      failures.push({
        field: request.label,
        message: `The option "${chosen.option.label}" was not selected.`,
        candidates: [],
      });
      continue;
    }
    applied.push({
      id: request.id,
      label: request.label,
      requested: request.query ?? "latest numeric option",
      value: result.selectedValue ?? chosen.option.value,
      optionLabel: result.selectedLabel || chosen.option.label,
    });
    if (request.id === "Delivery_Against") {
      const popup = await acknowledgeCriteriaPopup(page);
      if (!popup.ok) {
        failures.push({ field: request.label, message: popup.message, candidates: [] });
      } else {
        notices.push(`Delivery Against popup dismissed with OK. ${popup.message}`);
      }
    }

    for (const dependent of dependents) {
      const baseline = baselines.get(dependent.id) ?? "";
      const requiresChange = dependent.dependsOn?.at(-1) === request.id;
      const reload = await waitForReload(
        page,
        fns,
        dependent.id,
        baseline,
        requiresChange ? OPTION_WAIT_MS : 8_000,
        !requiresChange,
      );
      if (requiresChange && reload !== "changed") {
        reloadNotes.set(
          dependent.id,
          `Options for ${dependent.id} did not reload after ${request.label}.`,
        );
      }
    }
  }

  for (const field of [...config.texts, ...config.textareas]) {
    const locator = page.locator(`#${cssEscape(field.id)}`);
    if ((await locator.count()) !== 1) {
      failures.push({ field: field.label, message: `Could not find a single #${field.id} control.`, candidates: [] });
      continue;
    }
    await locator.fill(field.value);
  }

  for (const name of config.radioNames) {
    const locator = page.locator(`input[type="radio"][name="${escapeAttr(name)}"][value="${escapeAttr(config.radioValue)}"]`);
    if ((await locator.count()) !== 1) {
      failures.push({
        field: name,
        message: `No single radio named ${name} has value ${config.radioValue}.`,
        candidates: [],
      });
      continue;
    }
    await locator.check();
  }

  for (const box of config.checkboxes) {
    const locator = page.locator(`input[type="checkbox"][name="${escapeAttr(box.name)}"]`);
    if ((await locator.count()) !== 1) {
      failures.push({ field: box.label, message: `Could not find a single checkbox named ${box.name}.`, candidates: [] });
      continue;
    }
    if (box.checked) {
      await locator.check();
    } else {
      await locator.uncheck();
    }
  }

  const reviewDate = await page.evaluate(fns.ensureReviewDate);
  if (!reviewDate.ok || !reviewDate.value) {
    failures.push({
      field: "Review Date:",
      message: "The review date was blank and could not be set. The form rejects a blank review date.",
      candidates: [],
    });
  } else if (reviewDate.set) {
    notices.push(`Review Date was blank, so it was set to ${reviewDate.value} using the page date format.`);
  }

  return { applied, failures, notices };
}

async function acknowledgeCriteriaPopup(page: Page): Promise<{ ok: boolean; message: string }> {
  const alert = page.locator(".swal-overlay--show-modal, .sweet-alert").first();
  const confirm = page.locator(".swal-overlay--show-modal button.swal-button--confirm, .sweet-alert button.confirm").first();
  try {
    await confirm.waitFor({ state: "visible", timeout: 8_000 });
  } catch {
    return { ok: false, message: "The Delivery Against criteria popup did not appear." };
  }
  const message = (await alert.innerText({ timeout: 2_000 }).catch(() => "")).replace(/\s+/g, " ").trim();
  await confirm.click();
  await alert.waitFor({ state: "hidden", timeout: 5_000 }).catch(() => undefined);
  return { ok: true, message };
}

function matchFromQuery(
  options: SelectOption[],
  request: SelectRequest,
): { option: SelectOption | null; candidates: string[] } {
  if (!request.query) {
    return { option: null, candidates: [] };
  }
  const matched = matchOption(options, request.query);
  if ("candidates" in matched) {
    return matched;
  }
  return { option: matched.option, candidates: [] };
}

async function readSnapshot(page: Page, fns: PageFns, selectId: string): Promise<SelectSnapshot> {
  return page.evaluate(fns.readSelectOptions, selectId);
}

async function signature(page: Page, fns: PageFns, selectId: string): Promise<string> {
  const snapshot = await readSnapshot(page, fns, selectId);
  return optionSignature(snapshot.options);
}

async function waitForReload(
  page: Page,
  fns: PageFns,
  selectId: string,
  previous: string,
  timeoutMs: number,
  allowUnchanged: boolean,
): Promise<"changed" | "unchanged" | "timeout"> {
  const started = Date.now();
  let last = previous;
  let stableReads = 0;
  while (Date.now() - started < timeoutMs) {
    await page.waitForTimeout(400);
    const next = await signature(page, fns, selectId);
    if (next === last) {
      stableReads += 1;
      if (next !== previous && stableReads >= 2) {
        return "changed";
      }
      if (allowUnchanged && next === previous && stableReads >= 4 && Date.now() - started > 2_000) {
        return "unchanged";
      }
    } else {
      stableReads = 0;
    }
    last = next;
  }
  return last !== previous ? "changed" : "timeout";
}

function chooseLatest(options: SelectOption[]): { option: SelectOption | null; candidates: string[] } {
  const option = latestNumericOption(options);
  if (option) {
    return { option, candidates: [] };
  }
  const usable = options.filter((entry) => entry.value.trim() !== "" || entry.label.trim() !== "");
  const sample = [...usable.slice(0, 8), ...usable.slice(-4)].map(
    (entry) => `${entry.value || "(empty value)"} => ${entry.label || "(empty label)"}`,
  );
  return { option: null, candidates: [`${options.length} options loaded`, ...sample] };
}

function optionSignature(options: SelectOption[]): string {
  let hash = 0;
  for (const option of options) {
    hash = mix(hash, option.value);
    hash = mix(hash, "|");
  }
  return `${options.length}:${hash}`;
}

function mix(hash: number, text: string): number {
  let next = hash;
  for (let index = 0; index < text.length; index += 1) {
    next = (Math.imul(next, 33) + text.charCodeAt(index)) | 0;
  }
  return next;
}

function nearby(options: SelectOption[], normalizedQuery: string): SelectOption[] {
  const token = normalizedQuery.slice(0, 8);
  if (token.length < 4) {
    return [];
  }
  return options.filter(
    (option) => normalizeKey(option.label).includes(token) || normalizeKey(option.value).includes(token),
  );
}

function uniqueLabels(options: SelectOption[]): string[] {
  return [...new Set(options.map((option) => option.label || option.value))];
}

function cssEscape(value: string): string {
  return value.replace(/[^a-zA-Z0-9_-]/g, "\\$&");
}

function escapeAttr(value: string): string {
  return value.replace(/\\/g, "\\\\").replace(/"/g, '\\"');
}
