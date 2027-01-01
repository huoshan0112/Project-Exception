# Sample both projector paths on the same build. Keep captures outside
# version control. For live frame timings use review-ice-window -Crossing.
param([Parameter(Mandatory=$true)][string]$Folder)
$ErrorActionPreference='Stop'
$player=(Resolve-Path -LiteralPath (Join-Path $Folder 'IceRoom.exe')).Path
$root=Split-Path -Parent $player
$target=Join-Path $env:TEMP ('StreetGlass-'+[guid]::NewGuid().ToString('N'))
$frames=@(306..783 | Where-Object {$_%18 -eq 0 -or $_ -eq 510 -or $_ -eq 628})
Add-Type -AssemblyName System.Drawing
foreach($mode in @('full','belt')){
    $dir=Join-Path $target $mode
    New-Item -ItemType Directory -Path $dir -Force|Out-Null
    $log=Join-Path $dir 'review.log'
    $flags='-screen-fullscreen 0 -screen-width 1280 -screen-height 720 -iceReview -iceFerry -iceStreetGlass'
    if($mode -eq 'full'){$flags+=' -iceLegacyFront'}
    $started=[DateTime]::UtcNow
    $game=Start-Process -FilePath $player -ArgumentList ($flags+' -logFile "'+$log+'"') -WindowStyle Hidden -PassThru
    if(!$game.WaitForExit(120000)){throw "Check $log and PID $($game.Id)"}
    $rows=Get-Content -LiteralPath $log
    $hits=@($rows -match '^ICE_STREET_GLASS ')
    $pixels=if($mode -eq 'full'){331776}else{215040}
    if($game.ExitCode -ne 0 -or ($rows -match 'Exception:|ERROR: Shader|TAA is disabled') -or
       !($rows -match '^ICE_STREET_PANES 29 1388$') -or $hits.Count -ne $frames.Count -or
       @($hits -match " 2 $pixels$").Count -ne 22 -or @($hits -match ' 0 0$').Count -ne 7){
        throw "Unexpected facade pass in $log"
    }
    for($i=0;$i -lt $frames.Count;$i++){
        $frame=$frames[$i]
        $image=Join-Path $root "street-$frame.png"
        if($hits[$i] -notmatch "^ICE_STREET_GLASS $frame " -or
           (Get-Item -LiteralPath $image).LastWriteTimeUtc -lt $started){throw "Stale or missing $image"}
        Copy-Item -LiteralPath $image -Destination $dir
    }
}
# Catch missing or badly misplaced reflections, not subtler temporal faults.
# Sample the same non-periodic window details in the two stored images.
$peak=0
foreach($frame in $frames){
    $a=[Drawing.Bitmap]::new((Join-Path $target "full/street-$frame.png"))
    $b=[Drawing.Bitmap]::new((Join-Path $target "belt/street-$frame.png"))
    try {
        if($a.Width -ne 1280 -or $a.Height -ne 720 -or $b.Size -ne $a.Size){throw "Wrong capture size $frame"}
        $sum=0
        $count=0
        $outliers=0
        $min=255
        $max=0
        for($y=3;$y -lt 720;$y+=7){
            for($x=4;$x -lt 1280;$x+=7){
                $p=$a.GetPixel($x,$y)
                $q=$b.GetPixel($x,$y)
                $min=[Math]::Min($min,[int]$q.G)
                $max=[Math]::Max($max,[int]$q.G)
                $r=[Math]::Abs([int]$p.R-$q.R)
                $g=[Math]::Abs([int]$p.G-$q.G)
                $blue=[Math]::Abs([int]$p.B-$q.B)
                $sum+=$r+$g+$blue
                if($r -gt 18 -or $g -gt 18 -or $blue -gt 18){$outliers++}
                $count++
            }
        }
        $mean=$sum/($count*3)
        $peak=[Math]::Max([double]$peak,$mean)
        if($max-$min -lt 100 -or $mean -gt 2 -or $outliers -gt $count*.012){
            throw "Check frame $frame, channel error $mean, outliers $outliers / $count in $target"
        }
    }finally{$a.Dispose();$b.Dispose()}
}
Write-Output ("ICE_STREET_GLASS_OK {0} peak mean channel error {1:F3} in {2}" -f $frames.Count,$peak,$target)
