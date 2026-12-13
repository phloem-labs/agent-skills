# AGENTS.md

Guidance for AI agents working in this repository.

## What this repo is

Phloem's agent skills, in the [Agent Skills](https://agentskills.io)
format, plus a Claude Code plugin that installs the skills and the Phloem MCP
server together.

**This repository is generated.** Every file is written from Phloem's own
source by an export, and the next export replaces any hand edit. Change a
skill there, not here; a pull request here is applied there by a maintainer.

```
skills/phloem/SKILL.md          # the entry skill: core rules, CLI, MCP
skills/phloem/references/       # guides the skill loads when needed
skills/phloem-<task>/SKILL.md   # one skill per task, beside it
.claude-plugin/marketplace.json # Claude Code plugin marketplace
.mcp.json                       # the Phloem MCP server the plugin adds
skills.sh.json                  # how skills.sh groups the skills
scripts/check.py                # checks skills, manifests and versions
CHANGELOG.md                    # one section per release
```

## Rules

- Keep `SKILL.md` short. Detail goes in `references/`, linked from
  `SKILL.md` with a line that says when the agent MUST read it.
- Every command and flag must match the current `phloem` CLI and the docs
  at https://phloem.ai/docs. Check the docs; don't write from memory.
- Write only what is in the public docs. No internal hosts, unreleased
  features, customer names, tokens or credentials.
- A new skill goes in `skills/phloem-<name>/`; the export lists it in
  `.claude-plugin/marketplace.json`, `skills.sh.json` and the README.
- A skill for something not in a release yet says so in one line under its
  title: "Available from Phloem <version>".
- Run `python3 scripts/check.py` before you commit. CI runs it on every PR.

## Releasing

1. The version is set once in Phloem's source and written into every
   skill's `metadata.version` and both places in
   `.claude-plugin/marketplace.json`. `check.py` fails if they differ.
2. The export carries a `CHANGELOG.md` section headed with the new version.
3. Merge, then push a tag `v<version>`. The release workflow checks the tag
   against the skills and publishes a GitHub release with them packaged.
