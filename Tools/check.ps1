$ErrorActionPreference = "Stop"
$compiler = Join-Path $env:WINDIR "Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$exe = Join-Path $env:TEMP ("ProjectException-" + [guid]::NewGuid() + ".exe")
$oldVoices = $env:EXCEPTION_VOICES
try {
    $env:EXCEPTION_VOICES = Join-Path $PSScriptRoot "../Game/Assets/Resources/Voices"
    & $compiler /nologo "/out:$exe" /codepage:65001 /warnaserror "$PSScriptRoot\..\Game\Assets\Simulation\*.cs" "$PSScriptRoot\..\Game\Assets\BridgeView\*.cs" "$PSScriptRoot\Checks\*.cs"
    if ($LASTEXITCODE -ne 0) { throw "Compilation failed" }
    & $exe @args
    if ($LASTEXITCODE -ne 0) { throw "Checks failed" }
} finally {
    $env:EXCEPTION_VOICES = $oldVoices
    if (Test-Path -LiteralPath $exe) { Remove-Item -LiteralPath $exe }
}
