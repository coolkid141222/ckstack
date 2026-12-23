---
name: ck-docx
description: >-
  Tool-first Word (.docx) OOXML format linter, page renderer, SQL linter, and
  cross-platform UTF-8 zip packager for Chinese reports. Part of ckstack. Use
  when building, auditing, visually inspecting, or packaging Chinese .docx
  reports for delivery after prose passes ck-writing.
---

# ck-docx

Word (`.docx`) formatting, visual verification, SQL linting, and UTF-8
submission packaging (`ckstack` Level-2 delivery skill). Prose quality and
anti-defensive auditing live in `ck-writing`.

## Tools

| Tool | Purpose | Command |
|---|---|---|
| [lint_docx.py](./scripts/lint_docx.py) | OOXML format lint (`F01`–`F11`) + `[P#]` / `[T#R#C#]` text export for `ck-writing` | `python3 scripts/lint_docx.py <report.docx> --extract-text <plain.txt>` |
| [render_pages.py](./scripts/render_pages.py) | Render `.docx` pages to PNG for visual QA | `python3 scripts/render_pages.py <report.docx> <out_dir>` |
| [lint_sql.py](./scripts/lint_sql.py) | Comment-free & uppercase SQL linter | `python3 scripts/lint_sql.py <sql_dir_or_file>` |
| [pack_utf8_zip.py](./scripts/pack_utf8_zip.py) | Zero-mojibake UTF-8 submission `.zip` | `python3 scripts/pack_utf8_zip.py <out.zip> <paths...> --verify` |

## Workflow

1. **OOXML Format Lint & Text Export** (exit `0` required):
   ```bash
   python3 scripts/lint_docx.py report.docx --extract-text report_plain.txt
   ```
   Preserve the `[P#]` and `[T#R#C#]` location tags in `report_plain.txt` for
   `ck-writing` (`../../rules/prose-review.yaml`).
   Optional flags mapped from `ck.config.json`:
   - `--skip-cover-check` when preserving an official template cover (`writing.template_cover`)
   - `--allow-color`, `--allow-abstract`, `--allow-refs`, `--allow-chapter-summary`, `--single-sided`, `--fonts "..."`, `--json`
2. **Independent Visual Page Audit** (`../../rules/agent-dispatch.yaml`):
   ```bash
   python3 scripts/render_pages.py report.docx ./docx_pages
   ```
   Query `../../rules/agent-dispatch.yaml` with `{"check": "visual-audit"}` and
   dispatch an independent read-only subagent (`agents.subagents.visual_auditor`)
   to inspect rendered pages for font fallback, table cell clipping, overflow,
   orphan headings, blank pages, and figure clarity.
3. **SQL Lint & UTF-8 Packaging** (when code or submission archives are needed):
   ```bash
   python3 scripts/lint_sql.py ./sql
   python3 scripts/pack_utf8_zip.py submission.zip report.docx sql figures --verify
   ```

## Format Contract

- **Template Cover**: when a reference template is supplied, preserve or mirror
  its cover rather than inventing a new one (`--skip-cover-check`).
- **Typography & Tables**: monochrome `#000000` three-line tables (`1.5pt`/`0.75pt`,
  no vertical borders, `tblHeader`, `cantSplit`, body `vAlign="top"`), split CJK
  and Latin/digit runs using fonts from `ck.config.json`, explicit `<w:rFonts>`
  on header/footer/`PAGE` runs, odd/even double-sided headers & outer-edge page
  numbers, centered H1/captions/figures, zero blank pages, zero Markdown syntax
  or `▪`/`•`/`●` bullet dots.
- **Figures**: embed final figures with **zero top/bottom titles, subtitles,
  captions, footnotes, or removable text inside the image** (data plots keep
  only essential axis labels, units, ticks, and minimal legend/values); place
  all figure numbering, titles, and source/N notes in centered Word captions.
