"""Export Word copies to PDF. Excel workbooks and source PDFs are not converted."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from validator import Change


def soffice_path() -> str | None:
    found = shutil.which("soffice")
    if found:
        return found
    mac = Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")
    if mac.is_file():
        return str(mac)
    return None


def export_word_pdfs(destination: Path, on_progress=None) -> list[Change]:
    changes = []
    for path in sorted(destination.glob("*.docx")):
        if on_progress is not None:
            on_progress(f"Creating PDF {path.with_suffix('.pdf').name}")
        changes.append(convert_office_to_pdf(path))
    return changes


def convert_docx_to_pdf(docx: Path) -> Change:
    return convert_office_to_pdf(docx)


def convert_office_to_pdf(source: Path) -> Change:
    pdf = source.with_suffix(".pdf")
    kind = "workbook" if source.suffix.casefold() == ".xlsx" else "Word file"
    binary = soffice_path()
    if binary is None:
        return Change(
            pdf.name,
            "pdf",
            "pdf export",
            source.name,
            pdf.name,
            str(source),
            "ERROR",
            f"LibreOffice (soffice) was not found. The {kind} was left unchanged.",
        )
    with tempfile.TemporaryDirectory(prefix="rfr-soffice-") as profile:
        completed = subprocess.run(
            [
                binary,
                "--headless",
                "--norestore",
                f"-env:UserInstallation={Path(profile).as_uri()}",
                "--convert-to",
                "pdf",
                "--outdir",
                str(source.parent),
                str(source),
            ],
            capture_output=True,
            text=True,
        )
    if completed.returncode != 0 or not pdf.is_file() or not pdf.read_bytes().startswith(b"%PDF"):
        detail = (completed.stderr or completed.stdout or "PDF was not written.").strip()
        return Change(
            pdf.name,
            "pdf",
            "pdf export",
            source.name,
            pdf.name,
            str(source),
            "ERROR",
            detail[:500],
        )
    return Change(
        pdf.name,
        "pdf",
        "pdf export",
        source.name,
        pdf.name,
        str(source),
        "VALIDATED",
        f"Exported from the {kind} with LibreOffice.",
    )
