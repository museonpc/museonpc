# Connect MuseOnPC to Muse — step by step

Muse is MuseOnPC's primary assistant. You connect once; after that,
each session is just opening MuseOnPC and approving the plan.

## What you need

- A Windows PC with `MuseOnPC.exe` (see BETA.md to install).
- A free Tailscale account, with the app installed and connected
  on the PC.
- Your Muse with access to your Tailscale network (during the
  beta, this part is done with you, step by step, in the first
  accompanied session).

## Step 1 — Prepare the PC

1. Install Tailscale from tailscale.com and sign in.
2. Confirm the PC appears on your network with a `100.x.y.z`
   address (Tailscale icon near the clock).
3. Open `MuseOnPC.exe` and choose the project folder. The window
   shows **tailscale mode** and the agent's address.

## Step 2 — Authorize Muse in the agent

The agent only accepts requests from devices you authorize:

1. Close MuseOnPC.
2. Open `config.json` next to the `.exe`.
3. In `"ips_permitidos"`, put your Muse device's Tailscale address
   (shown during the accompanied session):
   `"ips_permitidos": ["100.x.y.z"]`
4. Reopen MuseOnPC and confirm the project (**Yes**).

Never share `token.txt` in chats — with the allowlist, you do not
even need it.

## Step 3 — Ask Muse to create the connector

There is no "add custom connector" button in Muse's settings —
Muse itself creates the connector, at your request. Say, in chat:

> "Connect to my MuseOnPC at
> `http://<pc-name>.<your-network>.ts.net:8765` and save that
> connection as a custom connector."

(your PC's MagicDNS name on Tailscale, shown in the Tailscale
console; the `100.x.y.z:8765` address also works)

Muse prepares the connection and shows you a secure link to
confirm. No password to invent: authorization is the agent's
allowlist, on your PC's side. From then on, the connector is saved
and later sessions are just opening MuseOnPC and approving the
plan.

## Step 4 — First session

1. With MuseOnPC open on the right project, ask Muse:
   "Connect to MuseOnPC and show me the project structure."
2. Muse reads the folder and confirms the session plan with you
   before writing any file.
3. Every write appears in the agent window, with backup, diff and
   an immediate Git commit. **Closing the window cuts access
   instantly.**

## Switching projects

Close and reopen MuseOnPC; in the picker choose **No** and point
to the other folder. Muse then sees only that project — one
folder at a time, always.

## Troubleshooting

- **401 Unauthorized**: Muse's address is not in `ips_permitidos`,
  or you edited another folder's `config.json`. Check the file
  next to the `.exe` and restart the agent.
- **Muse cannot reach the agent**: Tailscale off on one side, or
  the MuseOnPC window closed.
- **Wrong root**: the agent window shows the allowed folder; if it
  is not the project you want, switch in the launch picker.

---

Beta note: today the Muse ↔ MuseOnPC connection is configured
once, with accompaniment. The Pro version replaces steps 2–3 with
a 6-digit pairing code, no Tailscale needed.
MuseOnPC is an independent project, not affiliated with Meta.

---

# Ligar o MuseOnPC à Muse (português, resumo)

1. **PC**: Tailscale ligado e `MuseOnPC.exe` aberto no projeto, em
   modo tailscale.
2. **Autorizar**: põe o endereço do dispositivo da Muse em
   `"ips_permitidos"` no `config.json` junto ao `.exe` e reabre.
   Nunca partilhes o `token.txt` em chats.
3. **Conector**: não há botão nas definições — pede em conversa:
   “Liga-te ao meu MuseOnPC em `http://<pc>.<rede>.ts.net:8765` e
   guarda como conector personalizado.” A Muse prepara tudo e
   mostra um link seguro para confirmares.
4. **Sessão**: aprova o plano antes de qualquer escrita; cada
   escrita tem backup, diff e commit. Fechar a janela corta o
   acesso na hora. Trocar de projeto: reabrir e escolher **Não**
   no seletor.

MuseOnPC é um projeto independente, não afiliado à Meta.
