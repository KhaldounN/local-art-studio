@echo off
rem Local Art Studio: opens the web page (http://127.0.0.1:8765) in your browser. Close this window to stop the page.
title Local Art Studio page
cd /d "%~dp0"
rem Which Python: the studio's own .venv, else the one inside ComfyUI (put there by install.bat), else any Python 3
rem (the page itself needs only Python's standard library).
set "PY="
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
if not defined PY if exist "ComfyUI_windows_portable\python_embeded\python.exe" set "PY=ComfyUI_windows_portable\python_embeded\python.exe"
if not defined PY if exist "comfyui-folder.txt" for /f "usebackq delims=" %%i in ("comfyui-folder.txt") do if exist "%%i\python_embeded\python.exe" set "PY=%%i\python_embeded\python.exe"
if defined PY goto :open
where python >nul 2>nul
if not errorlevel 1 set "PY=python"
if defined PY goto :open
echo.
echo  The studio is not installed yet.
echo  Double-click install.bat first: it downloads everything the studio needs into this folder.
echo.
pause
exit /b 1

:open
"%PY%" studio.py web
if errorlevel 1 pause
