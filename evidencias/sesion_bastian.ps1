$ErrorActionPreference = 'Stop'
$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
$env:NO_COLOR = '1'; $env:FORCE_COLOR = '0'
Set-Location (Split-Path $PSScriptRoot)
function prompt { "BASTIAN PS $($PWD.Path)> " }
function Ejecutar([string]$linea, [scriptblock]$accion) { Write-Host "$(prompt)$linea"; & $accion; if ($LASTEXITCODE) { exit $LASTEXITCODE } }

Write-Host '=== Equipo ==='
Ejecutar 'whoami' { whoami }
Ejecutar 'hostname' { hostname }
Ejecutar 'node --version' { node --version }
Ejecutar 'npm.cmd --version' { npm.cmd --version }

Write-Host '=== Proyecto ==='
Set-Location ajax-react-lab
Ejecutar 'git log --oneline' { git log --oneline }
Ejecutar 'npm.cmd ls react axios react-bootstrap bootstrap react-scripts --depth=0' { npm.cmd ls react axios react-bootstrap bootstrap react-scripts --depth=0 }
Ejecutar 'Get-ChildItem src -Recurse -Include *.js, *.css -Name' { Get-ChildItem src -Recurse -Include *.js, *.css -Name }

Write-Host '=== Swapi ==='
Ejecutar '$r = Invoke-RestMethod "https://swapi.dev/api/people/?search=sky"; $r.count; $r.results.name' { $r = Invoke-RestMethod "https://swapi.dev/api/people/?search=sky"; $r.count; $r.results.name }
Ejecutar '$p = Invoke-RestMethod "https://swapi.dev/api/people/"; "count=$($p.count) por_pagina=$($p.results.Count) next=$($p.next)"' { $p = Invoke-RestMethod "https://swapi.dev/api/people/"; "count=$($p.count) por_pagina=$($p.results.Count) next=$($p.next)" }

Write-Host '=== Build ==='
Ejecutar 'npm.cmd run build' { npm.cmd run build }
