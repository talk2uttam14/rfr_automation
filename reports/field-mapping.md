# Release field mapping

Inspection date: 25-11-2026. Original files were not modified.

There is no `templates/` directory. The reference files are in the workspace root. The automation reads that folder through `--templates` and never writes back into it.

The requested names and the files that are actually present:

| Requested | Actual | Action |
| --- | --- | --- |
| Comviva_OAM_vX.10.0.314.4.0.docx | Present | Copy. Do not rename unless the filename contains `previous_version`. |
| DOD_vX.10.0.314.4.0.xlsx | Present | Copy and rename with `version_no`. |
| FSD.docx | Present | Copy. Keep the filename. |
| Impact Analysis Document_vX.10.0.324.4.0.xlsx | Present. Filename version is `vX.10.0.324.4.0`, body version is `vX.10.0.314.4.0`. | Do not rename until `filename_overrides` confirms an output name. |
| Installation_Manuals_vX.10.0.314.4.0.docx | Not a file. Directory with two Word manuals and two PDFs. | Copy the two `.docx` manuals. PDFs are not edited. |
| readme.vX10.0.314.4.0.docx | Not present. `readme.vX10.0.314.4.0.md` is present. | Update the Markdown file and keep the `.md` extension. |
| RTM_vX.10.0.314.4.0.xlsx | Present | Copy and rename. Body has no product version token. |
| Software_Release_Notes_vX.10.0.314.4.0.docx | Present | Copy, rename, update the active release, insert a history row. |
| SpecialInstructionsToCMTeam.txt | Present, UTF-8, CRLF | Replace only the active version token. Credential lines are not printed or edited. |
| version_rollback.sql | Present | Copy unchanged unless `approve_sql_version_replacement` is true. |

## Where release fields exist

Values below are locations, not a list of people.

### Software Release Notes

- History table in `word/document.xml`, 3 columns, newest row first: `Release version`, `Release Date`, `Description of the release`.
- The newest row carries the active version and date. Older rows, including abandoned releases, must stay.
- The new row is inserted under the header so the newest-first order stays intact. A row at the bottom would look like the oldest release.
- The table has no columns for RFR, release type, project, people, or Jira. Those values are added inside the new description cell. No column is added.
- The active version also appears on the cover, where it is split across runs (`X.10.0.314.` + `4` + `.0`), and in the current-release paragraph and script names.
- Historical versions such as `VX.10.0.314.3.0` and `VX.10.0.314.1.40` must not be replaced.
- The active release date outside the history table is updated. Other dates in the history table stay.
- No labeled RFR, released-by, approved-by, project, customer, or build field was found. Those are reported as not found rather than inserted into unrelated paragraphs.

### DOD workbook

Sheet `DoD - Project Engg`:

- `B5` Version, active product version.
- `B6` Date, current release date. Updated from `release_date`.
- `A2/B2` Client Name, from `customer_name`.
- `A3/B3` Country, from `customer_location`.
- `A7/B7` Prepared By, from `released_by`.
- `A8/B8` Approved By, from `approved_by`.
- `B4` Product Name is the platform name, not the project name. It is not overwritten.
- `B1` contains the words "version 1.0" for the checklist template. It is not a product version.
- `E12` mentions the word RFR in a sentence. That sentence is not rewritten.
- Sheet2 and Sheet3 are empty. There is no release-history table.

### Impact Analysis

- Filename version `324` does not match the body version `314`. This is logged and left unchanged until `filename_overrides` supplies an output filename.
- Sheet `Version History`, row 4 headers: Version, Date, Author, Reviewed by, Approved by. Row 5 is the active product release.
- A new row is added under row 5. Row 5 is not overwritten.
- Sheet `IA Form` cell `A4` is the active release title and is updated.
- `C7` holds one existing Jira id for the current analysis. It is not replaced with the new ticket list, because that would remove the recorded analysis. The new tickets are reported for manual review.
- Footer text "Company Confidential" is not a release field.

### OAM manual

- The product token in the body is `10.0.314.4.0` / `v10.0.314.4`, not `vX.10.0.314.4.0`.
- It is not automatically changed, because it is a different spelling from `previous_version`.
- The table whose header contains `Release Version` is an event catalog, not the product release history. No row is added.
- Dates in this document belong to events and examples. They are not the release date.

### FSD

- No product version token.
- Table 0 is a document revision table (`Version Number`, `Date`, `Description of Changes`) with document revisions, not product releases. It is preserved and not appended.

### Installation manuals

- `Comviva_mobiquityPay vX.10.0.314.4.0_K8s Installation Manual.docx`
- `Comviva_mobiquityPay_vX.10.0.314.4.0_VM_Based.docx`
- The product version was not found in the document body, including text inspected from `word/document.xml`. Filenames are renamed. Body fields are reported as not found.
- PDF copies in the same folder are not part of the editable package.

### RTM

- `I1` is the column title `Release Version`. `I2` is `-`, not a product version.
- `M1` is the column title `Product Version`. `M2` is a product label, not `previous_version`.
- The sheet is a matrix of existing requirement ids. Those ids are historical and are not replaced.
- No product-version cell was found to update.

### Readme Markdown

- `Product Version` and ten packing-list references use the active version.
- `Date of release` uses the active release date.
- One Jira id is present. It is reported and not deleted.
- No released-by, approved-by, project, customer, location, release-type, purpose, or build field is labeled. Those are reported as not found.

### Special instructions

- One URL contains the active version path and can be updated.
- Lines that carry credentials are skipped and are not copied into logs or reports.

### Rollback SQL

- One statement sets `VERSION_NAME` to the active version.
- The file is copied byte for byte unless the JSON sets `approve_sql_version_replacement` to true. That option replaces only the quoted version literal.

## Fields that need manual review

- OAM version spelling (`v10` versus `vX`).
- Impact Analysis filename `324` versus body `314`.
- Impact Analysis `C7` Jira id.
- FSD document revisions.
- RTM requirement matrix.
- Installation-manual body, where the version token was not found.
- Rollback SQL, until replacement is explicitly approved.
- Release fields with no labeled location: RFR number, purpose, release type, and build names outside the new history description.
