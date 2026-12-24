@echo off
rem Local Art Studio runner: draws everything in the queue, one picture at a time, then closes.
rem Start it by double-clicking this file, or with the "Start drawing" button on the web page.
title Local Art Studio runner
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto :nopython

rem Optional GPU queue (the author's own script, not part of this project). When the script is on this computer,
rem the runner waits for its turn on the graphics card first. Without the script this part is skipped.
if not exist "%USERPROFILE%\.claude\scripts\gpu-queue\gpu-lease.ps1" goto :draw
powershell -NoProfile -ExecutionPolicy Bypass -File "%USERPROFILE%\.claude\scripts\gpu-queue\gpu-lease.ps1" acquire -Name "Game Studio" -Priority 5
if errorlevel 2 exit /b 0

:draw
.venv\Scripts\python.exe studio.py run
if exist "%USERPROFILE%\.claude\scripts\gpu-queue\gpu-lease.ps1" powershell -NoProfile -ExecutionPolicy Bypass -File "%USERPROFILE%\.claude\scripts\gpu-queue\gpu-lease.ps1" release -Name "Game Studio"
echo.
echo  ============================================================
echo   Queue empty. Open the web page to see the results.
echo  ============================================================
timeout /t 30
exit /b 0

:nopython
echo.
echo  The studio's Python environment was not found (.venv\Scripts\python.exe).
echo  Create it first: see "Quick start" in README.md.
echo.
pause
exit /b 1
