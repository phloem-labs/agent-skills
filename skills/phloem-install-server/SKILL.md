---
name: phloem-install-server
description: Install, join, update or uninstall Phloem on a Linux server with no screen (a test PC, rack server or embedded board), running as a systemd service. Use when the user asks to put Phloem on a headless device, enrol a server into their Phloem workspace, update Phloem there, or remove it.
metadata:
  author: phloem
  version: "0.2.0"
---

# Install Phloem on a Linux server

Phloem runs on a headless Linux device as a systemd service that starts at
boot, runs as the installing user (never root), and keeps that user's data in
`~/.phloem`. Public guide: https://phloem.ai/docs/guides/install-on-a-server/

## Check first

1. Linux with systemd: `test -d /run/systemd/system`. Windows and macOS servers
   are not supported. Stop and say so.
2. x86-64 or arm64: `uname -m`.
3. The user has `sudo`. Ask before running any `sudo` command.
4. Outbound HTTPS to `phloem.ai`. If there is a proxy, add
   `--proxy http://host:port` to `install`.

## Install

```bash
curl -fsSL https://dl.phloem.ai/cli/install.sh | sh
sudo "$(command -v phloem)" install
```

The first `sudo` names the CLI in full, because `sudo` does not search
`~/.local/bin`. After the install, `sudo phloem …` works.

## Join the workspace: pick one

**An admin approves it live.** Run as the service's user, not with `sudo`:

```bash
phloem device enrol <device-name>
```

It prints a link. The user opens it and an admin presses **Enrol device**. If
the browser is on another computer, the user pastes the code it shows into the
terminal. Wait for `enrolled`.

**An enrol token, nobody present.** The user makes it in their Phloem account:
**Devices** › **Add a server**.

- Never put the token on a command line, in a file you commit, or in your own
  output. A command line is kept in shell history and visible to other users.
- Have the user paste it into a file they create:
  `(umask 077; cat > phloem-enrol-token)`
- Then:

```bash
sudo "$(command -v phloem)" install --enrol-token-file phloem-enrol-token && rm phloem-enrol-token
```

If the service is already installed, use
`phloem device enrol --token-file phloem-enrol-token` instead.

## Verify

- The device is listed under **Active** on the **Devices** page of the
  user's Phloem account.
- `phloem status` shows the device, its workspace and `restarted by: systemd`.
- Logs: `journalctl -u phloemd`.

## Update

| Command | Effect |
|---|---|
| `phloem update --check` | is a newer release out (no root) |
| `sudo phloem update` | update; refuses while inputs run |
| `sudo phloem update --now` | update anyway; names what it interrupts. Ask the user first: it stops recordings |
| `sudo phloem update --rollback` | back to the previous release |

A release that does not start within two minutes is rolled back by itself.

## Uninstall

- `sudo phloem uninstall` removes the service and program files. Recordings,
  settings and the device identity stay in `~/.phloem`, and a reinstall is the
  same device.
- `phloem device remove <device-name>` signs the device out of the
  workspace.
- `sudo phloem uninstall --purge` also deletes `~/.phloem`: recordings, the
  device key and its sign-in. This cannot be undone. Show the user what it
  lists and get an explicit yes first.

## Options

`--run-as <user>` (another account owns the service and its data),
`--ring beta`, `--proxy <url>`, `--enrol-token-file <path>`. Re-running
`sudo phloem install` is safe: it keeps the data and restarts only on a change.

## When something fails

- A device (serial, USB, camera) is not found: the user needs the `dialout`,
  `plugdev` or `video` group, then re-run `sudo phloem install`.
- `install` refuses because `/etc/systemd/system/phloemd.service` exists and
  Phloem did not write it. Do not delete it. Ask the user who set it up.
