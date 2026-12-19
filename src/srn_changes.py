"""Fill the Software Release Notes change tables from the release JSON.

The base document keeps one Module / Feature / Sub Feature table under
New Features, plain "None" lines for API and modified-feature text, and a
mobile-application table under MOBILE_APPLICATIONS. Those are the only
parts this module rewrites.
"""

from __future__ import annotations

import zipfile
from copy import deepcopy
from xml.etree import ElementTree as ET

from release_history import serialize_word_xml
from validator import Change
from version_manager import FeatureChangeSet, MobileApplication, ReleaseData, ReleaseFeature

WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
WORD_TEXT = WORD + "t"
WORD_ROW = WORD + "tr"
WORD_CELL = WORD + "tc"
WORD_TABLE = WORD + "tbl"
WORD_PARAGRAPH = WORD + "p"
WORD_MERGE = WORD + "vMerge"
WORD14 = "{http://schemas.microsoft.com/office/word/2010/wordml}"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def apply_srn_release_changes(path, release: ReleaseData) -> list[Change]:
    if not zipfile.is_zipfile(path):
        return []
    written: list[tuple[zipfile.ZipInfo, bytes]] = []
    notes: list[Change] = []
    changed = False
    with zipfile.ZipFile(path, "r") as source:
        for info in source.infolist():
            payload = source.read(info.filename)
            if info.filename == "word/document.xml":
                payload, changed, notes = _apply(payload, release, path.name)
            written.append((info, payload))
    if changed:
        temporary = path.with_suffix(path.suffix + ".tmp")
        with zipfile.ZipFile(temporary, "w") as target:
            for info, payload in written:
                target.writestr(info, payload)
        temporary.replace(path)
    return notes


def _apply(payload: bytes, release: ReleaseData, file_name: str) -> tuple[bytes, bool, list[Change]]:
    try:
        root = ET.fromstring(payload)
    except ET.ParseError:
        return payload, False, []
    body = root.find(WORD + "body")
    if body is None:
        return payload, False, []
    notes: list[Change] = []
    changed = False
    section = ""
    label = ""
    feature_tables: dict[str, ET.Element] = {}
    targets: dict[tuple[str, str], ET.Element] = {}
    mobile_table: ET.Element | None = None
    previous_text = ""
    for child in list(body):
        if child.tag == WORD_PARAGRAPH:
            text = _paragraph_text(child).strip()
            if _is_heading(child, "2") or _is_heading(child, "1"):
                section = _section_name(text)
                label = ""
            elif text.casefold().rstrip(":") in {"apis", "features"}:
                label = "apis" if text.casefold().startswith("api") else "features"
            elif text and section and (label == "apis" or label == "features" and text.casefold() == "none") and (section, label) not in targets:
                targets[(section, label)] = child
            if text:
                previous_text = text
            continue
        if child.tag != WORD_TABLE:
            continue
        header = _row_text(child.find(WORD_ROW)) if child.find(WORD_ROW) is not None else []
        if section and label == "features" and header[:3] == ["Module", "Feature", "Sub Feature"]:
            feature_tables.setdefault(section, child)
        if previous_text == "MOBILE_APPLICATIONS":
            mobile_table = child
        previous_text = ""

    changed |= _fill_api_line(targets.get(("new", "apis")), release.new_features, notes, file_name, "New features")
    changed |= _fill_api_line(targets.get(("modified", "apis")), release.modified_features, notes, file_name, "Modified features")
    feature_table = feature_tables.get("new")
    if release.new_features.features or release.new_features.configured:
        if feature_table is None:
            notes.append(_missing(file_name, "new feature table", "No Module / Feature / Sub Feature table was found."))
        else:
            _replace_feature_rows(feature_table, release.new_features.features)
            notes.extend(_updated(file_name, "new features", feature, "Replaced the new-feature table from the release JSON.")
                         for feature in ([item.feature for item in release.new_features.features] or ["None"]))
            changed = True
    if "modified" in feature_tables and (release.modified_features.configured or release.modified_features.features):
        _replace_feature_rows(feature_tables["modified"], release.modified_features.features)
        notes.extend(_updated(file_name, "modified features", feature, "Replaced the modified-feature table from the release JSON.")
                     for feature in ([item.feature for item in release.modified_features.features] or ["None"]))
        changed = True
    elif release.modified_features.features:
        anchor = targets.get(("modified", "features"))
        if feature_table is None or anchor is None:
            notes.append(_missing(file_name, "modified feature table", "The modified-features section has no place to add the table."))
        else:
            table = _copy_markup(feature_table)
            _replace_feature_rows(table, release.modified_features.features)
            _set_paragraph_text(anchor, "")
            body.insert(list(body).index(anchor) + 1, table)
            notes.extend(_updated(file_name, "modified features", item.feature, "Added a Module / Feature / Sub Feature table in the same format as the base table.") for item in release.modified_features.features)
            changed = True
    modified_handled = False
    if release.mobile_applications or release.mobile_applications_configured:
        if mobile_table is None:
            notes.append(_missing(file_name, "mobile applications", "No table follows MOBILE_APPLICATIONS."))
        else:
            _replace_mobile_rows(mobile_table, release.mobile_applications)
            notes.extend(_updated(file_name, "mobile applications", name, "Updated the mobile application names and files from the release JSON.")
                         for name in ([item.file for item in release.mobile_applications] or ["None"]))
            changed = True
    if "modified" in feature_tables and (release.modified_features.configured or release.modified_features.features):
        modified_handled = True
    elif release.modified_features.features and feature_table is not None and targets.get(("modified", "features")) is not None:
        modified_handled = True
    if feature_table is None and _fill_paragraph_section(body, "new", release.new_features, notes, file_name, "New features"):
        notes = [note for note in notes if not (note.status == "NOT FOUND" and note.field.casefold() in {"new feature table", "new features apis"})]
        changed = True
    if not modified_handled and _fill_paragraph_section(body, "modified", release.modified_features, notes, file_name, "Modified features"):
        notes = [note for note in notes if not (note.status == "NOT FOUND" and note.field.casefold() in {"modified feature table", "modified features apis"})]
        changed = True
    if mobile_table is None and (release.mobile_applications or release.mobile_applications_configured):
        if _fill_mobile_paragraphs(body, release, notes, file_name):
            notes = [note for note in notes if not (note.status == "NOT FOUND" and note.field.casefold() == "mobile applications")]
            changed = True
    if not changed:
        return payload, False, notes
    return serialize_word_xml(root, payload), True, notes


def _fill_paragraph_section(body, section: str, changes: FeatureChangeSet, notes: list[Change], file_name: str, label: str) -> bool:
    if not changes.features and not changes.apis and not changes.configured:
        return False
    paragraphs = [child for child in list(body) if child.tag == WORD_PARAGRAPH]
    start = None
    content = []
    for paragraph in paragraphs:
        text = _paragraph_text(paragraph).strip()
        if _is_toc(text):
            continue
        current = _section_name(text)
        if current == section and start is None:
            start = paragraph
            content = []
            continue
        if start is None:
            continue
        if current or _is_major_heading(text) or "software file names" in text.casefold():
            break
        if text:
            content.append(paragraph)
    if start is None:
        notes.append(_missing(file_name, f"{label} APIs", "The APIs line was not found."))
        notes.append(_missing(file_name, f"{label.lower()} table" if section == "new" else "modified feature table",
                              "No Module / Feature / Sub Feature table was found." if section == "new"
                              else "The modified-features section has no place to add the table."))
        return False
    lines = []
    for feature in changes.features:
        parts = [part for part in (feature.module, feature.feature, feature.submodule) if part]
        lines.append(" / ".join(parts) if parts else feature.feature)
    for api in changes.apis:
        lines.append(f"{api.name}: {api.description}" if api.description else api.name)
    text = "\n".join(lines) or "None"
    if content:
        _set_paragraph_text(content[0], text)
        for extra in content[1:]:
            _set_paragraph_text(extra, "")
    else:
        paragraph = deepcopy(start)
        _set_paragraph_text(paragraph, text)
        body.insert(list(body).index(start) + 1, paragraph)
    notes.append(_updated(file_name, label, text, "Updated the release-note section from the release JSON."))
    return True


def _fill_mobile_paragraphs(body, release: ReleaseData, notes: list[Change], file_name: str) -> bool:
    lines = [f"{item.application}: {item.file}" if item.file else item.application for item in release.mobile_applications] or ["None"]
    text = "\n".join(lines)
    anchor = None
    for child in list(body):
        if child.tag == WORD_PARAGRAPH and "software file names" in _paragraph_text(child).casefold() and not _is_toc(_paragraph_text(child)):
            anchor = child
            break
    if anchor is None:
        notes.append(_missing(file_name, "mobile applications", "No table follows MOBILE_APPLICATIONS."))
        return False
    paragraph = deepcopy(anchor)
    _set_paragraph_text(paragraph, text)
    body.insert(list(body).index(anchor) + 1, paragraph)
    notes.append(_updated(file_name, "mobile applications", text, "Updated the mobile application names and files from the release JSON."))
    return True


def _is_toc(text: str) -> bool:
    return text.count(".") > 8


def _is_major_heading(text: str) -> bool:
    folded = text.casefold().strip()
    return folded.startswith(("2.3", "2.4", "2.5", "2.6", "3 ", "3.", "4 ", "4.", "5 ", "5.", "6 ", "6.")) or "deprecated" in folded or folded.startswith("3 prerequisites")


def _fill_api_line(paragraph: ET.Element | None, changes: FeatureChangeSet, notes: list[Change], file_name: str, section: str) -> bool:
    if not changes.apis and not changes.configured:
        return False
    if paragraph is None:
        notes.append(_missing(file_name, f"{section} APIs", "The APIs line was not found."))
        return False
    lines = []
    for api in changes.apis:
        lines.append(f"{api.name}: {api.description}" if api.description else api.name)
    if not lines and _paragraph_text(paragraph).strip().casefold() == "none":
        return False
    _set_paragraph_text(paragraph, "\n".join(lines) or "None")
    notes.extend(_updated(file_name, f"{section} APIs", name, "Updated the API changes from the release JSON.")
                 for name in ([api.name for api in changes.apis] or ["None"]))
    return True


def _replace_feature_rows(table: ET.Element, features: list[ReleaseFeature]) -> None:
    rows = table.findall(WORD_ROW)
    if len(rows) < 2:
        return
    template = deepcopy(rows[1])
    for row in rows[1:]:
        table.remove(row)
    previous_module = None
    for feature in features or [ReleaseFeature("None", "", "")]:
        row = _copy_markup(template)
        same_module = feature.module == previous_module
        cells = row.findall(WORD_CELL)
        if len(cells) >= 3:
            _set_cell_text(cells[0], "" if same_module else feature.module)
            _set_merge(cells[0], "continue" if same_module else "restart")
            _set_cell_text(cells[1], feature.feature)
            _set_merge(cells[1], None)
            _set_cell_text(cells[2], feature.submodule or "\u00a0")
            _set_merge(cells[2], None)
        table.append(row)
        previous_module = feature.module


def _replace_mobile_rows(table: ET.Element, applications: list[MobileApplication]) -> None:
    rows = table.findall(WORD_ROW)
    if not rows:
        return
    template = deepcopy(rows[0])
    for row in rows:
        table.remove(row)
    for item in applications or [MobileApplication("None", "")]:
        row = _copy_markup(template)
        cells = row.findall(WORD_CELL)
        if len(cells) >= 2:
            _set_cell_text(cells[0], item.application)
            _set_cell_text(cells[1], item.file)
        table.append(row)


def _set_merge(cell: ET.Element, value: str | None) -> None:
    properties = cell.find(WORD + "tcPr")
    if properties is None:
        properties = ET.Element(WORD + "tcPr")
        cell.insert(0, properties)
    for child in list(properties):
        if child.tag == WORD_MERGE:
            properties.remove(child)
    if value is None:
        return
    merge = ET.Element(WORD_MERGE)
    merge.set(WORD + "val", value)
    preceding = {WORD + suffix for suffix in ("cnfStyle", "tcW", "gridSpan", "hMerge")}
    index = next((index for index, child in enumerate(properties) if child.tag not in preceding), len(properties))
    properties.insert(index, merge)


def _copy_markup(element: ET.Element) -> ET.Element:
    clone = deepcopy(element)
    for node in clone.iter():
        for attribute in ("paraId", "textId"):
            node.attrib.pop(WORD14 + attribute, None)
    return clone


def _set_cell_text(cell: ET.Element, text: str) -> None:
    nodes = list(cell.iter(WORD_TEXT))
    if not nodes:
        return
    nodes[0].text = text
    nodes[0].set(XML_SPACE, "preserve")
    for node in nodes[1:]:
        node.text = ""


def _set_paragraph_text(paragraph: ET.Element, text: str) -> None:
    nodes = list(paragraph.iter(WORD_TEXT))
    if not nodes:
        return
    for parent in paragraph.iter():
        for line_break in list(parent.findall(WORD + "br")):
            if line_break.get(WORD + "type", "textWrapping") == "textWrapping":
                parent.remove(line_break)
    lines = text.split("\n")
    nodes[0].text = lines[0]
    nodes[0].set(XML_SPACE, "preserve")
    for node in nodes[1:]:
        node.text = ""
    run = None
    for parent in paragraph.iter():
        if nodes[0] in list(parent):
            run = parent
            break
    if run is None:
        return
    anchor = nodes[0]
    for line in lines[1:]:
        break_mark = ET.Element(WORD + "br")
        line_node = ET.Element(WORD_TEXT)
        line_node.text = line
        line_node.set(XML_SPACE, "preserve")
        index = list(run).index(anchor) + 1
        run.insert(index, break_mark)
        run.insert(index + 1, line_node)
        anchor = line_node


def _paragraph_text(paragraph: ET.Element) -> str:
    return "".join(node.text or "" for node in paragraph.iter(WORD_TEXT))


def _row_text(row: ET.Element | None) -> list[str]:
    if row is None:
        return []
    return ["".join(node.text or "" for node in cell.iter(WORD_TEXT)).strip() for cell in row.findall(WORD_CELL)]


def _is_heading(paragraph: ET.Element, level: str) -> bool:
    properties = paragraph.find(WORD + "pPr")
    if properties is None:
        return False
    style = properties.find(WORD + "pStyle")
    if style is None:
        return False
    name = style.get(WORD + "val") or ""
    return name in {f"Heading{level}", f"Heading {level}"}


def _section_name(text: str) -> str:
    folded = text.casefold()
    if "new features" in folded:
        return "new"
    if "modified" in folded or "existing features" in folded:
        return "modified"
    return ""


def _updated(file_name: str, field: str, new_value: str, remarks: str) -> Change:
    return Change(file_name, "docx", field, "", new_value, "Changes in this Release", "UPDATED", remarks)


def _missing(file_name: str, field: str, remarks: str) -> Change:
    return Change(file_name, "docx", field, "", "", "Changes in this Release", "NOT FOUND", remarks)
