"""Release identity, filename rules, and version-token checks."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

RELEASE_TYPES = {"minor", "major", "patch", "rcc", "abandoned", "abandone"}
MANDATORY = (
    "rfr_no",
    "version_no",
    "released_by",
    "approved_by",
    "release_date",
    "project_name",
    "customer_name",
    "customer_location",
    "release_type",
    "purpose_of_delivery",
    "jira_tickets",
    "release_builds",
    "previous_version",
)
_VERSION_IN_NAME = re.compile(r"vX\.?\d+(?:\.\d+){2,}", re.IGNORECASE)


class ConfigError(ValueError):
    """The release JSON or template catalog cannot be used."""


@dataclass
class JiraTicket:
    ticket_id: str
    description: str


@dataclass
class ApiChange:
    name: str
    description: str


@dataclass
class ReleaseFeature:
    module: str
    feature: str
    submodule: str


@dataclass
class FeatureChangeSet:
    apis: list[ApiChange] = field(default_factory=list)
    features: list[ReleaseFeature] = field(default_factory=list)
    configured: bool = False


@dataclass
class MobileApplication:
    application: str
    file: str


@dataclass
class ReleaseData:
    rfr_no: str
    version_no: str
    released_by: str
    approved_by: str
    release_date: str
    project_name: str
    customer_name: str
    customer_location: str
    release_type: str
    purpose_of_delivery: str
    jira_tickets: list[JiraTicket]
    release_builds: list[str]
    previous_version: str
    approve_sql_version_replacement: bool = False
    filename_overrides: dict[str, str] = field(default_factory=dict)
    new_features: FeatureChangeSet = field(default_factory=FeatureChangeSet)
    modified_features: FeatureChangeSet = field(default_factory=FeatureChangeSet)
    mobile_applications: list[MobileApplication] = field(default_factory=list)
    mobile_applications_configured: bool = False

    @property
    def jira_text(self) -> str:
        parts = []
        for ticket in self.jira_tickets:
            if ticket.description:
                parts.append(f"{ticket.ticket_id}: {ticket.description}")
            else:
                parts.append(ticket.ticket_id)
        return "; ".join(parts)


@dataclass
class TemplateFile:
    path: str
    role: str
    output_base: str = ""


ROLE_GLOBS = {
    "oam": "*OAM*.docx",
    "dod": "*DOD*.xlsx",
    "fsd": "FSD.docx",
    "impact": "Impact Analysis*.xlsx",
    "installation_manuals": "Installation*Manual*",
    "readme": "readme*",
    "rtm": "*RTM*.xlsx",
    "release_notes": "*Release_Notes*.docx",
    "instructions": "Special*Instruction*.txt",
    "version_sql": "version.sql",
    "rollback_sql": "version_rollback.sql",
    "supplied_report": "*.zip",
}


def load_release_data(path: Path) -> ReleaseData:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ConfigError(f"Release JSON was not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Release JSON is invalid: {exc}") from exc
    if not isinstance(payload, dict):
        raise ConfigError("Release JSON must be an object.")
    missing = [name for name in MANDATORY if name not in payload]
    if missing:
        raise ConfigError("Missing mandatory fields: " + ", ".join(missing))
    blanks = [
        name
        for name in MANDATORY
        if name not in {"jira_tickets", "release_builds"} and str(payload[name]).strip() == ""
    ]
    if blanks:
        raise ConfigError("Blank mandatory fields: " + ", ".join(blanks))
    date_text = str(payload["release_date"]).strip()
    if not re.fullmatch(r"\d{2}-\d{2}-\d{4}", date_text):
        raise ConfigError("release_date must use dd-mm-yyyy, for example 24-11-2026.")
    release_type = str(payload["release_type"]).strip().casefold()
    if release_type not in RELEASE_TYPES:
        raise ConfigError("release_type must be minor, major, patch, rcc, or abandoned.")
    if release_type == "abandone":
        release_type = "abandoned"
    rfr_no = str(payload["rfr_no"]).strip()
    if not re.fullmatch(r"RFR-\d+", rfr_no):
        raise ConfigError("rfr_no must look like RFR-9999.")
    tickets = _tickets(payload["jira_tickets"])
    builds = payload["release_builds"]
    if not isinstance(builds, list) or not all(isinstance(item, str) for item in builds):
        raise ConfigError("release_builds must be an array of strings.")
    overrides = payload.get("filename_overrides") or {}
    if not isinstance(overrides, dict):
        raise ConfigError("filename_overrides must be an object.")
    return ReleaseData(
        rfr_no=rfr_no,
        version_no=str(payload["version_no"]).strip(),
        released_by=str(payload["released_by"]).strip(),
        approved_by=str(payload["approved_by"]).strip(),
        release_date=date_text,
        project_name=str(payload["project_name"]).strip(),
        customer_name=str(payload["customer_name"]).strip(),
        customer_location=str(payload["customer_location"]).strip(),
        release_type=release_type,
        purpose_of_delivery=str(payload["purpose_of_delivery"]).strip(),
        jira_tickets=tickets,
        release_builds=[item.strip() for item in builds if item.strip()],
        previous_version=str(payload["previous_version"]).strip(),
        approve_sql_version_replacement=bool(payload.get("approve_sql_version_replacement", False)),
        filename_overrides={str(key): str(value) for key, value in overrides.items()},
        new_features=_change_set(payload.get("changes_in_this_release", {}), "new_features"),
        modified_features=_change_set(payload.get("changes_in_this_release", {}), "modified_features"),
        mobile_applications=_mobile_applications(payload.get("mobile_applications", [])),
        mobile_applications_configured="mobile_applications" in payload,
    )


def load_catalog(path: Path) -> list[TemplateFile]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ConfigError(f"Template catalog was not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Template catalog is invalid: {exc}") from exc
    files = payload.get("files") if isinstance(payload, dict) else None
    if not isinstance(files, list) or not files:
        raise ConfigError("Template catalog must contain a files array.")
    catalog = []
    for item in files:
        if not isinstance(item, dict) or "path" not in item or "role" not in item:
            raise ConfigError("Each catalog entry needs path and role.")
        catalog.append(
            TemplateFile(
                path=str(item["path"]),
                role=str(item["role"]),
                output_base=str(item.get("output_base", "")),
            )
        )
    return catalog


def _change_set(changes: object, key: str) -> FeatureChangeSet:
    if changes in (None, ""):
        return FeatureChangeSet()
    if not isinstance(changes, dict):
        raise ConfigError("changes_in_this_release must be an object.")
    block = changes.get(key, {})
    if block in (None, ""):
        return FeatureChangeSet()
    if not isinstance(block, dict):
        raise ConfigError(f"changes_in_this_release.{key} must be an object.")
    return FeatureChangeSet(apis=_api_changes(block.get("apis", [])), features=_features(block.get("features", [])),
                            configured=key in changes)


def _api_changes(value: object) -> list[ApiChange]:
    if value in (None, ""):
        return []
    if not isinstance(value, list):
        raise ConfigError("API changes must be an array.")
    changes: list[ApiChange] = []
    for item in value:
        if isinstance(item, str) and item.strip():
            changes.append(ApiChange(item.strip(), ""))
            continue
        if isinstance(item, dict) and str(item.get("name", "")).strip():
            changes.append(ApiChange(str(item["name"]).strip(), str(item.get("description", "")).strip()))
            continue
        raise ConfigError("Each API change needs a name.")
    return changes


def _features(value: object) -> list[ReleaseFeature]:
    if value in (None, ""):
        return []
    if not isinstance(value, list):
        raise ConfigError("Features must be an array.")
    features: list[ReleaseFeature] = []
    for item in value:
        if not isinstance(item, dict):
            raise ConfigError("Each feature needs module, feature, and submodule.")
        module = str(item.get("module", "")).strip()
        feature = str(item.get("feature", "")).strip()
        submodule = str(item.get("submodule", "")).strip()
        if not module or not feature:
            raise ConfigError("Each feature needs a module and a feature.")
        features.append(ReleaseFeature(module, feature, submodule))
    return features


def _mobile_applications(value: object) -> list[MobileApplication]:
    if value in (None, ""):
        return []
    if not isinstance(value, list):
        raise ConfigError("mobile_applications must be an array.")
    apps: list[MobileApplication] = []
    for item in value:
        if not isinstance(item, dict):
            raise ConfigError("Each mobile application needs an application name and a file.")
        application = str(item.get("application", "")).strip()
        file_name = str(item.get("file", "")).strip()
        if not application or not file_name:
            raise ConfigError("Each mobile application needs an application name and a file.")
        apps.append(MobileApplication(application, file_name))
    return apps


def _tickets(value: object) -> list[JiraTicket]:
    if not isinstance(value, list):
        raise ConfigError("jira_tickets must be an array.")
    tickets: list[JiraTicket] = []
    for item in value:
        if isinstance(item, str):
            if item.strip():
                tickets.append(JiraTicket(item.strip(), ""))
            continue
        if isinstance(item, dict) and str(item.get("id", "")).strip():
            tickets.append(JiraTicket(str(item["id"]).strip(), str(item.get("description", "")).strip()))
            continue
        raise ConfigError("Each Jira ticket needs an id.")
    return tickets


def version_forms(old: str, new: str) -> list[tuple[str, str]]:
    """Exact forms of the active version. Historical versions are not derived."""
    forms: list[tuple[str, str]] = []

    def add(left: str, right: str) -> None:
        if left and right and (left, right) not in forms:
            forms.append((left, right))

    add(old, new)
    if old.startswith("v") and new.startswith("v") and len(old) > 1 and len(new) > 1:
        add(old[1:], new[1:])
    old_core, new_core = normalize_version_key(old), normalize_version_key(new)
    if old_core[:1].isdigit() and new_core[:1].isdigit():
        add("vX." + old_core, "vX." + new_core)
        add("X." + old_core, "X." + new_core)
    forms.sort(key=lambda item: len(item[0]), reverse=True)
    return forms


def oam_version_forms(old: str, new: str) -> list[tuple[str, str]]:
    """OAM spells the same release as v10… while the release record uses vX…."""
    forms = version_forms(old, new)
    if old[:2].lower() == "vx" and new[:2].lower() == "vx":
        numeric = old[3:] if old[2:3] == "." else old[2:]
        forms.append(("v" + numeric, new))
    return forms


def normalize_version_key(token: str) -> str:
    text = token.strip()
    if text[:2].lower() == "vx":
        text = text[2:]
    elif text[:1].lower() == "v":
        text = text[1:]
    return text.lstrip(".")


def output_filename(
    source_name: str,
    release: ReleaseData,
    output_base: str = "",
    role: str = "",
) -> tuple[str, str]:
    """Name a copy as Name_<release version>.extension."""
    override = release.filename_overrides.get(source_name, "").strip()
    if override:
        return override, "Filename taken from filename_overrides."
    if role in {"version_sql", "rollback_sql"} or source_name in {"version.sql", "version_rollback.sql"}:
        return source_name, "SQL filenames stay version.sql and version_rollback.sql."
    suffix = Path(source_name).suffix
    base = _output_base(source_name, output_base, role)
    version = release.version_no.replace("/", "-")
    return f"{base}_{version}{suffix}", "Named as Name_release-version.extension."


def _output_base(source_name: str, output_base: str, role: str) -> str:
    lowered = source_name.casefold()
    if role in {"installation_manual", "installation_manuals"} or "installation" in lowered or "vm_based" in lowered:
        if "k8s" in lowered:
            return "Installation_Manual_K8s"
        if "vm" in lowered:
            return "Installation_Manual_VM"
        return "Installation_Manual"
    if output_base.strip():
        return output_base.strip()
    stem = _VERSION_IN_NAME.sub("", Path(source_name).stem)
    stem = re.sub(r"[^A-Za-z0-9]+", "_", stem).strip("_")
    return stem or "document"


def resolve_catalog(reference: Path, catalog: list[TemplateFile], release: ReleaseData) -> list[TemplateFile]:
    """Find each role inside the reference directory, including a previous release folder."""
    resolved: list[TemplateFile] = []
    for item in catalog:
        found = _find_reference(reference, item, release)
        resolved.append(
            TemplateFile(
                str(found.relative_to(reference)) if found else item.path,
                item.role,
                item.output_base,
            )
        )
    return resolved


def _find_reference(reference: Path, item: TemplateFile, release: ReleaseData) -> Path | None:
    exact = reference / item.path
    if exact.exists():
        return exact
    pattern = ROLE_GLOBS.get(item.role)
    if pattern is None:
        return None
    matches = [path for path in reference.glob(pattern) if path.name != "output" and "output" not in path.parts]
    if not matches:
        matches = [path for path in reference.iterdir() if path.name != "output" and _glob_match(path.name, pattern)]
    if item.role == "installation_manuals" and not matches:
        matches = [
            path
            for path in reference.glob("*.docx")
            if "installation" in path.name.casefold() or "vm_based" in path.name.casefold()
        ]
    if not matches:
        return None
    return _preferred_match(matches, release)


def _preferred_match(matches: list[Path], release: ReleaseData) -> Path:
    def rank(path: Path) -> tuple[int, str]:
        name = path.name
        if release.previous_version and release.previous_version in name:
            return (0, name)
        if release.version_no and release.version_no in name:
            return (1, name)
        return (2, name)

    return sorted(matches, key=lambda path: (path.suffix.lower() not in {".docx", ".xlsx", ".md", ".txt"},) + rank(path))[0]


def _glob_match(name: str, pattern: str) -> bool:
    from fnmatch import fnmatch
    return fnmatch(name.casefold(), pattern.casefold())


def output_directory(output_root: Path, release: ReleaseData) -> Path:
    safe_version = release.version_no.replace("/", "-")
    return output_root / f"{release.rfr_no}_{safe_version}"
