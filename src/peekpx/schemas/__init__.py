from __future__ import annotations

import json
from importlib.resources import files
from typing import Any

COMMON_SCHEMA = "common.schema.json"


def schema_file_name(command: str) -> str:
    return f"{command}.schema.json"


def load_schema(file_name: str) -> dict[str, Any]:
    text = files(__name__).joinpath(file_name).read_text(encoding="utf-8")
    schema: dict[str, Any] = json.loads(text)
    return schema


def schema_file_names() -> list[str]:
    return sorted(
        entry.name for entry in files(__name__).iterdir() if entry.name.endswith(".schema.json")
    )
