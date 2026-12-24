@echo off
rem Local Art Studio commands, with whichever Python the studio has. Examples:
rem   studio models        studio status        studio add examples\demo-smoke-test.json
setlocal
set "HERE=%~dp0"
set "PY="
if exist "%HERE%.venv\Scripts\python.exe" set "PY=%HERE%.venv\Scripts\python.exe"
if not defined PY if exist "%HERE%ComfyUI_windows_portable\python_embeded\python.exe" set "PY=%HERE%ComfyUI_windows_portable\python_embeded\python.exe"
if not defined PY if exist "%HERE%comfyui-folder.txt" for /f "usebackq delims=" %%i in ("%HERE%comfyui-folder.txt") do if exist "%%i\python_embeded\python.exe" set "PY=%%i\python_embeded\python.exe"
if not defined PY (
  echo  The studio is not installed yet. Double-click install.bat first.
  exit /b 1
)
"%PY%" "%HERE%studio.py" %*
