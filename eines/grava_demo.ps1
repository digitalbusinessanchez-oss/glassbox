# Grava la demostració real per al vídeo de l'E4, sense haver de prémer cap tecla.
# Fa la mateixa demostració que demo.ps1 amb pauses fixes i grava la pantalla amb
# ffmpeg portable (es descarrega a .eines\ffmpeg la primera vegada). La veu s'hi
# afegeix després, en l'edició.
# Ús (des de la carpeta del projecte):
#   powershell -ExecutionPolicy Bypass -File .\eines\grava_demo.ps1
param([int]$Pausa = 5)
$ErrorActionPreference = "Continue"
$arrel = Split-Path -Parent $PSScriptRoot
Set-Location $arrel
. "$PSScriptRoot\captura.ps1"      # mida i posició de la finestra
. "$PSScriptRoot\entorn.ps1"
$desti = Join-Path $arrel "video"
New-Item -ItemType Directory -Force -Path $desti | Out-Null

# ffmpeg portable dins del projecte
$dirFf = Join-Path $arrel ".eines\ffmpeg"
$ff = Get-ChildItem $dirFf -Recurse -Filter ffmpeg.exe -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $ff) {
    Write-Host "Descarregant ffmpeg (uns 200 MB, només la primera vegada)..." -ForegroundColor Cyan
    $zip = Join-Path $arrel ".eines\ffmpeg.zip"
    $ProgressPreference = "SilentlyContinue"
    Invoke-WebRequest "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip" -OutFile $zip
    Expand-Archive $zip -DestinationPath $dirFf -Force
    $ff = Get-ChildItem $dirFf -Recurse -Filter ffmpeg.exe | Select-Object -First 1
}
if (-not $ff) { throw "No s'ha pogut preparar ffmpeg" }

# La finestra del terminal queda sempre per sobre de les altres mentre es grava
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class FinestraVideo {
    [DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr hWnd, IntPtr after, int x, int y, int cx, int cy, uint flags);
    [DllImport("user32.dll")] public static extern int GetWindowLong(IntPtr hWnd, int index);
    [DllImport("user32.dll")] public static extern int SetWindowLong(IntPtr hWnd, int index, int value);
}
"@
$fin = [FinestraVideo]::GetConsoleWindow()
if ($fin -eq [IntPtr]::Zero) { $fin = $script:GB_FINESTRA }
[FinestraGB]::ShowWindow($fin, 9) | Out-Null
# Mentre es grava, la finestra no es pot maximitzar ni canviar de mida
# (es treuen WS_MAXIMIZEBOX i WS_THICKFRAME de l'estil i es restaura al final)
$estilOriginal = [FinestraVideo]::GetWindowLong($fin, -16)
[void][FinestraVideo]::SetWindowLong($fin, -16, ($estilOriginal -band (-bnot 0x50000)))
# HWND_TOPMOST (-1) amb SWP_NOSIZE | SWP_NOMOVE | SWP_FRAMECHANGED | SWP_SHOWWINDOW
[FinestraVideo]::SetWindowPos($fin, [IntPtr](-1), 0, 0, 0, 0, 0x63) | Out-Null
[FinestraVideo]::SetForegroundWindow($fin) | Out-Null

# Rectangle de la finestra (píxels reals) per retallar-la a l'edició
$r = New-Object FinestraGB+RECT
$mida = [Runtime.InteropServices.Marshal]::SizeOf([type][FinestraGB+RECT])
if ([FinestraGB]::DwmGetWindowAttribute($fin, 9, [ref]$r, $mida) -ne 0) {
    [FinestraGB]::GetWindowRect($fin, [ref]$r) | Out-Null
}
Add-Type -AssemblyName System.Windows.Forms
$pantalla = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds

Clear-Host
Write-Host "La gravació comença en 5 segons. No toquis l'ordinador ni la finestra fins que surti 'Fet' (uns 2 minuts)." -ForegroundColor Green
Start-Sleep -Seconds 5
Clear-Host
[Console]::CursorVisible = $false

$video = Join-Path $desti "pantalla.mkv"
$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $ff.FullName
$psi.Arguments = "-y -loglevel error -nostats -f gdigrab -framerate 30 -draw_mouse 0 -i desktop " +
                 "-c:v libx264 -preset ultrafast -crf 16 -pix_fmt yuv444p `"$video`""
$psi.UseShellExecute = $false
$psi.RedirectStandardInput = $true
$psi.CreateNoWindow = $true
$proc = [System.Diagnostics.Process]::Start($psi)
$rellotge = [System.Diagnostics.Stopwatch]::StartNew()
$marques = New-Object System.Collections.ArrayList
function Marca([string]$nom) { [void]$marques.Add([ordered]@{ pas = $nom; segons = [Math]::Round($rellotge.Elapsed.TotalSeconds, 2) }) }
Start-Sleep -Seconds 2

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
# Escriu l'ordre lletra a lletra i després l'executa de veritat
function Ordre([string]$ordre) {
    Write-Host "(.venv) " -NoNewline -ForegroundColor Green
    Write-Host "PS $((Get-Location).Path)> " -NoNewline
    foreach ($c in $ordre.ToCharArray()) { Write-Host $c -NoNewline -ForegroundColor Yellow; Start-Sleep -Milliseconds 25 }
    Start-Sleep -Milliseconds 400
    Write-Host ""
    Invoke-Expression $ordre
}
function Espera { Start-Sleep -Seconds $Pausa }

# 1. Què demostrem
Marca "01_que_demostrem"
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
Marca "02_abast"
Titol "2. Com està implementat"
Mostra "scope.json" 2 15
Espera
Marca "03_detectors_puntuacio"
Mostra "glassbox\detectors.py" 13 18
Mostra "glassbox\puntuacio.py" 12 30
Espera
Marca "04_regles_b"
Mostra "lab\rules\database.escenari-b.json" 1 7
Espera

# 3. Demostració real
Marca "05_arrenca_recon"
Titol "3. Demostració real sobre l'escenari B"
Ordre ".\lab\arrenca.ps1 escenari-b -Breu"
Ordre "python -m glassbox recon lab --etiqueta demo-b"
Espera
Marca "06_puntua"
Ordre "python -m glassbox puntua sortida\dataset_lab_demo-b.json"
Espera
Marca "07_justificacio"
Ordre "(Get-Content sortida\resultats_lab_demo-b.json -Encoding UTF8 | ConvertFrom-Json).resultats[0].justificacio"
Espera

# 4. Resultat
Marca "08_valida"
Titol "4. Resultat: coincideix amb el que esperàvem?"
Ordre "python -m glassbox valida sortida\resultats_lab_demo-b.json --config escenari-b"
Espera
Marca "09_motiu_fn"
Mostra "glassbox\ingesta.py" 159 162
Espera
Marca "10_verifica"
$registre = (Get-ChildItem "evidencies\lab_demo-b_*.jsonl" | Sort-Object Name | Select-Object -Last 1).Name
Ordre "python -m glassbox verifica evidencies\$registre"
Espera
Marca "11_historial"
Ordre "Get-Content evidencies\E4\historial_git.txt -Encoding UTF8"
Espera
Marca "fi"

$proc.StandardInput.Write("q")
$proc.StandardInput.Flush()
[void]$proc.WaitForExit(20000)
[Console]::CursorVisible = $true
# La finestra torna a ser normal: estil original i HWND_NOTOPMOST (-2)
[void][FinestraVideo]::SetWindowLong($fin, -16, $estilOriginal)
[FinestraVideo]::SetWindowPos($fin, [IntPtr](-2), 0, 0, 0, 0, 0x63) | Out-Null

[ordered]@{
    finestra = [ordered]@{ esquerra = $r.Left; dalt = $r.Top; dreta = $r.Right; baix = $r.Bottom }
    pantalla = [ordered]@{ amplada = $pantalla.Width; alcada = $pantalla.Height }
    marques  = $marques
} | ConvertTo-Json -Depth 4 | Set-Content (Join-Path $desti "marques.json") -Encoding UTF8

& "$arrel\lab\atura.ps1"
Write-Host ""
Write-Host "Fet. La gravació és a $video" -ForegroundColor Green
