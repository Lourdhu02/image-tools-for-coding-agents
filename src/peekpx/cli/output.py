from __future__ import annotations

import json
from typing import Any, TextIO

from peekpx.core.errors import CommandWarning


def render_json(document: dict[str, Any]) -> str:
    return json.dumps(document, indent=2, ensure_ascii=True) + "\n"


def write_json(document: dict[str, Any], stream: TextIO) -> None:
    stream.write(render_json(document))
    stream.flush()


def write_notice(message: str, stream: TextIO) -> None:
    stream.write(f"peekpx: {message}\n")
    stream.flush()


def write_warnings(warnings: list[CommandWarning], stream: TextIO) -> None:
    for warning in warnings:
        write_notice(f"warning: {warning.code.value}: {warning.message}", stream)
