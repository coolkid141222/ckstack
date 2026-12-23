---
name: ck-research-survey
description: >-
  Runs a deep, survey-grade literature investigation on a research topic: freezes
  research questions, searches from multiple adversarial perspectives, verifies every
  citation, synthesizes evidence into a MECE taxonomy with in-sentence
  cross-comparison, and answers the research questions in an evidence-first report. Use
  when the user asks for a literature review, a survey of a field, research landscape
  mapping, or a deep dive into what is known about a topic. Part of ckstack.
license: CC-BY-NC-SA-4.0
---

# ck-research-survey

Survey-grade literature investigation with verified citations and a MECE taxonomy.
Adapted from Supervisor-Skills `deep-research` (CC BY-NC-SA 4.0): see `LICENSE` and the repository `NOTICE.md`.
Paths below are relative to this skill directory.

## Inputs

- Research topic and scope.

## Steps

1. Freeze the research brief (`references/workflow.md`, Step 0).
2. Scout and verify (`references/search-strategy.md`, `references/citation-protocol.md`).
3. Synthesize (`references/synthesis-framework.md`) and calibrate (`references/hedge-calibration.md`).
4. Self-adversarial pass (`references/self-adversarial.md`); present per `references/output-structure.md`; gate details in `references/quality-gates.md`.

## Gates (exit 0 before delivery)

```bash
python3 ../../tools/ck_rules.py checklist --rules rules/survey-gates.yaml --emit > answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/survey-gates.yaml --answers answers.json
```

## References

| File | Topic |
|---|---|
| `references/citation-protocol.md` | Citation verification protocol |
| `references/hedge-calibration.md` | Hedge calibration |
| `references/output-structure.md` | Report structure and formatting |
| `references/quality-gates.md` | The six internal quality gates |
| `references/search-strategy.md` | Search strategy |
| `references/self-adversarial.md` | Self-adversarial review |
| `references/synthesis-framework.md` | Synthesis framework |
| `references/workflow.md` | Deep Research |
