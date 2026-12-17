# -*- mode: python ; coding: utf-8 -*-

from PyInstaller.utils.hooks import collect_all

vg_dir = r"C:\Users\Stasik\AppData\Local\Programs\Python\Python313\Lib\site-packages\vgamepad"

binaries = [
    (rf"{vg_dir}\win\vigem\client\x64\ViGEmClient.dll", r"vgamepad\win\vigem\client\x64"),
    (rf"{vg_dir}\win\vigem\client\x86\ViGEmClient.dll", r"vgamepad\win\vigem\client\x86"),
]

datas, _, hiddenimports = collect_all("vgamepad")

a = Analysis(
    ['src\\listener.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='listener',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['icon.ico'],
)
