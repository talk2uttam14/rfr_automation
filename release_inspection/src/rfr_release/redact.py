from __future__ import annotations

import re

_SECRET_RE = re.compile(r"(?i)\b(password|passwd|pwd|username|user\s*name)\b\s*[-:=]\s*\S+")
_URL_RE = re.compile(r"https?://\S+")
_EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)


def redact_text(value: str, limit: int = 180) -> str:
    """Shorten text and remove secrets before it is written to a report."""
    cleaned = _SECRET_RE.sub(lambda match: f"{match.group(1)}: [omitted]", value or "")
    cleaned = _URL_RE.sub("[link]", cleaned)
    cleaned = _EMAIL_RE.sub("[email]", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) <= limit:
        return cleaned
    return f"{cleaned[: limit - 1]}…"
