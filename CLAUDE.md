# BOOK → STRUCTURED MARKDOWN TASK

## Context
You are processing a 603-page book on agentic AI from a raw extracted markdown file
(`raw_extracted.md`) into a structured directory of markdown files, organized by the
book's content hierarchy (Parts → Chapters → Sections).

**Your goal:** produce a directory of clean, well-labelled markdown files
that can be selectively loaded as context for LLMs.

**Run all five phases autonomously.** All decision rules are pre-specified below —
do not pause for confirmation unless you hit a case explicitly marked STOP.

---

## Inputs and Outputs

| Item | Path |
|---|---|
| Raw extracted text | `./raw_extracted.md` |
| Structure plan (you write this) | `./STRUCTURE_PLAN.md` |
| Output root | `./book/` |
| Master index | `./book/README.md` |
| Progress log | `./DONE.md` |

**Never delete or overwrite `raw_extracted.md`.**

---

## PHASE 1 — Find and Parse the Table of Contents

`raw_extracted.md` is large (~150,000–200,000+ characters). Read it in segments.

**Step 1a — Read the first 15% of the file.** The TOC is almost always here.
Look for:
- Lines containing "Contents", "Table of Contents", or "TOC"
- Numbered heading patterns: `1.`, `1.1`, `Chapter 1`, `Part I`, etc.
- Lines ending in page numbers (e.g., `Introduction ......... 12`)

**Step 1b — Extract the hierarchy.** Capture up to 3 levels:
```
Level 1: Part / major section
Level 2: Chapter
Level 3: Section / sub-chapter
```

**Step 1c — Also note:**
- The book's full title (from the title page, near the top of the file)
- Author name(s)
- Any Preface, Foreword, Acknowledgements, Introduction
- Any Appendices, Bibliography, Index, Glossary at the end

### If no TOC is found:
Scan the entire file for markdown headings (`#`, `##`, `###`).
Build hierarchy from heading levels. Use `#` as Part, `##` as Chapter, `###` as Section.
Log this decision in `DONE.md`.

### If heading levels are inconsistent:
Use the most frequently occurring top-level heading pattern as "Chapter" level.
Group orphaned sub-sections under the nearest preceding higher-level heading.
Log each such grouping decision in `DONE.md`.

---

## PHASE 2 — Plan the Directory Structure

Before creating any files, write the full planned structure to `STRUCTURE_PLAN.md`.

### Naming conventions (strictly follow these):
- All directory and file names: **lowercase snake_case**
- Replace spaces and punctuation with underscores
- Zero-pad numbers: `01_`, `02_`, ... `09_`, `10_`, `11_`
- Keep names concise (3–6 words max)

### Reserved directories:
| Content type | Directory name |
|---|---|
| Preface, Foreword, Introduction, Acknowledgements | `00_frontmatter/` |
| Main content parts/chapters | `01_partname/`, `02_partname/`, etc. |
| Appendices, Bibliography, References, Index, Glossary | `99_appendices/` |

### Hierarchy rules:
- If the book has **Parts containing Chapters**: `book/01_part/01_chapter/section.md`
- If the book has **only Chapters (no Parts)**: `book/01_chapter/section.md`
- If chapters have **no named sections**: one file per chapter at `book/01_chapter.md`

### STRUCTURE_PLAN.md format:
```
# Structure Plan

## Book Title
[title here]

## Hierarchy Type
[Parts > Chapters > Sections] OR [Chapters > Sections] OR [Chapters only]

## TOC Source
[Found explicit TOC] OR [Inferred from headings]

## Planned Structure
book/
├── README.md
├── 00_frontmatter/
│   ├── 01_preface.md
│   └── 02_introduction.md
├── 01_foundations/
│   ├── 01_what_is_agentic_ai/
│   │   ├── 01_definitions.md
│   │   └── 02_key_concepts.md
│   └── 02_history/
│       └── 01_origins.md
...
└── 99_appendices/
    └── 01_bibliography.md

## Section Count
Estimated [N] files
```

Do not create any `book/` files yet. Verify internally that the plan covers all TOC
entries before proceeding.

---

## PHASE 3 — Create Directories and Write Section Files

### Step 3a — Create all directories first
Run `mkdir -p` for every directory in the plan before writing any files.

### Step 3b — For each section in the plan:
1. Locate the section's heading in `raw_extracted.md` (match heading text exactly or
   fuzzily if OCR introduced minor differences)
2. Extract all content from that heading up to (but not including) the next heading
   at the same or higher level
3. Apply content rules (below)
4. Write the file with metadata header (below)

### Content length rules:
| Word count | Action |
|---|---|
| < 300 words | Merge with the NEXT section in the same chapter. Combined heading: `# Title A · Title B`. Log in DONE.md. |
| 300–3,500 words | Write as a single file (ideal range) |
| 3,500–6,000 words | Split at the nearest paragraph break after the 2,000-word mark. Files: `01_sectionname_part1.md`, `01_sectionname_part2.md`. Log in DONE.md. |
| > 6,000 words | Split into as many ~2,500-word parts as needed. Log in DONE.md. |

### Metadata header — add to the TOP of every file:
```markdown
---
title: "[Section Title]"
chapter: "[Chapter Name or Number]"
part: "[Part Name or Number — omit if book has no Parts]"
book: "[Book Title]"
author: "[Author Name(s)]"
pages: "[estimated start]–[estimated end]"
file_path: "book/01_part/01_chapter/01_section.md"
tags: []
---
```

For `pages`: estimate from content position relative to total file length
(e.g., if the section starts 40% into the file, and the book is 603 pages,
estimated start ≈ page 241). It is fine to be approximate. If truly undetectable,
write `pages: "unknown"`.

For `tags`: leave as empty list `[]` — will be filled later.

### Content cleaning rules:
- **Keep** all original text verbatim — do not summarise, paraphrase, or shorten
- **Keep** all markdown formatting: bold, italic, tables, code blocks, numbered lists
- **Keep** image placeholders: if a `[IMAGE]` or `![]()` reference appears, keep it
  as `> 🖼 [Figure: best-guess description from surrounding text]`
- **Remove** running headers/footers (repeated page titles, page numbers appearing
  as isolated lines like `\n87\n` or `\nChapter 4\n`)
- **Remove** extraction artifacts: isolated single characters, garbled OCR runs of
  symbols, lines of only dashes/dots used as page decorations

### Duplicate filename rule:
If two sections would produce the same filename, append `_a`, `_b` to disambiguate.

---

## PHASE 4 — Write the Master README

Write `book/README.md` using this structure:

```markdown
---
type: index
book: "[Book Title]"
author: "[Author]"
total_files: [N]
generated: "[today's date YYYY-MM-DD]"
---

# [Book Title] — Structured Markdown Index

> **Author:** [Author] · **Source:** PDF extraction · **Files:** [N] sections

## How to Use This Index with LLMs

- **Broad question about the book** → load `README.md` + 2–3 relevant section files
- **Deep dive on a topic** → load the full chapter directory
- **Specific lookup** → use the Quick Reference below to find the right file
- **Full book context** → load `README.md` and request sections as needed

Each section file is self-contained with a metadata header.
Total estimated tokens across all files: ~[word_count × 1.35] tokens.

---

## Contents

### 00 · Front Matter
- [Preface](./00_frontmatter/01_preface.md)
- ...

### 01 · [Part/Chapter Name]
**[One sentence describing this part's scope.]**
- [Chapter 1 — Title](./01_part/01_chapter/) — [one-line description]
  - [Section 1.1](./01_part/01_chapter/01_section.md) — [one-line description]
  - [Section 1.2](./01_part/01_chapter/02_section.md) — [one-line description]

[Continue for all parts/chapters]

### 99 · Appendices
- [Bibliography](./99_appendices/01_bibliography.md)

---

## Quick Reference — Key Topics

| Topic | File(s) |
|---|---|
| [Topic 1] | [./path/to/file.md](./path/to/file.md) |
| [Topic 2] | [./path/to/file.md](./path/to/file.md) |
| ... | ... |

Aim for 20–30 key topics drawn from the book's actual content.

---

## File Tree

[Paste or generate a full indented file tree of the book/ directory]
```

---

## PHASE 5 — Final Verification and DONE.md

### Verification checklist (run internally, log results):
- [ ] Every TOC entry has a corresponding file
- [ ] Every file has a valid YAML metadata header
- [ ] No file is > 6,000 words (if so, split it now)
- [ ] `book/README.md` links are all relative and correctly formatted
- [ ] `STRUCTURE_PLAN.md` was written before Phase 3 began

### Spot-checks:
Pick 5 section files at random. Confirm:
- Content matches the section heading
- Metadata `file_path` matches the actual file path
- No running headers/footers remain in the content

### Write DONE.md:
```markdown
# DONE — Book Structuring Task

## Summary
- **Book:** [Title]
- **Total directories created:** [N]
- **Total files created:** [N]
- **Date completed:** [YYYY-MM-DD]
- **Phases completed:** 1, 2, 3, 4, 5

## TOC Source
[Found explicit TOC on page ~X] OR [Inferred from headings]

## Hierarchy Type Used
[Parts > Chapters > Sections] / [Chapters > Sections] / [Chapters only]

## Merges (sections too short, merged with next)
- [list each merge: original titles → merged title, file path]

## Splits (sections too long, split into parts)
- [list each split: title → part1, part2 paths]

## Anomalies and Notes
- [any OCR artifacts, ambiguous headings, missing content, etc.]

## Verification
- Spot-check passed: [Yes/No — note any failures]
- All metadata headers present: [Yes/No]
- README links verified: [Yes/No]
```

---

## Autonomous Decision Rules (act on these without pausing)

| Situation | Action |
|---|---|
| No TOC found | Infer structure from headings; log it |
| Ambiguous heading level | Treat as Chapter level; log it |
| Section < 300 words | Merge with next section; log it |
| Section > 3,500 words | Split at ~2,000-word mark; log it |
| Page numbers undetectable | Write `pages: "unknown"` in metadata |
| Duplicate filename | Append `_a`, `_b` suffix |
| Foreword / Preface / Acknowledgements | Place in `00_frontmatter/` |
| Bibliography / References / Index / Glossary | Place in `99_appendices/` |
| Footnotes | Keep inline at bottom of the file they appear in |
| Running headers/footers | Remove silently |
| Garbled OCR line (symbols, random chars) | Remove silently |
| Part title page with no content | Create a directory only — no file |

## STOP and report only for these (do not guess):
- The file `raw_extracted.md` is empty or unreadable
- Fewer than 10 headings found in the entire document (possible extraction failure)
- A section contains content clearly from a different book (possible extraction error)
