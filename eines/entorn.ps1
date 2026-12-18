# Prepara l'entorn de GlassBox en aquesta sessió de PowerShell.
# No canvia res del sistema: tot el que fa servir és dins de la carpeta del projecte.
#   . .\eines\entorn.ps1
$GB_ARREL = Split-Path -Parent $PSScriptRoot
$GB_EINES = Join-Path $GB_ARREL ".eines"
$env:JAVA_HOME = Join-Path $GB_EINES "jre21"
$env:FIREBASE_EMULATORS_PATH = Join-Path $GB_EINES "emuladors"
$env:XDG_CONFIG_HOME = Join-Path $GB_EINES "config"
$env:PYTHONUTF8 = "1"
$env:PATH = "$env:JAVA_HOME\bin;$GB_EINES\node_modules\.bin;$env:PATH"
$activa = Join-Path $GB_ARREL ".venv\Scripts\Activate.ps1"
if (Test-Path $activa) { . $activa }
