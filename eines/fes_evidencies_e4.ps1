# Evidències de l'E4: permisos de l'entorn endurit, validació a cegues amb els
# escenaris nous i proves automàtiques. Desa captures reals i dades a evidencies\E4.
# Ús (des de la carpeta del projecte):
#   powershell -ExecutionPolicy Bypass -File .\eines\fes_evidencies_e4.ps1
# Mentre s'executa, no toquis l'ordinador: les captures són de la finestra activa.
$ErrorActionPreference = "Continue"
$arrel = Split-Path -Parent $PSScriptRoot
Set-Location $arrel
$desti = Join-Path $arrel "evidencies\E4"
New-Item -ItemType Directory -Force -Path $desti, (Join-Path $desti "dades") | Out-Null
Start-Transcript -Path (Join-Path $desti "registre_execucio.txt") -Force | Out-Null

. "$PSScriptRoot\captura.ps1"
& "$PSScriptRoot\prepara.ps1"
. "$PSScriptRoot\entorn.ps1"
Write-Host "Comencen les captures. No toquis l'ordinador fins que surti 'Fet'." -ForegroundColor Green
Start-Sleep -Seconds 3

# EV01: permisos de l'entorn endurit (anònim, usuari normal i administrador)
Clear-Host
Executa ".\lab\arrenca.ps1 endurida -Breu"
Executa "python lab\comprova_permisos.py"
Desa-Captura (Join-Path $desti "EV01_permisos_endurida.png")

# EV02-EV04: GlassBox sobre els tres escenaris nous
$n = 2
foreach ($e in @("escenari-b", "escenari-c", "escenari-d")) {
    Clear-Host
    Executa ".\lab\arrenca.ps1 $e -Breu"
    Executa "python -m glassbox recon lab --etiqueta $e"
    Executa "python -m glassbox puntua sortida\dataset_lab_$e.json"
    Executa "python -m glassbox valida sortida\resultats_lab_$e.json --config $e"
    Desa-Captura (Join-Path $desti ("EV0{0}_{1}.png" -f $n, $e))
    $n++
}

# EV05: resum de la validació i integritat dels registres
Clear-Host
Executa "python lab\resum_validacio.py"
$regB = (Get-ChildItem "evidencies\lab_escenari-b_*.jsonl" | Sort-Object Name | Select-Object -Last 1).Name
$regP = (Get-ChildItem "evidencies\permisos_endurida_*.jsonl" | Sort-Object Name | Select-Object -Last 1).Name
Executa "python -m glassbox verifica evidencies\$regB"
Executa "python -m glassbox verifica evidencies\$regP"
Desa-Captura (Join-Path $desti "EV05_resum_validacio.png")

# EV06: proves automàtiques
Clear-Host
Executa "python -m pytest -v"
Desa-Captura (Join-Path $desti "EV06_pytest.png")

& "$arrel\lab\atura.ps1"

# Còpia de les dades i dels registres d'aquesta execució
$dades = Join-Path $desti "dades"
Copy-Item "sortida\permisos_endurida.json", "sortida\resum_validacio.json" -Destination $dades -Force
foreach ($e in @("escenari-b", "escenari-c", "escenari-d")) {
    Copy-Item "sortida\dataset_lab_$e.json", "sortida\resultats_lab_$e.json" -Destination $dades -Force
    $reg = Get-ChildItem "evidencies\lab_${e}_*.jsonl" | Sort-Object Name | Select-Object -Last 1
    Copy-Item $reg.FullName -Destination $dades -Force
}
Copy-Item "evidencies\$regP" -Destination $dades -Force

Write-Host ""
Write-Host "Fet. Les evidències són a $desti" -ForegroundColor Green
Stop-Transcript | Out-Null
