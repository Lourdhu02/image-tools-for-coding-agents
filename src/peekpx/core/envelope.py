from __future__ import annotations

from typing import Any

from peekpx import SCHEMA_VERSION, __version__
from peekpx.core.errors import CommandWarning, PeekpxError


def success_envelope(
    command: str, result: dict[str, Any], warnings: list[CommandWarning]
) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "tool_version": __version__,
        "command": command,
        "ok": True,
        "result": result,
        "warnings": [warning.to_json() for warning in warnings],
    }


def error_envelope(
    command: str | None, error: PeekpxError, warnings: list[CommandWarning] | None = None
) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "tool_version": __version__,
        "command": command,
        "ok": False,
        "error": error.to_json(),
        "warnings": [warning.to_json() for warning in warnings or []],
    }
