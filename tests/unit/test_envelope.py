from peekpx import SCHEMA_VERSION, __version__
from peekpx.core.envelope import error_envelope, success_envelope
from peekpx.core.errors import CommandWarning, ErrorCode, PeekpxError, WarningCode


def test_success_envelope_has_fields_in_contract_order() -> None:
    warning = CommandWarning(WarningCode.EXCEEDS_FIT, "too large")
    envelope = success_envelope("inspect", {"a": 1}, [warning])
    assert list(envelope) == [
        "schema_version",
        "tool_version",
        "command",
        "ok",
        "result",
        "warnings",
    ]
    assert envelope["schema_version"] == SCHEMA_VERSION == "1"
    assert envelope["tool_version"] == __version__
    assert envelope["ok"] is True
    assert envelope["warnings"] == [{"code": "exceeds_fit", "message": "too large"}]


def test_error_envelope_carries_code_message_and_details() -> None:
    error = PeekpxError(ErrorCode.SIZE_MISMATCH, "sizes differ", {"before": {"width": 1}})
    envelope = error_envelope("diff", error)
    assert envelope["ok"] is False
    assert "result" not in envelope
    assert envelope["error"] == {
        "code": "size_mismatch",
        "message": "sizes differ",
        "details": {"before": {"width": 1}},
    }
    assert envelope["warnings"] == []


def test_error_without_details_omits_the_field() -> None:
    envelope = error_envelope(None, PeekpxError(ErrorCode.USAGE_ERROR, "bad"))
    assert envelope["command"] is None
    assert envelope["error"] == {"code": "usage_error", "message": "bad"}


def test_every_error_code_maps_to_a_documented_exit_code() -> None:
    expected = {
        "usage_error": 2,
        "invalid_region": 2,
        "region_out_of_bounds": 2,
        "file_not_found": 3,
        "unsupported_format": 3,
        "decode_failed": 3,
        "size_mismatch": 3,
        "pixel_limit_exceeded": 4,
        "memory_limit_exceeded": 4,
        "format_dimension_limit": 4,
        "too_many_outputs": 4,
        "output_exists": 5,
        "output_not_writable": 5,
        "path_escape": 5,
        "internal_error": 70,
    }
    assert {code.code: code.exit_code for code in ErrorCode} == expected
