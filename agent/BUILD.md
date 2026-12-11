# Construir o MuseOnPC.exe

O executável Windows constrói-se num PC Windows (o PyInstaller não
compila para Windows a partir de Linux).

1. Instala Python 3.10+ de python.org (marca "Add Python to PATH").
   Só quem constrói precisa de Python — os testadores não.
2. Duplo clique em `build.bat` nesta pasta.
3. O resultado fica em `dist/MuseOnPC.exe` (ficheiro único).
4. Teste: copia o `.exe` para uma pasta vazia, duplo clique.
   No primeiro arranque ele pede a pasta do projeto numa janela,
   guarda `config.json` junto ao `.exe` e arranca em modo Tailscale.
   Fechar a janela corta o acesso (kill switch).

Notas:
- O Windows SmartScreen pode avisar "editor desconhecido" porque o
  .exe ainda não é assinado. Para o beta fechado é aceitável com
  aviso aos testadores; assinatura de código entra antes do
  lançamento pago.
- `config.json`, `token.txt` e `backups/` vivem junto ao `.exe`,
  nunca dentro da pasta do projeto.
