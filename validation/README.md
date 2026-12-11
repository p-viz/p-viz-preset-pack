# Validation

Regression baselines for the curated pack, produced by the `l-viz-cli` batch
reports (CPU-side parse → transpile → naga validation; no GPU required).

## Files

| File | Scope | Expected state |
|---|---|---|
| `milkdrop-baseline.json` | `milkdrop/` (9,713 presets) | 100% `e2e_ok`, empty `failed_files` |
| `isf-baseline.json` | `isf/` (395 zip archives) | 100% parse/codegen/naga, empty `failed` |
| `shadertoy-baseline.json` | `shadertoy/` (351 zip archives) | 100% parse/codegen/naga, empty `failed` |

ISF and Shadertoy collections are zip archives; the `l-viz-cli`
`isf-report` / `shadertoy-report` commands read them directly (first
matching `.fs`/`.json` entry, mirroring the hosts' zip loaders).

## Regenerating

From a sibling `l-viz` checkout:

```bash
cargo run --release -p l-viz-cli -- report milkdrop --json validation/milkdrop-baseline.json
cargo run --release -p l-viz-cli -- isf-report isf --json validation/isf-baseline.json
cargo run --release -p l-viz-cli -- shadertoy-report shadertoy --json validation/shadertoy-baseline.json
```

## Diff policy

Re-run a report over `milkdrop/` and diff against `milkdrop-baseline.json`
(same for the `isf-`/`shadertoy-` baselines):

- **Any failure** (the pack is expected to be 100% green) → regression; fix
  before release. New presets are promoted from triage **fixture-first** (a
  regression fixture covering the previously-failing construct lands in
  `l-viz` before the preset enters the pack).
## Manifest

`manifest.sha256` pins every preset file in standard GNU `sha256sum` format
(POSIX relative paths, canonical UTF-8 byte order; excludes `validation/`).
Raw preset bytes are preserved across OSes by `.gitattributes` (`-text`) so
Windows `core.autocrlf` never breaks hashes.

### Verify

```bash
# Strict two-way check (hashes + sort order + unlisted/extra files; works on Linux, macOS, Windows):
python3 validation/manifest.py verify

# Standard hash-only verification:
sha256sum -c validation/manifest.sha256          # Linux / Git Bash
shasum -a 256 -c validation/manifest.sha256      # macOS
```

### Regenerate

```bash
# Cross-platform deterministic generator:
python3 validation/manifest.py generate

# Equivalent POSIX shell one-liner (note LC_ALL=C for locale-independent sorting):
find isf milkdrop shadertoy -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > validation/manifest.sha256
```
