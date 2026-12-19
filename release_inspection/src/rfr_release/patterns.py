from __future__ import annotations

import re

# Release tokens used by these documents. A bare four-part number is intentionally
# excluded so IPv4 addresses are not treated as versions.
RELEASE_VERSION_RE = re.compile(
    r"\bvX(?:\.\d+){2,}\b|\bv\d+(?:\.\d+){2,}\b|\b\d+(?:\.\d+){4,}\b",
    re.IGNORECASE,
)
RELEASE_DATE_RE = re.compile(
    r"\b\d{4}-\d{2}-\d{2}\b"
    r"|\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b"
    r"|\b\d{1,2}[ -](?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[ -]\d{4}\b"
    r"|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[ -]\d{1,2},?[ -]\d{4}\b",
    re.IGNORECASE,
)
# Technical tokens that match a ticket shape but are not Jira keys in these documents.
JIRA_PREFIX_DENY = {
    "APACHE",
    "AVX",
    "CODE",
    "CRYPTO",
    "CWE",
    "ES",
    "INTEGRATOR",
    "KAFKA",
    "NETWORK",
    "OCT",
    "OLTP",
    "ORA",
    "PLATFORM",
    "RIPEMD",
    "SB",
    "SHA",
    "STORAGE",
    "TC",
    "UTF",
}
JIRA_KEY_RE = re.compile(r"\b[A-Z][A-Z0-9]{1,9}-\d{3,}\b")
LABELED_FIELD_RE = re.compile(
    r"(?i)\b(product\s+name|product\s+version|application\s+version|current\s+version|"
    r"previous\s+version|release\s+version|date\s+of\s+release|release\s+date|"
    r"document\s+version|version)\b\s*[:\-]\s*([^\n|]{1,120})"
)

CHANGE_SECTION_KEYWORDS = (
    "change description",
    "change summary",
    "release note",
    "revision history",
    "version history",
    "document history",
    "change history",
    "what's new",
    "whats new",
    "enhancement",
    "defect",
    "bug fix",
    "known issue",
    "jira",
    "ticket",
    "change request",
)

HISTORY_HEADER_WORDS = {"version", "ver", "release", "date", "description", "remarks", "author", "changes", "details"}


def is_release_family(value: str) -> bool:
    """A product release token such as vX.10.0.314.4.0 or v10.0.314.4.0, not v1.2.3."""
    return re.match(r"(?i)^(?:vx?\.?\d+(?:\.\d+){4,}|\d+(?:\.\d+){4,})$", value.strip()) is not None


def is_jira_key(value: str) -> bool:
    prefix, _, number = value.partition("-")
    return bool(number) and prefix not in JIRA_PREFIX_DENY and len(number) >= 3


def unique_matches(pattern: re.Pattern[str], text: str) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for match in pattern.finditer(text or ""):
        value = match.group(0).strip()
        key = value.casefold()
        if key in seen:
            continue
        seen.add(key)
        found.append(value)
    return found


def is_history_header(cells: list[str]) -> bool:
    words: set[str] = set()
    for cell in cells:
        for token in re.findall(r"[a-z]+", cell.casefold()):
            if token in HISTORY_HEADER_WORDS:
                words.add(token)
    has_version = "version" in words or "ver" in words or "release" in words
    has_context = bool(words & {"date", "description", "remarks", "author", "changes", "details"})
    return has_version and has_context


def heading_matches_change_section(text: str) -> bool:
    folded = text.casefold()
    return any(keyword in folded for keyword in CHANGE_SECTION_KEYWORDS)
