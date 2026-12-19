from __future__ import annotations

import io
from typing import BinaryIO

from docx import Document
from docx.document import Document as DocumentObject
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

from rfr_release.hits import HitCollector
from rfr_release.models import DocumentRecord, PageSetup
from rfr_release.patterns import RELEASE_VERSION_RE, heading_matches_change_section
from rfr_release.readers.common import inches, observe_table
from rfr_release.redact import redact_text


def inspect_docx(record: DocumentRecord, source: BinaryIO) -> None:
    document = Document(source)
    hits = HitCollector()
    record.page_setup = [_page_setup(index, section) for index, section in enumerate(document.sections, start=1)]
    for index, section in enumerate(document.sections, start=1):
        _walk_story(f"section {index} header", section.header, hits, record)
        _walk_story(f"section {index} footer", section.footer, hits, record)
        if section.different_first_page_header_footer:
            _walk_story(f"section {index} first header", section.first_page_header, hits, record)
            _walk_story(f"section {index} first footer", section.first_page_footer, hits, record)
    for index, paragraph in enumerate(document.paragraphs, start=1):
        location = f"body paragraph {index}"
        _consume_paragraph(location, paragraph, hits, record)
    for index, table in enumerate(document.tables, start=1):
        _consume_table(f"body table {index}", table, hits, record)
    _scan_text_boxes(document, hits)
    _finish(record, hits)
    record.notes.append("Opened read-only with python-docx. The file was not saved.")


def _page_setup(index: int, section: object) -> PageSetup:
    margins = {
        "top": inches(getattr(section, "top_margin", None)),
        "bottom": inches(getattr(section, "bottom_margin", None)),
        "left": inches(getattr(section, "left_margin", None)),
        "right": inches(getattr(section, "right_margin", None)),
    }
    return PageSetup(
        section=index,
        page_width_inches=inches(getattr(section, "page_width", None)),
        page_height_inches=inches(getattr(section, "page_height", None)),
        margins_inches=margins,
    )


def _walk_story(kind: str, story: object, hits: HitCollector, record: DocumentRecord) -> None:
    paragraphs = getattr(story, "paragraphs", [])
    texts = [redact_text(paragraph.text) for paragraph in paragraphs if paragraph.text.strip()]
    if texts:
        if "header" in kind:
            record.headers.extend(f"{kind}: {text}" for text in texts[:6])
        else:
            record.footers.extend(f"{kind}: {text}" for text in texts[:6])
    for index, paragraph in enumerate(paragraphs, start=1):
        _consume_paragraph(f"{kind} paragraph {index}", paragraph, hits, record)
    for index, table in enumerate(getattr(story, "tables", []), start=1):
        _consume_table(f"{kind} table {index}", table, hits, record)


def _consume_paragraph(location: str, paragraph: Paragraph, hits: HitCollector, record: DocumentRecord) -> None:
    text = paragraph.text or ""
    if not text.strip():
        return
    hits.add_text(location, text)
    style = paragraph.style.name if paragraph.style is not None else ""
    if style.lower().startswith("heading") or style.lower() == "title":
        heading = redact_text(text, limit=160)
        if len(record.headings) < 80:
            record.headings.append(f"{location} [{style}]: {heading}")
        if heading_matches_change_section(text) and len(record.change_sections) < 40:
            record.change_sections.append(f"{location}: {heading}")
    if _version_is_split_across_runs(paragraph):
        record.split_run_version_count += 1


def _consume_table(location: str, table: Table, hits: HitCollector, record: DocumentRecord) -> None:
    rows: list[list[str]] = []
    for row_index, row in enumerate(table.rows, start=1):
        values: list[str] = []
        for column_index, cell in enumerate(row.cells, start=1):
            value = cell.text or ""
            values.append(value)
            if value.strip():
                hits.add_text(f"{location} R{row_index}C{column_index}", value)
        rows.append(values)
    if len(record.tables) < 60:
        record.tables.append(observe_table(location, rows))
    elif not any(note.startswith("Additional tables") for note in record.notes):
        record.notes.append("Additional tables after the first 60 were scanned for tokens but are not listed individually.")


def _scan_text_boxes(document: DocumentObject, hits: HitCollector) -> None:
    for index, box in enumerate(document.element.iter(qn("w:txbxContent")), start=1):
        text = "".join(node.text or "" for node in box.iter(qn("w:t")))
        hits.add_text(f"text box {index}", text)


def _version_is_split_across_runs(paragraph: Paragraph) -> bool:
    match = RELEASE_VERSION_RE.search(paragraph.text or "")
    if match is None:
        return False
    token = match.group(0)
    return not any(token in (run.text or "") for run in paragraph.runs)


def _finish(record: DocumentRecord, hits: HitCollector) -> None:
    record.versions = hits.versions()
    record.dates = hits.dates()
    record.jira_keys = hits.jira_keys()
    record.labeled_fields = hits.labeled_fields
    if hits.omitted_versions or hits.omitted_dates or hits.omitted_jira:
        record.notes.append(
            "Token lists are capped. "
            f"Omitted extra versions={hits.omitted_versions}, dates={hits.omitted_dates}, Jira keys={hits.omitted_jira}."
        )


def open_docx_bytes(payload: bytes) -> io.BytesIO:
    return io.BytesIO(payload)
