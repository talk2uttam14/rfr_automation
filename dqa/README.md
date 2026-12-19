# Comviva review form automation

Local Playwright tool for the internal DQA review form at `https://metric.comviva.com/dqa/ReviewForm.php`.

`npm run inspect` opens the form in a visible Chromium window and writes a field inventory. It does not type into the form, and it does not submit it. `npm run fill` enters the configured values, then waits for you to check them and click Submit.

The site is reachable only on the Comviva VPN. Microsoft sign-in is completed by the person at the keyboard. The tool never asks for, stores, or types a password.

## Setup

Requirements: Node.js 20 or newer, and network access to the form.

```bash
npm install
npx playwright install chromium
npm run check
```

`npm run check` runs the inspector against a local HTML fixture. It confirms pre-filled values are omitted. It does not contact the review form.

## Inspect the form

Connect to the Comviva VPN, then run:

```bash
npm run inspect
```

Chromium opens headed. If a Microsoft sign-in page appears, sign in there. The script waits three minutes by default. To wait longer:

```bash
AUTH_WAIT_MS=300000 npm run inspect
```

When the review form is on screen, the script reads visible controls and writes:

- `reports/form-inventory.json`
- `reports/form-inventory.md`

The browser then closes. Pre-filled text, the currently selected dropdown option, checkbox state, hidden field values, and the URL query string are not written to the reports.

A later run reuses `.browser-profile` so the same machine can keep the signed-in session. That directory holds browser cookies. It is gitignored. Do not copy it or commit it.

## What the inventory contains

For each visible field the report records the label, `id`, `name`, control type, required signals that are actually present, dropdown or choice options, and any dependency handler that names another control. Fields without a stable identifier are listed for manual mapping. Selectors are built from `id` and `name` only.

## Fill the form

`config/form-data.json` holds the values to enter. Dropdowns are chosen only when one live option matches. The RFR number uses the greatest numeric option loaded after its parent fields change.

```bash
npm run fill
```

The script checks every value after entry and leaves the browser open. It does not click Submit. Check the details in the window, then click Submit yourself. The script waits for the confirmation page and writes the Review ID to `reports/dqa-id.json`. The wait is 10 minutes unless `SUBMIT_WAIT_MS` is set.

Screenshots are written to `reports/filled-form.png` and, after the confirmation page, `reports/submit-result.png`. The text result is `reports/fill-result.md`.
