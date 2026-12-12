# -*- coding: utf-8 -*-
"""
MuseOnPC Agent v0.4 (LEITURA + ESCRITA, Tailscale + lista de permissao)
=========================================================
Agente local para o teu PC. Usa SO a biblioteca standard do Python:
sem pip, sem dependencias externas.

O que faz:
  - GET /health, /list, /read, /search (como na v0.3).
  - POST /write: escreve UM ficheiro dentro da raiz, de QUALQUER tipo
    (texto em "conteudo" ou binario em "conteudo_base64", ate 5 MB).
    Escrita atomica, com copia de seguranca da versao anterior na
    pasta do agente, diff devolvido na resposta e commit local
    imediato desse ficheiro (git add + git commit, argumentos fixos,
    sem shell). Push continua manual.
  - PUT, DELETE, PATCH continuam recusados: nao apaga nem move nada.
  - So le/escreve dentro da raiz configurada.
  - Bloqueia caminhos fora da raiz, pastas .git/Library/Temp/Logs e
    ficheiros de credenciais (.env, chaves privadas).

Modos de ligacao (config "modo_ligacao" ou --modo):
  - "local" (por defeito, igual a v0.1): ouve SO em 127.0.0.1,
    sem token - so o proprio PC lhe chega.
  - "tailscale": ouve SO no endereco Tailscale do proprio PC
    (IPv4 na gama 100.64.0.0/10, detetado automaticamente).
    Se nao encontrar nenhum endereco nessa gama, RECUSA arrancar
    (fail-closed) - nunca faz fallback para 0.0.0.0 nem para a
    rede local/Wi-Fi. Neste modo, um pedido so e aceite se:
      (a) a ORIGEM estiver na lista "ips_permitidos" do config.json
          (por defeito a lista vem vazia: preenche-a no config.json), OU
      (b) trouxer o token secreto valido no header X-Token.
    Caso contrario responde 401, incluindo no /health. O Tailscale
    ja autentica cada dispositivo da rede; a lista de permissao
    diz QUAL dispositivo pode ler. O token e gerado no primeiro
    arranque para o ficheiro token.txt, na pasta DESTE agente
    (nunca dentro da raiz do projeto) e continua a funcionar
    para os testes locais. Trata-o como uma senha: nao o
    partilhes em chats. Cada pedido fica registado na janela com
    o IP de origem e o metodo de autenticacao (lista_permissao,
    token ou recusado) - o valor do token nunca e registado.

Opcao SO PARA TESTES DO DESENVOLVEDOR:
  --tailscale-ip-simulado 100.x.y.z  simula o endereco Tailscale
  detetado, para testar o modo tailscale numa maquina sem Tailscale.
  Num PC com Tailscale a deteccao real e automatica; nao uses esta opcao
  no dia a dia.

Como parar: fechar a janela ou carregar Ctrl+C.
"""

import argparse
import sys
import base64
import difflib
import hashlib
import hmac
import ipaddress
import json
import os
import secrets
import socket
import subprocess
import sys
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote

VERSAO = "0.4"
# IPs Tailscale permitidos por defeito: nenhum. Cada utilizador
# preenche "ips_permitidos" no seu config.json com o IP do dispositivo
# da sua IA (ou usa apenas o token).
IDIOMA = "en"  # ingles e a lingua base; "pt" no config.json


def t(en: str, pt: str) -> str:
    return pt if IDIOMA == "pt" else en


IPS_PERMITIDOS_PADRAO = []  # preencher no config.json com o IP do dispositivo da IA
GAMA_TAILSCALE = ipaddress.ip_network("100.64.0.0/10")

# --- Regras de seguranca (fixas, nao configuraveis) -------------------------
PASTAS_BLOQUEADAS = {".git", "library", "temp", "logs"}
EXTENSOES_PERMITIDAS = {".cs", ".md", ".txt", ".json"}
EXTENSOES_PROIBIDAS = {
    ".exe", ".bat", ".ps1", ".cmd", ".com", ".msi", ".dll", ".sh",
    ".pem", ".key", ".pfx", ".p12", ".cer", ".crt", ".der",
}
NOMES_PROIBIDOS = {".env", "id_rsa", "id_ed25519", "credentials.json"}
PREFIXOS_PROIBIDOS = (".env.",)
SUFIXOS_PROIBIDOS = ("_secret", "_secrets", ".secret")
LIMITE_PADRAO_BYTES = 512 * 1024  # 512 KB
MAX_RESULTADOS_PESQUISA = 100
LIMITE_ESCRITA_BYTES = 5 * 1024 * 1024  # 5 MB por escrita


def nome_proibido(nome: str) -> bool:
    n = nome.lower()
    if n in NOMES_PROIBIDOS:
        return True
    if n.startswith(PREFIXOS_PROIBIDOS):
        return True
    if n.endswith(SUFIXOS_PROIBIDOS):
        return True
    # v0.4: qualquer extensao e permitida para escrita.
    # Continuam bloqueados apenas nomes de credenciais (acima).
    return False


class Config:
    def __init__(self, raiz: Path, host: str, porta: int, limite_bytes: int,
                 modo_ligacao: str = "local", token: str = None,
                 ips_permitidos=None):
        self.raiz = raiz
        self.host = host
        self.porta = porta
        self.limite_bytes = limite_bytes
        self.modo_ligacao = modo_ligacao
        self.token = token  # None no modo local; definido no modo tailscale
        # Origens aceites sem token no modo tailscale (lista de IPs
        # normalizados). Lista vazia = comportamento da v0.2 (so token).
        self.ips_permitidos = list(ips_permitidos or [])


def validar_ips_permitidos(valor):
    """
    Valida a chave "ips_permitidos" do config.json.
    Devolve a lista de IPs normalizados (strings).
    Levanta ValueError com mensagem clara se:
      - o valor nao for uma lista, ou
      - alguma entrada nao for um IP valido.
    Lista vazia e valida (so token, como na v0.2).
    """
    if not isinstance(valor, list):
        raise ValueError(
            '"ips_permitidos" tem de ser uma lista de IPs no config.json, '
            'por exemplo: "ips_permitidos": ["100.100.100.100"]'
        )
    normalizados = []
    for entrada in valor:
        if not isinstance(entrada, str):
            raise ValueError(
                f'"ips_permitidos" tem uma entrada que nao e texto: {entrada!r}. '
                "Cada entrada tem de ser um IP entre aspas."
            )
        try:
            ip = ipaddress.ip_address(entrada.strip())
        except ValueError:
            raise ValueError(
                f'"ips_permitidos" tem um IP invalido: "{entrada}". '
                "Corrige ou remove essa entrada no config.json."
            )
        normalizados.append(str(ip))
    return normalizados


def ip_e_tailscale(texto: str) -> bool:
    """True se o texto for um IPv4 dentro da gama do Tailscale (100.64.0.0/10)."""
    try:
        ip = ipaddress.ip_address((texto or "").strip())
    except ValueError:
        return False
    return ip.version == 4 and ip in GAMA_TAILSCALE


def detetar_ip_tailscale():
    """
    Procura um IPv4 local na gama do Tailscale (100.64.0.0/10).
    Devolve o endereco encontrado (str) ou None se nao houver nenhum.
    Nunca devolve enderecos de LAN/Wi-Fi nem 0.0.0.0.
    """
    candidatos = set()
    # Enderecos associados ao nome desta maquina (no Windows, o adaptador
    # do Tailscale aparece aqui com o seu endereco 100.x).
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            candidatos.add(info[4][0])
    except OSError:
        pass
    # Endereco de saida para o servico de DNS do Tailscale (100.100.100.100):
    # se houver rota Tailscale, a origem e o endereco 100.x desta maquina.
    # Nao e enviado nenhum dado - o "connect" UDP so escolhe a interface.
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("100.100.100.100", 53))
            candidatos.add(s.getsockname()[0])
        finally:
            s.close()
    except OSError:
        pass
    for candidato in sorted(candidatos):
        if ip_e_tailscale(candidato):
            return candidato
    return None


def obter_ou_gerar_token(pasta_agente: Path) -> str:
    """
    Le o token do ficheiro token.txt NA PASTA DO AGENTE (nunca dentro
    da raiz do projeto). Se ainda nao existir, gera um novo, guarda-o
    e devolve-o. O token nunca e impresso no ecra nem nas respostas.
    """
    caminho = pasta_agente / "token.txt"
    if caminho.is_file():
        token = caminho.read_text(encoding="utf-8").strip()
        if token:
            return token
    token = secrets.token_urlsafe(32)
    caminho.write_text(token + "\n", encoding="utf-8")
    try:
        os.chmod(caminho, 0o600)  # so o dono le (no Windows e ignorado)
    except OSError:
        pass
    print()
    print(t("  NEW TOKEN CREATED: a secret token was generated and saved to:", "  NOVO TOKEN CRIADO: foi gerado um token secreto e guardado em:"))
    print(f"    {caminho}")
    print(t("  Treat that file like a PASSWORD: never share it in chats.", "  Trata esse ficheiro como uma SENHA: nao o partilhes em chats."))
    print(t("  (The token itself is NOT shown here, on purpose.)", "  (O token em si NAO aparece aqui de proposito.)"))
    print()
    return token


def carregar_config(caminho_config: Path) -> dict:
    dados = {}
    if caminho_config.is_file():
        try:
            dados = json.loads(caminho_config.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"AVISO: nao consegui ler {caminho_config} ({exc}). Uso os valores por defeito.")
            dados = {}
    return dados


def resolver_dentro_da_raiz(raiz: Path, pedido: str) -> Path:
    """
    Converte o caminho pedido num caminho absoluto e garante que fica
    DENTRO da raiz. Levanta ValueError se sair da raiz ou tocar
    numa pasta bloqueada.
    """
    pedido = unquote(pedido or "").strip()
    # Normaliza separadores do Windows e do browser para o sistema atual.
    pedido_rel = pedido.replace("\\", "/").lstrip("/")
    candidato = (raiz / pedido_rel) if pedido_rel else raiz
    try:
        resolvido = candidato.resolve()
    except OSError as exc:
        raise ValueError(f"Caminho invalido: {pedido}") from exc

    # Dentro da raiz? (bloqueia ../ e caminhos absolutos para fora)
    try:
        relativo = resolvido.relative_to(raiz)
    except ValueError:
        raise ValueError("Acesso negado: caminho fora da raiz permitida.")

    # Alguma parte do caminho e uma pasta bloqueada?
    for parte in relativo.parts:
        if parte.lower() in PASTAS_BLOQUEADAS:
            raise ValueError(f"Acesso negado: a pasta '{parte}' esta bloqueada.")

    return resolvido


class AgenteHandler(BaseHTTPRequestHandler):
    server_version = "MusePluginLocal/0.4"
    config: Config = None  # preenchido em main()

    def ip_origem(self) -> str:
        return self.client_address[0] if self.client_address else "?"

    def autenticar(self) -> str:
        """
        Decide como este pedido se autentica. Devolve:
          "local"           - modo local (so 127.0.0.1, sem token)
          "lista_permissao" - origem em ips_permitidos (modo tailscale)
          "token"           - header X-Token valido (modo tailscale)
          "recusado"        - nenhum dos anteriores -> 401
        """
        if self.config.modo_ligacao != "tailscale":
            return "local"
        # Normaliza a origem para comparar com a lista (ja normalizada).
        try:
            origem = str(ipaddress.ip_address(self.ip_origem()))
        except ValueError:
            origem = self.ip_origem()
        if origem in self.config.ips_permitidos:
            return "lista_permissao"
        if self.config.token:
            recebido = self.headers.get("X-Token") or ""
            if recebido and hmac.compare_digest(recebido, self.config.token):
                return "token"
        return "recusado"

    def registar_pedido(self, metodo_autenticacao: str):
        """Regista origem + metodo de autenticacao. NUNCA regista o token."""
        caminho = urlparse(self.path).path
        print(f"[auth] origem={self.ip_origem()} "
              f"metodo_autenticacao={metodo_autenticacao} "
              f"pedido={self.command} {caminho}", flush=True)

    # -- utilidades ----------------------------------------------------------
    def enviar_json(self, codigo: int, objeto):
        corpo = json.dumps(objeto, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def erro(self, codigo: int, mensagem: str):
        self.enviar_json(codigo, {"erro": mensagem})

    def parametro(self, params, *nomes):
        for nome in nomes:
            valores = params.get(nome)
            if valores:
                return valores[0]
        return ""

    def log_message(self, formato, *args):  # registo simples na janela
        print(f"[{self.log_date_time_string()}] {formato % args}")

    # -- GET (unico metodo permitido) ---------------------------------------
    def do_GET(self):
        metodo_autenticacao = self.autenticar()
        self.registar_pedido(metodo_autenticacao)
        if metodo_autenticacao == "recusado":
            self.erro(401, "Acesso recusado. No modo tailscale, so sao aceites pedidos do dispositivo permitido (lista ips_permitidos) ou com o header X-Token valido (token do ficheiro token.txt).")
            return
        url = urlparse(self.path)
        params = parse_qs(url.query)
        try:
            if url.path == "/health":
                self.acao_health()
            elif url.path == "/list":
                self.acao_list(params)
            elif url.path == "/read":
                self.acao_read(params)
            elif url.path == "/search":
                self.acao_search(params)
            else:
                self.erro(404, "Endereco nao encontrado. Usa /health, /list, /read ou /search.")
        except ValueError as exc:
            self.erro(403, str(exc))
        except Exception as exc:  # nunca deixar o agente cair por um pedido
            self.erro(500, f"Erro interno: {exc}")

    def acao_health(self):
        self.enviar_json(200, {
            "status": "ok",
            "versao": VERSAO,
            "modo": "leitura-escrita",
            "escrita": True,
            "modo_ligacao": self.config.modo_ligacao,
            "token_obrigatorio": bool(self.config.token),
            "ips_permitidos": self.config.ips_permitidos,
            "raiz": str(self.config.raiz),
            "host": self.config.host,
            "porta": self.config.porta,
        })

    def acao_list(self, params):
        pedido = self.parametro(params, "path", "caminho")
        alvo = resolver_dentro_da_raiz(self.config.raiz, pedido)
        if not alvo.exists():
            self.erro(404, "Pasta nao encontrada dentro da raiz.")
            return
        if not alvo.is_dir():
            self.erro(400, "O caminho indicado nao e uma pasta.")
            return

        entradas = []
        for item in sorted(alvo.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
            if item.is_dir() and item.name.lower() in PASTAS_BLOQUEADAS:
                continue  # listagens ignoram pastas bloqueadas
            if item.is_file() and nome_proibido(item.name):
                continue  # nao mostrar ficheiros proibidos
            entrada = {
                "nome": item.name,
                "tipo": "pasta" if item.is_dir() else "ficheiro",
            }
            if item.is_file():
                try:
                    entrada["tamanho_bytes"] = item.stat().st_size
                except OSError:
                    entrada["tamanho_bytes"] = None
            entradas.append(entrada)

        relativo = "" if alvo == self.config.raiz else str(alvo.relative_to(self.config.raiz))
        self.enviar_json(200, {"caminho": relativo, "entradas": entradas})

    def acao_read(self, params):
        pedido = self.parametro(params, "path", "caminho")
        if not pedido:
            self.erro(400, "Falta o parametro ?path= com o caminho do ficheiro.")
            return
        alvo = resolver_dentro_da_raiz(self.config.raiz, pedido)
        if nome_proibido(alvo.name):
            self.erro(403, "Acesso negado: ficheiro proibido.")
            return
        if not alvo.exists() or not alvo.is_file():
            self.erro(404, "Ficheiro nao encontrado dentro da raiz.")
            return
        tamanho = alvo.stat().st_size
        if tamanho > LIMITE_ESCRITA_BYTES:
            self.erro(413, f"Ficheiro demasiado grande ({tamanho} bytes). Limite: {LIMITE_ESCRITA_BYTES} bytes.")
            return
        try:
            dados = alvo.read_bytes()
        except OSError as exc:
            self.erro(500, f"Nao consegui ler o ficheiro: {exc}")
            return
        relativo = str(alvo.relative_to(self.config.raiz))
        try:
            conteudo = dados.decode("utf-8", errors="strict")
            self.enviar_json(200, {
                "caminho": relativo,
                "tamanho_bytes": tamanho,
                "conteudo": conteudo,
            })
        except UnicodeDecodeError:
            # Binario: vai em base64.
            self.enviar_json(200, {
                "caminho": relativo,
                "tamanho_bytes": tamanho,
                "conteudo_base64": base64.b64encode(dados).decode("ascii"),
            })

    def acao_search(self, params):
        termo = self.parametro(params, "q", "texto", "query")
        if not termo:
            self.erro(400, "Falta o parametro ?q= com o texto a procurar.")
            return
        termo_lower = termo.lower()
        resultados = []
        for dirpath, dirnames, filenames in os.walk(self.config.raiz):
            # Ignorar pastas bloqueadas durante a pesquisa.
            dirnames[:] = [d for d in dirnames if d.lower() not in PASTAS_BLOQUEADAS]
            for nome in sorted(filenames):
                if len(resultados) >= MAX_RESULTADOS_PESQUISA:
                    break
                if nome_proibido(nome):
                    continue
                ficheiro = Path(dirpath) / nome
                if ficheiro.suffix.lower() not in EXTENSOES_PERMITIDAS:
                    continue
                try:
                    if ficheiro.stat().st_size > self.config.limite_bytes:
                        continue
                    linhas = ficheiro.read_text(encoding="utf-8", errors="strict").splitlines()
                except (OSError, UnicodeDecodeError):
                    continue
                relativo = str(ficheiro.relative_to(self.config.raiz))
                for numero, linha in enumerate(linhas, start=1):
                    if termo_lower in linha.lower():
                        resultados.append({
                            "ficheiro": relativo,
                            "linha": numero,
                            "texto": linha.strip()[:200],
                        })
                        if len(resultados) >= MAX_RESULTADOS_PESQUISA:
                            break
            if len(resultados) >= MAX_RESULTADOS_PESQUISA:
                break
        self.enviar_json(200, {
            "termo": termo,
            "total": len(resultados),
            "resultados": resultados,
        })


    # -- POST /write (unica escrita permitida) -------------------------------
    def do_POST(self):
        metodo_autenticacao = self.autenticar()
        self.registar_pedido(metodo_autenticacao)
        if metodo_autenticacao == "recusado":
            self.erro(401, "Acesso recusado. No modo tailscale, so sao aceites pedidos do dispositivo permitido (lista ips_permitidos) ou com o header X-Token valido.")
            return
        url = urlparse(self.path)
        if url.path != "/write":
            self.erro(404, "Endereco nao encontrado. A unica escrita e POST /write.")
            return
        try:
            self.acao_write()
        except ValueError as exc:
            self.erro(403, str(exc))
        except Exception as exc:
            self.erro(500, f"Erro interno: {exc}")

    def acao_write(self):
        try:
            tamanho_corpo = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            tamanho_corpo = 0
        if tamanho_corpo <= 0 or tamanho_corpo > LIMITE_ESCRITA_BYTES * 2:
            self.erro(413, "Corpo do pedido vazio ou demasiado grande.")
            return
        bruto = self.rfile.read(tamanho_corpo)
        try:
            pedido = json.loads(bruto.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self.erro(400, "O corpo tem de ser JSON: {\"path\": \"...\", \"conteudo\": \"...\"} ou \"conteudo_base64\".")
            return
        caminho = str(pedido.get("path") or pedido.get("caminho") or "").strip()
        if not caminho:
            self.erro(400, "Falta o campo \"path\" com o caminho do ficheiro.")
            return
        if "conteudo_base64" in pedido:
            try:
                dados_novos = base64.b64decode(str(pedido["conteudo_base64"]), validate=True)
            except Exception:
                self.erro(400, "conteudo_base64 invalido.")
                return
            texto_novo = None
        elif "conteudo" in pedido:
            texto_novo = str(pedido["conteudo"])
            dados_novos = texto_novo.encode("utf-8")
        else:
            self.erro(400, "Falta \"conteudo\" (texto) ou \"conteudo_base64\" (binario).")
            return
        if len(dados_novos) > LIMITE_ESCRITA_BYTES:
            self.erro(413, f"Conteudo demasiado grande ({len(dados_novos)} bytes). Limite: {LIMITE_ESCRITA_BYTES} bytes.")
            return

        alvo = resolver_dentro_da_raiz(self.config.raiz, caminho)
        if alvo == self.config.raiz or alvo.is_dir():
            self.erro(400, "O caminho indicado nao e um ficheiro.")
            return
        if nome_proibido(alvo.name):
            self.erro(403, "Acesso negado: ficheiro de credenciais bloqueado.")
            return
        relativo = str(alvo.relative_to(self.config.raiz))

        existia = alvo.is_file()
        dados_antigos = alvo.read_bytes() if existia else b""
        if existia and dados_antigos == dados_novos:
            self.enviar_json(200, {
                "caminho": relativo, "escrito": False,
                "motivo": "conteudo identico ao atual; nada foi alterado",
                "tamanho_bytes": len(dados_novos),
            })
            return

        # Copia de seguranca da versao anterior, na pasta do agente
        # (nunca dentro do projeto, para nao poluir o repositorio).
        backup = None
        if existia:
            pasta_backups = pasta_base() / "backups"
            pasta_backups.mkdir(exist_ok=True)
            carimbo = datetime.now().strftime("%Y%m%d-%H%M%S")
            destino_backup = pasta_backups / f"{carimbo}-{alvo.name}"
            destino_backup.write_bytes(dados_antigos)
            backup = str(destino_backup)

        # Escrita atomica: temporario na mesma pasta + substituicao.
        alvo.parent.mkdir(parents=True, exist_ok=True)
        temporario = alvo.parent / (alvo.name + ".muse-tmp")
        temporario.write_bytes(dados_novos)
        os.replace(temporario, alvo)

        # Diff legivel para texto; resumo com hashes para binario.
        diff = None
        try:
            texto_antigo = dados_antigos.decode("utf-8", errors="strict")
            texto_final = dados_novos.decode("utf-8", errors="strict")
            linhas = list(difflib.unified_diff(
                texto_antigo.splitlines(), texto_final.splitlines(),
                fromfile=relativo + " (antes)", tofile=relativo + " (depois)",
                lineterm=""))
            diff = "\n".join(linhas[:400])
            if len(linhas) > 400:
                diff += f"\n... (diff truncado: {len(linhas)} linhas no total)"
        except UnicodeDecodeError:
            diff = (f"binario: {len(dados_antigos)} -> {len(dados_novos)} bytes; "
                    f"sha256 {hashlib.sha256(dados_antigos).hexdigest()[:12]} -> "
                    f"{hashlib.sha256(dados_novos).hexdigest()[:12]}")

        # Commit local imediato SO deste ficheiro.
        mensagem = str(pedido.get("mensagem_commit") or f"Muse: atualizar {relativo}").strip()[:200]
        commit = self._git_commit(relativo, mensagem)

        print(f"[escrita] {relativo} ({len(dados_novos)} bytes) "
              f"commit={commit.get('hash') or commit.get('erro')}", flush=True)
        self.enviar_json(200, {
            "caminho": relativo,
            "escrito": True,
            "criado": not existia,
            "tamanho_bytes": len(dados_novos),
            "backup": backup,
            "diff": diff,
            "commit": commit,
        })

    def _git_commit(self, relativo: str, mensagem: str):
        """git add + git commit SO do ficheiro escrito. Argumentos fixos,
        sem shell. Se o git falhar, a escrita fica feita e o erro volta
        na resposta - nunca se perde o ficheiro por causa do commit."""
        def correr(*args):
            return subprocess.run(
                ["git", "-C", str(self.config.raiz), *args],
                capture_output=True, text=True, timeout=30)
        try:
            add = correr("add", "--", relativo)
            if add.returncode != 0:
                return {"erro": (add.stderr or add.stdout).strip()[:300]}
            commit = correr("commit", "-m", mensagem, "--", relativo)
            if commit.returncode != 0:
                saida = (commit.stdout + commit.stderr).strip()
                if "nothing to commit" in saida:
                    return {"erro": "nada para commitar (ficheiro ignorado pelo .gitignore?)"}
                return {"erro": saida[:300]}
            rev = correr("rev-parse", "--short", "HEAD")
            return {"hash": rev.stdout.strip(), "mensagem": mensagem}
        except (OSError, subprocess.TimeoutExpired) as exc:
            return {"erro": f"git nao executou: {exc}"}

    # -- Outros metodos continuam recusados (nao apaga nem move) -------------
    def _recusar_escrita(self):
        self.registar_pedido(self.autenticar())
        self.erro(405, "Metodo nao permitido: a v0.4 le com GET e escreve so com POST /write. Nao apaga nem move ficheiros.")

    do_PUT = _recusar_escrita
    do_DELETE = _recusar_escrita
    do_PATCH = _recusar_escrita
    do_HEAD = _recusar_escrita
    do_OPTIONS = _recusar_escrita



def pasta_base() -> Path:
    """Pasta do agente: junto ao .exe quando empacotado, junto ao .py em dev."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def assistente_primeiro_arranque(caminho_config: Path):
    """Sem pasta configurada: pede a pasta do projeto numa janela e
    guarda o config.json. Devolve o caminho escolhido ou None."""
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox
    except Exception:
        return None
    janela = tk.Tk(); janela.withdraw()
    messagebox.showinfo(
        "MuseOnPC",
        t("Welcome to MuseOnPC.\n\nChoose the project folder where "
          "your AI may work. It only sees that folder - the rest of "
          "your PC stays out of reach.",
          "Bem-vindo ao MuseOnPC.\n\nEscolhe a pasta do projeto onde a "
          "tua IA pode trabalhar. Ela so ve essa pasta - o resto do PC "
          "fica fora do alcance."))
    pasta = filedialog.askdirectory(title=t("MuseOnPC - project folder", "MuseOnPC - pasta do projeto"))
    janela.destroy()
    if not pasta:
        return None
    config = {"raiz": pasta, "porta": 8765, "modo_ligacao": "tailscale",
              "ips_permitidos": [], "tamanho_maximo_kb": 512}
    caminho_config.write_text(json.dumps(config, indent=2, ensure_ascii=False),
                              encoding="utf-8")
    print(t(f"Settings saved to {caminho_config}", f"Configuracao guardada em {caminho_config}"))
    print(t(f"Project folder: {pasta}", f"Pasta do projeto: {pasta}"))
    return pasta



def seletor_de_projeto(caminho_config: Path, dados: dict):
    """Arranque com projeto guardado: continuar nele ou escolher outro.
    Devolve a pasta escolhida (atualiza o config) ou None para manter."""
    atual = dados.get("raiz") or ""
    if not atual or not Path(atual).is_dir():
        return None
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox
    except Exception:
        return None
    janela = tk.Tk(); janela.withdraw()
    continuar = messagebox.askyesno(
        "MuseOnPC",
        t(f"Current project:\n{atual}\n\nContinue with this project?\n"
          "(No = choose another folder)",
          f"Projeto atual:\n{atual}\n\nContinuar neste projeto?\n"
          "(Nao = escolher outra pasta)"))
    if continuar:
        janela.destroy()
        return None
    pasta = filedialog.askdirectory(title=t("MuseOnPC - project folder", "MuseOnPC - pasta do projeto"))
    janela.destroy()
    if not pasta or pasta == atual:
        return None
    dados = dict(dados); dados["raiz"] = pasta
    caminho_config.write_text(json.dumps(dados, indent=2, ensure_ascii=False),
                              encoding="utf-8")
    print(t(f"Project switched to: {pasta}", f"Projeto trocado para: {pasta}"))
    return pasta


def main():
    base = pasta_base()
    parser = argparse.ArgumentParser(description="MuseOnPC Agent v0.4 (leitura+escrita, Tailscale + lista de permissao)")
    parser.add_argument("--config", default=str(base / "config.json"),
                        help="Caminho do ficheiro de configuracao (por defeito: config.json junto ao agente)")
    parser.add_argument("--root", default=None, help="Substituir a raiz definida na configuracao")
    parser.add_argument("--idioma", choices=["en", "pt"], default=None,
                        help="Interface language (default: English; 'pt' for Portuguese)")
    parser.add_argument("--sem-seletor", action="store_true",
                        help="Nao mostrar o seletor de projeto no arranque")
    parser.add_argument("--port", type=int, default=None, help="Substituir a porta definida na configuracao")
    parser.add_argument("--modo", choices=["local", "tailscale"], default=None,
                        help="Modo de ligacao (por defeito: o da configuracao, 'local')")
    parser.add_argument("--tailscale-ip-simulado", default=None, metavar="100.x.y.z",
                        help="SO PARA TESTES DO DESENVOLVEDOR: simula o endereco Tailscale detetado. "
                             "Num PC com Tailscale a deteccao real e automatica.")
    args = parser.parse_args()

    dados = carregar_config(Path(args.config))
    global IDIOMA
    IDIOMA = (args.idioma or str(dados.get("idioma") or "en")).strip().lower()
    if IDIOMA not in ("en", "pt"):
        IDIOMA = "en"
    if not args.root and not args.sem_seletor:
        seletor_de_projeto(Path(args.config), dados)
        dados = carregar_config(Path(args.config))
    raiz_texto = args.root or dados.get("raiz") or ""
    porta = args.port or int(dados.get("porta") or 8765)
    limite_kb = int(dados.get("tamanho_maximo_kb") or 512)
    limite_bytes = limite_kb * 1024
    modo = (args.modo or str(dados.get("modo_ligacao") or "local")).strip().lower()
    if modo not in ("local", "tailscale"):
        print(f"ERRO: modo_ligacao '{modo}' nao e valido. Usa 'local' ou 'tailscale' no config.json.")
        return 1

    # Lista de permissao (v0.3): por defeito so o dispositivo muse.
    # Config invalida = recusar arrancar (fail-closed), nunca adivinhar.
    try:
        ips_permitidos = validar_ips_permitidos(
            dados.get("ips_permitidos", IPS_PERMITIDOS_PADRAO))
    except ValueError as exc:
        print()
        print("ERRO: configuracao invalida - o agente NAO vai arrancar.")
        print(f"  {exc}")
        print()
        print('Exemplo valido no config.json:  "ips_permitidos": ["100.100.100.100"]')
        print('Lista vazia ("ips_permitidos": []) tambem e valida e volta')
        print("ao comportamento da v0.2: so o token aceita pedidos.")
        return 1

    raiz = Path(raiz_texto).expanduser()
    try:
        raiz = raiz.resolve()
    except OSError:
        pass

    if (not raiz_texto.strip() or not raiz.is_dir()) and not args.root:
        escolhida = assistente_primeiro_arranque(Path(args.config))
        if escolhida:
            dados = carregar_config(Path(args.config))
            raiz = Path(escolhida).expanduser().resolve()
            modo = str(dados.get("modo_ligacao") or modo).strip().lower()
    if not raiz_texto.strip() and not dados.get("raiz"):
        print()
        print("ERRO: nenhuma pasta de projeto escolhida.")
        print("Arranca outra vez e escolhe a pasta do projeto, ou define")
        print('a chave "raiz" no config.json junto ao agente.')
        return 1
    if not raiz.is_dir():
        print()
        print("ERRO: a pasta raiz nao existe:")
        print(f"  {raiz}")
        print()
        print("Verifica o caminho no ficheiro config.json (chave \"raiz\")")
        print("e confirma que a pasta do projeto existe nesse local.")
        return 1

    token = None
    simulado = False
    if modo == "local":
        # Como na v0.1: o host e forcado a localhost, aconteca o que
        # acontecer na configuracao. Sem token.
        host = "127.0.0.1"
        if args.tailscale_ip_simulado:
            print("AVISO: --tailscale-ip-simulado ignorado no modo local.")
    else:
        # --- Modo tailscale: fail-closed --------------------------------
        if args.tailscale_ip_simulado:
            if not ip_e_tailscale(args.tailscale_ip_simulado):
                print()
                print(f"ERRO: o endereco simulado '{args.tailscale_ip_simulado}' nao esta na gama")
                print("do Tailscale (100.64.0.0/10). O agente NAO vai arrancar.")
                return 1
            host = args.tailscale_ip_simulado.strip()
            simulado = True
            print("AVISO: endereco Tailscale SIMULADO (opcao de teste do desenvolvedor).")
        else:
            host = detetar_ip_tailscale()
            if not host:
                print()
                print("ERRO: nao encontrei nenhum endereco Tailscale neste PC")
                print("(nenhum IPv4 na gama 100.64.0.0/10). O agente NAO vai arrancar.")
                print()
                print("O que verificar:")
                print("  1. O Tailscale esta instalado neste PC?")
                print("  2. O Tailscale esta LIGADO (icone junto ao relogio, sessao iniciada)?")
                print("  3. Corre 'tailscale ip -4' numa janela de comandos: deve mostrar")
                print("     um endereco comecado por 100.")
                print()
                print("Por seguranca, o agente NUNCA arranca noutro endereco")
                print("(nem 0.0.0.0, nem a rede de casa/Wi-Fi) neste modo.")
                return 1
        # O token fica na pasta DESTE agente, nunca dentro da raiz do projeto.
        token = obter_ou_gerar_token(base)

    AgenteHandler.config = Config(raiz=raiz, host=host, porta=porta, limite_bytes=limite_bytes,
                                  modo_ligacao=modo, token=token,
                                  ips_permitidos=ips_permitidos)
    endereco_bind = host
    try:
        servidor = ThreadingHTTPServer((endereco_bind, porta), AgenteHandler)
    except OSError as exc:
        if not simulado:
            print(f"ERRO: nao consegui ouvir em {host}:{porta} ({exc}).")
            if modo == "tailscale":
                print("Confirma que esse endereco Tailscale pertence mesmo a este PC.")
            return 1
        # SO no modo SIMULADO (testes do desenvolvedor numa maquina sem
        # Tailscale, onde o endereco 100.x nao existe localmente): se o
        # sistema recusar o bind ao endereco simulado, ouve em 127.0.0.1
        # apenas para os testes poderem correr. No modo tailscale REAL
        # (sem simulacao) isto nunca acontece: ou ouve no endereco
        # Tailscale detetado, ou recusa arrancar.
        print(f"AVISO DE TESTE: nao consegui ouvir no endereco simulado {host} ({exc}).")
        print("AVISO DE TESTE: a ouvir em 127.0.0.1 SO para estes testes locais.")
        endereco_bind = "127.0.0.1"
        try:
            servidor = ThreadingHTTPServer((endereco_bind, porta), AgenteHandler)
        except OSError as exc2:
            print(f"ERRO: tambem nao consegui ouvir em 127.0.0.1:{porta} ({exc2}).")
            return 1

    print("=" * 62)
    print(t("  MuseOnPC Agent v0.4 (READ + WRITE)", "  MuseOnPC Agent v0.4 (LEITURA + ESCRITA)"))
    print("=" * 62)
    print(t(f"  Connection mode: {modo}", f"  Modo de ligacao: {modo}") + (" (endereco SIMULADO - teste)" if simulado else ""))
    print(t(f"  Allowed root   : {raiz}", f"  Raiz permitida : {raiz}"))
    print(t(f"  Address        : http://{host}:{porta}", f"  Endereco       : http://{host}:{porta}"))
    if endereco_bind != host:
        print(f"  (teste simulado: a responder em http://{endereco_bind}:{porta})")
    print(t(f"  Writing        : POST /write, any file type, up to 5 MB,", f"  Escrita        : POST /write, qualquer tipo de ficheiro, ate 5 MB,"))
    print(t("                   with backup, diff and immediate local commit", "                   com backup, diff e commit local imediato"))
    if modo == "tailscale":
        print()
        print(t("  TAILSCALE MODE: a request is only accepted from an", "  MODO TAILSCALE: um pedido so e aceite se vier de um"))
        print(t("  allowed device OR with the valid token.", "  dispositivo permitido OU trouxer o token valido."))
        if ips_permitidos:
            print(t(f"  Allowed devices (ips_permitidos): {', '.join(ips_permitidos)}", f"  Dispositivos permitidos (ips_permitidos): {', '.join(ips_permitidos)}"))
        else:
            print(t("  ips_permitidos is EMPTY: only the token accepts requests.", "  ips_permitidos esta VAZIO: so o token aceita pedidos (como na v0.2)."))
        print(t(f"  The token is in: {base / 'token.txt'}", f"  O token esta em: {base / 'token.txt'}"))
        print(t("  Treat it like a password. NEVER share it in chats.", "  Trata-o como uma senha. NAO o partilhes em chats."))
        print(t("  From this PC\u0027s browser (no token), everything", "  Do browser deste PC (origem = o proprio PC, sem token),"))
        print(t("  answers 401 - and that is the CORRECT behaviour.", "  tudo responde 401 - e isso e o comportamento CERTO."))
        print(t("  Every request is logged below with origin and auth", "  Cada pedido fica registado abaixo com origem e metodo"))
        print(t("  method (allowlist / token / refused).", "  de autenticacao (lista_permissao / token / recusado)."))
    else:
        print()
        print(t("  Try in your browser:", "  Testa no browser:"))
        print(f"    http://{host}:{porta}/health")
        print(f"    http://{host}:{porta}/list?path=Assets")
    print()
    print(t("  To STOP: close this window or press Ctrl+C.", "  Para PARAR: fecha esta janela ou carrega Ctrl+C."))
    print("=" * 62)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print(t("\nAgent stopped. See you soon!", "\nAgente parado. Ate ja!"))
    finally:
        servidor.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
