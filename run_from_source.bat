@echo off
title JackStrip (run from source)
cd /d "%~dp0"
set PY=python
where python >nul 2>nul || set PY=py
%PY% -c "import PySide6, pandas, openpyxl" 2>nul || %PY% -m pip install -r requirements.txt
%PY% main.py
