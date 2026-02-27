#!/usr/bin/env python3
"""Pre-commit hook: validate YAML frontmatter in markdown files.

Usage:
    python3 hooks/validate_frontmatter.py file1.md file2.md ...

Exit codes:
    0  — all files passed validation (or were skipped)
    1  — one or more files failed validation
"""

import re
import sys

import frontmatter

# Fields required in every .md file
REQUIRED_FIELDS = ["title", "tags", "lang", "created", "updated", "related", "aliases"]

# Valid values for `lang`
VALID_LANG = {"en", "ko"}

# Valid values for `status` (issues only)
VALID_STATUS = {"open", "resolved"}

# Date pattern YYYY-MM-DD
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def validate_file(path: str) -> list[str]:
    """Return list of error strings for *path*; empty list means valid."""
    errors: list[str] = []

    try:
        post = frontmatter.load(path)
    except Exception as exc:  # noqa: BLE001
        return [f"{path}: Failed to parse frontmatter: {exc}"]

    meta = post.metadata

    # No frontmatter at all → metadata is an empty dict
    if not meta:
        return [f"{path}: No frontmatter found"]

    # --- required fields (all files) ---
    for field in REQUIRED_FIELDS:
        if field not in meta:
            errors.append(f"{path}: Missing required field '{field}'")

    # --- type / value checks (only when the field is present) ---
    if "title" in meta:
        title = meta["title"]
        if not isinstance(title, str) or not title.strip():
            errors.append(f"{path}: Field 'title' must be a non-empty string")

    for list_field in ("tags", "related", "aliases"):
        if list_field in meta and not isinstance(meta[list_field], list):
            errors.append(f"{path}: Field '{list_field}' must be a list")

    if "lang" in meta:
        if meta["lang"] not in VALID_LANG:
            errors.append(
                f"{path}: Field 'lang' must be one of {sorted(VALID_LANG)}, "
                f"got '{meta['lang']}'"
            )

    for date_field in ("created", "updated"):
        if date_field in meta:
            val = meta[date_field]
            # python-frontmatter may parse bare dates as date objects; coerce to str
            val_str = str(val)
            if not DATE_RE.match(val_str):
                errors.append(
                    f"{path}: Field '{date_field}' must match YYYY-MM-DD, got '{val_str}'"
                )

    # --- issue-specific: require `status` ---
    # A file counts as an issue when its path (relative or absolute) starts with
    # "issues/" after stripping any leading components we don't control.
    # We check both the raw path and the basename-stripped version.
    is_issue = _is_issue_path(path)
    if is_issue:
        if "status" not in meta:
            errors.append(f"{path}: Missing required field 'status' (issues/ file)")
        elif meta["status"] not in VALID_STATUS:
            errors.append(
                f"{path}: Field 'status' must be one of {sorted(VALID_STATUS)}, "
                f"got '{meta['status']}'"
            )

    return errors


def _is_issue_path(path: str) -> bool:
    """Return True when the path refers to a file under an `issues/` directory."""
    # Normalise separators and split
    parts = path.replace("\\", "/").split("/")
    return "issues" in parts[:-1]  # last part is filename, check parent dirs


def _is_template_path(path: str) -> bool:
    """Return True when the path refers to a file under a `templates/` directory."""
    parts = path.replace("\\", "/").split("/")
    return "templates" in parts[:-1]


def _is_legacy_path(path: str) -> bool:
    """Return True when the path refers to a file under a `legacy/` directory."""
    parts = path.replace("\\", "/").split("/")
    return "legacy" in parts[:-1]


def _is_content_path(path: str) -> bool:
    """Return True when path is under thoughts/, issues/, or templates/ (i.e. a content file)."""
    parts = path.replace("\\", "/").split("/")
    return bool({"thoughts", "issues", "templates"} & set(parts[:-1]))


def main(argv: list[str]) -> int:
    if not argv:
        print(
            "Usage: validate_frontmatter.py <file1.md> [file2.md ...]", file=sys.stderr
        )
        return 1

    all_errors: list[str] = []

    for path in argv:
        if not path.endswith(".md"):
            # Skip non-markdown files silently
            continue

        if _is_template_path(path):
            # Templates are excluded from validation
            continue

        if _is_legacy_path(path):
            # Legacy files predate the convention — skip silently
            continue

        if not _is_content_path(path):
            # Only validate files under thoughts/ or issues/ — skip README, .github/, etc.
            continue

        errors = validate_file(path)
        all_errors.extend(errors)

    for err in all_errors:
        print(err, file=sys.stderr)

    return 1 if all_errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
