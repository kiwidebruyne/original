#!/usr/bin/env python3
"""
check_bilingual.py — Pre-commit hook that warns about unpaired bilingual files.

Scans thoughts/ and issues/ directories for .md files and checks that each
English file has a matching .ko.md counterpart and vice versa.

This hook is ADVISORY ONLY — it always exits 0 and never blocks commits.
Designed to run with pass_filenames: false and always_run: true.
"""

import sys
from pathlib import Path


SCAN_DIRS = ["thoughts", "issues"]
SKIP_DIRS = {"templates", "legacy"}


def find_unpaired(root: Path) -> list[str]:
    """Return warning messages for unpaired bilingual files."""
    warnings = []

    for scan_dir_name in SCAN_DIRS:
        scan_dir = root / scan_dir_name
        if not scan_dir.exists():
            continue

        for md_file in sorted(scan_dir.rglob("*.md")):
            # Skip files in excluded directories
            parts = set(md_file.relative_to(root).parts)
            if parts & SKIP_DIRS:
                continue

            rel = md_file.relative_to(root)
            name = md_file.name

            if name.endswith(".ko.md"):
                # Korean file — check for English original
                english_name = name[: -len(".ko.md")] + ".md"
                english_path = md_file.parent / english_name
                if not english_path.exists():
                    english_rel = rel.parent / english_name
                    warnings.append(
                        f"WARNING: {rel} has no English original ({english_rel})"
                    )
            else:
                # English file — check for Korean translation
                korean_name = name[: -len(".md")] + ".ko.md"
                korean_path = md_file.parent / korean_name
                if not korean_path.exists():
                    korean_rel = rel.parent / korean_name
                    warnings.append(
                        f"WARNING: {rel} has no Korean translation ({korean_rel})"
                    )

    return warnings


def main() -> None:
    root = Path.cwd()
    warnings = find_unpaired(root)

    for w in warnings:
        print(w)

    # Always exit 0 — this hook is advisory only, never blocks commits
    sys.exit(0)


if __name__ == "__main__":
    main()
