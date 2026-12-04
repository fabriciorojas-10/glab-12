# Instala las dependencias (solo la primera vez) y abre el servidor de desarrollo del laboratorio.
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot 'ajax-react-lab')
if (-not (Test-Path -LiteralPath 'node_modules/.package-lock.json')) {
    & npm.cmd ci --no-audit --no-fund
    if ($LASTEXITCODE -ne 0) { throw 'Falló la instalación de npm.' }
}
$env:BROWSER = 'none'
$env:HOST = '127.0.0.1'
$env:PORT = '3012'
Write-Host 'Archivo de personajes (SWAPI): http://127.0.0.1:3012/'
& npm.cmd start
exit $LASTEXITCODE
