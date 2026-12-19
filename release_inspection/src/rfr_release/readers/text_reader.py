from __future__ import annotations

from rfr_release.hits import HitCollector
from rfr_release.models import DocumentRecord
from rfr_release.patterns import heading_matches_change_section
from rfr_release.redact import redact_text


def inspect_text(record: DocumentRecord, payload: bytes) -> None:
    text = payload.decode("utf-8", errors="replace")
    hits = HitCollector()
    for line_number, line in enumerate(text.splitlines(), start=1):
        if line_number > 20000:
            record.notes.append("Text scan stopped after 20000 lines.")
            break
        if not line.strip():
            continue
        hits.add_text(f"line {line_number}", line)
        if heading_matches_change_section(line) and len(record.change_sections) < 30 and len(line.strip()) <= 160:
            record.change_sections.append(f"line {line_number}: {redact_text(line, limit=160)}")
    record.versions = hits.versions()
    record.dates = hits.dates()
    record.jira_keys = hits.jira_keys()
    record.labeled_fields = hits.labeled_fields
    record.notes.append("Read as text. The file was not modified.")
