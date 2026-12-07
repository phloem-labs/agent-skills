# Headless phloemd on a Linux server

For a rig, lab server or VM with no one signed in. phloemd runs as a systemd
service that starts at boot. The machine signs in as itself, not as a person,
so it needs no `phloem login`.

## Before you start

- Linux x86-64 with systemd, and `sudo`.
- The `phloem` CLI (see install.md, step 2).
- Someone who is an admin of the user's Phloem workspace, to approve the
  machine (or to create an enrol token).

## Option A: an admin approves in the browser

1. Install the service (ask the user first):

   ```bash
   sudo phloem install
   ```

   It runs phloemd as the user who ran `sudo`, and keeps its state in that
   user's `~/.phloem`. Add `--run-as <user>` to pick another user, or
   `--proxy http://host:port` if the machine reaches the internet through a
   proxy.

2. Enrol the machine with the name it should have:

   ```bash
   phloem device enrol rig-2
   ```

   It prints a link. On a machine with no browser, add `--no-browser`.

3. Give the user the link. An admin opens it in any browser and presses
   **Enrol machine**. If the browser was on another computer, the page shows a
   code: the user pastes it into the waiting terminal.

4. The terminal prints `enrolled`, the device's name and who approved it. If it
   says to restart Phloem, restart the phloemd service once
   (`systemctl list-units | grep -i phloem` shows its name).

## Option B: an enrol token, no approval step

For a machine you set up unattended, such as from a provisioning script.

1. The user creates a token in their Phloem account: **Devices**, **Add a
   server**. They save it to a file on the machine, readable only by root, for
   example `/etc/phloem/enrol-token`.
2. Install with the file:

   ```bash
   sudo phloem install --enrol-token-file /etc/phloem/enrol-token
   ```

   The service enrols itself at its first start. `PHLOEM_ENROL_TOKEN` works in
   place of the file. Never pass the token itself as an argument.

## Check it worked

- The machine is listed under **Active** on the account's **Devices** page,
  with who signed it in.
- `systemctl status` on the phloemd service shows it running.

## Later

| To | Run |
|---|---|
| Update phloemd and the CLI | `sudo phloem update` |
| Stop and remove the service (keeps key, credential and data) | `sudo phloem uninstall` |
| Remove everything | `sudo phloem uninstall --purge` (ask the user first) |
| Sign the machine out of the workspace | `phloem device remove rig-2` on the machine |

Full reference: https://phloem.ai/docs/guides/connect-a-computer and
https://phloem.ai/docs/cli/install
