$ErrorActionPreference = "Stop"
$compiler = Join-Path $env:WINDIR "Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$exe = Join-Path $env:TEMP ("ProjectException-" + [guid]::NewGuid() + ".exe")
try {
    & $compiler /nologo "/out:$exe" /codepage:65001 /warnaserror "$PSScriptRoot\Sandbox\*.cs" "$PSScriptRoot\Game\Assets\Simulation\*.cs" "$PSScriptRoot\Game\Assets\BridgeView\*.cs" "$PSScriptRoot\Tests\*.cs"
    if ($LASTEXITCODE -ne 0) { throw "Compilation failed" }
    & $exe @args
    if ($LASTEXITCODE -ne 0) { throw "Checks failed" }
} finally {
    if (Test-Path -LiteralPath $exe) { Remove-Item -LiteralPath $exe }
}
