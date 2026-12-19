import path from "node:path";
import { chromium, type BrowserContext, type Page } from "playwright";
import { BROWSER_PROFILE_DIR, TARGET_URL } from "./constants.js";
import { redactText, safeErrorMessage, safeUrl } from "./redact.js";
import type { NavigationOutcome } from "./types.js";

export interface BrowserSession {
  context: BrowserContext;
  page: Page;
}

/**
 * Headed Chromium with a local profile so a completed sign-in can be reused.
 * This function never reads or writes passwords.
 */
export async function launchBrowser(profileDir = process.env.DQA_BROWSER_PROFILE ?? BROWSER_PROFILE_DIR): Promise<BrowserSession> {
  const userDataDir = path.resolve(profileDir);
  const context = await chromium.launchPersistentContext(userDataDir, {
    headless: false,
    viewport: null,
    acceptDownloads: false,
    args: ["--start-maximized"],
  });
  context.setDefaultTimeout(30_000);
  context.setDefaultNavigationTimeout(60_000);
  const page = context.pages()[0] ?? (await context.newPage());
  return { context, page };
}

function isAuthenticationUrl(url: URL): boolean {
  const host = url.hostname.toLowerCase();
  const pathname = url.pathname.toLowerCase();
  return (
    host.endsWith("microsoftonline.com") ||
    host.endsWith("microsoftonline.us") ||
    host.endsWith("live.com") ||
    host === "login.microsoft.com" ||
    host.endsWith(".microsoft.com") ||
    pathname.includes("/ad/www")
  );
}

/**
 * Open the review form and wait until its controls are in the DOM.
 * Sign-in, when shown, is left entirely to the person at the keyboard.
 */
export async function openReviewForm(
  page: Page,
  authWaitMs: number,
  targetUrl = TARGET_URL,
  announce = "Chromium is open. Complete Microsoft sign-in in that window if it appears. The inspector will not type credentials, fill the review form, or submit it.",
): Promise<NavigationOutcome> {
  try {
    await page.goto(targetUrl, { waitUntil: "domcontentloaded", timeout: 60_000 });
    if (!page.url().toLowerCase().includes("reviewform")) {
      await page.goto(targetUrl, { waitUntil: "domcontentloaded", timeout: 60_000 });
    }
  } catch (error) {
    return {
      status: "navigation-failed",
      finalUrl: safeUrl(page.url()),
      pageTitle: await readTitle(page),
      message: safeErrorMessage(error),
      pageHint: "",
    };
  }

  console.log(announce);

  const deadline = Date.now() + authWaitMs;
  let formReady = false;
  while (Date.now() < deadline) {
    const currentUrl = page.url();
    let onLogin = false;
    try {
      onLogin = isAuthenticationUrl(new URL(currentUrl));
    } catch {
      onLogin = false;
    }
    if (!onLogin && currentUrl.toLowerCase().includes("reviewform")) {
      const controlCount = await page.locator("input, textarea, select").count();
      if (controlCount > 0) {
        formReady = true;
        break;
      }
    }
    if (!onLogin && currentUrl.includes("metric.comviva.com") && !currentUrl.toLowerCase().includes("reviewform")) {
      const initiation = page.locator('a[href="ReviewForm.php"]');
      if ((await initiation.count()) > 0) {
        await initiation.first().click();
        await page.waitForLoadState("domcontentloaded").catch(() => undefined);
      } else {
        await page.goto(targetUrl, { waitUntil: "domcontentloaded", timeout: 60_000 }).catch(() => undefined);
      }
    }
    await page.waitForTimeout(500);
  }
  if (!formReady) {
    const error = new Error("Timed out waiting for the review form.");
    const current = page.url();
    let status: NavigationOutcome["status"] = "form-not-found";
    try {
      if (isAuthenticationUrl(new URL(current))) {
        status = "authentication-required";
      }
    } catch {
      status = "form-not-found";
    }
    return {
      status,
      finalUrl: safeUrl(current),
      pageTitle: await readTitle(page),
      message:
        status === "authentication-required"
          ? "The review form did not load before the sign-in wait ended. Microsoft sign-in is still showing."
          : `The review form controls were not detected. ${safeErrorMessage(error)}`,
      pageHint: await readPageHint(page),
    };
  }

  await page
    .locator("input, textarea, select")
    .first()
    .waitFor({ state: "visible", timeout: 20_000 })
    .catch(() => undefined);

  await page.waitForLoadState("networkidle", { timeout: 10_000 }).catch(() => undefined);

  const controlCount = await page.locator("input, textarea, select").count();
  if (controlCount === 0) {
    return {
      status: "form-not-found",
      finalUrl: safeUrl(page.url()),
      pageTitle: await readTitle(page),
      message: "The review form URL loaded, but no input, textarea, or select controls were found.",
      pageHint: await readPageHint(page),
    };
  }

  return {
    status: "ready",
    finalUrl: safeUrl(page.url()),
    pageTitle: await readTitle(page),
    message: "Review form controls are present.",
    pageHint: await readPageHint(page),
  };
}

async function readTitle(page: Page): Promise<string> {
  try {
    return redactText(await page.title());
  } catch {
    return "";
  }
}

async function readPageHint(page: Page): Promise<string> {
  try {
    const hint = await page.locator("h1, h2").first().innerText({ timeout: 2_000 });
    return redactText(hint).slice(0, 180);
  } catch {
    return "";
  }
}
