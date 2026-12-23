---
name: ck-writing
description: >-
  Two-layer prose quality and anti-defensive gate for ckstack reports and
  papers. Runs rule-based regex linting (prose-defensive and prose-ai-tone)
  followed by an independent read-only subagent checklist audit (prose-review).
  Use when auditing extracted Word text, Markdown, LaTeX, or rebuttal prose for
  defensive disclaimers, unsolicited weaknesses, AI-tone hedging, or
  unsupported claims.
---

# ck-writing

Pure prose quality gate (`ckstack` Level-2 child skill). Format-specific
checks live in `ck-docx` and `ck-latex`; this skill audits text only via
`tools/ck_rules.py` and an independent read-only subagent.

## Inputs

- Extracted plain text (from `ck-docx` `lint_docx.py --extract-text`, carrying
  `[P#]` / `[T#R#C#]` tags) or `.tex` / `.md` source files.
- `<workspace>/ck.config.json` (specifically `writing.allow_limitations` and
  `agents.subagents.prose_auditor`).

## Workflow

1. **Layer 1 — Pattern Lint** (exit `0` required, `../../rules/prose-defensive.yaml`,
   `../../rules/prose-ai-tone.yaml`):
   ```bash
   python3 ../../tools/ck_rules.py lint \
     --rules ../../rules/prose-defensive.yaml ../../rules/prose-ai-tone.yaml \
     --input <text_or_tex_files...> \
     --config ck.config.json
   ```
   - **Rebuttal track exception**: run on the final rebuttal response text (not
     the guidance memo) using `../../rules/prose-ai-tone.yaml` and
     `../ck-rebuttal/rules/rebuttal-tone.yaml` instead of
     `../../rules/prose-defensive.yaml`.
2. **Layer 2 — Independent Read-Only Subagent Audit** (`../../rules/agent-dispatch.yaml`,
   `../../rules/prose-review.yaml`):
   - Query `../../rules/agent-dispatch.yaml` with `{"check": "prose-review"}` to obtain
     the isolation policy, `model_key` (`agents.subagents.prose_auditor`),
     allowed inputs, and forbidden inputs (authoring history and draft notes).
   - Emit the checklist template:
     ```bash
     python3 ../../tools/ck_rules.py checklist --rules ../../rules/prose-review.yaml --config ck.config.json --emit
     ```
   - Launch a fresh, read-only subagent using the configured model. Pass only
     the allowlisted inputs. Require every non-`na` answer to cite a source
     location (`[P12]`, `[T3R2C1]`, or `file.tex:40`) and record top-level
     `reviewer` metadata (`isolation`, `model`, `context`).
   - Validate answers (exit `0` required, `../../rules/prose-review.yaml`):
     ```bash
     python3 ../../tools/ck_rules.py checklist --rules ../../rules/prose-review.yaml --config ck.config.json --answers prose_review.json
     ```
3. **Fix & Re-Verify**: rewrite every flagged sentence directly and positively,
   then re-run Layer 1 and Layer 2 until both exit `0`.

## Writing Stance

- Governed by `../../rules/prose-defensive.yaml`, `../../rules/prose-ai-tone.yaml`, and
  `../../rules/prose-review.yaml`: state what was built, measured, and achieved;
  omit defensive scope-shrinking disclaimers and unsolicited limitations unless
  `writing.allow_limitations` is `true` in `ck.config.json`.
