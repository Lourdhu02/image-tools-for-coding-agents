from __future__ import annotations

from dataclasses import dataclass

from peekpx.core.errors import CommandOutcome, ErrorCode, PeekpxError
from peekpx.core.loading import DEFAULT_MAX_PIXELS, ImageHeader, load_image
from peekpx.core.memory import default_memory_budget
from peekpx.core.outputs import (
    SUFFIX_BY_FORMAT,
    OutputTarget,
    check_format_dimensions,
    prepare_output_directory,
    save_image,
    target_in_directory,
)
from peekpx.tiling.fit_profiles import (
    check_fit,
    exceeds_fit_warnings,
    get_profile,
    largest_square_that_fits,
)
from peekpx.tiling.tiles import TileLayout, plan_tiles, tile_file_name, validate_tile_settings

DEFAULT_TILE_SIZE = 1024
DEFAULT_OVERLAP = 64
DEFAULT_MAX_TILES = 2000
TILE_FORMATS = {"png": "PNG", "webp": "WEBP"}


@dataclass(frozen=True)
class TileOptions:
    image: str
    out_dir: str
    size: int = DEFAULT_TILE_SIZE
    fit: str | None = None
    overlap: int = DEFAULT_OVERLAP
    format: str = "png"
    max_tiles: int = DEFAULT_MAX_TILES
    force: bool = False
    max_pixels: int = DEFAULT_MAX_PIXELS
    orient: bool = True
    memory_budget: int | None = None


def resolve_tile_size(options: TileOptions) -> int:
    if options.fit is not None:
        fitted = largest_square_that_fits(get_profile(options.fit))
        if fitted is not None:
            return fitted
    return options.size


def run(options: TileOptions) -> CommandOutcome:
    output_format = TILE_FORMATS.get(options.format)
    if output_format is None:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR, f"--format must be png or webp, got {options.format!r}"
        )
    if options.max_tiles < 1:
        raise PeekpxError(ErrorCode.USAGE_ERROR, "--max-tiles must be at least 1")
    tile_size = resolve_tile_size(options)
    validate_tile_settings(tile_size, options.overlap)
    check_format_dimensions(output_format, tile_size, tile_size)
    budget = default_memory_budget() if options.memory_budget is None else options.memory_budget
    planned: list[tuple[TileLayout, list[OutputTarget]]] = []

    def check_before_decode(header: ImageHeader) -> None:
        layout = plan_tiles(header.width, header.height, tile_size, options.overlap)
        if len(layout.tiles) > options.max_tiles:
            raise PeekpxError(
                ErrorCode.TOO_MANY_OUTPUTS,
                f"tiling would write {len(layout.tiles):,} tiles, over the limit of "
                f"{options.max_tiles:,}; raise --size or --max-tiles",
                {"tiles": len(layout.tiles), "max_tiles": options.max_tiles},
            )
        directory = prepare_output_directory(options.out_dir)
        extension = SUFFIX_BY_FORMAT[output_format]
        targets = [
            target_in_directory(
                directory,
                tile_file_name(tile.row, tile.column, layout.rows, layout.columns, extension),
                output_format,
                options.force,
            )
            for tile in layout.tiles
        ]
        planned.append((layout, targets))

    loaded = load_image(
        options.image,
        max_pixels=options.max_pixels,
        orient=options.orient,
        memory_budget=budget,
        before_decode=check_before_decode,
    )
    layout, targets = planned[0]
    tiles = []
    for tile, target in zip(layout.tiles, targets, strict=True):
        saved = save_image(loaded.image.crop(tile.region.box()), target)
        tiles.append(
            {
                "index": tile.index,
                "row": tile.row,
                "column": tile.column,
                "region": tile.region.to_json(),
                "path": saved.output["path"],
                "width": saved.output["width"],
                "height": saved.output["height"],
            }
        )
    warnings = list(loaded.warnings)
    result = {
        "source": loaded.reference(),
        "tile_size": layout.tile_size,
        "overlap": layout.overlap,
        "columns": layout.columns,
        "rows": layout.rows,
        "out_dir": str(targets[0].path.parent),
        "tiles": tiles,
    }
    if options.fit is not None:
        largest = layout.tiles[0].region
        largest_bytes = targets[0].path.stat().st_size
        check = check_fit(get_profile(options.fit), largest.width, largest.height, largest_bytes)
        result["fit"] = check.to_json()
        warnings.extend(exceeds_fit_warnings(check, "the largest tile"))
    return CommandOutcome(result, warnings)
