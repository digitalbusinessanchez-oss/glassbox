# Executa el laboratori de punta a punta i desa les captures reals a .\captures
# Ús (des de la carpeta del projecte):
#   powershell -ExecutionPolicy Bypass -File .\eines\fes_captures.ps1
# Mentre s'executa, no toquis l'ordinador: les captures són de la finestra activa.
$ErrorActionPreference = "Continue"
$arrel = Split-Path -Parent $PSScriptRoot
Set-Location $arrel

Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class Finestra {
    [StructLayout(LayoutKind.Sequential)]
    public struct RECT { public int Left; public int Top; public int Right; public int Bottom; }
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
    [DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr hWnd, int attr, out RECT r, int size);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int cmd);
}
"@
[Finestra]::SetProcessDPIAware() | Out-Null
$finestra = [Finestra]::GetForegroundWindow()

# Finestra de mida fixa (110 x 45) perquè les captures es llegeixin bé al document
[Finestra]::ShowWindow($finestra, 9) | Out-Null
try {
    $ui = $Host.UI.RawUI
    $finestraMida = $ui.WindowSize; $finestraMida.Width = [Math]::Min($finestraMida.Width, 110); $ui.WindowSize = $finestraMida
    $memoria = $ui.BufferSize; $memoria.Width = 110; $memoria.Height = 3000; $ui.BufferSize = $memoria
    $finestraMida = $ui.WindowSize; $finestraMida.Width = 110; $finestraMida.Height = [Math]::Min(45, $ui.MaxPhysicalWindowSize.Height); $ui.WindowSize = $finestraMida
} catch { Write-Host "No s'ha pogut canviar la mida de la finestra: $_" }

function Desa-Captura([string]$nom) {
    Start-Sleep -Milliseconds 1200
    $r = New-Object Finestra+RECT
    $mida = [Runtime.InteropServices.Marshal]::SizeOf([type][Finestra+RECT])
    if ([Finestra]::DwmGetWindowAttribute($finestra, 9, [ref]$r, $mida) -ne 0) {
        [Finestra]::GetWindowRect($finestra, [ref]$r) | Out-Null
    }
    $amplada = $r.Right - $r.Left
    $alcada = $r.Bottom - $r.Top
    $bmp = New-Object System.Drawing.Bitmap $amplada, $alcada
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($r.Left, $r.Top, 0, 0, $bmp.Size)
    $bmp.Save((Join-Path $arrel "captures\$nom.png"), [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose()
    $bmp.Dispose()
}

function Executa([string]$ordre) {
    Write-Host "(.venv) " -NoNewline -ForegroundColor Green
    Write-Host "PS $arrel> " -NoNewline
    Write-Host $ordre -ForegroundColor Yellow
    Invoke-Expression $ordre
}

# 0. Preparació (només el primer cop triga una mica)
New-Item -ItemType Directory -Force -Path (Join-Path $arrel "captures") | Out-Null
Start-Transcript -Path (Join-Path $arrel "captures\registre_execucio.txt") -Force | Out-Null
& "$PSScriptRoot\prepara.ps1"
. "$PSScriptRoot\entorn.ps1"
New-Item -ItemType Directory -Force -Path (Join-Path $arrel "captures") | Out-Null
Write-Host "Comencen les captures. No toquis l'ordinador fins que surti 'Fet'." -ForegroundColor Green
Start-Sleep -Seconds 3

# Captura 1: laboratori vulnerable en marxa
Clear-Host
Executa ".\lab\arrenca.ps1 vulnerable"
Desa-Captura "captura1"

# Captura 2: la web vulnerable al navegador (Chrome o Edge sense finestra)
$navegador = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
    "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1
$sortida2 = Join-Path $arrel "captures\captura2.png"
$proces = Start-Process -FilePath $navegador -WindowStyle Hidden -PassThru -ArgumentList @(
    "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
    "--user-data-dir=`"$arrel\.eines\perfil-navegador`"", "--window-size=1280,800",
    "--virtual-time-budget=6000", "--screenshot=`"$sortida2`"", "http://127.0.0.1:5000/")
$proces.WaitForExit(30000) | Out-Null
for ($i = 0; $i -lt 20 -and -not (Test-Path $sortida2); $i++) { Start-Sleep -Seconds 1 }

# Captura 3: ingesta
Clear-Host
Executa "python -m glassbox recon lab --etiqueta vulnerable"
Desa-Captura "captura3"

# Captura 4: puntuació i determinisme
Clear-Host
Executa "python -m glassbox puntua sortida\dataset_lab_vulnerable.json"
Executa "(Get-FileHash sortida\resultats_lab_vulnerable.json -Algorithm SHA256).Hash"
Executa "python -m glassbox puntua sortida\dataset_lab_vulnerable.json | Out-Null"
Executa "(Get-FileHash sortida\resultats_lab_vulnerable.json -Algorithm SHA256).Hash"
Desa-Captura "captura4"

# Captura 5: validació de la vulnerable i execució sobre l'endurida
Clear-Host
Executa "python -m glassbox valida sortida\resultats_lab_vulnerable.json --config vulnerable"
Executa ".\lab\arrenca.ps1 endurida -Breu"
Executa "python -m glassbox recon lab --etiqueta endurida"
Executa "python -m glassbox puntua sortida\dataset_lab_endurida.json"
Executa "python -m glassbox valida sortida\resultats_lab_endurida.json --config endurida"
Desa-Captura "captura5"

# Captura 6: registre d'evidències i detecció d'una manipulació
Clear-Host
$registre = (Get-ChildItem "evidencies\lab_vulnerable_*.jsonl" | Sort-Object Name | Select-Object -Last 1).Name
Executa "python -m glassbox verifica evidencies\$registre"
Executa "Copy-Item evidencies\$registre evidencies\copia_manipulada.jsonl"
Executa '$l = Get-Content -Encoding UTF8 evidencies\copia_manipulada.jsonl; $l[2] = $l[2].Replace(''"estat":404'', ''"estat":200''); [IO.File]::WriteAllLines("$PWD\evidencies\copia_manipulada.jsonl", $l)'
Executa "python -m glassbox verifica evidencies\copia_manipulada.jsonl"
Desa-Captura "captura6"

# Captura 7: proves automàtiques
Clear-Host
Executa "python -m pytest -v"
Desa-Captura "captura7"

& "$arrel\lab\atura.ps1"
Write-Host ""
Write-Host "Fet. Les captures són a $arrel\captures" -ForegroundColor Green
Stop-Transcript | Out-Null
