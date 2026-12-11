# MuseOnPC — Adaptador MCP

Liga qualquer assistente compatível com MCP (Claude, ChatGPT,
Cursor, IDEs) ao agente MuseOnPC no teu PC, com as regras do
agente: uma pasta, backup + diff + commit por escrita, sem
apagar/mover, credenciais bloqueadas.

Sem dependências: Python 3.10+ e biblioteca padrão.

## Configuração

Variáveis de ambiente:

- `MUSEONPC_URL` — endereço do agente. No mesmo PC:
  `http://127.0.0.1:8765`. Via Tailscale: `http://100.x.y.z:8765`
  (o endereço que a janela do agente mostra).
- `MUSEONPC_TOKEN` — só se o teu dispositivo não estiver na lista
  `ips_permitidos` do agente.

Exemplo (Claude Desktop / clientes MCP com config JSON):

```json
{
  "mcpServers": {
    "museonpc": {
      "command": "python",
      "args": ["C:/caminho/para/museonpc_mcp.py"],
      "env": { "MUSEONPC_URL": "http://100.x.y.z:8765" }
    }
  }
}
```

## Ferramentas

`museonpc_health`, `museonpc_list`, `museonpc_read`,
`museonpc_search`, `museonpc_write`.

A segurança vive no agente, não neste adaptador: fechar a janela
do MuseOnPC no PC corta o acesso de qualquer assistente.
