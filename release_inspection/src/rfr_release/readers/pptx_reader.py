from __future__ import annotations

from typing import BinaryIO

from pptx import Presentation

from rfr_release.hits import HitCollector
from rfr_release.models import DocumentRecord
from rfr_release.redact import redact_text


def inspect_pptx(record: DocumentRecord, source: BinaryIO) -> None:
    presentation = Presentation(source)
    hits = HitCollector()
    width = presentation.slide_width
    height = presentation.slide_height
    record.notes.append(
        f"Slide size EMU width={width} height={height}. Opened read-only with python-pptx. The file was not saved."
    )
    for slide_index, slide in enumerate(presentation.slides, start=1):
        for shape_index, shape in enumerate(slide.shapes, start=1):
            if not getattr(shape, "has_text_frame", False):
                continue
            for paragraph_index, paragraph in enumerate(shape.text_frame.paragraphs, start=1):
                text = paragraph.text or ""
                if text.strip():
                    hits.add_text(f"slide {slide_index} shape {shape_index} paragraph {paragraph_index}", text)
                    if slide_index <= 5 and len(record.headings) < 80:
                        record.headings.append(f"slide {slide_index}: {redact_text(text, limit=160)}")
    record.versions = hits.versions()
    record.dates = hits.dates()
    record.jira_keys = hits.jira_keys()
    record.labeled_fields = hits.labeled_fields
