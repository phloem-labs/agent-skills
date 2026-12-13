---
name: phloem-workspace-data
description: Answer questions about a Phloem workspace (test runs, outcomes, devices, device configuration, recorded channel data) with the Phloem MCP tools. Use when the user asks about their runs, rigs, devices, sequences, units under test, or wants a query over their Phloem cloud data.
metadata:
  author: phloem
  version: "0.2.0"
---

# Read a Phloem workspace through MCP

The Phloem MCP server's tools act as the signed-in user and see only what they
can see. If the tools are not available, use the `phloem-connect-claude` skill
first. Full tool reference: https://phloem.ai/docs/ai/mcp/

## Tools

| Tool | Use it to |
|---|---|
| `runs_list` | list test runs, filtered by device, sequence, unit, outcome or project |
| `field_list`, `field_get` | find which run fields exist, then read one |
| `devices_list` | list devices: name, fleet, online |
| `profiles_list` | list configuration profiles and where each runs |
| `device_config_get` | a device's configuration: fleet, device, merged, last applied |
| `reservoir_query` | run read-only SQL over the workspace's cloud data |
| `search`, `call` | find an operation of a connected tool by what it does, then call it by id |
| `device_config_set` | store a device's configuration and apply it (a change) |
| `device_config_apply` | send a device its configuration now (a change) |

Every answer carries `next`: the calls that usually follow, with arguments.
Prefer them to guessing.

## How to work

1. Start narrow: `runs_list` or `devices_list` with filters, before SQL.
2. Before writing SQL, find the real names. Use `field_list` for run fields.
   For the lake, list its tables with
   `SELECT table_name FROM information_schema.tables`, then the columns of
   the one you need from `information_schema.columns`. Never guess a name.
3. Keep `reservoir_query` bounded: a time window, and aggregate in the SQL.
   `limit` defaults to 1000 rows. A result says `truncated` when it hit the
   cap; narrow the query rather than reporting partial numbers as totals.
4. Separate the three empty answers when you report: no rows matched; the
   query failed (say why); the data has not synced yet.
5. Cite what you used: the run ids, device names and the query text.

## Changes

`device_config_set` and `device_config_apply` change a real device. The server
asks the user to confirm each one. A client that cannot ask is refused.

- Propose the exact change and get the user's yes in chat before calling.
- Applying is refused while a test system is deployed on that device.
  Report the refusal; do not look for another way to apply it.
- No tool drives hardware, starts a test or moves an actuator. If asked to, say
  so and point the user to Phloem Computer.
