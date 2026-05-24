@echo off
setlocal

set URL=%~1
set OUTNAME=%~2

if "%URL%"=="" (
    echo ERROR: Falta URL.
    exit /b 1
)

if "%OUTNAME%"=="" (
    echo ERROR: Falta nombre de salida.
    exit /b 1
)

echo Descargando: %URL%
echo Salida: %OUTNAME%.mp3

.\yt-dlp -x --audio-format mp3 -o "%OUTNAME%.%%(ext)s" "%URL%"

if errorlevel 1 (
    echo ERROR: Fallo la descarga.
    exit /b 1
)

echo Descarga terminada: %OUTNAME%.mp3