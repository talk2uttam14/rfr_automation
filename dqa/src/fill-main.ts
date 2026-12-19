import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import type { Page } from "playwright";
import { launchBrowser, openReviewForm } from "./browser.js";
import { loadFormData } from "./form-config.js";
import { fillConfiguredForm, loadPageFns, type AppliedSelect } from "./form-filler.js";
import { redactText, safeErrorMessage, safeUrl } from "./redact.js";
import { validateFilledForm } from "./validator.js";

const FILLED_SCREENSHOT = "reports/filled-form.png";
const RESULT_SCREENSHOT = "reports/submit-result.png";
const RESULT_JSON = "reports/fill-result.json";
const RESULT_MD = "reports/fill-result.md";
const DQA_ID_JSON = "reports/dqa-id.json";

interface FillSummary {
  submitted: boolean;
  dqaId: string | null;
  finalUrl: string;
  pageTitle: string;
  alertText: string;
  evidence: string;
  notices: string[];
  applied: AppliedSelect[];
  failures: string[];
  validationFailures: string[];
}

export async function runFill(): Promise<number> {
  const config = loadFormData();
  const portalMode = process.env.DQA_PORTAL_MODE === "1";
  const keepOpenMs = readKeepOpen();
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
    const navigation = await openReviewForm(
      session.page,
      readAuthWait(),
      undefined,
      "Chromium is open. Complete Microsoft sign-in in that window if it appears. The script will fill the form, then wait for you to check it and click Submit.",
    );
    if (navigation.status !== "ready") {
      const summary: FillSummary = {
        submitted: false,
        dqaId: null,
        finalUrl: navigation.finalUrl,
        pageTitle: navigation.pageTitle,
        alertText: "",
        evidence: "",
        notices: [],
        applied: [],
        failures: [navigation.message],
        validationFailures: [],
      };
      await writeSummary(summary);
      console.log(`Fill status: ${navigation.status}`);
      console.log(navigation.message);
      return navigation.status === "authentication-required" ? 2 : 1;
    }

    const filled = await fillConfiguredForm(session.page, config);
    const validation =
      filled.failures.length === 0
        ? await validateFilledForm(session.page, config, filled.applied)
        : { ok: false, checks: [], failures: [] };
    await session.page.screenshot({ path: FILLED_SCREENSHOT, fullPage: true }).catch(() => undefined);

    const summary: FillSummary = {
      submitted: false,
      dqaId: null,
      finalUrl: safeUrl(session.page.url()),
      pageTitle: "",
      alertText: "",
      evidence: "",
      notices: filled.notices,
      applied: filled.applied,
      failures: filled.failures.map(formatFailure),
      validationFailures: validation.failures,
    };
    printSummary(summary);
    const problems = [...summary.failures, ...summary.validationFailures];
    const rfr = filled.applied.find((entry) => entry.id === "srn");
    const exactRfr = rfr && rfr.optionLabel.toUpperCase().match(/\bRFR-\d+\b/)?.[0] === rfr.requested.toUpperCase();
    if (portalMode && (problems.length > 0 || !exactRfr)) {
      await writeSummary(summary);
      console.error("DQA form did not match the release details. No review can be linked from this run.");
      return 1;
    }
    if (problems.length > 0) {
      console.log("Review the problems above in the open browser before you click Submit.");
    } else {
      console.log("Check the details in the open browser. If they are correct, click Submit yourself.");
    }
    console.log("This script will not click Submit.");

    const outcome = await waitForUserSubmission(session.page, readSubmitWait());
    summary.submitted = outcome.submitted;
    summary.dqaId = outcome.dqaId;
    summary.finalUrl = outcome.finalUrl;
    summary.pageTitle = outcome.pageTitle;
    summary.alertText = outcome.alertText;
    summary.evidence = outcome.evidence;
    if (outcome.blockingMessage) {
      summary.failures.push(outcome.blockingMessage);
    }
    await writeSummary(summary);
    if (summary.dqaId) {
      console.log(`DQA ID: ${summary.dqaId}`);
    } else if (!outcome.timedOut) {
      console.log("The confirmation page loaded, but no Review ID was found.");
    } else {
      console.log("No Submit confirmation appeared before the wait ended. The form was not submitted by this script.");
    }
    if (keepOpenMs > 0) {
      console.log(`Browser stays open for ${Math.round(keepOpenMs / 1000)} seconds.`);
      await session.page.waitForTimeout(keepOpenMs);
    }
    return summary.dqaId ? 0 : 1;
  } catch (error) {
    const summary: FillSummary = {
      submitted: false,
      dqaId: null,
      finalUrl: safeUrl(session.page.url()),
      pageTitle: "",
      alertText: "",
      evidence: "",
      notices: [],
      applied: [],
      failures: [safeErrorMessage(error)],
      validationFailures: [],
    };
    await writeSummary(summary).catch(() => undefined);
    console.error(summary.failures[0] ?? "Fill failed.");
    return 1;
  } finally {
    await close();
  }
}

async function waitForUserSubmission(
  page: Page,
  waitMs: number,
): Promise<{
  submitted: boolean;
  dqaId: string | null;
  finalUrl: string;
  pageTitle: string;
  alertText: string;
  evidence: string;
  blockingMessage: string | null;
  timedOut: boolean;
}> {
  const fns = loadPageFns();
  const deadline = Date.now() + waitMs;
  console.log(`Waiting up to ${Math.round(waitMs / 1000)} seconds for the Review ID.`);
  while (Date.now() < deadline) {
    const outcome = await page.evaluate(fns.readOutcome).catch(() => null);
    if (!outcome) {
      await page.waitForTimeout(1_000);
      continue;
    }
    const combined = redactText(`${outcome.alertText}\n${outcome.pageText}`);
    const extracted = extractDqaId(combined);
    const url = new URL(page.url());
    const onResult = url.origin === "https://metric.comviva.com" && url.pathname.toLowerCase() === "/dqa/process.php";
    const confirmed = /review has been updated successfully|thank you for submitting|your review id is/i.test(combined);
    if (process.env.DQA_PORTAL_MODE === "1" ? onResult && confirmed && extracted.id : extracted.id || (onResult && confirmed)) {
      await page.screenshot({ path: RESULT_SCREENSHOT, fullPage: true }).catch(() => undefined);
      return {
        submitted: true,
        dqaId: extracted.id,
        finalUrl: safeUrl(page.url()),
        pageTitle: redactText(outcome.title).slice(0, 180),
        alertText: redactText(outcome.alertText),
        evidence: extracted.evidence,
        blockingMessage: null,
        timedOut: false,
      };
    }
    await page.waitForTimeout(1_000);
  }
  return {
    submitted: false,
    dqaId: null,
    finalUrl: safeUrl(page.url()),
    pageTitle: "",
    alertText: "",
    evidence: "",
    blockingMessage: null,
    timedOut: true,
  };
}

function extractDqaId(text: string): { id: string | null; evidence: string } {
  const compact = text.replace(/\s+/g, " ").trim();
  const patterns = [
    /DQA\s*(?:ID|Id|No\.?|Number|#)\s*[:\-]?\s*([A-Za-z0-9][A-Za-z0-9-]{2,})/i,
    /DQA\s*(?:ID|Id)?\s*(?:generated|is)\s*[:\-]?\s*([A-Za-z0-9][A-Za-z0-9-]{2,})/i,
    /Review\s+ID\s+is\s+(\d+)/i,
  ];
  for (const pattern of patterns) {
    const match = compact.match(pattern);
    const id = match?.[1];
    if (!id) {
      continue;
    }
    const at = match.index ?? 0;
    return { id, evidence: compact.slice(Math.max(0, at - 60), at + id.length + 80) };
  }
  return { id: null, evidence: compact.slice(0, 1500) };
}

function formatFailure(failure: { field: string; message: string; candidates: string[] }): string {
  const candidates = failure.candidates.length > 0 ? ` Closest options: ${failure.candidates.join(" | ")}` : "";
  return `${failure.field}: ${failure.message}${candidates}`;
}

async function writeSummary(summary: FillSummary): Promise<void> {
  await mkdir(path.dirname(RESULT_JSON), { recursive: true });
  await writeFile(RESULT_JSON, `${JSON.stringify(summary, null, 2)}\n`, "utf8");
  await writeFile(RESULT_MD, renderSummary(summary), "utf8");
  if (summary.dqaId) {
    await writeFile(
      DQA_ID_JSON,
      `${JSON.stringify({ dqaId: summary.dqaId, capturedAt: new Date().toISOString(), finalUrl: summary.finalUrl, evidence: summary.evidence }, null, 2)}\n`,
      "utf8",
    );
  }
}

function renderSummary(summary: FillSummary): string {
  const lines = [
    "# Fill result",
    "",
    `Submitted: ${summary.submitted ? "yes" : "no"}`,
    `DQA ID: ${summary.dqaId ?? "not found"}`,
    `Final URL path: ${summary.finalUrl || "—"}`,
    `Page title: ${summary.pageTitle || "—"}`,
    "",
    "## Selected options",
    "",
  ];
  if (summary.applied.length === 0) {
    lines.push("No dropdown option was selected.", "");
  } else {
    lines.push("| Field | Requested | Selected label | Selected value |", "| --- | --- | --- | --- |");
    for (const field of summary.applied) {
      lines.push(
        `| ${escapeCell(field.label)} | ${escapeCell(field.requested)} | ${escapeCell(field.optionLabel)} | ${escapeCell(field.value)} |`,
      );
    }
    lines.push("");
  }
  if (summary.notices.length > 0) {
    lines.push("## Notices", "");
    for (const notice of summary.notices) {
      lines.push(`- ${notice}`);
    }
    lines.push("");
  }
  lines.push("## Failures", "");
  const failures = [...summary.failures, ...summary.validationFailures];
  if (failures.length === 0) {
    lines.push("None.", "");
  } else {
    for (const failure of failures) {
      lines.push(`- ${failure}`);
    }
    lines.push("");
  }
  if (summary.alertText) {
    lines.push("## Page message", "", summary.alertText, "");
  }
  return `${lines.join("\n")}\n`;
}

function printSummary(summary: FillSummary): void {
  for (const notice of summary.notices) {
    console.log(`- ${notice}`);
  }
  for (const field of summary.applied) {
    console.log(`- ${field.label} selected "${field.optionLabel}" (${field.value})`);
  }
  for (const failure of [...summary.failures, ...summary.validationFailures]) {
    console.log(`- FAILED ${failure}`);
  }
  console.log(`Reports: ${RESULT_JSON}, ${RESULT_MD}`);
}

function escapeCell(value: string): string {
  return value.replace(/\|/g, "\\|").replace(/\r?\n/g, " ");
}

function readAuthWait(): number {
  const raw = process.env.AUTH_WAIT_MS;
  if (!raw) {
    return 90_000;
  }
  const parsed = Number(raw);
  if (!Number.isFinite(parsed) || parsed < 5_000) {
    throw new Error("AUTH_WAIT_MS must be a number of milliseconds and at least 5000.");
  }
  return parsed;
}

function readSubmitWait(): number {
  const raw = process.env.SUBMIT_WAIT_MS;
  if (!raw) {
    return 600_000;
  }
  const parsed = Number(raw);
  if (!Number.isFinite(parsed) || parsed < 5_000) {
    throw new Error("SUBMIT_WAIT_MS must be a number of milliseconds and at least 5000.");
  }
  return parsed;
}

function readKeepOpen(): number {
  const raw = process.env.KEEP_OPEN_MS;
  if (!raw) {
    return 30_000;
  }
  const parsed = Number(raw);
  if (!Number.isFinite(parsed) || parsed < 0) {
    throw new Error("KEEP_OPEN_MS must be a non-negative number of milliseconds.");
  }
  return parsed;
}
