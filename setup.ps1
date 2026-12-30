<#
.SYNOPSIS
  Creates the BookFinder virtual environments on Windows.
.EXAMPLE
  .\setup.ps1                      # core only
  .\setup.ps1 core,detection       # chosen groups
  .\setup.ps1 all                  # everything
#>
param([string[]]$Groups = @('core'))
$ErrorActionPreference = 'Stop'
$known = 'core', 'detection', 'tracking', 'paddle', 'easyocr'
# Accept both 'a,b' as one string and separate values.
$Groups = @($Groups | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ })
if ($Groups -contains 'all') { $Groups = $known }
$bad = $Groups | Where-Object { $known -notcontains $_ }
if ($bad) { throw "Unknown group: $($bad -join ', '). Choose from: $($known -join ', '), all" }

& py -3.12 --version
if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 was not found. Install it with: py install 3.12' }

foreach ($group in $Groups) {
    $venv = Join-Path $PSScriptRoot ".venv-$group"
    $python = Join-Path $venv 'Scripts\python.exe'
    $lock = Join-Path $PSScriptRoot "requirements\lock\$group-win-py312.txt"
    $source = Join-Path $PSScriptRoot "requirements\$group.in"
    if (Test-Path $lock) { $source = $lock }

    Write-Host "== $group (from $source)"
    if (-not (Test-Path $python)) {
        & py -3.12 -m venv $venv
        if ($LASTEXITCODE -ne 0) { throw "Could not create $venv" }
    }
    & $python -m pip install --disable-pip-version-check --quiet -r $source
    if ($LASTEXITCODE -ne 0) { throw "Installation failed for $group" }
    & $python -m pip check
    if ($LASTEXITCODE -ne 0) { throw "Dependency check failed for $group" }
}
Write-Host 'Done. Activate one with, for example: .\.venv-core\Scripts\Activate.ps1'
