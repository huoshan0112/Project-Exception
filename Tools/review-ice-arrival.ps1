param([Parameter(Mandatory=$true)][string]$Folder)
$ErrorActionPreference='Stop'
$player=(Resolve-Path -LiteralPath (Join-Path $Folder 'IceRoom.exe')).Path
$log=Join-Path $env:TEMP ('North-'+[guid]::NewGuid().ToString('N')+'.log')
$started=[DateTime]::UtcNow
$flags='-screen-fullscreen 0 -screen-width 1280 -screen-height 720 -iceReview -iceArrival'
$process=Start-Process -FilePath $player -ArgumentList ($flags+' -logFile "'+$log+'"') -WindowStyle Hidden -PassThru
if(!$process.WaitForExit(180000)){throw "Timed out, inspect PID $($process.Id) and $log"}
$rows=Get-Content -LiteralPath $log
if($process.ExitCode -ne 0 -or !($rows -match '^ICE_EXIT_OK ') -or
    !($rows -match '^ICE_ARRIVAL_OK 27 804 ') -or
    ($rows -match 'Exception:|Missing |Check IceDistance bounds|ERROR: Shader|Blocked |Incomplete |Arrival detour')){
    throw "Check the north stop, bus clearance and walk in $log"
}
Add-Type -AssemblyName System.Drawing
# Check the light strokes against their dark backing in each part of the
# stop name and shop fascia. Also reject a single luminous panel replacing
# the grocer interior. Leave a margin for different system typefaces.
function Test-NorthContrast($bitmap,$x0,$y0,$w,$h,$label){
    $light=0
    $dark=0
    $n=0
    for($y=$y0;$y -lt $y0+$h;$y+=3){
        for($x=$x0;$x -lt $x0+$w;$x+=3){
            $pixel=$bitmap.GetPixel($x,$y)
            $v=($pixel.R+2*$pixel.G+$pixel.B)*.25
            if($v -gt 175){$light++}
            if($v -lt 110){$dark++}
            $n++
        }
    }
    if($light -lt .035*$n -or $dark -lt .22*$n){
        throw "Missing contrast for $label at ($x0,$y0) in $path"
    }
}
$seen=@{}
foreach($view in 'landing','routes','arcade','grocer','crossing','kerb','breakfast','outward','return'){
    foreach($period in 0,3,1){
        $path=Join-Path $Folder "north-$view-$period.png"
        if((Get-Item -LiteralPath $path).LastWriteTimeUtc -lt $started){throw "Stale capture $path"}
        $sha=(Get-FileHash -LiteralPath $path).Hash
        if($seen.ContainsKey($sha)){throw "Duplicate $path"}
        $seen[$sha]=$path
        $b=[Drawing.Bitmap]::new($path)
        try{
            if($b.Width -ne 1280 -or $b.Height -ne 720){throw "Wrong size $path"}
            if($period -eq 0 -and $view -eq 'landing'){
                for($i=0;$i -lt 5;$i++){
                    Test-NorthContrast $b (840+55*$i) (161-14*$i) 55 59 'stop name'
                }
                Test-NorthContrast $b 60 300 210 48 'ice room'
            }
            if($view -eq 'grocer'){
                Test-NorthContrast $b 280 220 440 133 'shelves'
            }
            $sum=0.0
            $sum2=0.0
            for($y=8;$y -lt 720;$y+=16){
                for($x=8;$x -lt 1280;$x+=16){
                    $c=$b.GetPixel($x,$y)
                    $v=($c.R+2*$c.G+$c.B)*.25
                    $sum+=$v
                    $sum2+=$v*$v
                }
            }
            if(($sum2/3600)-[Math]::Pow($sum/3600,2) -lt 100){throw "Blank or obscured $path"}
        }finally{$b.Dispose()}
    }
}
$rows | Where-Object {$_ -match '^ICE_(EXIT_OK|ARRIVAL_OK|DETAIL_RANGE) '}
Write-Output "ICE_NORTH_OK $($seen.Count) frames. $log"
