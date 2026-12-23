# ckstack

Personal tool-first Agent Skills stack (`ck-*`).

## Included Skills

| Skill | Path | Purpose |
|---|---|---|
| `ck-writing` | [`skills/ck-writing`](./skills/ck-writing) | Tool-first format linter (`lint_docx.py`), Layer-2 independent anti-defensive subagent review workflow, SQL linter (`lint_sql.py`), UTF-8 zip packager (`pack_utf8_zip.py`), and visual page renderer (`render_pages.py`). |

## Install

```bash
git clone https://github.com/coolkid141222/ckstack.git /tmp/ckstack
cp -R /tmp/ckstack/skills/* ~/.agents/skills/
```
