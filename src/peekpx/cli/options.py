from __future__ import annotations

import argparse
from collections.abc import Callable
from dataclasses import dataclass
from typing import NoReturn

from peekpx import __version__
from peekpx.commands import (
    annotate,
    blur,
    contact_sheet,
    convert,
    diff,
    doctor,
    grid,
    inspect,
    tile,
    zoom,
)
from peekpx.core.errors import CommandOutcome, ErrorCode, PeekpxError
from peekpx.core.loading import DEFAULT_MAX_PIXELS
from peekpx.core.regions import parse_region
from peekpx.render.colours import AUTO
from peekpx.render.redact import METHODS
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


def configure_tile(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("image", help="image file")
    parser.add_argument(
        "--out-dir", required=True, metavar="DIR", help="directory for tiles, created if missing"
    )
    parser.add_argument(
        "--size",
        type=int,
        default=tile.DEFAULT_TILE_SIZE,
        metavar="N",
        help=f"tile width and height in source pixels (default {tile.DEFAULT_TILE_SIZE})",
    )
    add_fit_option(parser, None, "use the largest square tile that fits this profile")
    parser.add_argument(
        "--overlap",
        type=int,
        default=tile.DEFAULT_OVERLAP,
        metavar="N",
        help=f"pixels shared by neighbouring tiles (default {tile.DEFAULT_OVERLAP})",
    )
    parser.add_argument(
        "--format", choices=tuple(tile.TILE_FORMATS), default="png", help="tile file format"
    )
    parser.add_argument(
        "--max-tiles",
        type=int,
        default=tile.DEFAULT_MAX_TILES,
        metavar="N",
        help=f"refuse to write more tiles than this (default {tile.DEFAULT_MAX_TILES})",
    )
    add_shared_options(parser)


def execute_tile(arguments: argparse.Namespace) -> CommandOutcome:
    return tile.run(
        tile.TileOptions(
            image=arguments.image,
            out_dir=arguments.out_dir,
            size=arguments.size,
            fit=arguments.fit,
            overlap=arguments.overlap,
            format=arguments.format,
            max_tiles=arguments.max_tiles,
            force=arguments.force,
            max_pixels=arguments.max_pixels,
            orient=not arguments.no_orient,
        )
    )


def configure_grid(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("image", help="image file")
    parser.add_argument("--out", required=True, metavar="PATH", help="output file, .png or .webp")
    parser.add_argument(
        "--step", type=int, default=None, metavar="N", help="grid spacing in source pixels"
    )
    parser.add_argument(
        "--region",
        type=parse_region,
        default=None,
        metavar="X,Y,W,H",
        help="draw the grid on this crop, labelled in source coordinates",
    )
    parser.add_argument(
        "--labels", choices=grid.LABEL_STYLES, default="edges", help="label the lines or not"
    )
    parser.add_argument(
        "--colour", default=AUTO, help="auto, a colour name or #rrggbb (default auto)"
    )
    add_shared_options(parser)


def execute_grid(arguments: argparse.Namespace) -> CommandOutcome:
    return grid.run(
        grid.GridOptions(
            image=arguments.image,
            out=arguments.out,
            step=arguments.step,
            region=arguments.region,
            labels=arguments.labels,
            colour=arguments.colour,
            force=arguments.force,
            max_pixels=arguments.max_pixels,
            orient=not arguments.no_orient,
        )
    )


def configure_diff(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("before", help="the earlier image")
    parser.add_argument("after", help="the later image, same size")
    parser.add_argument(
        "--threshold",
        type=int,
        default=diff.DEFAULT_THRESHOLD,
        metavar="N",
        help=f"largest per-channel difference still unchanged, 0 to 255 "
        f"(default {diff.DEFAULT_THRESHOLD})",
    )
    parser.add_argument(
        "--cell",
        type=int,
        default=diff.DEFAULT_CELL,
        metavar="N",
        help=f"cell size in pixels for grouping changes (default {diff.DEFAULT_CELL})",
    )
    parser.add_argument(
        "--merge-gap",
        type=int,
        default=diff.DEFAULT_MERGE_GAP,
        metavar="N",
        help=f"join regions within N cells (default {diff.DEFAULT_MERGE_GAP})",
    )
    parser.add_argument(
        "--min-pixels",
        type=int,
        default=diff.DEFAULT_MIN_PIXELS,
        metavar="N",
        help=f"drop regions with fewer changed pixels (default {diff.DEFAULT_MIN_PIXELS})",
    )
    parser.add_argument(
        "--max-regions",
        type=int,
        default=diff.DEFAULT_MAX_REGIONS,
        metavar="N",
        help=f"keep the N largest regions (default {diff.DEFAULT_MAX_REGIONS})",
    )
    parser.add_argument(
        "--ignore",
        type=parse_region,
        action="append",
        default=[],
        metavar="X,Y,W,H",
        help="region to leave out of the comparison, repeatable",
    )
    parser.add_argument(
        "--out", default=None, metavar="PATH", help="write a diff image, .png or .webp"
    )
    parser.add_argument(
        "--exit-code", action="store_true", help="exit with 1 when any region is found"
    )
    add_shared_options(parser)


def execute_diff(arguments: argparse.Namespace) -> CommandOutcome:
    return diff.run(
        diff.DiffOptions(
            before=arguments.before,
            after=arguments.after,
            threshold=arguments.threshold,
            cell=arguments.cell,
            merge_gap=arguments.merge_gap,
            min_pixels=arguments.min_pixels,
            max_regions=arguments.max_regions,
            ignore=arguments.ignore,
            out=arguments.out,
            exit_code=arguments.exit_code,
            force=arguments.force,
            max_pixels=arguments.max_pixels,
            orient=not arguments.no_orient,
        )
    )


def configure_contact_sheet(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("images", nargs="+", metavar="IMAGE", help="two or more image files")
    parser.add_argument("--out", required=True, metavar="PATH", help="output file, .png or .webp")
    parser.add_argument(
        "--columns", type=int, default=None, metavar="N", help="columns (default: most square)"
    )
    parser.add_argument(
        "--cell",
        type=int,
        default=contact_sheet.DEFAULT_CELL,
        metavar="N",
        help=f"longest side of each cell in pixels (default {contact_sheet.DEFAULT_CELL})",
    )
    parser.add_argument(
        "--labels",
        choices=contact_sheet.LABEL_STYLES,
        default="index",
        help="label cells by index, by file name, or not at all",
    )
    add_fit_option(parser, None, "warn if this profile will resize the sheet")
    parser.add_argument(
        "--max-images",
        type=int,
        default=contact_sheet.DEFAULT_MAX_IMAGES,
        metavar="N",
        help=f"refuse more inputs than this (default {contact_sheet.DEFAULT_MAX_IMAGES})",
    )
    add_shared_options(parser)


def execute_contact_sheet(arguments: argparse.Namespace) -> CommandOutcome:
    return contact_sheet.run(
        contact_sheet.ContactSheetOptions(
            images=arguments.images,
            out=arguments.out,
            columns=arguments.columns,
            cell=arguments.cell,
            labels=arguments.labels,
            fit=arguments.fit,
            max_images=arguments.max_images,
            force=arguments.force,
            max_pixels=arguments.max_pixels,
            orient=not arguments.no_orient,
        )
    )


def configure_annotate(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("image", help="image file")
    parser.add_argument("--out", required=True, metavar="PATH", help="output file, .png or .webp")
    parser.add_argument(
        "--box",
        type=annotate.parse_box_mark,
        action="append",
        default=[],
        metavar="X,Y,W,H[:LABEL]",
        help="rectangle with an optional label, repeatable",
    )
    parser.add_argument(
        "--point",
        type=annotate.parse_point_mark,
        action="append",
        default=[],
        metavar="X,Y[:LABEL]",
        help="marker with an optional label, repeatable",
    )
    parser.add_argument(
        "--regions-from",
        default=None,
        metavar="FILE",
        help="draw the regions of a saved diff result, labelled by id",
    )
    parser.add_argument(
        "--colour", default=AUTO, help="auto, a colour name or #rrggbb (default auto)"
    )
    parser.add_argument(
        "--line-width",
        type=int,
        default=annotate.DEFAULT_LINE_WIDTH,
        metavar="N",
        help=f"line width in pixels (default {annotate.DEFAULT_LINE_WIDTH})",
    )
    add_shared_options(parser)


def execute_annotate(arguments: argparse.Namespace) -> CommandOutcome:
    return annotate.run(
        annotate.AnnotateOptions(
            image=arguments.image,
            out=arguments.out,
            boxes=arguments.box,
            points=arguments.point,
            regions_from=arguments.regions_from,
            colour=arguments.colour,
            line_width=arguments.line_width,
            force=arguments.force,
            max_pixels=arguments.max_pixels,
            orient=not arguments.no_orient,
        )
    )


def configure_blur(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("image", help="image file")
    parser.add_argument(
        "--region",
        type=parse_region,
        action="append",
        required=True,
        metavar="X,Y,W,H",
        help="area to hide, repeatable",
    )
    parser.add_argument(
        "--out", required=True, metavar="PATH", help="output file, .png, .webp or .jpg"
    )
    parser.add_argument(
        "--method",
        choices=METHODS,
        default="fill",
        help="fill (solid box, default), pixelate or gaussian",
    )
    parser.add_argument(
        "--strength",
        type=int,
        default=blur.DEFAULT_STRENGTH,
        metavar="N",
        help=f"pixelate block size or gaussian radius (default {blur.DEFAULT_STRENGTH})",
    )
    parser.add_argument(
        "--clip", action="store_true", help="clip regions at the edge instead of failing"
    )
    add_shared_options(parser)


def execute_blur(arguments: argparse.Namespace) -> CommandOutcome:
    return blur.run(
        blur.BlurOptions(
            image=arguments.image,
            out=arguments.out,
            regions=arguments.region,
            method=arguments.method,
            strength=arguments.strength,
            clip=arguments.clip,
            force=arguments.force,
            max_pixels=arguments.max_pixels,
            orient=not arguments.no_orient,
        )
    )


def configure_convert(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("image", help="image file")
    parser.add_argument(
        "--out", required=True, metavar="PATH", help="output file, .png, .webp or .jpg"
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=convert.DEFAULT_QUALITY,
        metavar="N",
        help=f"JPEG and lossy WebP quality, 1 to 100 (default {convert.DEFAULT_QUALITY})",
    )
    parser.add_argument(
        "--lossless",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="lossless WebP (default on for PNG and WebP)",
    )
    parser.add_argument(
        "--max-edge",
        type=int,
        default=None,
        metavar="N",
        help="shrink so the longest side is at most N pixels",
    )
    add_fit_option(parser, None, "shrink to this profile's size and report the fit")
    parser.add_argument(
        "--keep-metadata", action="store_true", help="keep EXIF and ICC data (default off)"
    )
    add_shared_options(parser)


def execute_convert(arguments: argparse.Namespace) -> CommandOutcome:
    return convert.run(
        convert.ConvertOptions(
            image=arguments.image,
            out=arguments.out,
            quality=arguments.quality,
            lossless=arguments.lossless,
            max_edge=arguments.max_edge,
            fit=arguments.fit,
            keep_metadata=arguments.keep_metadata,
            force=arguments.force,
            max_pixels=arguments.max_pixels,
            orient=not arguments.no_orient,
        )
    )


def configure_doctor(parser: argparse.ArgumentParser) -> None:
    parser.set_defaults()


def execute_doctor(arguments: argparse.Namespace) -> CommandOutcome:
    return doctor.run()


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
    CommandSpec(
        "tile",
        "split an image into tiles sized for the host, with their source regions",
        "peekpx tile large.png --out-dir tiles",
        configure_tile,
        execute_tile,
    ),
    CommandSpec(
        "grid",
        "write a copy with a coordinate grid labelled in source pixels",
        "peekpx grid screenshot.png --out grid.png",
        configure_grid,
        execute_grid,
    ),
    CommandSpec(
        "diff",
        "compare two images of the same size and list the changed regions",
        "peekpx diff before.png after.png --out diff.png",
        configure_diff,
        execute_diff,
    ),
    CommandSpec(
        "contact-sheet",
        "lay several images out on one labelled sheet",
        "peekpx contact-sheet a.png b.png c.png --out sheet.png",
        configure_contact_sheet,
        execute_contact_sheet,
    ),
    CommandSpec(
        "annotate",
        "draw boxes, points and labels on a copy of an image",
        'peekpx annotate screenshot.png --box "1200,340,200,80:Save button" --out marked.png',
        configure_annotate,
        execute_annotate,
    ),
    CommandSpec(
        "blur",
        "hide regions of an image with a solid fill, pixelation or blur",
        "peekpx blur screenshot.png --region 40,600,300,24 --out safe.png",
        configure_blur,
        execute_blur,
    ),
    CommandSpec(
        "convert",
        "convert to PNG, WebP or JPEG, optionally shrinking to a size or fit profile",
        "peekpx convert scan.tiff --out scan.png",
        configure_convert,
        execute_convert,
    ),
    CommandSpec(
        "doctor",
        "report versions, supported formats, limits and installation checks",
        "peekpx doctor",
        configure_doctor,
        execute_doctor,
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


def option_names(command: str) -> set[str]:
    parser = JsonArgumentParser(prog=f"peekpx {command}")
    COMMANDS[command].configure(parser)
    return {
        option
        for action in parser._actions
        for option in action.option_strings
        if option not in ("-h", "--help")
    }
