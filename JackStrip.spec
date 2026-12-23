# -*- mode: python ; coding: utf-8 -*-
# JackStrip PRO V9.15 - portable single-file build
# Build:  build_exe.bat
# The bootloader splash (assets/splash.png) shows instantly while the EXE unpacks; the app closes it and
# continues with its own live splash. Set JACKSTRIP_NO_SPLASH=1 to build without it (fallback).
# Editions: build_exe.bat = GitHub edition (no private data). build_local.bat sets JACKSTRIP_LOCAL to a private
# template file, which is bundled as local_templates.json and gives JackStrip_V9.15_LOCAL.exe.
import os
import shutil
LOCAL = os.environ.get('JACKSTRIP_LOCAL', '')
datas = []
if LOCAL:
    if not os.path.isfile(LOCAL):
        raise SystemExit('JACKSTRIP_LOCAL: file not found: ' + LOCAL)
    os.makedirs('build', exist_ok=True)
    shutil.copyfile(LOCAL, os.path.join('build', 'local_templates.json'))
    datas = [(os.path.join('build', 'local_templates.json'), '.')]
USE_SPLASH = os.environ.get('JACKSTRIP_NO_SPLASH') != '1' and os.path.exists(os.path.join('assets', 'splash.png'))

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=['openpyxl'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'scipy', 'IPython', 'jupyter', 'notebook', 'PyQt5', 'PyQt6', 'pytest'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

extra = []
if USE_SPLASH:
    splash = Splash(os.path.join('assets', 'splash.png'), binaries=a.binaries, datas=a.datas, text_pos=None,
                    minify_script=True, always_on_top=True)
    extra = [splash, splash.binaries]

exe = EXE(
    pyz,
    a.scripts,
    *extra,
    a.binaries,
    a.datas,
    [],
    name='JackStrip_V9.15' + ('_LOCAL' if LOCAL else ''),
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=[os.path.join('assets', 'icon.ico')],
    version=None,
)
