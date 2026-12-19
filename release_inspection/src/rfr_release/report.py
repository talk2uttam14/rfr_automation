from __future__ import annotations

import json
import re
from collections import defaultdict

from rfr_release.models import DocumentRecord, Inventory
from rfr_release.patterns import RELEASE_VERSION_RE, is_release_family, unique_matches


def write_reports(inventory: Inventory, json_path: str, markdown_path: str) -> None:
    from pathlib import Path

    destination_json = Path(json_path)
    destination_md = Path(markdown_path)
    destination_json.parent.mkdir(parents=True, exist_ok=True)
    destination_json.write_text(json.dumps(inventory.to_dict(), indent=2) + "\n", encoding="utf-8")
    destination_md.write_text(render_markdown(inventory), encoding="utf-8")


def render_markdown(inventory: Inventory) -> str:
    lines = [
        "# RFR document inventory",
        "",
        "Phase 1 inspection only. No source document was modified, and no update mapping has been approved.",
        "",
        f"Source: `{inventory.source}`",
        f"templates/ directory present: {'yes' if inventory.templates_directory_present else 'no'}",
        "",
        "The supplied files are in the workspace root and in zip archives. There is no `templates` directory.",
        "PDF files are not edited. A PDF is paired below only when an editable file with the same name exists in the supplied set.",
        "The summary table shows product-release tokens (`vX…` or five-part numbers). Dependency versions remain in each document section.",
        "Jira matching ignores technical tokens such as SHA, UTF, CWE, ORA, KAFKA, and TC.",
        "",
        "## Repeated release information",
        "",
    ]
    lines.extend(_cross_document(inventory.documents))
    lines.extend(["", "## Inconsistencies observed", ""])
    lines.extend(_inconsistencies(inventory.documents))
    lines.extend(["", "## Documents", ""])
    for record in inventory.documents:
        lines.extend(_document_section(record))
    return "\n".join(lines).rstrip() + "\n"


def _cross_document(documents: list[DocumentRecord]) -> list[str]:
    lines = [
        "| Document | Format | Editable source | Versions observed | Dates observed | Jira keys observed | History tables |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    if not documents:
        lines.append("| — | — | — | — | — | — | — |")
        return lines
    for record in documents:
        if record.format == "zip":
            continue
        lines.append(
            "| {name} | {fmt} | {source} | {versions} | {dates} | {jira} | {history} |".format(
                name=_cell(record.path),
                fmt=record.format,
                source=_cell(record.editable_source or "none found"),
                versions=_cell(", ".join(_release_values(record)) or "—"),
                dates=_cell(", ".join(item.value for item in record.dates) or "—"),
                jira=_cell(", ".join(item.value for item in record.jira_keys) or "—"),
                history=str(sum(1 for table in record.tables if table.history_candidate)),
            )
        )
    return lines


def _inconsistencies(documents: list[DocumentRecord]) -> list[str]:
    by_version: dict[str, list[str]] = defaultdict(list)
    notes: list[str] = []
    for record in documents:
        if record.format == "zip":
            continue
        for item in record.versions:
            if is_release_family(item.value) and _release_key(item.value).startswith("10."):
                by_version[_release_key(item.value)].append(record.path)
        filename_versions = [token for token in unique_matches(RELEASE_VERSION_RE, record.name) if is_release_family(token)]
        body_versions = _release_values(record)
        filename_keys = {_release_key(token) for token in filename_versions}
        body_keys = {_release_key(value) for value in body_versions}
        missing_from_body = [token for token in filename_versions if _release_key(token) not in body_keys]
        extra_in_body = [value for value in body_versions if _release_key(value) not in filename_keys]
        if missing_from_body:
            notes.append(
                f"- `{record.path}` filename contains {', '.join(missing_from_body)}, which was not found in the document body. Body release tokens: {', '.join(body_versions) or 'none'}."
            )
        elif filename_versions and extra_in_body:
            sample = ", ".join(extra_in_body[:6])
            more = "" if len(extra_in_body) <= 6 else f" and {len(extra_in_body) - 6} more"
            notes.append(
                f"- `{record.path}` filename matches {', '.join(filename_versions)}, and the body also contains {sample}{more}."
            )
        if record.format == "pdf" and record.editable_source is None:
            notes.append(f"- `{record.path}` has no editable source with the same name in the supplied files. It was not reconstructed.")
        if record.error:
            notes.append(f"- `{record.path}` could not be fully inspected: {record.error}")
    if len(by_version) > 1:
        notes.insert(0, "- More than one release-version token was found across the supplied documents:")
        for version, paths in sorted(by_version.items()):
            unique_paths = sorted(set(paths))
            notes.append(f"  - `{version}` in {len(unique_paths)} document(s).")
    if not notes:
        notes.append("- No cross-document inconsistency was detected by the filename and token checks.")
    notes.append("- These are observations. They are not approved field mappings.")
    return notes


def _document_section(record: DocumentRecord) -> list[str]:
    lines = [
        f"### {record.path}",
        "",
        f"- Format: {record.format}",
        f"- Role: {record.role}",
        f"- Size: {record.size_bytes} bytes",
        f"- SHA-256: `{record.sha256}`",
        f"- Editable: {'yes' if record.editable else 'no'}",
        f"- Editable source: {record.editable_source or 'none found'}",
    ]
    if record.container:
        lines.append(f"- Inside archive: {record.container}")
    if record.error:
        lines.append(f"- Inspection error: {record.error}")
    if record.page_setup:
        lines.append("- Page setup:")
        for setup in record.page_setup:
            margins = ", ".join(f"{name} {value}" for name, value in setup.margins_inches.items())
            lines.append(
                f"  - Section {setup.section}: {setup.page_width_inches} x {setup.page_height_inches} in; margins {margins}"
            )
    _bullet_block(lines, "Headers", record.headers[:8])
    _bullet_block(lines, "Footers", record.footers[:8])
    _bullet_block(lines, "Headings", record.headings[:20])
    _bullet_block(lines, "Change-related sections", record.change_sections[:20])
    if record.labeled_fields:
        lines.append("- Labeled fields:")
        for field in record.labeled_fields[:20]:
            lines.append(f"  - {field.location}: {field.label} = {field.value}")
    _value_block(lines, "Version locations", record.versions)
    _value_block(lines, "Date locations", record.dates)
    _value_block(lines, "Jira locations", record.jira_keys)
    if record.tables:
        lines.append("- Tables:")
        for table in record.tables[:25]:
            marker = "history candidate" if table.history_candidate else "table"
            lines.append(
                f"  - {table.location}: {table.rows} rows x {table.columns} columns ({marker}); header: {' | '.join(table.header) or '—'}"
            )
            if table.row_samples:
                lines.append("    - First rows:")
                for sample in table.row_samples:
                    lines.append(f"      - {sample}")
            if table.versions:
                lines.append(f"    - Versions in table: {', '.join(table.versions)}")
            if table.dates:
                lines.append(f"    - Dates in table: {', '.join(table.dates)}")
            if table.last_row_preview:
                lines.append(f"    - Last row preview: {' | '.join(table.last_row_preview)}")
    if record.split_run_version_count:
        lines.append(
            f"- Version tokens split across Word runs: {record.split_run_version_count} paragraph(s). A later update must not replace the whole paragraph."
        )
    for note in record.notes:
        lines.append(f"- Note: {note}")
    lines.append("")
    return lines


def _value_block(lines: list[str], title: str, values: list[object]) -> None:
    if not values:
        return
    lines.append(f"- {title}:")
    for item in values:
        value = getattr(item, "value")
        count = getattr(item, "count")
        locations = getattr(item, "locations")
        sample = "; ".join(locations[:6])
        lines.append(f"  - `{value}` x{count}: {sample}")


def _bullet_block(lines: list[str], title: str, values: list[str]) -> None:
    if not values:
        return
    lines.append(f"- {title}:")
    for value in values:
        lines.append(f"  - {value}")


def _release_key(value: str) -> str:
    return re.sub(r"(?i)^v(?:x)?\.?", "", value.strip()).casefold()


def _release_values(record: DocumentRecord) -> list[str]:
    return [item.value for item in record.versions if is_release_family(item.value) and _release_key(item.value).startswith("10.")]


def _cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")
