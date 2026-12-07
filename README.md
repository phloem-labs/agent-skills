# Phloem skills

An Agent Skill that teaches an AI agent to install Phloem, use the Phloem
MCP, and set up and use Phloem's connectors.

One skill, `phloem`, in the Agent Skills format. Its `SKILL.md` covers
working with Phloem and the Phloem MCP, and loads detailed guides when needed:

| File | Covers |
|---|---|
| [`SKILL.md`](skills/phloem/SKILL.md) | What Phloem is, core rules, the CLI, the Phloem MCP and fixing a connection |
| [`references/install.md`](skills/phloem/references/install.md) | Putting Phloem on a machine: picks headless phloemd or Phloem Computer |
| [`references/install-server.md`](skills/phloem/references/install-server.md) | Headless phloemd on a Linux server, and enrolling it |
| [`references/install-desktop.md`](skills/phloem/references/install-desktop.md) | Phloem Computer on macOS, Windows or Linux |
| [`references/connectors.md`](skills/phloem/references/connectors.md) | Finding, setting up and using any of Phloem's connectors |

## Install

Into Claude Code, Codex, Cursor, OpenCode and other agents:

```bash
npx skills add phloem-labs/agent-skills
```

Pick one agent with `-a claude-code`.

**By hand.** Copy `skills/phloem/` into your agent's skills directory,
for example `~/.claude/skills/phloem/`.

## Layout

```
skills/<name>/SKILL.md        # one folder per skill (Agent Skills format)
skills/<name>/references/     # extra files the skill loads when needed
scripts/check.py              # checks every skill against the format and size limits
```

## Writing a skill

- The folder name is the skill's `name`: lowercase letters, digits and
  hyphens: `phloem` or starting with `phloem-`.
- `description` says what the skill does and when to use it, in under 1024
  characters. Agents choose skills by it.
- Keep `SKILL.md` short and put detail in `references/`. Each file stays
  under 100 KB and each skill under 400 KB, so Claude's skill scan takes it.
- Every command must match the current CLI and the docs at
  https://phloem.ai/docs.
- Run `python3 scripts/check.py` before you push.

## Licence

Apache 2.0, the same as the Phloem SDKs. See [LICENSE](LICENSE).
