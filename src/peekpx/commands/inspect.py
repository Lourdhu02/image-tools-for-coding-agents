from __future__ import annotations

from dataclasses import dataclass

from peekpx.core.errors import CommandOutcome, ErrorCode, PeekpxError
from peekpx.core.loading import DEFAULT_MAX_PIXELS, inspect_header
from peekpx.core.metadata import bit_depth, has_alpha, read_dpi, read_metadata
from peekpx.tiling.fit_profiles import check_all_profiles, check_fit, get_profile

METADATA_LEVELS = ("summary", "full", "none")


@dataclass(frozen=True)
class InspectOptions:
    image: str
    fit: str | None = None
    metadata: str = "summary"
    max_pixels: int = DEFAULT_MAX_PIXELS
    orient: bool = True


def run(options: InspectOptions) -> CommandOutcome:
    if options.metadata not in METADATA_LEVELS:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR,
            f"--metadata must be one of {', '.join(METADATA_LEVELS)}, got {options.metadata!r}",
        )
    profile = get_profile(options.fit) if options.fit is not None else None
    header = inspect_header(options.image, options.max_pixels, options.orient)
    report = read_metadata(header, options.metadata)
    if profile is None:
        agent_view = check_all_profiles(header.width, header.height, header.file_bytes)
    else:
        agent_view = [check_fit(profile, header.width, header.height, header.file_bytes)]
    result = {
        "image": header.reference(),
        "stored_width": header.stored_width,
        "stored_height": header.stored_height,
        "exif_orientation": header.exif_orientation,
        "mode": header.mode,
        "has_alpha": has_alpha(header),
        "bit_depth": bit_depth(header.mode),
        "frames": header.frames,
        "animated": header.animated,
        "file_bytes": header.file_bytes,
        "dpi": read_dpi(header.info),
        "icc_profile": report.icc_profile,
        "metadata": report.metadata,
        "agent_view": [check.to_json() for check in agent_view],
    }
    return CommandOutcome(result, report.warnings())
