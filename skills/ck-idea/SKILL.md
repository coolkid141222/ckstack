---
name: ck-idea
description: >-
  Evaluates a preliminary research idea against a five-dimension framework (Higher,
  Faster, Stronger, Cheaper, Broader) plus idea-lifecycle and student-capability
  matching, paradigm-shift probing, and a fatal-flaws audit. Returns a reviewer-style
  verdict; non-STEM ideas route to substitute frameworks. Use when the user has a draft
  research idea and asks whether it is worth pursuing, asks to 'evaluate this idea',
  'score this idea', 'assess feasibility', 'novelty check', 'is this a good research
  direction', or before committing to a paper scope. Part of ckstack.
license: CC-BY-NC-SA-4.0
---

# ck-idea

Reviewer-style verdict on a research idea: fatal flaws, lifecycle fit, five dimensions, paradigm probe.
Adapted from Supervisor-Skills `idea-evaluator` (CC BY-NC-SA 4.0): see `LICENSE` and the repository `NOTICE.md`.
Paths below are relative to this skill directory.

## Inputs

- Idea description and available resources.

## Steps

1. Positioning, then the fatal-flaws early gate (`references/fatal-flaws.md`).
2. Lifecycle and capability match (`references/lifecycle-capability-matching.md`).
3. Five-dimension scoring (`references/five-dimensions.md`, `references/domain-evaluation-frameworks.md`).
4. Paradigm probe (`references/paradigm-shift-probe.md` with `references/paradigm-first-principles.md`, `references/paradigm-hamming.md`, `references/paradigm-elephant.md`, `references/paradigm-technology-cycle.md`, `references/paradigm-examples.md`), feasibility and verdict (`references/worked-examples.md`).

## Gates (exit 0 before delivery)

```bash
python3 ../../tools/ck_rules.py checklist --rules rules/idea-gate.yaml --emit > answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/idea-gate.yaml --answers answers.json
```

## References

| File | Topic |
|---|---|
| `references/domain-evaluation-frameworks.md` | Evaluation frameworks for non-STEM research ideas |
| `references/fatal-flaws.md` | Fatal flaws in research ideas |
| `references/five-dimensions.md` | Five-dimension scoring framework |
| `references/lifecycle-capability-matching.md` | Idea lifecycle and student capability matching |
| `references/paradigm-elephant.md` | Elephant-in-the-Room hunting |
| `references/paradigm-examples.md` | Canonical disruptive examples |
| `references/paradigm-first-principles.md` | First Principles thinking |
| `references/paradigm-hamming.md` | Hamming's Rule: the personal top-10 problem list |
| `references/paradigm-shift-probe.md` | Paradigm-shift probe |
| `references/paradigm-technology-cycle.md` | Technology Cycle Foresight |
| `references/worked-examples.md` | Worked evaluations |
| `references/workflow.md` | Idea Evaluator |
