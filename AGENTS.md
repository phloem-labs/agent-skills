# AGENTS.md

Guidance for AI agents working in this repository.

## What this repo is

The Phloem agent skill, in the [Agent Skills](https://agentskills.io)
format, plus a Claude Code plugin that installs the skill and the Phloem MCP
server together.

```
skills/phloem/SKILL.md          # the skill: core rules, CLI, MCP
skills/phloem/references/       # guides the skill loads when needed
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
- A new skill goes in `skills/phloem-<name>/`, and is added to
  `.claude-plugin/marketplace.json` and `skills.sh.json`.
- Run `python3 scripts/check.py` before you commit. CI runs it on every PR.

## Releasing

1. Bump the version in `skills/phloem/SKILL.md` (`metadata.version`) and
   in both places in `.claude-plugin/marketplace.json`. `check.py` fails if
   they differ.
2. Add a section to `CHANGELOG.md` headed with the new version.
3. Merge, then push a tag `v<version>`. The release workflow checks the tag
   against the skill and publishes a GitHub release with the skill packaged.
