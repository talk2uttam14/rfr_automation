import json
from pathlib import Path

import reference_pack as pack


def test_resolve_release_config_prefers_stored_then_project(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(pack, "STORE", tmp_path)
    monkeypatch.setattr(pack, "RELEASE_JSON", tmp_path / "release_data.json")
    monkeypatch.setattr(pack, "DEFAULT_RELEASE_JSON", tmp_path / "config.json")
    (tmp_path / "config.json").write_text("{}", encoding="utf-8")
    assert pack.resolve_release_config_path() == tmp_path / "config.json"
    (tmp_path / "release_data.json").write_text("{}", encoding="utf-8")
    assert pack.resolve_release_config_path() == tmp_path / "release_data.json"


def test_effective_release_config_applies_manifest(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(pack, "STORE", tmp_path)
    monkeypatch.setattr(pack, "MANIFEST", tmp_path / "manifest.json")
    monkeypatch.setattr(pack, "EFFECTIVE_RELEASE_JSON", tmp_path / "effective.json")
    base = tmp_path / "base.json"
    base.write_text(json.dumps({"rfr_no": "RFR-1", "release_type": "patch", "project_name": "A"}), encoding="utf-8")
    (tmp_path / "manifest.json").write_text(
        json.dumps({"source_issue": "RFR-8139", "release_type": "minor", "project": "GMEC"}),
        encoding="utf-8",
    )
    effective = pack.effective_release_config(base)
    assert effective == tmp_path / "effective.json"
    payload = json.loads(effective.read_text(encoding="utf-8"))
    assert payload["rfr_no"] == "RFR-8139"
    assert payload["release_type"] == "minor"
    assert payload["project_name"] == "GMEC"


def test_infer_version_from_reference_filenames(tmp_path: Path, monkeypatch):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "InstallationManual_vX.9.0.315.7.0.docx").write_bytes(b"")
    monkeypatch.setattr(pack, "DOCS_DIR", docs)
    assert pack.infer_version_from_reference() == "vX.9.0.315.7.0"