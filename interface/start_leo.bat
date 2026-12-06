@echo off
title LEO AI
cd /d "%~dp0.."

echo ==============================
echo          LEO AI
echo ==============================
echo.
echo Starting LEO backend...
echo.

start "LEO Backend" /min cmd /c "python interface\server.py"

timeout /t 3 /nobreak >nul

echo Backend started.
echo Opening LEO interface...
echo.

start "" "%CD%\interface\index.html"

exit