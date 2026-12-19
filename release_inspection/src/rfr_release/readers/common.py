from __future__ import annotations

import re

from rfr_release.models import TableObservation
from rfr_release.patterns import RELEASE_DATE_RE, RELEASE_VERSION_RE, is_history_header, unique_matches
from rfr_release.redact import redact_text

_SENSITIVE_RE = re.compile(r"password|passwd|pswd|secret|credential|\bpin\b", re.IGNORECASE)


def preview_cells(cells: list[str], header: list[str] | None = None) -> list[str]:
    context = [*cells, *(header or [])]
    if any(_SENSITIVE_RE.search(cell or "") for cell in context):
        return ["[omitted]"]
    return [redact_text(cell, limit=80) for cell in cells]


def observe_table(location: str, rows: list[list[str]]) -> TableObservation:
    header = rows[0][:8] if rows else []
    versions: list[str] = []
    dates: list[str] = []
    seen_versions: set[str] = set()
    seen_dates: set[str] = set()
    for row in rows:
        for cell in row:
            for version in unique_matches(RELEASE_VERSION_RE, cell):
                key = version.casefold()
                if key not in seen_versions:
                    seen_versions.add(key)
                    versions.append(version)
            for date in unique_matches(RELEASE_DATE_RE, cell):
                key = date.casefold()
                if key not in seen_dates:
                    seen_dates.add(key)
                    dates.append(date)
    last = rows[-1][:8] if len(rows) > 1 else []
    column_count = max((len(row) for row in rows), default=0)
    history = is_history_header(header)
    samples: list[str] = []
    if history:
        for row in rows[1:6]:
            samples.append(" | ".join(preview_cells(row[:4], header)))
    return TableObservation(
        location=location,
        rows=len(rows),
        columns=column_count,
        header=[redact_text(cell, limit=80) for cell in header],
        history_candidate=history,
        versions=versions[:20],
        dates=dates[:20],
        row_samples=samples,
        last_row_preview=preview_cells(last, header),
    )


def inches(emu: int | None) -> float | None:
    if emu is None:
        return None
    return round(emu / 914400, 3)
