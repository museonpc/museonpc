@echo off
REM MuseOnPC - construir o executavel Windows do agente
setlocal
cd /d %~dp0
echo MuseOnPC - construcao do executavel
echo Pasta: %CD%
echo.
where python >nul 2>nul
if errorlevel 1 (
  echo ERRO: Python nao encontrado no PATH.
  echo Instala o Python de python.org e marca "Add Python to PATH".
  pause
  exit /b 1
)
python --version
echo.
echo A instalar o PyInstaller...
python -m pip install --upgrade pyinstaller
if errorlevel 1 (
  echo ERRO ao instalar o PyInstaller. Ve a mensagem acima.
  pause
  exit /b 1
)
echo.
echo A construir MuseOnPC.exe ...
python -m PyInstaller --onefile --console --name MuseOnPC agent.py
echo.
if exist dist\MuseOnPC.exe (
  echo PRONTO: dist\MuseOnPC.exe
) else (
  echo FALHOU: ve os erros acima.
)
pause
