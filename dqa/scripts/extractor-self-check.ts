import { chromium } from "playwright";
import { inspectReviewForm } from "../src/form-inspector.ts";

const html = `<!doctype html>
<html><body>
<form id="sample" method="post" action="/save?token=SECRET_TOKEN">
  <label for="title">Title *</label>
  <input id="title" name="title" required value="SHOULD_NOT_APPEAR" />
  <label for="notes">Notes</label>
  <textarea id="notes" name="notes">secret note</textarea>
  <label for="dept">Department</label>
  <select id="dept" name="dept">
    <option value="">Select</option>
    <option value="qa" selected>Quality</option>
  </select>
  <fieldset>
    <legend>Decision</legend>
    <label><input type="radio" name="decision" value="yes" checked /> Yes</label>
    <label><input type="radio" name="decision" value="no" /> No</label>
  </fieldset>
  <label><input type="checkbox" id="ack" name="ack" value="1" checked /> Acknowledged</label>
  <select id="child" name="child" data-parent="dept"></select>
  <input type="hidden" name="token" value="SECRET_TOKEN" />
  <button type="submit">Submit</button>
</form>
</body></html>`;

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage();
await page.setContent(html, { waitUntil: "domcontentloaded" });
const inventory = await inspectReviewForm(page, {
  status: "ready",
  finalUrl: "https://metric.comviva.com/dqa/ReviewForm.php",
  pageTitle: "fixture",
  message: "fixture",
  pageHint: "",
});
await browser.close();

const serialized = JSON.stringify(inventory);
for (const leak of ["SHOULD_NOT_APPEAR", "secret note", "SECRET_TOKEN"]) {
  if (serialized.includes(leak)) {
    console.error(`Leaked populated value: ${leak}`);
    process.exitCode = 1;
  }
}

const fields = inventory.forms.flatMap((form) => form.fields);
const title = fields.find((field) => field.id === "title");
const decision = fields.find((field) => field.name === "decision");
const department = fields.find((field) => field.id === "dept");
const child = fields.find((field) => field.id === "child");
const ack = fields.find((field) => field.id === "ack");

if (!title?.required || !title.requiredSignals.includes("required-attribute")) {
  console.error("Required signal missing on title");
  process.exitCode = 1;
}
if (!decision || decision.options.map((option) => option.value).join(",") !== "yes,no") {
  console.error(`Radio values missing: ${JSON.stringify(decision?.options ?? null)}`);
  console.error(inventory.failures.join("\n"));
  process.exit(1);
}
if (decision.label !== "Decision") {
  console.error(`Radio group label missing: ${decision?.label}`);
  process.exitCode = 1;
}
if (!department?.options.some((option) => option.value === "qa" && option.label === "Quality")) {
  console.error(`Dropdown options missing: ${JSON.stringify(department?.options)}`);
  process.exitCode = 1;
}
if (!child?.dependencySignals.some((signal) => signal.referencedIds.includes("dept") || signal.referencedNames.includes("dept"))) {
  console.error(`Dependency signal missing: ${JSON.stringify(child?.dependencySignals)}`);
  process.exitCode = 1;
}
if (ack?.options[0]?.value !== "1" || ack.label !== "Acknowledged") {
  console.error(`Checkbox inventory mismatch: ${JSON.stringify(ack)}`);
  process.exitCode = 1;
}
if (inventory.summary.hiddenInputsOmitted !== 1) {
  console.error(`Hidden input count: ${inventory.summary.hiddenInputsOmitted}`);
  process.exitCode = 1;
}
if (!inventory.forms[0]?.actionControls.some((control) => control.text === "Submit")) {
  console.error("Submit button was not recorded");
  process.exitCode = 1;
}

if (process.exitCode === 1) {
  process.exit(1);
}
console.log("extractor self-check passed");
console.log(JSON.stringify(inventory.summary));
