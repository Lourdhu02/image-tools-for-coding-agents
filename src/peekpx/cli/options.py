from __future__ import annotations

import argparse
from collections.abc import Callable
from dataclasses import dataclass
from typing import NoReturn

from peekpx import __version__
from peekpx.commands import inspect
from peekpx.core.errors import CommandOutcome, ErrorCode, PeekpxError
from peekpx.core.loading import DEFAULT_MAX_PIXELS
from peekpx.tiling.fit_profiles import PROFILE_NAMES


class JsonArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        raise PeekpxError(ErrorCode.USAGE_ERROR, f"{self.prog}: {message}")


@dataclass(frozen=True)
class CommandSpec:
    name: str
    summary: str
    example: str
    configure: Callable[[argparse.ArgumentParser], None]
    execute: Callable[[argparse.Namespace], CommandOutcome]


def add_shared_options(parser: argparse.ArgumentParser, *, force: bool = True) -> None:
    shared = parser.add_argument_group("shared options")
    if force:
        shared.add_argument(
            "--force", action="store_true", help="allow overwriting existing output files"
        )
    shared.add_argument(
        "--max-pixels",
        type=int,
        default=DEFAULT_MAX_PIXELS,
        metavar="N",
        help=f"largest pixel count per frame (default {DEFAULT_MAX_PIXELS:,})",
    )
    shared.add_argument(
        "--no-orient",
        action="store_true",
        help="use stored pixels and ignore EXIF orientation",
    )


def add_fit_option(parser: argparse.ArgumentParser, default: str | None, text: str) -> None:
    parser.add_argument(
        "--fit", choices=PROFILE_NAMES, default=default, metavar="PROFILE", help=text
    )


def configure_inspect(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("image", help="image file")
    add_fit_option(parser, None, "report only this fit profile (default: all)")
    parser.add_argument(
        "--metadata",
        choices=inspect.METADATA_LEVELS,
        default="summary",
        help="metadata detail (default summary)",
    )
    add_shared_options(parser, force=False)


def execute_inspect(arguments: argparse.Namespace) -> CommandOutcome:
    return inspect.run(
        inspect.InspectOptions(
            image=arguments.image,
            fit=arguments.fit,
            metadata=arguments.metadata,
            max_pixels=arguments.max_pixels,
            orient=not arguments.no_orient,
        )
    )


COMMAND_SPECS: tuple[CommandSpec, ...] = (
    CommandSpec(
        "inspect",
        "report size, format, metadata and what each fit profile does to the image",
        "peekpx inspect screenshot.png",
        configure_inspect,
        execute_inspect,
    ),
)
COMMANDS = {spec.name: spec for spec in COMMAND_SPECS}


def build_parser() -> JsonArgumentParser:
    parser = JsonArgumentParser(
        prog="peekpx",
        description=(
            "Inspect, crop, tile, grid and compare images at native resolution. "
            "Every command prints one JSON document to standard output."
        ),
    )
    parser.add_argument("--version", action="version", version=f"peekpx {__version__}")
    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND")
    for spec in COMMAND_SPECS:
        subparser = subparsers.add_parser(
            spec.name,
            help=spec.summary,
            description=spec.summary,
            epilog=f"example: {spec.example}",
        )
        spec.configure(subparser)
    return parser
