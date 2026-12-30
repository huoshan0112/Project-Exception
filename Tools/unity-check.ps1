param(
    [Parameter(Mandatory=$true)][string]$Editor,
    [ValidateSet("Initialize","Build","Smoke")][string]$Task="Build"
)
$ErrorActionPreference="Stop"
$project=Join-Path (Split-Path $PSScriptRoot -Parent) "Game"
$logs=Join-Path $project "Logs"
$player=Join-Path $project "Builds\Windows\NightBridge.exe"
New-Item -ItemType Directory -Path $logs -Force | Out-Null
$log=Join-Path $logs ("M2-"+$Task+"-"+[guid]::NewGuid().ToString("N")+".log")
if ($Task -eq "Smoke") {
    $app=$player
    $options="-batchmode -nightBridgeCheck -screen-fullscreen 0 -screen-width 1280 -screen-height 720"
    $marker="NIGHTBRIDGE_CHECK_OK"
} else {
    $expected=((Get-Content (Join-Path $project "ProjectSettings/ProjectVersion.txt") -First 1) -split ": ")[1]
    $actual=(Get-Item -LiteralPath $Editor).VersionInfo.ProductVersion -split "_" | Select-Object -First 1
    if (!$expected -or $actual -ne $expected) { throw "Expected Unity $expected, got $actual" }
    $app=$Editor
    $method=if ($Task -eq "Initialize") { "Initialize" } else { "Windows" }
    $marker=if ($Task -eq "Initialize") { "NIGHTBRIDGE_READY" } else { "NIGHTBRIDGE_BUILT" }
    $options='-batchmode -nographics -quit -projectPath "' + $project + '" -executeMethod BridgeBuild.' + $method
}
if (!(Test-Path -LiteralPath $app -PathType Leaf)) { throw "Missing executable $app" }
Write-Output "Log $log"
$process=Start-Process -FilePath $app -ArgumentList ($options+' -logFile "'+$log+'"') -WindowStyle Hidden -PassThru
$limit=if ($Task -eq "Smoke") { 90000 } else { 1200000 }
if (!$process.WaitForExit($limit)) { throw "Timed out. Inspect process $($process.Id) and $log" }
if ($process.ExitCode -ne 0 -or !(Test-Path -LiteralPath $log) -or
    !(Select-String -Path $log -SimpleMatch $marker -Quiet)) {
    throw "$Task failed ($($process.ExitCode)). Inspect $log"
}
$faults=Select-String -Path $log -Pattern 'Unable to parse file|Parser Failure at line|error CS[0-9]+|NullReferenceException:|MissingReferenceException:|The referenced script .* is missing'
if ($faults) { throw "Unity reported errors in $log at line $($faults[0].LineNumber)" }
Select-String -Path $log -SimpleMatch $marker | ForEach-Object { $_.Line }
