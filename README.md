# original

Immutable personal thought archive, Obsidian vault and GitHub repo.

## Philosophy

* Thoughts stay unchanged once you commit them. No editing or rewriting.
* New understanding creates a new file instead of a revision.
* This repository records your intellectual evolution.
* The only allowed edit to a thought is adding a forward reference wikilink at the top.
* Primary files use English (.md) while Korean translations (.ko.md) sit in the same directory.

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

## Frontmatter Schema

All files use this base schema:

```yaml
title: "..."
tags: []
lang: en            # or ko
created: YYYY-MM-DD
updated: YYYY-MM-DD
related: []         # quoted wikilinks: ["[[thoughts/2026/02/title]]"]
aliases: []
```

Issues also need:

```yaml
status: open        # or resolved
```

## File Naming Conventions

* Thoughts: thoughts/YYYY/MM/lowercase-kebab-slug.md (.ko.md for Korean).
* Issues: issues/lowercase-kebab-slug.md (.ko.md for Korean).
* Images: keep in the same directory as the thought file.

## Wikilinks

* Use the full path from the vault root like [[thoughts/2026/02/my-thought]].
* Aliases work as [[thoughts/2026/02/my-thought|Display Name]].
* Link to the same language only. English files link to English, Korean to Korean.
* The related field uses quoted wikilinks: related: ["[[thoughts/2026/02/my-thought]]"].

## Bilingual Convention

* English file: thought-title.md.
* Korean translation: thought-title.ko.md.
* Both files share the same directory and base slug.
* Translations are optional but encouraged.
* Pre-commit hooks warn if a pair is missing.

## Evolution (Immutability and Forward References)

* Never edit the content of a committed thought.
* Create a new file when your thinking changes.
* Add a forward reference comment at the top of the old file:
  `<!-- See also: [[thoughts/2026/03/updated-thinking]] -->`
* Use the related field in the frontmatter to link thoughts.

## Pre-commit Hooks

| Hook | What it checks |
|------|---------------|
| validate-frontmatter | Checks required fields, types, and valid lang or status values. |
| check-wikilinks | Ensures wikilinks in the body and related field point to real files. |
| check-naming | Confirms paths match the thoughts/YYYY/MM/slug.md or issues/slug.md pattern. |
| check-bilingual | Warns if an .md file lacks a .ko.md pair or vice versa. |
| markdownlint | Checks markdown style with relaxed rules for line length and HTML. |

## Setup

```bash
pip install pre-commit
pre-commit install
```

## GitHub Workflow (Future)

* The main branch stores committed thoughts.
* Pull requests are for future Telegram bot conversation archives.
* The bot never pushes to main directly.
