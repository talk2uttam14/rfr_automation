# RFR release document inspection

Phase 1 reads the supplied release documents and writes an inventory. It does not edit them, and it does not generate updated copies.

There is no `templates` directory in the supplied files. Put documents there if you add a template set later. Until then, point `--source` at the folder that contains the documents.

## Setup

Python 3.9 or newer:

```bash
cd release_automation
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Inspect

From `release_automation`, with the documents in the parent folder:

```bash
python -m rfr_release.cli inspect --source .. --output reports
```

Reports:

- `reports/document-inventory.md`
- `reports/document-inventory.json`

The report lists formats, page setup, headers, footers, tables, version tokens, dates, Jira keys, and candidate version-history tables. Locations are observations, not approved update mappings.

PDF files are extracted for text only. A PDF is not changed. If no `.docx` or `.xlsx` with the same file name is present, the inventory says that no editable source was found.

Passwords, usernames, email addresses, and URLs are removed from report snippets.

## Make a release copy

Originals are never changed. Each RFR is written to `output/RFR-<number>/` inside the source folder.

From `release_automation`:

```bash
python -m rfr_release.cli copy \
  --source .. \
  --rfr RFR-9999 \
  --version vX.10.0.314.4.1 \
  --type minor
```

`--type` is one of `minor`, `major`, `patch`, or `abandoned`.

The new files are written to `../output/RFR-9999/`, together with `RFR-9999.md`. For another release, change the three values:

```bash
python -m rfr_release.cli copy \
  --source .. \
  --rfr RFR-10001 \
  --version vX.10.0.400.0.0 \
  --type patch
```

That writes `../output/RFR-10001/`.

What the command does:

1. Copies the release notes, DOD workbook, impact analysis, readme, and version SQL files. A copied document is named `file_name_<release version>.extension`, for example `DOD_vX.10.0.314.4.1.xlsx`. `version.sql` and `version_rollback.sql` keep those names, and only the version text inside them changes. The RFR id is the output folder name.
2. Leaves a file unchanged when its located version and release type already match.
3. When they differ, replaces that current version text in the copy. `version.sql` also gets the release type.
4. Adds one new row at the top of the software release notes history. The previous version row stays. The new row's date is today, written as `dd-mm-yyyy` (for example `24-11-2026`). Pass `--date` to use a different date.
5. Reads `release-readme.md` and reuses Released by, Approved by, Project Name, Client name, and Client location. Each run updates that file's RFR number, version, and date.
6. Does not edit PDF files.

Check `output/RFR-9999/RFR-9999.md` before using the copies.
