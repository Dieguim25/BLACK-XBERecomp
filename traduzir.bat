@echo off
setlocal
rem Traducao PT-BR: aplica tools\ptbr\aplicar_traducao.py nos arquivos do jogo.
rem Usa o Python instalado; sem ele, baixa o Python embutido (embeddable) de python.org para tools\ptbr\python.
rem Uso: traduzir.bat [pasta do jogo] [ingles^|espanhol^|ambos]
title Black - Traducao PT-BR
cd /d "%~dp0"
echo.
echo   Black - Traducao PT-BR
echo   ======================
echo.

set "PYVER=3.12.10"
set "PYURL=https://www.python.org/ftp/python/%PYVER%/python-%PYVER%-embed-amd64.zip"
set "PYDIR=%~dp0tools\ptbr\python"

rem ---------------------------------------------------------------- pasta do jogo
rem O jogo usa a pasta assets ao lado do BLACK.exe antes da assets da raiz do projeto
set "PASTA=%~1"
if not defined PASTA if exist "out\build\release\assets\language" set "PASTA=out\build\release\assets"
if not defined PASTA if exist "assets\language" set "PASTA=assets"
if not defined PASTA goto :semjogo
if not exist "%PASTA%\language" goto :semjogo
echo   Pasta do jogo: %PASTA%

set "IDIOMA="
if not "%~2"=="" set "IDIOMA=--idioma %~2"

rem ---------------------------------------------------------------- python
set "PY="
if exist "%PYDIR%\python.exe" set PY="%PYDIR%\python.exe"
if not defined PY python -c "import sys; sys.exit(sys.version_info < (3, 6))" >nul 2>nul && set "PY=python"
if not defined PY py -3 -c "import sys; sys.exit(sys.version_info < (3, 6))" >nul 2>nul && set "PY=py -3"
if not defined PY call :baixar || goto :falha
if not defined PY goto :falha

rem ---------------------------------------------------------------- traducao
echo   Feche o jogo antes de continuar.
echo.
%PY% tools\ptbr\aplicar_traducao.py "%PASTA%" %IDIOMA% || goto :falha
echo.
echo   Pronto. Abra o jogo, nao precisa compilar de novo.
echo.
if not defined CI pause
exit /b 0

rem ---------------------------------------------------------------- ajudantes
:baixar
echo   Python nao encontrado. Baixando o Python %PYVER% embutido (cerca de 11 MB)
echo   de %PYURL%
set "ZIP=%TEMP%\python-%PYVER%-embed-amd64.zip"
curl.exe -L -f -s -S -o "%ZIP%" "%PYURL%" || (echo   O download falhou. Verifique a internet, ou instale o Python de python.org. & exit /b 1)
powershell -NoProfile -Command "Expand-Archive -Force -LiteralPath $env:ZIP -DestinationPath $env:PYDIR" || (echo   Nao consegui extrair o Python. & exit /b 1)
del "%ZIP%" >nul 2>nul
if not exist "%PYDIR%\python.exe" (echo   O Python baixado nao tem python.exe. & exit /b 1)
set PY="%PYDIR%\python.exe"
echo   Python embutido em tools\ptbr\python, usado nas proximas vezes.
echo.
exit /b 0

:semjogo
echo   Nao achei os arquivos do jogo (a pasta language).
echo   Coloque o jogo extraido na pasta assets do projeto, ou informe a pasta:
echo     traduzir.bat "C:\caminho\do\jogo"
goto :falha

:falha
echo.
echo   A TRADUCAO FALHOU. Leia a mensagem acima.
echo.
if not defined CI pause
exit /b 1
