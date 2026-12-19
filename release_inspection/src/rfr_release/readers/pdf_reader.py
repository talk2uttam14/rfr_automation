from __future__ import annotations

from typing import BinaryIO

from pypdf import PdfReader

from rfr_release.hits import HitCollector
from rfr_release.models import DocumentRecord
from rfr_release.patterns import heading_matches_change_section
from rfr_release.redact import redact_text


def inspect_pdf(record: DocumentRecord, source: BinaryIO) -> None:
    reader = PdfReader(source)
    if reader.is_encrypted:
        record.notes.append("The PDF is encrypted. Text was not extracted and the file was not modified.")
        record.editable = False
        return
    hits = HitCollector()
    page_count = len(reader.pages)
    record.notes.append(f"PDF page count: {page_count}. Text was extracted for inspection only.")
    for index, page in enumerate(reader.pages, start=1):
        if index > 400:
            record.notes.append("PDF text scan stopped after 400 pages.")
            break
        try:
            text = page.extract_text() or ""
        except Exception as error:  # noqa: BLE001 - one unreadable page should not hide the rest of the file.
            record.notes.append(f"Page {index} text could not be extracted: {type(error).__name__}.")
            continue
        if not text.strip():
            continue
        hits.add_text(f"page {index}", text)
        for line in text.splitlines():
            cleaned = line.strip()
            if cleaned and heading_matches_change_section(cleaned) and len(cleaned) <= 140:
                if len(record.change_sections) < 30:
                    record.change_sections.append(f"page {index}: {redact_text(cleaned, limit=160)}")
    record.versions = hits.versions()
    record.dates = hits.dates()
    record.jira_keys = hits.jira_keys()
    record.labeled_fields = hits.labeled_fields
    if not record.versions and not record.labeled_fields:
        record.notes.append("No release-version token was found in the extracted PDF text. The PDF may be image-based.")
