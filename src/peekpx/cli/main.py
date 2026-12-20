from __future__ import annotations

import sys
from typing import NoReturn, TextIO

from peekpx.cli.options import COMMANDS, build_parser
from peekpx.cli.output import write_json, write_notice, write_warnings
from peekpx.core.envelope import error_envelope, success_envelope
from peekpx.core.errors import ErrorCode, PeekpxError


def guess_command(arguments: list[str]) -> str | None:
    for argument in arguments:
        if not argument.startswith("-"):
            return argument if argument in COMMANDS else None
    return None


def main(
    arguments: list[str] | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    argv = sys.argv[1:] if arguments is None else arguments
    out = sys.stdout if stdout is None else stdout
    err = sys.stderr if stderr is None else stderr
    command = guess_command(argv)
    try:
        parsed = build_parser().parse_args(argv)
        if parsed.command is None:
            raise PeekpxError(
                ErrorCode.USAGE_ERROR,
                "no command given; run peekpx --help to list the commands",
            )
        command = parsed.command
        outcome = COMMANDS[parsed.command].execute(parsed)
    except PeekpxError as error:
        write_json(error_envelope(command, error), out)
        write_notice(f"error: {error.error_code.code}: {error.message}", err)
        return error.error_code.exit_code
    except Exception as error:
        failure = PeekpxError(
            ErrorCode.INTERNAL_ERROR,
            f"internal error ({type(error).__name__}: {error}); please report it at "
            "https://github.com/Lourdhu02/image-tools-for-coding-agents/issues",
        )
        write_json(error_envelope(command, failure), out)
        write_notice(f"error: {failure.message}", err)
        return ErrorCode.INTERNAL_ERROR.exit_code
    write_json(success_envelope(command, outcome.result, outcome.warnings), out)
    write_warnings(outcome.warnings, err)
    return outcome.exit_code


def run() -> NoReturn:
    sys.exit(main())
