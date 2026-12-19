from __future__ import annotations

from typing import BinaryIO

from openpyxl import load_workbook
from openpyxl.worksheet.worksheet import Worksheet

from rfr_release.hits import HitCollector
from rfr_release.models import DocumentRecord
from rfr_release.patterns import heading_matches_change_section
from rfr_release.readers.common import observe_table, preview_cells
from rfr_release.redact import redact_text


def inspect_xlsx(record: DocumentRecord, source: BinaryIO) -> None:
    workbook = load_workbook(source, read_only=False, data_only=False)
    try:
        hits = HitCollector()
        for sheet in workbook.worksheets:
            _inspect_sheet(sheet, hits, record)
        record.versions = hits.versions()
        record.dates = hits.dates()
        record.jira_keys = hits.jira_keys()
        record.labeled_fields = hits.labeled_fields
        if hits.omitted_versions or hits.omitted_dates or hits.omitted_jira:
            record.notes.append(
                "Token lists are capped. "
                f"Omitted extra versions={hits.omitted_versions}, dates={hits.omitted_dates}, Jira keys={hits.omitted_jira}."
            )
        record.notes.append("Opened read-only with openpyxl. The workbook was not saved.")
    finally:
        workbook.close()


def _inspect_sheet(sheet: Worksheet, hits: HitCollector, record: DocumentRecord) -> None:
    rows: list[list[str]] = []
    last_values: list[str] = []
    non_empty = 0
    for row_index, row in enumerate(sheet.iter_rows(values_only=True), start=1):
        if row_index > 8000:
            record.notes.append(f"Sheet {sheet.title!r} was scanned through row 8000 only.")
            break
        values = ["" if value is None else str(value) for value in row]
        if not any(value.strip() for value in values):
            continue
        non_empty += 1
        last_values = values
        if len(rows) < 40:
            rows.append(values)
        for column_index, value in enumerate(values, start=1):
            if not value.strip():
                continue
            location = f"sheet {sheet.title} R{row_index}C{column_index}"
            hits.add_text(location, value)
            if row_index <= 30 and heading_matches_change_section(value) and len(record.change_sections) < 40:
                record.change_sections.append(f"{location}: {redact_text(value, limit=160)}")
    if rows and len(record.tables) < 60:
        observed = observe_table(f"sheet {sheet.title}", rows)
        observed.rows = non_empty
        observed.last_row_preview = preview_cells(last_values[:8], observed.header)
        record.tables.append(observed)
    if sheet.merged_cells.ranges:
        record.notes.append(f"Sheet {sheet.title!r} has {len(sheet.merged_cells.ranges)} merged range(s).")
