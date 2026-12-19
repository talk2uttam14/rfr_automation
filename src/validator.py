"""Change records and post-save checks."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path

from openpyxl import Workbook, load_workbook

STATUSES = {"UPDATED", "NOT FOUND", "MANUAL REVIEW", "SKIPPED", "VALIDATED", "ERROR"}


@dataclass
class Change:
    file_name: str
    document_type: str
    field: str
    old_value: str
    new_value: str
    location: str
    status: str
    remarks: str

    def __post_init__(self) -> None:
        if self.status not in STATUSES:
            raise ValueError(f"Unknown status {self.status}")


def write_validation_report(path: Path, changes: list[Change]) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Validation"
    headers = [
        "File Name",
        "Document Type",
        "Field",
        "Old Value",
        "New Value",
        "Location",
        "Status",
        "Remarks",
    ]
    sheet.append(headers)
    for change in changes:
        row = asdict(change)
        sheet.append([row[key] for key in (
            "file_name",
            "document_type",
            "field",
            "old_value",
            "new_value",
            "location",
            "status",
            "remarks",
        )])
        for cell in sheet[sheet.max_row]:
            if cell.data_type == "f":
                cell.data_type = "s"
    summary = workbook.create_sheet("Summary")
    files = {item.file_name for item in changes}
    failed = {item.file_name for item in changes if item.status == "ERROR"}
    counts = {status: sum(1 for item in changes if item.status == status) for status in sorted(STATUSES)}
    summary.append(["Item", "Count"])
    summary.append(["Total files processed", len(files)])
    summary.append(["Successful files", len(files - failed)])
    summary.append(["Failed files", len(failed)])
    for status, count in counts.items():
        summary.append([status, count])
    warnings = [
        item.remarks
        for item in changes
        if item.status in {"MANUAL REVIEW", "NOT FOUND"} and "format" in item.remarks.lower()
    ]
    summary.append(["Formatting preservation warnings", len(warnings)])
    path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(path)
    workbook.close()


def document_reopens(path: Path) -> bool:
    suffix = path.suffix.casefold()
    try:
        if suffix == ".docx":
            from docx import Document

            Document(path)
            return True
        if suffix == ".xlsx":
            workbook = load_workbook(path, read_only=True)
            workbook.close()
            return True
        path.read_bytes()
        return True
    except Exception:
        return False


def _contains_update(path: Path, expected: str) -> bool:
    if text_contains(path, expected):
        return True
    lines = [line.strip() for line in expected.splitlines() if line.strip()]
    if len(lines) > 1 and all(text_contains(path, line) for line in lines):
        return True
    from version_manager import version_forms

    return any(text_contains(path, form) for form, _ in version_forms(expected, expected) if form != expected)


def text_contains(path: Path, expected: str) -> bool:
    if not expected:
        return False
    suffix = path.suffix.casefold()
    if suffix in {".md", ".txt", ".sql"}:
        return expected in path.read_text(encoding="utf-8", errors="replace")
    if suffix == ".docx":
        import zipfile
        from xml.etree import ElementTree as ET

        word = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t"
        try:
            archive = zipfile.ZipFile(path)
        except zipfile.BadZipFile:
            return False
        with archive:
            for name in archive.namelist():
                if name.startswith("word/") and name.endswith(".xml"):
                    root = ET.fromstring(archive.read(name))
                    if expected in "".join(node.text or "" for node in root.iter(word)):
                        return True
        return False
    if suffix == ".xlsx":
        workbook = load_workbook(path, read_only=True, data_only=False)
        try:
            for sheet in workbook.worksheets:
                for row in sheet.iter_rows(values_only=True):
                    if any(expected in str(value) for value in row if value is not None):
                        return True
        finally:
            workbook.close()
        return False
    return False


def confirm_updates(changes: list[Change], output_dir: Path) -> list[Change]:
    """Mark UPDATED only when the saved file reopens and contains the new value."""
    confirmed: list[Change] = []
    for change in changes:
        if change.status != "UPDATED":
            confirmed.append(change)
            continue
        path = output_dir / change.file_name
        if not path.is_file():
            confirmed.append(_rewrite(change, "ERROR", "Output file is missing after save."))
            continue
        if not document_reopens(path):
            confirmed.append(_rewrite(change, "ERROR", "Saved file could not be reopened."))
            continue
        if change.new_value and not _contains_update(path, change.new_value):
            confirmed.append(_rewrite(change, "ERROR", "Saved file does not contain the new value."))
            continue
        confirmed.append(_rewrite(change, "UPDATED", change.remarks or "Reopened and the new value is present."))
    return confirmed


def _rewrite(change: Change, status: str, remarks: str) -> Change:
    return Change(
        change.file_name,
        change.document_type,
        change.field,
        change.old_value,
        change.new_value,
        change.location,
        status,
        remarks,
    )
