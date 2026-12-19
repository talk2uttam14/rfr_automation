from __future__ import annotations

from pathlib import Path

from docx import Document
from openpyxl import Workbook

from rfr_release.inventory import build_inventory
from rfr_release.patterns import RELEASE_VERSION_RE, is_history_header
from rfr_release.redact import redact_text


def test_version_pattern_skips_ipv4() -> None:
    text = "Server 172.19.10.210 version vX.10.0.314.4.0 and v11.1.0"
    found = RELEASE_VERSION_RE.findall(text)
    assert "vX.10.0.314.4.0" in found
    assert "v11.1.0" in found
    assert "172.19.10.210" not in found


def test_history_header_requires_version_and_context() -> None:
    assert is_history_header(["Version", "Release date", "Description"])
    assert not is_history_header(["Version"])
    assert not is_history_header(["Name", "Value"])


def test_jira_filter_skips_technical_tokens() -> None:
    from rfr_release.patterns import is_jira_key

    assert is_jira_key("EAP-19749")
    assert is_jira_key("DFSL3-29541")
    assert not is_jira_key("SHA-256")
    assert not is_jira_key("UTF-8")
    assert not is_jira_key("TC-01")


def test_redact_omits_password() -> None:
    cleaned = redact_text("Password- wallet and Username - wallet")
    assert "wallet" not in cleaned
    assert "[omitted]" in cleaned


def test_docx_inventory_finds_history_and_split_run(tmp_path: Path) -> None:
    document = Document()
    paragraph = document.add_paragraph("")
    paragraph.add_run("Release ")
    paragraph.add_run("vX.10.0.314")
    paragraph.add_run(".4.0")
    document.add_paragraph("Date of release: 29-04-2026")
    document.add_paragraph("Change description", style="Heading 1")
    table = document.add_table(rows=2, cols=3)
    table.rows[0].cells[0].text = "Version"
    table.rows[0].cells[1].text = "Release date"
    table.rows[0].cells[2].text = "Description"
    table.rows[1].cells[0].text = "vX.10.0.300.0.0"
    table.rows[1].cells[1].text = "01-01-2026"
    table.rows[1].cells[2].text = "Previous release"
    target = tmp_path / "Software_Release_Notes_vX.10.0.314.4.0.docx"
    document.save(target)
    before = target.read_bytes()

    inventory = build_inventory(tmp_path)

    assert target.read_bytes() == before
    record = next(item for item in inventory.documents if item.name == target.name)
    assert record.error is None
    assert any(item.value == "vX.10.0.314.4.0" for item in record.versions)
    assert record.split_run_version_count == 1
    assert any(table.history_candidate for table in record.tables)
    assert any("29-04-2026" == item.value for item in record.dates)
    assert record.change_sections


def test_xlsx_inventory_does_not_save(tmp_path: Path) -> None:
    workbook = Workbook()
    sheet = workbook.active
    assert sheet is not None
    sheet.title = "History"
    sheet.append(["Version", "Date", "Jira"])
    sheet.append(["vX.10.0.314.4.0", "29-04-2026", "EAP-19749"])
    target = tmp_path / "DOD_vX.10.0.314.4.0.xlsx"
    workbook.save(target)
    before = target.read_bytes()

    inventory = build_inventory(tmp_path)

    assert target.read_bytes() == before
    record = next(item for item in inventory.documents if item.name == target.name)
    assert record.error is None
    assert any(item.value == "EAP-19749" for item in record.jira_keys)
    assert any(table.history_candidate for table in record.tables)
