#!/usr/bin/env python3
"""Validate every rule file (rules/*.yaml, skills/*/rules/*.yaml) and its consumers.

Checks: parseable YAML, known kind, unique rule ids, required fields per kind,
compilable regex, valid severities, and every rule file named by at least one
SKILL.md, script or tool (no orphan rules; a file may declare
pending_consumer while its consumer is being wired, which only warns).
Exit 0 clean, 1 on any violation.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import yaml
except ModuleNotFoundError:  # pragma: no cover
    sys.exit("PyYAML is required: python3 -m pip install pyyaml")

ROOT = Path(__file__).resolve().parent.parent
KINDS = {
    "pattern": ({"id", "pattern"}, {"minor", "major", "critical"}),
    "checklist": ({"id", "check"}, {"minor", "major", "critical"}),
    "route": ({"id", "when", "decision"}, None),
    "structure": ({"id", "check"}, {"error", "warn"}),
}


def consumer_corpus() -> str:
    parts = []
    for p in ROOT.rglob("*"):
        if ".git" in p.parts or not p.is_file():
            continue
        if p.name == "SKILL.md" or (p.suffix == ".py" and ("scripts" in p.parts or "tools" in p.parts)):
            parts.append(p.read_text(encoding="utf-8", errors="ignore"))
    return "\n".join(parts)


def main() -> int:
    files = sorted((ROOT / "rules").glob("*.yaml")) + sorted((ROOT / "skills").glob("*/rules/*.yaml"))
    corpus = consumer_corpus()
    errors: list[str] = []
    warnings: list[str] = []
    for f in files:
        rel = f.relative_to(ROOT)
        try:
            data = yaml.safe_load(f.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            errors.append(f"{rel}: YAML error: {exc}")
            continue
        kind = data.get("kind") if isinstance(data, dict) else None
        if kind not in KINDS:
            errors.append(f"{rel}: unknown kind {kind!r}")
            continue
        if data.get("id") != f.stem:
            errors.append(f"{rel}: id must equal file stem '{f.stem}'")
        required, severities = KINDS[kind]
        seen = set()
        for i, rule in enumerate(data.get("rules") or []):
            rid = rule.get("id", f"#{i}")
            missing = required - set(rule)
            if missing:
                errors.append(f"{rel}: {rid} missing {sorted(missing)}")
            if rid in seen:
                errors.append(f"{rel}: duplicate id {rid}")
            seen.add(rid)
            if severities and rule.get("severity", next(iter(severities))) not in severities:
                errors.append(f"{rel}: {rid} severity {rule.get('severity')!r} not in {sorted(severities)}")
            if kind == "pattern":
                try:
                    re.compile(rule.get("pattern", ""))
                except re.error as exc:
                    errors.append(f"{rel}: {rid} bad regex: {exc}")
            if kind == "checklist" and rule.get("verify", "inspection") not in ("inspection", "user"):
                errors.append(f"{rel}: {rid} verify must be inspection or user")
            if kind == "route":
                dec = rule.get("decision")
                if isinstance(dec, dict):
                    stack = list(dec.values())
                    while stack:
                        val = stack.pop()
                        if isinstance(val, str) and val.endswith(".yaml") and not (ROOT / val).is_file():
                            errors.append(f"{rel}: {rid} references missing yaml path '{val}'")
                        elif isinstance(val, list):
                            stack.extend(val)
                        elif isinstance(val, dict):
                            stack.extend(val.values())
        if "require_reviewer" in data and not isinstance(data["require_reviewer"], bool):
            errors.append(f"{rel}: require_reviewer must be a boolean")
        if data.get("evidence_pattern"):
            try:
                re.compile(data["evidence_pattern"])
            except re.error as exc:
                errors.append(f"{rel}: bad evidence_pattern: {exc}")
        if not seen:
            errors.append(f"{rel}: no rules")
        if f.name not in corpus:
            if data.get("pending_consumer"):
                warnings.append(f"{rel}: awaiting consumer {data['pending_consumer']}")
            else:
                errors.append(f"{rel}: orphan rule file (not named by any SKILL.md, script or tool)")
    for w in warnings:
        print(f"[WARN] {w}")
    for e in errors:
        print(f"[FAIL] {e}")
    print(f"check_rules: {len(files)} rule file(s), {len(errors)} violation(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
