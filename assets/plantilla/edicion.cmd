@echo off
setlocal
set "RAIZ=%~dp0"
set "PY=%RAIZ%.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" "%RAIZ%herramientas\edicion.py" %*
