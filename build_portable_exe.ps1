$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvPython = Join-Path $projectRoot '.venv\Scripts\python.exe'

if (-not (Test-Path $venvPython)) {
    throw 'Ambiente virtual nao encontrado. Execute setup_and_run.bat primeiro.'
}

& $venvPython -m pip install --upgrade pip
& $venvPython -m pip install pyinstaller

$pyInstallerArgs = @(
    '--noconfirm',
    '--clean',
    '--onedir',
    '--name', 'Extrator_PDF_Streamlit',
    '--add-data', 'app.py;.',
    '--add-data', 'src;src',
    '--add-data', 'README.md;.',
    '--add-data', 'INSTALACAO.md;.',
    '--add-data', 'DISTRIBUICAO.md;.',
    '--add-data', 'setup_and_run.bat;.',
    '--add-data', 'run_app.bat;.',
    '--add-data', 'Rubrica_88081039000121_14052024_110404.PDF;.',
    'launcher_portable.py'
)

& $venvPython -m PyInstaller @pyInstallerArgs

$distFolder = Join-Path $projectRoot 'dist\Extrator_PDF_Streamlit'
$releaseFolder = Join-Path $projectRoot 'release\Extrator_PDF_Streamlit_Portavel'
$zipPath = Join-Path $projectRoot 'release\Extrator_PDF_Streamlit_Portavel.zip'

if (Test-Path $releaseFolder) {
    Remove-Item $releaseFolder -Recurse -Force
}

if (Test-Path $zipPath) {
    Remove-Item $zipPath -Force
}

New-Item -ItemType Directory -Path $releaseFolder | Out-Null
Copy-Item $distFolder\* $releaseFolder -Recurse -Force

$zipScript = @"
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(r'$releaseFolder')
target = Path(r'$zipPath')

with ZipFile(target, 'w', compression=ZIP_DEFLATED) as archive:
    for path in root.rglob('*'):
        if path.is_file():
            archive.write(path, path.relative_to(root))
"@

& $venvPython -c $zipScript

Write-Host "Executavel gerado em: $distFolder"
Write-Host "Pacote portavel gerado em: $zipPath"