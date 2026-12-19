# hostile

**Status: Planned.** See [Hostile input tests](../../docs/TESTING.md#hostile-input-tests) and the [threat model](../../SECURITY.md#threat-model).

## What goes here

Tests that each of these fails with the documented exit code and JSON error, never a traceback:

- truncated PNG and JPEG files;
- wrong extensions;
- a decompression bomb, including a multi-frame file where a later frame is over the limit ([research](../../docs/research/technical-image-safety.md#decompression-bomb-protection));
- zero-size images and huge sizes in a header;
- formats outside the accepted list;
- PNG text chunks and EXIF fields holding instructions aimed at an agent, which must come back cut and marked untrusted;
- output names that try to escape the output directory.

## Rules

- Generate hostile files in the test or with a script in [scripts/](../../scripts/README.md); commit only small ones.
- Never commit a file taken from a real attack or a third-party proof of concept without checking its licence.
- Every security fix adds a test here.

## Naming rules

`test_<threat>.py`, for example `test_bombs.py`, `test_truncated.py`, `test_path_escape.py`.
