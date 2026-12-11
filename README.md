# MuseOnPC

**Your cloud AI, working on your project — without handing over your whole PC.**

MuseOnPC is a small local agent that lets an AI assistant in the cloud
read and write files inside **one project folder you choose**, during
**work sessions you approve**, with **every write backed up, shown as
a diff, and committed to Git immediately**. Close the window and
access ends instantly.

Born in Angola while building *KingsOfAngola*, a game about Queen
Njinga: in one night, a cloud AI and a first-time developer went from
a greybox arena to a complete three-wave battle — every script
written through this bridge, every change a commit.

> MuseOnPC is an independent project, not affiliated with Meta.

## Why not just give the AI your whole computer?

Because trust needs boundaries:

- **Single root** — the AI only ever sees the one folder you pick.
- **Approved sessions** — you approve the plan; the AI works inside it.
- **Every write is a commit** — diff visible, backup kept, history
  you can rewind.
- **Kill switch** — the agent runs only while you keep it open.
- **No delete, no move** — the most destructive operations simply
  don't exist.
- **Credential files blocked** — `.env`, private keys and VCS/engine
  internals are never touched.

## What it can do

Any file-based work: games, websites, apps, diagnostics, finding and
fixing bugs, documents, project organisation — any file type, text
or binary, up to 5 MB per write.

## Open-core

- **Open source (this repo):** the local agent and its protocol —
  the part that touches your files, open for public audit.
- **MuseOnPC Pro (10 USD/month):** pairing relay (no VPN setup),
  desktop app with session approvals and diff viewer, audit history,
  teams and support.

## Quick start (agent)

Requires Python 3.10+ (standard library only, no dependencies).

1. Copy `agent/config.example.json` to `agent/config.json` and set
   `"raiz"` to your project folder.
2. Run `python agent/agent.py --modo local` for same-machine use, or
   `--modo tailscale` to reach it from your AI over your private
   Tailscale network (allowlist your AI device in `ips_permitidos`,
   or use the generated token).
3. Endpoints: `GET /health /list /read /search`, `POST /write`.

See [SECURITY.md](SECURITY.md) for the safety model.

## Status

Beta preparation. The agent is proven in daily use (v0.4); the
desktop app, pairing relay and MCP adapter are in development.
Join the waitlist at museonpc.com.
