# Run from a writable build folder. Uses Python 3, NumPy and Pillow for pixel measurements.
param(
    [Parameter(Mandatory=$true)][string]$Folder,
    [string]$Python='python'
)
$ErrorActionPreference='Stop'
$Folder=(Resolve-Path -LiteralPath $Folder).Path
$player=Join-Path $Folder 'IceRoom.exe'
$run=Join-Path $env:TEMP ('IceMotion-'+[guid]::NewGuid().ToString('N'))
function Invoke-IceMotionCheck([string]$Label,[string]$Flags,[string]$Marker) {
    $log="$run-$Label.log"
    $arguments='-screen-fullscreen 0 -screen-width 1280 -screen-height 720 -iceReview '+$Flags+' -logFile "'+$log+'"'
    $p=Start-Process -WindowStyle Hidden -FilePath $player -ArgumentList $arguments -PassThru
    if (!$p.WaitForExit(240000)) { throw "Timeout, inspect PID $($p.Id) and $log" }
    $rows=Get-Content -LiteralPath $log
    if ($p.ExitCode -ne 0 -or !($rows -match $Marker) -or
        !($rows -match '^ICE_COVERAGE 1 TemporalAntiAliasing') -or
        $rows -match 'Exception:|ERROR: Shader|Incomplete |ReadPixels was called|Failed to load|TAA is disabled') {
        throw "Inspect $log"
    }
    Write-Host "$Label $log"
    $rows | Where-Object {$_ -match '^ICE_' -and $_ -notmatch '^ICE_(SPAN|LEAD_ROW|PLANES|NATIVE) '}
}

$start=[DateTime]::UtcNow
$baseline=Invoke-IceMotionCheck 'previous' '-iceEdges -icePrevious' '^ICE_EDGES_OK 60$'
$current=Invoke-IceMotionCheck 'current' '-iceEdges' '^ICE_EDGES_OK 32$'
foreach ($view in 0,1) {
    $a=@($baseline -match "^ICE_PHASE $view ")
    $b=@($current -match "^ICE_PHASE $view ")
    if ($a.Count -ne 1 -or $b.Count -ne 1 -or ($a[0] -split ' ')[2] -ne ($b[0] -split ' ')[2]) {
        throw "Mismatched temporal samples, view $view"
    }
    foreach ($mode in 'previous','current','spatial','reference') {
        $frames=if ($mode -eq 'reference') {7} else {0..14}
        foreach ($i in $frames) {
            $file=Get-Item -LiteralPath (Join-Path $Folder ("edge-$view-$mode-{0:D2}.png" -f $i))
            if ($file.LastWriteTimeUtc -lt $start -or !$file.Length) {throw "Stale image $file"}
        }
    }
}
& $Python (Join-Path $PSScriptRoot 'ice_edges.py') $Folder
if ($LASTEXITCODE -ne 0) {throw 'Edge regression'}
$timing=Invoke-IceMotionCheck 'play' '-iceTour -iceDay -icePace -ice60 -iceTrace -iceDrain' '^ICE_PACE_OK 1620 '
$timing
if (!($timing -match '^ICE_ROUTE_STATS 1620 0 0 ') -or
    !($timing -match '^ICE_DRAWS 1620 [1-9][0-9]* 0$')) {
    throw 'Inspect camera draws, long frames or wet reflections on the dry route'
}
# CPU submission can get many frames ahead of the off-screen target. Verify
# all requests, the bounded queue and the cost of retiring its final writes.
$lead=@($timing -match '^ICE_LEAD True 1620 0 [123] ')
$complete=@($timing -match '^ICE_COMPLETED 1620 ')
if ($lead.Count -ne 1 -or $complete.Count -ne 1) {throw 'Missing GPU completion samples'}
$elapsed=($complete[0] -split ' ')[3]
if ([double]::Parse($elapsed,[cultureinfo]::InvariantCulture) -gt 18) {
    throw 'Mean time including last completion exceeds 18 ms'
}
$pace=($timing -match '^ICE_PACE_OK ')[0] -split ' '
if ([double]::Parse($pace[3],[cultureinfo]::InvariantCulture) -gt 20 -or
    [double]::Parse($pace[4],[cultureinfo]::InvariantCulture) -gt 25) {
    throw 'Frame time regression'
}
Write-Output 'ICE_MOTION_OK'
