import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

export interface SelectRequest {
  id: string;
  label: string;
  query?: string;
  strategy?: "latest-numeric";
  dependsOn?: string[];
}

export interface TextRequest {
  id: string;
  label: string;
  value: string;
}

export interface CheckboxRequest {
  name: string;
  label: string;
  checked: boolean;
}

export interface FormDataConfig {
  submit: boolean;
  selects: SelectRequest[];
  texts: TextRequest[];
  textareas: TextRequest[];
  radioValue: string;
  radioNames: string[];
  checkboxes: CheckboxRequest[];
}

export function loadFormData(relativePath = "../config/form-data.json"): FormDataConfig {
  const path = process.env.DQA_FORM_CONFIG ?? fileURLToPath(new URL(relativePath, import.meta.url));
  const parsed: unknown = JSON.parse(readFileSync(path, "utf8"));
  if (!isFormData(parsed)) {
    throw new Error("config/form-data.json does not match the expected fill configuration.");
  }
  return parsed;
}

function isFormData(value: unknown): value is FormDataConfig {
  if (!value || typeof value !== "object") {
    return false;
  }
  const config = value as Partial<FormDataConfig>;
  return (
    typeof config.submit === "boolean" &&
    Array.isArray(config.selects) &&
    Array.isArray(config.texts) &&
    Array.isArray(config.textareas) &&
    typeof config.radioValue === "string" &&
    Array.isArray(config.radioNames) &&
    Array.isArray(config.checkboxes)
  );
}
