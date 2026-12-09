#!/usr/bin/env python3
"""Validate every active skill in the repo (all categories, not only lightweight-developments).

Checks: frontmatter name matches directory, description ends with [NIU], version present,
agents/openai.yaml has a display_name ending in (NIU), relative Markdown links resolve,
the skill is listed in both READMEs, and (with --links) agent skill dirs have no broken symlinks.
Usage: python3 scripts/validate_all.py [--links]
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {"node_modules", "Temp", "deprecated-skills", ".git", "dist"}
LINK = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)")


def skills():
    for f in sorted(ROOT.rglob("SKILL.md")):
        if SKIP & set(f.relative_to(ROOT).parts):
            continue
        yield f.parent


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else ""


def field(fm, key):
    m = re.search(rf"^{key}:\s*(.+)$", fm, re.M)
    return m.group(1).strip().strip('"') if m else None


def main():
    errors = []
    readmes = {p: (ROOT / p).read_text() for p in ("README.md", "README.zh-CN.md")}
    count = 0
    for d in skills():
        count += 1
        rel = d.relative_to(ROOT)
        text = (d / "SKILL.md").read_text()
        fm = frontmatter(text)
        name = field(fm, "name")
        desc = field(fm, "description") or ""
        if name != d.name:
            errors.append(f"{rel}: name {name!r} != directory {d.name!r}")
        if not desc.endswith("[NIU]"):
            errors.append(f"{rel}: description must end with [NIU]")
        if len(desc) > 1024:
            errors.append(f"{rel}: description longer than 1024 characters")
        if not re.search(r"^\s+version:", fm, re.M):
            errors.append(f"{rel}: missing metadata.version")
        yml = d / "agents" / "openai.yaml"
        if not yml.exists():
            errors.append(f"{rel}: missing agents/openai.yaml")
        elif not re.search(r'display_name:\s*".*\(NIU\)"', yml.read_text()):
            errors.append(f"{rel}: display_name must end with (NIU)")
        for md in [d / "SKILL.md", *sorted((d / "references").glob("*.md"))] if (d / "references").exists() else [d / "SKILL.md"]:
            for target in LINK.findall(md.read_text()):
                if re.match(r"[a-z]+:", target) or target.startswith("/"):
                    continue
                if not (md.parent / target).exists():
                    errors.append(f"{md.relative_to(ROOT)}: broken link {target}")
        for p, body in readmes.items():
            if f"`{d.name}`" not in body and f"{d.name}/" not in body:
                errors.append(f"{p}: does not list {d.name}")
    if "--links" in sys.argv:
        for base in (Path.home() / ".claude/skills", Path.home() / ".codex/skills", Path.home() / ".agents/skills"):
            if base.exists():
                for e in base.iterdir():
                    if e.is_symlink() and not e.exists():
                        errors.append(f"broken symlink: {e}")
    for e in errors:
        print("ERROR", e)
    print(f"Checked {count} skills, {len(errors)} problems")
    return 1 if errors else 0


sys.exit(main())
