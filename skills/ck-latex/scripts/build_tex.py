#!/usr/bin/env python3
"""Build a LaTeX document with whatever engine the runtime provides, then lint the log.

Engine choice, in order: --engine flag, ck.config.json latex.engine, first available
candidate. Documents containing CJK text skip engines without native Unicode font
support. No engine is assumed to exist; the script reports what it found.

Usage: build_tex.py main.tex [--engine NAME] [--config ck.config.json] [--list]
Exit 0 build ok and log clean, 1 build or log failure, 2 no usable engine.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
ROOT = SKILL.parent.parent
CJK = re.compile(r"[\u3400-\u9fff\uf900-\ufaff]")
CONFIG_NAMES = ("ck.config.json", "ck_config.json")

# name -> (executable, argv builder, unicode-font capable)
CANDIDATES = {
    "latexmk-xelatex": ("latexmk", lambda f: ["latexmk", "-xelatex", "-interaction=nonstopmode", "-halt-on-error", f], True),
    "latexmk-lualatex": ("latexmk", lambda f: ["latexmk", "-lualatex", "-interaction=nonstopmode", "-halt-on-error", f], True),
    "tectonic": ("tectonic", lambda f: ["tectonic", "--keep-logs", "--keep-intermediates", f], True),
    "xelatex": ("xelatex", lambda f: ["xelatex", "-interaction=nonstopmode", "-halt-on-error", f], True),
    "lualatex": ("lualatex", lambda f: ["lualatex", "-interaction=nonstopmode", "-halt-on-error", f], True),
    "latexmk-pdflatex": ("latexmk", lambda f: ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", f], False),
    "pdflatex": ("pdflatex", lambda f: ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f], False),
}
TEXBIN = [Path("/Library/TeX/texbin"), Path.home() / ".cargo/bin", Path("/opt/homebrew/bin"), Path("/usr/local/bin")]


def which(exe: str) -> str | None:
    found = shutil.which(exe)
    if found:
        return found
    for d in TEXBIN:
        if (d / exe).exists():
            return str(d / exe)
    return None


def load_config(path: str | None) -> dict:
    for c in ([Path(path)] if path else [Path(n) for n in CONFIG_NAMES]):
        if c.is_file():
            return json.loads(c.read_text(encoding="utf-8"))
    return {}


def available(needs_unicode: bool) -> list[str]:
    return [n for n, (exe, _, uni) in CANDIDATES.items() if which(exe) and (uni or not needs_unicode)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tex")
    ap.add_argument("--engine")
    ap.add_argument("--config")
    ap.add_argument("--list", action="store_true", help="print usable engines and exit")
    args = ap.parse_args()

    tex = Path(args.tex).resolve()
    needs_unicode = bool(CJK.search(tex.read_text(encoding="utf-8", errors="replace")))
    usable = available(needs_unicode)
    if args.list:
        print(json.dumps({"cjk": needs_unicode, "usable": usable}))
        return 0 if usable else 2

    wanted = args.engine or (load_config(args.config).get("latex") or {}).get("engine")
    engine = wanted if wanted in usable else (usable[0] if usable else None)
    if engine is None:
        print(json.dumps({"ok": False, "error": "no usable LaTeX engine found", "cjk": needs_unicode,
                          "requested": wanted, "candidates": list(CANDIDATES)}))
        return 2
    exe, argv, _ = CANDIDATES[engine]
    cmd = argv(tex.name)
    cmd[0] = which(exe)
    proc = subprocess.run(cmd, cwd=tex.parent, capture_output=True, text=True)
    log = tex.with_suffix(".log")
    lint = subprocess.run([sys.executable, str(ROOT / "tools/ck_rules.py"), "lint", "--rules", str(SKILL / "rules/latex-log.yaml"),
                           "--input", str(log), "--strip", "none", "--fail-on", "major", "--json"],
                          capture_output=True, text=True) if log.exists() else None
    log_report = json.loads(lint.stdout) if lint and lint.stdout else {"ok": False, "findings": [], "error": "no log"}
    ok = proc.returncode == 0 and log_report.get("ok", False)
    print(json.dumps({"ok": ok, "engine": engine, "returncode": proc.returncode, "pdf": str(tex.with_suffix(".pdf")),
                      "log_findings": log_report.get("findings", [])}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
