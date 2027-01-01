# Run a single motion diagnostic. Image readbacks and foreground timings
# are separate launches. Run on a private standalone build, outside Assets.
param(
    [Parameter(Mandatory=$true)][string]$Folder,
    [ValidateSet('Image','Glass','Glide','Rooms','Lamps','Turn','Stride')][string]$Mode='Image',
    [switch]$Baseline,
    [switch]$FullTurn,
    [switch]$Even,
    [switch]$Fresh,
    [switch]$MirrorSun,
    [switch]$Cold
)
$ErrorActionPreference='Stop'
$folder=(Resolve-Path -LiteralPath $Folder).Path
$player=Join-Path $folder 'IceRoom.exe'
$run=Join-Path $folder ('Motion-'+$Mode+'-'+[guid]::NewGuid().ToString('N'))
$log=$run+'.log'
$flags='-screen-fullscreen 0 -screen-width 1280 -screen-height 720 -iceReview -iceTour -iceDay -iceFerry -iceMotion'
$report=Join-Path $folder 'MotionStudy'
$images=$Mode -in @('Image','Glass','Glide')
if($Mode -eq 'Glide' -and ($Baseline -or $FullTurn)){throw 'Glide keeps the same projection sizes. Use Fresh or Even.'}
if($Fresh){
    if($Mode -ne 'Glide' -or $Even){throw 'Use Fresh only with Glide at the current sizes.'}
    $flags+=' -iceEveryProjection'
}
if($MirrorSun){
    if($Mode -notin @('Turn','Stride','Glide') -or $Baseline){throw 'MirrorSun needs Glide, Turn or Stride.'}
    $flags+=' -iceMirrorSun'
}
if($Even){
    if($Mode -notin @('Turn','Stride','Glide') -or $Baseline -or $FullTurn){throw 'Compare Even with adaptive turns only.'}
    $flags+=' -iceEven'
}
if($Mode -in @('Rooms','Lamps')){
    if($Baseline -or $FullTurn -or $Cold){throw 'This probe compares both modes in one process.'}
    if($Mode -eq 'Rooms'){$flags+=' -iceRoomStudy'}else{$flags+=' -iceLampStudy'}
    $style='Hidden'
}elseif($images){
    if($Cold -or ($Mode -eq 'Image' -and $FullTurn)){throw 'Use Cold with window runs and FullTurn with glass or window runs.'}
    if($Mode -eq 'Glass'){$flags+=' -iceSweepStudy'}
    if(Test-Path -LiteralPath $report){throw "Preserve or move the previous images from $report before starting."}
    if($Mode -eq 'Glide'){$flags+=' -iceGlide'}else{$flags+=' -iceProbeVectors'}
    $style='Hidden'
}else{
    $flags+=' -iceWindow'
    if($Cold){$flags+=' -iceCold'}
    if($Mode -eq 'Stride'){$flags+=' -iceStride'}
    $style='Normal'
}
if($Baseline){$flags+=' -iceObjectStudy -iceOldFilter -iceFullTurn'}
elseif($FullTurn){$flags+=' -iceFullTurn'}
Write-Output "$flags -> $log"
$game=Start-Process -FilePath $player -ArgumentList ($flags+' -logFile "'+$log+'"') -WindowStyle $style -PassThru
if(!$game.WaitForExit(100000)){throw "Timeout. Inspect PID $($game.Id) and $log"}
$rows=Get-Content -LiteralPath $log
$rows | Where-Object {$_ -match '^ICE_(COVERAGE|FIXED_MOTION|STATIC_VELOCITY|MOTION|SHELTERED_DRAWS|FOCUS_RANGE|WINDOW|ROUTE_STATS|GPU)'}
if($game.ExitCode -or ($rows -match 'Exception:|ERROR: Shader|TAA is disabled') -or
   !($rows -match '^ICE_COVERAGE 1 TemporalAntiAliasing') -or
   (!$Baseline -and !($rows -match '^ICE_FIXED_MOTION [1-9][0-9]* 4 3$'))){throw "Invalid player $log"}
if($Mode -eq 'Lamps'){
    $samples=@($rows -match '^ICE_LAMP ')
    $samples
    if($samples.Count -ne 14 -or !($rows -match '^ICE_LAMPS_OK 14 [1-9][0-9]*$')){throw "Incomplete lamp run $log"}
    return
}
if($Mode -eq 'Rooms'){
    $samples=@($rows -match '^ICE_ROOM_SCREEN ')
    $samples
    if($samples.Count -ne 20 -or !($rows -match '^ICE_ROOMS_OK 20 [1-9][0-9]* [1-9][0-9]*$')){throw "Incomplete room run $log"}
    if($samples -notmatch '^ICE_ROOM_SCREEN \S+ \d+ \d+ \d+ [01] 0 0$'){throw "Visibility mismatch $log"}
    return
}
if($images){
    if(!($rows -match '^ICE_MOTION_OK 0$')){throw "Incomplete image run $log"}
    Move-Item -LiteralPath $report -Destination $run
    foreach($key in 'stop','arcade','shops','cafe','fork','hall'){
        if((Get-Item -LiteralPath (Join-Path $run ($key+'.rgb'))).Length -ne 66355200){throw "Short capture $key"}
        if($Mode -eq 'Glide'){
            $poses=@($rows -match "^ICE_GLIDE $key ")
            if($poses.Count -ne 24){throw "Missing poses for $key"}
            for($i=0;$i -lt 24;$i++){
                if($poses[$i] -notmatch "^ICE_GLIDE $key $i \d+ \d+ \d+$"){throw "Out of order $key $i"}
            }
        }elseif(@($rows -match "^ICE_STATIC_VELOCITY $key [0-9]+$").Count -ne 1 -or
           (!$Baseline -and !($rows -match "^ICE_STATIC_VELOCITY $key 0$"))){throw "Check $key at $run"}
    }
    Write-Output "Motion frames $run"
    return
}
$spans=@($rows -match '^ICE_SPAN ')
$planes=@($rows -match '^ICE_PLANES ')
if(!($rows -match "^ICE_WINDOW $([bool]$Cold) 0 0 0$") -or !($rows -match '^ICE_MOTION_OK 720$') -or
   !($rows -match '^ICE_ROUTE_STATS 720 ') -or $spans.Count -ne 720 -or $planes.Count -ne 720){
    throw "Incomplete or unfocused $log"
}
$names=if($Mode -eq 'Stride'){'street','window','door','mirror','counter','bend'}else{'stop','arcade','shops','cafe','fork','hall'}
$fail=@()
for($i=0;$i -lt 6;$i++){
    $samples=[Collections.Generic.List[double]]::new()
    $pixels=0L
    for($j=0;$j -lt 120;$j++){
        $k=$i*120+$j
        $s=$spans[$k] -split ' '
        $p=$planes[$k] -split ' '
        $ms=[double]::Parse($s[-1],[Globalization.CultureInfo]::InvariantCulture)
        if($s.Length -ne 8 -or $p.Length -ne 6 -or [int]$s[1] -ne $k -or [int]$s[2] -ne $i -or
           [int]$p[1] -ne $k -or [long]$p[4] -lt 0 -or !($ms -gt 0)){throw "Invalid frame $k"}
        $samples.Add($ms)
        $pixels+=[long]$p[4]
    }
    $samples.Sort()
    $mean=($samples|Measure-Object -Average).Average
    $p95=$samples[113]
    $p99=$samples[118]
    $peak=$samples[119]
    Write-Output ("{0} mean {1:F2} P95 {2:F2} P99 {3:F2} peak {4:F2} pixels {5}" -f $names[$i],$mean,$p95,$p99,$peak,$pixels)
    if(($i -eq 1 -and $pixels -le 0) -or $mean -gt 18 -or $p95 -gt 20 -or $p99 -gt 25){$fail+=$names[$i]}
}
if($fail.Count -or !($rows -match '^ICE_ROUTE_STATS 720 0 0 ')){throw ("Turn pacing failed "+($fail -join ', '))}
Write-Output 'ICE_MOTION_WINDOW_OK'
