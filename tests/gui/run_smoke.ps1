# Offscreen GUI smoke test with QGIS 4.0's Python. The exit code comes from the
# log's final "SMOKE: N passed, M failed" line (python-qgis.bat can crash at
# teardown). Usage: tests\gui\run_smoke.ps1
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$log = Join-Path $here "smoke.log"
$qgis = "C:/Program Files/QGIS 4.0.0/bin/python-qgis.bat"
if (Test-Path $log) { Remove-Item $log -Force }
$env:QT_QPA_PLATFORM = "offscreen"
Push-Location $here
try { & $qgis smoke_offscreen.py $log | Out-Host } finally { Pop-Location }
if (-not (Test-Path $log)) { Write-Host "SMOKE: no log written"; exit 2 }
$last = Get-Content $log | Where-Object { $_ -match '^SMOKE: \d+ passed, \d+ failed' } | Select-Object -Last 1
if (-not $last) { Write-Host "SMOKE: no result line in $log"; exit 2 }
Write-Host $last
if ($last -match ' 0 failed') { exit 0 } else { exit 1 }
