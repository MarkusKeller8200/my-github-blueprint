<#
  Wächter einrichten (Windows, #247): prüft Git, Docker und Python, legt die Einstellungen an, trägt den Wächter in den
  Autostart des eigenen Benutzers ein und startet ihn. Braucht keine Administratorrechte. Mehrfach ausführbar.

    powershell -ExecutionPolicy Bypass -File waechter\einrichten.ps1
    powershell -ExecutionPolicy Bypass -File waechter\einrichten.ps1 -Entfernen    Autostart weg, Wächter beenden

  -Entfernen lässt Einstellungen, Klone, Protokolle und Container stehen.
#>
param([switch]$Entfernen)
$ErrorActionPreference = 'Stop'
$Skript = Join-Path $PSScriptRoot 'waechter.py'
$Ordner = Join-Path $env:LOCALAPPDATA 'dev-pc-waechter'
$Verknuepfung = Join-Path ([Environment]::GetFolderPath('Startup')) 'Dev-PC-Waechter.lnk'

function PythonFinden {
    # «python» kann nur ein Verweis auf den Microsoft Store sein: darum wirklich ausführen
    foreach ($aufruf in @(@('py', '-3'), @('python'))) {
        if (-not (Get-Command $aufruf[0] -ErrorAction SilentlyContinue)) { continue }
        $weitere = @($aufruf | Select-Object -Skip 1)
        try { $pfad = & $aufruf[0] @weitere -c 'import sys; print(sys.executable if sys.version_info >= (3, 11) else str())' } catch { continue }
        if ($LASTEXITCODE -eq 0 -and $pfad) { return "$pfad".Trim() }
    }
    throw 'Python 3.11 oder neuer fehlt. Installieren mit: winget install Python.Python.3.13'
}

$python = PythonFinden
if (Test-Path $Ordner) { & $python $Skript beenden }
if ($Entfernen) {
    if (Test-Path $Verknuepfung) { Remove-Item $Verknuepfung }
    Write-Host 'Autostart entfernt.'
    exit 0
}

foreach ($programm in 'git', 'docker') {
    if (-not (Get-Command $programm -ErrorAction SilentlyContinue)) { throw "$programm fehlt." }
}
New-Item -ItemType Directory -Force $Ordner | Out-Null
$einstellungen = Join-Path $Ordner 'waechter.toml'
if (-not (Test-Path $einstellungen)) {
    Copy-Item (Join-Path $PSScriptRoot 'waechter.beispiel.toml') $einstellungen
    Write-Host "Einstellungen angelegt, bitte Module eintragen: $einstellungen"
}
if (-not (Test-Path (Join-Path $Ordner 'token.txt'))) {
    Write-Host 'Ohne token.txt bemerkt der Wächter Labels an Pull Requests nur alle paar Minuten (README).'
}

$pythonw = Join-Path (Split-Path $python) 'pythonw.exe'      # ohne Fenster
if (-not (Test-Path $pythonw)) { throw "pythonw.exe fehlt neben $python." }
$link = (New-Object -ComObject WScript.Shell).CreateShortcut($Verknuepfung)
$link.TargetPath = $pythonw
$link.Arguments = "`"$Skript`" start"
$link.WorkingDirectory = $Ordner
$link.Description = 'Rollt Zwischenstände der Module im lokalen Docker aus'
$link.Save()

# Ein laufender Wächter darf seinen Build noch fertig machen
$frist = (Get-Date).AddMinutes(45)
while ((Test-Path (Join-Path $Ordner 'beenden')) -and (Get-Date) -lt $frist) { Start-Sleep -Seconds 1 }
Start-Process $pythonw -ArgumentList "`"$Skript`" start" -WorkingDirectory $Ordner
Write-Host "Wächter läuft. Protokolle: $(Join-Path $Ordner 'protokoll')" -ForegroundColor Green
