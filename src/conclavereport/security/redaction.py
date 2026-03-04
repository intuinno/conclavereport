from __future__ import annotations


def redact_secret(value: str | None) -> str:
    if not value:
        return "<missing>"
    if len(value) <= 8:
        return "<redacted>"
    return f"{value[:3]}...{value[-3:]}"
