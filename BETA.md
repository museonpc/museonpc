# MuseOnPC — Beta tester guide

Thanks for testing MuseOnPC. In 10 minutes your AI is working on a
project on your PC — only inside the folder you choose, every write
recorded as a Git commit.

## 1. Before you start

- A Windows 10/11 PC.
- A free [Tailscale](https://tailscale.com) account, installed and
  connected on the PC (the private network your AI uses to reach
  the agent; nothing is exposed to the internet).
- Your project in a folder, ideally with Git initialized
  (`git init`) — that is what gives every write its history.

## 2. Install

1. Download `MuseOnPC.exe` from your invite link and keep it in its
   own folder, e.g. `Documents\MuseOnPC`.
2. Double-click. Windows may warn about an "unknown publisher"
   (SmartScreen) because the beta is not code-signed yet: click
   **More info → Run anyway**.
3. On first launch, choose the **project folder**. The AI only ever
   sees that folder. You can switch projects at every launch.

## 3. Pair

The agent only accepts requests from devices you authorize. Your
invite includes your AI device's address:

1. Close MuseOnPC.
2. Open `config.json` next to the `.exe` and put that address in
   `"ips_permitidos": ["100.x.y.z"]`.
3. Reopen MuseOnPC and confirm the project (**Yes**).

The agent window shows its address and logs every request with its
origin. **Closing the window cuts access immediately.**

## 4. First session

1. Tell your AI what you want to do and approve the session plan.
2. The AI reads and writes inside the folder; every write shows in
   the agent window, backs up the previous version and creates a
   Git commit of that file only.
3. Afterwards, review the commits (`git log`) — any write can be
   reverted. The AI cannot delete or move files, nor touch `.env`,
   keys or `.git` folders.

## 5. Troubleshooting

- **401 Unauthorized**: your AI's address is not in
  `ips_permitidos`, or you edited another folder's `config.json`.
  Check the file next to the `.exe` and restart the agent.
- **The AI cannot reach the agent**: Tailscale is off on one side,
  or the MuseOnPC window is closed.
- **Wrong folder**: close and reopen; in the picker choose **No**
  and point to the right folder.

## 6. Feedback

After your first session, answer 4 questions (invite email): did
you connect unaided? Did the AI write where it should? Did you
feel safe? Would you pay for automatic pairing?

MuseOnPC is an independent project, not affiliated with Meta.

---

# Guia do testador beta (português)

Obrigado por testares o MuseOnPC. Em 10 minutos tens a tua IA a
trabalhar num projeto no teu PC — só na pasta que escolheres, com
cada escrita registada num commit Git.

1. **Antes**: PC Windows, Tailscale gratuito ligado, projeto numa
   pasta idealmente com Git (`git init`).
2. **Instalar**: guarda o `MuseOnPC.exe` numa pasta própria, duplo
   clique (no aviso do SmartScreen: **Mais informações → Executar
   mesmo assim**) e escolhe a pasta do projeto no primeiro arranque.
3. **Emparelhar**: fecha o MuseOnPC, põe o endereço do dispositivo
   da tua IA em `"ips_permitidos"` no `config.json` junto ao
   `.exe`, reabre e confirma o projeto (**Sim**). Fechar a janela
   corta o acesso imediatamente.
4. **Primeira sessão**: aprova o plano com a IA; cada escrita
   aparece na janela do agente, com backup, diff e commit Git.
   Revê com `git log` e reverte o que quiseres. A IA não apaga nem
   move ficheiros, nem toca em `.env`, chaves ou `.git`.
5. **Problemas**: 401 = endereço fora da lista ou `config.json`
   errado; sem ligação = Tailscale desligado ou janela fechada;
   pasta errada = reabrir e escolher **Não** no seletor.
6. **Feedback**: conseguiste ligar sem ajuda? A IA escreveu onde
   devia? Sentiste-te seguro? Pagarias pela versão com
   emparelhamento automático?

MuseOnPC é um projeto independente, não afiliado à Meta.
