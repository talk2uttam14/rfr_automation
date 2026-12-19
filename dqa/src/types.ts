export type InspectionStatus =
  | "success"
  | "authentication-required"
  | "form-not-found"
  | "navigation-failed"
  | "inspection-failed";

export type FieldKind =
  | "text"
  | "textarea"
  | "select"
  | "radio"
  | "checkbox"
  | "file"
  | "other";

export interface FieldOption {
  value: string;
  label: string;
  optionId: string | null;
}

export interface DependencySignal {
  event: "onchange" | "onclick" | "oninput" | "data-attribute" | "script-change";
  referencedIds: string[];
  referencedNames: string[];
  attributeName: string | null;
  handlerWasTruncated: boolean;
}

export interface ActionControl {
  tag: string;
  type: string;
  id: string | null;
  name: string | null;
  text: string;
}

export interface InventoryField {
  kind: FieldKind;
  inputType: string | null;
  id: string | null;
  name: string | null;
  label: string | null;
  labelSource: string | null;
  contextLabel: string | null;
  required: boolean;
  requiredSignals: string[];
  disabled: boolean;
  readOnly: boolean;
  multiple: boolean;
  options: FieldOption[];
  optionsTotal: number;
  optionsTruncated: boolean;
  dependencySignals: DependencySignal[];
  stableSelectors: string[];
  needsManualMapping: boolean;
  manualMappingReasons: string[];
  domOrder: number;
}

export interface FormInventory {
  framePath: string;
  formIndex: number;
  outsideForm: boolean;
  id: string | null;
  name: string | null;
  method: string | null;
  actionPath: string | null;
  fields: InventoryField[];
  actionControls: ActionControl[];
  hiddenInputCount: number;
  hiddenFromViewCount: number;
}

export interface DependencyRelationship {
  sourceKey: string;
  sourceLabel: string | null;
  event: string;
  targetKeys: string[];
  evidence: "inline-handler" | "data-attribute" | "script-change";
  note: string | null;
}

export interface ManualMappingItem {
  formIndex: number;
  kind: FieldKind;
  id: string | null;
  name: string | null;
  label: string | null;
  reasons: string[];
}

export interface InventorySummary {
  formCount: number;
  textInputs: number;
  textareas: number;
  selects: number;
  radioGroups: number;
  checkboxes: number;
  otherFields: number;
  requiredFields: number;
  fieldsNeedingManualMapping: number;
  dependencyRelationships: number;
  hiddenInputsOmitted: number;
}

export interface FieldInventory {
  phase: 1;
  valuesEntered: false;
  submitted: false;
  inspectedAt: string;
  targetUrl: string;
  finalUrl: string;
  pageTitle: string;
  status: InspectionStatus;
  notes: string[];
  failures: string[];
  summary: InventorySummary;
  forms: FormInventory[];
  dependencyRelationships: DependencyRelationship[];
  manualMapping: ManualMappingItem[];
}

export interface NavigationOutcome {
  status: "ready" | "authentication-required" | "form-not-found" | "navigation-failed";
  finalUrl: string;
  pageTitle: string;
  message: string;
  pageHint: string;
}
