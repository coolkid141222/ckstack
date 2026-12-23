---
name: ck-figure
description: >-
  Decoupled two-prompt academic and report figure generator with vector text
  and LaTeX formula overlay (adapted from academic-figure-skills, MIT). Reads
  pluggable image-generator, overlay, and font settings from ck.config.json.
  Use when generating new architecture, workflow, or mechanism figures that
  require a text-free visual canvas plus crisp Chinese typography and math.
---

# ck-figure

Decoupled figure pipeline (`ckstack` Level-2 child skill). Separates visual
canvas generation from vector Chinese typography and math formulas. Tool and
model choices are read strictly from `ck.config.json` (`../../rules/no-forced-tools.yaml`).

## Configuration Contract

Read `<workspace>/ck.config.json` and `../../rules/figure-route.yaml`:
- `figure.image_generator`: `{mode: builtin|browser|api|manual, target, model, credential_env}`
- `figure.overlay`: `{mode: vector-editor|slides|svg, target}`
- `figure.style_preset` & `fonts.figure_cn`

Curated references (from `Azhi-ss/academic-figure-skills`, MIT):
- `references/palettes.md`, `references/style-catalog.md`, `references/architecture-icons.md`, `references/styles/`, `references/previews/`

## Tools

| Tool | Purpose | Command |
|---|---|---|
| [compile_dual_prompts.py](./scripts/compile_dual_prompts.py) | Emit Sub-Prompt A (text-free), Sub-Prompt B (slot IDs), `layout_skeleton.json` | `python3 scripts/compile_dual_prompts.py <plan.json> <out_dir> --config ck.config.json` |
| [layout_guard.py](./scripts/layout_guard.py) | Check label overlap & overflow | `python3 scripts/layout_guard.py <clean_bg.png> <layout.json> --strict` |
| [compose_drawio.py](./scripts/compose_drawio.py) | Vector-editor overlay (`.drawio` + PNG export) | `python3 scripts/compose_drawio.py <layout.json> <out.drawio> --export-png <out.png>` |
| [compose_pptx.py](./scripts/compose_pptx.py) | Editable slides overlay (`.pptx`) | `python3 scripts/compose_pptx.py <layout.json> <out.pptx>` |
| [compose_svg.py](./scripts/compose_svg.py) | Layered SVG overlay (`.svg`) | `python3 scripts/compose_svg.py <layout.json> <out.svg>` |
| [pick_font.py](./scripts/pick_font.py) | Pick installed CJK/Latin font family | `python3 scripts/pick_font.py --style technical --cjk` |

## Workflow

1. **Compile Dual Sub-Prompts**: run `compile_dual_prompts.py` on
   `figure_plan.json` to emit `prompt_clean.txt`, `prompt_labeled.txt` (slot
   IDs `Z*`/`N*`/`F*`), and `layout_skeleton.json`.
2. **Generate Visual Pair** per `../../rules/figure-route.yaml` (`generator_mode`):
   - `builtin` / `browser` / `api`: produce `run/clean_bg.*` (text-free) and
     `run/ref_labeled.*` (matching dimensions). In `browser` mode, pause for
     user login/CAPTCHA or degrade to `manual`; gate evidence requires real
     saved file paths (`../../rules/create-gates.yaml`).
   - `manual`: save both prompt files and wait for the user to supply
     `clean_bg` and `ref_labeled`.
3. **Align & Guard Layout**: map slot coordinates (`source_bbox` + `{x,y,w,h}`)
   into `run/layout.json` and run `layout_guard.py run/clean_bg.png run/layout.json --strict`.
4. **Vector Text & Math Overlay**: dispatch according to `figure.overlay.mode`
   (`vector-editor` -> `compose_drawio.py`, `slides` -> `compose_pptx.py`,
   `svg` -> `compose_svg.py`) with zero top/bottom titles, captions, or footnotes
   inside the image (keep only strictly necessary in-graphic labels).
5. **Independent Visual Audit** (`../../rules/agent-dispatch.yaml` `visual-audit`):
   verify `clean_bg` is text-free, dimensions match, and final rendered PNG has
   zero overlap, crisp CJK typography, and accurate formulas.
