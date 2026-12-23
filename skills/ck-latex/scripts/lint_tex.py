#!/usr/bin/env python3
"""Lint LaTeX sources: pattern rules via tools/ck_rules.py plus structural checks
from rules/latex-structure.yaml (items with auto: true).

Usage: lint_tex.py main.tex [more.tex ...] [--config ck.config.json] [--json]
Exit 0 clean, 1 on findings at or above minor (patterns) or any structural failure.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

SKILL = Path(__file__).resolve().parent.parent
ROOT = SKILL.parent.parent
ENGINE = ROOT / "tools" / "ck_rules.py"
PATTERN_RULES = [ROOT / "rules" / "latex-forbidden.yaml", ROOT / "rules" / "prose-defensive.yaml", ROOT / "rules" / "prose-ai-tone.yaml"]
STRUCTURE = SKILL / "rules" / "latex-structure.yaml"
CJK = re.compile(r"[\u3400-\u9fff\uf900-\ufaff]")
CONFIG_NAMES = ("ck.config.json", "ck_config.json")


def strip_comments(text: str) -> str:
    return re.sub(r"(?<!\\)%.*", "", text)


def load_config(path: str | None) -> dict:
    for c in ([Path(path)] if path else [Path(n) for n in CONFIG_NAMES]):
        if c.is_file():
            return json.loads(c.read_text(encoding="utf-8"))
    return {}


def structural(files: list[Path], cfg: dict) -> list[dict]:
    src = "\n".join(strip_comments(f.read_text(encoding="utf-8", errors="replace")) for f in files)
    base = files[0].parent
    found: list[dict] = []

    def fail(rid: str, detail: str) -> None:
        found.append({"rule": rid, "detail": detail})

    if re.search(r"\\begin\{tabular", src) and not re.search(r"\\usepackage(\[[^\]]*\])?\{[^}]*booktabs", src):
        fail("LS-booktabs", "tabular used without \\usepackage{booktabs}")
    body = re.sub(r"\\[A-Za-z@]+", "", src)
    if CJK.search(body) and not re.search(r"\\documentclass(\[[^\]]*\])?\{ctex|\\usepackage(\[[^\]]*\])?\{[^}]*(ctex|xeCJK)", src):
        fail("LS-cjk", "CJK text present but neither ctex nor xeCJK is loaded")
    fonts = cfg.get("fonts") or {}
    font_cmds = {"setmainfont": fonts.get("latin"), "setCJKmainfont": fonts.get("body_cn"),
                 "setCJKsansfont": fonts.get("heading_cn"), "setmonofont": fonts.get("code")}
    for cmd, expected in font_cmds.items():
        for m in re.finditer(rf"\\{cmd}(\[[^\]]*\])?\{{([^}}]+)\}}", src):
            if expected and m.group(2).strip() != expected:
                fail("LS-fonts", f"\\{cmd}{{{m.group(2)}}} but ck.config.json fonts expect '{expected}'")
    for env in re.finditer(r"\\begin\{(figure|table)\*?\}(.*?)\\end\{\1\*?\}", src, re.S):
        if "\\caption" not in env.group(2):
            fail("LS-caption", f"{env.group(1)} without \\caption near: {env.group(2).strip()[:60]!r}")
    labels = set(re.findall(r"\\label\{([^}]+)\}", src))
    refs = set(re.findall(r"\\(?:ref|eqref|autoref|cref|Cref|pageref)\{([^}]+)\}", src))
    refs |= {k.strip() for grp in re.findall(r"\\(?:cref|Cref)\{([^}]+)\}", src) for k in grp.split(",")}
    for lab in sorted(labels - refs):
        fail("LS-label-referenced", f"\\label{{{lab}}} is never referenced")
    for m in re.finditer(r"\\includegraphics(\[[^\]]*\])?\{([^}]+)\}", src):
        target = base / m.group(2)
        if not target.exists() and not any(target.with_suffix(s).exists() for s in (".pdf", ".png", ".jpg", ".eps", ".svg")):
            fail("LS-graphics-exist", f"missing graphic '{m.group(2)}'")
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tex", nargs="+")
    ap.add_argument("--config")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    files = [Path(t) for t in args.tex]
    cfg = load_config(args.config)

    cmd = [sys.executable, str(ENGINE), "lint", "--rules", *map(str, PATTERN_RULES), "--input", *args.tex, "--strip", "tex", "--json"]
    if args.config:
        cmd += ["--config", args.config]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode == 2:
        print(proc.stderr, file=sys.stderr)
        return 2
    patterns = json.loads(proc.stdout)["findings"]

    meta = {r["id"]: r for r in yaml.safe_load(STRUCTURE.read_text(encoding="utf-8"))["rules"]}
    struct = structural(files, cfg)
    for s in struct:
        s["severity"] = meta[s["rule"]]["severity"]

    ok = not patterns and not struct
    if args.json:
        print(json.dumps({"ok": ok, "pattern_findings": patterns, "structural_findings": struct}, ensure_ascii=False, indent=2))
    else:
        for f in patterns:
            print(f"[{f['severity'].upper()}] {f['rule']} {f['file']}:{f['line']}  {f['context']}")
        for s in struct:
            print(f"[{s['severity'].upper()}] {s['rule']} {s['detail']}")
        print(f"Summary: {len(patterns)} pattern finding(s), {len(struct)} structural finding(s).")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
