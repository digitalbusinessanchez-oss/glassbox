# Aixeca el laboratori amb un sol comandament (R05) i hi carrega les dades de prova.
#   .\lab\arrenca.ps1 vulnerable | endurida | escenari-b | escenari-c | escenari-d
# Projecte "demo-glassbox": l'emulador no toca cap recurs real de Firebase.
param(
    [string]$Config = "vulnerable",
    [switch]$Breu
)
$lab = $PSScriptRoot
. (Join-Path (Split-Path -Parent $lab) "eines\entorn.ps1")
& (Join-Path $lab "atura.ps1")

$cfg = Join-Path $lab "firebase.$Config.json"
if (-not (Test-Path $cfg)) { throw "No existeix la configuració $cfg" }
$log = Join-Path $lab "emulador.log"
Remove-Item $log -ErrorAction SilentlyContinue
$p = Start-Process -FilePath "cmd.exe" -WindowStyle Hidden -PassThru `
    -ArgumentList "/c firebase emulators:start --project demo-glassbox --config `"$cfg`" > `"$log`" 2>&1"
Set-Content -Path (Join-Path $lab "emulador.pid") -Value $p.Id

$limit = (Get-Date).AddMinutes(3)
do {
    Start-Sleep -Seconds 1
    $llest = (Test-Path $log) -and (Select-String -Path $log -Pattern "All emulators ready" -Quiet)
} until ($llest -or $p.HasExited -or (Get-Date) -gt $limit)
Start-Sleep -Seconds 2

if (-not $Breu -or -not $llest) {
    (Get-Content $log -Encoding UTF8) -replace "\x1b\[[0-9;]*m", "" | Write-Host
}
if (-not $llest) { throw "L'emulador no ha arrencat (mira lab\emulador.log)" }
python (Join-Path $lab "carrega_dades.py") $Config
Write-Host "Laboratori ($Config) a punt: web http://127.0.0.1:5000 · UI http://127.0.0.1:4000"
