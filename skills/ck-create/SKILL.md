---
name: ck-create
description: >-
  Top-level orchestrator for ckstack. Collects creator preferences once into
  ck.config.json (task track, delivery format, host-discovered agent models,
  pluggable image-generation and overlay tools, fonts, template cover, and
  limitations policy), routes via four orthogonal rule tables, and enforces
  five stage gates across Level-2 skills. Use when starting any report, paper,
  figure, polish, rebuttal, or research workflow in ckstack.
---

# ck-create

Level-1 orchestrator for `ckstack`. Collect preferences once, route via
`../../tools/ck_rules.py`, and enforce Gate 0–4 via `../../rules/create-gates.yaml`.

## Gate 0: Probe Host, Configure Once, Run Four Routes

1. **Probe host runtime**: detect available model IDs, built-in image
   generation (`env.has_builtin_image_gen`), browser/computer-use capability
   (`env.has_browser_agent`), image API availability (`env.has_image_api`),
   local vector renderer (`env.figure_renderer`), and LaTeX compiler (if needed).
2. **Collect preferences once** (never repeat in child skills; never hardcode
   tools or model IDs per `../../rules/no-forced-tools.yaml`):
   - Task intent (`course-report`/`lab-report`/`tech-report`/`research-report`/
     `paper`/`polish`/`rebuttal`/`prototype`/`topic-selection`), template path,
     and desired delivery format.
   - **Models**: show the host's current `agents.available_models` list and let
     the user choose `primary_model` and `subagents.{prose_auditor,
     visual_auditor, presubmit_reviewer, worker}` (default `inherit`) plus
     `parallel_workers`.
   - **Figures**: `figure.mode` (`generate`/`reconstruct`/`advice`/`none`),
     `figure.image_generator.{mode, target, model, credential_env}`
     (`builtin`/`browser`/`api`/`manual`), and `figure.overlay.{mode, target}`.
   - **Writing stance**: `writing.template_cover`, `writing.allow_limitations`
     (default `false`), `writing.allow_abstract`, `writing.allow_refs`,
     `writing.math_density` (`minimal`/`standard`/`formal`), and `fonts`.
3. **Persist `<workspace>/ck.config.json`**:
   ```bash
   python3 scripts/init_config.py <workspace>/ck.config.json --available-models "<m1,m2>" ...
   ```
4. **Execute orthogonal routes** (`../../rules/workflow-route.yaml`,
   `../../rules/figure-route.yaml`, `../../rules/delivery-route.yaml`):
   ```bash
   python3 ../../tools/ck_rules.py route --rules ../../rules/workflow-route.yaml --facts facts.json
   python3 ../../tools/ck_rules.py route --rules ../../rules/figure-route.yaml --facts facts.json
   python3 ../../tools/ck_rules.py route --rules ../../rules/delivery-route.yaml --facts facts.json
   ```
   Replace `"figures"` and `"delivery"` placeholders in `workflow-route` stages
   with the resolved skills.

## Gate 1–4 Execution & Subagent Dispatch

- **Gate 1 (Skeleton & Evidence)**: run the track's entry skill (`ck-report`
  `data-table.json` + template outline; `ck-tech-paper`/`ck-bench-paper`; or
  `ck-research-survey` -> `ck-idea`, stopping before `ck-writing`).
- **Gate 2 (Content & Figures)**: run content skill (`ck-report`, `ck-intro` +
  `ck-paper:draft`, `ck-paper:polish`, or `ck-rebuttal`) and resolved figure
  skill (`ck-figure`, `ck-figure-reconstruct`, or `ck-figure-advice`). Parallel
  workers use `../../rules/agent-dispatch.yaml` (`parallel-worker`) with disjoint file
  ownership; only the main orchestrator merges and declares pass.
- **Gate 3 (Prose & Pre-Submit)**: run `ck-writing` Layer-1 lint and independent
  read-only Layer-2 `prose_auditor` (`../../rules/agent-dispatch.yaml`,
  `../../rules/prose-review.yaml` with `require_reviewer: true`). On `paper` tracks,
  add independent `ck-presubmit`.
- **Gate 4 (Delivery & Visual Audit)**: run `ck-docx` or `ck-latex`, plus
  independent read-only `visual_auditor` (`../../rules/agent-dispatch.yaml`) on
  rendered pages and final figures.
- **Final Sign-Off** (exit `0` required, `../../rules/create-gates.yaml`):
  ```bash
  python3 ../../tools/ck_rules.py checklist --rules ../../rules/create-gates.yaml --config ck.config.json --answers create_gates.json
  ```
