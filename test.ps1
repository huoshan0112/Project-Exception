$ErrorActionPreference = "Stop"
$compiler = Join-Path $env:WINDIR "Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$exe = Join-Path $env:TEMP ("ProjectException-" + [guid]::NewGuid() + ".exe")
try {
    & $compiler /nologo "/out:$exe" "$PSScriptRoot\Core\Resolver.cs" "$PSScriptRoot\Tests\Examples.cs"
    if ($LASTEXITCODE -ne 0) { throw "Compilation failed" }
    & $exe
    if ($LASTEXITCODE -ne 0) { throw "Checks failed" }
} finally {
    if (Test-Path -LiteralPath $exe) { Remove-Item -LiteralPath $exe }
}
