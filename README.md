# ckstack

Tool-first two-level Agent Skills stack (`ck-*`).

## Two-Level Architecture

```text
ckstack/
├── schema/
│   └── ck_config.schema.json          # Shared run config (model, overlay tool, fonts, writing flags)
└── skills/
    ├── ck-create/                     # Level 1: Entry orchestrator (asks creator config once)
    │   ├── SKILL.md
    │   └── scripts/init_config.py
    ├── ck-figure/                     # Level 2: Decoupled dual-prompt figure gen + draw.io/PPTX CJK & LaTeX overlay
    │   ├── SKILL.md
    │   ├── references/                # Curated palettes, styles, previews & icons (from academic-figure-skills)
    │   └── scripts/
    │       ├── compile_dual_prompts.py
    │       ├── compose_drawio.py
    │       ├── pick_font.py
    │       ├── layout_guard.py
    │       ├── compose_pptx.py
    │       └── compose_svg.py
    └── ck-writing/                    # Level 2: OOXML format lint + two-layer anti-defensive audit + UTF-8 zip
        ├── SKILL.md
        └── scripts/
            ├── lint_docx.py
            ├── lint_sql.py
            ├── pack_utf8_zip.py
            └── render_pages.py
```

## Design Principles

1. **Single Config Entry (`ck-create`)**: Ask the creator once at startup (image model backend, professional overlay tool, visual style, template cover, limitations policy) and save to `ck_config.json`. Child skills consume `ck_config.json` and never hardcode models.
2. **Decoupled Chinese Figures (`ck-figure`)**: Never ask image generation models to draw dense Chinese characters or math formulas. Compile two sub-prompts (`prompt_clean.txt` for a 100% text-free canvas + `prompt_labeled.txt` for a slot-marked placement blueprint), then overlay native CJK fonts and LaTeX math in `draw.io Desktop` (or PowerPoint/SVG).
3. **Tool-First Format & Anti-Defensive Writing (`ck-writing`)**: Enforce OOXML typography, monochrome three-line tables, double-sided page numbers, comment-free SQL, and UTF-8 zip packaging via Python CLI tools, paired with an independent read-only subagent that strips scope-shrinking disclaimers and unsolicited weaknesses.

## Install

```bash
git clone https://github.com/coolkid141222/ckstack.git /tmp/ckstack
cp -R /tmp/ckstack/skills/* ~/.agents/skills/
```
