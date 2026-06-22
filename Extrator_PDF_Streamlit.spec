# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['launcher_portable.py'],
    pathex=[],
    binaries=[],
    datas=[('app.py', '.'), ('src', 'src'), ('README.md', '.'), ('INSTALACAO.md', '.'), ('DISTRIBUICAO.md', '.'), ('setup_and_run.bat', '.'), ('run_app.bat', '.'), ('Rubrica_88081039000121_14052024_110404.PDF', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Extrator_PDF_Streamlit',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Extrator_PDF_Streamlit',
)
