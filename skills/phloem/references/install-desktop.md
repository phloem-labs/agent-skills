# Phloem Computer on a desktop

For a Mac, a signed-in Windows desktop or a Linux desktop that someone uses.
Phloem Computer is the desktop app; it runs phloemd inside it and is where
desktop connectors such as SolidWorks run.

## 1. Download

The installers are behind the user's sign-in, so the user downloads them:
**Downloads** in their Phloem account, https://account.phloem.ai/downloads.
No account yet: https://account.phloem.ai/sign-up.

| OS | File | Install |
|---|---|---|
| macOS (Apple silicon only) | `.dmg` | Open it and drag Phloem to Applications |
| Windows | `.exe` | Run it. It also upgrades an existing install in place |
| Debian or Ubuntu | `.deb` | `sudo apt install ./Phloem-<version>-amd64.deb` |
| Other Linux | AppImage | Runs without installing, but has no launcher |

On Linux the `.deb` also puts `phloem` on the PATH. Two lines in apt's output
are harmless: `Download is performed unsandboxed as root … Permission denied`,
and `Skipping the installation of the AppArmor profile` on Ubuntu 22.04.

Upgrading a Linux machine from 0.1.22 or earlier: those builds were called
`computer`. `apt install` removes it; with `dpkg -i`, run
`sudo apt remove computer` first. Recordings in `~/.phloem` are kept.

## 2. Connect it to the workspace

The user does this in the app; nothing is typed into Computer.

1. Open Phloem Computer. The first screen reads **Connect** and the computer's
   name.
2. Press **Continue in browser**, sign in, check the workspace and press
   **Approve**.
3. Computer connects by itself.

To approve on a phone or another laptop: **Approving on another device?**,
open the link there, approve, paste the code into **Paste the code**, press
**Connect**.

**Use this computer locally** records without the cloud. Sign in later from
**Settings**, **Cloud connection**, **Sign in to cloud**.

## Check it worked

- The computer is listed under **Active** on the account's **Devices** page.
- In Computer, **Settings**, **Cloud connection** no longer offers **Sign in
  to cloud**.

## Updates

Computer updates itself: **Settings**, **Updates**, **Check for updates**,
then **Relaunch to update**. During a run it waits for the run to end.

Full reference: https://phloem.ai/docs/install and
https://phloem.ai/docs/guides/connect-a-computer
