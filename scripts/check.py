"""Check every skill: Agent Skills format, names, links and size limits.

Usage: python3 scripts/check.py   (exit 1 on any problem; needs PyYAML)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent / "skills"
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK = re.compile(r"\]\(((?!https?://|#)[^)]+)\)")
MAX_FILE = 100_000   # Claude's skill scan: 100 KB a file
MAX_SKILL = 400_000  # and 400 KB a skill


def frontmatter(text: str) -> dict:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise ValueError("no YAML frontmatter")
    fm = yaml.safe_load(m.group(1))
    if not isinstance(fm, dict) or not fm.get("name") or not fm.get("description"):
        raise ValueError("frontmatter needs name and description")
    return fm


def main() -> int:
    problems: list[str] = []
    for skill_md in sorted(ROOT.glob("*/SKILL.md")):
        folder = skill_md.parent
        name = folder.name
        try:
            fm = frontmatter(skill_md.read_text(encoding="utf-8"))
        except ValueError as e:
            problems.append(f"{name}/SKILL.md: {e}")
            continue
        if fm["name"] != name:
            problems.append(f"{name}: name {fm['name']!r} must match its folder")
        if not NAME.match(name) or len(name) > 64:
            problems.append(f"{name}: name must be lowercase-hyphenated, 64 characters at most")
        if name != "phloem" and not name.startswith("phloem-"):
            problems.append(f"{name}: name should be phloem or start with phloem-")
        if len(fm["description"]) > 1024:
            problems.append(f"{name}: description is over 1024 characters")
        files = {p.relative_to(folder).as_posix(): p.read_bytes()
                 for p in sorted(folder.rglob("*")) if p.is_file() and not p.name.startswith(".")}
        for rel, data in files.items():
            if len(data) > MAX_FILE:
                problems.append(f"{name}/{rel}: over 100 KB")
            if rel.endswith(".md"):
                for target in LINK.findall(data.decode("utf-8")):
                    resolved = (Path(rel).parent / target).as_posix()
                    if resolved not in files:
                        problems.append(f"{name}/{rel}: links to {target}, which isn't in the skill")
        total = sum(len(d) for d in files.values())
        if total > MAX_SKILL:
            problems.append(f"{name}: over 400 KB")
        print(f"ok  {name:20} {len(files)} files, {total} bytes")
    for p in problems:
        print(f"error: {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
