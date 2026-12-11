#!/usr/bin/env python3
"""
MuseOnPC - Adaptador MCP (open-source)

Traduz as ferramentas MCP padrao para os endpoints do agente
MuseOnPC, para qualquer assistente compativel com MCP (Claude,
ChatGPT, Cursor, IDEs) trabalhar num projeto local com as regras
do agente: uma pasta, backup + diff + commit por escrita, sem
apagar/mover, credenciais bloqueadas.

Transporte MCP: stdio, JSON-RPC 2.0 (uma mensagem JSON por linha).
Sem dependencias: so biblioteca padrao do Python 3.10+.

Configuracao por variaveis de ambiente:
  MUSEONPC_URL    endereco do agente (defeito http://127.0.0.1:8765;
                  via Tailscale usa o endereco 100.x.y.z do PC)
  MUSEONPC_TOKEN  token local do agente, se a lista de permissao
                  nao cobrir este dispositivo (opcional)
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = os.environ.get("MUSEONPC_URL", "http://127.0.0.1:8765").rstrip("/")
TOKEN = os.environ.get("MUSEONPC_TOKEN", "")

FERRAMENTAS = [
    {
        "name": "museonpc_health",
        "description": "Estado do agente MuseOnPC: pasta do projeto, modo e permissoes.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "museonpc_list",
        "description": "Listar ficheiros e pastas dentro do projeto (caminho relativo a raiz).",
        "inputSchema": {
            "type": "object",
            "properties": {"path": {"type": "string", "default": ""}},
        },
    },
    {
        "name": "museonpc_read",
        "description": "Ler um ficheiro de texto do projeto.",
        "inputSchema": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
        },
    },
    {
        "name": "museonpc_search",
        "description": "Pesquisar texto nos ficheiros do projeto.",
        "inputSchema": {
            "type": "object",
            "properties": {"term": {"type": "string"}},
            "required": ["term"],
        },
    },
    {
        "name": "museonpc_write",
        "description": (
            "Escrever UM ficheiro dentro do projeto (criar ou substituir). "
            "O agente guarda backup, devolve o diff e faz commit Git imediato. "
            "Nao apaga nem move ficheiros; credenciais sao bloqueadas."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "content": {"type": "string"},
                "commit_message": {"type": "string", "default": ""},
            },
            "required": ["path", "content"],
        },
    },
]


def chamar_agente(metodo: str, caminho: str, corpo: dict = None) -> dict:
    url = BASE + caminho
    dados = json.dumps(corpo).encode("utf-8") if corpo is not None else None
    pedido = urllib.request.Request(url, data=dados, method=metodo)
    pedido.add_header("Content-Type", "application/json")
    if TOKEN:
        pedido.add_header("X-Token", TOKEN)
    try:
        with urllib.request.urlopen(pedido, timeout=30) as resposta:
            return json.loads(resposta.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detalhe = exc.read().decode("utf-8", "replace")
        raise RuntimeError(f"Agente recusou ({exc.code}): {detalhe}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(
            f"Agente MuseOnPC nao alcancavel em {BASE}. "
            "Confirma que a janela do agente esta aberta no PC."
        ) from exc


def executar_ferramenta(nome: str, args: dict) -> dict:
    if nome == "museonpc_health":
        return chamar_agente("GET", "/health")
    if nome == "museonpc_list":
        q = urllib.parse.urlencode({"path": args.get("path", "")})
        return chamar_agente("GET", f"/list?{q}")
    if nome == "museonpc_read":
        q = urllib.parse.urlencode({"path": args["path"]})
        return chamar_agente("GET", f"/read?{q}")
    if nome == "museonpc_search":
        q = urllib.parse.urlencode({"q": args["term"]})
        return chamar_agente("GET", f"/search?{q}")
    if nome == "museonpc_write":
        return chamar_agente("POST", "/write", {
            "caminho": args["path"],
            "conteudo": args["content"],
            "mensagem_commit": args.get("commit_message", ""),
        })
    raise RuntimeError(f"Ferramenta desconhecida: {nome}")


def responder(id_pedido, resultado=None, erro=None):
    msg = {"jsonrpc": "2.0", "id": id_pedido}
    if erro is not None:
        msg["error"] = erro
    else:
        msg["result"] = resultado
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


def main():
    for linha in sys.stdin:
        linha = linha.strip()
        if not linha:
            continue
        try:
            pedido = json.loads(linha)
        except json.JSONDecodeError:
            continue
        metodo = pedido.get("method", "")
        id_pedido = pedido.get("id")
        params = pedido.get("params") or {}
        if metodo == "initialize":
            responder(id_pedido, {
                "protocolVersion": params.get("protocolVersion", "2024-11-05"),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "museonpc", "version": "0.1.0"},
            })
        elif metodo == "notifications/initialized":
            continue
        elif metodo == "tools/list":
            responder(id_pedido, {"tools": FERRAMENTAS})
        elif metodo == "tools/call":
            nome = params.get("name", "")
            args = params.get("arguments") or {}
            try:
                resultado = executar_ferramenta(nome, args)
                texto = json.dumps(resultado, ensure_ascii=False, indent=2)
                responder(id_pedido, {
                    "content": [{"type": "text", "text": texto}],
                    "isError": False,
                })
            except Exception as exc:
                responder(id_pedido, {
                    "content": [{"type": "text", "text": str(exc)}],
                    "isError": True,
                })
        elif id_pedido is not None:
            responder(id_pedido, erro={
                "code": -32601, "message": f"Metodo nao suportado: {metodo}"})


if __name__ == "__main__":
    main()
