---
name: ck-create
description: >-
  Top-level orchestrator for ckstack. Collects creator preferences once into
  ck_config.json (image model backend, professional overlay tool, fonts,
  template cover, limitations policy), then dispatches child skills ck-figure
  and ck-writing without repeating configuration questions.
---

# ck-create

Top-level entry point for `ckstack` report and figure creation.

## Two-Level Architecture

```text
ck-create (Level 1: Entry & Shared Config -> ck_config.json)
├── ck-figure  (Level 2: Dual-prompt clean-bg + labeled-ref -> draw.io/PPTX CJK & math overlay)
└── ck-writing (Level 2: OOXML format lint + Layer-2 independent anti-defensive review + UTF-8 zip)
```

## Step 1: Collect Configuration Once (Mandatory First Step)

Before invoking any child skill, confirm these 5 settings with the creator (skip any already specified in the prompt):

1. **生图模型 (`image_backend`)**: `native-image-gen` / `nano-banana` / `arkcli-seedream` / `drawio-pure-vector`
2. **中文字体与公式排版软件 (`overlay_tool`)**: `drawio`（默认，Visio 级可编辑 + LaTeX 数学渲染）/ `pptx` / `svg`
3. **视觉风格 (`style_preset`)**: `cvpr-morandi`（默认）/ `pastel-airy-ui` / `classic-technical` / 提供参考图路径
4. **模板封面 (`template_cover`)**: 是否基于官方/参考模板封面（有则沿用，自动开启 `--skip-cover-check`）
5. **写作边界 (`allow_limitations` / `allow_abstract` / `allow_refs`)**: 默认全部 `false`（只写做了什么与优势，不写劣势、摘要、参考文献）

Persist the confirmed choices into `<workspace>/ck_config.json`:

```bash
python3 scripts/init_config.py <workspace>/ck_config.json \
  --image-backend <backend> \
  --overlay-tool drawio \
  --style-preset cvpr-morandi
```

## Step 2: Dispatch Level-2 Child Skills

- **Need diagrams/figures**: Pass `<workspace>/ck_config.json` to `../ck-figure/SKILL.md`. Do NOT let `ck-figure` ask for models or re-pick styles.
- **Need Word (`.docx`) report / lint / packaging**: Pass `<workspace>/ck_config.json` to `../ck-writing/SKILL.md`. Run `lint_docx.py --extract-text`, spawn the independent read-only anti-defensive reviewer subagent, run `render_pages.py` visual QA, and package with `pack_utf8_zip.py --verify`.
