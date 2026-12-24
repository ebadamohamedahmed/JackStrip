@echo off
title JackStrip - building LOCAL edition (private)
cd /d "%~dp0"
echo ===================================================
echo   Building dist\JackStrip_V9.18_LOCAL.exe (portable, single file)
echo ===================================================
rem Local edition: bundles your private templates. Usage: build_local.bat "C:\path\local_templates.json"
if "%~1"=="" (echo Usage: build_local.bat "path\to\local_templates.json" & exit /b 1)
if not exist "%~1" (echo File not found: "%~1" & exit /b 1)
set "JACKSTRIP_LOCAL=%~f1"
set JACKSTRIP_NO_SPLASH=
set PY=python
where python >nul 2>nul || set PY=py
%PY% -m pip install -r requirements.txt pyinstaller >nul
echo Build started %DATE% %TIME% > build_log_local.txt
if exist "dist\JackStrip_V9.18_LOCAL.exe" del /q "dist\JackStrip_V9.18_LOCAL.exe"
echo Please wait, this takes a few minutes...
%PY% -m PyInstaller --noconfirm --clean --distpath dist --workpath build\local JackStrip.spec >> build_log_local.txt 2>&1
if not exist "dist\JackStrip_V9.18_LOCAL.exe" (
  echo SPLASH_BUILD_FAILED_RETRY_WITHOUT_SPLASH >> build_log_local.txt
  set JACKSTRIP_NO_SPLASH=1
  %PY% -m PyInstaller --noconfirm --clean --distpath dist --workpath build\local JackStrip.spec >> build_log_local.txt 2>&1
)
if exist "dist\JackStrip_V9.18_LOCAL.exe" (echo BUILD_OK >> build_log_local.txt & echo. & echo   Build complete: dist\JackStrip_V9.18_LOCAL.exe) else (echo BUILD_FAILED >> build_log_local.txt & echo. & echo   Build FAILED - see build_log_local.txt)
timeout /t 15
