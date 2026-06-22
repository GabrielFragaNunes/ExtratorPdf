$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$releaseRoot = Join-Path $projectRoot 'release\Extrator_PDF_Streamlit'
$zipPath = Join-Path $projectRoot 'release\Extrator_PDF_Streamlit.zip'

if (Test-Path $releaseRoot) {
    Remove-Item $releaseRoot -Recurse -Force
}

if (Test-Path $zipPath) {
    Remove-Item $zipPath -Force
}

New-Item -ItemType Directory -Path $releaseRoot | Out-Null

$itemsToCopy = @(
    'app.py',
    'requirements.txt',
    'README.md',
    'INSTALACAO.md',
    'DISTRIBUICAO.md',
    'setup_and_run.bat',
    'run_app.bat',
    'Rubrica_88081039000121_14052024_110404.PDF',
    'src'
)

foreach ($item in $itemsToCopy) {
    $sourcePath = Join-Path $projectRoot $item
    if (Test-Path $sourcePath) {
        Copy-Item $sourcePath -Destination $releaseRoot -Recurse -Force
    }
}

Compress-Archive -Path (Join-Path $releaseRoot '*') -DestinationPath $zipPath -Force

Write-Host "Pacote gerado em: $zipPath"