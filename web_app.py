#!/usr/bin/env python3
"""Loopback-only RFR Release Studio. Start with .venv/bin/python web_app.py."""

from __future__ import annotations

import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from flask import Flask, abort, jsonify, redirect, render_template, request, send_file
from openpyxl import load_workbook
from werkzeug.exceptions import HTTPException

from jira_portal import (download_project_documents, last_approved, list_release_projects, load_issue_identity,
                         load_project_issues)
from reference_pack import (DOCS_DIR, prepare_docs_dir, reference_files, reference_status, save_manifest,
                            save_release_data, seed_release_data_from_download)
from web_release import (DOCS, MAX_FILE, VERSION, Jira, PortalError, accepted, checklist, copy_limited,
                         document_status, issue_key, local_candidates, safe_name, stage_document, suggested)

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from version_manager import ConfigError, load_release_data, output_filename  # noqa: E402

REFERENCE = ROOT.parent / "RFR-6705_attachments"
RUNS = ROOT / "output_rfr" / ".studio"
app = Flask(__name__, static_folder="web", static_url_path="/assets", template_folder="web")
app.config.update(MAX_CONTENT_LENGTH=4 * MAX_FILE, TRUSTED_HOSTS=["127.0.0.1", "localhost"], TEMPLATES_AUTO_RELOAD=True)
app.jinja_env.auto_reload = True
CSRF = secrets.token_urlsafe(32)
LOCK = threading.RLock()
POOL = ThreadPoolExecutor(max_workers=2)
JOBS = {}
SESSIONS = {}
SESSION_COOKIE = "rfr_studio"
CHECKLIST_FLAGS = {"fresh_deployment", "standalone_mobile", "new_cr", "no_binary_change", "ui_changes", "critical_l3"}
DQA_FIELDS = {"dqa_status", "dqa_message", "dqa_error", "dqa_id", "jira_status", "jira_comment"}
DQA_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{2,39}")


def normalize_dqa_id(value):
    if not isinstance(value, str):
        return None
    text = value.strip()
    return text if DQA_ID_RE.fullmatch(text) else None


@app.before_request
def local_requests():
    if request.method == "POST":
        origin = request.headers.get("Origin")
        if origin and not local_origin(origin, request.host):
            abort(403, "Refresh this page and sign in again.")
        token = request.headers.get("X-Release-Token", "")
        if len(token) != len(CSRF) or not secrets.compare_digest(token, CSRF):
            abort(403, "Refresh this page and sign in again. The portal was restarted.")


@app.after_request
def response_headers(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"
    )
    return response


@app.errorhandler(PortalError)
@app.errorhandler(ConfigError)
def invalid_request(exc):
    return jsonify(error=str(exc)), 400


@app.errorhandler(HTTPException)
def http_error(exc):
    if request.path.startswith("/api/"):
        return jsonify(error=exc.description), exc.code
    return exc


def local_origin(origin, host):
    origin_host = urlsplit(origin).netloc
    if origin_host == host:
        return True
    aliases = {"127.0.0.1", "localhost"}
    origin_name, _, origin_port = origin_host.partition(":")
    host_name, _, host_port = host.partition(":")
    return origin_name in aliases and host_name in aliases and (origin_port or "80") == (host_port or "80")


def current_session():
    return SESSIONS.get(request.cookies.get(SESSION_COOKIE, ""))


def require_session():
    session = current_session()
    if not session:
        abort(401, "Sign in with your Jira email and API token.")
    return session


def session_jira(session=None):
    session = session or current_session()
    if session:
        return Jira(session["email"], session["token"])
    return Jira()


def public_session(session):
    if not session:
        return {"authenticated": False}
    return {
        "authenticated": True,
        "email": session["email"],
        "display_name": session.get("display_name") or session["email"],
        "project": session.get("project") or "",
        "release_type": session.get("release_type") or "",
        "source_issue": session.get("source_issue") or "",
        "last_approved": session.get("last_approved") or "",
        "files": session.get("files") or [path.name for path in reference_files()],
        "downloaded": bool(session.get("docs_dir") or reference_files()),
        "reference_folder": str(DOCS_DIR) if reference_files() else "",
    }


@app.get("/")
def home():
    if current_session():
        return redirect("/dashboard")
    return render_template("login.html", token=CSRF)


@app.get("/dashboard")
def dashboard():
    if not current_session():
        return redirect("/")
    return render_template("dashboard.html", token=CSRF)


@app.get("/release-type")
def release_type_page():
    session = current_session()
    if not session:
        return redirect("/")
    if not session.get("project"):
        return redirect("/dashboard")
    return render_template("release_type.html", token=CSRF)


@app.get("/studio")
def studio():
    if not current_session():
        return redirect("/")
    return render_template("index.html", token=CSRF)


@app.get("/dqa/<run_id>")
def review(run_id):
    get_job(run_id)
    return render_template("dqa.html", token=CSRF, run_id=run_id)


def sources():
    session = current_session()
    downloaded = Path(session["docs_dir"]) if session and session.get("docs_dir") else None
    if downloaded and downloaded.is_dir():
        base = downloaded
    elif reference_files():
        base = DOCS_DIR
    else:
        base = Path(os.getenv("RFR_REFERENCE_DIR", str(REFERENCE))).expanduser().resolve()
    catalog = json.loads((ROOT / "config" / "template_catalog.json").read_text())["files"]
    return base, catalog


def checklist_filenames():
    session = current_session()
    downloaded = Path(session["docs_dir"]) if session and session.get("docs_dir") else None
    folder = downloaded if downloaded and downloaded.is_dir() else DOCS_DIR
    if not folder.is_dir():
        return []
    return [path.name for path in folder.iterdir() if path.is_file() and not path.name.startswith(".")]


def current_checklist(release_type, conditions=None, filenames=None):
    names = checklist_filenames() if filenames is None else list(filenames)
    return document_status(names, release_type, conditions or {})


def restore_reference(session):
    files = reference_files()
    if not files:
        return
    session.update(
        docs_dir=str(DOCS_DIR),
        files=[path.name for path in files],
    )


@app.get("/api/session")
def session_state():
    session = current_session()
    if session:
        restore_reference(session)
    return jsonify(public_session(session))


@app.post("/api/login")
def login():
    data = request.get_json() or {}
    email = str(data.get("username") or data.get("email") or "").strip()
    token = str(data.get("token") or "").strip().strip('"').strip("'")
    if not email or not token:
        raise PortalError("Enter your Jira email and API token. Jira Cloud does not use the account password for API access.")
    if "@" not in email:
        raise PortalError("Enter your full Jira email, for example name@comviva.com. A username alone cannot sign in.")
    client = Jira(email, token)
    profile = client.myself()
    session_id = secrets.token_urlsafe(24)
    previous = request.cookies.get(SESSION_COOKIE, "")
    SESSIONS.pop(previous, None)
    SESSIONS[session_id] = {
        "email": email,
        "token": token,
        "display_name": profile.get("displayName") or email,
        "projects": None,
        "project": "",
        "release_type": "",
        "docs_dir": "",
        "files": [],
        "source_issue": "",
        "last_approved": "",
    }
    restore_reference(SESSIONS[session_id])
    response = jsonify(public_session(SESSIONS[session_id]))
    response.set_cookie(SESSION_COOKIE, session_id, httponly=True, samesite="Lax", path="/")
    return response


@app.post("/api/logout")
def logout():
    session_id = request.cookies.get(SESSION_COOKIE, "")
    SESSIONS.pop(session_id, None)
    response = jsonify(authenticated=False)
    response.set_cookie(SESSION_COOKIE, "", httponly=True, samesite="Lax", path="/", max_age=0)
    return response


@app.get("/api/projects")
def projects():
    session = require_session()
    if not session.get("projects"):
        session["projects"] = list_release_projects(session_jira(session))
    return jsonify(projects=session["projects"], email=session["email"], display_name=session.get("display_name"))


@app.post("/api/releases")
def releases():
    session = require_session()
    project = str((request.get_json() or {}).get("project") or "").strip()
    allowed = session.get("projects")
    if allowed is None:
        session["projects"] = allowed = list_release_projects(session_jira(session))
    if project not in allowed:
        raise PortalError("Choose a project from the list.")
    issues = load_project_issues(session_jira(session), project)
    session["project"] = project
    approved = last_approved(issues)
    session["last_approved"] = (approved or {}).get("key", "")
    return jsonify(project=project, last_approved=session["last_approved"],
                   issues=[{key: issue[key] for key in ("key", "summary", "status", "releaseAcceptance", "releaseType", "url")}
                           for issue in issues[:40]])


@app.post("/api/download")
def download_documents():
    session = require_session()
    data = request.get_json() or {}
    project = str(data.get("project") or session.get("project") or "").strip()
    release_type = str(data.get("release_type") or "").strip()
    if release_type not in {"major", "minor", "patch", "rcc"}:
        raise PortalError("Select major, minor, patch or RCC.")
    allowed = session.get("projects")
    if allowed is None:
        session["projects"] = allowed = list_release_projects(session_jira(session))
    if project not in allowed:
        raise PortalError("Choose a project from the list.")
    issues = load_project_issues(session_jira(session), project)
    docs_dir = prepare_docs_dir()
    result = download_project_documents(session_jira(session), issues, release_type, docs_dir)
    session.update(project=project, release_type=release_type, docs_dir=str(docs_dir),
                   files=result["files"], source_issue=result["source_issue"], last_approved=result["last_approved"])
    save_manifest(session | {"carried": result.get("carried") or []})
    source_issue = str(result.get("source_issue") or "").strip()
    if source_issue:
        try:
            identity = load_issue_identity(session_jira(session), source_issue, release_type)
            seed_release_data_from_download(project, release_type, source_issue, identity)
        except PortalError:
            pass
    payload = result | {"project": project, "release_type": release_type, "folder": str(docs_dir)}
    payload["checklist"] = current_checklist(release_type, filenames=result["files"])
    return jsonify(payload)


@app.get("/api/identity")
def identity():
    session = require_session()
    key = session.get("last_approved") or session.get("source_issue") or ""
    if not key:
        raise PortalError("Choose a project and load its RFRs so the last approved ticket can fill customer and version details.")
    return jsonify(load_issue_identity(session_jira(session), key, session.get("release_type") or ""))


@app.get("/api/reference")
def reference_listing():
    session = require_session()
    payload = reference_status()
    release_type = payload.get("release_type") or session.get("release_type") or ""
    if release_type in {"major", "minor", "patch", "rcc"}:
        payload["checklist"] = current_checklist(release_type, filenames=[item["name"] for item in payload["files"]])
    return jsonify(payload)


@app.get("/api/reference/<name>")
def reference_file(name):
    require_session()
    filename = safe_name(name)
    path = DOCS_DIR / filename
    if not path.is_file():
        abort(404, "That reference document is not in the local folder.")
    return send_file(path, as_attachment=False, download_name=filename)


@app.get("/api/options")
def options():
    base, catalog = sources()
    docs = [{"id": doc[0], "label": doc[1], "accept": doc[2].split(),
             "local": [path.name for path in local_candidates(doc, base, catalog)]} for doc in DOCS]
    session = current_session()
    return jsonify(documents=docs, jira=bool(session or (os.getenv("RFR_JIRA_EMAIL") and os.getenv("RFR_JIRA_TOKEN"))),
                   session=public_session(session))


def policy(flags):
    if not isinstance(flags, dict) or set(flags) - CHECKLIST_FLAGS or any(type(value) is not bool for value in flags.values()):
        raise PortalError("Invalid checklist answers.")
    return flags


@app.post("/api/checklist")
def get_checklist():
    data = request.get_json() or {}
    release_type = data.get("release_type")
    if release_type not in {"major", "minor", "patch", "rcc"}:
        raise PortalError("Select major, minor, patch or RCC.")
    flags = policy(data.get("conditions", {}))
    status = current_checklist(release_type, flags)
    return jsonify(required=sorted(checklist(release_type, flags)), **status)


@app.post("/api/attachments")
def attachments():
    key = issue_key(request.get_json().get("issue", ""))
    items = session_jira().attachments(key)
    for item in items:
        item["matches"] = [doc[0] for doc in DOCS if suggested(doc, item["name"])]
    return jsonify(issue=key, attachments=items)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def validate_release(payload, directory):
    for key in ("rfr_no", "version_no", "previous_version", "released_by", "approved_by", "project_name",
                "customer_name", "customer_location", "purpose_of_delivery", "release_date", "release_type"):
        if not isinstance(payload.get(key), str):
            raise PortalError(f"{key} must be text.")
    payload["rfr_no"] = issue_key(payload["rfr_no"], rfr_only=True)
    if payload["release_type"] not in {"major", "minor", "patch", "rcc"}:
        raise PortalError("Select major, minor, patch or RCC.")
    for key in ("version_no", "previous_version"):
        if not VERSION.fullmatch(payload[key]):
            raise PortalError("Use letters, numbers, dots, underscores or hyphens for the versions.")
    try:
        datetime.strptime(payload["release_date"], "%d-%m-%Y")
    except ValueError:
        raise PortalError("Enter a valid release date.") from None
    for key in ("released_by", "approved_by", "project_name", "customer_name", "customer_location"):
        if payload[key].lstrip().startswith("="):
            raise PortalError(f"{key} must not be a spreadsheet formula.")
    overrides = payload.get("filename_overrides", {})
    if not isinstance(overrides, dict):
        raise PortalError("Filename overrides must be a JSON object.")
    for source, target in overrides.items():
        safe_name(source)
        safe_name(target)
        suffix = Path(source).suffix.lower()
        if suffix not in {".docx", ".xlsx", ".md", ".txt"} or suffix != Path(target).suffix.lower():
            raise PortalError("Filename overrides must keep the original file extension and cannot rename SQL.")
    config = directory / "release_data.json"
    write_json(config, payload)
    load_release_data(config)
    return config


def get_job(run_id):
    with LOCK:
        job = JOBS.get(run_id)
        if not job and re.fullmatch(r"[a-f0-9]{32}", run_id):
            job = restore_job(run_id)
            if job:
                JOBS[run_id] = job
    if not job:
        abort(404, "This release run was not found or did not finish building.")
    return job


def restore_job(run_id):
    """Reopen a completed package after a portal restart without rebuilding it."""
    directory = RUNS / run_id
    try:
        release = json.loads((directory / "release_data.json").read_text())
        with zipfile.ZipFile(directory / "package.zip") as bundle:
            manifest = json.loads(bundle.read("release-manifest.json"))
            files = [Path(name).name for name in bundle.namelist() if name.startswith(("documents/", "supplied/"))]
        if manifest["target"] != release["rfr_no"]:
            return None
        job = {"id": run_id, "target": release["rfr_no"], "release": release, "directory": directory,
               "status": "draft" if manifest["draft"] else "ready",
               "message": "Draft package — review missing items and validation." if manifest["draft"] else "Package ready for review.",
               "files": files, "documents": manifest["documents"], "warnings": manifest.get("warnings", []),
               "missing": manifest.get("missing", []), "dqa_status": "idle", "dqa_message": "", "dqa_error": None,
               "dqa_id": "", "jira_status": "idle", "jira_comment": ""}
        state = directory / "dqa-state.json"
        if state.is_file():
            job.update({key: value for key, value in json.loads(state.read_text()).items() if key in DQA_FIELDS})
            if job["dqa_status"] == "reviewing":
                _apply_dqa_failure(job,
                                   dqa_problem("interrupted", "DQA session interrupted",
                                               "The portal restarted during DQA. If you already submitted a review, check the official form before retrying.",
                                               ["Confirm whether a review was submitted on the official form.",
                                                "Connect to the Comviva network or VPN if you plan to retry.",
                                                "Click Open DQA browser again when you are ready."]))
            if job["jira_status"] == "posting":
                job["jira_status"] = "check_issue"
        else:
            attempts = sorted(directory.glob("dqa-*/dqa.log"), key=lambda path: path.stat().st_mtime)
            if any((path.parent / "reports" / "dqa-id.json").is_file() for path in attempts):
                _apply_dqa_failure(job, dqa_problem("captured_elsewhere", "DQA ID from an earlier attempt",
                                                      "An earlier DQA attempt captured an ID. Check the original review and Jira before retrying.",
                                                      manual_entry=False))
                job["jira_status"] = "check_issue"
            elif attempts:
                _apply_dqa_failure(job, dqa_failure(attempts[-1]))
        return job
    except (OSError, KeyError, ValueError, zipfile.BadZipFile):
        return None


def save_dqa_state(job):
    path = job["directory"] / "dqa-state.json"
    temporary = path.with_suffix(".tmp")
    write_json(temporary, {key: job[key] for key in DQA_FIELDS if key in job})
    temporary.replace(path)


def set_status(job, **updates):
    with LOCK:
        job.update(updates)
        if DQA_FIELDS.intersection(updates):
            save_dqa_state(job)


@app.post("/api/build")
def start_build():
    try:
        payload = json.loads(request.form["release"])
        choices = json.loads(request.form["sources"])
        flags = policy(json.loads(request.form["conditions"]))
    except (KeyError, json.JSONDecodeError):
        raise PortalError("The release request is incomplete.") from None
    if not isinstance(payload, dict) or not isinstance(choices, dict):
        raise PortalError("Invalid release data or document selection.")
    source_key = request.form.get("source_issue", "")
    if source_key:
        source_key = issue_key(source_key)
    run_id = secrets.token_hex(16)
    directory = RUNS / run_id
    directory.mkdir(mode=0o700, parents=True)
    try:
        config = validate_release(payload, directory)
        save_release_data(payload)
        required = checklist(payload["release_type"], flags)
        staged = {}
        selected_ids = {value for value in choices.values() if isinstance(value, str) and value.isdigit()}
        for doc in DOCS:
            field = doc[0]
            upload = request.files.get(field)
            if upload and upload.filename:
                filename = safe_name(upload.filename)
                if not accepted(doc, filename):
                    raise PortalError(f"Unsupported file type for {doc[1]}.")
                target = directory / "uploads" / field / filename
                target.parent.mkdir(parents=True)
                if not copy_limited(upload.stream, target):
                    raise PortalError(f"The file for {doc[1]} is empty.")
                staged[field] = target
            elif not isinstance(choices.get(field, "local"), str) or (
                choices.get(field, "local") not in {"local", "skip"} and not choices[field].isdigit()
            ):
                raise PortalError(f"Invalid source for {doc[1]}.")
        if selected_ids and not source_key:
            raise PortalError("Load a Jira issue before choosing attachments.")
    except Exception:
        shutil.rmtree(directory)
        raise
    session = current_session()
    reference, _ = sources()
    job = {"id": run_id, "target": payload["rfr_no"], "release": payload, "directory": directory,
           "status": "queued", "message": "Preparing the release…", "files": [], "documents": [],
           "dqa_status": "idle", "dqa_message": "", "dqa_error": None, "dqa_id": "", "jira_status": "idle", "jira_comment": "",
           "reference_dir": str(reference),
           "jira_email": (session or {}).get("email", ""),
           "jira_token": (session or {}).get("token", "")}
    with LOCK:
        JOBS[run_id] = job
    POOL.submit(build, job, config, choices, required, staged, source_key)
    return jsonify(id=run_id), 202


def child_env():
    return {key: value for key, value in os.environ.items() if key not in {"RFR_JIRA_EMAIL", "RFR_JIRA_TOKEN"}}


def build(job, config, choices, required, uploaded, source_key):
    directory = job["directory"]
    inputs, evidence = directory / "inputs", directory / "evidence"
    reports = directory / "reports"
    inputs.mkdir()
    evidence.mkdir()
    manifest, catalog, warnings = [], [], []
    try:
        set_status(job, status="building", message="Checking document sources…")
        base = Path(job.get("reference_dir") or sources()[0])
        local_catalog = json.loads((ROOT / "config" / "template_catalog.json").read_text())["files"]
        jira_items = {}
        jira = None
        if any(isinstance(v, str) and v.isdigit() for v in choices.values()):
            try:
                jira = Jira(job.get("jira_email"), job.get("jira_token")) if job.get("jira_token") else Jira()
                jira_items = {item["id"]: item for item in jira.attachments(source_key)}
            except PortalError as exc:
                warnings.append(str(exc))
        for doc in DOCS:
            field, label = doc[:2]
            choice = choices.get(field, "local")
            files, origin = [], ""
            if field in uploaded:
                files, origin = [uploaded[field]], "Upload"
            elif isinstance(choice, str) and choice.isdigit():
                item = jira_items.get(choice)
                if not item:
                    warnings.append(f"{label}: selected attachment was not available on the source issue.")
                else:
                    try:
                        filename = safe_name(item["name"])
                        if not accepted(doc, filename):
                            raise PortalError("Unsupported attachment type.")
                        target = directory / "jira" / field / filename
                        target.parent.mkdir(parents=True)
                        jira.download(item, target)
                        files, origin = [target], f"Jira {source_key}"
                    except (PortalError, OSError) as exc:
                        warnings.append(f"{label}: {exc}")
            if not files and choice != "skip":
                files = local_candidates(doc, base, local_catalog)
                if files:
                    origin = "Local reference"
            if files:
                stage_document(doc, files, inputs, evidence, catalog)
            if files or field in required:
                manifest.append({"label": label, "required": field in required, "source": origin or "Missing",
                                 "files": [p.name for p in files]})
        code = 0
        out = directory / "generated"
        if catalog:
            ensure_unique_outputs(inputs, catalog, load_release_data(config))
            catalog_file = directory / "catalog.json"
            write_json(catalog_file, {"files": catalog})
            set_status(job, message="Updating templates and exporting Word PDFs…", documents=manifest)
            with (directory / "build.log").open("w") as log:
                result = subprocess.run([sys.executable, str(ROOT / "src" / "main.py"), "--config", str(config),
                                         "--catalog", str(catalog_file), "--templates", str(inputs), "--output",
                                         str(out), "--reports", str(reports)], cwd=ROOT, env=child_env(),
                                        stdout=log, stderr=subprocess.STDOUT, timeout=600)
            code = result.returncode
            if code:
                warnings.append("Some documents failed validation or conversion. See the validation workbook in the ZIP if available.")
            missing_sections = unchecked_sections(reports / f"{job['target']}_validation_report.xlsx")
            if missing_sections:
                warnings.append("Template sections not found: " + ", ".join(missing_sections) + ". Review the affected documents.")
                code = code or 1
        files = sorted(path for path in out.glob("*/*") if path.is_file() and not path.name.startswith("."))
        for filename in files:
            safe_name(filename.name)
        used_names = {name for row in manifest for name in row.get("files") or []}
        used_stems = {Path(name).stem.casefold() for name in used_names}
        if base.is_dir():
            for path in sorted(base.iterdir()):
                if not path.is_file() or path.name in used_names:
                    continue
                if path.suffix.lower() == ".pdf" and path.stem.casefold() in used_stems:
                    continue
                target = evidence / "other" / path.name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)
        extras = sorted(path for path in evidence.glob("*/*") if path.is_file())
        release_dir = next((path for path in out.glob("*") if path.is_dir()), None)
        if release_dir is not None:
            for path in extras:
                target = release_dir / path.name
                if not target.exists():
                    shutil.copy2(path, target)
            files = sorted(path for path in release_dir.iterdir() if path.is_file() and not path.name.startswith("."))
        missing = [row["label"] for row in manifest if row["required"] and row["source"] == "Missing"]
        draft = bool(code or missing or not (files or extras))
        set_status(job, message="Creating download ZIP…")
        bundle = directory / "package.zip"
        with zipfile.ZipFile(bundle, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in files:
                archive.write(path, f"documents/{path.name}")
            for path in extras:
                archive.write(path, "supplied/" + path.relative_to(evidence).as_posix())
            for path in reports.glob("*.xlsx"):
                archive.write(path, f"reports/{path.name}")
            archive.writestr("release-manifest.json", json.dumps({
                "target": job["target"], "source_issue": source_key or None, "draft": draft, "documents": manifest,
                "missing": missing, "warnings": warnings,
                "note": "Supplied evidence and fallback reports must be verified for this release. A generated package does not certify approval or test results."
            }, indent=2))
        set_status(job, status="draft" if draft else "ready",
                   message="Draft package — review missing items and validation." if draft else "Package ready for review.",
                   files=[path.name for path in files] + [path.name for path in extras], documents=manifest,
                   warnings=warnings, missing=missing)
    except PortalError as exc:
        set_status(job, status="failed", message=str(exc))
    except Exception:
        app.logger.exception("Release build failed")
        set_status(job, status="failed", message="The package could not be built. Check the portal terminal.")


def ensure_unique_outputs(inputs, catalog, release):
    seen = set()
    for item in catalog:
        source = inputs / item["path"]
        sources = sorted(source.glob("*.docx")) if source.is_dir() else [source]
        role = "installation_manual" if source.is_dir() else item["role"]
        for path in sources:
            name, _ = output_filename(path.name, release, item["output_base"], role)
            for output in (name, Path(name).with_suffix(".pdf").name) if name.lower().endswith(".docx") else (name,):
                if output.casefold() in seen:
                    raise PortalError(f"Two inputs would produce {output}. Check filename overrides and selected documents.")
                seen.add(output.casefold())


def unchecked_sections(path):
    if not path.is_file():
        return []
    fields = {"new feature table", "modified feature table", "mobile applications", "new features apis",
              "modified features apis", "release history", "version_name"}
    workbook = load_workbook(path, read_only=True)
    try:
        return sorted({f"{row[0]} ({row[2]})" for row in workbook["Validation"].iter_rows(min_row=2, values_only=True)
                       if row[6] == "NOT FOUND" and str(row[2]).casefold() in fields})
    finally:
        workbook.close()


@app.get("/api/runs/<run_id>")
def status(run_id):
    job = get_job(run_id)
    with LOCK:
        defaults = {"project_name": job["release"]["project_name"], "customer": job["release"]["customer_name"],
                    "location": job["release"]["customer_location"]}
        attempts = sorted(job["directory"].glob("dqa-*/form.json"), key=lambda path: path.stat().st_mtime)
        if attempts:
            try:
                form = json.loads(attempts[-1].read_text())
                defaults.update({item["id"]: item["query"] for item in form["selects"] if item["id"] not in {"srn", "rfr_source"}})
                defaults.update({item["id"]: item["value"] for item in form["textareas"] if item["id"] != "purpose"})
            except (OSError, KeyError, ValueError):
                pass
        hidden = {"release", "directory", "jira_email", "jira_token", "reference_dir"}
        return jsonify({key: value for key, value in job.items() if key not in hidden} | {"dqa_defaults": defaults})


@app.get("/api/runs/<run_id>/download")
def download(run_id):
    job = get_job(run_id)
    if job["status"] not in {"draft", "ready"}:
        abort(409, "The release ZIP is not ready.")
    return send_file(job["directory"] / "package.zip", as_attachment=True,
                     download_name=f"{job['target']}_{job['release']['version_no']}{'_draft' if job['status'] == 'draft' else ''}.zip")


def dqa_config(job, data):
    release = job["release"]
    form = json.loads((ROOT / "dqa" / "config" / "form-data.json").read_text())
    queries = {"rfr_source": "Jira", "srn": job["target"]}
    keys = {"product_unit", "project_name", "product_name", "customer", "location", "manager", "Delivery_Against"}
    for key in keys:
        value = data.get(key)
        if not isinstance(value, str) or not value.strip():
            raise PortalError("Fill all DQA dropdown labels as they appear on the review form.")
        queries[key] = value.strip()
    for item in form["selects"]:
        item.pop("strategy", None)
        item["query"] = queries[item["id"]]
    form["texts"] = [{"id": "version", "label": "Version", "value": release["version_no"]}]
    form["textareas"] = [{"id": "purpose", "label": "Purpose", "value": release["purpose_of_delivery"]}]
    for key in ("defect_id", "case_id", "cr_id"):
        if isinstance(data.get(key), str) and data[key].strip():
            form["textareas"].append({"id": key, "label": key, "value": data[key].strip()})
    # Compliance answers and the declaration are made by the reviewer in the real form.
    form.update(submit=False, radioNames=[], checkboxes=[])
    return form


@app.post("/api/runs/<run_id>/dqa")
def start_dqa(run_id):
    job = get_job(run_id)
    form = dqa_config(job, request.get_json())
    dqa = ROOT / "dqa"
    tsx = dqa / "node_modules" / ".bin" / "tsx"
    if not tsx.is_file() or not shutil.which("node"):
        raise PortalError("Install the DQA tooling first: cd dqa && npm ci && npx playwright install chromium")
    with LOCK:
        if job["status"] not in {"draft", "ready"} or job["dqa_status"] not in {"idle", "failed"}:
            abort(409, "This release is not ready for DQA or already has a DQA session.")
        if any(other["dqa_status"] == "reviewing" for other in JOBS.values()):
            abort(409, "Finish the open DQA browser session before starting another.")
        job.update(dqa_status="reviewing", dqa_message="Opening the official DQA form. Sign in if requested, complete the review and submit it yourself.",
                   dqa_error=None)
        save_dqa_state(job)
    POOL.submit(run_dqa, job, form, tsx)
    return jsonify(started=True), 202


def run_dqa(job, form, tsx):
    try:
        folder = job["directory"] / ("dqa-" + secrets.token_hex(6))
        folder.mkdir(mode=0o700)
        config = folder / "form.json"
        write_json(config, form)
        with (folder / "dqa.log").open("w") as log:
            result = subprocess.run([str(tsx), str(ROOT / "dqa" / "src" / "main.ts"), "fill"], cwd=folder,
                                    env=child_env() | {"DQA_FORM_CONFIG": str(config), "DQA_BROWSER_PROFILE": str(ROOT / "dqa" / ".browser-profile"),
                                                       "DQA_PORTAL_MODE": "1", "KEEP_OPEN_MS": "0"},
                                    stdout=log, stderr=subprocess.STDOUT, timeout=1800)
        capture = folder / "reports" / "dqa-id.json"
        if result.returncode == 0 and capture.is_file():
            value = json.loads(capture.read_text())["dqaId"]
            if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{2,39}", value):
                _apply_dqa_capture(job, value,
                                   "Review the captured ID and the target issue before approving.")
                return
        _apply_dqa_failure(job, dqa_failure(folder / "dqa.log"))
    except Exception:
        app.logger.exception("DQA session failed")
        _apply_dqa_failure(job, dqa_problem("internal", "DQA session error",
                                            "DQA could not complete. Check the portal terminal before retrying.",
                                            ["Open the terminal where Release Studio is running and look for errors.",
                                             "Fix the issue, then click Open DQA browser again."]))


def dqa_problem(code, title, message, steps=None, *, manual_entry=True):
    return {"code": code, "title": title, "message": message, "steps": steps or [], "manual_entry": manual_entry}


def _apply_dqa_capture(job, dqa_id, message):
    set_status(job, dqa_status="captured", dqa_id=dqa_id, dqa_message=message, dqa_error=None,
               jira_status="idle", jira_comment="")


def _apply_dqa_failure(job, problem):
    set_status(job, dqa_status="failed", dqa_message=problem["message"], dqa_error=problem)


def dqa_run_summary(log_path):
    result_path = log_path.parent / "reports" / "fill-result.json"
    if not result_path.is_file():
        return None
    try:
        return json.loads(result_path.read_text(encoding="utf-8"))
    except (OSError, ValueError, json.JSONDecodeError):
        return None


def dqa_failure(log_path):
    log = log_path.read_text(encoding="utf-8", errors="replace") if log_path.is_file() else ""
    summary = dqa_run_summary(log_path)
    if "ERR_NAME_NOT_RESOLVED" in log or "ERR_DNS_" in log:
        return dqa_problem(
            "dns",
            "DQA site not reachable",
            "Chromium could not open the official form because this Mac cannot resolve metric.comviva.com. "
            "Nothing was submitted in this attempt.",
            ["Connect to the Comviva network or VPN.",
             "Use “Check DQA access in your browser” and confirm the review form loads.",
             "Return here and click Open DQA browser again to capture the ID."],
        )
    if any(code in log for code in ("ERR_CONNECTION_TIMED_OUT", "ERR_CONNECTION_REFUSED", "ERR_INTERNET_DISCONNECTED")):
        return dqa_problem(
            "network",
            "Cannot connect to DQA",
            "Chromium could not connect to the DQA site. Check your network or VPN, then try again.",
            ["Connect to the Comviva network or VPN.",
             "Use the direct link below to confirm the form loads.",
             "Click Open DQA browser again when access works."],
        )
    if "Executable doesn't exist" in log:
        return dqa_problem(
            "playwright",
            "Playwright browser missing",
            "Playwright Chromium is not installed for this terminal.",
            ["From the project folder, run: cd dqa && npx playwright install chromium",
             "Restart Release Studio if it was already running.",
             "Click Open DQA browser again."],
        )
    if "Fill status: authentication-required" in log:
        return dqa_problem(
            "auth",
            "Sign-in not completed",
            "Microsoft sign-in did not finish in time in the Chromium window.",
            ["Click Open DQA browser again.",
             "Complete sign-in when Chromium opens, then submit the review yourself."],
        )
    if "DQA form did not match the release details" in log:
        return dqa_problem(
            "mismatch",
            "Form values did not match",
            "The official form loaded, but the selected values did not match this release.",
            ["Verify product, project, and manager labels match the DQA dropdowns exactly.",
             "Update the fields above if needed, then retry."],
        )
    if "no Review ID was found" in log or (summary and summary.get("submitted") and not summary.get("dqaId")):
        return dqa_problem(
            "id_not_found",
            "Enter the DQA Review ID",
            "The review was submitted, but this portal could not read the ID from the confirmation page.",
            ["Copy the Review ID from the DQA confirmation screen.",
             "Enter it in the field below and click Save review ID.",
             "Review the ID, then approve posting it to Jira."],
        )
    if "No Submit confirmation appeared" in log:
        return dqa_problem(
            "timeout",
            "Submit confirmation not seen",
            "The browser session ended before a DQA confirmation page was detected.",
            ["If you already submitted, copy the Review ID from DQA and enter it below.",
             "Otherwise click Open DQA browser again, submit the review yourself, and wait for the ID.",
             "Only start another automated session if a duplicate submission is acceptable."],
        )
    return dqa_problem(
        "unknown",
        "DQA review not captured",
        "No verified ID was captured. Check that the official form opens and the dropdown labels match. "
        "If you already submitted, enter the Review ID below instead of retrying.",
        ["If DQA shows a Review ID, copy it and enter it in the field below.",
         "Use Open DQA browser again only when you still need to submit the review.",
         "Do not retry if that would create a duplicate submission."],
    )


@app.post("/api/runs/<run_id>/dqa/capture")
def capture_dqa_id(run_id):
    job = get_job(run_id)
    value = normalize_dqa_id((request.get_json() or {}).get("dqa_id"))
    if not value:
        raise PortalError("Enter the DQA Review ID exactly as shown on the official confirmation page.")
    with LOCK:
        if job["status"] not in {"draft", "ready"}:
            abort(409, "This release is not ready for DQA review.")
        if job["dqa_status"] == "captured":
            if job["dqa_id"] == value:
                return jsonify(dqa_status="captured", dqa_id=value)
            abort(409, "A different DQA ID is already saved for this release.")
        if job["dqa_status"] == "reviewing":
            abort(409, "Wait for the open DQA browser session to finish.")
        if job["dqa_status"] not in {"idle", "failed"}:
            abort(409, "This release cannot accept a DQA ID in its current state.")
        _apply_dqa_capture(job, value, "Review the saved ID and the target issue before approving.")
    return jsonify(dqa_status="captured", dqa_id=value)


@app.post("/api/runs/<run_id>/jira")
def approve_dqa(run_id):
    job = get_job(run_id)
    data = request.get_json()
    jira = session_jira()
    with LOCK:
        if job["dqa_status"] != "captured" or job["jira_status"] != "idle":
            abort(409, "There is no new captured ID available to post.")
        if data.get("approved") is not True or data.get("target") != job["target"] or data.get("dqa_id") != job["dqa_id"]:
            abort(409, "Confirm the Jira issue and the exact captured review ID.")
        job["jira_status"] = "posting"
        save_dqa_state(job)
    try:
        comment = jira.post_dqa(job["target"], job["dqa_id"])
    except Exception:
        set_status(job, jira_status="check_issue")
        raise PortalError("The Jira write could not be confirmed. Check the target issue for the comment before attempting another write.") from None
    set_status(job, jira_status="posted", jira_comment=comment)
    return jsonify(comment=comment)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("RFR_PORT", "8765")), debug=False)
