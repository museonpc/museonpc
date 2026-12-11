# Security model

MuseOnPC is built on one idea: an AI should get exactly the access
a session needs, and no more.

## Boundaries

- **Single root.** All reads and writes are confined to one folder
  chosen by the user. Path traversal (`../`) and absolute paths
  outside the root are refused.
- **Blocked always:** `.git`, `Library`, `Temp`, `Logs`, and
  credential files (`.env*`, private keys, `credentials.json`,
  `*_secret*`).
- **No destructive operations.** There is no delete or move endpoint.
- **Atomic writes with backup.** The previous version of every file
  is kept in the agent's `backups/` folder, outside the project.
- **Every write is a Git commit** of that file only, with the diff
  returned to the caller and logged in the agent window.
- **Manual start, instant stop.** The agent runs only while the user
  keeps it open. Closing the window cuts access immediately.

## Network

- `local` mode binds to `127.0.0.1` only.
- `tailscale` mode binds only to the machine's Tailscale address
  (100.64.0.0/10) and fails closed if none exists — never `0.0.0.0`,
  never the home LAN. Requests must come from an allowlisted device
  address or present the local token (`token.txt`, never transmitted
  by the agent, never logged).

## Reporting vulnerabilities

Please report security issues privately to the maintainers before
public disclosure. We aim to acknowledge within 72 hours.
