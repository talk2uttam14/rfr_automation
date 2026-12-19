"""Run-aware Word updates. Historical release-history rows are not rewritten."""

from __future__ import annotations

import zipfile
from xml.etree import ElementTree as ET

from release_history import history_text_ids, insert_release_notes_row, serialize_word_xml
from srn_changes import apply_srn_release_changes
from validator import Change
from version_manager import ReleaseData, oam_version_forms, version_forms

WORD_TEXT = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t"


def update_docx(path, release: ReleaseData, role: str, active_date: str | None) -> list[Change]:
    changes: list[Change] = []
    if role == "release_notes":
        changes.extend(insert_release_notes_row(path, release))
    if role == "oam":
        replaced = _replace_active_version(path, release, None, oam_version_forms(release.previous_version, release.version_no))
        changes.append(
            Change(
                path.name,
                "docx",
                "product version",
                release.previous_version,
                release.version_no,
                "OAM body and headers",
                "UPDATED" if replaced else "NOT FOUND",
                (
                    f"Replaced the v10 spelling with the vX form in {replaced} place(s). Other version text was left unchanged."
                    if replaced
                    else "The OAM product version spelling was not found."
                ),
            )
        )
        return changes
    if role == "installation_manual":
        replaced = _replace_active_version(path, release, None)
        changes.append(
            Change(
                path.name,
                "docx",
                "product version",
                release.previous_version,
                release.version_no,
                "cover and body",
                "UPDATED" if replaced else "NOT FOUND",
                (
                    f"Replaced the product version in {replaced} place(s), including text split across runs."
                    if replaced
                    else "The product version token was not found in the installation-manual body."
                ),
            )
        )
        return changes
    if role == "fsd":
        changes.append(
            Change(
                path.name,
                "docx",
                "product version",
                release.previous_version,
                release.version_no,
                "document revision table",
                "VALIDATED",
                "The revision table records document drafts such as 1.0 and 1.1. No product-release row is added.",
            )
        )
        return changes
    replaced = _replace_active_version(path, release, active_date if role == "release_notes" else None)
    if replaced:
        changes.append(
            Change(
                path.name,
                "docx",
                "product version",
                release.previous_version,
                release.version_no,
                "paragraphs, tables, headers, and footers outside release history",
                "UPDATED",
                f"Replaced the active version in {replaced} place(s). History rows were not rewritten.",
            )
        )
    else:
        changes.append(
            Change(
                path.name,
                "docx",
                "product version",
                release.previous_version,
                release.version_no,
                role,
                "NOT FOUND",
                "The active version token was not found outside a release-history table.",
            )
        )
    if role == "release_notes":
        changes.extend(apply_srn_release_changes(path, release))
    if not release.jira_tickets:
        changes.append(
            Change(
                path.name,
                "docx",
                "jira_tickets",
                "",
                "",
                "new release-history description",
                "NOT FOUND",
                "No Jira tickets were supplied in the release JSON.",
            )
        )
        return changes
    for ticket in release.jira_tickets:
        changes.append(
            Change(
                path.name,
                "docx",
                "jira ticket",
                "",
                ticket.ticket_id,
                "new release-history description",
                "VALIDATED",
                "The new history description contains this Jira id from the release JSON.",
            )
        )
        if ticket.description:
            changes.append(
                Change(
                    path.name,
                    "docx",
                    "jira description",
                    "",
                    ticket.description,
                    "new release-history description",
                    "VALIDATED",
                    "The new history description contains this Jira description from the release JSON.",
                )
            )
    return changes


def _replace_active_version(path, release: ReleaseData, active_date: str | None, forms: list[tuple[str, str]] | None = None) -> int:
    if not zipfile.is_zipfile(path):
        return 0
    written: list[tuple[zipfile.ZipInfo, bytes]] = []
    total = 0
    with zipfile.ZipFile(path, "r") as source:
        for info in source.infolist():
            payload = source.read(info.filename)
            if info.filename.startswith("word/") and info.filename.endswith(".xml"):
                payload, count = _replace_xml(payload, release, active_date, info.filename == "word/document.xml", forms)
                total += count
            written.append((info, payload))
    if total:
        temporary = path.with_suffix(path.suffix + ".tmp")
        with zipfile.ZipFile(temporary, "w") as target:
            for info, payload in written:
                target.writestr(info, payload)
        temporary.replace(path)
    return total


def _replace_xml(
    payload: bytes,
    release: ReleaseData,
    active_date: str | None,
    skip_history: bool,
    forms: list[tuple[str, str]] | None = None,
) -> tuple[bytes, int]:
    try:
        root = ET.fromstring(payload)
    except ET.ParseError:
        return payload, 0
    skip = history_text_ids(root) if skip_history else set()
    nodes = list(root.iter(WORD_TEXT))
    count = 0
    for old, new in (forms or version_forms(release.previous_version, release.version_no)):
        count += _replace_tokens(nodes, old, new, skip)
    if active_date and active_date != release.release_date:
        count += _replace_tokens(nodes, active_date, release.release_date, skip)
    if count == 0:
        return payload, 0
    return serialize_word_xml(root, payload), count


def _replace_tokens(nodes: list[ET.Element], old: str, new: str, skip: set[int]) -> int:
    if not old or old == new:
        return 0
    count = 0
    for node in nodes:
        if id(node) in skip:
            continue
        if node.text and old in node.text:
            node.text = node.text.replace(old, new)
            count += 1
    count += _replace_split(nodes, old, new, skip)
    count += _replace_across_runs(nodes, old, new, skip)
    return count


def _replace_split(nodes: list[ET.Element], old: str, new: str, skip: set[int]) -> int:
    count = 0
    index = 0
    while index < len(nodes):
        combined = ""
        pieces: list[ET.Element] = []
        cursor = index
        matched = False
        while cursor < len(nodes) and len(combined) < len(old):
            if id(nodes[cursor]) in skip:
                break
            text = nodes[cursor].text or ""
            if not text or not old.startswith(combined + text):
                break
            combined += text
            pieces.append(nodes[cursor])
            cursor += 1
            if combined == old and len(pieces) > 1:
                _write_split(pieces, new)
                count += 1
                index = cursor
                matched = True
                break
        if not matched:
            index += 1
    return count


def _replace_across_runs(nodes: list[ET.Element], old: str, new: str, skip: set[int]) -> int:
    """Replace a version that ends one run and continues in the next."""
    count = 0
    index = 0
    while index < len(nodes):
        node = nodes[index]
        text = node.text or ""
        if id(node) in skip or not _ends_with_version_prefix(text, old):
            index += 1
            continue
        pieces = [node]
        combined = text
        cursor = index + 1
        while old not in combined and cursor < len(nodes) and len(pieces) < 12:
            if id(nodes[cursor]) in skip:
                break
            pieces.append(nodes[cursor])
            combined += nodes[cursor].text or ""
            cursor += 1
        if old not in combined:
            index += 1
            continue
        start = combined.find(old)
        pieces[0].text = combined[:start] + new + combined[start + len(old):]
        for extra in pieces[1:]:
            extra.text = ""
        count += 1
        index = cursor
    return count


def _ends_with_version_prefix(text: str, old: str) -> bool:
    return any(text.endswith(old[:size]) for size in range(1, len(old)))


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
