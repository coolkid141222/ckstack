---
name: ck-latex
description: >-
  LaTeX backend for ckstack when the delivery route selects PDF from LaTeX:
  renders a fallback template from ck.config.json fonts, builds with whatever
  engine the runtime provides, and gates on source lint, structural checks and
  compile-log rules. Use when ck-create routes delivery.format to pdf with
  pipeline ck-latex, or when the user supplies a .tex/.cls template.
---

# ck-latex

LaTeX pipeline: template, build, and rule gates. No engine is mandated; `scripts/build_tex.py` detects what exists.
Paths below are relative to this skill directory.

## Inputs

- `ck.config.json`: `delivery.format`, `fonts`, `writing.*`, optional `latex.engine`.
- The assignment's `.tex`/`.cls` template when provided; otherwise `assets/report-template.tex`.

## Steps

1. Template: keep a provided template unchanged; without one, run `python3 scripts/init_tex.py main.tex --title "..." --author "..."`.
2. Write content with `booktabs` tables, vector figures and native math (`../../rules/latex-forbidden.yaml`).
3. Lint sources: `python3 scripts/lint_tex.py main.tex [sections/*.tex]` (patterns plus `rules/latex-structure.yaml` auto items).
4. Build: `python3 scripts/build_tex.py main.tex` (`--list` shows usable engines); the log is checked against `rules/latex-log.yaml`.
5. Inspect rendered PDF pages, then answer the remaining checklist items.

## Gates (exit 0 before delivery)

```bash
python3 scripts/lint_tex.py main.tex
python3 scripts/build_tex.py main.tex
python3 ../../tools/ck_rules.py checklist --rules rules/latex-structure.yaml --emit > answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/latex-structure.yaml --answers answers.json
```

## Rules

| File | Scope |
|---|---|
| `../../rules/latex-forbidden.yaml` | Source patterns: citation/ref tildes, labels, floats, raster figures, rules in tables, em-dash |
| `rules/latex-structure.yaml` | booktabs, CJK support, config fonts, captions, referenced labels, graphics exist |
| `rules/latex-log.yaml` | Compile log: errors, undefined refs, missing glyphs, font warnings, overfull boxes |
