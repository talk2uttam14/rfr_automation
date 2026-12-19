# RFR Release Studio

This folder is the combined release tool: Jira sign-in, project and release-type selection, last-approved document download, document package generation, and DQA ID capture.

It does not modify the original reference documents. Generated packages are written only to `output_rfr/`.

## What each person needs

- macOS or Linux
- Python 3.9 or newer
- Node.js 20 or newer, for DQA review
- Network access to `https://comviva.atlassian.net`
- Comviva VPN for the DQA form at `https://metric.comviva.com`
- A Jira Cloud **email** and **API token**. The account password is not used.

Create a token at [https://id.atlassian.com/manage-profile/security/api-tokens](https://id.atlassian.com/manage-profile/security/api-tokens). Each person uses their own token. Do not share tokens, and do not put them in JSON, chat, or git.

## First-time setup

```bash
cd rfr_automation
python3 rfr-package --web
```

The first run creates `.venv`, installs Python packages, and installs LibreOffice if it is missing. Keep that terminal open.

Then, in a second terminal, install the DQA browser tools once:

```bash
cd rfr_automation/dqa
npm ci
npx playwright install chromium
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765).

The portal runs only on that computer. Each teammate starts it on their own machine.

## How to run a release

1. Sign in with your Jira email and API token. The token stays in memory for this portal process and is not written to disk.
2. Wait for the project list. The first load can take about a minute because Jira autocomplete returns only a short list, so the portal reads every RFR to collect all project names. Later visits in the same session are faster.
3. Search and select the project, then continue.
4. Choose the release type: **Major**, **Minor**, **Patch**, or **RCC**. Download the documents once. They are saved in `output_rfr/reference/docs` and listed on the next screens so you can open or replace a file. After download, the checklist shows the required documents, which ones were found, and which ones are missing. Patch and RCC use the last DQA Go baseline and also take later patch or RCC attachments. If that ticket is missing a last-release document such as code coverage, FSD, or test cases, the newest earlier ticket that has the file is added, even when that ticket is not DQA Go.
5. Continue to the release pack. Release identity is filled from the last approved ticket:
   - New version is suggested from the current ticket version. Minor `vX.10.0.314.4.1` becomes `vX.10.0.314.5.0`. Patch `vX.10.0.314.4.1` becomes `vX.10.0.314.4.2`.
   - Release date is today.
   - Customer name and customer location come from **Client Name** and **Client Location**.
   - Enter the **target** RFR key, released by, approved by, and purpose of delivery.
6. Add Jira tickets, features, APIs, and mobile apps as needed.
7. Review the document checklist. It lists required documents, found files, and missing files. Downloaded Jira files are the source for this session. An upload overrides a selection.
8. Generate and download the ZIP. A missing required document or generation error marks the pack as a **draft**.
9. Open DQA review, submit the official form yourself, then approve posting the captured DQA ID to the target Jira issue.

If the DQA host cannot be resolved, connect to the Comviva VPN and use **Check DQA access in your browser**.

## Optional local reference documents

The portal downloads the last approved documents from Jira, so a local reference folder is not required for the browser flow.

The command-line builder can still use a sibling folder named `RFR-6705_attachments`, or `RFR_REFERENCE_DIR` if you set that variable. Those original files are never edited.

## Check documents from the local reference folder

Download the Jira documents once. After that, rebuild and inspect the generated files without opening the portal:

```bash
python3 rfr-package --reference
```

This reads `output_rfr/reference/docs` and the last release details saved from the portal, then writes the generated files to `output_rfr/check/`. Edit a file in the reference folder and run the same command again. Add `--dry-run` to print the plan only.

## Command-line package build

Copy `config/release_data.example.json` to `config/release_data.json` and fill every field. `release_date` uses `dd-mm-yyyy`. `release_type` is `minor`, `major`, `patch`, or `rcc`.

```bash
python3 rfr-package --config config/release_data.json --dry-run
python3 rfr-package --config config/release_data.json
```

The package is created at `output_rfr/<rfr_no>_<version_no>/`. An existing release folder is not overwritten.

## Stop the portal

In the terminal that is running `python3 rfr-package --web`, press `Ctrl+C`.
