param([string]$Capture,[string]$Build)
$ErrorActionPreference="Stop"
$fx=Join-Path $env:WINDIR "Microsoft.NET\Framework64\v4.0.30319"
$exe=if ($Build) { $Build } else { Join-Path $env:TEMP ("NightBridge-"+[guid]::NewGuid()+".exe") }
try {
    & "$fx\csc.exe" /nologo /target:winexe /codepage:65001 /warnaserror "/out:$exe" "/lib:$fx\WPF" /r:PresentationCore.dll,PresentationFramework.dll,WindowsBase.dll,System.Xaml.dll "$PSScriptRoot\Tools\Preview\*.cs" "$PSScriptRoot\Game\Assets\Simulation\*.cs" "$PSScriptRoot\Game\Assets\BridgeView\*.cs"
    if ($LASTEXITCODE -ne 0) { throw "Compilation failed" }
    if ($Build) { return }
    if ($Capture) { & $exe $Capture | Out-Null } else { & $exe | Out-Null }
    if ($LASTEXITCODE -ne 0) { throw "Preview failed" }
} finally {
    if (!$Build -and (Test-Path -LiteralPath $exe)) { Remove-Item -LiteralPath $exe }
}
