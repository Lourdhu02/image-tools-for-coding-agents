# core

**Status: Planned.** No code yet.

## What goes here

- Opening images: accepted-format list, header size check against `--max-pixels` before decoding, per-frame pixel check, bomb warnings turned into errors, truncated files refused ([technical-image-safety.md](../../../docs/research/technical-image-safety.md#what-this-means-for-the-design)).
- EXIF orientation applied by default; stored and oriented sizes both kept.
- The region type: parsing `X,Y,W,H`, bounds checks, clipping.
- The JSON envelope, shared objects and the error and warning code tables ([json-output.md](../../../docs/specs/json-output.md)).
- Safe output: resolving paths, refusing to overwrite without `--force`, refusing names that escape the output directory ([SECURITY.md](../../../SECURITY.md#output-paths)).
- Memory estimates for an operation before it runs.
- Metadata reading, with text cut to 1,000 characters and marked untrusted.

## What does not go here

Command logic, drawing, diff maths, argument parsing or printing.

## Naming rules

- One module per concern: `loading`, `regions`, `envelope`, `errors`, `outputs`, `metadata`, `memory`.
- Error codes live in one table and are referenced by name, never typed as strings elsewhere.
