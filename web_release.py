"""Release-document selection and Jira Cloud integration for the local portal."""

from __future__ import annotations

import base64
import json
import os
import re
import shutil
import ssl
import zipfile
import certifi
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import HTTPSHandler, HTTPRedirectHandler, Request, build_opener

SITE = "https://comviva.atlassian.net"
MAX_FILE = 80 * 1024 * 1024
KEY = re.compile(r"[A-Z][A-Z0-9]+-\d+")
RFR = re.compile(r"RFR-\d+")
VERSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}")

# id, label, file extensions, editable template catalog role/output base, filename hints
DOCS = (
    ("srn", "Software release notes", ".docx .pdf", "release_notes", "Software_Release_Notes", r"software.?release.?notes?|\bsrn\b"),
    ("readme", "Release readme", ".txt .md", "readme", "readme", r"readme"),
    ("mop", "Method of procedure (MOP)", ".pdf", "", "", r"\bmop\b|method.?of.?procedure"),
    ("manual", "Installation manual", ".docx .pdf .zip", "installation_manuals", "Installation_Manual", r"installation.?manuals?|vm.based"),
    ("impact", "Impact analysis", ".xlsx .xls", "impact", "Impact_Analysis", r"impact.?analysis"),
    ("oam", "Operations and maintenance (OAM)", ".docx .pdf", "oam", "Comviva_OAM", r"\boam\b|_oam"),
    ("dod", "Definition of done (DOD)", ".xlsx .xls", "dod", "DOD", r"\bdod\b|dod_|dod-"),
    ("rtm", "Requirements traceability matrix", ".xlsx .xls", "rtm", "RTM", r"\brtm\b|rtm_"),
    ("fsd", "Approved SRS / FSD / SOW", ".docx .pdf", "fsd", "FSD", r"\b(?:srs|fsd|sow)\b|(?:srs|fsd|sow)_"),
    ("smoke", "Smoke report (100% pass)", ".pdf .xlsx .xls .zip", "", "", r"smoke"),
    ("rca", "Root cause analysis", ".pdf .docx", "", "", r"\brca\b|root.?cause"),
    ("user_manual", "User manual / online help export", ".pdf .docx", "", "", r"user.?manual|online.?help"),
    ("coverage", "Code coverage report", ".zip .pdf .xlsx", "", "", r"code.?coverage"),
    ("boq", "Approved bill of quantities (BOQ)", ".xlsx .xls .pdf", "", "", r"\bboq\b|bill.?of.?quantities"),
    ("rrr", "Release readiness review (RRR)", ".pdf .docx .xlsx", "", "", r"\brrr\b|release.?readiness"),
    ("version", "Version SQL", ".sql", "version_sql", "", r"^version\.sql$"),
    ("rollback", "Rollback SQL", ".sql", "rollback_sql", "", r"rollback.*\.sql$"),
    ("instructions", "Special instructions", ".txt", "instructions", "SpecialInstructions", r"special.?instruction"),
    ("security", "Security reports", ".zip .pdf", "", "", r"security.?reports?"),
    ("tests", "Test cases", ".zip .xlsx .xls", "", "", r"test.?cases"),
    ("artefacts", "Release artefacts", ".zip", "", "", r"art[ei]facts"),
)

PACKAGE_REPORTS = {
    "oam": "Comviva_OAM",
    "fsd": "FSD",
    "smoke": "Smoke_Report",
    "coverage": "Code_Coverage_Report",
    "security": "Security_Reports",
    "tests": "TestCases",
    "artefacts": "Artefacts",
    "mop": "MOP",
    "rca": "RCA",
    "rrr": "RRR",
    "boq": "BOQ",
    "user_manual": "User_Manual",
}


class PortalError(ValueError):
    pass


def issue_key(value: str, *, rfr_only: bool = False) -> str:
    if not isinstance(value, str):
        raise PortalError("Enter a Jira issue key.")
    value = value.strip()
    if "://" in value:
        parts = urlsplit(value)
        if parts.scheme != "https" or parts.netloc.lower() != "comviva.atlassian.net" or not parts.path.startswith("/browse/"):
            raise PortalError("Use a Comviva Jira issue URL or issue key.")
        value = parts.path.removeprefix("/browse/").rstrip("/")
    value = value.upper()
    if not (RFR if rfr_only else KEY).fullmatch(value):
        raise PortalError("Enter a Jira issue key such as RFR-6705." if not rfr_only else "Enter the target RFR issue key.")
    return value


class NoRedirect(HTTPRedirectHandler):
    """Keep Jira credentials on the Comviva site."""

    def redirect_request(self, *args, **kwargs):
        return None


class Jira:
    def __init__(self, email=None, token=None):
        email = (email or os.getenv("RFR_JIRA_EMAIL", "")).strip()
        token = (token or os.getenv("RFR_JIRA_TOKEN", "")).strip()
        if not email or not token:
            raise PortalError("Sign in with your Jira email and API token to load Jira details.")
        self.email = email
        self.auth = "Basic " + base64.b64encode(f"{email}:{token}".encode()).decode("ascii")
        ssl_context = ssl.create_default_context(cafile=certifi.where())
        self.opener = build_opener(NoRedirect(), HTTPSHandler(context=ssl_context))

    def request(self, route, *, method="GET", body=None, binary=False, params=None):
        headers = {"Authorization": self.auth, "Accept": "*/*" if binary else "application/json"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        url = SITE + "/rest/api/3/" + route
        if params:
            url += ("&" if "?" in url else "?") + urlencode(params)
        request = Request(url, method=method, headers=headers,
                          data=None if body is None else json.dumps(body).encode())
        try:
            return self.opener.open(request, timeout=120 if binary else 60)
        except HTTPError as exc:
            code = exc.code
            exc.close()
            if code == 401:
                raise PortalError("Jira rejected that email or API token.") from None
            if code == 403:
                raise PortalError("Jira refused this request. The account cannot run this search.") from None
            raise PortalError(f"Jira returned HTTP {code}. Check the issue, Jira access, and API token.") from None
        except (URLError, TimeoutError):
            raise PortalError("Jira could not be reached. Check the network and try again.") from None

    def json(self, route, params=None):
        with self.request(route, params=params) as response:
            try:
                return json.load(response)
            except json.JSONDecodeError:
                raise PortalError("Jira returned a response that was not JSON.") from None

    def myself(self):
        payload = self.json("myself")
        if not isinstance(payload, dict):
            raise PortalError("Jira did not return the signed-in account.")
        return payload

    def attachments(self, key):
        issue = self.json(f"issue/{quote(key, safe='')}", {"fields": "attachment"})
        rows = (issue.get("fields") or {}).get("attachment") or []
        return [{"id": str(row["id"]), "name": row["filename"], "size": row["size"]}
                for row in rows if str(row.get("id", "")).isdigit()]

    def download(self, attachment, target):
        if attachment["size"] > MAX_FILE:
            raise PortalError("Attachment exceeds the 80 MB per-file limit.")
        with self.request(f"attachment/content/{attachment['id']}?redirect=false", binary=True) as response:
            if copy_limited(response, target) != attachment["size"]:
                raise PortalError("The attachment size did not match Jira's record.")

    def post_dqa(self, key, dqa_id):
        text = f"DQA Review ID: {dqa_id}"
        body = {"body": {"type": "doc", "version": 1, "content": [
            {"type": "paragraph", "content": [{"type": "text", "text": text}]}
        ]}}
        with self.request(f"issue/{quote(key, safe='')}/comment", method="POST", body=body) as response:
            return str(json.load(response)["id"])


def safe_name(name):
    if not isinstance(name, str) or not name or Path(name).name != name or "\\" in name or name.startswith(".") or any(ord(c) < 32 for c in name):
        raise PortalError("Invalid attachment filename.")
    return name


def copy_limited(stream, target):
    total = 0
    with target.open("xb") as file:
        try:
            while True:
                data = stream.read(1024 * 1024)
                if not data:
                    return total
                total += len(data)
                if total > MAX_FILE:
                    raise PortalError("Attachment exceeds the 80 MB per-file limit.")
                file.write(data)
        except Exception:
            file.close()
            target.unlink(missing_ok=True)
            raise


def document_status(filenames, release_type, conditions=None):
    """Classify release documents as required, found, or missing from the given files."""
    required_ids = checklist(release_type, conditions or {})
    names = [str(name) for name in filenames]
    required_rows, found_rows, missing_rows, matched = [], [], [], set()
    for doc in DOCS:
        files = [name for name in names if suggested(doc, name)]
        matched.update(files)
        row = {
            "id": doc[0],
            "label": doc[1],
            "required": doc[0] in required_ids,
            "files": files,
            "status": "found" if files else "missing",
        }
        if row["required"]:
            required_rows.append(row)
            if not files:
                missing_rows.append(row)
        if files:
            found_rows.append(row)
    return {
        "required_documents": required_rows,
        "found": found_rows,
        "missing": missing_rows,
        "extra": [name for name in names if name not in matched],
        "required_count": len(required_rows),
        "found_count": sum(1 for row in required_rows if row["status"] == "found"),
        "missing_count": len(missing_rows),
    }


def checklist(release_type, conditions):
    required = {"srn", "readme", "smoke"}
    if release_type in {"major", "minor"}:
        required |= {"dod", "rtm", "fsd", "coverage"}
        if release_type == "major" or conditions.get("fresh_deployment"):
            if not conditions.get("standalone_mobile"):
                required.add("manual")
            required.add("boq")
        if release_type == "major" or not conditions.get("no_binary_change"):
            required.add("oam")
        if release_type == "major" or conditions.get("ui_changes"):
            required.add("user_manual")
        if release_type == "minor" and conditions.get("new_cr"):
            required.add("impact")
    elif release_type in {"patch", "rcc"}:
        required.add("impact")
        if not conditions.get("standalone_mobile"):
            required.add("mop")
        if conditions.get("critical_l3"):
            required.add("rca")
        if conditions.get("ui_changes"):
            required.add("user_manual")
    return required


def accepted(doc, filename):
    return Path(filename).suffix.lower() in doc[2].split()


def suggested(doc, filename):
    # Treat punctuation and underscores as separators when matching a file category.
    return accepted(doc, filename) and bool(re.search(doc[5], Path(filename).stem.replace("_", " ") if doc[0] not in {"version", "rollback"} else filename, re.I))


def local_candidates(doc, base, catalog):
    if doc[0] == "manual":
        directories = [base / item["path"] for item in catalog if item["role"] == "installation_manuals"]
        manuals = sorted(path for directory in directories if directory.is_dir() for path in directory.glob("*.docx"))
        if manuals:
            return manuals
    exact = [base / item["path"] for item in catalog if doc[3] and item["role"] == doc[3]]
    for path in exact:
        if path.is_file() and accepted(doc, path.name):
            return [path]
    matches = sorted(path for path in base.iterdir() if path.is_file() and suggested(doc, path.name)) if base.is_dir() else []
    ranked = sorted(matches, key=lambda path: path.suffix.lower() not in {".docx", ".xlsx", ".md", ".txt"})
    if doc[0] == "manual":
        editable = [path for path in ranked if path.suffix.lower() in {".docx", ".zip"}]
        return editable or ranked[:1]
    return ranked[:1]


def stage_document(doc, files, inputs, evidence, catalog):
    """Separate files we can actually update from unchanged release evidence."""
    sources = []
    for path in files:
        if doc[0] == "manual" and path.suffix.lower() == ".zip":
            sources.extend(unpack_manuals(path, inputs.parent / "manual-archive"))
        else:
            sources.append(path)
    if any(path.suffix.lower() == ".docx" for path in sources) and doc[0] == "manual":
        # Regenerate the PDFs from the editable manuals wherever both are supplied.
        word_names = {path.stem.casefold() for path in sources if path.suffix.lower() == ".docx"}
        sources = [path for path in sources if path.suffix.lower() != ".pdf" or path.stem.casefold() not in word_names]
    for source in sources:
        suffix = source.suffix.lower()
        editable = bool(doc[3]) and suffix not in {".pdf", ".xls"}
        if not editable:
            if doc[0] in PACKAGE_REPORTS:
                target = inputs / doc[0] / source.name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
                entry = {"path": str(target.relative_to(inputs)), "role": "supplied_report",
                         "output_base": PACKAGE_REPORTS[doc[0]]}
                if entry not in catalog:
                    catalog.append(entry)
                continue
            target = evidence / doc[0] / source.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            continue
        target = inputs / doc[0] / source.name
        if doc[0] in {"version", "rollback"}:
            target = target.with_name("version.sql" if doc[0] == "version" else "version_rollback.sql")
        if doc[0] == "readme":
            target = target.with_suffix(".txt")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        entry = {"path": str((target.parent if doc[0] == "manual" else target).relative_to(inputs)),
                 "role": doc[3], "output_base": doc[4]}
        if entry not in catalog:
            catalog.append(entry)


def unpack_manuals(path, directory):
    try:
        with zipfile.ZipFile(path) as archive:
            files = [member for member in archive.infolist() if not member.is_dir() and
                     not member.filename.startswith("__MACOSX/") and
                     Path(member.filename).suffix.lower() in {".docx", ".pdf"} and
                     not Path(member.filename).name.startswith((".", "~$"))]
            if not files or len(files) > 20 or sum(member.file_size for member in files) > MAX_FILE:
                raise PortalError("Installation archive must contain Word or PDF manuals within the file size limit.")
            directory.mkdir(exist_ok=True)
            targets = []
            seen = set()
            for member in files:
                name = safe_name(Path(member.filename).name)
                if name.casefold() in seen:
                    raise PortalError("Installation archive has duplicate manual filenames.")
                seen.add(name.casefold())
                target = directory / name
                with archive.open(member) as stream:
                    copy_limited(stream, target)
                targets.append(target)
            return targets
    except (OSError, RuntimeError, zipfile.BadZipFile):
        raise PortalError("Unable to read the installation archive.") from None
