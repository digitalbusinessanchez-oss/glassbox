# Instal·la dins de la carpeta del projecte el que necessita el laboratori:
# entorn virtual de Python, Java 21 portable, firebase-tools i els emuladors.
# Ús: powershell -ExecutionPolicy Bypass -File .\eines\prepara.ps1
$ErrorActionPreference = "Continue"
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$arrel = Split-Path -Parent $PSScriptRoot
$eines = Join-Path $arrel ".eines"
New-Item -ItemType Directory -Force -Path $eines | Out-Null

Write-Host "[1/4] Python i entorn virtual" -ForegroundColor Cyan
if (-not (Test-Path "$arrel\.venv\Scripts\python.exe")) {
    $py = $null
    foreach ($c in @("py", "python")) {
        if (Get-Command $c -ErrorAction SilentlyContinue) {
            $v = & $c --version
            if ("$v" -match "Python 3\.(\d+)" -and [int]$Matches[1] -ge 10) { $py = $c; break }
        }
    }
    if (-not $py) { throw "No trobo Python 3.10 o superior" }
    & $py -m venv "$arrel\.venv"
}
& "$arrel\.venv\Scripts\python.exe" -m pip install --quiet --disable-pip-version-check --no-cache-dir -r "$arrel\requirements.txt"
if ($LASTEXITCODE -ne 0) { throw "Error instal·lant les llibreries de Python" }

Write-Host "[2/4] Java 21 portable (Eclipse Temurin)" -ForegroundColor Cyan
$jre = Join-Path $eines "jre21"
if (-not (Test-Path "$jre\bin\java.exe")) {
    $zip = Join-Path $eines "jre21.zip"
    $tmp = Join-Path $eines "jre21-tmp"
    Invoke-WebRequest -UseBasicParsing -OutFile $zip -Uri "https://api.adoptium.net/v3/binary/latest/21/ga/windows/x64/jre/hotspot/normal/eclipse"
    New-Item -ItemType Directory -Force -Path $tmp | Out-Null
    tar -xf $zip -C $tmp
    if ($LASTEXITCODE -ne 0) { Expand-Archive -Path $zip -DestinationPath $tmp -Force }
    Move-Item (Get-ChildItem $tmp -Directory | Select-Object -First 1).FullName $jre
    Remove-Item $tmp -Recurse -Force
    Remove-Item $zip -Force
}
if (-not (Test-Path "$jre\bin\java.exe")) { throw "No s'ha pogut preparar Java 21" }

Write-Host "[3/4] Firebase CLI (firebase-tools)" -ForegroundColor Cyan
$node = node -v
if (-not $node -or [int]($node.TrimStart("v").Split(".")[0]) -lt 20) { throw "Cal Node.js 20 o superior (ara: $node)" }
if (-not (Test-Path "$eines\node_modules\.bin\firebase.cmd")) {
    npm install --prefix "$eines" firebase-tools --no-audit --no-fund --loglevel=error --cache "$eines\npm-cache"
}
if (-not (Test-Path "$eines\node_modules\.bin\firebase.cmd")) { throw "No s'ha pogut instal·lar firebase-tools" }

Write-Host "[4/4] Emuladors de Database i UI" -ForegroundColor Cyan
. "$PSScriptRoot\entorn.ps1"
firebase --non-interactive setup:emulators:database
firebase --non-interactive setup:emulators:ui
Write-Host "Entorn preparat: Python $(& python --version), Node $node, firebase-tools $(firebase --version)" -ForegroundColor Green
