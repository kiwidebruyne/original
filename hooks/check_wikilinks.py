#!/usr/bin/env python3

from __future__ import annotations

import re
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import cast

# pyright: reportMissingTypeStubs=false
import frontmatter


WIKILINK_RE: re.Pattern[str] = re.compile(r"\[\[([^\]|#]+)(?:[#|][^\]]+)?\]\]")
EXTERNAL_SCHEME_RE: re.Pattern[str] = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*://")


def iter_markdown_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*.md"):
        if "templates" in path.parts:
            continue
        # Skip legacy files, .github/ dir, and root-level files (README, etc.)
        if "legacy" in path.parts or ".github" in path.parts:
            continue
        # Only scan files under thoughts/ or issues/
        content_dirs = {"thoughts", "issues"}
        if not (content_dirs & set(path.parts)):
            continue
        files.append(path)
    return files


def extract_wikilink_targets(text: str) -> list[str]:
    targets: list[str] = []
    for match in WIKILINK_RE.finditer(text):
        targets.append(match.group(1).strip())
    return targets


def normalize_target(target: str) -> Path | None:
    cleaned = target.strip()
    if not cleaned:
        return None
    if EXTERNAL_SCHEME_RE.match(cleaned):
        return None

    candidate = Path(cleaned.lstrip("/"))
    if candidate.suffix == "":
        candidate = candidate.with_suffix(".md")
    return candidate


def is_korean_markdown(path: Path) -> bool:
    return path.name.endswith(".ko.md")


def warn_cross_language(source: Path, target: Path) -> None:
    source_is_ko = is_korean_markdown(source)
    target_is_ko = is_korean_markdown(target)

    if source_is_ko and not target_is_ko:
        print(
            f"WARNING: {source.as_posix()}: cross-language wikilink [[{target.as_posix()}]]"
        )
    elif not source_is_ko and target_is_ko:
        print(
            f"WARNING: {source.as_posix()}: cross-language wikilink [[{target.as_posix()}]]"
        )


def collect_related_links(metadata: Mapping[str, object]) -> list[str]:
    related = metadata.get("related", [])
    if related is None:
        return []

    values: list[str] = []
    if isinstance(related, str):
        values.append(related)
    elif isinstance(related, list):
        related_list = cast(list[object], related)
        for item in related_list:
            if isinstance(item, str):
                values.append(item)

    targets: list[str] = []
    for value in values:
        targets.extend(extract_wikilink_targets(value))
    return targets


def validate_file_links(root: Path, source_path: Path) -> list[str]:
    errors: list[str] = []
    text = source_path.read_text(encoding="utf-8")
    post = frontmatter.loads(text)

    targets = extract_wikilink_targets(text)
    targets.extend(collect_related_links(post.metadata))

    source_rel = source_path.relative_to(root)
    for target_raw in targets:
        normalized = normalize_target(target_raw)
        if normalized is None:
            continue

        resolved = root / normalized
        if not resolved.exists():
            errors.append(
                f"{source_rel.as_posix()}: Broken wikilink [[{normalized.as_posix()}]] - file not found"
            )
            continue

        warn_cross_language(source_rel, normalized)

    return errors


def main() -> int:
    root = Path(".").resolve()
    all_errors: list[str] = []

    for markdown_file in iter_markdown_files(root):
        all_errors.extend(validate_file_links(root, markdown_file))

    for err in all_errors:
        print(err)

    return 1 if all_errors else 0


if __name__ == "__main__":
    sys.exit(main())
