# original

Immutable personal thought archive, Obsidian vault, and GitHub repository.

## Overview

This repository records intellectual evolution through an immutable thought archive. Once a thought is committed, it stays unchanged. New understandings create new files rather than revisions to existing ones.

## Getting Started

1. **Clone the repository**: `git clone <repo-url>`
2. **Install pre-commit hooks**:

   ```bash
   pip install pre-commit
   pre-commit install
   ```

3. **Obsidian Setup**: Open Obsidian and point your vault at the repository root.

## Directory Structure

```text
original/
├── thoughts/        # Personal thoughts, organized by YYYY/MM/
├── issues/          # Questions and problems (flat)
├── templates/       # Thought and issue templates
├── hooks/           # Pre-commit validation scripts
├── legacy/          # Pre-convention files (read-only archive)
└── .github/         # PR template for bot conversations
```

## Immutability

Thoughts are never edited once committed. The only allowed modification is adding a forward reference at the top of a file when a new thought evolves or replaces an old one. If your thinking changes, create a new file.

## Creating a Thought

1. Copy `templates/thought-template.md` to `thoughts/YYYY/MM/slug.md`.
2. Fill out the frontmatter (title, tags, created date).
3. Write your content.
4. Run `pre-commit run --all-files` (or let it run on commit).
5. Commit the new file.

## Forward References

When a new thought evolves or supersedes an old one:

1. Add the old thought's wikilink to the `related` field in the new file's frontmatter.
2. Add a forward reference at the very top of the **old** file:

   `> Updated: [[thoughts/YYYY/MM/new-thought]]`

## Frontmatter Schema

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `title` | string | Yes | The display title of the thought |
| `tags` | list | Yes | List of tags (lowercase kebab-case) |
| `lang` | string | Yes | `en` or `ko` |
| `created` | date | Yes | YYYY-MM-DD |
| `updated` | date | Yes | YYYY-MM-DD |
| `related` | list | No | List of wikilinks to related thoughts |
| `aliases` | list | No | List of alternative names for the thought |
| `status` | string | Issues only | `open` or `resolved` |

## Wikilinks

* Use full paths from the vault root: `[[thoughts/YYYY/MM/my-thought]]`.
* Use aliases for display names: `[[thoughts/YYYY/MM/my-thought|Display Name]]`.
* Link to the same language only (English to English, Korean to Korean).

## Bilingual Convention

* English files use `.md`, Korean translations use `.ko.md`.
* Both files must share the same directory and base slug.
* Translations are optional but encouraged.

## Issues

Issues track questions, problems, or tasks. They are stored in a flat structure in the `issues/` directory. Use an issue when something isn't a fully formed thought yet.

* Schema includes `status: open` or `status: resolved`.

## Images

* Store images in the same directory as the thought file.
* Reference images using Obsidian syntax: `![[thoughts/YYYY/MM/image.png]]`.

## Tags

* Use `lowercase-kebab-case` for tags.
* Hierarchical tags are supported: `philosophy/ethics`, `tech/rust`.

## Pre-commit Hooks

| Hook | Description |
| :--- | :--- |
| `validate-frontmatter` | Checks required fields and valid values |
| `check-wikilinks` | Ensures wikilinks point to existing files |
| `check-naming` | Validates file paths match conventions |
| `check-bilingual` | Warns if translation pairs are missing |
| `markdownlint` | Enforces basic markdown style |

Run manually: `pre-commit run --all-files`

## PR Convention

Pull Requests are used to archive conversations with AI bots. The bot never pushes to the main branch directly. Each PR represents a discrete dialogue or session.
