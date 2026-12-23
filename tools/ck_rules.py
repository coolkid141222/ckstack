#!/usr/bin/env python3
"""ckstack rule engine: executes rule files under rules/ and skills/*/rules/.

Rule file kinds:
  pattern    regex rules applied to text files (.txt/.md/.tex)
  checklist  items an agent or reviewer must answer pass/fail/na with evidence
  route      ordered decision table over a facts JSON (e.g. delivery format)

Commands:
  lint       --rules R.yaml [R2.yaml ...] --input FILE [FILE ...] [--strip tex|md|none]
             [--config ck.config.json] [--fail-on minor|major|critical] [--json]
  checklist  --rules R.yaml [--config ck.config.json] --emit          print an answers template
  checklist  --rules R.yaml [--config ck.config.json] --answers A.json validate completed answers
  route      --rules R.yaml --facts facts.json          print the decision

Exit codes: 0 pass, 1 rule failure, 2 usage or rule-file error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ModuleNotFoundError:  # pragma: no cover
    sys.exit("PyYAML is required: python3 -m pip install pyyaml")

SEVERITY_ORDER = {"minor": 1, "major": 2, "critical": 3}
CONFIG_NAMES = ("ck.config.json",)


def load_rules(path: str) -> dict:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "kind" not in data or "rules" not in data:
        raise ValueError(f"{path}: rule file needs top-level 'kind' and 'rules'")
    return data


def load_config(path: str | None) -> dict:
    candidates = [Path(path)] if path else [Path(n) for n in CONFIG_NAMES]
    for c in candidates:
        if c.is_file():
            return json.loads(c.read_text(encoding="utf-8"))
    return {}


def config_value(cfg: dict, dotted: str):
    cur = cfg
    for key in dotted.split("."):
        if not isinstance(cur, dict) or key not in cur:
            return None
        cur = cur[key]
    return cur


def strip_text(text: str, mode: str) -> str:
    if mode == "tex":
        text = re.sub(r"(?<!\\)%.*", "", text)
        text = re.sub(r"\\begin\{(verbatim|lstlisting|minted)\}.*?\\end\{\1\}", "", text, flags=re.S)
    elif mode == "md":
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        text = re.sub(r"`[^`\n]*`", "", text)
    return text


def guess_strip(path: str, requested: str) -> str:
    if requested != "auto":
        return requested
    suffix = Path(path).suffix.lower()
    return {".tex": "tex", ".md": "md"}.get(suffix, "none")


def rule_applies(rule: dict, path: str, cfg: dict) -> bool:
    exts = rule.get("extensions")
    if exts and Path(path).suffix.lower() not in exts:
        return False
    skip_key = rule.get("skip_if_config")
    if skip_key and config_value(cfg, skip_key) is True:
        return False
    return True


def cmd_lint(args) -> int:
    cfg = load_config(args.config)
    findings: list[dict] = []
    for rpath in args.rules:
        rf = load_rules(rpath)
        if rf["kind"] != "pattern":
            print(f"skip {rpath}: kind={rf['kind']} is not 'pattern'", file=sys.stderr)
            continue
        flags = re.I if rf.get("ignore_case", True) else 0
        for inp in args.input:
            raw = Path(inp).read_text(encoding="utf-8", errors="replace")
            text = strip_text(raw, guess_strip(inp, args.strip))
            lines = text.splitlines()
            for rule in rf["rules"]:
                if not rule_applies(rule, inp, cfg):
                    continue
                rx = re.compile(rule["pattern"], flags | re.M)
                hits = []
                for ln, line in enumerate(lines, 1):
                    for m in rx.finditer(line):
                        hits.append((ln, line[max(0, m.start() - 20): m.end() + 20].strip()))
                if not hits:
                    continue
                sev = rule.get("severity", "major")
                esc = rule.get("escalate")
                if esc and len(hits) >= esc["count"]:
                    sev = esc["severity"]
                for ln, ctx in hits:
                    findings.append({
                        "rule_file": rpath, "rule": rule["id"], "severity": sev,
                        "file": inp, "line": ln, "context": ctx,
                        "message": rule.get("message", ""), "fix": rule.get("fix", ""),
                    })
    threshold = SEVERITY_ORDER[args.fail_on]
    failing = [f for f in findings if SEVERITY_ORDER[f["severity"]] >= threshold]
    if args.json:
        print(json.dumps({"ok": not failing, "findings": findings}, ensure_ascii=False, indent=2))
    else:
        for f in findings:
            print(f"[{f['severity'].upper()}] {f['rule']} {f['file']}:{f['line']}  {f['context']}")
            if f["fix"]:
                print(f"         fix: {f['fix']}")
        print(f"Summary: {len(findings)} finding(s), {len(failing)} at or above '{args.fail_on}'.")
    return 1 if failing else 0


def active_items(rf: dict, cfg: dict) -> list[dict]:
    items = []
    for r in rf["rules"]:
        if r.get("only_if_config") and config_value(cfg, r["only_if_config"]) is not True:
            continue
        if r.get("skip_if_config") and config_value(cfg, r["skip_if_config"]) is True:
            continue
        items.append(r)
    return items


def cmd_checklist(args) -> int:
    rf = load_rules(args.rules)
    if rf["kind"] != "checklist":
        print(f"{args.rules}: kind must be 'checklist'", file=sys.stderr)
        return 2
    cfg = load_config(args.config)
    items = active_items(rf, cfg)
    if args.emit:
        template: dict = {"rule_file": args.rules}
        if rf.get("require_reviewer"):
            template["reviewer"] = {"isolation": "independent_readonly", "model": "", "context": "fresh"}
        template["answers"] = [
            {"id": r["id"], "check": r["check"], "verify": r.get("verify", "inspection"),
             "status": "", "evidence": ""} for r in items]
        print(json.dumps(template, ensure_ascii=False, indent=2))
        return 0
    answers = json.loads(Path(args.answers).read_text(encoding="utf-8"))
    by_id = {a["id"]: a for a in answers.get("answers", [])}
    evidence_rx = re.compile(rf["evidence_pattern"]) if rf.get("evidence_pattern") else None
    problems = []
    if rf.get("require_reviewer"):
        rev = answers.get("reviewer")
        if not isinstance(rev, dict):
            problems.append("reviewer: top-level reviewer metadata {isolation, model, context} is required")
        else:
            if rev.get("isolation") != "independent_readonly":
                problems.append("reviewer.isolation: must be 'independent_readonly'")
            if rev.get("context") != "fresh":
                problems.append("reviewer.context: must be 'fresh'")
            model = str(rev.get("model", "")).strip()
            if not model:
                problems.append("reviewer.model: non-empty model identifier or 'inherit' is required")
            else:
                avail = config_value(cfg, "agents.available_models")
                if isinstance(avail, list) and avail and model != "inherit" and model not in avail:
                    problems.append(f"reviewer.model: '{model}' not in ck.config.json agents.available_models")
    for r in items:
        a = by_id.get(r["id"])
        if a is None:
            problems.append(f"{r['id']}: unanswered")
            continue
        if a.get("status") not in ("pass", "fail", "na"):
            problems.append(f"{r['id']}: status must be pass/fail/na")
        elif a["status"] != "na" and not str(a.get("evidence", "")).strip():
            problems.append(f"{r['id']}: evidence required")
        elif a["status"] != "na" and evidence_rx and not evidence_rx.search(str(a["evidence"])):
            problems.append(f"{r['id']}: evidence must cite a location matching {rf['evidence_pattern']}")
        elif a["status"] == "fail" and SEVERITY_ORDER.get(r.get("severity", "major"), 2) >= 2:
            problems.append(f"{r['id']}: FAIL ({r.get('severity', 'major')}) {r['check']}")
    for p in problems:
        print(p)
    print(f"Summary: {len(items)} item(s), {len(problems)} problem(s).")
    return 1 if problems else 0


def match_when(when: dict, facts: dict) -> bool:
    for key, expected in when.items():
        actual = config_value(facts, key)
        if isinstance(expected, list):
            if actual not in expected:
                return False
        elif actual != expected:
            return False
    return True


def cmd_route(args) -> int:
    rf = load_rules(args.rules)
    if rf["kind"] != "route":
        print(f"{args.rules}: kind must be 'route'", file=sys.stderr)
        return 2
    facts = json.loads(Path(args.facts).read_text(encoding="utf-8"))
    for rule in rf["rules"]:
        if match_when(rule.get("when", {}), facts):
            print(json.dumps({"rule": rule["id"], "decision": rule["decision"]}, ensure_ascii=False))
            return 0
    print(json.dumps({"rule": None, "decision": rf.get("fallback")}, ensure_ascii=False))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="ckstack rule engine")
    sub = ap.add_subparsers(dest="cmd", required=True)

    lp = sub.add_parser("lint")
    lp.add_argument("--rules", nargs="+", required=True)
    lp.add_argument("--input", nargs="+", required=True)
    lp.add_argument("--strip", default="auto", choices=["auto", "tex", "md", "none"])
    lp.add_argument("--config")
    lp.add_argument("--fail-on", default="minor", choices=list(SEVERITY_ORDER))
    lp.add_argument("--json", action="store_true")

    cp = sub.add_parser("checklist")
    cp.add_argument("--rules", required=True)
    cp.add_argument("--config")
    g = cp.add_mutually_exclusive_group(required=True)
    g.add_argument("--emit", action="store_true")
    g.add_argument("--answers")

    rp = sub.add_parser("route")
    rp.add_argument("--rules", required=True)
    rp.add_argument("--facts", required=True)

    args = ap.parse_args()
    try:
        return {"lint": cmd_lint, "checklist": cmd_checklist, "route": cmd_route}[args.cmd](args)
    except (ValueError, KeyError, re.error, json.JSONDecodeError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
