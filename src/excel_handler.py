"""Workbook updates that keep formulas and merged cells. Impact version history keeps only the latest version."""

from __future__ import annotations

import re
from copy import copy
from datetime import date, datetime

from openpyxl.cell.cell import MergedCell

from validator import Change
from version_manager import ReleaseData, version_forms

LABELS = {
    "client name": "customer_name",
    "customer name": "customer_name",
    "country": "customer_location",
    "customer location": "customer_location",
    "prepared by": "released_by",
    "released by": "released_by",
    "approved by": "approved_by",
    "project name": "project_name",
}


def update_workbook(path, release: ReleaseData, role: str) -> list[Change]:
    from openpyxl import load_workbook

    changes: list[Change] = []
    try:
        workbook = load_workbook(path)
    except Exception as exc:
        return [Change(path.name, "xlsx", "workbook", "", "", str(path), "ERROR", f"Could not open workbook: {exc}")]
    try:
        if role == "impact":
            changes.extend(_replace_version_history(workbook, release, path.name))
            changes.extend(_keep_recorded_jira(workbook, release, path.name))
        version_changes = _replace_version_cells(workbook, release, path.name, role)
        changes.extend(version_changes)
        if role == "dod":
            changes.extend(_update_labels(workbook, release, path.name))
            changes.extend(_update_cover_date(workbook, release, path.name))
            changes.extend(_update_labeled_date(workbook, release, path.name))
        if role == "rtm":
            changes.append(
                Change(
                    path.name,
                    "xlsx",
                    "product version",
                    release.previous_version,
                    release.version_no,
                    "Release Version and Product Version columns",
                    "VALIDATED",
                    "Release Version cells are empty or dashes, and Product Version is a product label such as mobiquity Pay 11. The release version is not written into the requirement matrix.",
                )
            )
        if not any(item.field == "product version" and item.status == "UPDATED" for item in changes):
            if role not in {"rtm", "impact"}:
                changes.append(
                    Change(
                        path.name,
                        "xlsx",
                        "product version",
                        release.previous_version,
                        release.version_no,
                        role,
                        "NOT FOUND",
                        "No cell contained the active version token.",
                    )
                )
        if any(item.status == "UPDATED" for item in changes):
            workbook.save(path)
    except Exception as exc:
        changes.append(Change(path.name, "xlsx", "workbook", "", "", path.name, "ERROR", str(exc)))
    finally:
        workbook.close()
    return changes


def _replace_version_cells(workbook, release: ReleaseData, file_name: str, role: str) -> list[Change]:
    changes: list[Change] = []
    for sheet in workbook.worksheets:
        protected = _history_coordinates(sheet) if role == "impact" else set()
        for row in sheet.iter_rows():
            for cell in row:
                if isinstance(cell, MergedCell) or cell.data_type == "f":
                    continue
                if cell.coordinate in protected:
                    continue
                if not isinstance(cell.value, str):
                    continue
                updated = cell.value
                for old, new in version_forms(release.previous_version, release.version_no):
                    updated = updated.replace(old, new)
                if updated != cell.value:
                    old_value = cell.value
                    cell.value = updated
                    changes.append(
                        Change(
                            file_name,
                            "xlsx",
                            "product version",
                            old_value,
                            updated,
                            f"{sheet.title}!{cell.coordinate}",
                            "UPDATED",
                            "Active version token replaced. Formulas and history cells were skipped.",
                        )
                    )
    return changes


def _update_labels(workbook, release: ReleaseData, file_name: str) -> list[Change]:
    changes: list[Change] = []
    for sheet in workbook.worksheets:
        for row in sheet.iter_rows(max_col=2):
            if len(row) < 2 or isinstance(row[0], MergedCell) or isinstance(row[1], MergedCell):
                continue
            if row[1].data_type == "f" or not isinstance(row[0].value, str):
                continue
            field_name = LABELS.get(row[0].value.strip().casefold())
            if not field_name:
                continue
            new_value = getattr(release, field_name)
            old_value = "" if row[1].value is None else str(row[1].value)
            if old_value == new_value:
                changes.append(
                    Change(
                        file_name,
                        "xlsx",
                        field_name,
                        old_value,
                        new_value,
                        f"{sheet.title}!{row[1].coordinate}",
                        "VALIDATED",
                        "The cell already matches the JSON value.",
                    )
                )
                continue
            row[1].value = new_value
            changes.append(
                Change(
                    file_name,
                    "xlsx",
                    field_name,
                    old_value,
                    new_value,
                    f"{sheet.title}!{row[1].coordinate}",
                    "UPDATED",
                    "Labeled cell updated from JSON.",
                )
            )
    return changes


def _date_forms(value: str) -> set[str]:
    text = value.strip()
    forms = {text}
    parts = re.split(r"[-/]", text)
    if len(parts) == 3 and all(part.isdigit() for part in parts):
        if len(parts[0]) == 4:
            year, month, day = parts
        elif len(parts[2]) == 4 and int(parts[0]) > 12:
            day, month, year = parts
        elif len(parts[2]) == 4:
            month, day, year = parts
        else:
            return forms
        forms.update({
            f"{day}-{month}-{year}",
            f"{day}/{month}/{year}",
            f"{month}/{day}/{year}",
            f"{year}-{month}-{day}",
        })
    return {item for item in forms if item}


def _update_cover_date(workbook, release: ReleaseData, file_name: str) -> list[Change]:
    previous = ""
    for sheet in workbook.worksheets:
        for row in sheet.iter_rows(max_col=2):
            if len(row) < 2 or not isinstance(row[0].value, str):
                continue
            if row[0].value.strip().casefold() == "date" and row[1].value not in (None, ""):
                previous = str(row[1].value)
                break
        if previous:
            break
    if not previous or previous == release.release_date:
        return []
    old_forms = _date_forms(previous)
    changes: list[Change] = []
    for sheet in workbook.worksheets:
        for row in sheet.iter_rows():
            for cell in row:
                if isinstance(cell, MergedCell) or not isinstance(cell.value, str):
                    continue
                if "release date" not in cell.value.casefold():
                    continue
                updated = cell.value
                for old in sorted(old_forms, key=len, reverse=True):
                    updated = updated.replace(old, release.release_date)
                if updated != cell.value:
                    cell.value = updated
                    changes.append(
                        Change(
                            file_name,
                            "xlsx",
                            "release_date",
                            previous,
                            release.release_date,
                            f"{sheet.title}!{cell.coordinate}",
                            "UPDATED",
                            "Cover release date updated. Revision-history rows were left unchanged.",
                        )
                    )
    return changes


def _update_labeled_date(workbook, release: ReleaseData, file_name: str) -> list[Change]:
    changes: list[Change] = []
    for sheet in workbook.worksheets:
        for row in sheet.iter_rows(max_col=2):
            if len(row) < 2 or not isinstance(row[0].value, str):
                continue
            if row[0].value.strip().casefold() != "date" or isinstance(row[1], MergedCell):
                continue
            if row[1].data_type == "f":
                changes.append(
                    Change(file_name, "xlsx", "release_date", "", "", f"{sheet.title}!{row[1].coordinate}", "SKIPPED", "Date cell is a formula.")
                )
                continue
            old_value = "" if row[1].value is None else str(row[1].value)
            row[1].value = release.release_date
            row[1].number_format = "@"
            changes.append(
                Change(
                    file_name,
                    "xlsx",
                    "release_date",
                    old_value,
                    release.release_date,
                    f"{sheet.title}!{row[1].coordinate}",
                    "UPDATED",
                    "Date label updated. Number format set to text so the dd-mm-yyyy value is preserved.",
                )
            )
    return changes


def _replace_version_history(workbook, release: ReleaseData, file_name: str) -> list[Change]:
    """Keep one history row, and put only the latest version in it."""
    changes: list[Change] = []
    for sheet in workbook.worksheets:
        header = _history_header(sheet)
        if header is None:
            continue
        header_row, columns = header
        data_rows = _history_rows(sheet, header_row, columns["version"])
        target = data_rows[0] if data_rows else header_row + 1
        previous = str(sheet.cell(target, columns["version"]).value or "")
        latest = _history_version(previous, release)
        already_latest = release.version_no in previous and len(data_rows) <= 1
        if not already_latest:
            sheet.cell(target, columns["version"]).value = latest
            date_cell = sheet.cell(target, columns["date"])
            date_cell.value = release.release_date
            date_cell.number_format = "@"
            if "author" in columns:
                sheet.cell(target, columns["author"]).value = release.released_by
            if "approved" in columns:
                sheet.cell(target, columns["approved"]).value = release.approved_by
            if "reviewed" in columns:
                sheet.cell(target, columns["reviewed"]).value = release.approved_by
        for row_index in reversed(data_rows[1:]):
            sheet.delete_rows(row_index)
        changes.append(
            Change(
                file_name,
                "xlsx",
                "release history",
                previous,
                latest,
                f"{sheet.title}!{sheet.cell(target, columns['version']).coordinate}",
                "VALIDATED" if already_latest else "UPDATED",
                "The version history shows only the latest version. Older version rows are not kept.",
            )
        )
    if not changes:
        changes.append(
            Change(file_name, "xlsx", "release history", "", "", "workbook", "MANUAL REVIEW", "No Version/Date history header was found. The title version is still updated when it is present.")
        )
    return changes


def _keep_recorded_jira(workbook, release: ReleaseData, file_name: str) -> list[Change]:
    """Leave the analysis Jira cell in place. New tickets are reported, not written over it."""
    recorded: list[tuple[str, str]] = []
    for sheet in workbook.worksheets:
        for row in sheet.iter_rows():
            for cell in row:
                if isinstance(cell, MergedCell) or not isinstance(cell.value, str):
                    continue
                value = cell.value.strip()
                if re.fullmatch(r"[A-Z][A-Z0-9]+-\d+", value):
                    recorded.append((f"{sheet.title}!{cell.coordinate}", value))
    if not recorded:
        return [
            Change(
                file_name,
                "xlsx",
                "jira",
                "",
                "",
                "workbook",
                "NOT FOUND",
                "No recorded Jira id was found. The JSON tickets were not inserted.",
            )
        ]
    changes = [
        Change(
            file_name,
            "xlsx",
            "jira",
            item_id,
            item_id,
            location,
            "VALIDATED",
            "The recorded analysis Jira id stays in this cell. It is not replaced.",
        )
        for location, item_id in recorded
    ]
    present = {item_id for _, item_id in recorded}
    extra = [ticket.ticket_id for ticket in release.jira_tickets if ticket.ticket_id not in present]
    if extra:
        changes.append(
            Change(
                file_name,
                "xlsx",
                "jira",
                "",
                ", ".join(extra),
                recorded[0][0],
                "MANUAL REVIEW",
                "These JSON tickets were not written over the recorded analysis id.",
            )
        )
    return changes


def _history_header(sheet) -> tuple[int, dict[str, int]] | None:
    for row in sheet.iter_rows():
        found: dict[str, int] = {}
        for cell in row:
            if not isinstance(cell.value, str):
                continue
            label = cell.value.strip().casefold()
            if label == "version":
                found["version"] = cell.column
            elif label == "date":
                found["date"] = cell.column
            elif label == "author":
                found["author"] = cell.column
            elif label == "approved by":
                found["approved"] = cell.column
            elif label == "reviewed by":
                found["reviewed"] = cell.column
        if "version" in found and "date" in found:
            return row[0].row, found
    return None


def _history_rows(sheet, header_row: int, version_column: int) -> list[int]:
    rows = []
    for row_index in range(header_row + 1, sheet.max_row + 1):
        value = sheet.cell(row_index, version_column).value
        if value is None or str(value).strip() == "":
            if rows:
                break
            continue
        rows.append(row_index)
    return rows


def _history_coordinates(sheet) -> set[str]:
    header = _history_header(sheet)
    if header is None:
        return set()
    header_row, columns = header
    protected = set()
    for row_index in range(header_row + 1, sheet.max_row + 1):
        value = sheet.cell(row_index, columns["version"]).value
        if value is None or str(value).strip() == "":
            break
        for column in columns.values():
            protected.add(sheet.cell(row_index, column).coordinate)
    return protected


def _history_version(previous: str, release: ReleaseData) -> str:
    updated = previous
    for old, new in version_forms(release.previous_version, release.version_no):
        updated = updated.replace(old, new)
    return updated or release.version_no


def _copy_style(source, target) -> None:
    if source.has_style:
        target.font = copy(source.font)
        target.fill = copy(source.fill)
        target.border = copy(source.border)
        target.alignment = copy(source.alignment)
        target.number_format = source.number_format
        target.protection = copy(source.protection)


def cell_is_release_date(value: object, old_date: str) -> bool:
    day, month, year = old_date.split("-")
    forms = {old_date, f"{day}/{month}/{year}", f"{year}-{month}-{day}"}
    if isinstance(value, str):
        return value.strip() in forms
    if isinstance(value, datetime):
        return value.strftime("%d-%m-%Y") == old_date
    if isinstance(value, date):
        return value.strftime("%d-%m-%Y") == old_date
    return False
