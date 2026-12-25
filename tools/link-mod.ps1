# Nur ASCII in dieser Datei: Windows PowerShell 5 liest sie sonst falsch.
# Verknuepft das Repo mit dem HoI4-mod-Ordner (Windows, keine Admin-Rechte noetig).
# Aufruf aus dem Repo-Root:  .\tools\link-mod.ps1
param(
    [string]$ModName = "aot_mod",
    [string]$HoiUserDir = (Join-Path ([Environment]::GetFolderPath("MyDocuments")) "Paradox Interactive\Hearts of Iron IV")
)
$ErrorActionPreference = "Stop"
$repo = Resolve-Path (Join-Path $PSScriptRoot "..")
$modDir = Join-Path $HoiUserDir "mod"
$target = Join-Path $modDir $ModName
$modFile = Join-Path $modDir "$ModName.mod"

if (-not (Test-Path $modDir)) { New-Item -ItemType Directory -Path $modDir | Out-Null }
if (Test-Path $target) {
    # Ein alter Ordner oder ein Link auf ein anderes Repo wuerde sonst unbemerkt weiter geladen
    $existing = Get-Item $target
    if ($existing.LinkType -ne "Junction" -or @($existing.Target)[0].TrimEnd('\') -ne $repo.Path.TrimEnd('\')) {
        throw "$target existiert, zeigt aber nicht auf dieses Repo. Bitte umbenennen oder entfernen und neu starten."
    }
    Write-Host "Junction existiert schon: $target"
} else {
    New-Item -ItemType Junction -Path $target -Target $repo | Out-Null
    Write-Host "Junction angelegt: $target -> $repo"
}

$descriptor = Get-Content (Join-Path $repo "descriptor.mod") -Raw
$pathLine = 'path="' + ($target -replace '\\', '/') + '"'
# UTF-8 ohne BOM schreiben (PowerShell 5 wuerde sonst ein BOM voranstellen)
[IO.File]::WriteAllText($modFile, $descriptor.TrimEnd() + "`r`n" + $pathLine + "`r`n", (New-Object Text.UTF8Encoding $false))
Write-Host "Launcher-Datei geschrieben: $modFile"
Write-Host "Jetzt im Paradox-Launcher eine Playlist mit '$ModName' anlegen."
