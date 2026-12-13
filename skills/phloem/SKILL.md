---
name: phloem
description: "Use for ANY task involving Phloem, the data platform for hardware test and engineering teams. Triggers: installing Phloem on a server, rig, lab computer or desktop (phloemd, Phloem Computer, enrolling a device); setting up or using a connector for an instrument (power supply, multimeter, scope, load, chamber), PLC or fieldbus (Modbus, OPC UA, EtherCAT, S7), DAQ (NI-DAQmx, LabJack), recording (TDMS, MCAP, ROS 2, CAN), engineering tool (MATLAB, Simulink, LabVIEW, Python, Ansys, SolidWorks, Onshape) or cloud source (S3, Postgres, Snowflake, GitHub, Jira); Phloem test runs, recorded data, devices, fleets, profiles, run fields, Trellis, Hamming, Trace; the phloem CLI; the Phloem MCP server (runs_list, reservoir_query, devices_list, search, call); connecting an AI tool to Phloem; and errors from any of these."
metadata:
  author: phloem
  version: "0.2.0"
---

# Phloem

Phloem records test hardware and engineering tools on the computers they run
on, and keeps every run, channel and result in one workspace in the cloud.
Teams reach it from Phloem Computer (the desktop app), the `phloem` CLI, the
console in the browser, and AI tools through the Phloem MCP.

## Core principles

**1. Phloem changes often. Read the current docs, not memory.**
Every docs page is also served as markdown: add `.md` to its address, for
example `https://phloem.ai/docs/ai/mcp.md`. Start from
`https://phloem.ai/docs/connectors.md` for connectors and
`https://phloem.ai/docs/cli.md` for the CLI.

**2. Discover CLI commands with `--help`. Never guess.**

```bash
phloem --help                 # top-level commands
phloem <group> --help         # e.g. phloem device --help
```

**3. The user approves anything that changes something.**
MCP tools that change a device or call a connector ask the user first. If
the tool can't ask, it refuses: tell the user, don't work around it. No
Phloem tool drives hardware on its own; never write a setpoint or output the
user didn't ask for.

**4. Never handle the user's secrets.** API keys, passwords and enrol tokens
are typed by the user into Phloem Computer, the console or a file. Never ask
for them in chat or put them on a command line.

**5. Say where an answer came from:** the run, device, connection or query.

## Reference guides

Read the one that fits before you act:

- **Installing Phloem on a device** → [references/install.md](references/install.md)
  MUST read when the user wants Phloem on a server, rig or desktop. It picks
  headless phloemd or Phloem Computer and links the steps for each.
- **Connectors** → [references/connectors.md](references/connectors.md)
  MUST read when the user wants to set up or use an instrument, PLC, DAQ,
  recording, engineering tool or cloud source, or call one through the MCP.

## Skills for one task

Installed beside this one. Load the one that fits:

| Task | Skill |
|---|---|
| Install, enrol, update or remove Phloem on a Linux server | `phloem-install-server` |
| Connect Claude Code, Cursor, Codex or claude.ai to the Phloem MCP | `phloem-connect-claude` |
| Answer questions about runs, devices and recorded data | `phloem-workspace-data` |
| Make or fix a chart or dashboard in the console | `phloem-charts-and-dashboards` |
| Write or fix an analysis notebook over many runs | `phloem-notebook` |
| Design the screen a Trellis test is run from | `phloem-trellis-dashboard` |
| Read or edit a SolidWorks model | `phloem-solidworks-model` |

## The Phloem MCP

Setup is one command, documented at `https://phloem.ai/docs/ai/mcp.md`:

```bash
phloem login
phloem mcp setup claude-code      # or: cursor, codex. --print shows the entry
```

Then use the tools:

- Start broad with `devices_list` and `runs_list`, then narrow.
- For numbers across many runs, query with `reservoir_query` (read-only SQL)
  instead of paging through `runs_list`.
- To use a connected tool, `search` for the operation, then `call` it with
  the id and parameters `search` returned. Never guess ids.
  [references/connectors.md](references/connectors.md) has the detail.

**When it doesn't connect**, in order:

1. Tools missing: the user may not have finished sign-in. The first use opens
   their browser on their Phloem account to press **Allow**. Ask them to
   finish it and reload the session.
2. Still failing: run `phloem mcp setup <tool>` again.
3. Access removed: the user restores it under **Profile › Editors** in their
   Phloem account.
4. Offline, or nobody signed in: use the `phloem` CLI on this device instead.
   `phloem runs`, `phloem reservoir` and `phloem connector` cover most of
   what the tools do. `phloem doctor` checks the device's setup.

## Feedback

If this skill gave wrong guidance or is missing something, tell the user and
point them to https://github.com/phloem-labs/agent-skills/issues.
