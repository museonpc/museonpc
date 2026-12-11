@echo off
REM ============================================================
REM  Muse - Plugin Local v0.4 (LEITURA + ESCRITA)
REM  Duplo clique neste ficheiro para arrancar o agente.
REM  Para parar: fecha a janela ou carrega Ctrl+C.
REM ============================================================
chcp 65001 >nul
cd /d "%~dp0"
title Muse Plugin Local v0.4 - LEITURA + ESCRITA

echo A verificar o Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo ERRO: o Python nao foi encontrado neste PC.
    echo Instala o Python a partir de https://www.python.org/downloads/
    echo e, durante a instalacao, marca a opcao "Add python.exe to PATH".
    echo Depois volta a fazer duplo clique neste ficheiro.
    echo.
    pause
    exit /b 1
)

echo.
echo Como queres arrancar o agente?
echo   1 = LOCAL     (so neste PC, como na v0.1 - recomendado para testar)
echo   2 = TAILSCALE (so na tua rede Tailscale; dispositivo muse ou token)
echo.
set "MODO=local"
set /p "ESCOLHA=Escreve 1 ou 2 e carrega Enter [1]: "
if "%ESCOLHA%"=="2" set "MODO=tailscale"

echo.
echo A arrancar o agente em modo %MODO%... (nao feches esta janela enquanto trabalhas)
echo.
python agente.py --modo %MODO%

echo.
echo O agente parou.
pause
