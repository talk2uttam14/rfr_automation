"""Product release-history rows. Document-revision tables are not product history."""

from __future__ import annotations

import re
import zipfile
from copy import deepcopy
from xml.etree import ElementTree as ET

from pathlib import Path

from version_manager import ReleaseData, version_forms
from validator import Change

WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
WORD_TEXT = WORD + "t"
WORD_BREAK = WORD + "br"
WORD_ROW = WORD + "tr"
WORD_CELL = WORD + "tc"
WORD_TABLE = WORD + "tbl"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
SRN_HEADER = ("release version", "release date", "description of the release")


def insert_release_notes_row(path, release: ReleaseData) -> list[Change]:
    """Insert the new release as the first history row. Older rows stay."""
    notes: list[Change] = []
    if not zipfile.is_zipfile(path):
        return notes
    written: list[tuple[zipfile.ZipInfo, bytes]] = []
    added = False
    with zipfile.ZipFile(path, "r") as source:
        for info in source.infolist():
            payload = source.read(info.filename)
            if info.filename == "word/document.xml":
                payload, added, row_notes = _insert_srn_row(payload, release, path.name)
                notes.extend(row_notes)
            written.append((info, payload))
    if added:
        temporary = path.with_suffix(path.suffix + ".tmp")
        with zipfile.ZipFile(temporary, "w") as target:
            for info, payload in written:
                target.writestr(info, payload)
        temporary.replace(path)
    return notes


def _insert_srn_row(payload: bytes, release: ReleaseData, file_name: str) -> tuple[bytes, bool, list[Change]]:
    try:
        root = ET.fromstring(payload)
    except ET.ParseError:
        return payload, False, []
    for table in root.iter(WORD_TABLE):
        rows = list(table.findall(WORD_ROW))
        if len(rows) < 2 or not _is_srn_history(rows[0]):
            continue
        cells = list(rows[1].findall(WORD_CELL))
        if len(cells) < 3:
            return payload, False, []
        current = _cell_text(cells[0])
        if release.version_no in current and release.previous_version not in current:
            return payload, False, [
                Change(
                    file_name,
                    "docx",
                    "release history",
                    current,
                    release.version_no,
                    "Release history first data row",
                    "SKIPPED",
                    "This version is already the newest history row.",
                )
            ]
        added = deepcopy(rows[1])
        added_cells = list(added.findall(WORD_CELL))
        version_text = _history_version(_cell_text(added_cells[0]), release)
        description = _history_description(_cell_text(added_cells[2]), release)
        _set_cell_text(added_cells[0], version_text)
        _set_cell_text(added_cells[1], release.release_date)
        _set_cell_text(added_cells[2], description)
        header_index = list(table).index(rows[0])
        table.insert(header_index + 1, added)
        note = Change(
            file_name,
            "docx",
            "release history",
            _cell_text(cells[0]),
            version_text,
            "Release history row inserted under the header",
            "UPDATED",
            "Newest-first order kept. Extra fields are in the description because the table has three columns.",
        )
        return serialize_word_xml(root, payload), True, [note]
    return payload, False, [
        Change(
            file_name,
            "docx",
            "release history",
            "",
            "",
            "document",
            "NOT FOUND",
            "No Release version / Release Date / Description table was found.",
        )
    ]


def current_history_date(path) -> str | None:
    return current_release_date(path)


def current_release_date(path) -> str | None:
    """Prefer the active release date in the document body over a stale history row."""
    text = _document_text(path)
    for pattern in (
        r"released on\s+(\d{2}-\d{2}-\d{4})",
        r"date of release\s*:?\s*(\d{2}-\d{2}-\d{4})",
        r"release date\s*:?\s*(\d{2}-\d{2}-\d{4})",
    ):
        match = re.search(pattern, text, re.I)
        if match:
            return match.group(1)
    if not zipfile.is_zipfile(path):
        return None
    with zipfile.ZipFile(path) as archive:
        if "word/document.xml" not in archive.namelist():
            return None
        root = ET.fromstring(archive.read("word/document.xml"))
    for table in root.iter(WORD_TABLE):
        rows = list(table.findall(WORD_ROW))
        if len(rows) > 1 and _is_srn_history(rows[0]):
            cells = list(rows[1].findall(WORD_CELL))
            if len(cells) > 1:
                return _cell_text(cells[1]) or None
    return None


def history_text_ids(root: ET.Element) -> set[int]:
    skipped: set[int] = set()
    for table in root.iter(WORD_TABLE):
        rows = list(table.findall(WORD_ROW))
        if rows and _is_srn_history(rows[0]):
            skipped.update(id(node) for node in table.iter(WORD_TEXT))
    return skipped


def _history_description(previous: str, release: ReleaseData) -> str:
    """The new history description is only the Jira id and description from the release JSON."""
    del previous
    lines: list[str] = []
    for ticket in release.jira_tickets:
        lines.append(ticket.ticket_id)
        if ticket.description:
            lines.append(ticket.description)
    return "\n".join(lines)


def _swap_version(text: str, release: ReleaseData) -> str:
    for old, new in version_forms(release.previous_version, release.version_no):
        text = text.replace(old, new)
    return text


def _history_version(text: str, release: ReleaseData) -> str:
    swapped = _swap_version(text, release)
    if swapped != text:
        return swapped
    match = re.search(r"(?:vX\.?|X\.)?\d+(?:\.\d+){2,}", text, re.I)
    if not match:
        return release.version_no
    return text[:match.start()] + _spell_like(match.group(0), release.version_no) + text[match.end():]


def _spell_like(sample: str, version_no: str) -> str:
    core = version_no.strip()
    if core[:2].lower() == "vx":
        core = core[2:].lstrip(".")
    elif core[:1].lower() == "v":
        core = core[1:].lstrip(".")
    elif core[:2].lower() == "x.":
        core = core[2:]
    token = sample.strip()
    if token.lower().startswith("vx"):
        return "vX." + core
    if token.lower().startswith("x."):
        return "X." + core
    if token.lower().startswith("v"):
        return "v" + core
    return core


def _document_text(path) -> str:
    if not zipfile.is_zipfile(path):
        try:
            return Path(path).read_text(encoding="utf-8")
        except OSError:
            return ""
    with zipfile.ZipFile(path) as archive:
        if "word/document.xml" not in archive.namelist():
            return ""
        root = ET.fromstring(archive.read("word/document.xml"))
    return "".join(node.text or "" for node in root.iter(WORD_TEXT))


def _is_srn_history(row: ET.Element) -> bool:
    cells = [_cell_text(cell).strip().casefold() for cell in row.findall(WORD_CELL)]
    return tuple(cells[:3]) == SRN_HEADER


def serialize_word_xml(root: ET.Element, original: bytes) -> bytes:
    """Write Word XML with the source prefixes. Dropped Ignorable prefixes make Word offer recovery."""
    namespaces = {
        prefix.decode("ascii"): uri.decode("utf-8")
        for prefix, uri in re.findall(br'xmlns:([A-Za-z_][\w.\-]*)="([^"]+)"', original)
    }
    for prefix, uri in namespaces.items():
        ET.register_namespace(prefix, uri)
    body = ET.tostring(root, encoding="utf-8")
    ignorable = re.search(br'Ignorable="([^"]*)"', body)
    if ignorable:
        start, end = _root_start_tag(body)
        declared = body[start:end]
        missing = [
            f' xmlns:{prefix}="{namespaces[prefix]}"'.encode()
            for prefix in ignorable.group(1).decode("ascii").split()
            if prefix in namespaces and f'xmlns:{prefix}='.encode() not in declared
        ]
        if missing:
            body = body[:end] + b"".join(missing) + body[end:]
    return b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n' + body


def _root_start_tag(body: bytes) -> tuple[int, int]:
    start = body.find(b"<")
    end = body.find(b">", start)
    return start, end


def _cell_text(cell: ET.Element) -> str:
    return "".join(node.text or "" for node in cell.iter(WORD_TEXT))


def _set_cell_text(cell: ET.Element, text: str) -> None:
    nodes = list(cell.iter(WORD_TEXT))
    if not nodes:
        return
    lines = text.split("\n")
    first = nodes[0]
    first.text = lines[0]
    first.set(XML_SPACE, "preserve")
    for node in nodes[1:]:
        node.text = ""
    run = _parent(cell, first)
    if run is None:
        return
    anchor = first
    for line in lines[1:]:
        break_mark = ET.Element(WORD_BREAK)
        line_node = ET.Element(WORD_TEXT)
        line_node.text = line
        line_node.set(XML_SPACE, "preserve")
        index = list(run).index(anchor) + 1
        run.insert(index, break_mark)
        run.insert(index + 1, line_node)
        anchor = line_node


def _parent(root: ET.Element, child: ET.Element) -> ET.Element | None:
    for parent in root.iter():
        if child in list(parent):
            return parent
    return None
