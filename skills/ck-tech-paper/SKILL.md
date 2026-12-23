---
name: ck-tech-paper
description: >-
  Structures a technical paper's full logical skeleton using a thinking-template table
  (research background, limitations, key idea or goal, challenges, methodology modules,
  contributions), positions the paper as Technique or New Problem/Setting, and runs a
  four-point self-consistency check. Use when the user is brainstorming a paper,
  discussing progress with an advisor, or planning the paper before drafting. Also use
  for 'paper skeleton', 'paper logic chain', 'thinking template', 'paper-structure
  planning'. Part of ckstack.
license: CC-BY-NC-SA-4.0
---

# ck-tech-paper

Technical paper skeleton via the thinking template and four self-consistency checks.
Adapted from Supervisor-Skills `tech-paper-template` (CC BY-NC-SA 4.0): see `LICENSE` and the repository `NOTICE.md`.
Paths below are relative to this skill directory.

## Inputs

- Draft idea, method sketch, target venue.

## Steps

1. Paper-type positioning (`references/paper-types.md`).
2. Fill the thinking template (`references/thinking-template.md`).
3. Run the four checks (`references/consistency-checks.md`); see `references/worked-examples.md`.
4. Generate the methodology outline, then pass the gate.

## Gates (exit 0 before delivery)

```bash
python3 ../../tools/ck_rules.py checklist --rules rules/tech-gate.yaml --emit > answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/tech-gate.yaml --answers answers.json
```

## References

| File | Topic |
|---|---|
| `references/consistency-checks.md` | Four self-consistency checks |
| `references/paper-types.md` | Paper-type positioning for technical papers |
| `references/thinking-template.md` | Thinking template: cell-by-cell content contract |
| `references/worked-examples.md` | Filled thinking templates |
| `references/workflow.md` | Tech Paper Template |
