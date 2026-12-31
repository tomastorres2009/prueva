@echo off
title Arreglar el arranque de Onda
net session >nul 2>&1
if errorlevel 1 (
  powershell -NoProfile -Command "Start-Process -FilePath $env:ComSpec -ArgumentList ('/c \"\"' + '%~f0' + '\"\"') -Verb RunAs"
  exit /b
)
powershell -NoProfile -ExecutionPolicy Bypass -Command "$t = [IO.File]::ReadAllText('%~f0'); Invoke-Expression $t.Substring($t.LastIndexOf('#ONDA#') + 6)"
exit /b %errorlevel%
#ONDA#
# Vuelve a poner a Onda en la lista de arranque de la PC. No borra ni mueve nada del disco.
# Solo agrega una entrada y pide que el proximo encendido sea en Onda, una vez. Windows sigue siendo lo que prende siempre.
$ErrorActionPreference = 'Stop'
$camino = '\EFI\Onda\shimx64.efi'
function Fin($t, $c) { Write-Host ''; Write-Host $t -ForegroundColor $c; if (-not $env:ONDA_PRUEBA) { Write-Host ''; Read-Host 'Presiona Enter para cerrar' | Out-Null }; if ($c -eq 'Green') { exit 0 } else { exit 1 } }
function Bcd { $s = & "$env:SystemRoot\System32\bcdedit.exe" @args 2>&1 | Out-String; if ($LASTEXITCODE -ne 0) { throw $s.Trim() }; $s }
$letra = $null
try {
    Write-Host 'Buscando Onda en el arranque de la PC...'
    foreach ($l in 'Z','Y','X','W','V') { if (-not (Test-Path "${l}:\")) { & "$env:SystemRoot\System32\mountvol.exe" "${l}:" /S; if ($LASTEXITCODE -eq 0) { $letra = $l; break } } }
    if (-not $letra) { Fin 'No pude abrir la zona de arranque. No cambie nada. Mandame una foto de esta ventana.' 'Yellow' }
    $hay = Test-Path "${letra}:$camino"
    $lista = (Get-ChildItem "${letra}:\EFI" -Directory -Force | ForEach-Object Name) -join ', '
    if (-not $hay) { Fin "El arranque de Onda no esta en su lugar. No cambie nada. Hay: $lista. Mandame una foto de esta ventana." 'Yellow' }
    Write-Host "Onda esta ahi. En el arranque hay: $lista"
    $id = $null
    foreach ($b in ((Bcd /enum firmware) -split "(\r?\n){2,}")) { if ($b -like "*$camino*" -and $b -match '\{[0-9a-fA-F-]{36}\}') { $id = $Matches[0]; break } }
    if ($id) { Write-Host 'La entrada ya existia; la uso.' }
    else {
        if ((Bcd /copy '{bootmgr}' /d Onda) -notmatch '\{[0-9a-fA-F-]{36}\}') { throw 'Windows no dijo cual es la entrada nueva' }
        $id = $Matches[0]
        try { Bcd /set $id path $camino | Out-Null; Bcd /set '{fwbootmgr}' displayorder $id /addlast | Out-Null }
        catch { Bcd /delete $id | Out-Null; throw }
        Write-Host 'Entrada nueva creada.'
    }
    Bcd /set '{fwbootmgr}' bootsequence $id | Out-Null
    $f = Bcd /enum '{fwbootmgr}'
    if ($f -notlike "*$id*") { Fin 'La PC no guardo el cambio. Mandame una foto de esta ventana.' 'Yellow' }
} catch { Fin ("No se pudo: " + $_.Exception.Message + "`nMandame una foto de esta ventana.") 'Yellow' }
finally { if ($letra) { & "$env:SystemRoot\System32\mountvol.exe" "${letra}:" /D } }
Fin "LISTO. Guarda lo que tengas abierto y elige Reiniciar en Windows: la PC entra a Onda.`nTus archivos y Windows no se tocaron." 'Green'
