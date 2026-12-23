---
name: ck-figure-advice
description: >-
  Advises on the design of the three core figures in a technical paper: the Motivated
  Example (Figure 1), the Solution Overview (Methodology), and the Experimental Results
  figures. Recommends the right design paradigm, layout, labelling, and tool for each
  figure type, then runs a quality-control audit. Use when the user asks to 'design a
  figure', 'draw Figure 1', 'plot experiment results', 'choose the right chart type',
  'which figure tool to use', or 'figure looks unprofessional'. Part of ckstack.
license: CC-BY-NC-SA-4.0
---

# ck-figure-advice

Design advice for motivated-example, solution-overview and experimental-results figures.
Adapted from Supervisor-Skills `figure-designer` (CC BY-NC-SA 4.0): see `LICENSE` and the repository `NOTICE.md`.
Paths below are relative to this skill directory.

## Inputs

- Figure purpose and data or method description.
- `ck.config.json`: `figure.image_generator`, `figure.overlay`, `fonts` (generation itself is `ck-figure`).

## Steps

1. Identify figure type and paradigm (`references/motivated-example.md`, `references/solution-overview.md`, `references/experimental-results.md`).
2. Sketch layout and labels; apply `references/design-rules.md`.
3. Suggest tooling from `references/tools.md` filtered by `ck.config.json`; hand generation to `ck-figure`.
4. Pass the gate.

## Gates (exit 0 before delivery)

```bash
python3 ../../tools/ck_rules.py checklist --rules rules/figure-gate.yaml --emit > answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/figure-gate.yaml --answers answers.json
```

## References

| File | Topic |
|---|---|
| `references/design-rules.md` | Universal figure design rules |
| `references/experimental-results.md` | Experimental Results figure design |
| `references/motivated-example.md` | Motivated Example (Figure 1) design |
| `references/solution-overview.md` | Solution Overview (Methodology) figure design |
| `references/tools.md` | Figure tool matrix |
| `references/workflow.md` | Figure Designer |
