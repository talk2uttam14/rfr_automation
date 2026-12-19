import { execFile } from "node:child_process";
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { launchBrowser, openReviewForm } from "./browser.js";
import { runFill } from "./fill-main.js";
import { DEFAULT_AUTH_WAIT_MS, REPORT_JSON_PATH, REPORT_MARKDOWN_PATH } from "./constants.js";
import {
  assertInventoryMatchesLocatorCount,
  inspectReviewForm,
  inventoryFromNavigationFailure,
} from "./form-inspector.js";
import { safeErrorMessage } from "./redact.js";
import { renderMarkdown } from "./report.js";
import type { FieldInventory, InventoryField } from "./types.js";

/**
 * Phase 1 entry point.
 * Launches headed Chromium, waits for the review form, and writes an inventory.
 * It does not fill fields or submit the form.
 */
async function main(): Promise<number> {
  const authWaitMs = readAuthWait();
  notify("Chromium is opening. Sign in if asked. This inspection will not submit the form.");
  const session = await launchBrowser();
  let closed = false;
  const close = async (): Promise<void> => {
    if (closed) {
      return;
    }
    closed = true;
    await session.context.close().catch(() => undefined);
  };
  process.once("SIGINT", () => {
    void close().finally(() => process.exit(130));
  });

  try {
    const navigation = await openReviewForm(session.page, authWaitMs);
    if (navigation.status !== "ready") {
      const failed = inventoryFromNavigationFailure(navigation);
      await writeReports(failed);
      console.log(`Inspection status: ${failed.status}`);
      console.log(navigation.message);
      console.log(`Reports: ${REPORT_JSON_PATH}, ${REPORT_MARKDOWN_PATH}`);
      return failed.status === "authentication-required" ? 2 : 1;
    }

    const inventory = await inspectReviewForm(session.page, navigation);
    const locatorCount = await session.page.locator("input:visible, textarea:visible, select:visible").count();
    try {
      assertInventoryMatchesLocatorCount(inventory, locatorCount);
    } catch (error) {
      inventory.status = "inspection-failed";
      inventory.failures.push(safeErrorMessage(error));
    }
    await writeReports(inventory);
    printSummary(inventory, locatorCount);
    return inventory.status === "success" ? 0 : 1;
  } catch (error) {
    const failed = inventoryFromNavigationFailure({
      status: "navigation-failed",
      finalUrl: safeUrlOrBlank(session.page.url()),
      pageTitle: "",
      message: safeErrorMessage(error),
      pageHint: "",
    });
    failed.status = "inspection-failed";
    await writeReports(failed);
    console.error(failed.failures[0] ?? "Inspection failed.");
    return 1;
  } finally {
    await close();
  }
}

function readAuthWait(): number {
  const raw = process.env.AUTH_WAIT_MS;
  if (!raw) {
    return DEFAULT_AUTH_WAIT_MS;
  }
  const parsed = Number(raw);
  if (!Number.isFinite(parsed) || parsed < 5_000) {
    throw new Error("AUTH_WAIT_MS must be a number of milliseconds and at least 5000.");
  }
  return parsed;
}

async function writeReports(inventory: FieldInventory): Promise<void> {
  await mkdir(path.dirname(REPORT_JSON_PATH), { recursive: true });
  await writeFile(REPORT_JSON_PATH, `${JSON.stringify(inventory, null, 2)}\n`, "utf8");
  await writeFile(REPORT_MARKDOWN_PATH, renderMarkdown(inventory), "utf8");
}

function printSummary(inventory: FieldInventory, locatorCount: number): void {
  console.log(`Inspection status: ${inventory.status}`);
  console.log(`Visible input/textarea/select locators: ${locatorCount}`);
  console.log(
    `Fields: ${inventory.summary.textInputs} text, ${inventory.summary.textareas} textarea, ` +
      `${inventory.summary.selects} dropdown, ${inventory.summary.radioGroups} radio group, ` +
      `${inventory.summary.checkboxes} checkbox.`,
  );
  console.log(`Manual mapping: ${inventory.summary.fieldsNeedingManualMapping}`);
  for (const form of inventory.forms) {
    for (const field of form.fields) {
      console.log(fieldLine(field));
    }
  }
  if (inventory.failures.length > 0) {
    console.log("Failures:");
    for (const failure of inventory.failures) {
      console.log(`- ${failure}`);
    }
  }
  console.log(`Reports: ${REPORT_JSON_PATH}, ${REPORT_MARKDOWN_PATH}`);
}

function fieldLine(field: InventoryField): string {
  const optionCount = field.kind === "select" || field.kind === "radio" || field.kind === "checkbox" ? ` options=${field.optionsTotal}` : "";
  return `- ${field.kind} label=${field.label ?? "—"} name=${field.name ?? "—"} id=${field.id ?? "—"}${optionCount}`;
}

function safeUrlOrBlank(value: string): string {
  try {
    const url = new URL(value);
    return `${url.origin}${url.pathname}`;
  } catch {
    return "";
  }
}

function notify(message: string): void {
  if (process.platform !== "darwin") {
    return;
  }
  execFile(
    "osascript",
    ["-e", `display notification ${JSON.stringify(message)} with title "Review form inspection"`],
    () => undefined,
  );
}

const command = process.argv[2] ?? "inspect";
const run = command === "fill" ? runFill : command === "inspect" ? main : null;
if (!run) {
  console.error("Use `npm run inspect` or `npm run fill`.");
  process.exitCode = 1;
} else {
  run()
    .then((code) => {
      process.exitCode = code;
    })
    .catch((error: unknown) => {
      console.error(safeErrorMessage(error));
      process.exitCode = 1;
    });
}
