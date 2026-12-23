---
name: ck-writing
description: >-
  Tool-first format linter, anti-defensive prose auditor (regex + independent
  reviewer subagent), and UTF-8 packaging toolkit for Chinese Word (.docx)
  reports. Part of ckstack. Use when building, auditing, or submitting Chinese
  .docx reports, checking OOXML fonts/headers/three-line tables/pagination,
  stripping defensive/scope-shrinking/unsolicited-weakness prose, linting
  comment-free SQL, or packaging cross-platform UTF-8 zips.
---

# ck-writing

Tool-first format & anti-defensive writing toolkit (`ckstack`). Enforce format
and prose gates via executable Python tools + an independent reviewer subagent.

## Tools

| Tool | Purpose | Command |
|---|---|---|
| [lint_docx.py](./scripts/lint_docx.py) | OOXML format + Layer-1 defensive-prose lint + text export | `python3 scripts/lint_docx.py <report.docx>` |
| [lint_sql.py](./scripts/lint_sql.py) | Comment-free & uppercase SQL linter | `python3 scripts/lint_sql.py <sql_dir_or_file>` |
| [pack_utf8_zip.py](./scripts/pack_utf8_zip.py) | Zero-mojibake UTF-8 submission `.zip` | `python3 scripts/pack_utf8_zip.py <out.zip> <paths...>` |
| [render_pages.py](./scripts/render_pages.py) | Export `.docx` to PDF/PNG for visual QA | `python3 scripts/render_pages.py <report.docx> <out_dir>` |

## Workflow

1. **Layer-1 Format & Regex Lint** (must exit `0`):
   ```bash
   python3 scripts/lint_docx.py report.docx --extract-text /tmp/report_plain.txt
   ```
   Optional flags: `--allow-color`, `--allow-abstract`, `--allow-refs`, `--allow-limitations`, `--skip-cover-check`, `--fonts "..."`, `--json`.
2. **Layer-2 Independent Anti-Defensive & Quality Subagent Audit** (mandatory):
   - Launch a **fresh, read-only subagent** (zero authoring history) with `/tmp/report_plain.txt` and direct references ported verbatim from `HKUSTDial/Supervisor-Skills` (`./references/ai-tone-guardrails.md`, `./references/forbidden-patterns.md`, `./references/evidence-discipline.md`, `./references/prose-delivery.md`).
   - Flag EVERY sentence violating:
     1. **Writing what was NOT done / scope-shrinking / disclaimers** (`不声称`, `不包括`, `不涵盖`, `仅作演示`, `不保证`, responsibility dodging);
     2. **Unsolicited weaknesses, limitations, or self-deprecation** (default: **highlight strengths and what was built; NEVER write weaknesses/limitations unless the author explicitly requested them** — overrides upstream limitation reminders);
     3. **Ported HKUST writing guardrails**: AI-tone signals, inflated claims without L1 evidence, fabricated specifics, placeholder tags, or internal scaffolding leakage.
   - Require output rows: `Location | Original Quote | Issue Type | Direct Positive Rewrite`. Fix every flagged item and re-run Step 1.
3. **Visual Page Spot-Check**:
   ```bash
   python3 scripts/render_pages.py report.docx /tmp/docx_pages
   ```
   Inspect cover, TOC, multi-row tables, code blocks, and figures for font fallback, cell clipping, or orphan page breaks.
4. **SQL Lint & UTF-8 Packaging** (when submitting code/zips):
   ```bash
   python3 scripts/lint_sql.py ./sql
   python3 scripts/pack_utf8_zip.py submission.zip report.docx sql figures --verify
   ```

## Hard Rules

- **Cover / Template**: When a reference template (`.docx`/`.pdf`) is provided, preserve or mirror the template's cover directly instead of inventing a new cover (`--skip-cover-check` if preserving an official cover's styling/breaks).
- **Format**: Pure monochrome (`#000000` three-line tables `1.5pt`/`0.75pt`, no vertical lines, `tblHeader`, `cantSplit`, body `vAlign="top"`), split CJK vs Latin/digit runs (`Songti SC`/`Heiti SC` + `Times New Roman`), explicit `<w:rFonts>` on every header/footer/`PAGE` run, double-sided odd/even headers & outer-edge page numbers, centered H1/captions/figures, zero blank pages, zero Markdown syntax or `▪`/`•`/`●` bullet dots.
- **Diagrams**: Never draw diagrams with Python (`matplotlib`/`Pillow`); use professional vector software (`draw.io`/Visio) with zero text above/below inside the PNG.
- **Writing Stance (No Content Prescription Beyond Anti-Defensive)**: State what was built and its strengths directly. Never volunteer what was not done, never shrink scope defensively, and never list weaknesses/limitations unless the author explicitly asks for them.
