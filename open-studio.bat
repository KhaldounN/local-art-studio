@echo off
rem Local Art Studio: opens the web page (http://127.0.0.1:8765) in your browser. Close this window to stop the page.
title Local Art Studio page
cd /d "%~dp0"
rem The page itself needs only Python's standard library, so any Python 3 can show it.
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" studio.py web
  goto :end
)
where python >nul 2>nul
if not errorlevel 1 (
  python studio.py web
  goto :end
)
where py >nul 2>nul
if not errorlevel 1 (
  py -3 studio.py web
  goto :end
)
echo.
echo  Python was not found on this computer.
echo  Install Python 3 from https://www.python.org/downloads/ and tick "Add python.exe to PATH",
echo  then follow "Quick start" in README.md.
echo.
pause
exit /b 1

:end
if errorlevel 1 pause
