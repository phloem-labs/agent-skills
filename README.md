# Phloem agent skills

An Agent Skill that teaches AI agents to install Phloem, use the Phloem MCP,
and set up and use Phloem's connectors. Works with Claude Code, Codex,
Cursor, OpenCode and other agents that read the
[Agent Skills](https://agentskills.io) format.

## Install

### Any agent

```bash
npx skills add phloem-labs/agent-skills
```

Pick one agent with `-a claude-code`.

### Claude Code plugin

The plugin installs the skill and the Phloem MCP server together:

```
/plugin marketplace add phloem-labs/agent-skills
/plugin install phloem@phloem-agent-skills
```

The first time Claude Code uses the server, it opens your browser on your
Phloem account to choose **Allow**.

### By hand

Copy `skills/phloem/` into your agent's skills directory, for example
`~/.claude/skills/phloem/`.

## Available skills

### phloem

Everything Phloem: what it is, the `phloem` CLI, the Phloem MCP server and
fixing a connection, with guides it loads when needed.

**Use when:**

- Putting Phloem on a server, test rig, lab computer or desktop
- Setting up a connector for an instrument, PLC, DAQ, recording,
  engineering tool or cloud source
- Finding test runs, querying recorded data or checking devices
- Using the `phloem` CLI or connecting an AI tool to the Phloem MCP
- Fixing errors from any of these

| File | Covers |
|---|---|
| [`SKILL.md`](skills/phloem/SKILL.md) | What Phloem is, core rules, the CLI, the Phloem MCP and fixing a connection |
| [`references/install.md`](skills/phloem/references/install.md) | Putting Phloem on a machine: picks headless phloemd or Phloem Computer |
| [`references/install-server.md`](skills/phloem/references/install-server.md) | Headless phloemd on a Linux server, and enrolling it |
| [`references/install-desktop.md`](skills/phloem/references/install-desktop.md) | Phloem Computer on macOS, Windows or Linux |
| [`references/connectors.md`](skills/phloem/references/connectors.md) | Finding, setting up and using any of Phloem's connectors |

## Usage

Once installed, the agent uses the skill on its own when a task involves
Phloem. For example:

```
Install Phloem on this Linux test server and enrol it
```

```
Connect our bench power supply to Phloem and record its output
```

```
Which runs on rig-3 failed last week, and on which step?
```

```
Set up the Phloem MCP for Cursor
```

## Skill structure

```
skills/<name>/SKILL.md        # instructions for the agent
skills/<name>/references/     # guides the skill loads when needed
.claude-plugin/marketplace.json  # Claude Code plugin
.mcp.json                     # Phloem MCP server added by the plugin
skills.sh.json                # grouping on skills.sh
scripts/check.py              # checks skills, manifests and versions
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Agents working in this repo should
read [AGENTS.md](AGENTS.md). Changes are listed in
[CHANGELOG.md](CHANGELOG.md).

## Licence

Apache 2.0, the same as the Phloem SDKs. See [LICENSE](LICENSE).
