#!/usr/bin/env python3
"""Generate and strictly verify validation/manifest.sha256 for p-viz-preset-pack.

Cross-platform (Linux, macOS, Windows) and stdlib-only. Emits standard GNU
sha256sum format (`<64-hex>  <posix-relative-path>\\n`) sorted by UTF-8 bytes
(identical to `LC_ALL=C sort -z`), so `sha256sum -c validation/manifest.sha256`
and `shasum -a 256 -c validation/manifest.sha256` remain 100% compatible.

Unlike plain `sha256sum -c`, `verify` performs strict two-way checking:
  1. Manifest format, duplicate-entry, and canonical sort-order validation
  2. Missing-file and SHA-256 content verification (binary mode, no CRLF drift)
  3. Unlisted/extra file detection under milkdrop/, isf/, and shadertoy/
"""

from __future__ import annotations

import hashlib
import os
import sys
from pathlib import Path

PACK_DIRS = ("isf", "milkdrop", "shadertoy")
MANIFEST_REL = Path("validation/manifest.sha256")
CHUNK_SIZE = 1024 * 1024


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while chunk := fh.read(CHUNK_SIZE):
            h.update(chunk)
    return h.hexdigest()


def collect_preset_files(root: Path) -> list[str]:
    rels: list[str] = []
    for sub in PACK_DIRS:
        base = root / sub
        if not base.is_dir():
            continue
        for dirpath, _dirnames, filenames in os.walk(base):
            dp = Path(dirpath)
            for fn in filenames:
                rel = (dp / fn).relative_to(root).as_posix()
                rels.append(rel)
    # Deterministic byte-order sort (matches `LC_ALL=C sort -z`).
    rels.sort(key=lambda s: s.encode("utf-8"))
    return rels


def cmd_generate(root: Path) -> int:
    rels = collect_preset_files(root)
    manifest_path = root / MANIFEST_REL
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"{sha256_file(root / rel)}  {rel}\n" for rel in rels]
    with manifest_path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.writelines(lines)

    counts = {d: sum(1 for r in rels if r.startswith(f"{d}/")) for d in PACK_DIRS}
    print(
        f"Wrote {manifest_path} ({len(rels)} files: "
        + ", ".join(f"{d}={counts[d]}" for d in PACK_DIRS)
        + ")"
    )
    return 0


def cmd_verify(root: Path) -> int:
    manifest_path = root / MANIFEST_REL
    if not manifest_path.is_file():
        print(f"ERROR: manifest not found at {manifest_path}", file=sys.stderr)
        return 1

    entries: list[tuple[str, str]] = []
    seen: set[str] = set()
    format_errors: list[str] = []

    raw_lines = manifest_path.read_text(encoding="utf-8").splitlines()
    for lineno, line in enumerate(raw_lines, start=1):
        if not line:
            continue
        if len(line) < 67 or line[64:66] not in ("  ", " *"):
            format_errors.append(f"line {lineno}: invalid sha256sum format")
            continue
        digest = line[:64].lower()
        rel = line[66:]
        if not all(c in "0123456789abcdef" for c in digest):
            format_errors.append(f"line {lineno}: invalid hex digest")
            continue
        if "\\" in rel or rel.startswith("/"):
            format_errors.append(f"line {lineno}: non-POSIX path '{rel}'")
            continue
        if rel in seen:
            format_errors.append(f"line {lineno}: duplicate entry '{rel}'")
            continue
        seen.add(rel)
        entries.append((digest, rel))

    rels_in_manifest = [rel for _, rel in entries]
    sorted_rels = sorted(rels_in_manifest, key=lambda s: s.encode("utf-8"))
    sort_mismatch = rels_in_manifest != sorted_rels

    disk_files = set(collect_preset_files(root))
    missing: list[str] = []
    mismatched: list[str] = []

    for expected, rel in entries:
        full = root / rel
        if not full.is_file():
            missing.append(rel)
            continue
        actual = sha256_file(full)
        if actual != expected:
            mismatched.append(rel)

    unlisted = sorted(disk_files - seen, key=lambda s: s.encode("utf-8"))

    counts = {
        d: sum(1 for r in rels_in_manifest if r.startswith(f"{d}/")) for d in PACK_DIRS
    }
    print(
        f"Checked {len(entries)} manifest entries ("
        + ", ".join(f"{d}={counts[d]}" for d in PACK_DIRS)
        + f") against {len(disk_files)} files on disk."
    )

    failed = False
    if format_errors:
        failed = True
        print(f"FAIL: {len(format_errors)} format error(s):", file=sys.stderr)
        for msg in format_errors[:20]:
            print(f"  - {msg}", file=sys.stderr)
    if sort_mismatch:
        failed = True
        print(
            "FAIL: manifest.sha256 is not in canonical UTF-8 byte order (regenerate with `manifest.py generate` or `LC_ALL=C sort -z`).",
            file=sys.stderr,
        )
    if missing:
        failed = True
        print(f"FAIL: {len(missing)} missing file(s):", file=sys.stderr)
        for rel in missing[:20]:
            print(f"  - {rel}", file=sys.stderr)
    if mismatched:
        failed = True
        print(f"FAIL: {len(mismatched)} SHA-256 mismatch(es):", file=sys.stderr)
        for rel in mismatched[:20]:
            print(f"  - {rel}", file=sys.stderr)
    if unlisted:
        failed = True
        print(f"FAIL: {len(unlisted)} unlisted file(s) not in manifest:", file=sys.stderr)
        for rel in unlisted[:20]:
            print(f"  - {rel}", file=sys.stderr)

    if failed:
        return 1
    print("OK: manifest verified cleanly (0 mismatches, 0 missing, 0 unlisted).")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1] not in ("generate", "verify"):
        print("Usage: python3 validation/manifest.py <generate|verify>", file=sys.stderr)
        return 2
    root = repo_root()
    if argv[1] == "generate":
        return cmd_generate(root)
    return cmd_verify(root)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
