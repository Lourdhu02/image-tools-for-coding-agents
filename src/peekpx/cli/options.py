from __future__ import annotations

import argparse
from collections.abc import Callable
from dataclasses import dataclass
from typing import NoReturn

from peekpx import __version__
from peekpx.commands import inspect, zoom
from peekpx.core.errors import CommandOutcome, ErrorCode, PeekpxError
from peekpx.core.loading import DEFAULT_MAX_PIXELS
from peekpx.core.regions import parse_region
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


def configure_zoom(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("image", help="image file")
    parser.add_argument(
        "--region",
        type=parse_region,
        required=True,
        metavar="X,Y,W,H",
        help="region in source pixels",
    )
    parser.add_argument("--out", required=True, metavar="PATH", help="output file, .png or .webp")
    parser.add_argument(
        "--scale", type=int, default=1, metavar="N", help="nearest-neighbour enlargement, 1 to 8"
    )
    parser.add_argument(
        "--clip", action="store_true", help="clip a region past the edge instead of failing"
    )
    add_fit_option(parser, None, "add a fit check for this profile")
    parser.add_argument(
        "--grid",
        type=int,
        default=None,
        metavar="STEP",
        help="draw a grid every STEP source pixels, labelled in source coordinates",
    )
    add_shared_options(parser)


def execute_zoom(arguments: argparse.Namespace) -> CommandOutcome:
    return zoom.run(
        zoom.ZoomOptions(
            image=arguments.image,
            region=arguments.region,
            out=arguments.out,
            scale=arguments.scale,
            clip=arguments.clip,
            fit=arguments.fit,
            grid=arguments.grid,
            force=arguments.force,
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
    CommandSpec(
        "zoom",
        "crop a region at native resolution, optionally enlarged",
        "peekpx zoom screenshot.png --region 1200,340,200,80 --scale 2 --out crop.png",
        configure_zoom,
        execute_zoom,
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
