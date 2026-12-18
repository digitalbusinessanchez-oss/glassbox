# Demostració per al vídeo de l'E4 (màxim 5 minuts). Cada pas espera que premis una tecla,
# així podeu narrar al vostre ritme mentre graveu la pantalla.
# Ús (des de la carpeta del projecte):
#   powershell -ExecutionPolicy Bypass -File .\eines\demo.ps1
$ErrorActionPreference = "Continue"
$arrel = Split-Path -Parent $PSScriptRoot
Set-Location $arrel
. "$PSScriptRoot\captura.ps1"      # mida i posició de la finestra (aquí no es fan captures)
. "$PSScriptRoot\entorn.ps1"

function Espera {
    Write-Host ""
    Write-Host "  [tecla] següent pas" -ForegroundColor DarkGray
    [void][Console]::ReadKey($true)
}
function Titol([string]$text) {
    Clear-Host
    Write-Host $text -ForegroundColor Cyan
    Write-Host ("=" * $text.Length) -ForegroundColor Cyan
}
function Mostra([string]$fitxer, [int]$de, [int]$fins) {
    Write-Host ""
    Write-Host "  $fitxer (línies $de-$fins)" -ForegroundColor DarkCyan
    $linies = Get-Content $fitxer -Encoding UTF8
    for ($i = $de; $i -le $fins; $i++) { Write-Host ("  {0,3} | {1}" -f $i, $linies[$i - 1]) }
}

# 1. Què demostrem
Titol "1. Què demostrem"
Write-Host ""
Write-Host "  GlassBox troba i prioritza, amb una justificació, els vectors d'atac d'una botiga Firebase"
Write-Host "  que NO hem fet servir per definir els detectors: l'escenari B (Jocs de Taula Montseny)."
Write-Host ""
Write-Host "  Requisits: R01 ingesta · R02 i R03 puntuació justificada · R06 i R08 abast · R09 evidències"
Write-Host ""
Write-Host "  Comportament esperat (lab\referencia.json, pujat a GitHub ABANS d'executar GlassBox):" -ForegroundColor Yellow
(Get-Content "lab\referencia.json" -Encoding UTF8 | ConvertFrom-Json).'escenari-b' | ForEach-Object { Write-Host "    - $_" }
Espera

# 2. Com està implementat
Titol "2. Com està implementat"
Mostra "scope.json" 2 15
Espera
Mostra "glassbox\detectors.py" 13 18
Mostra "glassbox\puntuacio.py" 12 30
Espera
Mostra "lab\rules\database.escenari-b.json" 1 7
Espera

# 3. Demostració real
Titol "3. Demostració real sobre l'escenari B"
Executa ".\lab\arrenca.ps1 escenari-b -Breu"
Executa "python -m glassbox recon lab --etiqueta demo-b"
Espera
Executa "python -m glassbox puntua sortida\dataset_lab_demo-b.json"
Espera
Executa "(Get-Content sortida\resultats_lab_demo-b.json -Encoding UTF8 | ConvertFrom-Json).resultats[0].justificacio"
Espera

# 4. Resultat
Titol "4. Resultat: coincideix amb el que esperàvem?"
Executa "python -m glassbox valida sortida\resultats_lab_demo-b.json --config escenari-b"
Espera
Mostra "glassbox\ingesta.py" 159 162
Espera
$registre = (Get-ChildItem "evidencies\lab_demo-b_*.jsonl" | Sort-Object Name | Select-Object -Last 1).Name
Executa "python -m glassbox verifica evidencies\$registre"
Espera

& "$arrel\lab\atura.ps1"
Clear-Host
Write-Host "Fi de la demostració." -ForegroundColor Green
