@echo off
title JackStrip - building portable EXE
cd /d "%~dp0"
echo ===================================================
echo   Building dist\JackStrip_V9.13.exe (portable, single file)
echo ===================================================
rem GitHub edition: never bundle private templates
set JACKSTRIP_LOCAL=
set JACKSTRIP_NO_SPLASH=
set PY=python
where python >nul 2>nul || set PY=py
%PY% -m pip install -r requirements.txt pyinstaller >nul
echo Build started %DATE% %TIME% > build_log.txt
if exist "dist\JackStrip_V9.13.exe" del /q "dist\JackStrip_V9.13.exe"
echo Please wait, this takes a few minutes...
%PY% -m PyInstaller --noconfirm --clean --distpath dist --workpath build JackStrip.spec >> build_log.txt 2>&1
if not exist "dist\JackStrip_V9.13.exe" (
  echo SPLASH_BUILD_FAILED_RETRY_WITHOUT_SPLASH >> build_log.txt
  set JACKSTRIP_NO_SPLASH=1
  %PY% -m PyInstaller --noconfirm --clean --distpath dist --workpath build JackStrip.spec >> build_log.txt 2>&1
)
if exist "dist\JackStrip_V9.13.exe" (echo BUILD_OK >> build_log.txt & echo. & echo   Build complete: dist\JackStrip_V9.13.exe) else (echo BUILD_FAILED >> build_log.txt & echo. & echo   Build FAILED - see build_log.txt)
timeout /t 15
