from __future__ import annotations

import re

from rfr_release.models import LabeledField, LocatedValue
from rfr_release.patterns import JIRA_KEY_RE, LABELED_FIELD_RE, RELEASE_DATE_RE, RELEASE_VERSION_RE, is_jira_key
from rfr_release.redact import redact_text


class HitCollector:
    """Counts repeated release tokens and keeps a short location sample."""

    def __init__(self, location_limit: int = 12, list_limit: int = 40) -> None:
        self.location_limit = location_limit
        self.list_limit = list_limit
        self._versions: dict[str, LocatedValue] = {}
        self._dates: dict[str, LocatedValue] = {}
        self._jira: dict[str, LocatedValue] = {}
        self.omitted_versions = 0
        self.omitted_dates = 0
        self.omitted_jira = 0
        self.labeled_fields: list[LabeledField] = []
        self._labeled_seen: set[tuple[str, str, str]] = set()

    def add_text(self, location: str, text: str) -> None:
        if not text:
            return
        safe_location = redact_text(location, limit=160)
        for value in _matches(RELEASE_VERSION_RE, text):
            self.omitted_versions += self._add(self._versions, value, safe_location)
        for value in _matches(RELEASE_DATE_RE, text):
            self.omitted_dates += self._add(self._dates, value, safe_location)
        for value in _matches(JIRA_KEY_RE, text):
            if is_jira_key(value):
                self.omitted_jira += self._add(self._jira, value, safe_location)
        for match in LABELED_FIELD_RE.finditer(text):
            label = redact_text(match.group(1), limit=80)
            value = redact_text(match.group(2), limit=120)
            key = (label.casefold(), value.casefold(), safe_location)
            if key in self._labeled_seen or len(self.labeled_fields) >= self.list_limit:
                continue
            self._labeled_seen.add(key)
            self.labeled_fields.append(LabeledField(label=label, value=value, location=safe_location))

    def versions(self) -> list[LocatedValue]:
        return _ordered(self._versions, self.list_limit)

    def dates(self) -> list[LocatedValue]:
        return _ordered(self._dates, self.list_limit)

    def jira_keys(self) -> list[LocatedValue]:
        return _ordered(self._jira, self.list_limit)

    def _add(self, store: dict[str, LocatedValue], value: str, location: str) -> int:
        key = value.casefold()
        current = store.get(key)
        if current is None:
            if len(store) >= self.list_limit:
                return 1
            current = LocatedValue(value=value)
            store[key] = current
        current.count += 1
        if len(current.locations) < self.location_limit and location not in current.locations:
            current.locations.append(location)
        return 0


def _matches(pattern: re.Pattern[str], text: str) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for match in pattern.finditer(text):
        value = match.group(0).strip()
        key = value.casefold()
        if key in seen:
            continue
        seen.add(key)
        found.append(value)
    return found


def _ordered(store: dict[str, LocatedValue], limit: int) -> list[LocatedValue]:
    return list(store.values())[:limit]
