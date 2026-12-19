from __future__ import annotations

from pathlib import Path

from docx import Document

from rfr_release.release_copy import (
    create_exact_release_copy,
    normalize_release_type,
    replace_token_in_docx,
)


def test_release_type_names() -> None:
    assert normalize_release_type("minor") == "MINOR"
    assert normalize_release_type("major") == "MAJOR"
    assert normalize_release_type("patch") == "PATCH"
    assert normalize_release_type("abandoned") == "ABANDONED"
    assert normalize_release_type("abandone") == "ABANDONED"


def test_single_run_replacement_keeps_the_run(tmp_path: Path) -> None:
    path = tmp_path / "notes.docx"
    document = Document()
    paragraph = document.add_paragraph("")
    run = paragraph.add_run("MobiquityPay_vX.10.0.300.0.0 released")
    run.bold = True
    run.font.name = "Arial"
    document.save(path)

    replaced = replace_token_in_docx(path, "vX.10.0.300.0.0", "vX.10.0.314.4.0")

    opened = Document(path)
    runs = opened.paragraphs[0].runs
    assert replaced == 1
    assert len(runs) == 1
    assert runs[0].text == "MobiquityPay_vX.10.0.314.4.0 released"
    assert runs[0].bold is True
    assert runs[0].font.name == "Arial"


def test_split_current_version_is_updated(tmp_path: Path) -> None:
    path = tmp_path / "split.docx"
    document = Document()
    paragraph = document.add_paragraph("")
    first = paragraph.add_run("vX.10.0.314")
    first.bold = True
    first.font.name = "Arial"
    paragraph.add_run(".4.0")
    document.save(path)

    replaced = replace_token_in_docx(path, "vX.10.0.314.4.0", "vX.10.0.999.0.0")

    opened = Document(path)
    runs = opened.paragraphs[0].runs
    assert replaced == 1
    assert "".join(run.text for run in runs) == "vX.10.0.999.0.0"
    assert runs[0].bold is True
    assert runs[0].font.name == "Arial"


def test_cover_version_without_leading_v_is_updated(tmp_path: Path) -> None:
    path = tmp_path / "cover.docx"
    document = Document()
    paragraph = document.add_paragraph("")
    paragraph.add_run("version ")
    paragraph.add_run("X.10.0.314.")
    paragraph.add_run("4")
    paragraph.add_run(".0")
    paragraph.add_run("VX.10.0.314.3.0")
    document.save(path)

    replaced = replace_token_in_docx(path, "vX.10.0.314.4.0", "vX.10.0.314.4.1")

    opened = Document(path)
    text = "".join(run.text for run in opened.paragraphs[0].runs)
    assert replaced == 1
    assert "X.10.0.314.4.1" in text
    assert "VX.10.0.314.3.0" in text
    assert "X.10.0.314.4.0" not in text


def test_exact_copy_does_not_change_source(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    sql = source / "version.sql"
    sql.write_text(
        "Insert into VERSION (VERSION_NAME, VERSION_TYPE, INSTALLATION_DATE) "
        "Values (''vX.10.0.314.4.0'', 'MINOR', SYSDATE);\n",
        encoding="utf-8",
    )
    readme = source / "readme.vX10.0.314.4.0 (3fad046b-75d3-444d-8ef4-007dc9f44551).md"
    readme.write_text("Product Version : vX.10.0.314.4.0\n", encoding="utf-8")
    for name in (
        "Software_Release_Notes_vX.10.0.314.4.0.docx",
        "DOD_vX.10.0.314.4.0.xlsx",
        "Impact Analysis Document_vX.10.0.324.4.0.xlsx",
        "version_rollback.sql",
    ):
        (source / name).write_bytes(b"")
    before = _file_bytes(source)

    results = create_exact_release_copy(source, "RFR-9999", "vX.10.0.314.4.0", "minor")

    after = _file_bytes(source)
    assert all(after[name] == data for name, data in before.items())
    sql_result = next(item for item in results if item.source == "version.sql")
    assert sql_result.exact_bytes is True
    assert sql_result.source_unchanged is True
    assert sql_result.version_present is True
    assert sql_result.release_type_present is True
    output = source / "output" / "RFR-9999"
    assert (output / "RFR-9999.md").is_file()
    assert (output / "version.sql").is_file()
    assert (output / "version_rollback.sql").is_file()
    assert (output / "DOD_vX.10.0.314.4.0.xlsx").is_file()
    assert (output / "Software_Release_Notes_vX.10.0.314.4.0.docx").is_file()
    assert list(output.glob("*RFR-*")) == [output / "RFR-9999.md"]


def test_a_different_release_updates_only_the_copy(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "version.sql").write_text(
        "Insert into VERSION (VERSION_NAME, VERSION_TYPE, INSTALLATION_DATE) "
        "Values (''vX.10.0.314.4.0'', 'MINOR', SYSDATE);\n",
        encoding="utf-8",
    )
    (source / "version_rollback.sql").write_text(
        "delete from version where VERSION_NAME = 'vX.10.0.314.4.0';\n",
        encoding="utf-8",
    )
    notes = source / "Software_Release_Notes_vX.10.0.314.4.0.docx"
    document = Document()
    document.add_paragraph("MobiquityPay_vX.10.0.314.4.0")
    document.save(notes)
    for name in (
        "DOD_vX.10.0.314.4.0.xlsx",
        "Impact Analysis Document_vX.10.0.324.4.0.xlsx",
        "readme.vX10.0.314.4.0 (3fad046b-75d3-444d-8ef4-007dc9f44551).md",
    ):
        (source / name).write_bytes(b"")
    before = _file_bytes(source)

    create_exact_release_copy(source, "RFR-10001", "vX.10.0.400.0.0", "patch")

    after = _file_bytes(source)
    assert all(after[name] == data for name, data in before.items())
    output = source / "output" / "RFR-10001"
    copied_sql = output / "version.sql"
    rollback = output / "version_rollback.sql"
    assert "vX.10.0.400.0.0" in copied_sql.read_text(encoding="utf-8")
    assert "'PATCH'" in copied_sql.read_text(encoding="utf-8")
    assert "vX.10.0.400.0.0" in rollback.read_text(encoding="utf-8")
    assert "RFR-10001" not in copied_sql.name
    assert "RFR-10001" not in rollback.name
    copied_notes = output / "Software_Release_Notes_vX.10.0.400.0.0.docx"
    assert copied_notes.is_file()
    assert "vX.10.0.400.0.0" in Document(copied_notes).paragraphs[0].text
    assert (output / "DOD_vX.10.0.400.0.0.xlsx").is_file()
    assert (output / "Impact Analysis Document_vX.10.0.400.0.0.xlsx").is_file()
    assert (output / "readme.vX.10.0.400.0.0 (3fad046b-75d3-444d-8ef4-007dc9f44551).md").is_file()
    assert list(output.glob("*RFR-10001*")) == [output / "RFR-10001.md"]


def test_release_history_adds_a_row_and_reuses_readme(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "version.sql").write_text(
        "Insert into VERSION (VERSION_NAME, VERSION_TYPE, INSTALLATION_DATE) "
        "Values (''vX.10.0.314.4.0'', 'MINOR', SYSDATE);\n",
        encoding="utf-8",
    )
    (source / "release-readme.md").write_text(
        "\n".join(
            [
                "RFR no: RFR-1",
                "Version no: vX.10.0.314.4.0",
                "Released by: Kept Person",
                "Approved by: Kept Approver",
                "date: 29-04-2026",
                "Project Name: Etisalat Consumer",
                "Client name: Etisalat",
                "Client location: Afghanistan",
                "",
            ]
        ),
        encoding="utf-8",
    )
    document = Document()
    document.add_paragraph("MobiquityPay_vX.10.0.314.4.0 released on 29-04-2026")
    table = document.add_table(rows=3, cols=3)
    for cell, text in zip(table.rows[0].cells, ("Release version", "Release Date", "Description of the release")):
        cell.text = text
    for cell, text in zip(
        table.rows[1].cells,
        ("MobiquityPay_vX.10.0.314.4.0", "29-04-2026", "Mobiquity_vX.10.0.314.4.0"),
    ):
        cell.text = text
    for cell, text in zip(
        table.rows[2].cells,
        ("VX.10.0.314.3.0(Abandoned)", "13-02-2026", "Mobiquity_vX.10.0.314.3.0"),
    ):
        cell.text = text
    document.save(source / "Software_Release_Notes_vX.10.0.314.4.0.docx")

    create_exact_release_copy(source, "RFR-9999", "vX.10.0.314.4.1", "minor", "24-11-2026")

    output = source / "output" / "RFR-9999"
    opened = Document(output / "Software_Release_Notes_vX.10.0.314.4.1.docx")
    history = opened.tables[0]
    assert "vX.10.0.314.4.1" in history.rows[1].cells[0].text
    assert history.rows[1].cells[1].text == "24-11-2026"
    assert "vX.10.0.314.4.1" in history.rows[1].cells[2].text
    assert "vX.10.0.314.4.0" in history.rows[2].cells[0].text
    assert history.rows[2].cells[1].text == "29-04-2026"
    assert "VX.10.0.314.3.0" in history.rows[3].cells[0].text
    paragraph = opened.paragraphs[0].text
    assert "vX.10.0.314.4.1" in paragraph
    assert "24-11-2026" in paragraph
    readme = (output / "release-readme.md").read_text(encoding="utf-8")
    assert "RFR no: RFR-9999" in readme
    assert "Version no: vX.10.0.314.4.1" in readme
    assert "Released by: Kept Person" in readme
    assert "date: 24-11-2026" in readme
    assert "Client name: Etisalat" in readme
    assert "Released by: Kept Person" in (source / "release-readme.md").read_text(encoding="utf-8")


def _file_bytes(path: Path) -> dict[str, bytes]:
    return {item.name: item.read_bytes() for item in path.iterdir() if item.is_file()}
