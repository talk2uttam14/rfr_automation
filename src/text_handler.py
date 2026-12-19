"""Markdown, plain-text, and SQL copies."""

from __future__ import annotations

import re
import shutil

from validator import Change
from version_manager import ReleaseData, version_forms

_SECRET_LINE = re.compile(r"(?i)password|pswd|secret|credential|\bpin\b")


def update_readme(path, release: ReleaseData, active_date: str | None) -> list[Change]:
    text = path.read_text(encoding="utf-8")
    updated = text
    for old, new in version_forms(release.previous_version, release.version_no):
        updated = updated.replace(old, new)
    if active_date and active_date != release.release_date:
        lines = []
        for line in updated.splitlines(keepends=True):
            if "date of release" in line.casefold() and active_date in line:
                line = line.replace(active_date, release.release_date)
            lines.append(line)
        updated = "".join(lines)
    changes: list[Change] = []
    if updated != text:
        path.write_text(updated, encoding="utf-8")
        changes.append(
            Change(
                path.name,
                "md",
                "product version",
                release.previous_version,
                release.version_no,
                "Product Version and packing list",
                "UPDATED",
                "Active version references were updated. The file remains Markdown.",
            )
        )
    else:
        changes.append(
            Change(
                path.name,
                "md",
                "product version",
                release.previous_version,
                release.version_no,
                path.name,
                "NOT FOUND",
                "previous_version was not found in the readme.",
            )
        )
    if active_date and release.release_date in path.read_text(encoding="utf-8"):
        changes.append(
            Change(
                path.name,
                "md",
                "release_date",
                active_date,
                release.release_date,
                "Date of release",
                "UPDATED",
                "Only the Date of release line was changed.",
            )
        )
    for field_name in ("rfr_no", "released_by", "approved_by", "project_name", "customer_name", "release_builds"):
        changes.append(
            Change(
                path.name,
                "md",
                field_name,
                "",
                "",
                path.name,
                "NOT FOUND",
                "No labeled field was found in the readme.",
            )
        )
    return changes


def update_instructions(path, release: ReleaseData) -> list[Change]:
    raw = path.read_bytes()
    newline = "\r\n" if b"\r\n" in raw else "\n"
    text = raw.decode("utf-8")
    changed_lines = 0
    skipped = 0
    lines = []
    for line in text.splitlines():
        if _SECRET_LINE.search(line):
            skipped += 1
            lines.append(line)
            continue
        updated = line
        for old, new in version_forms(release.previous_version, release.version_no):
            updated = updated.replace(old, new)
        if updated != line:
            changed_lines += 1
        lines.append(updated)
    payload = newline.join(lines)
    if text.endswith(("\n", "\r\n")):
        payload += newline
    path.write_bytes(payload.encode("utf-8"))
    changes = []
    if changed_lines:
        changes.append(
            Change(
                path.name,
                "txt",
                "product version",
                release.previous_version,
                release.version_no,
                "non-credential lines",
                "UPDATED",
                f"Updated {changed_lines} line(s). Encoding and line endings were kept.",
            )
        )
    else:
        changes.append(
            Change(
                path.name,
                "txt",
                "product version",
                release.previous_version,
                release.version_no,
                path.name,
                "NOT FOUND",
                "No active version token was found outside credential lines.",
            )
        )
    if skipped:
        changes.append(
            Change(
                path.name,
                "txt",
                "credentials",
                "",
                "",
                "credential lines",
                "SKIPPED",
                f"{skipped} credential line(s) were left unchanged and were not copied into this report.",
            )
        )
    return changes


def update_sql(source, destination, release: ReleaseData) -> list[Change]:
    """Update version.sql, including its release type, or only the rollback version literal."""
    raw = source.read_bytes()
    newline = "\r\n" if b"\r\n" in raw else "\n"
    text = raw.decode("utf-8")
    is_version_script = "VERSION_TYPE" in text
    forms = version_forms(release.previous_version, release.version_no)
    if not any(old in text for old, _ in forms) and any(new in text for _, new in forms):
        shutil.copy2(source, destination)
        return [
            Change(
                destination.name,
                "sql",
                "VERSION_NAME",
                release.version_no,
                release.version_no,
                destination.name,
                "VALIDATED",
                "The SQL file already contains the target version.",
            )
        ]
    if not any(old in text for old, _ in forms):
        shutil.copy2(source, destination)
        return [
            Change(
                destination.name,
                "sql",
                "VERSION_NAME",
                "",
                release.version_no,
                destination.name,
                "NOT FOUND",
                "previous_version was not found. The SQL file was copied unchanged.",
            )
        ]
    updated = text
    for old, new in forms:
        updated = updated.replace(old, new)
    remarks = "Only the version literal was replaced."
    if is_version_script:
        sql_type = release.release_type.upper()
        updated, count = re.subn(r"'(MINOR|MAJOR|PATCH|RCC|ABANDONED)'", f"'{sql_type}'", updated, count=1, flags=re.I)
        remarks = f"Set VERSION_NAME to {release.version_no} and VERSION_TYPE to {sql_type}." if count else remarks
    payload = newline.join(updated.splitlines())
    if text.endswith(("\n", "\r\n")):
        payload += newline
    destination.write_bytes(payload.encode("utf-8"))
    return [
        Change(
            destination.name,
            "sql",
            "VERSION_NAME",
            release.previous_version,
            release.version_no,
            destination.name,
            "UPDATED",
            remarks,
        )
    ]
