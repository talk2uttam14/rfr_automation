from __future__ import annotations

import hashlib
import re
import shutil
import zipfile
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from xml.etree import ElementTree as ET

WORD_TEXT = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t"
WORD_ROW = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tr"
WORD_CELL = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tc"
WORD_TABLE = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tbl"
RELEASE_README = "release-readme.md"
README_FIELDS = (
    "RFR no",
    "Version no",
    "Released by",
    "Approved by",
    "date",
    "Project Name",
    "Client name",
    "Client location",
)
DOD_FIELD_LABELS = {
    "client name": "Client name",
    "country": "Client location",
    "prepared by": "Released by",
    "approved by": "Approved by",
}

RELEASE_TYPES = {
    "minor": "MINOR",
    "major": "MAJOR",
    "patch": "PATCH",
    "abandoned": "ABANDONED",
    "abandone": "ABANDONED",
}

# Documents whose inspected body already contains the supplied release version.
# PDFs are not copied because they are not edited. Credential notes are excluded.
EXACT_COPY_FILES = (
    "Software_Release_Notes_vX.10.0.314.4.0.docx",
    "DOD_vX.10.0.314.4.0.xlsx",
    "Impact Analysis Document_vX.10.0.324.4.0.xlsx",
    "readme.vX10.0.314.4.0 (3fad046b-75d3-444d-8ef4-007dc9f44551).md",
    "version.sql",
    "version_rollback.sql",
)


@dataclass
class CopyResult:
    source: str
    output_name: str
    sha256: str
    exact_bytes: bool
    source_unchanged: bool
    version_present: bool
    release_type_present: bool | None
    notes: list[str] = field(default_factory=list)


def normalize_release_type(value: str) -> str:
    key = value.strip().casefold()
    if key not in RELEASE_TYPES:
        allowed = "minor, major, patch, abandoned"
        raise ValueError(f"Release type must be one of: {allowed}.")
    return RELEASE_TYPES[key]


def replace_token_in_docx(path: Path, old: str, new: str) -> int:
    """Replace the current version in Word text without rebuilding run formatting.

    A version split across consecutive runs is updated in place. A different
    version, including older history rows, is left unchanged.
    """
    if not old or old == new or not zipfile.is_zipfile(path):
        return 0
    count = 0
    written: list[tuple[zipfile.ZipInfo, bytes]] = []
    with zipfile.ZipFile(path, "r") as source:
        for info in source.infolist():
            payload = source.read(info.filename)
            if info.filename.startswith("word/") and info.filename.endswith(".xml"):
                payload, replaced = _replace_word_text(payload, old, new)
                count += replaced
            written.append((info, payload))
    if count == 0:
        return 0
    temporary = path.with_suffix(path.suffix + ".tmp")
    with zipfile.ZipFile(temporary, "w") as target:
        for info, payload in written:
            target.writestr(info, payload)
    temporary.replace(path)
    return count


def create_exact_release_copy(
    source_root: Path,
    rfr_id: str,
    version: str,
    release_type: str,
    release_date: str | None = None,
) -> list[CopyResult]:
    if not rfr_id.startswith("RFR-") or not rfr_id[4:].isdigit():
        raise ValueError("RFR id must look like RFR-9999.")
    sql_type = normalize_release_type(release_type)
    release_date = _release_date(release_date)
    details = _release_details(source_root, rfr_id, version, release_date)
    current_version, current_type = _read_sql_release(source_root / "version.sql")
    old_date = _read_history_date(source_root / "Software_Release_Notes_vX.10.0.314.4.0.docx")
    output_dir = source_root / "output" / rfr_id
    output_dir.mkdir(parents=True, exist_ok=True)
    results: list[CopyResult] = []
    for name in EXACT_COPY_FILES:
        source = source_root / name
        if not source.is_file():
            results.append(
                CopyResult(
                    source=name,
                    output_name="",
                    sha256="",
                    exact_bytes=False,
                    source_unchanged=True,
                    version_present=False,
                    release_type_present=None,
                    notes=["Source file was not found. No copy was created."],
                )
            )
            continue
        before = _sha256(source)
        output_name = _output_name(name, version)
        destination = output_dir / output_name
        if destination.resolve() == source.resolve():
            raise ValueError(f"Refusing to overwrite the source file {source.name}.")
        shutil.copy2(source, destination)
        notes = _update_copy(
            destination,
            current_version,
            current_type,
            version,
            sql_type,
            old_date,
            release_date,
            details,
        )
        text = _readable_text(destination)
        version_present = version in text
        type_present = sql_type in text if destination.suffix.casefold() == ".sql" and "VERSION_TYPE" in text else None
        if destination.suffix.casefold() == ".sql" and "VERSION_TYPE" not in text:
            notes.append("This SQL file has no VERSION_TYPE field, so the release type was not added.")
        results.append(
            CopyResult(
                source=name,
                output_name=output_name,
                sha256=_sha256(destination),
                exact_bytes=_sha256(destination) == before,
                source_unchanged=_sha256(source) == before,
                version_present=version_present,
                release_type_present=type_present,
                notes=notes,
            )
        )
    _write_release_readme(output_dir / RELEASE_README, details)
    _write_release_readme(source_root / RELEASE_README, details)
    _write_record(output_dir, rfr_id, version, sql_type, results)
    _remove_stale_copies(output_dir, rfr_id, results)
    return results


def _update_copy(
    path: Path,
    current_version: str | None,
    current_type: str | None,
    version: str,
    sql_type: str,
    old_date: str | None = None,
    release_date: str | None = None,
    details: dict[str, str] | None = None,
) -> list[str]:
    """Update a copy only when the requested version or release type differs."""
    if current_version is None or current_type is None:
        return ["version.sql did not have one version and one release type. This copy was not changed."]
    if current_version == version and current_type == sql_type:
        return ["The located version and release type already match. The copy was not rewritten."]
    suffix = path.suffix.casefold()
    if suffix == ".sql" and "VERSION_TYPE" in path.read_text(encoding="utf-8", errors="replace"):
        return _update_version_sql(path, version, sql_type)
    if suffix in {".sql", ".md", ".txt"}:
        changed = _replace_text(path, current_version, version)
        changed += _replace_date_text(path, old_date, release_date)
        if changed:
            return [f"Replaced the current version or release date in {changed} place(s)."]
        return ["The current version string was not in this file. It was not changed."]
    if suffix == ".docx":
        return _update_release_notes(path, current_version, version, old_date, release_date)
    if suffix == ".xlsx":
        changed = _replace_xlsx(path, current_version, version)
        changed += _replace_xlsx_dates(path, old_date, release_date)
        changed += _apply_release_fields(path, details)
        if changed:
            return [f"Updated {changed} cell(s) in this workbook."]
        return ["The current version string was not in this workbook. It was not changed."]
    return ["This format was copied and not edited."]


def _read_sql_release(path: Path) -> tuple[str | None, str | None]:
    if not path.is_file():
        return None, None
    text = path.read_text(encoding="utf-8", errors="replace")
    versions = re.findall(r"''([^']+)''", text)
    types = re.findall(r"'(MINOR|MAJOR|PATCH|ABANDONED)'", text)
    if len(versions) != 1 or len(types) != 1:
        return None, None
    return versions[0], types[0]


def _update_version_sql(path: Path, version: str, sql_type: str) -> list[str]:
    text = path.read_text(encoding="utf-8")
    versions = re.findall(r"''([^']+)''", text)
    types = re.findall(r"'(MINOR|MAJOR|PATCH|ABANDONED)'", text)
    if len(versions) != 1 or len(types) != 1:
        return ["version.sql did not have one version and one release type. It was not changed."]
    if versions[0] == version and types[0] == sql_type:
        return ["The located version and release type already match. The copy was not rewritten."]
    updated = text.replace(f"''{versions[0]}''", f"''{version}''", 1).replace(f"'{types[0]}'", f"'{sql_type}'", 1)
    path.write_text(updated, encoding="utf-8")
    return [f"Set VERSION_NAME to {version} and VERSION_TYPE to {sql_type}."]


def _replace_text(path: Path, old: str, new: str) -> int:
    if old == new:
        return 0
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count == 0:
        return 0
    path.write_text(text.replace(old, new), encoding="utf-8")
    return count


def _replace_xlsx(path: Path, old: str, new: str) -> int:
    if old == new or not zipfile.is_zipfile(path):
        return 0
    from openpyxl import load_workbook

    workbook = load_workbook(path)
    count = 0
    try:
        for sheet in workbook.worksheets:
            for row in sheet.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and old in cell.value:
                        cell.value = cell.value.replace(old, new)
                        count += 1
        if count:
            workbook.save(path)
    finally:
        workbook.close()
    return count


def _replace_word_text(payload: bytes, old: str, new: str, skip: set[int] | None = None) -> tuple[bytes, int]:
    try:
        root = ET.fromstring(payload)
    except ET.ParseError:
        return payload, 0
    count = _replace_in_root(root, old, new, skip)
    if count == 0:
        return payload, 0
    return ET.tostring(root, encoding="utf-8", xml_declaration=True), count


def _replace_in_root(root: ET.Element, old: str, new: str, skip: set[int] | None = None) -> int:
    nodes = list(root.iter(WORD_TEXT))
    count = 0
    for old_token, new_token in _version_forms(old, new):
        count += _replace_tokens(nodes, old_token, new_token, skip)
    return count


def _replace_tokens(nodes: list[ET.Element], old: str, new: str, skip: set[int] | None = None) -> int:
    if not old or old == new:
        return 0
    count = 0
    for node in nodes:
        if skip and id(node) in skip:
            continue
        if node.text and old in node.text:
            node.text = node.text.replace(old, new)
            count += 1
    count += _replace_exact_split(nodes, old, new, skip)
    return count


def _version_forms(old: str, new: str) -> list[tuple[str, str]]:
    forms = [(old, new)]
    if old.startswith("v") and new.startswith("v") and len(old) > 1 and len(new) > 1:
        forms.append((old[1:], new[1:]))
    return forms


def _replace_exact_split(
    nodes: list[ET.Element],
    old: str,
    new: str,
    skip: set[int] | None = None,
) -> int:
    """Update consecutive runs only when they join to exactly the current version."""
    if not old or old == new:
        return 0
    count = 0
    index = 0
    while index < len(nodes):
        combined = ""
        pieces: list[ET.Element] = []
        cursor = index
        while cursor < len(nodes) and len(combined) < len(old):
            if skip and id(nodes[cursor]) in skip:
                break
            text = nodes[cursor].text or ""
            if not text or not old.startswith(combined + text):
                break
            combined += text
            pieces.append(nodes[cursor])
            cursor += 1
            if combined == old:
                break
        if combined == old and len(pieces) > 1:
            _write_split(pieces, new)
            count += 1
            index = cursor
            continue
        index += 1
    return count


def _write_split(pieces: list[ET.Element], new: str) -> None:
    lengths = [len(node.text or "") for node in pieces]
    if sum(lengths) == len(new):
        start = 0
        for node, length in zip(pieces, lengths):
            node.text = new[start : start + length]
            start += length
        return
    pieces[0].text = new
    for node in pieces[1:]:
        node.text = ""


def _release_date(value: str | None) -> str:
    if value is None or not value.strip():
        return date.today().strftime("%d-%m-%Y")
    text = value.strip()
    if not re.fullmatch(r"\d{2}-\d{2}-\d{4}", text):
        raise ValueError("Release date must use dd-mm-yyyy, for example 24-11-2026.")
    return text


def _release_details(source_root: Path, rfr_id: str, version: str, release_date: str) -> dict[str, str]:
    details = _load_release_readme(source_root / RELEASE_README)
    _seed_release_details(source_root, details)
    details["RFR no"] = rfr_id
    details["Version no"] = version
    details["date"] = release_date
    return details


def _load_release_readme(path: Path) -> dict[str, str]:
    details = {label: "" for label in README_FIELDS}
    if not path.is_file():
        return details
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ":" not in line:
            continue
        label, value = line.split(":", 1)
        canonical = _canonical_readme_label(label.strip())
        if canonical:
            details[canonical] = value.strip()
    return details


def _canonical_readme_label(label: str) -> str | None:
    key = label.casefold().replace("relased", "released")
    for field in README_FIELDS:
        if field.casefold() == key:
            return field
    return None


def _seed_release_details(source_root: Path, details: dict[str, str]) -> None:
    dod = source_root / "DOD_vX.10.0.314.4.0.xlsx"
    if dod.is_file() and zipfile.is_zipfile(dod):
        labels = _labeled_sheet_values(dod)
        if not details["Client name"]:
            details["Client name"] = labels.get("client name", "")
        if not details["Client location"]:
            details["Client location"] = labels.get("country", "")
        if not details["Released by"]:
            details["Released by"] = labels.get("prepared by", "")
        if not details["Approved by"]:
            details["Approved by"] = labels.get("approved by", "")
    if details["Project Name"]:
        return
    for path in source_root.glob("readme.vX*.md"):
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            if "product name" in line.casefold() and ":" in line:
                details["Project Name"] = line.split(":", 1)[1].strip()
                return


def _labeled_sheet_values(path: Path) -> dict[str, str]:
    from openpyxl import load_workbook

    found: dict[str, str] = {}
    workbook = load_workbook(path, read_only=True, data_only=False)
    try:
        for sheet in workbook.worksheets:
            for row in sheet.iter_rows(max_col=2, values_only=True):
                label = "" if row[0] is None else str(row[0]).strip()
                value = "" if len(row) < 2 or row[1] is None else str(row[1]).strip()
                if label and value:
                    found[label.casefold()] = value
    finally:
        workbook.close()
    return found


def _write_release_readme(path: Path, details: dict[str, str]) -> None:
    lines = [f"{label}: {details.get(label, '')}" for label in README_FIELDS]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _read_history_date(path: Path) -> str | None:
    if not path.is_file() or not zipfile.is_zipfile(path):
        return None
    with zipfile.ZipFile(path) as archive:
        if "word/document.xml" not in archive.namelist():
            return None
        root = ET.fromstring(archive.read("word/document.xml"))
    for table in root.iter(WORD_TABLE):
        rows = list(table.findall(WORD_ROW))
        if len(rows) < 2 or not _is_release_history(rows[0]):
            continue
        cells = list(rows[1].findall(WORD_CELL))
        if len(cells) < 2:
            return None
        return _cell_text(cells[1]) or None
    return None


def _update_release_notes(
    path: Path,
    old_version: str,
    new_version: str,
    old_date: str | None,
    release_date: str | None,
) -> list[str]:
    if not zipfile.is_zipfile(path):
        return ["This document is not a Word file. It was not changed."]
    written: list[tuple[zipfile.ZipInfo, bytes]] = []
    added = False
    replaced = 0
    with zipfile.ZipFile(path, "r") as source:
        for info in source.infolist():
            payload = source.read(info.filename)
            if info.filename == "word/document.xml":
                payload, added, count = _update_document_xml(
                    payload, old_version, new_version, old_date, release_date
                )
                replaced += count
            elif info.filename.startswith("word/") and info.filename.endswith(".xml"):
                payload, count = _replace_word_text(payload, old_version, new_version)
                replaced += count
                payload, count = _replace_date_payload(payload, old_date, release_date)
                replaced += count
            written.append((info, payload))
    if added or replaced:
        temporary = path.with_suffix(path.suffix + ".tmp")
        with zipfile.ZipFile(temporary, "w") as target:
            for info, payload in written:
                target.writestr(info, payload)
        temporary.replace(path)
    notes = []
    if added:
        notes.append(f"Added a release-history row for {new_version} dated {release_date}. Earlier history rows were kept.")
    if replaced:
        notes.append("Updated the current version outside the earlier history rows.")
    if not notes:
        notes.append("The current version was not found in this document. It was not changed.")
    return notes


def _update_document_xml(
    payload: bytes,
    old_version: str,
    new_version: str,
    old_date: str | None,
    release_date: str | None,
) -> tuple[bytes, bool, int]:
    try:
        root = ET.fromstring(payload)
    except ET.ParseError:
        return payload, False, 0
    added = _insert_history_row(root, old_version, new_version, release_date)
    skip = _history_text_ids(root)
    replaced = _replace_in_root(root, old_version, new_version, skip)
    if old_date and release_date and old_date != release_date:
        replaced += _replace_tokens(list(root.iter(WORD_TEXT)), old_date, release_date, skip)
    if not added and replaced == 0:
        return payload, False, 0
    return ET.tostring(root, encoding="utf-8", xml_declaration=True), added, replaced


def _insert_history_row(root: ET.Element, old_version: str, new_version: str, release_date: str | None) -> bool:
    if not release_date or old_version == new_version:
        return False
    for table in root.iter(WORD_TABLE):
        rows = list(table.findall(WORD_ROW))
        if len(rows) < 2 or not _is_release_history(rows[0]):
            continue
        cells = list(rows[1].findall(WORD_CELL))
        if len(cells) < 3:
            return False
        current = _cell_text(cells[0])
        if new_version in current and old_version not in current:
            return False
        added = deepcopy(rows[1])
        added_cells = list(added.findall(WORD_CELL))
        _set_cell_text(added_cells[0], _replace_version_forms(_cell_text(added_cells[0]), old_version, new_version))
        _set_cell_text(added_cells[1], release_date)
        _set_cell_text(added_cells[2], _replace_version_forms(_cell_text(added_cells[2]), old_version, new_version))
        header_index = list(table).index(rows[0])
        table.insert(header_index + 1, added)
        return True
    return False


def _is_release_history(row: ET.Element) -> bool:
    cells = [_cell_text(cell).casefold() for cell in row.findall(WORD_CELL)]
    return cells[:3] == ["release version", "release date", "description of the release"]


def _history_text_ids(root: ET.Element) -> set[int]:
    skipped: set[int] = set()
    for table in root.iter(WORD_TABLE):
        rows = list(table.findall(WORD_ROW))
        if rows and _is_release_history(rows[0]):
            skipped.update(id(node) for node in table.iter(WORD_TEXT))
    return skipped


def _cell_text(cell: ET.Element) -> str:
    return "".join(node.text or "" for node in cell.iter(WORD_TEXT))


def _set_cell_text(cell: ET.Element, text: str) -> None:
    nodes = list(cell.iter(WORD_TEXT))
    if not nodes:
        return
    nodes[0].text = text
    for node in nodes[1:]:
        node.text = ""


def _replace_version_forms(text: str, old: str, new: str) -> str:
    for old_token, new_token in _version_forms(old, new):
        text = text.replace(old_token, new_token)
    return text


def _replace_date_text(path: Path, old_date: str | None, release_date: str | None) -> int:
    if not old_date or not release_date or old_date == release_date:
        return 0
    return _replace_text(path, old_date, release_date)


def _replace_date_payload(payload: bytes, old_date: str | None, release_date: str | None) -> tuple[bytes, int]:
    if not old_date or not release_date or old_date == release_date:
        return payload, 0
    return _replace_word_text(payload, old_date, release_date)


def _replace_xlsx_dates(path: Path, old_date: str | None, release_date: str | None) -> int:
    if not old_date or not release_date or old_date == release_date or not zipfile.is_zipfile(path):
        return 0
    from openpyxl import load_workbook

    workbook = load_workbook(path)
    count = 0
    try:
        for sheet in workbook.worksheets:
            for row in sheet.iter_rows():
                for cell in row:
                    if _is_release_date(cell.value, old_date):
                        cell.value = release_date
                        cell.number_format = "@"
                        count += 1
        if count:
            workbook.save(path)
    finally:
        workbook.close()
    return count


def _is_release_date(value: object, old_date: str) -> bool:
    day, month, year = old_date.split("-")
    forms = {old_date, f"{day}/{month}/{year}", f"{year}-{month}-{day}"}
    if isinstance(value, str):
        return value.strip() in forms
    if isinstance(value, datetime):
        return value.strftime("%d-%m-%Y") == old_date
    if isinstance(value, date):
        return value.strftime("%d-%m-%Y") == old_date
    return False


def _apply_release_fields(path: Path, details: dict[str, str] | None) -> int:
    if not details or not zipfile.is_zipfile(path):
        return 0
    from openpyxl import load_workbook

    workbook = load_workbook(path)
    count = 0
    try:
        for sheet in workbook.worksheets:
            for row in sheet.iter_rows(max_col=2):
                if len(row) < 2 or not isinstance(row[0].value, str):
                    continue
                field_name = DOD_FIELD_LABELS.get(row[0].value.strip().casefold())
                if not field_name:
                    continue
                value = details.get(field_name, "").strip()
                if value and row[1].value != value:
                    row[1].value = value
                    count += 1
        if count:
            workbook.save(path)
    finally:
        workbook.close()
    return count


_VERSION_IN_NAME = re.compile(r"vX\.?\d+(?:\.\d+){2,}", re.IGNORECASE)


def _output_name(source_name: str, version: str) -> str:
    """Name a copy as file_name_<release version>.extension.

    SQL copies keep version.sql and version_rollback.sql. The RFR id is the folder name.
    """
    path = Path(source_name)
    if path.suffix.casefold() == ".sql":
        return path.name
    safe_version = version.replace("/", "-")
    stem = path.stem
    if _VERSION_IN_NAME.search(stem):
        stem = _VERSION_IN_NAME.sub(safe_version, stem, count=1)
    else:
        stem = f"{stem}_{safe_version}"
    return f"{stem}{path.suffix}"


def _remove_stale_copies(output_dir: Path, rfr_id: str, results: list[CopyResult]) -> None:
    """Drop earlier copies in this RFR folder, including renamed SQL files."""
    kept = {item.output_name for item in results if item.output_name}
    kept.add(f"{rfr_id}.md")
    kept.add(RELEASE_README)
    for existing in output_dir.iterdir():
        if existing.is_file() and existing.name not in kept:
            existing.unlink()


def _readable_text(path: Path) -> str:
    suffix = path.suffix.casefold()
    if suffix in {".md", ".sql", ".txt"}:
        return path.read_text(encoding="utf-8", errors="replace")
    if suffix == ".docx":
        return _docx_text(path)
    if suffix == ".xlsx":
        return _xlsx_text(path)
    return ""


def _docx_text(path: Path) -> str:
    parts: list[str] = []
    try:
        archive = zipfile.ZipFile(path)
    except zipfile.BadZipFile:
        return ""
    with archive:
        for name in archive.namelist():
            if name.startswith("word/") and name.endswith(".xml"):
                root = ET.fromstring(archive.read(name))
                parts.extend(node.text or "" for node in root.iter(WORD_TEXT))
    return "\n".join(parts)


def _xlsx_text(path: Path) -> str:
    from openpyxl import load_workbook

    try:
        workbook = load_workbook(path, read_only=True, data_only=False)
    except Exception:
        return ""
    try:
        values: list[str] = []
        for sheet in workbook.worksheets:
            for row in sheet.iter_rows(values_only=True):
                values.extend("" if value is None else str(value) for value in row)
        return "\n".join(values)
    finally:
        workbook.close()


def _write_record(
    output_dir: Path,
    rfr_id: str,
    version: str,
    sql_type: str,
    results: list[CopyResult],
) -> None:
    lines = [
        f"# {rfr_id}",
        "",
        f"RFR: {rfr_id}",
        f"Version: {version}",
        f"Release type: {sql_type.casefold()}",
        "",
        "The release type stored in version.sql is the uppercase form used by that file.",
        "Allowed release types are minor, major, patch, and abandoned.",
        "Original files were not modified. A copy is rewritten only when its located current version or release type differs.",
        f"No RFR number field was found in the software release notes, so {rfr_id} was not inserted into the document body.",
        "The software release notes keep the previous history row and add one new row for this version.",
        "The new row uses the release date from release-readme.md, formatted dd-mm-yyyy.",
        "",
        "## Copies",
        "",
    ]
    for result in results:
        lines.append(f"### {result.output_name or result.source}")
        lines.append("")
        lines.append(f"- Source: {result.source}")
        lines.append(f"- Exact byte copy: {'yes' if result.exact_bytes else 'no'}")
        lines.append(f"- Version located: {'yes' if result.version_present else 'no'}")
        if result.release_type_present is not None:
            lines.append(f"- Release type located: {'yes' if result.release_type_present else 'no'}")
        if result.sha256:
            lines.append(f"- SHA-256: `{result.sha256}`")
        for note in result.notes:
            lines.append(f"- {note}")
        lines.append("")
    (output_dir / f"{rfr_id}.md").write_text("\n".join(lines), encoding="utf-8")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()
