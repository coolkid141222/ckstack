---
name: ck-bench-paper
description: >-
  Structures Benchmark and Evaluation papers using the five-pillar framework (Research
  Gap, Construction Pipeline, Evaluation Framework, Empirical Findings, optional
  Companion Method). Returns a completeness audit, a six-part Introduction logic chain,
  a Section 2-7 skeleton, and a pre-submission checklist. Use when writing a benchmark
  paper, structuring a benchmark paper, checking whether a benchmark idea is
  substantive, drafting a benchmark Introduction, or planning the data-construction
  pipeline or experiments. Part of ckstack.
license: CC-BY-NC-SA-4.0
---

# ck-bench-paper

Benchmark and evaluation paper structure on the five-pillar framework.
Adapted from Supervisor-Skills `benchmark-paper-template` (CC BY-NC-SA 4.0): see `LICENSE` and the repository `NOTICE.md`.
Paths below are relative to this skill directory.

## Inputs

- Benchmark idea, data pipeline, evaluation plan.
- `ck.config.json`: `writing.allow_limitations` gates the Limitations item.

## Steps

1. Five-pillar completeness table (`references/benchmark-design.md`, `references/gap-analysis.md`).
2. Introduction six-part chain and section skeleton (`references/paper-structure.md`).
3. Construction pipeline and experiments (`references/construction-pipeline.md`, `references/experiments.md`).
4. Instantiate with `references/instantiation-template.md`; orchestration notes in `references/orchestrator-notes.md`.

## Gates (exit 0 before delivery)

```bash
python3 ../../tools/ck_rules.py checklist --rules rules/bench-gap.yaml --emit > answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/bench-gap.yaml --answers answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/bench-presubmit.yaml --config ck.config.json --emit > answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/bench-presubmit.yaml --config ck.config.json --answers answers.json
```

## References

| File | Topic |
|---|---|
| `references/benchmark-design.md` | Benchmark Architecture Design |
| `references/checklist.md` | Pre-submission Checklist |
| `references/construction-pipeline.md` | Benchmark Construction Pipeline |
| `references/experiments.md` | Experiment & Insight Design |
| `references/gap-analysis.md` | Benchmark Gap Analysis |
| `references/instantiation-template.md` | Benchmark Paper Instantiation Template |
| `references/orchestrator-notes.md` | Benchmark/Evaluation Paper Writing System |
| `references/paper-structure.md` | Benchmark Paper Structure & Writing |
| `references/workflow.md` | Benchmark Paper Template |
