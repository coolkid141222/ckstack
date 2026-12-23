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

## Rules, Tools and Delivery Routing

| Path | Purpose |
|---|---|
| `rules/delivery-route.yaml` | Picks the pipeline: explicit format > `.docx` template (Word) > `.tex` template (LaTeX) > PDF without template (LaTeX) > ask |
| `rules/prose-defensive.yaml` | Defensive prose, scope shrinking, unsolicited weaknesses (gated by `writing.allow_limitations`) |
| `rules/prose-ai-tone.yaml` | AI-tone vocabulary, inflated claims, filler |
| `rules/prose-review.yaml` | Semantic checklist answered by the independent reviewer subagent; evidence must cite locations |
| `rules/latex-forbidden.yaml` | LaTeX source rules |
| `rules/no-forced-tools.yaml` | Skills never mandate a specific tool or model |
| `rules/skill-structure.yaml` | Second-level layout: `SKILL.md`, `rules/`, `scripts/`, `references/`, optional `assets/`, `examples/`, `LICENSE` |
| `tools/ck_rules.py` | Rule engine: `lint` (patterns), `checklist` (emit/validate answers), `route` (decision tables) |
| `tools/lint_skills.py`, `tools/check_rules.py` | CI gates for skill structure and rule files |

```bash
python3 tools/ck_rules.py route --rules rules/delivery-route.yaml --facts facts.json
python3 tools/check_rules.py && python3 tools/lint_skills.py
```

## Additional Skills

| Skill | Purpose | License |
|---|---|---|
| `ck-latex` | LaTeX backend: fallback template from config fonts, engine detection, source/structure/log gates | ckstack |
| `ck-presubmit` | Five-dimension pre-submission review | CC BY-NC-SA 4.0 (adapted) |
| `ck-paper` | Draft and polish paper prose (merged writer + polish) | CC BY-NC-SA 4.0 (adapted) |
| `ck-intro` | Six-paragraph Introduction drafting | CC BY-NC-SA 4.0 (adapted) |
| `ck-tech-paper` | Technical paper skeleton and consistency checks | CC BY-NC-SA 4.0 (adapted) |
| `ck-bench-paper` | Benchmark paper five-pillar structure | CC BY-NC-SA 4.0 (adapted) |
| `ck-figure-advice` | Design advice for paper figures | CC BY-NC-SA 4.0 (adapted) |
| `ck-figure-reconstruct` | Reference image to editable `.drawio` | CC BY-NC-SA 4.0 (adapted) |
| `ck-research-survey` | Survey-grade literature research | CC BY-NC-SA 4.0 (adapted) |
| `ck-idea` | Research idea evaluation | CC BY-NC-SA 4.0 (adapted) |
| `ck-rebuttal` | Rebuttal guidance per reviewer mindset | CC BY-NC-SA 4.0 (adapted) |
| `ck-vibe` | AI-assisted research workflow rules | CC BY-NC-SA 4.0 (adapted) |

Adapted skills come from HKUSTDial/Supervisor-Skills; see `NOTICE.md`. Skills call `../../tools/ck_rules.py` and
`../../rules/*.yaml`, so install by linking from a full clone instead of copying single folders:

```bash
git clone https://github.com/coolkid141222/ckstack.git ~/ckstack
for d in ~/ckstack/skills/*/; do ln -sfn "$d" ~/.agents/skills/"$(basename "$d")"; done
```
