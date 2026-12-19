from __future__ import annotations

import hashlib
import io
import logging
import zipfile
from pathlib import Path

from rfr_release.models import DocumentRecord, Inventory
from rfr_release.readers.docx_reader import inspect_docx
from rfr_release.readers.pdf_reader import inspect_pdf
from rfr_release.readers.pptx_reader import inspect_pptx
from rfr_release.readers.text_reader import inspect_text
from rfr_release.readers.xlsx_reader import inspect_xlsx

LOGGER = logging.getLogger(__name__)

SKIP_DIRECTORIES = {
    ".browser-profile",
    ".git",
    ".venv",
    "__pycache__",
    "config",
    "node_modules",
    "release_automation",
    "reports",
    "scripts",
    "src",
}
OFFICE_SUFFIXES = {".docx", ".xlsx", ".xlsm", ".pptx", ".pdf"}
TEXT_SUFFIXES = {".txt", ".md", ".sql", ".csv"}
INSPECTED_SUFFIXES = OFFICE_SUFFIXES | TEXT_SUFFIXES | {".zip"}
SKIP_ZIP_PARTS = {"__MACOSX", ".DS_Store"}


def build_inventory(source: Path) -> Inventory:
    root = source.expanduser().resolve()
    inventory = Inventory(source=str(root), templates_directory_present=(root / "templates").is_dir())
    stems = _editable_stems(root)
    for path in _iter_files(root):
        record = _new_record(path, root, None, path.stat().st_size, _sha256(path))
        record.editable_source = _paired_source(record, stems)
        _inspect_record(record, path)
        inventory.documents.append(record)
        if path.suffix.casefold() == ".zip":
            inventory.documents.extend(_inspect_zip(path, root, stems))
    inventory.documents.sort(key=lambda item: item.path.casefold())
    return inventory


def _iter_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRECTORIES for part in path.relative_to(root).parts):
            continue
        if path.suffix.casefold() in INSPECTED_SUFFIXES:
            found.append(path)
    return sorted(found)


def _editable_stems(root: Path) -> dict[str, str]:
    stems: dict[str, str] = {}
    for path in _iter_files(root):
        if path.suffix.casefold() in {".docx", ".xlsx", ".xlsm", ".pptx"}:
            stems.setdefault(path.stem.casefold(), str(path.relative_to(root)))
        if path.suffix.casefold() == ".zip":
            try:
                with zipfile.ZipFile(path) as archive:
                    for info in archive.infolist():
                        name = Path(info.filename)
                        if name.suffix.casefold() in {".docx", ".xlsx", ".xlsm", ".pptx"} and not _skip_zip_name(name):
                            stems.setdefault(name.stem.casefold(), f"{path.name}!{info.filename}")
            except zipfile.BadZipFile:
                LOGGER.warning("Could not read zip while pairing sources: %s", path.name)
    return stems


def _inspect_zip(path: Path, root: Path, stems: dict[str, str]) -> list[DocumentRecord]:
    records: list[DocumentRecord] = []
    try:
        archive = zipfile.ZipFile(path)
    except zipfile.BadZipFile as error:
        LOGGER.warning("Skipping unreadable zip %s: %s", path.name, error)
        return records
    with archive:
        for info in archive.infolist():
            name = Path(info.filename)
            if info.is_dir() or _skip_zip_name(name) or name.suffix.casefold() not in OFFICE_SUFFIXES | TEXT_SUFFIXES:
                continue
            payload = archive.read(info)
            record = _new_record(
                name,
                root,
                path.name,
                info.file_size,
                hashlib.sha256(payload).hexdigest(),
            )
            record.path = f"{path.relative_to(root)}!{info.filename}"
            record.editable_source = _paired_source(record, stems)
            _inspect_bytes(record, payload)
            records.append(record)
    return records


def _inspect_record(record: DocumentRecord, path: Path) -> None:
    if record.format == "zip":
        record.notes.append(_zip_summary(path))
        return
    try:
        payload = path.read_bytes()
    except OSError as error:
        record.error = f"Could not read file: {error.__class__.__name__}"
        return
    _inspect_bytes(record, payload)


def _inspect_bytes(record: DocumentRecord, payload: bytes) -> None:
    try:
        stream = io.BytesIO(payload)
        if record.format == "docx":
            inspect_docx(record, stream)
        elif record.format in {"xlsx", "xlsm"}:
            inspect_xlsx(record, stream)
        elif record.format == "pptx":
            inspect_pptx(record, stream)
        elif record.format == "pdf":
            inspect_pdf(record, stream)
        elif record.format in {"txt", "md", "sql", "csv"}:
            inspect_text(record, payload)
        else:
            record.notes.append("No reader is registered for this format.")
    except Exception as error:  # noqa: BLE001 - inventory must continue after one unreadable document.
        record.error = f"{error.__class__.__name__}: {error}"
        LOGGER.exception("Inspection failed for %s", record.path)


def _new_record(path: Path, root: Path, container: str | None, size: int, digest: str) -> DocumentRecord:
    suffix = path.suffix.casefold().lstrip(".")
    editable = suffix in {"docx", "xlsx", "xlsm", "pptx", "txt", "md", "sql", "csv"}
    try:
        display = str(path.relative_to(root))
    except ValueError:
        display = path.name
    return DocumentRecord(
        name=path.name,
        path=display,
        container=container,
        format=suffix,
        size_bytes=size,
        sha256=digest,
        editable=editable,
        editable_source=None,
        role=_role(path),
    )


def _role(path: Path) -> str:
    folded = path.name.casefold()
    if any(token in folded for token in ("fortify", "mobsf", "appknox", "code coverage", "coverage")):
        return "supporting-report"
    if path.suffix.casefold() == ".zip":
        return "archive"
    if path.suffix.casefold() in OFFICE_SUFFIXES | TEXT_SUFFIXES:
        return "release-document"
    return "other"


def _paired_source(record: DocumentRecord, stems: dict[str, str]) -> str | None:
    if record.format != "pdf":
        return record.path if record.editable else None
    return stems.get(Path(record.name).stem.casefold())


def _skip_zip_name(path: Path) -> bool:
    return any(part in SKIP_ZIP_PARTS or part.startswith("._") for part in path.parts)


def _zip_summary(path: Path) -> str:
    counts: dict[str, int] = {}
    try:
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                name = Path(info.filename)
                if info.is_dir() or _skip_zip_name(name):
                    continue
                suffix = name.suffix.casefold().lstrip(".") or "none"
                counts[suffix] = counts.get(suffix, 0) + 1
    except zipfile.BadZipFile:
        return "The archive could not be read. It was not extracted."
    listed = ", ".join(f"{suffix}={count}" for suffix, count in sorted(counts.items()))
    return (
        "Archive was not extracted into the source folder. "
        f"Members: {listed or 'none'}. Office and text members are inventoried separately."
    )


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()
