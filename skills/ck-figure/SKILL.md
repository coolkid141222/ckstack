---
name: ck-figure
description: >-
  Decoupled two-prompt academic figure generator and professional vector text/formula
  compositor (forked & refactored from academic-figure-skills). Reads model/tool/font
  settings from ck_config.json: generates a 100% text-free clean visual canvas plus a
  labeled placement reference, then overlays crisp Chinese fonts and native LaTeX math
  formulas using draw.io Desktop (or PPTX/SVG).
---

# ck-figure

Decoupled academic figure pipeline (`ckstack` Level-2 child skill). Never let an
AI image model render dense Chinese characters or math formulas — split visual
generation from professional vector typography.

## Configuration Contract

Always read `<workspace>/ck_config.json` (created by `ck-create`):
- `image_backend`: which image generator to call (never hardcode a model inside this skill)
- `overlay_tool`: `drawio` (default) | `pptx` | `svg`
- `style_preset` & `fonts.figure_cn`: palette/style and CJK font family

Curated upstream references (from `Azhi-ss/academic-figure-skills`, MIT):
- Palettes & styles: `./references/palettes.md`, `./references/style-catalog.md`, `./references/styles/`, `./references/previews/`
- Semantic icons: `./references/architecture-icons.md`

## Tools

| Tool | Purpose | Command |
|---|---|---|
| [compile_dual_prompts.py](./scripts/compile_dual_prompts.py) | Compile plan JSON into Sub-Prompt A (text-free clean bg) + Sub-Prompt B (labeled ref) + `layout_skeleton.json` | `python3 scripts/compile_dual_prompts.py <plan.json> <out_dir> --config <ck_config.json>` |
| [compose_drawio.py](./scripts/compose_drawio.py) | Lock `clean_bg.png` as background layer, overlay CJK text + LaTeX math in native `.drawio`, export 3x PNG | `python3 scripts/compose_drawio.py <layout.json> <out.drawio> --export-png <out.png>` |
| [pick_font.py](./scripts/pick_font.py) | Pick installed CJK/Latin font family | `python3 scripts/pick_font.py --style technical --cjk` |
| [layout_guard.py](./scripts/layout_guard.py) | Check text-box overlap & overflow | `python3 scripts/layout_guard.py <clean_bg.png> <layout.json> --strict` |
| [compose_pptx.py](./scripts/compose_pptx.py) | Optional editable PowerPoint export | `python3 scripts/compose_pptx.py <layout.json> <out.pptx>` |
| [compose_svg.py](./scripts/compose_svg.py) | Optional layered SVG export | `python3 scripts/compose_svg.py <layout.json> <out.svg>` |

## Workflow (Two-Prompt Decoupled Pipeline)

1. **Compile Dual Sub-Prompts** from `<run>/figure_plan.json`:
   ```bash
   python3 scripts/compile_dual_prompts.py figure_plan.json ./run --config ck_config.json
   ```
   Outputs:
   - `run/prompt_clean.txt` (**Sub-Prompt A — Clean Canvas**: strict zero-text, zero-Chinese, zero-formula visual architecture with generous empty interior padding inside every container/card)
   - `run/prompt_labeled.txt` (**Sub-Prompt B — Labeled Reference Map**: identical layout with short ASCII slot IDs `Z1`/`Z2` (zones), `N1`/`N2` (nodes), `F1` (formulas) showing exact placement of every label/formula)
   - `run/layout_skeleton.json` (pre-populated Chinese text & LaTeX formula entries mapped to slot IDs)
2. **Generate Visual Pair** using `ck_config.json`'s `image_backend`:
   - If `image_backend == "drawio-pure-vector"`: build pure `.drawio` vector diagram directly (skip raster step).
   - Otherwise, call the configured `image_backend` twice:
     - Generate `run/clean_bg.png` from `prompt_clean.txt` (**MUST contain ZERO text/glyphs**).
     - Generate `run/ref_labeled.png` from `prompt_labeled.txt` (using `clean_bg.png` as structural reference when the backend supports image-to-image).
3. **Align Coordinates & Validate Layout**:
   - Inspect `run/ref_labeled.png` + `run/clean_bg.png`, fill exact fractional `{x, y, w, h}` coordinates (and `source_bbox`) into `run/layout.json`, and run:
     ```bash
     python3 scripts/layout_guard.py run/clean_bg.png run/layout.json --strict
     ```
4. **Professional Software Text & Formula Overlay**:
   - Default (`overlay_tool == "drawio"`):
     ```bash
     python3 scripts/compose_drawio.py run/layout.json run/figure.drawio --export-png run/figure.png
     ```
     Produces editable `figure.drawio` (locked `clean_bg.png` + crisp native CJK text + native LaTeX math `$$...$$`) and 3x Retina `figure.png` with **zero text above or below the graphic**.
   - Optional: run `compose_pptx.py` or `compose_svg.py` when `overlay_tool` is `pptx` / `svg`.
5. **Visual QA**: Inspect `run/figure.png` at full resolution — verify zero overlapping boxes, crisp Chinese typography, accurate math formulas, and zero external top/bottom titles.
