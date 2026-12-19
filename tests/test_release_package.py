from __future__ import annotations

import json
from pathlib import Path

import pytest
from docx import Document
from openpyxl import Workbook, load_workbook

from docx_handler import update_docx
from excel_handler import update_workbook
from main import _process_one, main
from pdf_export import convert_docx_to_pdf, convert_office_to_pdf, export_word_pdfs
from srn_changes import apply_srn_release_changes
from version_manager import (
    ApiChange,
    ConfigError,
    FeatureChangeSet,
    JiraTicket,
    MobileApplication,
    ReleaseData,
    ReleaseFeature,
    TemplateFile,
    load_release_data,
    output_filename,
    resolve_catalog,
)


@pytest.fixture(autouse=True)
def _skip_pdf_export(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("main.export_word_pdfs", lambda destination, on_progress=None: [])


def _release(**overrides) -> ReleaseData:
    payload = dict(
        rfr_no="RFR-9999",
        version_no="vX.10.0.314.4.1",
        released_by="Released Person",
        approved_by="Approved Person",
        release_date="24-11-2026",
        project_name="Etisalat Consumer",
        customer_name="Etisalat",
        customer_location="Afghanistan",
        release_type="minor",
        purpose_of_delivery="Delivery against purchase order.",
        jira_tickets=[],
        release_builds=["build-a"],
        previous_version="vX.10.0.314.4.0",
    )
    payload.update(overrides)
    return ReleaseData(**payload)


def test_blank_mandatory_field_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "release.json"
    path.write_text(json.dumps({"rfr_no": "RFR-1", "version_no": ""}), encoding="utf-8")
    with pytest.raises(ConfigError, match="Missing mandatory fields"):
        load_release_data(path)


def test_invalid_date_is_rejected(tmp_path: Path) -> None:
    release = _release()
    path = tmp_path / "release.json"
    path.write_text(
        json.dumps(
            {
                "rfr_no": release.rfr_no,
                "version_no": release.version_no,
                "released_by": release.released_by,
                "approved_by": release.approved_by,
                "release_date": "2026-11-24",
                "project_name": release.project_name,
                "customer_name": release.customer_name,
                "customer_location": release.customer_location,
                "release_type": release.release_type,
                "purpose_of_delivery": release.purpose_of_delivery,
                "jira_tickets": [],
                "release_builds": [],
                "previous_version": release.previous_version,
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ConfigError, match="release_date"):
        load_release_data(path)


def test_word_pdf_export_records_a_validated_pdf(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    docx = tmp_path / "Software_Release_Notes.docx"
    Document().save(docx)

    def fake_run(command, **_kwargs):
        outdir = Path(command[command.index("--outdir") + 1])
        (outdir / "Software_Release_Notes.pdf").write_bytes(b"%PDF-1.4")

        class Result:
            returncode = 0
            stdout = ""
            stderr = ""

        return Result()

    monkeypatch.setattr("pdf_export.soffice_path", lambda: "/usr/bin/soffice")
    monkeypatch.setattr("pdf_export.subprocess.run", fake_run)
    change = convert_docx_to_pdf(docx)
    assert change.status == "VALIDATED"
    assert change.file_name == "Software_Release_Notes.pdf"
    assert (tmp_path / "Software_Release_Notes.pdf").read_bytes().startswith(b"%PDF")


def test_excel_files_are_not_exported_to_pdf(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    workbook = Workbook()
    workbook.active.title = "DoD - Project Engg"
    workbook.save(tmp_path / "DOD_vX.10.0.314.4.1.xlsx")
    (tmp_path / "notes.txt").write_text("not a workbook", encoding="utf-8")

    def fake_run(command, **_kwargs):
        source = Path(command[-1])
        source.with_suffix(".pdf").write_bytes(b"%PDF-1.4")

        class Result:
            returncode = 0
            stdout = ""
            stderr = ""

        return Result()

    monkeypatch.setattr("pdf_export.soffice_path", lambda: "/usr/bin/soffice")
    monkeypatch.setattr("pdf_export.subprocess.run", fake_run)
    changes = export_word_pdfs(tmp_path)
    assert changes == []
    assert (tmp_path / "DOD_vX.10.0.314.4.1.xlsx").is_file()
    assert not (tmp_path / "DOD_vX.10.0.314.4.1.pdf").exists()


def test_word_pdf_export_reports_missing_libreoffice(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    docx = tmp_path / "Notes.docx"
    Document().save(docx)
    monkeypatch.setattr("pdf_export.soffice_path", lambda: None)
    change = convert_docx_to_pdf(docx)
    assert change.status == "ERROR"
    assert "LibreOffice" in change.remarks


def test_supplied_reports_are_copied_unchanged(tmp_path: Path) -> None:
    templates = tmp_path / "templates"
    templates.mkdir()
    source = templates / "Security_Reports.zip"
    source.write_bytes(b"PK supplied-report")
    destination = tmp_path / "out"
    destination.mkdir()
    changes = _process_one(
        templates,
        destination,
        TemplateFile("Security_Reports.zip", "supplied_report", "Security_Reports"),
        _release(),
        None,
    )
    copied = destination / "Security_Reports_vX.10.0.314.4.1.zip"
    assert copied.read_bytes() == source.read_bytes()
    assert changes[0].status == "VALIDATED"
    assert "not regenerated" in changes[0].remarks


def test_rtm_does_not_receive_the_release_version(tmp_path: Path) -> None:
    path = tmp_path / "RTM.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet["A1"] = "Issue Key"
    sheet["I1"] = "Release Version"
    sheet["M1"] = "Product Version"
    sheet["A2"] = "MON-102774"
    sheet["I2"] = "-"
    sheet["M2"] = "mobiquity Pay 11"
    workbook.save(path)
    workbook.close()
    changes = update_workbook(path, _release(), "rtm")
    saved = load_workbook(path)
    assert saved.active["I2"].value == "-"
    assert saved.active["M2"].value == "mobiquity Pay 11"
    assert saved.active["A2"].value == "MON-102774"
    saved.close()
    decision = [item for item in changes if item.field == "product version"]
    assert decision[0].status == "VALIDATED"
    assert "not written" in decision[0].remarks


def test_fsd_revision_table_does_not_get_a_product_row(tmp_path: Path) -> None:
    path = tmp_path / "FSD.docx"
    document = Document()
    table = document.add_table(rows=2, cols=3)
    for cell, text in zip(table.rows[0].cells, ("Version Number", "Date", "Description of Changes")):
        cell.text = text
    for cell, text in zip(table.rows[1].cells, ("1.0", "16-04-2024", "Initial Draft")):
        cell.text = text
    document.save(path)
    changes = update_docx(path, _release(), "fsd", None)
    saved = Document(path)
    assert changes[0].status == "VALIDATED"
    assert "No product-release row" in changes[0].remarks
    assert len(saved.tables[0].rows) == 2
    assert saved.tables[0].rows[1].cells[0].text == "1.0"
    assert "vX.10.0.314.4.1" not in saved.tables[0].rows[1].cells[0].text


def test_installation_manual_split_version_is_updated(tmp_path: Path) -> None:
    path = tmp_path / "Installation_Manual_K8s.docx"
    document = Document()
    paragraph = document.add_paragraph("")
    for piece in ("mobiquityPay", " vX.10", ".", "0.3", "1", "4.", "4", ".0"):
        paragraph.add_run(piece)
    document.add_paragraph("For mobiquity version X.7 onwards")
    document.add_paragraph("installation of mobiquity Pay version X.10.")
    document.save(path)
    changes = update_docx(path, _release(), "installation_manual", None)
    text = "\n".join(item.text for item in Document(path).paragraphs)
    assert changes[0].status == "UPDATED"
    assert "vX.10.0.314.4.1" in text
    assert "vX.10.0.314.4.0" not in text
    assert "version X.7" in text
    assert "version X.10." in text


def test_impact_history_keeps_only_the_latest_version(tmp_path: Path) -> None:
    path = tmp_path / "Impact_Analysis.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Version History"
    sheet["B4"] = "Version"
    sheet["C4"] = "Date"
    sheet["D4"] = "Author"
    sheet["B5"] = "MobiquityPay_vX.10.0.314.4.0"
    sheet["C5"] = "29-04-2026"
    sheet["D5"] = "Old Author"
    sheet["B6"] = "MobiquityPay_vX.10.0.314.3.0"
    sheet["C6"] = "13-02-2026"
    workbook.save(path)
    workbook.close()
    update_workbook(path, _release(), "impact")
    saved = load_workbook(path)
    history = saved["Version History"]
    assert history["B5"].value == "MobiquityPay_vX.10.0.314.4.1"
    assert history["C5"].value == "24-11-2026"
    assert history["D5"].value == "Released Person"
    assert history["B6"].value is None
    assert history["C6"].value is None
    saved.close()


def test_impact_jira_cell_is_kept(tmp_path: Path) -> None:
    path = tmp_path / "Impact_Analysis.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "IA Form"
    sheet["C6"] = "Explain or show example of how defect  has caused failure "
    sheet["C7"] = "EAP-19749"
    workbook.save(path)
    workbook.close()
    release = _release(
        jira_tickets=[
            JiraTicket("EAP-19749", "Recorded"),
            JiraTicket("MON-1", "New"),
        ]
    )
    changes = update_workbook(path, release, "impact")
    saved = load_workbook(path)
    assert saved["IA Form"]["C7"].value == "EAP-19749"
    saved.close()
    kept = [item for item in changes if item.field == "jira" and item.status == "VALIDATED"]
    review = [item for item in changes if item.field == "jira" and item.status == "MANUAL REVIEW"]
    assert kept[0].old_value == "EAP-19749"
    assert review[0].new_value == "MON-1"


def test_oam_v10_spelling_becomes_vx_form(tmp_path: Path) -> None:
    path = tmp_path / "Comviva_OAM.docx"
    document = Document()
    document.add_paragraph("Etisalat Channel X.10.0.314.4.0")
    document.add_paragraph("Platform v11.3.0 and manual v1.0")
    header = document.sections[0].header.paragraphs[0]
    header.add_run("Channel v10.0.314.4")
    header.add_run(".0")
    document.save(path)
    changes = update_docx(path, _release(), "oam", None)
    text = "\n".join(paragraph.text for paragraph in Document(path).paragraphs)
    header_text = Document(path).sections[0].header.paragraphs[0].text
    assert changes[0].status == "UPDATED"
    assert "X.10.0.314.4.1" in text
    assert "X.10.0.314.4.0" not in text
    assert "v11.3.0" in text
    assert "v1.0" in text
    assert "vX.10.0.314.4.1" in header_text
    assert "v10.0.314.4.0" not in header_text


def test_one_command_dry_run_writes_nothing(tmp_path: Path) -> None:
    templates, catalog, config = _package(tmp_path)
    code = main(
        [
            "--config",
            str(config),
            "--catalog",
            str(catalog),
            "--templates",
            str(templates),
            "--output",
            str(tmp_path / "out"),
            "--reports",
            str(tmp_path / "reports"),
            "--dry-run",
        ]
    )
    assert code == 0
    assert not (tmp_path / "out").exists()
    assert not (tmp_path / "reports").exists()


def test_output_names_use_release_version() -> None:
    release = _release(filename_overrides={"Impact Analysis Document_vX.10.0.324.4.0.xlsx": ""})
    impact, _ = output_filename(
        "Impact Analysis Document_vX.10.0.324.4.0.xlsx",
        release,
        "Impact_Analysis",
        "impact",
    )
    readme, _ = output_filename("readme.vX10.0.314.4.0.md", release, "readme", "readme")
    manual, _ = output_filename(
        "Comviva_mobiquityPay vX.10.0.314.4.0_K8s Installation Manual.docx",
        release,
        "Installation_Manual",
        "installation_manual",
    )
    sql, _ = output_filename("version.sql", release, "", "version_sql")
    assert impact == "Impact_Analysis_vX.10.0.314.4.1.xlsx"
    assert readme == "readme_vX.10.0.314.4.1.md"
    assert manual == "Installation_Manual_K8s_vX.10.0.314.4.1.docx"
    assert sql == "version.sql"


def test_history_row_is_inserted_and_previous_row_remains(tmp_path: Path) -> None:
    templates, catalog, config = _package(tmp_path)
    assert main(["--config", str(config), "--catalog", str(catalog), "--templates", str(templates), "--output", str(tmp_path / "out"), "--reports", str(tmp_path / "reports")]) == 0
    output = tmp_path / "out" / "RFR-9999_vX.10.0.314.4.1"
    document = Document(output / "Software_Release_Notes_vX.10.0.314.4.1.docx")
    table = document.tables[0]
    assert "vX.10.0.314.4.1" in table.rows[1].cells[0].text
    assert table.rows[1].cells[1].text == "24-11-2026"
    description = table.rows[1].cells[2].text
    assert "EAP-1" in description
    assert "Sample ticket" in description
    assert "RFR-9999" not in description
    assert "Delivery against purchase order." not in description
    assert "build-a" not in description
    assert "vX.10.0.314.4.0" in table.rows[2].cells[0].text
    assert table.rows[2].cells[1].text == "29-04-2026"
    assert "VX.10.0.314.3.0" in table.rows[3].cells[0].text
    assert "24-11-2026" in document.paragraphs[0].text
    assert (templates / "Software_Release_Notes_vX.10.0.314.4.0.docx").stat().st_size > 0
    original = Document(templates / "Software_Release_Notes_vX.10.0.314.4.0.docx")
    assert "vX.10.0.314.4.1" not in original.tables[0].rows[1].cells[0].text


def test_running_again_does_not_overwrite_the_release_folder(tmp_path: Path) -> None:
    templates, catalog, config = _package(tmp_path)
    args = ["--config", str(config), "--catalog", str(catalog), "--templates", str(templates), "--output", str(tmp_path / "out"), "--reports", str(tmp_path / "reports")]
    assert main(args) == 0
    assert main(args) == 1


def test_dry_run_creates_no_release_folder(tmp_path: Path) -> None:
    templates, catalog, config = _package(tmp_path)
    assert main(["--config", str(config), "--catalog", str(catalog), "--templates", str(templates), "--output", str(tmp_path / "out"), "--dry-run"]) == 0
    assert not (tmp_path / "out").exists()


def test_reference_folder_can_be_a_previous_release(tmp_path: Path) -> None:
    reference = tmp_path / "previous"
    reference.mkdir()
    (reference / "Software_Release_Notes_vX.10.0.314.4.1.docx").write_bytes(b"")
    (reference / "version.sql").write_text("select 1;\n", encoding="utf-8")
    catalog = [
        TemplateFile("Software_Release_Notes_vX.10.0.314.4.0.docx", "release_notes"),
        TemplateFile("version.sql", "version_sql"),
    ]
    resolved = resolve_catalog(reference, catalog, _release())
    assert resolved[0].path == "Software_Release_Notes_vX.10.0.314.4.1.docx"
    assert resolved[1].path == "version.sql"


def test_formula_is_kept_and_sql_version_is_updated(tmp_path: Path) -> None:
    templates, catalog, config = _package(tmp_path)
    main(["--config", str(config), "--catalog", str(catalog), "--templates", str(templates), "--output", str(tmp_path / "out"), "--reports", str(tmp_path / "reports")])
    output = tmp_path / "out" / "RFR-9999_vX.10.0.314.4.1"
    workbook = load_workbook(output / "DOD_vX.10.0.314.4.1.xlsx")
    assert workbook.active["A1"].value == "=1+1"
    assert "vX.10.0.314.4.1" in workbook.active["B1"].value
    workbook.close()
    rollback = (output / "version_rollback.sql").read_text(encoding="utf-8")
    version_sql = (output / "version.sql").read_text(encoding="utf-8")
    assert "vX.10.0.314.4.1" in rollback
    assert "vX.10.0.314.4.0" not in rollback
    assert "''vX.10.0.314.4.1''" in version_sql
    assert "'MINOR'" in version_sql
    assert "vX.10.0.314.4.0" in (templates / "version.sql").read_text(encoding="utf-8")


def test_split_version_run_is_updated(tmp_path: Path) -> None:
    templates, catalog, config = _package(tmp_path)
    main(["--config", str(config), "--catalog", str(catalog), "--templates", str(templates), "--output", str(tmp_path / "out"), "--reports", str(tmp_path / "reports")])
    document = Document(tmp_path / "out" / "RFR-9999_vX.10.0.314.4.1" / "Software_Release_Notes_vX.10.0.314.4.1.docx")
    cover = "".join(run.text for run in document.paragraphs[1].runs)
    assert "X.10.0.314.4.1" in cover
    assert document.paragraphs[1].runs[1].bold is True


def test_paragraph_release_notes_are_filled_from_json(tmp_path: Path) -> None:
    document = Document()
    document.add_heading("2.1 New Features / Functionalities Added", level=2)
    document.add_paragraph("Digital KYC feature")
    document.add_heading("2.2 Existing Features / Functionalities Modified", level=2)
    document.add_heading("NA", level=2)
    document.add_heading("2.3 Deprecated Features", level=2)
    document.add_paragraph("NA")
    document.add_heading("5 Software File Names", level=1)
    path = tmp_path / "gmec-notes.docx"
    document.save(path)
    release = _release(
        new_features=FeatureChangeSet(
            apis=[ApiChange("KYC API", "Starts digital KYC")],
            features=[ReleaseFeature("Onboarding", "Digital KYC", "Oman")],
        ),
        modified_features=FeatureChangeSet(features=[ReleaseFeature("Channel", "KYC status", "")]),
        mobile_applications=[MobileApplication("Android SDK", "sdk-android.apk")],
    )
    apply_srn_release_changes(path, release)
    saved = Document(path)
    body = "\n".join(paragraph.text for paragraph in saved.paragraphs)
    assert "Onboarding / Digital KYC / Oman" in body
    assert "KYC API: Starts digital KYC" in body
    assert "Channel / KYC status" in body
    assert "Android SDK: sdk-android.apk" in body
    assert "Digital KYC feature" not in body


def test_feature_table_uses_the_base_columns(tmp_path: Path) -> None:
    document = Document()
    document.add_heading("New Features / Functionalities/APIs Added", level=2)
    document.add_paragraph("APIs:")
    document.add_paragraph("None")
    document.add_paragraph("Features:")
    table = document.add_table(rows=2, cols=3)
    for cell, value in zip(table.rows[0].cells, ["Module", "Feature", "Sub Feature"]):
        cell.text = value
    for cell, value in zip(table.rows[1].cells, ["Old Module", "Old Feature", "Old Sub"]):
        cell.text = value
    document.add_heading("Existing Features/Functionalities Modified", level=2)
    document.add_paragraph("APIs:")
    document.add_paragraph("None")
    document.add_paragraph("Features:")
    document.add_paragraph("None")
    document.add_paragraph("MOBILE_APPLICATIONS")
    mobile = document.add_table(rows=1, cols=2)
    mobile.rows[0].cells[0].text = "Old app"
    mobile.rows[0].cells[1].text = "old.apk"
    path = tmp_path / "notes.docx"
    document.save(path)
    release = _release(
        new_features=FeatureChangeSet(
            apis=[ApiChange("Transfer API", "Moves money between channels")],
            features=[
                ReleaseFeature("Payments", "Airtime pop-up", ""),
                ReleaseFeature("Payments", "Bill payment", "Etisalat Channel app"),
            ],
        ),
        modified_features=FeatureChangeSet(features=[ReleaseFeature("Channel", "Channel-to-channel transfer", "")]),
        mobile_applications=[MobileApplication("Android Consumer SDUI app", "pvg_channel_fs5.apk")],
    )
    apply_srn_release_changes(path, release)
    saved = Document(path)
    feature_table = saved.tables[0]
    assert [cell.text.strip() for cell in feature_table.rows[0].cells] == ["Module", "Feature", "Sub Feature"]
    assert feature_table.rows[1].cells[0].text.strip() == "Payments"
    assert feature_table.rows[1].cells[1].text.strip() == "Airtime pop-up"
    assert feature_table.rows[2].cells[1].text.strip() == "Bill payment"
    assert feature_table.rows[2].cells[2].text.strip() == "Etisalat Channel app"
    assert "Old Module" not in " ".join(cell.text for row in feature_table.rows for cell in row.cells)
    modified = saved.tables[1]
    assert [cell.text.strip() for cell in modified.rows[0].cells] == ["Module", "Feature", "Sub Feature"]
    assert modified.rows[1].cells[0].text.strip() == "Channel"
    assert saved.tables[2].rows[0].cells[0].text.strip() == "Android Consumer SDUI app"
    assert saved.tables[2].rows[0].cells[1].text.strip() == "pvg_channel_fs5.apk"
    body = "\n".join(paragraph.text for paragraph in saved.paragraphs)
    assert "Transfer API: Moves money between channels" in body
    empty = _release(new_features=FeatureChangeSet(configured=True),
                     modified_features=FeatureChangeSet(configured=True), mobile_applications_configured=True)
    apply_srn_release_changes(path, empty)
    saved = Document(path)
    assert len(saved.tables) == 3
    assert [table.rows[-1].cells[0].text.strip() for table in saved.tables] == ["None", "None", "None"]
    assert "Transfer API" not in "\n".join(paragraph.text for paragraph in saved.paragraphs)


def _package(tmp_path: Path) -> tuple[Path, Path, Path]:
    templates = tmp_path / "templates"
    templates.mkdir()
    document = Document()
    document.add_paragraph("MobiquityPay_vX.10.0.314.4.0 released on 29-04-2026")
    cover = document.add_paragraph("")
    cover.add_run("version ")
    first = cover.add_run("X.10.0.314.")
    first.bold = True
    cover.add_run("4")
    cover.add_run(".0")
    table = document.add_table(rows=3, cols=3)
    for cell, text in zip(table.rows[0].cells, ("Release version", "Release Date", "Description of the release")):
        cell.text = text
    for cell, text in zip(table.rows[1].cells, ("MobiquityPay_vX.10.0.314.4.0", "29-04-2026", "Mobiquity_vX.10.0.314.4.0")):
        cell.text = text
    for cell, text in zip(table.rows[2].cells, ("VX.10.0.314.3.0(Abandoned)", "13-02-2026", "Mobiquity_vX.10.0.314.3.0")):
        cell.text = text
    document.save(templates / "Software_Release_Notes_vX.10.0.314.4.0.docx")
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "DoD - Project Engg"
    sheet["A1"] = "=1+1"
    sheet["B1"] = "MobiquityPay_vX.10.0.314.4.0"
    sheet["A2"] = "Client Name"
    sheet["B2"] = "Old Customer"
    sheet["A6"] = "Date"
    sheet["B6"] = "29/04/2026"
    workbook.save(templates / "DOD_vX.10.0.314.4.0.xlsx")
    (templates / "version.sql").write_text(
        "Insert into VERSION (VERSION_NAME, VERSION_TYPE, INSTALLATION_DATE) "
        "Values (''vX.10.0.314.4.0'', 'MINOR', SYSDATE);\n",
        encoding="utf-8",
    )
    (templates / "version_rollback.sql").write_text(
        "delete from version where VERSION_NAME = 'vX.10.0.314.4.0';\n",
        encoding="utf-8",
    )
    (templates / "readme.vX10.0.314.4.0.md").write_text(
        "Product Version : vX.10.0.314.4.0\nDate of release : 29-04-2026\n",
        encoding="utf-8",
    )
    Document().save(templates / "FSD.docx")
    catalog = {
        "files": [
            {"path": "Software_Release_Notes_vX.10.0.314.4.0.docx", "role": "release_notes"},
            {"path": "DOD_vX.10.0.314.4.0.xlsx", "role": "dod"},
            {"path": "readme.vX10.0.314.4.0.md", "role": "readme"},
            {"path": "version.sql", "role": "version_sql"},
            {"path": "version_rollback.sql", "role": "rollback_sql"},
            {"path": "FSD.docx", "role": "fsd"},
        ]
    }
    catalog_path = tmp_path / "catalog.json"
    catalog_path.write_text(json.dumps(catalog), encoding="utf-8")
    release = _release()
    config = {
        "rfr_no": release.rfr_no,
        "version_no": release.version_no,
        "released_by": release.released_by,
        "approved_by": release.approved_by,
        "release_date": release.release_date,
        "project_name": release.project_name,
        "customer_name": release.customer_name,
        "customer_location": release.customer_location,
        "release_type": release.release_type,
        "purpose_of_delivery": release.purpose_of_delivery,
        "jira_tickets": [{"id": "EAP-1", "description": "Sample ticket"}],
        "release_builds": release.release_builds,
        "previous_version": release.previous_version,
        "approve_sql_version_replacement": False,
        "filename_overrides": {},
    }
    config_path = tmp_path / "release.json"
    config_path.write_text(json.dumps(config), encoding="utf-8")
    return templates, catalog_path, config_path
