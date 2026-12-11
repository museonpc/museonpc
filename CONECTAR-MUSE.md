# Ligar o MuseOnPC à Muse — passo a passo

A Muse é o assistente principal do MuseOnPC. A ligação faz-se uma
vez; depois, cada sessão é só abrir o MuseOnPC e aprovar o plano.

## O que vais precisar

- PC Windows com o `MuseOnPC.exe` (ver BETA.md para instalar).
- Conta gratuita no Tailscale, com a app instalada e ligada no PC.
- A tua Muse com acesso à tua rede Tailscale (no beta, esta parte
  é feita contigo, passo a passo, na primeira sessão acompanhada).

## Passo 1 — Preparar o PC

1. Instala o Tailscale de tailscale.com e inicia sessão.
2. Confirma que o PC aparece na tua rede com um endereço
   `100.x.y.z` (ícone do Tailscale junto ao relógio).
3. Abre o `MuseOnPC.exe` e escolhe a pasta do projeto. A janela
   mostra **Modo de ligação: tailscale** e o endereço do agente.

## Passo 2 — Autorizar a Muse no agente

O agente só aceita pedidos de dispositivos que tu autorizares:

1. Fecha o MuseOnPC.
2. Abre o `config.json` junto ao `.exe`.
3. Em `"ips_permitidos"`, põe o endereço Tailscale do dispositivo
   da tua Muse (mostrado durante a sessão acompanhada):
   `"ips_permitidos": ["100.x.y.z"]`
4. Volta a abrir o MuseOnPC e confirma o projeto (**Sim**).

Nunca partilhes o `token.txt` em chats — com a lista de permissão,
nem precisas dele.

## Passo 3 — Pedir à Muse para criar o conector

Na Muse não há botão "adicionar conector personalizado" nas
definições — quem cria o conector é a própria Muse, a teu pedido.
Diz-lhe, em conversa:

> "Liga-te ao meu MuseOnPC em
> `http://<nome-do-pc>.<a-tua-rede>.ts.net:8765` e guarda essa
> ligação como conector personalizado."

(o nome MagicDNS do teu PC no Tailscale, mostrado na consola do
Tailscale; também funciona o endereço `100.x.y.z:8765`)

A Muse prepara a ligação e mostra-te um link seguro para
confirmares. Sem palavra-passe para inventar: quem autoriza é a
lista de permissão do agente, do lado do teu PC. A partir daí, o
conector fica guardado e as sessões seguintes são só abrir o
MuseOnPC e aprovar o plano.

## Passo 4 — Primeira sessão

1. Com o MuseOnPC aberto no projeto certo, pede à Muse:
   “Liga-te ao MuseOnPC e mostra-me a estrutura do projeto.”
2. A Muse lê a pasta e confirma contigo o plano da sessão antes
   de escrever qualquer ficheiro.
3. Cada escrita aparece na janela do agente, com backup, diff e
   commit Git imediato. **Fechar a janela corta o acesso na hora.**

## Trocar de projeto

Fecha e reabre o MuseOnPC; no seletor escolhe **Não** e aponta
para a outra pasta. A Muse passa a ver só esse projeto — uma
pasta de cada vez, sempre.

## Problemas comuns

- **401 Unauthorized**: o endereço da Muse não está em
  `ips_permitidos`, ou editaste o `config.json` de outra pasta.
  Confirma o ficheiro junto ao `.exe` e reinicia o agente.
- **A Muse não chega ao agente**: Tailscale desligado num dos
  lados, ou janela do MuseOnPC fechada.
- **Raiz errada**: a janela do agente mostra a pasta permitida;
  se não for o projeto que queres, troca no seletor de arranque.

---

Nota do beta: hoje a ligação Muse ↔ MuseOnPC é configurada uma
vez, com acompanhamento. A versão Pro substitui os passos 2–3 por
um código de emparelhamento de 6 dígitos, sem Tailscale.
MuseOnPC é um projeto independente, não afiliado à Meta.
