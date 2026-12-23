---
name: ck-paper
description: >-
  Drafts publishable paper prose from the author's own materials, from a single
  paragraph to a full manuscript, across STEM and non-STEM fields. Every factual claim
  traces to user input, verified retrieval, or field common knowledge; citations pass
  an independent verification ladder; delivery is clean prose with zero placeholder
  tags. Use when the user asks to write a section, turn an idea or results into paper
  text, or draft a full paper. Also use when the user asks to polish a draft, fix
  awkward phrasing, remove AI tone, or rewrite a Chinese draft into English (polish
  mode). Part of ckstack.
license: CC-BY-NC-SA-4.0
---

# ck-paper

Draft or polish paper prose from the author's own materials.
Adapted from Supervisor-Skills `paper-writer`, `paper-polish` (CC BY-NC-SA 4.0): see `LICENSE` and the repository `NOTICE.md`.
Paths below are relative to this skill directory.

## Inputs

- Author materials (notes, results, existing draft).
- `ck.config.json`: `writing.allow_limitations`, `delivery.format`.

## Steps

1. Pick the mode: `draft` follows `references/draft-workflow.md`; `polish` follows `references/polish-workflow.md`.
2. Evidence first: `references/evidence-discipline.md` and `references/verification-ladder.md` decide what may be written.
3. Write or edit by section with `references/section-guidance.md` and `references/section-conventions.md`.
4. Deliver clean prose per `references/prose-delivery.md`, then run every gate below.

## Gates (exit 0 before delivery)

```bash
python3 ../../tools/ck_rules.py lint --rules ../../rules/prose-defensive.yaml ../../rules/prose-ai-tone.yaml --input <draft.txt|draft.tex>
python3 ../../tools/ck_rules.py checklist --rules rules/paper-hard-rules.yaml --emit > answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/paper-hard-rules.yaml --answers answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/paper-verification.yaml --emit > answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/paper-verification.yaml --answers answers.json
# independent read-only reviewer subagent (no authoring history) fills status + evidence with location tags
python3 ../../tools/ck_rules.py checklist --rules ../../rules/prose-review.yaml --config ck.config.json --emit > review.json
python3 ../../tools/ck_rules.py checklist --rules ../../rules/prose-review.yaml --config ck.config.json --answers review.json
```

## References

| File | Topic |
|---|---|
| `references/academic-phrasebank.md` | Academic phrasebank |
| `references/ai-tone-guardrails.md` | AI-tone guardrails and inflated-claim wordlist |
| `references/citation-style.md` | Citation style reference |
| `references/draft-workflow.md` | Paper Writer |
| `references/evidence-discipline.md` | Evidence discipline |
| `references/polish-workflow.md` | Paper Polish |
| `references/prose-delivery.md` | Prose delivery discipline |
| `references/section-conventions.md` | Per-section writing conventions |
| `references/section-guidance.md` | Per-section drafting guidance |
| `references/verification-checklist.md` | Delivery verification checklist |
| `references/verification-ladder.md` | Citation verification ladder |
