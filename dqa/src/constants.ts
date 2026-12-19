/** Fixed review-form target. Query strings are never persisted. */
export const TARGET_URL = "https://metric.comviva.com/dqa/ReviewForm.php";

export const REPORT_JSON_PATH = "reports/form-inventory.json";
export const REPORT_MARKDOWN_PATH = "reports/form-inventory.md";

/** Persistent Chromium profile. Holds session cookies only; passwords are never written by this tool. */
export const BROWSER_PROFILE_DIR = ".browser-profile";

/** How long to wait while a person completes Microsoft sign-in in the opened window. */
export const DEFAULT_AUTH_WAIT_MS = 180_000;
