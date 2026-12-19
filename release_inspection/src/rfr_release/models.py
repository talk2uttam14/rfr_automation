from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class LocatedValue:
    value: str
    locations: list[str] = field(default_factory=list)
    count: int = 0


@dataclass
class LabeledField:
    label: str
    value: str
    location: str


@dataclass
class TableObservation:
    location: str
    rows: int
    columns: int
    header: list[str]
    history_candidate: bool
    versions: list[str]
    dates: list[str]
    row_samples: list[str]
    last_row_preview: list[str]


@dataclass
class PageSetup:
    section: int
    page_width_inches: float | None
    page_height_inches: float | None
    margins_inches: dict[str, float | None]


@dataclass
class DocumentRecord:
    name: str
    path: str
    container: str | None
    format: str
    size_bytes: int
    sha256: str
    editable: bool
    editable_source: str | None
    role: str
    page_setup: list[PageSetup] = field(default_factory=list)
    headers: list[str] = field(default_factory=list)
    footers: list[str] = field(default_factory=list)
    headings: list[str] = field(default_factory=list)
    tables: list[TableObservation] = field(default_factory=list)
    versions: list[LocatedValue] = field(default_factory=list)
    dates: list[LocatedValue] = field(default_factory=list)
    jira_keys: list[LocatedValue] = field(default_factory=list)
    labeled_fields: list[LabeledField] = field(default_factory=list)
    change_sections: list[str] = field(default_factory=list)
    split_run_version_count: int = 0
    notes: list[str] = field(default_factory=list)
    error: str | None = None


@dataclass
class Inventory:
    source: str
    templates_directory_present: bool
    documents: list[DocumentRecord] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
