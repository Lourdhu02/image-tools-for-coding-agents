from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ErrorCode(Enum):
    USAGE_ERROR = ("usage_error", 2)
    INVALID_REGION = ("invalid_region", 2)
    REGION_OUT_OF_BOUNDS = ("region_out_of_bounds", 2)
    FILE_NOT_FOUND = ("file_not_found", 3)
    UNSUPPORTED_FORMAT = ("unsupported_format", 3)
    DECODE_FAILED = ("decode_failed", 3)
    SIZE_MISMATCH = ("size_mismatch", 3)
    PIXEL_LIMIT_EXCEEDED = ("pixel_limit_exceeded", 4)
    MEMORY_LIMIT_EXCEEDED = ("memory_limit_exceeded", 4)
    FORMAT_DIMENSION_LIMIT = ("format_dimension_limit", 4)
    TOO_MANY_OUTPUTS = ("too_many_outputs", 4)
    OUTPUT_EXISTS = ("output_exists", 5)
    OUTPUT_NOT_WRITABLE = ("output_not_writable", 5)
    PATH_ESCAPE = ("path_escape", 5)
    INTERNAL_ERROR = ("internal_error", 70)

    @property
    def code(self) -> str:
        return self.value[0]

    @property
    def exit_code(self) -> int:
        return self.value[1]


class WarningCode(Enum):
    EXCEEDS_FIT = "exceeds_fit"
    METADATA_UNTRUSTED = "metadata_untrusted"
    REGIONS_TRUNCATED = "regions_truncated"
    FIRST_FRAME_ONLY = "first_frame_only"
    ALPHA_DROPPED = "alpha_dropped"
    CHECK_FAILED = "check_failed"


EXIT_SUCCESS = 0
EXIT_DIFFERENCES_FOUND = 1


class PeekpxError(Exception):
    def __init__(
        self, error_code: ErrorCode, message: str, details: dict[str, Any] | None = None
    ) -> None:
        super().__init__(message)
        self.error_code = error_code
        self.message = message
        self.details = details

    def to_json(self) -> dict[str, Any]:
        payload: dict[str, Any] = {"code": self.error_code.code, "message": self.message}
        if self.details is not None:
            payload["details"] = self.details
        return payload


@dataclass(frozen=True)
class CommandWarning:
    code: WarningCode
    message: str

    def to_json(self) -> dict[str, str]:
        return {"code": self.code.value, "message": self.message}


@dataclass
class CommandOutcome:
    result: dict[str, Any]
    warnings: list[CommandWarning] = field(default_factory=list)
    exit_code: int = EXIT_SUCCESS
