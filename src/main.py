"""Build an RFR documentation package from the JSON release record.

Original templates are never modified. A dry run prints the plan and does not
create the release folder.
"""

from __future__ import annotations

import argparse
import hashlib
import logging
import shutil
import sys
import threading
from pathlib import Path

from docx_handler import update_docx
from excel_handler import update_workbook
from pdf_export import export_word_pdfs
from release_history import current_history_date
from text_handler import update_instructions, update_readme, update_sql
from validator import Change, confirm_updates, document_reopens, write_validation_report
from version_manager import (
    ConfigError,
    ReleaseData,
    TemplateFile,
    load_catalog,
    load_release_data,
    output_directory,
    output_filename,
    resolve_catalog,
)

ROLES_DOCX = {"oam": "oam", "fsd": "fsd", "release_notes": "release_notes"}


class _Loader:
    """One-line spinner so a long run does not look stuck."""

    def __init__(self) -> None:
        self._message = "Working"
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None

    def start(self, message: str) -> None:
        self.update(message)
        self._thread = threading.Thread(target=self._spin, daemon=True)
        self._thread.start()

    def update(self, message: str) -> None:
        with self._lock:
            self._message = message

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join()
        sys.stdout.write("\r\033[K")
        sys.stdout.flush()

    def _spin(self) -> None:
        frames = "|/-\\"
        index = 0
        while not self._stop.wait(0.15):
            with self._lock:
                message = self._message
            sys.stdout.write(f"\r{frames[index % len(frames)]} {message}\033[K")
            sys.stdout.flush()
            index += 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build the release folder, write the validation report, and export Word copies to PDF."
    )
    parser.add_argument("--config", type=Path, required=True, help="Path to config/release_data.json")
    parser.add_argument("--catalog", type=Path, default=None, help="Template catalog JSON.")
    parser.add_argument("--templates", type=Path, default=None, help="Directory that holds the original templates.")
    parser.add_argument("--output", type=Path, default=None, help="Directory under which the release folder is created. Defaults to output_rfr inside this automation folder.")
    parser.add_argument("--reports", type=Path, default=None, help="Directory for the validation workbook.")
    parser.add_argument("--dry-run", action="store_true", help="Show the plan and do not create release documents.")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    root = Path(__file__).resolve().parents[1]
    try:
        release = load_release_data(args.config)
        catalog = load_catalog(args.catalog or root / "config" / "template_catalog.json")
    except ConfigError as exc:
        logging.error("%s", exc)
        return 2
    templates = args.templates or _default_templates(root, catalog)
    catalog = resolve_catalog(templates, catalog, release)
    output_root = args.output or (root / "output_rfr")
    reports = args.reports or root / "reports"
    destination = output_directory(output_root, release)
    if not args.dry_run and destination.exists():
        logging.error("Output folder already exists and will not be overwritten: %s", destination)
        return 1
    hashes = _source_hashes(templates, catalog)
    changes: list[Change] = []
    notes_name = next((item.path for item in catalog if item.role == "release_notes"), "")
    active_date = current_history_date(templates / notes_name) if notes_name else None
    if args.dry_run:
        _log_plan(templates, catalog, release, destination, active_date)
        logging.info("Each Word copy would also be exported to PDF. Excel files are kept as workbooks.")
        logging.info("Dry run complete. No release folder was created.")
        return 0
    destination.mkdir(parents=True)
    loader = _Loader()
    loader.start("Working")
    try:
        for item in catalog:
            loader.update(f"Working on {Path(item.path).name}")
            changes.extend(_process_one(templates, destination, item, release, active_date))
        changes.extend(export_word_pdfs(destination, loader.update))
        loader.update("Checking the created files")
        if _sources_changed(templates, catalog, hashes):
            changes.append(
                Change("templates", "directory", "source files", "", "", str(templates), "ERROR", "A template file changed while the package was built.")
            )
        changes = confirm_updates(changes, destination)
        report = reports / f"{release.rfr_no}_validation_report.xlsx"
        write_validation_report(report, changes)
    finally:
        loader.stop()
    failed = [item for item in changes if item.status == "ERROR"]
    if failed:
        print("Finished with errors:", flush=True)
        for item in failed:
            print(f"  {item.file_name}: {item.remarks}", flush=True)
        return 1
    print("Done", flush=True)
    print(f"Created files in {destination}:", flush=True)
    for path in sorted(destination.iterdir()):
        if path.name.startswith("."):
            continue
        print(f"  {path.name}", flush=True)
    return 0


def _process_one(
    templates: Path,
    destination: Path,
    item: TemplateFile,
    release: ReleaseData,
    active_date: str | None,
) -> list[Change]:
    source = templates / item.path
    if item.role == "installation_manuals":
        return _process_manuals(source, destination, release)
    if not source.is_file():
        return [Change(item.path, item.role, "template", "", "", str(source), "ERROR", "Template file was not found.")]
    output_name, remark = output_filename(source.name, release, item.output_base, item.role)
    target = destination / output_name
    try:
        if item.role == "supplied_report":
            shutil.copy2(source, target)
            return [
                Change(
                    output_name,
                    "supplied report",
                    "contents",
                    source.name,
                    output_name,
                    output_name,
                    "VALIDATED",
                    "Copied unchanged from the reference pack. Security reports, test cases, code coverage, and artefacts are produced by their own runs and are not regenerated here.",
                )
            ]
        if item.role in {"rollback_sql", "version_sql"}:
            notes = update_sql(source, target, release)
            return [_named(note, output_name) for note in notes]
        shutil.copy2(source, target)
        notes = _update_copy(target, item.role, release, active_date)
        if remark and "not" in remark.casefold():
            notes.append(Change(output_name, item.role, "filename", source.name, output_name, "filename", "MANUAL REVIEW", remark))
        elif output_name != source.name:
            notes.append(Change(output_name, item.role, "filename", source.name, output_name, "filename", "VALIDATED", remark))
        if not document_reopens(target):
            notes.append(Change(output_name, item.role, "reopen", "", "", output_name, "ERROR", "Copied file could not be reopened."))
        return notes
    except PermissionError as exc:
        return [Change(item.path, item.role, "template", "", "", str(source), "ERROR", f"Permission error: {exc}")]
    except Exception as exc:
        logging.exception("Failed while processing %s", item.path)
        return [Change(item.path, item.role, "template", "", "", str(source), "ERROR", str(exc))]


def _process_manuals(source: Path, destination: Path, release: ReleaseData) -> list[Change]:
    if source.is_file() and source.suffix.casefold() == ".docx":
        return _process_one_manual(source, destination, release)
    if not source.is_dir():
        manuals = [
            path
            for path in source.parent.glob("*.docx")
            if "installation" in path.name.casefold() or "vm_based" in path.name.casefold()
        ]
        if not manuals:
            return [Change(source.name, "installation_manual", "template", "", "", str(source), "ERROR", "Installation manual template was not found.")]
        notes = []
        for manual in sorted(manuals):
            notes.extend(_process_one_manual(manual, destination, release))
        return notes
    manuals = sorted(path for path in source.iterdir() if path.suffix.casefold() == ".docx")
    if not manuals:
        return [Change(source.name, "installation_manual", "template", "", "", str(source), "NOT FOUND", "The installation folder has no Word manual.")]
    notes = [
        Change(
            source.name,
            "installation_manual",
            "template",
            source.name,
            "",
            str(source),
            "MANUAL REVIEW",
            "The template is a directory of Word manuals, not a single Installation_Manuals docx. PDFs were not copied.",
        )
    ]
    for manual in manuals:
        notes.extend(_process_one_manual(manual, destination, release))
    return notes


def _process_one_manual(source: Path, destination: Path, release: ReleaseData) -> list[Change]:
    output_name, remark = output_filename(source.name, release, "Installation_Manual", "installation_manual")
    target = destination / output_name
    shutil.copy2(source, target)
    notes = update_docx(target, release, "installation_manual", None)
    notes = [_named(note, output_name) for note in notes]
    notes.append(Change(output_name, "installation_manual", "filename", source.name, output_name, "filename", "VALIDATED", remark))
    return notes


def _update_copy(path: Path, role: str, release: ReleaseData, active_date: str | None) -> list[Change]:
    if role in {"oam", "fsd", "release_notes"}:
        return update_docx(path, release, role, active_date)
    if role in {"dod", "impact", "rtm"}:
        return update_workbook(path, release, role)
    if role == "readme":
        return update_readme(path, release, active_date)
    if role == "instructions":
        return update_instructions(path, release)
    return [Change(path.name, role, "template", "", "", path.name, "ERROR", "Unsupported document role.")]


def _named(change: Change, file_name: str) -> Change:
    if change.file_name == file_name:
        return change
    return Change(
        file_name,
        change.document_type,
        change.field,
        change.old_value,
        change.new_value,
        change.location,
        change.status,
        change.remarks,
    )


def _log_plan(templates: Path, catalog: list[TemplateFile], release: ReleaseData, destination: Path, active_date: str | None) -> None:
    logging.info("Release: %s %s %s", release.rfr_no, release.version_no, release.release_date)
    logging.info("Templates: %s", templates)
    logging.info("Would create: %s", destination)
    logging.info("Active release-notes date located: %s", active_date or "not found")
    for item in catalog:
        source = templates / item.path
        state = "found" if source.exists() else "MISSING"
        if item.role == "installation_manuals" and source.is_dir():
            manuals = sorted(path for path in source.iterdir() if path.suffix.casefold() == ".docx")
            logging.info("%s [%s] is a folder with %s Word manual(s)", item.path, state, len(manuals))
            for manual in manuals:
                name, remark = output_filename(manual.name, release, item.output_base, "installation_manual")
                logging.info("  %s -> %s (%s)", manual.name, name, remark)
            continue
        name, remark = output_filename(Path(item.path).name, release, item.output_base, item.role)
        logging.info("%s [%s] -> %s (%s)", item.path, state, name, remark)


def _default_templates(root: Path, catalog: list[TemplateFile]) -> Path:
    local = root / "templates"
    documents = root.parent / "RFR-6705_attachments"
    parent = root.parent
    if local.is_dir() and any((local / item.path).exists() for item in catalog):
        return local
    if documents.is_dir() and any((documents / item.path).exists() for item in catalog):
        return documents
    if any((parent / item.path).exists() for item in catalog):
        return parent
    return documents


def _source_hashes(templates: Path, catalog: list[TemplateFile]) -> dict[str, str]:
    hashes = {}
    for item in catalog:
        path = templates / item.path
        if path.is_file():
            hashes[item.path] = _sha256(path)
        elif path.is_dir():
            for child in path.iterdir():
                if child.is_file():
                    hashes[str(child.relative_to(templates))] = _sha256(child)
    return hashes


def _sources_changed(templates: Path, catalog: list[TemplateFile], hashes: dict[str, str]) -> bool:
    return _source_hashes(templates, catalog) != hashes


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


if __name__ == "__main__":
    sys.exit(main())
