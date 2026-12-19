"""Keep one local copy of the downloaded reference documents and rebuild from it."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

from web_release import DOCS, local_candidates, stage_document

ROOT = Path(__file__).resolve().parent
STORE = ROOT / "output_rfr" / "reference"
DOCS_DIR = STORE / "docs"
MANIFEST = STORE / "manifest.json"
RELEASE_JSON = STORE / "release_data.json"
CHECK_OUTPUT = ROOT / "output_rfr" / "check"


def reference_files(directory: Path | None = None) -> list[Path]:
    folder = directory or DOCS_DIR
    if not folder.is_dir():
        return []
    return sorted(path for path in folder.iterdir() if path.is_file() and not path.name.startswith("."))


def load_manifest() -> dict:
    if not MANIFEST.is_file():
        return {}
    try:
        payload = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return payload if isinstance(payload, dict) else {}


def save_manifest(payload: dict) -> None:
    STORE.mkdir(parents=True, exist_ok=True)
    files = [path.name for path in reference_files()]
    data = {
        "project": str(payload.get("project") or ""),
        "release_type": str(payload.get("release_type") or ""),
        "source_issue": str(payload.get("source_issue") or ""),
        "last_approved": str(payload.get("last_approved") or ""),
        "files": files,
        "carried": payload["carried"] if "carried" in payload else (load_manifest().get("carried") or []),
        "folder": str(DOCS_DIR),
    }
    MANIFEST.write_text(json.dumps(data, indent=2), encoding="utf-8")


def save_release_data(payload: dict) -> None:
    STORE.mkdir(parents=True, exist_ok=True)
    RELEASE_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def prepare_docs_dir() -> Path:
    if DOCS_DIR.exists():
        shutil.rmtree(DOCS_DIR)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    return DOCS_DIR


def reference_status() -> dict:
    files = reference_files()
    manifest = load_manifest()
    return {
        "downloaded": bool(files),
        "folder": str(DOCS_DIR),
        "files": [
            {"name": path.name, "size": path.stat().st_size, "url": "/api/reference/" + quote(path.name)}
            for path in files
        ],
        "project": manifest.get("project") or "",
        "release_type": manifest.get("release_type") or "",
        "source_issue": manifest.get("source_issue") or "",
        "last_approved": manifest.get("last_approved") or "",
        "carried": manifest.get("carried") or [],
        "release_saved": RELEASE_JSON.is_file(),
    }


def stage_reference(base: Path, work: Path) -> tuple[Path, Path, list[dict]]:
    catalog_path = ROOT / "config" / "template_catalog.json"
    catalog_src = json.loads(catalog_path.read_text(encoding="utf-8"))["files"]
    inputs, evidence, catalog = work / "inputs", work / "evidence", []
    inputs.mkdir(parents=True, exist_ok=True)
    evidence.mkdir(parents=True, exist_ok=True)
    used = set()
    for doc in DOCS:
        files = local_candidates(doc, base, catalog_src)
        if not files:
            continue
        stage_document(doc, files, inputs, evidence, catalog)
        used.update(path.name for path in files)
    used_stems = {Path(name).stem.casefold() for name in used}
    for path in reference_files(base):
        if path.name in used:
            continue
        if path.suffix.lower() == ".pdf" and path.stem.casefold() in used_stems:
            continue
        target = evidence / "other" / path.name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    return inputs, evidence, catalog


def build_from_reference(argv: list[str] | None = None) -> int:
    args = list(argv or [])
    dry_run = "--dry-run" in args
    config = RELEASE_JSON
    if "--config" in args:
        index = args.index("--config")
        if index + 1 >= len(args):
            print("Pass a release JSON path after --config.", file=sys.stderr)
            return 2
        config = Path(args[index + 1]).expanduser()
    if not reference_files():
        print(f"No downloaded reference documents were found in {DOCS_DIR}.", file=sys.stderr)
        print("Download them once in Release Studio, or copy the files into that folder.", file=sys.stderr)
        return 2
    if not config.is_file():
        print(f"Release JSON was not found: {config}", file=sys.stderr)
        print("Generate the pack once in Release Studio, or pass --config config/release_data.json.", file=sys.stderr)
        return 2
    work = STORE / "build"
    if work.exists():
        shutil.rmtree(work)
    inputs, evidence, catalog = stage_reference(DOCS_DIR, work)
    if not catalog:
        print("None of the reference files matched a document the builder can update.", file=sys.stderr)
        return 2
    catalog_file = work / "catalog.json"
    catalog_file.write_text(json.dumps({"files": catalog}, indent=2), encoding="utf-8")
    if CHECK_OUTPUT.exists() and not dry_run:
        shutil.rmtree(CHECK_OUTPUT)
    command = [
        sys.executable,
        str(ROOT / "src" / "main.py"),
        "--config",
        str(config),
        "--catalog",
        str(catalog_file),
        "--templates",
        str(inputs),
        "--output",
        str(CHECK_OUTPUT),
        "--reports",
        str(CHECK_OUTPUT / "reports"),
    ]
    if dry_run:
        command.append("--dry-run")
    print(f"Reference documents: {DOCS_DIR}")
    print(f"Release JSON: {config}")
    result = subprocess.run(command, cwd=ROOT)
    if result.returncode:
        return result.returncode
    if dry_run:
        return 0
    created = sorted(path for path in CHECK_OUTPUT.glob("*/*") if path.is_file() and path.parent.name != "reports")
    print(f"Created documents in {CHECK_OUTPUT}:")
    for path in created:
        print(f"  {path.relative_to(CHECK_OUTPUT)}")
    release_dir = next((path for path in CHECK_OUTPUT.glob("RFR-*") if path.is_dir()), None)
    extras = sorted(path for path in evidence.glob("*/*") if path.is_file())
    if release_dir is not None:
        for path in extras:
            target = release_dir / path.name
            if not target.exists():
                shutil.copy2(path, target)
        print(f"Release folder: {release_dir}")
        for path in sorted(release_dir.iterdir()):
            if path.is_file():
                print(f"  {path.name}")
    return 0
