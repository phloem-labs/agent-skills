# Phloem connectors

A connector brings one kind of hardware, file or tool into Phloem. There are
about 95, and each has its own docs page. This skill is how to find the right
one, set it up and use it. Read the connector's own page for its fields and
operations; don't rely on memory.

## 1. Find the connector

1. Fetch `https://phloem.ai/docs/connectors.md`, the list of every connector.
2. Fetch the connector's page as markdown, for example
   `https://phloem.ai/docs/connectors/modbus.md`. It lists what you need,
   the setup steps, the connection fields and what the connector can do.
3. No match: say so. A device that speaks Modbus or OPC UA may still work
   through that protocol's connector, and an HTTP API through the **OpenAPI**
   connector. Check that page before offering it.

Each page says where the connector runs:

| Runs | Means |
|---|---|
| **On your machine** | Installed on the computer wired to the hardware or running the tool. It keeps working offline. That machine needs Phloem first: see [install.md](install.md). |
| **In the Phloem cloud** | Nothing to install. Added once in the console, then the whole workspace can use it. |

## 2. Set it up

**On your machine, with Phloem Computer:** the user installs the connector
from the **Connectors** screen, then adds an input with **Add input**, fills
in the fields from the docs page and presses **Test connection**.

**On your machine, headless phloemd** (run on that machine):

```bash
phloem extension list                          # connectors installed here
phloem extension install <type>                # e.g. modbus, matlab
phloem source set <name> --driver <type> --params '<json>'
phloem source verify <name>                    # opens it, says what it found
```

Take the parameter names from the docs page's connection fields. To set many
inputs at once, write a configuration document and `phloem apply` it. Check
the flags with `phloem source --help` first.

**In the cloud:** the user adds it in the console (**Connectors**, **Add
connector**), or from the CLI with the settings in a file so secrets never
reach the command line:

```bash
phloem connector add <type> --name <name> --config settings.json
phloem connector list
```

The user writes the credentials into that file or the console form
themselves. Never ask for keys in chat.

Before you rely on a new connection, make sure **Test connection** passed, or
call the connector's test operation if it has one.

## 3. Use it through the Phloem MCP

Connectors are not separate MCP servers. Every operation goes through two
tools:

1. `search`, with what you want (`{"query": "mass properties"}`) and the
   connector's `type` if you know it (`{"type": "matlab"}`). Each hit gives
   the operation's id, its parameters, whether it reads or changes something,
   and the connections (machines or accounts) that offer it.
2. `call`, with the id and parameters exactly as `search` returned them. If
   several connections offer it, pass `connection`; the tool refuses with the
   list if you don't. `call` asks the user before it runs.

If `search` finds nothing for a connector, it isn't set up in this workspace,
or its machine is offline: `devices_list` shows which.

Without the MCP, a cloud connector's operation also runs from the CLI:
`phloem connector run <connector> <operation> --input '<json>'`.

## Rules

- **Read before you change.** Read the current value, show it, then change
  it, then read it back.
- **Hardware moves.** Never write a setpoint, output or command the user
  didn't ask for, and never on a rig you weren't told to use. Tell the user
  what the device does if the connection drops when the docs page says.
- **Files are the user's.** For CAD and tools that save files, change only
  the model the user named, and save over a file only on their yes. Prefer
  saving as a new file while they're exploring.
- **Some calls start fresh.** Tools like MATLAB run each call in a new
  session. Put everything a result needs into one call.
- **Check the page's caveats.** If it has a "Not yet checked on real
  hardware" section that covers the user's device, tell them.
- **Cloud changes can be switched off.** An admin sets each change to
  Allowed, Needs approval or Off on the connector's page. If a change is
  refused, tell the user who can turn it on.
