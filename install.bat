@echo off
rem Local Art Studio: one-step install. Double-click this file.
rem It puts everything the studio needs inside this folder: ComfyUI (the drawing engine), the Python libraries
rem and the AI models. Nothing is installed anywhere else on your computer. Safe to run again: it carries on
rem where it stopped. Details and options: setup\install.ps1
title Local Art Studio: install
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup\install.ps1" %*
if errorlevel 1 (
  echo.
  echo  The install did not finish. Read the message above, then run install.bat again: it resumes.
  echo.
)
pause
