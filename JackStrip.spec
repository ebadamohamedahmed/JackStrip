# -*- mode: python ; coding: utf-8 -*-
# JackStrip Express PRO V9.8 - portable single-file build (formerly PatchCAD Express PRO)
# Build:  build_exe.bat
# The bootloader splash (assets/splash.png) shows instantly while the EXE unpacks; the app closes it and
# continues with its own live splash. Set JACKSTRIP_NO_SPLASH=1 to build without it (fallback).
import os
USE_SPLASH = os.environ.get('JACKSTRIP_NO_SPLASH') != '1' and os.path.exists(os.path.join('assets', 'splash.png'))

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[],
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
    name='JackStrip_V9.8',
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
