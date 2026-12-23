---
name: ck-intro
description: >-
  Drafts the Introduction prose for a technical paper, guided internally by a
  six-paragraph flowchart: background and running example, existing limitations,
  problem essence and goal, key challenges, solution overview, contributions. Positions
  the paper as Technique or New Problem/Setting, aligns contributions with challenges,
  and weaves verified citations. Outputs flowing prose by default, or an outline on
  request. Use when the user asks to draft, outline, or restructure an Introduction.
  Part of ckstack.
license: CC-BY-NC-SA-4.0
---

# ck-intro

Six-paragraph Introduction drafting with contribution and challenge alignment.
Adapted from Supervisor-Skills `intro-drafter` (CC BY-NC-SA 4.0): see `LICENSE` and the repository `NOTICE.md`.
Paths below are relative to this skill directory.

## Inputs

- Method summary, results, related work.
- `ck.config.json`: `writing.allow_limitations`, `delivery.format`.

## Steps

1. STEM pre-check and paper-type positioning (`references/paper-types.md`).
2. Plan the six paragraphs (`references/flowchart.md`) and the running example (`references/running-example.md`).
3. Pass the alignment gate before writing any prose.
4. Write with `references/evidence-discipline.md` and `references/prose-delivery.md`; patterns from `references/contribution-patterns.md`.

## Gates (exit 0 before delivery)

```bash
python3 ../../tools/ck_rules.py lint --rules ../../rules/prose-defensive.yaml ../../rules/prose-ai-tone.yaml --input <intro.txt|intro.tex>
python3 ../../tools/ck_rules.py checklist --rules rules/intro-alignment.yaml --emit > answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/intro-alignment.yaml --answers answers.json
# independent read-only reviewer subagent (no authoring history) fills status + evidence with location tags
python3 ../../tools/ck_rules.py checklist --rules ../../rules/prose-review.yaml --config ck.config.json --emit > review.json
python3 ../../tools/ck_rules.py checklist --rules ../../rules/prose-review.yaml --config ck.config.json --answers review.json
```

## References

| File | Topic |
|---|---|
| `references/contribution-patterns.md` | Contribution-paragraph patterns |
| `references/evidence-discipline.md` | Evidence discipline |
| `references/flowchart.md` | The six-paragraph Introduction flowchart |
| `references/paper-types.md` | Paper-type positioning: Technique versus New Problem/Setting |
| `references/prose-delivery.md` | Prose delivery discipline |
| `references/running-example.md` | Running example design |
| `references/worked-examples.md` | Worked Introduction outlines (internal planning only) |
| `references/workflow.md` | Introduction Drafter |
