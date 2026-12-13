---
name: phloem-connect-claude
description: Connect Claude Code, Cursor, Codex, the Claude desktop app or claude.ai to the user's Phloem workspace through Phloem's remote MCP server. Use when the user wants an AI assistant to read their Phloem test runs, devices or cloud data, or when Phloem MCP tools are missing or stop connecting.
metadata:
  author: phloem
  version: "0.2.0"
---

# Connect an AI tool to Phloem's MCP server

Phloem's MCP server is remote (streamable HTTP) at the workspace's address,
`https://mcp.<workspace-domain>/mcp`; on Phloem's cloud `https://mcp.phloem.ai/mcp`.
`phloem mcp setup … --print` shows the workspace's own. There is no local server. The tool signs
in itself with OAuth in the browser; the user's `phloem login` is never copied
into its config. Public guide: https://phloem.ai/docs/guides/add-mcp-to-claude/

## Prerequisite

The `phloem` CLI, signed in:

```bash
curl -fsSL https://dl.phloem.ai/cli/install.sh | sh     # Windows: irm https://dl.phloem.ai/cli/install.ps1 | iex
phloem login
```

`phloem login` opens a browser. Let the user complete it. Never type a
password for them.

## Claude Code, Cursor or Codex

```bash
phloem mcp setup claude-code     # or: cursor · codex
```

| Tool | Where the entry goes |
|---|---|
| `claude-code` | `claude mcp add-json`, user scope, named `phloem` |
| `cursor` | `~/.cursor/mcp.json`, merged beside other servers |
| `codex` | `~/.codex/config.toml`, the `[mcp_servers.phloem]` table replaced |

The entry is the URL only. In Claude Code, the server's tools appear after a
restart. The first call opens the user's browser on their Phloem account; they
press **Allow**.

## Claude desktop app, claude.ai, or any other client

1. `phloem mcp setup claude-code --print` and read the `server` line.
2. The user adds it in Claude: **Settings** › **Connectors** ›
   **Add custom connector**, then **Connect** and **Allow** in the browser.
   This is the user's action: you cannot approve it.

## Verify

Call `devices_list`. A list of the workspace's devices means it works.

Besides Phloem's own tools (`runs_list`, `reservoir_query`, `field_list`,
`field_get`, `devices_list`, `profiles_list`, `device_config_get`,
`device_config_set`, `device_config_apply`), two tools reach the workspace's
connected tools: `search` finds a function by what it does (GitHub, Onshape,
SolidWorks…), and `call` runs one by id. A change through `call` follows the
connection's change setting.

## Troubleshooting

- Tools gone or 401s: run `phloem mcp setup <tool>` again; it rewrites the entry.
- `setup` refuses with no sign-in: run `phloem login` first.
- Access is revoked from the Phloem account: **Profile** › **Editors** ›
  **Remove**. It takes effect within a minute.

See the `phloem-workspace-data` skill for using the tools once connected.
