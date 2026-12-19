from jira_portal import (bump_version, extract_version, file_source_issues, fill_missing_from_earlier_releases,
                         last_approved, list_release_projects, load_issue_identity, present_issue, release_kind)
from release_history import _history_version
from version_manager import version_forms


def issue(key, updated, acceptance, release_type, files=True):
    return {
        "key": key,
        "updated": updated,
        "releaseAcceptance": acceptance,
        "releaseType": release_type,
        "attachments": [{"id": "1", "name": "MOP.pdf", "size": 12}] if files else [],
    }


def test_release_kind_and_last_approved():
    issues = [
        issue("RFR-3", "2026-12-10T10:00:00.000+0000", "Open", "Patch"),
        issue("RFR-2", "2026-12-01T10:00:00.000+0000", "DQA Go", "Minor"),
        issue("RFR-1", "2026-11-01T10:00:00.000+0000", "DQA Go", "Major"),
    ]
    assert release_kind("Minor Release") == "minor"
    assert last_approved(issues)["key"] == "RFR-2"
    sources, warning = file_source_issues(issues, "patch")
    assert [item["key"] for item in sources] == ["RFR-2", "RFR-3"]
    assert warning == ""
    sources, warning = file_source_issues(issues, "minor")
    assert [item["key"] for item in sources] == ["RFR-2"]
    sources, warning = file_source_issues(issues, "rcc")
    assert [item["key"] for item in sources] == ["RFR-2", "RFR-3"]


def test_missing_last_release_documents_are_carried_forward():
    issues = [
        {
            "key": "RFR-2",
            "updated": "2026-12-01T10:00:00.000+0000",
            "releaseAcceptance": "DQA Go",
            "releaseType": "Minor",
            "attachments": [{"id": "1", "name": "readme.txt", "size": 12}],
        },
        {
            "key": "RFR-1",
            "updated": "2026-11-01T10:00:00.000+0000",
            "releaseAcceptance": "Open",
            "releaseType": "Minor",
            "attachments": [
                {"id": "2", "name": "Code Coverage-Sonar.zip", "size": 20},
                {"id": "3", "name": "readme.txt", "size": 12},
                {"id": "4", "name": "UAT-closure.msg", "size": 16},
            ],
        },
    ]
    chosen = {"readme.txt": issues[0]["attachments"][0]}
    carried = fill_missing_from_earlier_releases(None, issues, [issues[0]], chosen)
    assert "Code Coverage-Sonar.zip" in chosen
    assert "UAT-closure.msg" in chosen
    assert chosen["readme.txt"]["id"] == "1"
    assert carried == [
        {"name": "Code Coverage-Sonar.zip", "source": "RFR-1", "approved": False, "categories": ["coverage"]},
        {"name": "UAT-closure.msg", "source": "RFR-1", "approved": False, "categories": ["extra"]},
    ]


def test_existing_coverage_is_not_replaced_by_an_earlier_report():
    issues = [
        {
            "key": "RFR-2",
            "updated": "2026-12-01T10:00:00.000+0000",
            "releaseAcceptance": "DQA Go",
            "releaseType": "Minor",
            "attachments": [{"id": "1", "name": "Code Coverage-Sonar.zip", "size": 20}],
        },
        {
            "key": "RFR-1",
            "updated": "2026-11-01T10:00:00.000+0000",
            "releaseAcceptance": "Open",
            "releaseType": "Minor",
            "attachments": [{"id": "2", "name": "Older Code Coverage.zip", "size": 20}],
        },
    ]
    chosen = {"Code Coverage-Sonar.zip": issues[0]["attachments"][0]}
    carried = fill_missing_from_earlier_releases(None, issues, [issues[0]], chosen)
    assert list(chosen) == ["Code Coverage-Sonar.zip"]
    assert carried == []


def test_project_list_is_not_limited_to_autocomplete_suggestions():
    class FakeJira:
        def json(self, route, params=None):
            if route == "jql/autocompletedata/suggestions":
                return {"results": [{"value": f"Project {index}"} for index in range(15)]}
            if route == "field":
                return [{"id": "customfield_1", "name": "Project associated to Release"}]
            if route == "search/jql":
                start = 0 if not params.get("nextPageToken") else 50
                issues = [{"fields": {"customfield_1": f"Project {index}"}} for index in range(start, start + 50)]
                if start == 0:
                    return {"issues": issues, "nextPageToken": "page-2", "isLast": False}
                return {"issues": [{"fields": {"customfield_1": f"Project {index}"}} for index in range(50, 240)],
                        "isLast": True}
            raise AssertionError(route)

    projects = list_release_projects(FakeJira())
    assert len(projects) == 240
    assert "Project 0" in projects and "Project 239" in projects


def test_downloaded_version_spellings_are_replaced():
    forms = dict(version_forms("vX.9.0.315.7.0", "vX.9.0.315.8.0"))
    assert forms["vX.9.0.315.7.0"] == "vX.9.0.315.8.0"
    assert forms["X.9.0.315.7.0"] == "X.9.0.315.8.0"
    assert _history_version("Mobiquity_X.9.0.315.1.0", type("R", (), {"previous_version": "vX.9.0.315.7.0", "version_no": "vX.9.0.315.8.0"})()) == "Mobiquity_X.9.0.315.8.0"


def test_suggested_versions_follow_release_type():
    assert bump_version("vX.10.0.314.4.1", "minor") == "vX.10.0.314.5.0"
    assert bump_version("vX.10.0.314.4.1", "patch") == "vX.10.0.314.4.2"
    assert bump_version("x.10.0.314.4.1", "minor") == "x.10.0.314.5.0"
    assert bump_version("x.10.0.314.4.1", "patch") == "x.10.0.314.4.2"
    assert extract_version("MobiquityPay_vX.9.0.315.7.0") == "vX.9.0.315.7.0"
    assert extract_version("vX10.0.314.4.0") == "vX.10.0.314.4.0"


def test_identity_reads_customer_and_version_from_ticket():
    names = {
        "customfield_name": "Client Name",
        "customfield_loc": "Client Location",
        "customfield_ver": "Product Version Details",
    }
    issue = present_issue({
        "key": "RFR-8139",
        "fields": {
            "summary": "MobiquityPay_vX.9.0.315.7.0",
            "customfield_name": "Global Money Exchange",
            "customfield_loc": "Oman",
            "customfield_ver": "MobiquityPay_vX.9.0.315.7.0",
        },
    }, names)
    assert issue["customerName"] == "Global Money Exchange"
    assert issue["customerLocation"] == "Oman"
    assert issue["productVersion"] == "vX.9.0.315.7.0"

    class FakeJira:
        def json(self, route, params=None):
            if route == "field":
                return [{"id": field_id, "name": label} for field_id, label in names.items()]
            if route == "issue/RFR-8139":
                return {
                    "key": "RFR-8139",
                    "fields": {
                        "summary": "MobiquityPay_vX.9.0.315.7.0",
                        "customfield_name": "Global Money Exchange",
                        "customfield_loc": "Oman",
                        "customfield_ver": "MobiquityPay_vX.9.0.315.7.0",
                    },
                }
            raise AssertionError(route)

    identity = load_issue_identity(FakeJira(), "RFR-8139", "minor")
    assert identity["customer_name"] == "Global Money Exchange"
    assert identity["customer_location"] == "Oman"
    assert identity["previous_version"] == "vX.9.0.315.7.0"
    assert identity["version_no"] == "vX.9.0.315.8.0"
