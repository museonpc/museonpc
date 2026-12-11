# MuseOnPC — Guia do testador beta / Beta tester guide

Obrigado por testares o MuseOnPC. Em 10 minutos tens a tua IA a
trabalhar num projeto no teu PC - só na pasta que escolheres, com
cada escrita registada num commit Git. / Thanks for testing
MuseOnPC. In 10 minutes your AI is working on a project on your PC -
only inside the folder you choose, every write recorded as a Git
commit.

## 1. Antes de começar / Before you start

- Um PC Windows 10/11.
- Conta gratuita no [Tailscale](https://tailscale.com) instalada e
  ligada no PC (é a rede privada por onde a IA chega ao agente;
  nada fica exposto à internet).
- Um projeto teu numa pasta, idealmente com Git inicializado
  (`git init`) — é o que dá o histórico de cada escrita.

## 2. Instalar / Install

1. Descarrega `MuseOnPC.exe` do link do convite e guarda-o numa
   pasta própria, por exemplo `Documentos\MuseOnPC`.
2. Duplo clique. O Windows pode avisar "editor desconhecido"
   (SmartScreen) porque o beta ainda não tem assinatura de código:
   clica **Mais informações → Executar mesmo assim**.
3. No primeiro arranque, escolhe a **pasta do projeto**. A IA só
   verá essa pasta. Podes trocar de projeto em cada arranque.

## 3. Emparelhar / Pair

O agente só aceita pedidos do dispositivo da tua IA ou com o token
local. No convite recebes o endereço do dispositivo da IA:

1. Fecha o MuseOnPC.
2. Abre o `config.json` junto ao `.exe` e põe esse endereço em
   `"ips_permitidos": ["100.x.y.z"]`.
3. Volta a abrir o MuseOnPC e confirma o projeto (**Sim**).

A janela do agente mostra o endereço e regista cada pedido com a
origem. **Fechar a janela corta o acesso imediatamente.**

## 4. Primeira sessão / First session

1. Diz à IA o que queres fazer e aprova o plano da sessão.
2. A IA lê e escreve dentro da pasta; cada escrita aparece na
   janela do agente, guarda backup da versão anterior e cria um
   commit Git só desse ficheiro.
3. No fim, revê os commits (`git log`) — podes reverter qualquer
   escrita. A IA não consegue apagar nem mover ficheiros, nem tocar
   em `.env`, chaves ou pastas `.git`.

## 5. Problemas comuns / Troubleshooting

- **401 Unauthorized**: o endereço da IA não está em
  `ips_permitidos`, ou editaste o `config.json` de outra pasta.
  Confirma que é o ficheiro junto ao `.exe` e reinicia o agente.
- **A IA não chega ao agente**: confirma que o Tailscale está
  ligado nos dois lados e que a janela do MuseOnPC está aberta.
- **Escolhi a pasta errada**: fecha e reabre; no seletor escolhe
  **Não** e aponta para a pasta certa.

## 6. Feedback

Depois da primeira sessão, responde a 4 perguntas (email do
convite): conseguiste ligar sem ajuda? A IA escreveu onde devia?
Sentiste-te seguro com o acesso? Pagarias 10 USD/mês pela versão
com emparelhamento automático? / After your first session, tell us:
did you connect unaided? Did the AI write where it should? Did you
feel safe? Would you pay 10 USD/month for automatic pairing?

MuseOnPC é um projeto independente, não afiliado à Meta. /
MuseOnPC is an independent project, not affiliated with Meta.