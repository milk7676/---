# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['供水管网数据分析软件.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('示例数据.xlsx', '.'),
        ('config_template.json', '.'),
        ('requirements.txt', '.'),
    ],
    hiddenimports=[
        'pandas',
        'numpy',
        'matplotlib',
        'seaborn',
        'openpyxl',
        'psutil',
        'scipy',
        'tkinter',
        'matplotlib.backends.backend_tkagg',
        'matplotlib.font_manager',
        'PIL',
        'PIL._tkinter_finder'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='兰城供水管网数据分析软件',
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
    icon=None,
)
