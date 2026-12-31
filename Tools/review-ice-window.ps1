# A visible Unity window is required. Hidden/minimized players can tick with no camera draws.
param(
    [Parameter(Mandatory=$true)][string]$Folder,
    [ValidateRange(1,8)][int]$Repeats=2,
    [switch]$Arrival,
    [switch]$Quarter,
    [switch]$Ferry,
    [switch]$Tea,
    [switch]$Studio,
    [switch]$WarmOnly
)
$ErrorActionPreference='Stop'
$player=(Resolve-Path -LiteralPath (Join-Path $Folder 'IceRoom.exe')).Path
$run=Join-Path $env:TEMP ('IceWindow-'+[guid]::NewGuid().ToString('N'))
$failed=@()
if(@($Arrival,$Quarter,$Ferry,$Tea,$Studio | Where-Object {$_}).Count -gt 1){throw 'Choose a single route'}
$frames=if($Studio){3813}elseif($Tea){9953}elseif($Ferry){12953}elseif($Quarter){7068}elseif($Arrival){2010}else{1620}
$timeout=if($Ferry){340}else{240}
# An interrupted warm pass can be repeated on the same build. Never
# promote a warm-only log to a cold/first-launch measurement.
$first=if($WarmOnly){1}else{0}
for($i=$first;$i -le $Repeats;$i++){
    $mode=if($i -eq 0){'cold'}else{"warm$i"}
    $flags='-screen-fullscreen 0 -screen-width 1280 -screen-height 720 -iceReview -iceTour -iceDay -icePace -ice60 -iceTrace -iceWindow'
    if($Arrival){$flags+=' -iceArrival'}
    if($Quarter){$flags+=' -iceQuarter'}
    if($Ferry -or $Tea -or $Studio){$flags+=' -iceFerry'}
    if($Studio){$flags+=' -iceStudio'}
    if($Tea){$flags+=' -iceTea'}
    if($i -eq 0){$flags+=' -iceCold'}
    $log="$run-$mode.log"
    Write-Output "$mode $log"
    $game=Start-Process -FilePath $player -ArgumentList ($flags+' -logFile "'+$log+'"') -WindowStyle Normal -PassThru
    $peak=0L
    $timer=[Diagnostics.Stopwatch]::StartNew()
    while(!$game.WaitForExit(500)){
        if($timer.Elapsed.TotalSeconds -gt $timeout){throw "Timeout. Inspect PID $($game.Id) and $log"}
        $game.Refresh()
        if(!$game.HasExited){$peak=[Math]::Max($peak,$game.PeakWorkingSet64)}
    }
    Write-Output "Peak working set (bytes) $peak"
    $rows=Get-Content -LiteralPath $log
    $rows | Where-Object {$_ -match '^ICE_(PACE|ROUTE|WINDOW|LOOP|DRAWS|GPU|COVERAGE)'}
    $cold=($i -eq 0).ToString()
    if($game.ExitCode -ne 0 -or ($rows -match 'Exception:|ERROR: Shader|TAA is disabled|Incomplete ') -or
       !($rows -match '^ICE_COVERAGE 1 TemporalAntiAliasing') -or
       !($rows -match '^ICE_LOOP window=True automatic=True limit=60$') -or
       !($rows -match '^ICE_PACE_DEVICE .+ 1280x720$') -or
       !($rows -match "^ICE_DRAWS $frames [1-9][0-9]* 0$") -or
       !($rows -match "^ICE_WINDOW $cold 0 0 0$") -or
       !($rows -match "^ICE_ROUTE_STATS $frames ") -or
       @($rows -match "^ICE_PACE_OK $frames ").Count -ne 1 -or
       @($rows -match '^ICE_SPAN ').Count -ne $frames -or
       @($rows -match '^ICE_PLANES ').Count -ne $frames){
        throw "Invalid or unfocused window run. Inspect $log"
    }
    $culture=[cultureinfo]::InvariantCulture
    $summary=($rows -match '^ICE_PACE_OK ')[0] -split ' '
    $sum=0.0
    foreach($row in ($rows -match '^ICE_SPAN ')){
        $sum+=[double]::Parse(($row -split ' ')[-1],$culture)
    }
    Write-Output ("Mean {0:F3} ms" -f ($sum/$frames))
    if(!($rows -match "^ICE_ROUTE_STATS $frames 0 0 ") -or $sum/$frames -gt 18 -or
       [double]::Parse($summary[3],$culture) -gt 20 -or
       [double]::Parse($summary[4],$culture) -gt 25){
        $failed+=$mode
    }
}
if($failed.Count){throw ("Frame-time limit exceeded in "+($failed -join ', '))}
if($WarmOnly){Write-Output 'ICE_WINDOW_WARM_OK'}else{Write-Output 'ICE_WINDOW_OK'}
