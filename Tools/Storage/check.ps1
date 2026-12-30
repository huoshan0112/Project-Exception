param([string]$Mono)
$ErrorActionPreference="Stop"
$dir=Join-Path $env:TEMP ("R3Storage-"+[guid]::NewGuid())
$compiler=Join-Path $env:WINDIR "Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$old=$env:EXCEPTION_VOICES
New-Item -ItemType Directory -Path $dir | Out-Null
Push-Location -LiteralPath $dir
try {
    $env:EXCEPTION_VOICES=Join-Path $PSScriptRoot "../../Game/Assets/Resources/Voices"
    & $compiler /nologo /target:library /codepage:65001 /warnaserror /out:Simulation.dll "$PSScriptRoot\..\..\Game\Assets\Simulation\*.cs"
    if ($LASTEXITCODE) { throw "simulation compilation failed" }
    & $compiler /nologo /codepage:65001 /warnaserror /reference:Simulation.dll /out:Restart.exe "$PSScriptRoot\Restart.cs"
    if ($LASTEXITCODE) { throw "runner compilation failed" }
    foreach ($phase in 'write','verify') {
        if ($Mono) { & $Mono ./Restart.exe $phase }
        else { & ./Restart.exe $phase }
        if ($LASTEXITCODE) { throw "storage $phase failed" }
    }
} finally {
    $env:EXCEPTION_VOICES=$old
    Pop-Location
    if ((Resolve-Path -LiteralPath $dir).Path -eq $dir) {
        Get-ChildItem -LiteralPath $dir -File | ForEach-Object { Remove-Item -LiteralPath $_.FullName }
        Remove-Item -LiteralPath $dir
    }
}
