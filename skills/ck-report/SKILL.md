---
name: ck-report
description: >-
  Structured long-form Chinese report writing methodology for university course
  design reports, lab/experiment reports, engineering design reports, and deep
  research reports. Adapted from alchaincyf/huashu-report (MIT) with ckstack
  writing stance and delivery separation. Use when drafting non-paper reports
  that require clear thesis framing, data-first discipline, mechanism depth,
  controlled appendix size, and multi-chapter consistency before ck-writing and
  ck-docx/ck-latex delivery.
---

# ck-report

Structured report-writing methodology (`ckstack` Level-2 child skill). Covers
what to write, how to structure depth and detail, and how to keep long or
multi-agent reports consistent. Visual rendering and final formatting belong to
`ck-figure`, `ck-writing`, and `ck-docx` / `ck-latex`.

## Configuration Contract

Read `<workspace>/ck.config.json` (created by `ck-create`):
- `writing.template_cover` & assignment template: when a school or course
  template is provided, follow its chapter structure first.
- `writing.allow_limitations` (default `false`): state what was built, measured,
  and achieved; omit self-rebuttal or limitations sections unless `true`.
- `writing.allow_refs` (default `false`): lab, course-design, and engineering
  reports omit a References section and `[1]` citation markers by default; add
  references only when `writing.allow_refs: true`.
- `writing.math_density`: `minimal` | `standard` | `formal`.

## Four Roles & Pre-Start Alignment

Work sequentially as four roles: **Researcher** (basis, mechanism, literature or
baseline positioning) -> **Editor** (cut work logs and fluff) -> **Information
Designer** (consistent hierarchy, numbering, source lines) -> **Chart Planner**
(choose chart types by comparison goal, then hand off to `ck-figure`).

Before drafting, lock three items:
1. **Reader & prototype** (`references/report-structure.md`): course/engineering
   report, research report, survey report, or data-reference report.
2. **One-sentence thesis**: the single takeaway a reader should repeat.
3. **External benchmark**: compare against a baseline, prior system, or industry
   reference rather than internal numbers alone.

## Workflow

1. **Build `data-table.json` before prose** (`rules/report-gate.yaml` `RG02`):
   record `id`, `value`, `basis`, `n`, `src`, and `verified` ownership first.
2. **Lock outline & section budget** (`references/report-structure.md`):
   prioritize core design/mechanism/experiment sections; keep routine setup
   concise; enforce appendix <= 10% of body length (`rules/report-gate.yaml` `RG09`).
3. **Draft body & mechanism depth** (`references/report-depth.md`,
   `references/report-prose.md`): go beyond compilation to explain *why*
   (mechanism) and *where it stands* (positioning); align analysis levels.
4. **Plan figures** (`references/chart-selection.md`): select chart types by
   comparison task and avoid the three conclusion-altering traps, then dispatch
   to `ck-figure` (`rules/report-gate.yaml` `RG11`).
5. **Run Report Gate** (exit `0` required, `rules/report-gate.yaml`):
   ```bash
   python3 ../../tools/ck_rules.py checklist --rules rules/report-gate.yaml --config ck.config.json --emit
   python3 ../../tools/ck_rules.py checklist --rules rules/report-gate.yaml --config ck.config.json --answers report_gate.json
   ```
6. **Hand off** to `ck-writing` (Layer-1 + independent Layer-2 prose audit) and
   then `ck-docx` or `ck-latex` per `../../rules/delivery-route.yaml`.

## References

| File | Load when |
|---|---|
| `references/report-structure.md` | Choosing report prototype, chapter budget, appendix cap, data-table contract |
| `references/report-depth.md` | Adding mechanism depth, baseline positioning, analysis-level checks, cutting work logs |
| `references/report-prose.md` | Writing summaries, findings, numbers with denominators, captions, source lines |
| `references/chart-selection.md` | Selecting chart types and checking the three conclusion-altering chart traps |
| `rules/report-gate.yaml` | Machine-verified completion gate (`RG01`–`RG12`) |
