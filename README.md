<div align="center">

<img alt="MuseOnPC — your cloud AI, working on your project" src="assets/logo.png" width="220">

# MuseOnPC

**Your cloud AI, working on your project — without handing over your whole PC.**

<sub>works with&nbsp;&nbsp;**Muse · Claude · ChatGPT · Cursor · any MCP client**</sub>
<br>
<sub>for&nbsp;&nbsp;**games · websites · apps · diagnostics · bug fixing · documents**</sub>

[![GitHub stars](https://img.shields.io/github/stars/museonpc/museonpc?style=flat&logo=github&color=2f9bff)](https://github.com/museonpc/museonpc/stargazers)
[![license](https://img.shields.io/badge/license-MIT-0064e0)](#license)
[![status](https://img.shields.io/badge/status-closed%20beta-2f9bff)](#beta)
[![MCP](https://img.shields.io/badge/MCP-adapter%20included-7c3aed)](mcp/README.md)
[![platform](https://img.shields.io/badge/platform-Windows-0078d4?logo=windows&logoColor=white)](#quickstart)
[![waitlist](https://img.shields.io/badge/waitlist-join-0064e0)](https://museonpc.github.io/museonpc/)

[Quickstart](#quickstart) · [Connect Muse](CONNECT-MUSE.md) · [Why MuseOnPC](#why-museonpc) · [Security](#security-model) · [Beta guide](BETA.md) · [FAQ](#faq)

**[Join the waitlist](https://museonpc.github.io/museonpc/)** — the closed beta invites testers from the list.

</div>

---

MuseOnPC is a small local agent that lets an AI assistant in the cloud read and write files inside **one project folder you choose**, during **work sessions you approve**, with **every write backed up, shown as a diff, and committed to Git immediately**. Close the window and access ends instantly.

No full-disk access. No silent changes. No delete button.

## Quickstart

1. **Download `MuseOnPC.exe`** from your beta invite and keep it in its own folder.
2. **Double-click.** On first launch, choose the project folder your AI may work in — it only ever sees that folder.
3. **Pair your assistant.** With Muse, just ask in chat: *"Connect to my MuseOnPC and save that connection as a custom connector."* ([step-by-step](CONNECT-MUSE.md)) Other assistants connect through the included [MCP adapter](mcp/README.md).
4. **Approve the session plan** and watch every write land in the agent window, with backup, diff and a Git commit.

Requires Windows 10/11. During the beta, pairing runs over your private [Tailscale](https://tailscale.com) network — nothing is exposed to the internet. Automatic pairing with a 6-digit code is coming soon.

Prefer running from source? The agent is a single Python file with **zero dependencies** (standard library only):

```bash
python agent/agent.py --modo local     # same machine only
python agent/agent.py --modo tailscale # reachable by your cloud AI
```

## What your AI can do

| Capability | How |
|---|---|
| 📂 **Explore** | List and read files inside the chosen project folder |
| 🔎 **Search** | Full-text search across the project |
| ✍️ **Write** | Create or replace any file type, text or binary, up to 5 MB |
| 🧾 **Show its work** | Every write returns a unified diff and creates a Git commit |
| 🛟 **Undo anything** | Previous versions are backed up; any commit can be reverted |

Any file-based work: games, websites, apps, diagnostics, finding and fixing bugs, documents, project organization.

## Why MuseOnPC

Cloud AIs are powerful, but your projects live on your PC. The usual options force a bad trade: upload everything, paste code back and forth, or give an agent your whole machine. MuseOnPC is the middle path — **real access, hard boundaries**:

- **Single root** — the AI only ever sees the one folder you pick. The rest of your disk does not exist for it.
- **Approved sessions** — you approve the plan; the AI works inside it.
- **Every write is a commit** — diff visible, backup kept, history you can rewind.
- **Kill switch** — the agent runs only while you keep it open.
- **No delete, no move** — the most destructive operations simply don't exist.
- **Credential files blocked** — `.env`, private keys and VCS/engine internals are never touched.

## Security model

The rules live in the agent, not in the assistant or the adapter — so they hold no matter which AI connects:

- All reads and writes are confined to the chosen root; path traversal and outside absolute paths are refused.
- `.git`, `Library`, `Temp`, `Logs` and credential files are always blocked.
- Writes are atomic, with the previous version kept in the agent's own `backups/` folder.
- Network access binds only to your Tailscale address (never `0.0.0.0`, never your home LAN) and requires an allowlisted device or the local token.
- Manual start, instant stop. Closing the window cuts access immediately.

Full details in [SECURITY.md](SECURITY.md).

## Open-core

- **Open source (this repo):** the local agent, its protocol and the MCP adapter — the parts that touch your files, open for public audit.
- **Coming soon:** pairing relay with 6-digit codes (no VPN setup), desktop app with session approvals and diff viewer, audit history and teams.

## Beta

MuseOnPC is in **closed beta**. Testers get the Windows executable, a one-page [beta guide](BETA.md) and accompanied first sessions. Join the [waitlist](https://museonpc.github.io/museonpc/) to be invited.

## FAQ

**Which assistants work with MuseOnPC?**
Muse is the primary assistant — ask in chat and it creates the connector for you. Claude, ChatGPT, Cursor and other MCP clients connect through the included MCP adapter.

**What can the AI see?**
Only the project folder you chose, only while the agent window is open.

**Can it delete my files?**
No. There is no delete or move operation, and every write is backed up and committed.

**What if I switch projects?**
Reopen MuseOnPC and pick another folder in the launch picker. One folder at a time, always.

**Is my code uploaded anywhere?**
No. The agent runs on your PC and talks to your assistant over your private network. Nothing is exposed to the internet.

## License

MIT — see [LICENSE](LICENSE).

<div align="center">
<sub>MuseOnPC is an independent project, not affiliated with Meta.</sub>
</div>
