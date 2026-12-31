param(
    [string]$Game = (Join-Path $PSScriptRoot '../Game'),
    [string]$Editor = 'D:\Unity\Hub\Editor\2022.3.62f3\Editor\Unity.exe',
    [switch]$Build,
    [switch]$Benchmark
)
$ErrorActionPreference='Stop'
$Game=(Resolve-Path -LiteralPath $Game).Path
$folder=Join-Path $Game 'Builds/IceRoom'
$player=Join-Path $folder 'IceRoom.exe'
$run=[guid]::NewGuid().ToString('N')
$log=Join-Path $env:TEMP "IceRoom-$run.log"

function Invoke-IceProcess([string]$Program,[string]$Arguments,[int]$Seconds,[string]$LogPath,[string]$Marker) {
    $process=Start-Process -PassThru -WindowStyle Hidden -FilePath $Program -ArgumentList ($Arguments+' -logFile "'+$LogPath+'"')
    if (!$process.WaitForExit($Seconds*1000)) {
        throw "Timeout. Inspect PID $($process.Id) and $LogPath before retrying."
    }
    $output=Get-Content -Raw -LiteralPath $LogPath
    if ($process.ExitCode -ne 0 -or $output -notmatch $Marker -or
        $output -match 'Exception:|ERROR: Shader|Inactive Nanhui LUT|Incomplete (glazing planes|iced tea layers)|error CS[0-9]|Shader error|ReadPixels was called|Scripts have compiler errors|MissingReference|Failed to load') {
        throw "IceRoom failed. See $LogPath"
    }
}
if ($Build) {
    $arguments='-batchmode -quit -projectPath "'+$Game+'" -executeMethod IceRoomBuild.Build'
    Invoke-IceProcess $Editor $arguments 1200 "$log.build" 'Build Finished, Result: Success'
}
if (!(Test-Path -LiteralPath $player -PathType Leaf)) {throw 'Build IceRoom first.'}
Add-Type -AssemblyName System.Drawing
$start=[DateTime]::UtcNow
Invoke-IceProcess $player '-screen-fullscreen 0 -screen-width 1280 -screen-height 720 -iceReview' 180 $log '(?m)^ICE_OK 11 '
$hashes=@{}
if (!(Select-String -LiteralPath $log -Pattern '^ICE_KITCHEN_OK' -Quiet)) {throw 'Staff walk missing'}
if (!(Select-String -LiteralPath $log -Pattern '^ICE_GLASS_OK ' -Quiet)) {throw 'Glass cache check missing'}
$detail=@(Select-String -LiteralPath $log -Pattern '^ICE_DETAIL (\d+) (\d+) (\d+) (\d+) (\d+)$')
$range=@(Select-String -LiteralPath $log -Pattern '^ICE_DETAIL_RANGE (\d+) (\d+) (\d+)$')
if($detail.Count -ne 1 -or $range.Count -ne 1 -or
   (Select-String -LiteralPath $log -Pattern 'Check IceDistance bounds|Missing IceDistance' -Quiet)){
    throw "Missing or invalid street meshes. See $log"
}
$meshes=$detail[0].Matches[0].Groups
$usage=$range[0].Matches[0].Groups
if($meshes[1].Value -ne $meshes[2].Value -or $meshes[2].Value -ne $meshes[3].Value -or
   [int]$meshes[3].Value -lt 60 -or [int]$meshes[5].Value -gt .25*[int]$meshes[4].Value -or
   [int]$usage[1].Value -ne 0 -or [int]$usage[2].Value -lt 240000 -or [int]$usage[3].Value -lt 60){
    throw "Check distance, coverage and close-up restoration. See $log"
}
Write-Output $detail[0].Line
Write-Output $range[0].Line
foreach ($index in @((0..10) + 'bar' + 'storm')) {
    $values=foreach ($prefix in 'ice','night') {
        $name=if ('bar' -eq $index) {"bar-${prefix}7.png"} elseif ('storm' -eq $index) {"storm-${prefix}10.png"} else {"$prefix$index.png"}
        $path=Join-Path $folder $name
        $file=Get-Item -LiteralPath $path
        if ($file.LastWriteTimeUtc -lt $start) {throw "Stale capture $path"}
        $hash=(Get-FileHash -LiteralPath $path).Hash
        if ($hashes.ContainsKey($hash)) {throw "Duplicate captures $path and $($hashes[$hash])"}
        $hashes[$hash]=$path
        $image=[Drawing.Bitmap]::new($path)
        try {
            if ($image.Width -ne 1280 -or $image.Height -ne 720) {throw "Unexpected dimensions $path"}
            $sum=0.0
            $squared=0.0
            for ($y=8;$y -lt 720;$y+=16) {
                for ($x=8;$x -lt 1280;$x+=16) {
                    $c=$image.GetPixel($x,$y)
                    $luma=.2126*$c.R+.7152*$c.G+.0722*$c.B
                    $sum+=$luma
                    $squared+=$luma*$luma
                }
            }
            $mean=$sum/3600
            if ($squared/3600-$mean*$mean -lt 25) {throw "Low contrast $path"}
            [Math]::Round($mean,1)
        } finally {
            $image.Dispose()
        }
    }
    if ($values[0]-$values[1] -lt 2) {throw "Inspect lighting at stop $index ($values)"}
    Write-Output "stop $index  day $($values[0])  night $($values[1])"
}
$probes=@(Select-String -LiteralPath $log -Pattern '^ICE_CUBE ')
if ($probes.Count -ne 8) { throw 'Expected two non-empty cubemaps under each of four lights' }
foreach ($index in 5,9,10) {
    foreach ($sky in 'raw','cloud','dusk') {
        $path=Join-Path $folder "$sky$index.png"
        if ((Get-Item -LiteralPath $path).LastWriteTimeUtc -lt $start) {throw "Stale capture $path"}
        $hash=(Get-FileHash -LiteralPath $path).Hash
        if ($hashes.ContainsKey($hash)) {throw "Repeated light study $path"}
        $hashes[$hash]=$path
        $image=[Drawing.Bitmap]::new($path)
        try {
            if ($image.Width -ne 1280 -or $image.Height -ne 720) {throw "Bad light study $path"}
        } finally { $image.Dispose() }
    }
}
# Same pose, exposure and time of day. Check the dry arcade and the open
# pavement separately so an indiscriminate full-screen tint cannot pass.
foreach ($prefix in 'ice','night') {
    $pair=@()
    try {
        foreach ($state in 'dry','wet') {
            $path=Join-Path $folder "$state-$($prefix)0.png"
            if ((Get-Item -LiteralPath $path).LastWriteTimeUtc -lt $start) {throw "Stale capture $path"}
            $pair+=[Drawing.Bitmap]::new($path)
            if ($pair[-1].Width -ne 1280 -or $pair[-1].Height -ne 720) {throw "Unexpected dimensions $path"}
        }
        $delta=foreach ($top in 290,480) {
            $change=0.0
            $count=0
            $end=if ($top -lt 400) {330} else {700}
            for ($y=$top;$y -lt $end;$y+=8) {
                for ($x=320;$x -lt 960;$x+=8) {
                    $a=$pair[0].GetPixel($x,$y)
                    $b=$pair[1].GetPixel($x,$y)
                    $change+=[math]::Abs($a.R-$b.R)+[math]::Abs($a.G-$b.G)+[math]::Abs($a.B-$b.B)
                    $count++
                }
            }
            [math]::Round($change/(3*$count),2)
        }
        Write-Output "$prefix  sheltered delta $($delta[0])  exposed delta $($delta[1])"
        if ($delta[0] -gt 1 -or $delta[1] -lt 3) {throw "Inspect arcade wetness ($prefix)"}
    } finally {
        foreach ($bitmap in $pair) {$bitmap.Dispose()}
    }
}
# Limit the comparison to the storefront above the pavement. Moving rings
# on the ground alone must not satisfy the airborne rain check.
function Measure-IceDrops([string]$First,[string]$Second) {
    $frames=@()
    try {
        foreach ($name in $First,$Second) {
            $path=Join-Path $folder "$name.png"
            if ((Get-Item -LiteralPath $path).LastWriteTimeUtc -lt $start) {throw "Stale capture $path"}
            $frames+=[Drawing.Bitmap]::new($path)
            if ($frames[-1].Width -ne 1280 -or $frames[-1].Height -ne 720) {throw "Unexpected dimensions $path"}
        }
        $changed=0
        for ($y=12;$y -lt 340;$y+=3) {
            for ($x=240;$x -lt 1040;$x+=3) {
                $a=$frames[0].GetPixel($x,$y)
                $b=$frames[1].GetPixel($x,$y)
                if ([math]::Abs($a.G-$b.G) -gt 10) {$changed++}
            }
        }
        return $changed
    } finally {
        foreach ($frame in $frames) {$frame.Dispose()}
    }
}
$day=Measure-IceDrops 'wet-ice0' 'rain-ice0'
$night=Measure-IceDrops 'wet-night0' 'rain-night0'
$motion=Measure-IceDrops 'rain-night0' 'later-night0'
$runoff=Measure-IceDrops 'wet-night0' 'drips-night0'
Write-Output "rain samples day $day night $night moving $motion drips $runoff"
if ($day -lt 30 -or $night -lt 30 -or $motion -lt 30 -or $runoff -lt 4 -or $runoff -ge $night) {
    throw 'Inspect rain, motion and eaves'
}
foreach ($name in 'transmit8','transmit9','grazing','transmit1','pastry7','pastry-night7','tea2','silver2','till','wash','drink-day','drink-night','leaflet-day','leaflet-night','receipt-day','receipt-night','counter-day','counter-night','wide-day','wide-night','clear-day','clear-night','strip-day','strip-night','rail','strain','mixer','mixer-back','unbaked5','unbaked7') {
    $path=Join-Path $folder "$name.png"
    if ((Get-Item -LiteralPath $path).LastWriteTimeUtc -lt $start) {throw "Stale capture $path"}
    $hash=(Get-FileHash -LiteralPath $path).Hash
    if ($hashes.ContainsKey($hash)) {throw "Repeated detail capture $path"}
    $hashes[$hash]=$path
}
# The reverse view must retain the pendant bounce on the ceiling.
# In silver2 the patch lies above the fan, away from the bulbs and frame.
function Test-IceMirrorLighting([string]$Path){
    $frame=[Drawing.Bitmap]::new($Path)
    try{
        if($frame.Width -ne 1280 -or $frame.Height -ne 720){throw "Bad mirror size $Path"}
        $luma=0.0
        $warmth=0.0
        $count=0
        for($y=215;$y -lt 260;$y+=2){
            for($x=445;$x -lt 617;$x+=2){
                $c=$frame.GetPixel($x,$y)
                $luma+=($c.R+2*$c.G+$c.B)*.25
                $warmth+=([int]$c.R-[int]$c.B)
                $count++
            }
        }
        $luma/=$count
        $warmth/=$count
        Write-Output ("Mirror ceiling value {0:F1} warmth {1:F1}" -f $luma,$warmth)
        if($luma -lt 135 -or $luma -gt 205 -or $warmth -lt 50){
            throw "Check the reflected ceiling and pendant bounce in $Path"
        }
    }finally{$frame.Dispose()}
}
Test-IceMirrorLighting (Join-Path $folder 'silver2.png')
# The counter sees the shop window across the dining room. Compare the
# contribution of each projector against the same frame with reflection off.
foreach($period in 'day','night'){
    $frames=@()
    try{
        foreach($name in 'counter','wide','clear'){
            $frames+=[Drawing.Bitmap]::new((Join-Path $folder "$name-$period.png"))
            if($frames[-1].Width -ne 1280 -or $frames[-1].Height -ne 720){throw "Bad counter frame $name"}
        }
        $energy=0.0
        $reference=0.0
        $delta=0.0
        $dots=0.0
        $n=0
        for($y=227;$y -lt 399;$y+=3){
            for($x=409;$x -lt 953;$x+=3){
                $base=$frames[2].GetPixel($x,$y).G
                $a=[int]$frames[0].GetPixel($x,$y).G-$base
                $b=[int]$frames[1].GetPixel($x,$y).G-$base
                $energy+=$a*$a
                $reference+=$b*$b
                $dots+=$a*$b
                $delta+=[Math]::Abs($a-$b)
                $n++
            }
        }
        if($reference -lt 25*$n -or $energy -lt 25*$n){throw "Missing reflected light $period"}
        $match=$dots/[Math]::Sqrt($energy*$reference)
        $ratio=[Math]::Sqrt($energy/$reference)
        $errorMean=$delta/$n
        Write-Output ("Window {0} correlation {1:F3} strength {2:F3} error {3:F2}" -f $period,$match,$ratio,$errorMean)
        if($match -lt .83 -or $ratio -lt .88 -or $ratio -gt 1.14 -or $errorMean -gt 3.0){
            throw "Inspect window projection from counter $period"
        }
    }finally{foreach($bitmap in $frames){$bitmap.Dispose()}}
}
foreach ($id in 1,8,9) {
    $name=if ($id -eq 1) {'grazing'} else {"ice$id"}
    $a=[Drawing.Bitmap]::new((Join-Path $folder "$name.png"))
    $b=[Drawing.Bitmap]::new((Join-Path $folder "transmit$id.png"))
    try {
        $changed=0
        $hot=0
        for ($y=0;$y -lt 720;$y+=4) {
            for ($x=0;$x -lt 1280;$x+=4) {
                $one=$a.GetPixel($x,$y)
                $two=$b.GetPixel($x,$y)
                if ([Math]::Abs($one.G-$two.G) -gt 6) {$changed++}
                if ($x -ge 476 -and $x -lt 538 -and $y -ge 422 -and $y -lt 498 -and
                    $one.R+$one.G+$one.B -gt 600) {$hot++}
            }
        }
        Write-Output "glass $id changed samples $changed, bright patch $hot"
        if ($changed -lt 600 -or ($id -eq 9 -and $hot -gt 45)) {throw "Inspect glazing $name"}
    } finally {$a.Dispose();$b.Dispose()}
}
foreach ($id in 5,7) {
    $name=if ($id -eq 5) {'ice5'} else {'bar-ice7'}
    $on=[Drawing.Bitmap]::new((Join-Path $folder "$name.png"))
    $off=[Drawing.Bitmap]::new((Join-Path $folder "unbaked$id.png"))
    try {
        $darker=0
        $net=0
        $black=0
        for ($y=8;$y -lt 720;$y+=4) {
            for ($x=8;$x -lt 1280;$x+=4) {
                $delta=$off.GetPixel($x,$y).G-$on.GetPixel($x,$y).G
                $net+=$delta
                if ($delta -gt 5) {$darker++}
                if ($delta -gt 86) {$black++}
            }
        }
        Write-Output "contact $id shaded $darker heavy $black net $net"
        if ($darker -lt 65 -or $black -gt 250 -or $net -lt 5000) {throw "Inspect contact bake at $name"}
    } finally {$on.Dispose();$off.Dispose()}
}
# The neutral view retains exposure and ACES. A changed global gain alone
# should not pass as a colour grade. Check colour separation at three depths.
foreach ($time in 'day','night') {
    $prefix=if ($time -eq 'day') {'ice'} else {'night'}
    foreach ($index in 5,7,9) {
        $pair=@()
        try {
            foreach ($name in "plain-$time$index","$prefix$index") {
                $path=Join-Path $folder "$name.png"
                if ((Get-Item -LiteralPath $path).LastWriteTimeUtc -lt $start) {throw "Stale capture $path"}
                $pair+=[Drawing.Bitmap]::new($path)
                if ($pair[-1].Width -ne 1280 -or $pair[-1].Height -ne 720) {throw "Bad palette study $path"}
            }
            $delta=0
            $clipped=0
            $gain=0
            $count=0
            for ($y=4;$y -lt 720;$y+=8) {
                for ($x=4;$x -lt 1280;$x+=8) {
                    $a=$pair[0].GetPixel($x,$y)
                    $b=$pair[1].GetPixel($x,$y)
                    $delta+=[Math]::Abs($a.R-$b.R)+[Math]::Abs($a.G-$b.G)+[Math]::Abs($a.B-$b.B)
                    $low=[Math]::Min($b.R,[Math]::Min($b.G,$b.B))
                    $gain+=[Math]::Max($b.R,[Math]::Max($b.G,$b.B))-$low
                    $gain-=[Math]::Max($a.R,[Math]::Max($a.G,$a.B))-[Math]::Min($a.R,[Math]::Min($a.G,$a.B))
                    if ($low -gt 245) {$clipped++}
                    if ($b.R -gt 240 -and $b.G -lt 8 -and $b.B -gt 240) {throw "Inspect shader at $name $x/$y"}
                    $count++
                }
            }
            Write-Output "palette $name channel delta $([Math]::Round($delta/(3*$count),2)) spread gain $([Math]::Round($gain/$count,2)) white $clipped/$count"
            if ($delta -lt 9*$count -or $gain -lt 3*$count -or $clipped -gt .05*$count) {throw "Inspect palette $name"}
        } finally {foreach ($image in $pair) {$image.Dispose()}}
    }
    $name=if ($time -eq 'day') {'ice5'} else {'night5'}
    $pair=@()
    try {
        foreach ($file in "screen-${time}5.png","$name.png") {
            $path=Join-Path $folder $file
            if ((Get-Item -LiteralPath $path).LastWriteTimeUtc -lt $start) {throw "Stale capture $path"}
            $pair+=[Drawing.Bitmap]::new($path)
            if ($pair[-1].Width -ne 1280 -or $pair[-1].Height -ne 720) {throw "Unexpected player size $path"}
        }
        $delta=0
        $count=0
        $outliers=0
        for ($y=4;$y -lt 720;$y+=8) {
            for ($x=4;$x -lt 1280;$x+=8) {
                $a=$pair[0].GetPixel($x,$y)
                $b=$pair[1].GetPixel($x,$y)
                $diff=[Math]::Abs($a.R-$b.R)+[Math]::Abs($a.G-$b.G)+[Math]::Abs($a.B-$b.B)
                $delta+=$diff
                $count++
                if ($diff -gt 24) {$outliers++}
            }
        }
        Write-Output "display $name mean channel error $([Math]::Round($delta/(3*$count),3)) outliers $outliers/$count"
        if ($delta -gt 3*$count -or $outliers -gt .01*$count) {throw "Inspect capture versus player $name"}
    } finally {foreach ($image in $pair) {$image.Dispose()}}
}
Write-Output "ICE_REVIEW_OK 81 frames. $log"
if ($Benchmark) {
    Invoke-IceProcess $player '-screen-fullscreen 0 -screen-width 1280 -screen-height 720 -iceReview -iceBench' 240 "$log.bench" '(?m)^ICE_BENCH_OK'
    $lines=Get-Content -LiteralPath "$log.bench"
    $lines | Where-Object {$_ -match '^ICE_DEVICE '}
    foreach ($mode in 'dry','wet','storm','reuse') {
        $rows=@($lines | Where-Object {$_ -match "^ICE_TIMING [0-3] $mode "})
        if ($rows.Count -ne 4) {throw "Missing timing samples for $mode"}
        $times=@($rows | ForEach-Object {[double]::Parse(($_ -split ' ')[4],[cultureinfo]::InvariantCulture)} | Sort-Object)
        $median=[Math]::Round(($times[1]+$times[2])/2,3)
        $renders=$rows | ForEach-Object {($_ -split ' ')[3]}
        Write-Output "$mode ms/frame $times median $median reflection passes $renders"
    }
    Write-Output "ICE_BENCH_OK $log.bench"
}
