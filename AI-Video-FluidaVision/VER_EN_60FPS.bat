@echo off
title WOLF VISION - MOTOR 60 FPS ACTIVE
set "MPV_PATH=C:\mpv\mpv.exe"
set "VPY_PATH=%~dp0engine\motion.vpy"

if "%~1"=="" (
    echo [!] ERROR: Arrastra un video sobre este archivo .bat para verlo en 60 FPS.
    pause
    exit
)

echo [🧠] Iniciando interpolacion de IA (SVP 60 FPS)...
echo [🎬] Video: %~nx1
echo.

"%MPV_PATH%" --vf=vapoursynth="%VPY_PATH%" "%~1"

if %errorlevel% neq 0 (
    echo.
    echo [!] Parecia haber un problema. Asegurate de que los plugins en _tools/SVP_CORE estan correctos.
    pause
)
