# NOTICE

ckstack contains original work and adapted third-party work. Licenses apply per directory.

## Original ckstack work

`skills/ck-create`, `skills/ck-figure`, `skills/ck-writing`, `skills/ck-docx`, `skills/ck-latex`,
`rules/delivery-route.yaml`, `rules/workflow-route.yaml`, `rules/figure-route.yaml`,
`rules/agent-dispatch.yaml`, `rules/create-gates.yaml`, `rules/prose-defensive.yaml`,
`rules/no-forced-tools.yaml`, `rules/skill-structure.yaml`, `tools/ck_rules.py`, `tools/check_rules.py`.
`skills/ck-figure` additionally carries its own upstream notice in `LICENSE-UPSTREAM.md`.

## Adapted from alchaincyf/huashu-report

- Source: https://github.com/alchaincyf/huashu-report
- Copyright (c) 2026 alchaincyf
- License: MIT License. Full text: `skills/ck-report/LICENSE-UPSTREAM.md`.
- Adapted path: `skills/ck-report` (`references/report-depth.md`, `references/report-structure.md`,
  `references/report-prose.md`, `references/chart-selection.md`, and `rules/report-gate.yaml`).
- Changes made: stripped HTML/CSS/Playwright rendering pipeline, Python SVG chart library,
  arXiv paper & popular-science modules, author promotion, and corpus JSON; aligned limitations
  stance with `ck.config.json` (`writing.allow_limitations: false` by default).

## Adapted from HKUSTDial/Supervisor-Skills

- Source: https://github.com/HKUSTDial/Supervisor-Skills (snapshot of the default branch, imported 2026-12-24)
- Copyright (c) 2026 Yuyu Luo (methodology) and contributors
- License: Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0),
  https://creativecommons.org/licenses/by-nc-sa/4.0/ . Full text: `docs/upstream/supervisor/LICENSE`.
- These adapted materials remain under CC BY-NC-SA 4.0: non-commercial use only, with attribution,
  and adaptations must be shared under the same license. The licensor does not endorse ckstack.

| ckstack path | Upstream path |
|---|---|
| `skills/ck-presubmit` | `skills/pre-submission-reviewer` |
| `skills/ck-paper` | `skills/paper-writer` + `skills/paper-polish` (merged) |
| `skills/ck-intro` | `skills/intro-drafter` |
| `skills/ck-tech-paper` | `skills/tech-paper-template` |
| `skills/ck-bench-paper` | `skills/benchmark-paper-template` |
| `skills/ck-figure-advice` | `skills/figure-designer` |
| `skills/ck-figure-reconstruct` | `others/drawio-reconstruction` |
| `skills/ck-research-survey` | `skills/deep-research` |
| `skills/ck-idea` | `skills/idea-evaluator` |
| `skills/ck-rebuttal` | `others/rebuttal-guidance` |
| `skills/ck-vibe` | `skills/vibe-research-workflow` |
| `rules/prose-ai-tone.yaml` | `skills/paper-polish/references/ai-tone-guardrails.md`, `skills/pre-submission-reviewer/references/forbidden-patterns.md` |
| `rules/prose-review.yaml` (partly) | `skills/paper-writer/references/evidence-discipline.md`, paper-writer red flags, `ai-tone-guardrails.md` |
| `rules/latex-forbidden.yaml` | `skills/pre-submission-reviewer/references/latex-rules.md` |
| `tools/lint_skills.py` | `scripts/lint_skills.py`, `scripts/check_shared_sync.py` (rewritten) |
| `docs/upstream/supervisor/handbook`, `handbook-en`, `assets` | `handbook`, `handbook-en`, `assets` |

### Changes made

- Renamed every skill to the `ck-*` prefix and rewrote all cross-references; upstream skill names no longer resolve.
- Replaced each `SKILL.md` with a compact entry (inputs, steps, gates, reference table); the original body is kept as
  `references/workflow.md` (`ck-paper`: `references/draft-workflow.md` and `references/polish-workflow.md`).
- Merged `paper-writer` and `paper-polish` into `ck-paper`; removed the three duplicated reference files.
- Converted integrity gates and checklists into machine-checked rule files (`skills/*/rules/*.yaml`) executed by
  `tools/ck_rules.py`; converted vocabulary and LaTeX rules into `rules/*.yaml` pattern files.
- Writing stance: weaknesses and Limitations sections, and hedges such as "to our knowledge", appear only when
  `ck.config.json` sets `writing.allow_limitations` to true. Edited `ai-tone-guardrails.md`, `polish-workflow.md`,
  `checklist.md` (ck-bench-paper) and `fatal-flaws.md` (ck-idea) accordingly.
- Tool choices are read from `ck.config.json`; no skill mandates a specific tool (`rules/no-forced-tools.yaml`).
- Not imported: README files, WeChat QR codes and promotional images, `handbook/01_Preliminary/*.pdf`,
  `others/drawio-reconstruction/agents/` (runtime-specific invocation config).
- Handbook content is unchanged.
