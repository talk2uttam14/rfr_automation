"""Jira sign-in, project listing, and last-approved document download for Release Studio."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

from web_release import DOCS, MAX_FILE, PortalError, safe_name, suggested

RFR_PROJECT_KEY = "RFR"
PROJECT_FIELD = "Project associated to Release"
ACCEPTANCE_FIELD = "Release Acceptance Status"
ACCEPTANCE_VALUE = "dqa go"
RELEASE_TYPE_FIELD = "Release Type"
CLIENT_NAME_FIELD = "Client Name"
CLIENT_LOCATION_FIELD = "Client Location"
PRODUCT_VERSION_FIELD = "Product Version Details"
NAME_FIELD = "Name"
SEARCH_FIELDS = "*navigable,attachment"
VERSION_TAIL = re.compile(r"^(.*?)(\d+(?:\.\d+)+)$")
VX_VERSION = re.compile(r"vX\.?\d+(?:\.\d+){2,}", re.I)
IDENTITY_FIELDS = {ACCEPTANCE_FIELD, RELEASE_TYPE_FIELD, CLIENT_NAME_FIELD, CLIENT_LOCATION_FIELD,
                   PRODUCT_VERSION_FIELD, NAME_FIELD}


def format_value(value) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    if isinstance(value, list):
        return ", ".join(part for part in (format_value(item) for item in value) if part)
    if isinstance(value, dict):
        if value.get("type") == "doc":
            return adf_to_text(value).strip()
        for key in ("displayName", "value", "name", "text"):
            if value.get(key):
                return str(value[key]).strip()
        if value.get("emailAddress"):
            return str(value["emailAddress"])
        return ""
    return str(value).strip()


def adf_to_text(node) -> str:
    if node is None:
        return ""
    if isinstance(node, str):
        return node
    if isinstance(node, list):
        return "".join(adf_to_text(child) for child in node)
    if not isinstance(node, dict):
        return str(node)
    node_type = node.get("type")
    if node_type == "text":
        return node.get("text") or ""
    if node_type == "hardBreak":
        return "\n"
    text = "".join(adf_to_text(child) for child in node.get("content") or [])
    if node_type in {"paragraph", "heading", "blockquote", "codeBlock"}:
        return text + "\n"
    if node_type == "listItem":
        return "- " + text.strip() + "\n"
    return text


def parse_when(value: str) -> datetime:
    text = (value or "").strip().replace("Z", "+0000")
    if text.endswith("+00:00"):
        text = text[:-6] + "+0000"
    for fmt in ("%Y-%m-%dT%H:%M:%S.%f%z", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d"):
        try:
            parsed = datetime.strptime(text, fmt)
            return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return datetime.min.replace(tzinfo=timezone.utc)


def release_kind(value: str) -> str:
    text = " ".join((value or "").lower().split())
    if text.startswith("major"):
        return "major"
    if text.startswith("minor"):
        return "minor"
    if text.startswith("patch"):
        return "patch"
    if "rcc" in text:
        return "rcc"
    return ""


def named_field(fields: dict, names: dict, label: str) -> str:
    for field_id, field_name in names.items():
        if field_name.lower() == label.lower():
            return format_value(fields.get(field_id))
    return ""


def field_names(jira) -> dict[str, str]:
    payload = jira.json("field")
    if isinstance(payload, dict):
        payload = payload.get("values") or []
    return {item["id"]: item.get("name") or item["id"] for item in payload if isinstance(item, dict) and item.get("id")}


def search_all(jira, jql: str, fields: str = SEARCH_FIELDS, page_limit: int = 20) -> list[dict]:
    issues, page_token, seen = [], None, set()
    for _ in range(page_limit):
        params = {"jql": jql, "maxResults": 100, "fields": fields}
        if page_token:
            if page_token in seen:
                break
            seen.add(page_token)
            params["nextPageToken"] = page_token
        data = jira.json("search/jql", params)
        if not isinstance(data, dict):
            break
        batch = data.get("issues") or []
        issues.extend(batch)
        page_token = data.get("nextPageToken") or ""
        if not batch or data.get("isLast") or not page_token:
            break
    return issues


def suggestion_values(payload) -> list[str]:
    found = []
    for item in (payload or {}).get("results") or []:
        if not isinstance(item, dict):
            continue
        value = str(item.get("value") or item.get("displayName") or "").strip().strip('"')
        if value and value not in found:
            found.append(value)
    return found


def list_release_projects(jira) -> list[str]:
    found = []
    try:
        found = suggestion_values(jira.json("jql/autocompletedata/suggestions",
                                            {"fieldName": PROJECT_FIELD, "fieldValue": ""}))
    except PortalError:
        found = []
    names = field_names(jira)
    field_ids = [field_id for field_id, label in names.items() if label == PROJECT_FIELD]
    if field_ids:
        issues = search_all(jira, f'project = {RFR_PROJECT_KEY} AND "{PROJECT_FIELD}" is not EMPTY ORDER BY updated DESC',
                            fields=field_ids[0], page_limit=200)
        for issue in issues:
            text = format_value((issue.get("fields") or {}).get(field_ids[0])).strip().strip('"')
            if text and text not in found:
                found.append(text)
    return sorted(found, key=str.lower)


def project_jql(project_name: str) -> str:
    safe_name = project_name.replace("\\", "\\\\").replace('"', '\\"')
    return f'project = {RFR_PROJECT_KEY} AND "{PROJECT_FIELD}" = "{safe_name}" ORDER BY updated DESC'


def present_issue(issue: dict, names: dict[str, str]) -> dict:
    fields = issue.get("fields") or {}
    attachments = []
    for item in fields.get("attachment") or []:
        if not isinstance(item, dict) or not str(item.get("id", "")).isdigit():
            continue
        attachments.append({"id": str(item["id"]), "name": item.get("filename") or "unnamed",
                            "size": item.get("size") if isinstance(item.get("size"), int) else 0})
    return {
        "key": issue["key"],
        "summary": format_value(fields.get("summary")) or issue["key"],
        "status": format_value(fields.get("status")) or "Unknown",
        "updated": format_value(fields.get("updated")),
        "releaseAcceptance": named_field(fields, names, ACCEPTANCE_FIELD),
        "releaseType": named_field(fields, names, RELEASE_TYPE_FIELD),
        "customerName": named_field(fields, names, CLIENT_NAME_FIELD),
        "customerLocation": named_field(fields, names, CLIENT_LOCATION_FIELD),
        "productVersion": product_version(fields, names, format_value(fields.get("summary"))),
        "attachments": attachments,
        "url": f"https://comviva.atlassian.net/browse/{issue['key']}",
    }


def product_version(fields: dict, names: dict[str, str], summary: str = "") -> str:
    for label in (PRODUCT_VERSION_FIELD, NAME_FIELD):
        text = named_field(fields, names, label)
        found = extract_version(text)
        if found:
            return found
    return extract_version(summary)


def extract_version(text: str) -> str:
    text = (text or "").strip()
    vx = VX_VERSION.search(text)
    if vx:
        value = vx.group(0)
        numeric = value[2:].lstrip(".-")
        return "vX." + numeric
    dotted = re.search(r"\d+(?:\.\d+){2,}", text)
    if not dotted:
        return ""
    prefix = text[:dotted.start()]
    if prefix.lower().endswith("x."):
        return "x." + dotted.group(0)
    return dotted.group(0)


def bump_version(current: str, release_type: str) -> str:
    text = (current or "").strip()
    match = VERSION_TAIL.match(text)
    if not match:
        return text
    prefix, raw = match.group(1), match.group(2)
    numbers = [int(part) for part in raw.split(".")]
    if release_type in {"patch", "rcc"}:
        numbers[-1] += 1
    elif release_type == "minor" and len(numbers) >= 2:
        numbers[-2] += 1
        numbers[-1] = 0
    elif release_type == "major" and len(numbers) >= 3:
        numbers[-3] += 1
        numbers[-2] = 0
        numbers[-1] = 0
    else:
        numbers[-1] += 1
    return prefix + ".".join(str(part) for part in numbers)


def load_issue_identity(jira, key: str, release_type: str = "") -> dict:
    names = field_names(jira)
    data = jira.json(f"issue/{quote(key, safe='')}", {"fields": "*navigable"})
    if not isinstance(data, dict) or not data.get("key"):
        raise PortalError(f"Jira did not return ticket {key}.")
    issue = present_issue(data, names)
    current = issue.get("productVersion") or extract_version(issue.get("summary") or "")
    return {
        "source_issue": issue.get("key") or key,
        "customer_name": issue.get("customerName") or "",
        "customer_location": issue.get("customerLocation") or "",
        "previous_version": current,
        "version_no": bump_version(current, release_type) if current else "",
        "summary": issue.get("summary") or "",
    }


def load_project_issues(jira, project_name: str) -> list[dict]:
    names = field_names(jira)
    extra = [field_id for field_id, label in names.items() if label in IDENTITY_FIELDS]
    fields = SEARCH_FIELDS + (("," + ",".join(dict.fromkeys(extra))) if extra else "")
    issues = [present_issue(issue, names) for issue in search_all(jira, project_jql(project_name), fields=fields)]
    if not issues:
        raise PortalError(f'No release requests found for "{project_name}".')
    return issues


def last_approved(issues: list[dict], kind: str = "") -> dict | None:
    for issue in issues:
        accepted = (issue.get("releaseAcceptance") or "").strip().lower() == ACCEPTANCE_VALUE
        if accepted and (not kind or release_kind(issue.get("releaseType") or "") == kind):
            return issue
    return None


def file_source_issues(issues: list[dict], release_type: str) -> tuple[list[dict], str]:
    ordered = sorted(issues, key=lambda item: parse_when(item.get("updated") or ""), reverse=True)
    warning = ""
    if release_type in {"patch", "rcc"}:
        baseline = last_approved(ordered, "minor") or last_approved(ordered)
        if baseline is None:
            raise PortalError("No DQA Go release was found to use as the document baseline.")
        baseline_time = parse_when(baseline.get("updated") or "")
        later = [issue for issue in ordered
                 if parse_when(issue.get("updated") or "") > baseline_time
                 and release_kind(issue.get("releaseType") or "") in {"patch", "rcc"}]
        later.sort(key=lambda item: parse_when(item.get("updated") or ""))
        return [baseline, *later], warning
    preferred = last_approved(ordered, release_type) or last_approved(ordered)
    if preferred is None:
        preferred = next((issue for issue in ordered if issue.get("attachments")), ordered[0])
        warning = "No DQA Go release was found. Documents were taken from the most recently updated RFR."
    elif release_kind(preferred.get("releaseType") or "") != release_type:
        warning = f"No DQA Go {release_type} release was found. Documents were taken from {preferred['key']}."
    return [preferred], warning


def _usable_attachment(attachment: dict) -> str:
    filename = Path(attachment.get("name") or "").name
    if not filename or filename in {".", ".."}:
        return ""
    try:
        safe_name(filename)
    except PortalError:
        return ""
    if attachment.get("size", 0) > MAX_FILE:
        return ""
    return filename


def _categories(filename: str) -> set[str]:
    return {doc[0] for doc in DOCS if suggested(doc, filename)}


def fill_missing_from_earlier_releases(jira, issues: list[dict], sources: list[dict], chosen: dict) -> list[dict]:
    """Carry forward a last-release document when the approved ticket does not have that file.

    Code coverage, FSD, test cases, and similar reports are kept even if that earlier
    ticket is not DQA Go, because the new release can still require the file.
    """
    present = set()
    for filename in chosen:
        present.update(_categories(filename))
    used = {issue["key"] for issue in sources}
    carried = []
    ordered = sorted(issues, key=lambda item: parse_when(item.get("updated") or ""), reverse=True)
    for approved_only in (True, False):
        for issue in ordered:
            if issue["key"] in used:
                continue
            accepted = (issue.get("releaseAcceptance") or "").strip().lower() == ACCEPTANCE_VALUE
            if approved_only != accepted:
                continue
            attachments = issue.get("attachments") or jira.attachments(issue["key"])
            for attachment in attachments:
                filename = _usable_attachment(attachment)
                if not filename or filename in chosen:
                    continue
                missing = _categories(filename) - present
                if not missing:
                    continue
                chosen[filename] = attachment
                present.update(missing)
                carried.append({
                    "name": filename,
                    "source": issue["key"],
                    "approved": accepted,
                    "categories": sorted(missing),
                })
    source_times = [parse_when(issue.get("updated") or "") for issue in sources]
    baseline_time = min(source_times) if source_times else None
    previous = next((issue for issue in ordered
                     if issue["key"] not in used
                     and (baseline_time is None or parse_when(issue.get("updated") or "") < baseline_time)), None)
    if previous:
        accepted = (previous.get("releaseAcceptance") or "").strip().lower() == ACCEPTANCE_VALUE
        attachments = previous.get("attachments") or (jira.attachments(previous["key"]) if jira else [])
        for attachment in attachments:
            filename = _usable_attachment(attachment)
            if not filename or filename in chosen or _categories(filename):
                continue
            chosen[filename] = attachment
            carried.append({
                "name": filename,
                "source": previous["key"],
                "approved": accepted,
                "categories": ["extra"],
            })
    return carried


def download_project_documents(jira, issues: list[dict], release_type: str, destination: Path) -> dict:
    sources, warning = file_source_issues(issues, release_type)
    chosen = {}
    for issue in sources:
        attachments = issue.get("attachments") or jira.attachments(issue["key"])
        for attachment in attachments:
            filename = _usable_attachment(attachment)
            if filename:
                chosen[filename] = attachment
    carried = fill_missing_from_earlier_releases(jira, issues, sources, chosen)
    if carried:
        names = ", ".join(f"{item['name']} from {item['source']}" for item in carried)
        extra = "Added from earlier releases because the approved ticket did not include them: " + names + "."
        warning = f"{warning} {extra}".strip()
    if not chosen:
        keys = ", ".join(issue["key"] for issue in sources)
        raise PortalError(f"{keys} have no files to download.")
    if destination.exists():
        for child in destination.iterdir():
            if child.is_file():
                child.unlink()
    destination.mkdir(parents=True, exist_ok=True)
    saved = []
    for filename, attachment in chosen.items():
        jira.download(attachment, destination / filename)
        saved.append(filename)
    return {
        "files": saved,
        "count": len(saved),
        "sources": [issue["key"] for issue in sources],
        "source_issue": sources[-1]["key"] if release_type in {"patch", "rcc"} else sources[0]["key"],
        "warning": warning,
        "carried": carried,
        "last_approved": (last_approved(issues) or {}).get("key", ""),
    }
