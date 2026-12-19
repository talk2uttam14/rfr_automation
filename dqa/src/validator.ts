import type { Page } from "playwright";
import type { FormDataConfig } from "./form-config.js";
import type { AppliedSelect } from "./form-filler.js";
import { loadPageFns } from "./form-filler.js";

export interface FieldCheck {
  field: string;
  expected: string;
  actual: string;
  ok: boolean;
}

export interface ValidationReport {
  ok: boolean;
  checks: FieldCheck[];
  failures: string[];
}

export async function validateFilledForm(
  page: Page,
  config: FormDataConfig,
  applied: AppliedSelect[],
): Promise<ValidationReport> {
  const checks: FieldCheck[] = [];
  const fns = loadPageFns();

  for (const select of applied) {
    const snapshot = await page.evaluate(fns.readSelectOptions, select.id);
    const actual = snapshot.selectedValue;
    checks.push({
      field: select.label,
      expected: select.value,
      actual,
      ok: snapshot.ok && actual === select.value,
    });
  }

  for (const field of [...config.texts, ...config.textareas]) {
    const locator = page.locator(`#${field.id.replace(/[^a-zA-Z0-9_-]/g, "\\$&")}`);
    const actual = (await locator.count()) === 1 ? await locator.inputValue() : "";
    checks.push({
      field: field.label,
      expected: field.value,
      actual,
      ok: actual === field.value,
    });
  }

  for (const name of config.radioNames) {
    const locator = page.locator(`input[type="radio"][name="${name}"][value="${config.radioValue}"]`);
    const actual = (await locator.count()) === 1 && (await locator.isChecked()) ? config.radioValue : "";
    checks.push({
      field: name,
      expected: config.radioValue,
      actual: actual || "not selected",
      ok: actual === config.radioValue,
    });
  }

  const reviewDate = page.locator("#review_date");
  if ((await reviewDate.count()) === 1) {
    const actual = (await reviewDate.inputValue()).trim();
    checks.push({
      field: "Review Date:",
      expected: "non-blank",
      actual,
      ok: actual.length > 0,
    });
  }

  for (const box of config.checkboxes) {
    const locator = page.locator(`input[type="checkbox"][name="${box.name}"]`);
    const checked = (await locator.count()) === 1 && (await locator.isChecked());
    checks.push({
      field: box.label,
      expected: box.checked ? "checked" : "unchecked",
      actual: checked ? "checked" : "unchecked",
      ok: checked === box.checked,
    });
  }

  const failures = checks.filter((check) => !check.ok).map((check) => `${check.field}: expected "${check.expected}", found "${check.actual}".`);
  return { ok: failures.length === 0, checks, failures };
}
