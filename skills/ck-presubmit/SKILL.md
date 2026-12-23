---
name: ck-presubmit
description: >-
  Runs a pre-submission review of a technical paper across five dimensions: macro
  logic, writing details, English grammar, LaTeX formatting, and figure quality. Uses a
  reviewer-style severity taxonomy (CRITICAL / MAJOR / MINOR) and flags banned AI-tone
  vocabulary and em-dash misuse. Use when the user asks to 'review this paper', 'audit
  before submission', 'check the draft', 'find issues', 'proofread', or within one week
  of a submission deadline. Part of ckstack.
license: CC-BY-NC-SA-4.0
---

# ck-presubmit

Five-dimension pre-submission review with a CRITICAL / MAJOR / MINOR severity taxonomy.
Adapted from Supervisor-Skills `pre-submission-reviewer` (CC BY-NC-SA 4.0): see `LICENSE` and the repository `NOTICE.md`.
Paths below are relative to this skill directory.

## Inputs

- Paper source (`.tex`, `.docx` text export, or pasted text) and target venue.
- `ck.config.json`: `delivery.format` picks the format dimension (LaTeX rules or `ck-docx`).

## Steps

1. Paradigm and venue fit (`references/workflow.md`, Step 0).
2. Macro logic and section review (`references/logic-and-structure.md`, `references/section-guides.md`).
3. Writing details and grammar (`references/grammar-rules.md`).
4. Format: LaTeX via the pattern scan below; Word via `ck-docx` lint.
5. Figure quality, then emit findings in the output format of `references/workflow.md`.

## Gates (exit 0 before delivery)

```bash
python3 ../../tools/ck_rules.py lint --rules ../../rules/prose-defensive.yaml ../../rules/prose-ai-tone.yaml ../../rules/latex-forbidden.yaml --input <paper.tex|paper.txt>
python3 ../../tools/ck_rules.py checklist --rules rules/presubmit-gate.yaml --emit > answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/presubmit-gate.yaml --answers answers.json
# independent read-only reviewer subagent (no authoring history) fills status + evidence with location tags
python3 ../../tools/ck_rules.py checklist --rules ../../rules/prose-review.yaml --config ck.config.json --emit > review.json
python3 ../../tools/ck_rules.py checklist --rules ../../rules/prose-review.yaml --config ck.config.json --answers review.json
```

## References

| File | Topic |
|---|---|
| `references/forbidden-patterns.md` | Forbidden patterns |
| `references/grammar-rules.md` | Grammar rules for non-native English authors |
| `references/latex-rules.md` | LaTeX format rules |
| `references/logic-and-structure.md` | Logic and structure rules |
| `references/section-guides.md` | Per-section writing guides |
| `references/workflow.md` | Pre-Submission Reviewer |
