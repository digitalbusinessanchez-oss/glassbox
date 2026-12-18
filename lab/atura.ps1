# Atura el laboratori (l'emulador i tots els seus processos).
$pidf = Join-Path $PSScriptRoot "emulador.pid"
if (Test-Path $pidf) {
    $id = (Get-Content $pidf | Select-Object -First 1).Trim()
    taskkill /PID $id /T /F 2>$null | Out-Null
    Remove-Item $pidf -Force
    Start-Sleep -Seconds 2
}
