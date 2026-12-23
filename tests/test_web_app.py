import io
import json
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

import web_app as studio
from web_release import DOCS, PortalError, checklist, document_status, issue_key, stage_document


@pytest.fixture
def client(monkeypatch, tmp_path):
    class InlinePool:
        def submit(self, op, *args):
            op(*args)

    monkeypatch.setattr(studio, "JOBS", {})
    monkeypatch.setattr(studio, "SESSIONS", {})
    monkeypatch.setattr(studio, "RUNS", tmp_path / "runs")
    monkeypatch.setattr(studio, "POOL", InlinePool())
    monkeypatch.setattr(studio, "save_release_data", lambda payload: None)
    monkeypatch.setattr(studio, "save_manifest", lambda payload: None)
    return studio.app.test_client()


def headers():
    return {"X-Release-Token": studio.CSRF}


def release():
    return dict(rfr_no="RFR-999999", version_no="vX.10.0.314.4.1", previous_version="vX.10.0.314.4.0",
                release_type="patch", release_date="15-12-2026", released_by="Test author", approved_by="Test reviewer",
                project_name="Test project", customer_name="Test customer", customer_location="Test location",
                purpose_of_delivery="Test release", jira_tickets=[{"id": "TEST-1", "description": "Sample change"}],
                release_builds=[], approve_sql_version_replacement=False)


def build(client, choices, **kwargs):
    res = client.post("/api/build", data={"release": json.dumps(release()), "conditions": "{}",
                                         "sources": json.dumps(choices), **kwargs}, headers=headers())
    assert res.status_code == 202, res.get_json()
    run = res.get_json()["id"]
    return run, client.get(f"/api/runs/{run}").get_json()


def test_major_minor_and_patch_conditions():
    assert {"fsd", "manual"} <= checklist("major", {})
    assert not {"mop", "impact"} & checklist("major", {})
    assert not {"impact", "manual", "oam"} & checklist("minor", {"no_binary_change": True})
    assert {"impact", "manual", "boq"} <= checklist("minor", {"new_cr": True, "fresh_deployment": True})
    assert {"mop", "impact"} <= checklist("patch", {})
    assert not {"manual", "oam", "mop"} & checklist("patch", {"standalone_mobile": True})
    assert {"rca", "user_manual"} <= checklist("patch", {"critical_l3": True, "ui_changes": True})
    assert checklist("rcc", {}) == checklist("patch", {})


def test_document_status_lists_required_found_and_missing():
    status = document_status(
        ["readme.txt", "Code Coverage-Sonar.zip", "DoD-Project_Engineering.xlsx", "UAT-closure.msg"],
        "minor",
        {},
    )
    found = {row["id"] for row in status["found"]}
    missing = {row["id"] for row in status["missing"]}
    required = {row["id"] for row in status["required_documents"]}
    assert {"srn", "readme", "smoke", "rrr", "dod", "rtm", "fsd", "coverage"} <= required
    assert {"readme", "coverage", "dod"} <= found
    assert {"fsd", "rrr", "srn", "smoke", "rtm"} <= missing
    assert "UAT-closure.msg" in status["extra"]
    assert status["found_count"] == 3
    assert status["missing_count"] == len(missing)


def test_issue_input_restricted_to_comviva():
    assert issue_key("https://comviva.atlassian.net/browse/RFR-6705?focusedCommentId=1") == "RFR-6705"
    with pytest.raises(PortalError):
        issue_key("https://example.com/browse/RFR-6705")


def test_installation_zip_uses_editable_manual_and_keeps_paths_local(tmp_path):
    source = tmp_path / "manuals.zip"
    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr("../../K8s Installation Manual.docx", b"word")
        archive.writestr("K8s Installation Manual.pdf", b"old pdf")
        archive.writestr("../../unexpected.txt", b"ignored")
    catalog = []
    stage_document(next(item for item in DOCS if item[0] == "manual"), [source],
                   tmp_path / "inputs", tmp_path / "evidence", catalog)
    assert catalog[0]["path"] == "manual"
    assert (tmp_path / "inputs" / "manual" / "K8s Installation Manual.docx").read_bytes() == b"word"
    assert not list(tmp_path.glob("evidence/**/*"))
    assert not (tmp_path / "unexpected.txt").exists()


def test_portal_rejects_foreign_host_origin_and_missing_csrf(client):
    assert client.get("/", base_url="http://example.com").status_code == 400
    assert client.get("/").status_code == 200
    assert b"Jira API token" in client.get("/").data
    assert client.get("/dashboard").status_code == 302
    assert client.get("/studio").status_code == 302
    assert client.post("/api/checklist", json={"release_type": "patch"}).status_code == 403
    assert client.post("/api/checklist", json={"release_type": "patch"},
                       headers=headers() | {"Origin": "http://example.com"}).status_code == 403


def test_checklist_api_reports_found_and_missing_documents(client, monkeypatch):
    monkeypatch.setattr(studio, "checklist_filenames", lambda: [
        "readme.txt", "Code Coverage-Sonar.zip", "Software_Release_Notes.docx",
    ])
    data = client.post("/api/checklist", json={"release_type": "minor", "conditions": {}}, headers=headers()).get_json()
    found = {row["id"] for row in data["found"]}
    missing = {row["id"] for row in data["missing"]}
    assert {"readme", "coverage", "srn"} <= found
    assert {"fsd", "rrr", "dod", "rtm", "smoke"} <= missing
    assert data["missing_count"] == len(data["missing"])
    assert data["found_count"] == 3


def test_failed_jira_attachment_falls_back_and_upload_overrides_source(client, monkeypatch, tmp_path):
    base = tmp_path / "base"
    base.mkdir()
    (base / "MOP.pdf").write_bytes(b"%PDF-1.6 local")
    monkeypatch.setattr(studio, "sources", lambda: (base, []))

    class FakeJira:
        def attachments(self, key):
            assert key == "RFR-6705"
            return [{"id": "11", "name": "MOP.pdf", "size": 20}]

        def download(self, attachment, target):
            raise PortalError("Attachment unavailable.")

    monkeypatch.setattr(studio, "Jira", FakeJira)
    assert client.post("/api/attachments", json={"issue": "RFR-6705"}, headers=headers()).get_json()["attachments"][0]["matches"] == ["mop"]
    run, state = build(client, {"mop": "11", "smoke": "skip"}, source_issue="RFR-6705",
                       smoke=(io.BytesIO(b"%PDF-1.6 upload"), "smoke.pdf"))
    assert state["status"] == "draft"
    assert "Impact analysis" in state["missing"]
    assert any("Attachment unavailable" in line for line in state["warnings"])
    response = client.get(f"/api/runs/{run}/download")
    assert "attachment" in response.headers["Content-Disposition"]
    with zipfile.ZipFile(io.BytesIO(response.data)) as archive:
        assert archive.read("documents/MOP_vX.10.0.314.4.1.pdf") == (base / "MOP.pdf").read_bytes()
        assert archive.read("documents/Smoke_Report_vX.10.0.314.4.1.pdf") == b"%PDF-1.6 upload"
        manifest = json.loads(archive.read("release-manifest.json"))
    assert manifest["target"] == "RFR-999999"
    assert manifest["draft"]


def test_only_captured_and_approved_id_is_posted_to_the_target(client, monkeypatch, tmp_path):
    monkeypatch.setattr(studio, "sources", lambda: (tmp_path, []))
    run, state = build(client, {})
    assert state["dqa_status"] == "idle"
    job = studio.JOBS[run]
    dqa = studio.dqa_config(job, {key: key for key in ("product_unit", "project_name", "product_name",
                                                       "customer", "location", "manager", "Delivery_Against")})
    key_select = next(select for select in dqa["selects"] if select["id"] == "srn")
    assert key_select["query"] == release()["rfr_no"] and "strategy" not in key_select
    assert dqa["submit"] is False and dqa["radioNames"] == dqa["checkboxes"] == []

    def fake_run(command, **kwargs):
        cwd = kwargs["cwd"]
        report = cwd / "reports" / "dqa-id.json"
        report.parent.mkdir()
        report.write_text('{"dqaId":"12345"}')
        assert kwargs["env"]["DQA_PORTAL_MODE"] == "1"
        return SimpleNamespace(returncode=0)

    posts = []

    class FakeJira:
        def post_dqa(self, key, dqa_id):
            posts.append((key, dqa_id))
            return "203"

    monkeypatch.setattr(studio.subprocess, "run", fake_run)
    monkeypatch.setattr(studio, "Jira", FakeJira)
    url = f"/api/runs/{run}/jira"
    approval = {"approved": True, "target": "RFR-999999", "dqa_id": "12345"}
    assert client.post(url, json=approval, headers=headers()).status_code == 409
    studio.run_dqa(job, dqa, Path("/mock/tsx"))
    assert client.post(url, json=approval | {"approved": False}, headers=headers()).status_code == 409
    assert client.post(url, json=approval | {"target": "RFR-6705"}, headers=headers()).status_code == 409
    assert client.post(url, json=approval, headers=headers()).get_json() == {"comment": "203"}
    studio.JOBS.clear()
    assert client.post(url, json=approval, headers=headers()).status_code == 409
    assert posts == [("RFR-999999", "12345")]


def test_dqa_dns_failure_is_visible_even_after_restart(client, monkeypatch, tmp_path):
    monkeypatch.setattr(studio, "sources", lambda: (tmp_path, []))
    run, _ = build(client, {})
    job = studio.JOBS[run]

    def fake_run(command, **kwargs):
        kwargs["stdout"].write("Fill status: navigation-failed\npage.goto: net::ERR_NAME_NOT_RESOLVED")
        return SimpleNamespace(returncode=1)

    monkeypatch.setattr(studio.subprocess, "run", fake_run)
    studio.run_dqa(job, {"selects": [{"id": "manager", "query": "Reviewed label"}], "textareas": []}, Path("/mock/tsx"))
    studio.JOBS.clear()
    url = f"/api/runs/{run}"
    state = client.get(url).get_json()
    assert state["dqa_status"] == "failed"
    assert state["dqa_error"]["code"] == "dns"
    assert "metric.comviva.com" in state["dqa_message"]
    assert state["dqa_defaults"]["manager"] == "Reviewed label"
    assert state["dqa_id"] == ""
    assert client.get(url + "/download").status_code == 200
    page = client.get(f"/dqa/{run}").data
    assert b"Check DQA access in your browser" in page
    assert b"id=\"dqa-alert\"" in page


def test_manual_dqa_id_moves_to_approval(client, monkeypatch, tmp_path):
    run = "a" * 32
    directory = tmp_path / "runs" / run
    directory.mkdir(parents=True)
    (directory / "package.zip").write_bytes(b"PK\x05\x06")
    (directory / "release_data.json").write_text(json.dumps(release()))
    job = {"id": run, "target": release()["rfr_no"], "release": release(), "directory": directory,
           "status": "ready", "message": "ok", "files": [], "documents": [],
           "dqa_status": "idle", "dqa_message": "", "dqa_error": None, "dqa_id": "",
           "jira_status": "idle", "jira_comment": ""}
    studio.JOBS[run] = job
    studio._apply_dqa_failure(
        job,
        studio.dqa_problem("id_not_found", "Enter the DQA Review ID", "Copy the ID from the confirmation page."),
    )
    url = f"/api/runs/{run}"
    capture_url = f"{url}/dqa/capture"
    assert client.post(capture_url, json={"dqa_id": "bad id"}, headers=headers()).status_code == 400
    saved = client.post(capture_url, json={"dqa_id": "50396"}, headers=headers()).get_json()
    assert saved == {"dqa_status": "captured", "dqa_id": "50396"}
    state = client.get(url).get_json()
    assert state["dqa_status"] == "captured"
    assert state["dqa_id"] == "50396"
    assert state["dqa_error"] is None


def test_login_keeps_token_in_memory_and_lists_projects(client, monkeypatch):
    class FakeJira:
        def __init__(self, email=None, token=None):
            assert email == "user@comviva.com"
            assert token == "secret-token"

        def myself(self):
            return {"displayName": "Test User"}

    monkeypatch.setattr(studio, "Jira", FakeJira)
    monkeypatch.setattr(studio, "list_release_projects", lambda jira: ["AGB Sudan", "Mobiquity"])
    denied = client.post("/api/login", json={"username": "user@comviva.com"}, headers=headers())
    assert denied.status_code == 400
    username_only = client.post("/api/login", json={"username": "user", "token": "secret-token"}, headers=headers())
    assert username_only.status_code == 400
    assert "full Jira email" in username_only.get_json()["error"]
    signed = client.post("/api/login", json={"username": "user@comviva.com", "token": "secret-token"}, headers=headers())
    assert signed.status_code == 200
    payload = signed.get_json()
    assert payload["authenticated"] is True
    assert payload["display_name"] == "Test User"
    assert "token" not in payload
    assert "secret-token" not in signed.get_data(as_text=True)
    dashboard = client.get("/dashboard")
    assert dashboard.status_code == 200
    assert b"Search and select a project" in dashboard.data
    assert b"Filter projects" not in dashboard.data
    assert b"Continue to release type" in dashboard.data
    assert b"Select release type" not in dashboard.data
    assert client.get("/release-type").status_code == 302
    assert client.get("/api/session").get_json()["email"] == "user@comviva.com"
    assert client.get("/api/projects").get_json()["projects"] == ["AGB Sudan", "Mobiquity"]
    assert client.post("/api/logout", json={}, headers=headers()).get_json() == {"authenticated": False}
    assert client.get("/dashboard").status_code == 302


def test_saved_reference_documents_are_listed_after_login(client, monkeypatch, tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "readme.txt").write_text("Product Version : Mobiquity_X.9.0.315.7.0\n", encoding="utf-8")
    monkeypatch.setattr(studio, "DOCS_DIR", docs)
    monkeypatch.setattr("reference_pack.DOCS_DIR", docs)
    monkeypatch.setattr(studio, "reference_files", lambda: [docs / "readme.txt"])
    monkeypatch.setattr(studio, "reference_status", lambda: {
        "downloaded": True,
        "folder": str(docs),
        "files": [{"name": "readme.txt", "size": 42, "url": "/api/reference/readme.txt"}],
        "project": "Global Money Exchange",
        "release_type": "minor",
        "source_issue": "RFR-8139",
        "last_approved": "RFR-8139",
        "release_saved": False,
    })

    class FakeJira:
        def __init__(self, email=None, token=None):
            pass

        def myself(self):
            return {"displayName": "Test User"}

    monkeypatch.setattr(studio, "Jira", FakeJira)
    signed = client.post("/api/login", json={"username": "user@comviva.com", "token": "secret-token"}, headers=headers())
    assert signed.status_code == 200
    session = client.get("/api/session").get_json()
    assert session["downloaded"] is True
    assert "readme.txt" in session["files"]
    listing = client.get("/api/reference").get_json()
    assert listing["files"][0]["name"] == "readme.txt"
    opened = client.get("/api/reference/readme.txt")
    assert opened.status_code == 200
    assert b"Mobiquity_X.9.0.315.7.0" in opened.data
    assert client.get("/api/reference/../readme.txt").status_code in {400, 404}


def test_studio_identity_autofills_from_last_approved_ticket(client, monkeypatch):
    class FakeJira:
        def __init__(self, email=None, token=None):
            pass

        def myself(self):
            return {"displayName": "Test User"}

        def json(self, route, params=None):
            if route == "field":
                return [
                    {"id": "customfield_name", "name": "Client Name"},
                    {"id": "customfield_loc", "name": "Client Location"},
                    {"id": "customfield_ver", "name": "Product Version Details"},
                ]
            if route == "issue/RFR-8139":
                return {
                    "key": "RFR-8139",
                    "fields": {
                        "summary": "MobiquityPay_vX.10.0.314.4.1",
                        "customfield_name": "Global Money Exchange",
                        "customfield_loc": "Oman",
                        "customfield_ver": "MobiquityPay_vX.10.0.314.4.1",
                    },
                }
            raise AssertionError(route)

    monkeypatch.setattr(studio, "Jira", FakeJira)
    monkeypatch.setattr(studio, "list_release_projects", lambda jira: ["Global Money Exchange"])
    signed = client.post("/api/login", json={"username": "user@comviva.com", "token": "secret-token"}, headers=headers())
    assert signed.status_code == 200
    session = next(iter(studio.SESSIONS.values()))
    session.update(project="Global Money Exchange", release_type="minor", last_approved="RFR-8139")
    page = client.get("/studio")
    assert page.status_code == 200
    assert b"Reference version" not in page.data
    assert b'name="previous_version"' in page.data
    identity = client.get("/api/identity").get_json()
    assert identity["customer_name"] == "Global Money Exchange"
    assert identity["customer_location"] == "Oman"
    assert identity["previous_version"] == "vX.10.0.314.4.1"
    assert identity["version_no"] == "vX.10.0.314.5.0"
    session["release_type"] = "patch"
    assert client.get("/api/identity").get_json()["version_no"] == "vX.10.0.314.4.2"
