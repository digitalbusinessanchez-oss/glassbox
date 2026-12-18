# Ajudes per fer captures reals de la finestra del terminal (s'inclou amb ". .\eines\captura.ps1").
# La finestra es posa a 110 x 45 i a dalt a l'esquerra perquè no la tapi la barra de tasques.
Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class FinestraGB {
    [StructLayout(LayoutKind.Sequential)]
    public struct RECT { public int Left; public int Top; public int Right; public int Bottom; }
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
    [DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr hWnd, int attr, out RECT r, int size);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int cmd);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr hWnd, IntPtr after, int x, int y, int cx, int cy, uint flags);
}
"@
[FinestraGB]::SetProcessDPIAware() | Out-Null
$script:GB_FINESTRA = [FinestraGB]::GetForegroundWindow()
[FinestraGB]::ShowWindow($script:GB_FINESTRA, 9) | Out-Null
try {
    $ui = $Host.UI.RawUI
    $m = $ui.WindowSize; $m.Width = [Math]::Min($m.Width, 110); $ui.WindowSize = $m
    $b = $ui.BufferSize; $b.Width = 110; $b.Height = 3000; $ui.BufferSize = $b
    $m = $ui.WindowSize; $m.Width = 110; $m.Height = [Math]::Min(45, $ui.MaxPhysicalWindowSize.Height); $ui.WindowSize = $m
} catch { Write-Host "No s'ha pogut canviar la mida de la finestra: $_" }
# SWP_NOSIZE (1) | SWP_NOZORDER (4): només la mou a dalt a l'esquerra
[FinestraGB]::SetWindowPos($script:GB_FINESTRA, [IntPtr]::Zero, 16, 16, 0, 0, 5) | Out-Null

function Desa-Captura([string]$ruta) {
    Start-Sleep -Milliseconds 1200
    $r = New-Object FinestraGB+RECT
    $mida = [Runtime.InteropServices.Marshal]::SizeOf([type][FinestraGB+RECT])
    if ([FinestraGB]::DwmGetWindowAttribute($script:GB_FINESTRA, 9, [ref]$r, $mida) -ne 0) {
        [FinestraGB]::GetWindowRect($script:GB_FINESTRA, [ref]$r) | Out-Null
    }
    $bmp = New-Object System.Drawing.Bitmap ($r.Right - $r.Left), ($r.Bottom - $r.Top)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($r.Left, $r.Top, 0, 0, $bmp.Size)
    $bmp.Save($ruta, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose()
    $bmp.Dispose()
}

function Executa([string]$ordre) {
    Write-Host "(.venv) " -NoNewline -ForegroundColor Green
    Write-Host "PS $((Get-Location).Path)> " -NoNewline
    Write-Host $ordre -ForegroundColor Yellow
    Invoke-Expression $ordre
}
