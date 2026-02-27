#!/usr/bin/env python3
"""
Pre-commit hook: validate markdown file naming conventions.

Rules:
  - templates/*          → SKIP (always valid)
  - legacy/*             → SKIP (predate convention)
  - non-.md files        → SKIP silently
  - thoughts/YYYY/MM/slug.md or thoughts/YYYY/MM/slug.ko.md
      YYYY: 4-digit year
      MM:   zero-padded month (01-12)
      slug: lowercase kebab-case [a-z0-9]+(-[a-z0-9]+)*
  - issues/slug.md or issues/slug.ko.md
      slug: lowercase kebab-case [a-z0-9]+(-[a-z0-9]+)*
  - Any other .md path   → INVALID

Exit 0 if all files pass, non-zero if any fail.
"""

import re
import sys

THOUGHTS_RE = re.compile(
    r"^thoughts/\d{4}/(0[1-9]|1[0-2])/[a-z0-9]+(-[a-z0-9]+)*(\.ko)?\.md$"
)
ISSUES_RE = re.compile(r"^issues/[a-z0-9]+(-[a-z0-9]+)*(\.ko)?\.md$")
SKIP_PREFIXES = ("templates/", "legacy/", ".github/")


def validate(path: str) -> bool:
    """Return True if path is valid or should be skipped, False if invalid."""
    # Only process markdown files
    if not path.endswith(".md"):
        return True

    # Skip root-level files (e.g. README.md) — they don't live under thoughts/ or issues/
    if "/" not in path:
        return True

    # Skip exempt directories
    for prefix in SKIP_PREFIXES:
        if path.startswith(prefix):
            return True

    # Check against known valid patterns
    if THOUGHTS_RE.match(path):
        return True
    if ISSUES_RE.match(path):
        return True

    return False


def main(paths: list[str]) -> int:
    failed = False
    for path in paths:
        if not validate(path):
            print(
                f"{path}: Invalid path. "
                "Expected: thoughts/YYYY/MM/slug.md or issues/slug.md",
                file=sys.stderr,
            )
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
