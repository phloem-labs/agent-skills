# Phloem agent skills

Agent Skills that teach AI agents to install Phloem, use the Phloem MCP,
set up and use Phloem's connectors, and build charts, dashboards and
notebooks over test runs. Works with Claude Code, Codex, Cursor, OpenCode and
other agents that read the [Agent Skills](https://agentskills.io) format.

## Install

### Any agent

```bash
npx skills add phloem-labs/agent-skills
```

Pick one agent with `-a claude-code`.

### Claude Code plugin

The plugin installs every skill and the Phloem MCP server together:

```
/plugin marketplace add phloem-labs/agent-skills
/plugin install phloem@phloem-agent-skills
```

The first time Claude Code uses the server, it opens your browser on your
Phloem account to choose **Allow**.

### By hand

Copy the folders under `skills/` into your agent's skills directory, for
example `~/.claude/skills/phloem/`. Start with `phloem`; each of the others
covers one task.

## Available skills

### phloem

Everything Phloem: what it is, the `phloem` CLI, the Phloem MCP server and fixing a connection, with guides it loads when needed.

**Use when:**

- Putting Phloem on a server, test rig, lab computer or desktop
- Setting up a connector for an instrument, PLC, DAQ, recording, engineering tool or cloud source
- Finding test runs, querying recorded data or checking devices
- Using the `phloem` CLI or connecting an AI tool to the Phloem MCP
- Fixing errors from any of these

| File | Covers |
|---|---|
| [`SKILL.md`](skills/phloem/SKILL.md) | When to use it, and the steps |
| [`references/connectors.md`](skills/phloem/references/connectors.md) | Phloem connectors |
| [`references/install-desktop.md`](skills/phloem/references/install-desktop.md) | Phloem Computer on a desktop |
| [`references/install.md`](skills/phloem/references/install.md) | Install Phloem on a device |

Guide: https://phloem.ai/docs/

### phloem-install-server

Install, enrol, update or remove headless Phloem on a Linux server, running as a systemd service.

**Use when:**

- Putting Phloem on a test PC, rack server or embedded board with no screen
- Enrolling a server into a workspace, by an admin's approval or an enrol token
- Updating, rolling back or uninstalling it

| File | Covers |
|---|---|
| [`SKILL.md`](skills/phloem-install-server/SKILL.md) | When to use it, and the steps |

Guide: https://phloem.ai/docs/guides/install-on-a-server/

### phloem-connect-claude

Connect Claude Code, Cursor, Codex, the Claude desktop app or claude.ai to the Phloem MCP server.

**Use when:**

- An AI tool should read the workspace's runs, devices or data
- The Phloem MCP tools are missing or stop connecting

| File | Covers |
|---|---|
| [`SKILL.md`](skills/phloem-connect-claude/SKILL.md) | When to use it, and the steps |

Guide: https://phloem.ai/docs/guides/add-mcp-to-claude/

### phloem-workspace-data

Answer questions about runs, devices, device configuration and recorded data with the Phloem MCP tools.

**Use when:**

- Which runs failed, on which device, under which sequence
- A query over the workspace's cloud data
- Reading or changing a device's configuration

| File | Covers |
|---|---|
| [`SKILL.md`](skills/phloem-workspace-data/SKILL.md) | When to use it, and the steps |

Guide: https://phloem.ai/docs/ai/mcp/

### phloem-charts-and-dashboards

Build, fix or review a dashboard of saved charts in the console, end to end: find the data, verify each chart, lay it out, then run its design check.

Available from Phloem 0.1.155 for the `phloem chart` and `phloem dashboard` commands and the `channels_list` and `dashboard_check` tools; the console and the other MCP tools have it now.

**Use when:**

- Creating or changing a chart or dashboard
- Choosing a chart for a question, and comparing runs on one

| File | Covers |
|---|---|
| [`SKILL.md`](skills/phloem-charts-and-dashboards/SKILL.md) | When to use it, and the steps |

Guide: https://phloem.ai/docs/guides/design-charts-and-dashboards/

### phloem-notebook

Author or fix a cloud notebook: an analysis over a set of test runs, in the console.

Available from Phloem 0.1.155 for the `phloem notebook` commands; the console and the MCP tools have it now.

**Use when:**

- Writing or editing a notebook's text
- Analysing many runs side by side

| File | Covers |
|---|---|
| [`SKILL.md`](skills/phloem-notebook/SKILL.md) | When to use it, and the steps |

Guide: https://phloem.ai/docs/guides/analyse-runs-in-a-notebook/

### phloem-trellis-dashboard

Design or fix a Trellis dashboard, the screen a person runs a test from in Phloem Computer.

Available from Phloem 0.1.155.

**Use when:**

- Writing, laying out or reviewing a `.dashboard` file
- The view for a thermal vacuum, vibration, static fire or soak test

| File | Covers |
|---|---|
| [`SKILL.md`](skills/phloem-trellis-dashboard/SKILL.md) | When to use it, and the steps |

Guide: https://phloem.ai/docs/guides/design-a-trellis-dashboard/

### phloem-solidworks-model

Read and edit SolidWorks models through Phloem's SolidWorks connector.

**Use when:**

- Mass properties, dimensions, the feature tree or custom properties of an open part
- Changing a dimension, then rebuilding and saving
- Setting the connector up on a Windows computer

| File | Covers |
|---|---|
| [`SKILL.md`](skills/phloem-solidworks-model/SKILL.md) | When to use it, and the steps |

Guide: https://phloem.ai/docs/guides/connect-solidworks/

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

```
Build me a dashboard of the newest cycle run's cell spread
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

## Where this comes from

This repository is generated from Phloem's own source, so each skill changes
in the same commit as the product and the docs page it follows. A pull
request here is read and applied there; see [CONTRIBUTING.md](CONTRIBUTING.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Agents working in this repo should
read [AGENTS.md](AGENTS.md). Changes are listed in
[CHANGELOG.md](CHANGELOG.md).

## Licence

Apache 2.0, the same as the Phloem SDKs. See [LICENSE](LICENSE).
