from __future__ import annotations

from dataclasses import dataclass, field

from peekpx.core.errors import CommandOutcome, CommandWarning, ErrorCode, PeekpxError, WarningCode
from peekpx.core.loading import DEFAULT_MAX_PIXELS, load_image
from peekpx.core.outputs import ALL_OUTPUT_FORMATS, prepare_output, save_image
from peekpx.core.regions import Region, place_region
from peekpx.render.redact import FILL, METHODS, hide_regions

DEFAULT_STRENGTH = 16
LARGEST_STRENGTH = 1000
DEFAULT_QUALITY = 90


@dataclass(frozen=True)
class BlurOptions:
    image: str
    out: str
    regions: list[Region] = field(default_factory=list)
    method: str = FILL
    strength: int = DEFAULT_STRENGTH
    clip: bool = False
    force: bool = False
    max_pixels: int = DEFAULT_MAX_PIXELS
    orient: bool = True
    memory_budget: int | None = None


def alpha_dropped_warning(path: str) -> CommandWarning:
    return CommandWarning(
        WarningCode.ALPHA_DROPPED,
        f"JPEG has no transparency; transparent pixels in {path} were placed on white",
    )


def run(options: BlurOptions) -> CommandOutcome:
    if not options.regions:
        raise PeekpxError(ErrorCode.USAGE_ERROR, "give at least one --region")
    if options.method not in METHODS:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR,
            f"--method must be one of {', '.join(METHODS)}, got {options.method!r}",
        )
    if not 1 <= options.strength <= LARGEST_STRENGTH:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR,
            f"--strength must be from 1 to {LARGEST_STRENGTH}, got {options.strength}",
        )
    target = prepare_output(options.out, ALL_OUTPUT_FORMATS, options.force)
    loaded = load_image(
        options.image,
        max_pixels=options.max_pixels,
        orient=options.orient,
        memory_budget=options.memory_budget,
    )
    regions = [
        place_region(region, loaded.width, loaded.height, options.clip)
        for region in options.regions
    ]
    hidden = hide_regions(loaded.image, regions, options.method, options.strength)
    saved = save_image(hidden, target, quality=DEFAULT_QUALITY)
    warnings = list(loaded.warnings)
    if saved.alpha_dropped:
        warnings.append(alpha_dropped_warning(options.out))
    result = {
        "source": loaded.reference(),
        "regions": [region.to_json() for region in regions],
        "method": options.method,
        "output": saved.output,
        "metadata_stripped": True,
    }
    return CommandOutcome(result, warnings)
