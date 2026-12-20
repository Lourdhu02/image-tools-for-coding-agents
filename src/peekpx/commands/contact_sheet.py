from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from peekpx.core.errors import CommandOutcome, CommandWarning, ErrorCode, PeekpxError
from peekpx.core.loading import DEFAULT_MAX_PIXELS, load_image
from peekpx.core.memory import default_memory_budget, estimate_decoded_bytes, require_memory
from peekpx.core.outputs import (
    LOSSLESS_FORMATS,
    check_format_dimensions,
    prepare_output,
    save_image,
)
from peekpx.render.contact_sheet import SheetCell, assemble_sheet, label_strip_height
from peekpx.tiling.fit_profiles import check_fit, exceeds_fit_warnings, get_profile
from peekpx.tiling.sheet_layout import plan_sheet, shrink_to_cell

DEFAULT_CELL = 512
DEFAULT_MAX_IMAGES = 100
LABEL_STYLES = ("index", "name", "none")
NAME_LABEL_LIMIT = 40


@dataclass(frozen=True)
class ContactSheetOptions:
    images: list[str]
    out: str
    columns: int | None = None
    cell: int = DEFAULT_CELL
    labels: str = "index"
    fit: str | None = None
    max_images: int = DEFAULT_MAX_IMAGES
    force: bool = False
    max_pixels: int = DEFAULT_MAX_PIXELS
    orient: bool = True
    memory_budget: int | None = None


def label_for(style: str, index: int, path: str) -> str | None:
    if style == "index":
        return str(index)
    if style == "name":
        return Path(path).name[:NAME_LABEL_LIMIT]
    return None


def validate(options: ContactSheetOptions) -> None:
    if len(options.images) < 2:
        raise PeekpxError(ErrorCode.USAGE_ERROR, "contact-sheet needs at least two images")
    if options.max_images < 2:
        raise PeekpxError(ErrorCode.USAGE_ERROR, "--max-images must be at least 2")
    if len(options.images) > options.max_images:
        raise PeekpxError(
            ErrorCode.TOO_MANY_OUTPUTS,
            f"{len(options.images)} images given, over the limit of {options.max_images}",
            {"images": len(options.images), "max_images": options.max_images},
        )
    if options.cell < 16:
        raise PeekpxError(ErrorCode.USAGE_ERROR, f"--cell must be at least 16, got {options.cell}")
    if options.columns is not None and options.columns < 1:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR, f"--columns must be at least 1, got {options.columns}"
        )
    if options.labels not in LABEL_STYLES:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR,
            f"--labels must be one of {', '.join(LABEL_STYLES)}, got {options.labels!r}",
        )


def run(options: ContactSheetOptions) -> CommandOutcome:
    validate(options)
    profile = get_profile(options.fit) if options.fit is not None else None
    target = prepare_output(options.out, LOSSLESS_FORMATS, options.force)
    label_height = label_strip_height(options.cell, options.labels != "none")
    layout = plan_sheet(len(options.images), options.columns, options.cell, label_height)
    check_format_dimensions(target.format, layout.width, layout.height)
    budget = default_memory_budget() if options.memory_budget is None else options.memory_budget
    require_memory(estimate_decoded_bytes(layout.width, layout.height, 2), budget, "the sheet")
    warnings: list[CommandWarning] = []
    cells: list[SheetCell] = []
    described: list[dict[str, object]] = []
    for position, path in enumerate(options.images):
        loaded = load_image(
            path,
            max_pixels=options.max_pixels,
            orient=options.orient,
            memory_budget=budget,
        )
        warnings.extend(loaded.warnings)
        width, height = shrink_to_cell(loaded.width, loaded.height, options.cell)
        thumbnail = (
            loaded.image
            if (width, height) == (loaded.width, loaded.height)
            else loaded.image.resize((width, height), Image.Resampling.LANCZOS, reducing_gap=3.0)
        )
        index = position + 1
        region = layout.place(position, width, height)
        cells.append(
            SheetCell(
                thumbnail,
                region,
                label_for(options.labels, index, path),
                layout.label_origin(position),
            )
        )
        described.append(
            {
                "index": index,
                "source": loaded.reference(),
                "cell_region": region.to_json(),
                "scale": round(width / loaded.width, 4),
            }
        )
        del loaded
    sheet = assemble_sheet((layout.width, layout.height), options.cell, cells)
    saved = save_image(sheet, target)
    result: dict[str, object] = {
        "output": saved.output,
        "columns": layout.columns,
        "rows": layout.rows,
        "cells": described,
    }
    if profile is not None:
        check = check_fit(profile, layout.width, layout.height, saved.output["bytes"])
        result["fit"] = check.to_json()
        warnings.extend(exceeds_fit_warnings(check, "the sheet"))
    return CommandOutcome(result, warnings)
