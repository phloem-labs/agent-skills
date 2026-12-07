# Install Phloem on a machine

Phloem records test hardware and engineering tools on the machine they run on,
and syncs the data to the user's workspace in the cloud. Two things can run on
a machine:

- **phloemd, headless**: a background service for a server or rig with no one
  signed in. Linux today.
- **Phloem Computer**: the desktop app (it runs phloemd inside it). macOS
  (Apple silicon), Windows and Linux.

## 1. Pick server or desktop

Use this rule unless the user asks for the other one:

| The machine is | Install |
|---|---|
| Linux with no display, or reached over SSH with nobody signed in | headless phloemd: follow [references/server.md](install-server.md) |
| A Mac, a signed-in Windows desktop, or a Linux desktop someone uses | Phloem Computer: follow [references/desktop.md](install-desktop.md) |
| Windows Server, Windows Server Core or a headless Mac | Headless phloemd isn't released for these yet. Tell the user, and offer Phloem Computer on a signed-in desktop instead |

Check before you pick:

```bash
uname -s                                   # Linux, Darwin
echo "${DISPLAY:-}${WAYLAND_DISPLAY:-}"    # empty on a headless Linux box
```

On Windows, `$env:SESSIONNAME` is `Console` for a signed-in desktop.

## 2. Install the CLI

Both paths use the `phloem` CLI.

macOS or Linux:

```bash
curl -fsSL https://dl.phloem.ai/cli/install.sh | sh
```

Windows (PowerShell):

```powershell
irm https://dl.phloem.ai/cli/install.ps1 | iex
```

Check it: `phloem --version`.

## 3. Install and join

Follow the reference file you picked in step 1. Both end with the machine
listed under **Active** on the **Devices** page of the user's Phloem account.

## 4. Connect your AI tool

So you can read runs and call connectors from here on, add the Phloem MCP.
SKILL.md covers using it. To set it up, run:

```bash
phloem login
phloem mcp setup claude-code      # or: cursor, codex
```

## Rules

- A human approves every new machine. Never approve an enrolment, open the
  approval link as the user, or type their password. Hand them the link the
  CLI prints and wait.
- Enrol tokens go in a file (`--enrol-token-file`) or the `PHLOEM_ENROL_TOKEN`
  variable, never as a command-line argument and never into chat.
- Installing a system service and running `sudo` change the machine. Tell the
  user what you are about to run and get their yes first.
- The plan's device limit applies. If approval is refused
  at the limit, tell the user; they revoke one on the **Devices** page.
- Don't offer a workspace without an account. Ask the user to sign up at
  https://account.phloem.ai/sign-up if they have none.
