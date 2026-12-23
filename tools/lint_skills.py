#!/usr/bin/env python3
"""Second-level structure linter for ckstack skills (rules/skill-structure.yaml).

Errors fail the run. Warnings fail only for skills listed in strict_skills.
Exit 0 clean, 1 on any failing finding.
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
LINK_RX = re.compile(r"(?<![\w/.-])((?:references|scripts|rules|assets|examples)/[A-Za-z0-9_./\-]+[A-Za-z0-9_])")
HARD_RX = re.compile(r"\b(MUST|NEVER)\b|必须|禁止|严禁")
RULE_REF_RX = re.compile(r"rules/[A-Za-z0-9_\-]+\.yaml")


def frontmatter(text: str) -> dict | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    data = yaml.safe_load(text[4:end])
    return data if isinstance(data, dict) else None


def forced_tool_patterns() -> list[tuple[str, str, re.Pattern]]:
    data = yaml.safe_load((ROOT / "rules/no-forced-tools.yaml").read_text(encoding="utf-8"))
    return [(r["id"], r.get("scope", "all"), re.compile(r["pattern"], re.I)) for r in data["rules"]]


def lint_skill(skill: Path, cfg: dict, notice: str, upstream_license: str | None, tool_rx) -> list[tuple[str, str, str]]:
    out: list[tuple[str, str, str]] = []

    def add(rule: str, sev: str, msg: str) -> None:
        out.append((rule, sev, msg))

    name = skill.name
    if not name.startswith("ck-"):
        add("SS-prefix", "error", f"{name}: directory must start with ck-")

    skill_md = skill / "SKILL.md"
    if not skill_md.is_file():
        add("SS-frontmatter", "error", f"{name}: SKILL.md missing")
        return out
    text = skill_md.read_text(encoding="utf-8")
    fm = frontmatter(text)
    if fm is None or fm.get("name") != name or not fm.get("description"):
        add("SS-frontmatter", "error", f"{name}: frontmatter needs name: {name} and description")
    elif "use when" not in str(fm["description"]).lower():
        add("SS-use-when", "warn", f"{name}: description lacks a 'Use when' clause")

    n_lines = len(text.splitlines())
    if n_lines > cfg["max_skill_lines"]:
        add("SS-max-lines", "warn", f"{name}: SKILL.md has {n_lines} lines (max {cfg['max_skill_lines']})")

    for entry in sorted(skill.iterdir()):
        if entry.name.startswith(".") or entry.name == "__pycache__":
            continue
        allowed = cfg["allowed_dirs"] if entry.is_dir() else cfg["allowed_files"]
        if entry.name not in allowed:
            add("SS-slots", "error", f"{name}: unexpected top-level entry '{entry.name}'")

    for link in sorted(set(LINK_RX.findall(text))):
        if not (skill / link).exists():
            add("SS-links", "error", f"{name}: SKILL.md names missing path '{link}'")

    for py in sorted((skill / "scripts").glob("*.py")) if (skill / "scripts").is_dir() else []:
        try:
            compile(py.read_text(encoding="utf-8"), str(py), "exec")
        except SyntaxError as exc:
            add("SS-py-compile", "error", f"{name}: {py.name} does not compile: {exc}")

    if name in cfg["upstream"]["skills"]:
        lic = skill / "LICENSE"
        if not lic.is_file() or (upstream_license and lic.read_text(encoding="utf-8") != upstream_license):
            add("SS-upstream-license", "error", f"{name}: LICENSE missing or differs from upstream")
        if f"`skills/{name}`" not in notice:
            add("SS-upstream-license", "error", f"{name}: not listed in NOTICE.md")

    texts = [skill_md] + sorted((skill / "references").rglob("*.md")) if (skill / "references").is_dir() else [skill_md]
    for f in texts:
        is_skill_md = f == skill_md
        body = f.read_text(encoding="utf-8")
        for rid, scope, rx in tool_rx:
            if scope == "skill_and_schema" and not is_skill_md:
                continue
            for m in rx.finditer(body):
                add("SS-no-forced-tools", "error", f"{name}: {f.relative_to(skill)} {rid}: '{m.group(0)}'")

    refs_dir = skill / "references"
    if refs_dir.is_dir():
        corpus = "\n".join(p.read_text(encoding="utf-8", errors="ignore")
                           for p in skill.rglob("*") if p.is_file() and p.suffix in (".md", ".py", ".yaml"))
        for ref in sorted(refs_dir.glob("*.md")):
            mentions = corpus.count(ref.name) - ref.read_text(encoding="utf-8").count(ref.name)
            if mentions <= 0:
                add("SS-orphan-ref", "warn", f"{name}: references/{ref.name} is not named anywhere")

    for ln, line in enumerate(text.splitlines(), 1):
        if HARD_RX.search(line) and not RULE_REF_RX.search(line):
            add("SS-rule-ref", "warn", f"{name}: SKILL.md:{ln} hard constraint without a rules/*.yaml citation")
    return out


def check_shared(cfg: dict) -> list[tuple[str, str, str]]:
    out = []
    for canonical, copies in (cfg.get("shared_references") or {}).items():
        src = ROOT / "skills" / canonical
        if not src.is_file():
            out.append(("SS-shared-parity", "error", f"canonical missing: {canonical}"))
            continue
        for copy in copies:
            dst = ROOT / "skills" / copy
            if not dst.is_file() or dst.read_bytes() != src.read_bytes():
                out.append(("SS-shared-parity", "error", f"{copy} differs from {canonical}"))
    return out


def main() -> int:
    cfg = yaml.safe_load((ROOT / "rules/skill-structure.yaml").read_text(encoding="utf-8"))
    notice_path = ROOT / "NOTICE.md"
    notice = notice_path.read_text(encoding="utf-8") if notice_path.is_file() else ""
    lic_path = ROOT / cfg["upstream"]["license_file"]
    upstream_license = lic_path.read_text(encoding="utf-8") if lic_path.is_file() else None
    tool_rx = forced_tool_patterns()
    strict = set(cfg.get("strict_skills") or [])

    failing = 0
    skills = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
    findings = check_shared(cfg)
    for schema_file in sorted((ROOT / "schema").glob("*.json")) if (ROOT / "schema").is_dir() else []:
        body = schema_file.read_text(encoding="utf-8")
        for rid, _scope, rx in tool_rx:
            for m in rx.finditer(body):
                findings.append(("SS-no-forced-tools", "error", f"schema/{schema_file.name}: {rid}: '{m.group(0)}'"))
    for skill in skills:
        findings += [(r, s, m) for r, s, m in lint_skill(skill, cfg, notice, upstream_license, tool_rx)]
    for rule, sev, msg in findings:
        skill_name = msg.split(":", 1)[0]
        fails = sev == "error" or skill_name in strict
        failing += fails
        print(f"[{'FAIL' if fails else 'WARN'}] {rule} {msg}")
    print(f"lint_skills: {len(skills)} skill(s), {len(findings)} finding(s), {failing} failing.")
    return 1 if failing else 0


if __name__ == "__main__":
    sys.exit(main())
