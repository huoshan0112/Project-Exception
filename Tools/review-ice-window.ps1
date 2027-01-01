# A visible Unity window is required. Hidden/minimized players can tick with no camera draws.
param(
    [Parameter(Mandatory=$true)][string]$Folder,
    [ValidateRange(1,8)][int]$Repeats=2,
    [switch]$Arrival,
    [switch]$Quarter,
    [switch]$Ferry,
    [switch]$Tea,
    [switch]$Studio,
    [switch]$Quay,
    [switch]$WarmOnly,
    [switch]$Canvas,
    [switch]$Crossing,
    [switch]$NorthShops,
    [switch]$LegacyFront
)
$ErrorActionPreference='Stop'
$player=(Resolve-Path -LiteralPath (Join-Path $Folder 'IceRoom.exe')).Path
$run=Join-Path $env:TEMP ('IceWindow-'+[guid]::NewGuid().ToString('N'))
$failed=@()
if(@($Arrival,$Quarter,$Ferry,$Tea,$Studio,$Quay,$Canvas,$Crossing,$NorthShops | Where-Object {$_}).Count -gt 1){throw 'Choose a single route'}
if($LegacyFront -and !$Crossing){throw 'Use LegacyFront with Crossing for a paired measurement'}
function Get-WalkTiming {
    param([string[]]$Rows,[int]$Frames,[switch]$Aisle)
    # ICE_SPAN is zero-based. The second interval is specific to FerryPath,
    # walking south from the last bench along the lower hall's ticket aisle.
    if($Aisle){
        $start,$end,$leg=4348,4493,22
    }else{
        $start,$end,$leg=510,1053,2
    }
    $spans=@($Rows -match '^ICE_SPAN ')
    $planes=@($Rows -match '^ICE_PLANES ')
    if($spans.Count -ne $Frames -or $planes.Count -ne $Frames){throw 'Incomplete walk trace'}
    $times=[System.Collections.Generic.List[double]]::new()
    $draws=0
    $pixels=0L
    $over=0
    $culture=[cultureinfo]::InvariantCulture
    $before=$start-1
    if($spans[$before] -notmatch "^ICE_SPAN $before $($leg-1) " -or
       $spans[$end] -notmatch "^ICE_SPAN $end $($leg+1) "){
        throw "Leg $leg approach or exit changed"
    }
    $peakFrame=$start
    $peak=0
    for($f=$start;$f -lt $end;$f++){
        $s=$spans[$f] -split ' '
        $p=$planes[$f] -split ' '
        if($s.Length -ne 8 -or $p.Length -ne 6 -or [int]$s[1] -ne $f -or [int]$p[1] -ne $f -or
           $s[2] -ne [string]$leg -or [int]$s[3] -lt 0 -or [long]$p[4] -lt 0){throw "Leg $leg frame $f out of sequence"}
        $ms=[double]::Parse($s[-1],$culture)
        if($ms -le 0 -or [double]::IsNaN($ms) -or [double]::IsInfinity($ms)){throw "Invalid duration at $f"}
        $times.Add($ms)
        if($ms -gt $peak){$peak=$ms;$peakFrame=$f}
        if($ms -gt 20){$over++}
        $draws+=[int]$s[3]
        $pixels+=[long]$p[4]
    }
    if(!$Aisle -and (!$draws -or !$pixels)){throw 'Missing shopfront reflection'}
    $times.Sort()
    [pscustomobject]@{
        CountFrames=$times.Count
        PeakFrame=$peakFrame
        Draws=$draws
        Pixels=$pixels
        Mean=($times|Measure-Object -Average).Average
        P95=$times[[int][Math]::Ceiling($times.Count*.95)-1]
        P99=$times[[int][Math]::Ceiling($times.Count*.99)-1]
        Peak=$times[$times.Count-1]
        Over20=$over
    }
}

$frames=if($NorthShops){1703}elseif($Crossing){1388}elseif($Canvas){4418}elseif($Quay){5673}elseif($Studio){3813}elseif($Tea){9953}elseif($Ferry){12953}elseif($Quarter){7068}elseif($Arrival){2010}else{1620}
$timeout=if($Ferry){340}else{240}
# An interrupted warm pass can be repeated on the same build. Never
# promote a warm-only log to a cold/first-launch measurement.
$first=if($WarmOnly){1}else{0}
for($i=$first;$i -le $Repeats;$i++){
    $mode=if($i -eq 0){'cold'}else{"warm$i"}
    $flags='-screen-fullscreen 0 -screen-width 1280 -screen-height 720 -iceReview -iceTour -iceDay -icePace -ice60 -iceTrace -iceWindow'
    if($Arrival){$flags+=' -iceArrival'}
    if($Quarter){$flags+=' -iceQuarter'}
    if($Ferry -or $Tea -or $Studio -or $Quay -or $Canvas -or $Crossing -or $NorthShops){$flags+=' -iceFerry'}
    if($Quay){$flags+=' -iceQuay'}
    if($Canvas){$flags+=' -iceCanvas'}
    if($Crossing){$flags+=' -iceCrossing'}
    if($NorthShops){$flags+=' -iceNorthShops'}
    if($LegacyFront){$flags+=' -iceLegacyFront'}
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
    $rows | Where-Object {$_ -match '^ICE_(PACE|ROUTE|WINDOW|FOCUS_RANGE|LOOP|DRAWS|GPU|COVERAGE)'}
    $cold=($i -eq 0).ToString()
    if($game.ExitCode -ne 0 -or ($rows -match 'Exception:|ERROR: Shader|TAA is disabled|Incomplete |Check IceDistance bounds') -or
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
    # Section 2 is the same 543-frame walk past the tea house on all four
    # routes. Do not hide this interval inside a long route average.
    if($Crossing -or $Canvas -or $Ferry -or $Quay){
        $segment=Get-WalkTiming -Rows $rows -Frames $frames
        Write-Output ("ICE_CROSSING {0} frames {1} captures {2} pixels mean {3:F3} P95 {4:F3} P99 {5:F3} max {6:F3} over20 {7}" -f
            $segment.CountFrames,$segment.Draws,$segment.Pixels,$segment.Mean,$segment.P95,$segment.P99,$segment.Peak,$segment.Over20)
        if($segment.Mean -gt 18 -or $segment.P95 -gt 20 -or $segment.P99 -gt 25){
            $failed+=("$mode/crossing")
        }
    }
    if($Ferry){
        $hall=Get-WalkTiming -Rows $rows -Frames $frames -Aisle
        Write-Output ("ICE_AISLE {0} frames {1} captures mean {2:F3} P95 {3:F3} P99 {4:F3} max {5:F3} at {6} over20 {7}" -f
            $hall.CountFrames,$hall.Draws,$hall.Mean,$hall.P95,$hall.P99,$hall.Peak,$hall.PeakFrame,$hall.Over20)
        if($hall.Mean -gt 18 -or $hall.P95 -gt 20 -or $hall.P99 -gt 25 -or $hall.Peak -gt 1000.0/30){
            $failed+=("$mode/aisle")
        }
    }
    if($Quay -or $NorthShops){
        # Pairs of consecutive boundaries specify half-open leg ranges.
        # The north-side counter walk has its own approach and never uses
        # the section-2 reference samples from the ferry path.
        if($NorthShops){
            $key='ICE_SHOPS_RANGE'
            $expected='3 9 13 15 20 23'
            $names='stop','repair','bakery','outbound','upstairs','return'
        }else{
            $key='ICE_QUAY_RANGE'
            $expected='7 18 23 45'
            $names='station','freight','ramp','homes'
        }
        $range=@($rows -match "^$key ")
        if($range.Count -ne 1 -or $range[0] -ne "$key $expected"){
            throw "Check $key leg boundaries in $log"
        }
        $bounds=@(0)+@(($expected -split ' ') | ForEach-Object {[int]$_})
        $samples=@{}
        for($n=0;$n -lt $names.Count;$n++){$samples[$n]=[System.Collections.Generic.List[double]]::new()}
        $frame=0
        $leg=0
        $n=0
        foreach($row in ($rows -match '^ICE_SPAN ')){
            $fields=$row -split ' '
            $next=[int]$fields[2]
            if([int]$fields[1] -ne $frame -or $next -lt $leg -or $next -gt $leg+1 -or
               $next -ge $bounds[-1] -or (!$frame -and $next -ne 0)){throw "$key frame order in $log"}
            $leg=$next
            if($leg -ge $bounds[$n+1]){$n++}
            $samples[$n].Add([double]::Parse($fields[-1],$culture))
            $frame++
        }
        if($leg -ne $bounds[-1]-1){throw "Incomplete $key legs in $log"}
        for($n=0;$n -lt $names.Count;$n++){
            $times=$samples[$n]
            $times.Sort()
            $count=$times.Count
            if(!$count){throw "Empty $key reach in $log"}
            $p95=$times[[int][Math]::Ceiling($count*.95)-1]
            $p99=$times[[int][Math]::Ceiling($count*.99)-1]
            $mean=($times|Measure-Object -Average).Average
            Write-Output ("ICE_REACH {0} frames {1} mean {2:F3} P95 {3:F3} P99 {4:F3} max {5:F3}" -f
                          $names[$n],$count,$mean,$p95,$p99,$times[$count-1])
            if($mean -gt 18 -or $p95 -gt 20 -or $p99 -gt 25){$failed+=("$mode/"+$names[$n])}
        }
    }
    if(!($rows -match "^ICE_ROUTE_STATS $frames 0 0 ") -or $sum/$frames -gt 18 -or
       [double]::Parse($summary[3],$culture) -gt 20 -or
       [double]::Parse($summary[4],$culture) -gt 25){
        $failed+=$mode
    }
}
if($failed.Count){throw ("Frame-time limit exceeded in "+($failed -join ', '))}
if($WarmOnly){Write-Output 'ICE_WINDOW_WARM_OK'}else{Write-Output 'ICE_WINDOW_OK'}
