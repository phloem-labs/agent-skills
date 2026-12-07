"""Check the repo: every skill's format, names, links and size limits, and
that the plugin manifest, skills.sh.json and versions agree with the skills.

Usage: python3 scripts/check.py   (exit 1 on any problem; needs PyYAML)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
ROOT = REPO / "skills"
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


def load_json(rel: str, problems: list[str]) -> dict:
    try:
        return json.loads((REPO / rel).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        problems.append(f"{rel}: {e}")
        return {}


def check_manifests(skills: dict[str, str], problems: list[str]) -> None:
    """Plugin manifest, MCP config and skills.sh.json must match the skills."""
    market = load_json(".claude-plugin/marketplace.json", problems)
    mcp = load_json(".mcp.json", problems)
    listing = load_json("skills.sh.json", problems)
    if mcp and not mcp.get("mcpServers"):
        problems.append(".mcp.json: needs mcpServers")
    versions = {f"skills/{n}/SKILL.md": v for n, v in skills.items()}
    if market:
        versions[".claude-plugin/marketplace.json metadata"] = market.get("metadata", {}).get("version")
        for plugin in market.get("plugins", []):
            versions[f".claude-plugin/marketplace.json plugin {plugin.get('name')}"] = plugin.get("version")
            for path in plugin.get("skills", []):
                if (REPO / path).name not in skills:
                    problems.append(f"marketplace.json: plugin {plugin.get('name')} lists {path}, which isn't a skill")
    if listing:
        grouped = [s for g in listing.get("groupings", []) for s in g.get("skills", [])]
        for name in grouped:
            if name not in skills:
                problems.append(f"skills.sh.json: lists {name}, which isn't a skill")
    if len(set(versions.values())) > 1:
        problems.append("versions differ: " + ", ".join(f"{k}={v}" for k, v in versions.items()))
    elif versions:
        print(f"ok  version {next(iter(versions.values()))} everywhere")


def main() -> int:
    problems: list[str] = []
    skills: dict[str, str] = {}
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
        skills[name] = str((fm.get("metadata") or {}).get("version"))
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
    check_manifests(skills, problems)
    for p in problems:
        print(f"error: {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
