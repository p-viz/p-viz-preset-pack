# Validation

Regression baselines for the curated pack, produced by the `l-viz-cli` batch
reports (CPU-side parse → transpile → naga validation; no GPU required).

## Files

| File | Scope | Expected state |
|---|---|---|
| `milkdrop-baseline.json` | `milkdrop/` (9,323 presets) | 100% `e2e_ok`, empty `failed_files` |
| `milkdrop-debugging-baseline.json` | known-failing MilkDrop corpus held in `l-viz/shaders/milkdrop/debugging` (479 presets) | `failed_files` lists every preset not yet compatible |

The ISF and Shadertoy collections are zip archives; batch them with the
regression fixtures in `l-viz/shaders/{isf,shadertoy}/test-shaders` until the
CLI gains zip support.

## Regenerating

From a sibling `l-viz` checkout:

```bash
cargo run --release -p l-viz-cli -- report milkdrop --json validation/milkdrop-baseline.json
cargo run --release -p l-viz-cli -- report ../l-viz/shaders/milkdrop/debugging --json validation/milkdrop-debugging-baseline.json
```

## Diff policy

Re-run a report over `milkdrop/` and diff against `milkdrop-baseline.json`:

- **New failure** (failing preset not in baseline) → regression; fix before release.
- **Previously-failing now passing** → promote: move the preset from
  `l-viz/shaders/milkdrop/debugging` into `milkdrop/` **fixture-first** (add/extend
  an `l-viz` regression fixture covering the failing construct), then shrink
  `milkdrop-debugging-baseline.json`.

## Manifest

`manifest.sha256` pins every preset file (sha256sum format; excludes `validation/`).
Verify with `sha256sum -c validation/manifest.sha256`, regenerate with:

```bash
find milkdrop isf shadertoy -type f -print0 | sort -z | xargs -0 sha256sum > validation/manifest.sha256
```
