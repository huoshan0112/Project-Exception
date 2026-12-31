param([Parameter(Mandatory=$true)][string]$Folder)
$ErrorActionPreference='Stop'
$player=(Resolve-Path -LiteralPath (Join-Path $Folder 'IceRoom.exe')).Path
$log=Join-Path $env:TEMP ('Quarter-'+[guid]::NewGuid().ToString('N')+'.log')
$started=[DateTime]::UtcNow
$flags='-screen-fullscreen 0 -screen-width 1280 -screen-height 720 -iceReview -iceQuarter'
$process=Start-Process -FilePath $player -ArgumentList ($flags+' -logFile "'+$log+'"') -WindowStyle Hidden -PassThru
if(!$process.WaitForExit(240000)){throw "Timed out, inspect PID $($process.Id) and $log"}
$rows=Get-Content -LiteralPath $log
if($process.ExitCode -ne 0 -or !($rows -match '^ICE_QUARTER_OK 54 7054 2827 ') -or
    !($rows -match '^ICE_SUPPORTED [1-9][0-9]{3,} True True True True$') -or
    !($rows -match '^ICE_SIGHT 17 (15|16|17) True$') -or
    ($rows -match 'Exception:|Missing |Check IceDistance bounds|ERROR: Shader|Blocked |Incomplete |out of bounds')){
    throw "Check the lanes and river walk in $log"
}
Add-Type -AssemblyName System.Drawing
$seen=@{}
foreach($view in 'east','incline','yard','receiving','home','west','emerging','square',
                  'banyan','game','studio','lane','bend','turn','river','tower','back','reverse'){
    foreach($period in 0,3,1){
        $path=Join-Path $Folder "quarter-$view-$period.png"
        if((Get-Item -LiteralPath $path).LastWriteTimeUtc -lt $started){throw "Stale capture $path"}
        $sha=(Get-FileHash -LiteralPath $path).Hash
        if($seen.ContainsKey($sha)){throw "Duplicate capture $path"}
        $seen[$sha]=$path
        $b=[Drawing.Bitmap]::new($path)
        try{
            if($b.Width -ne 1280 -or $b.Height -ne 720){throw "Wrong size $path"}
            $min=255
            $max=0
            $vermilion=0
            $pale=0
            for($y=12;$y -lt 708;$y+=12){
                for($x=12;$x -lt 1268;$x+=12){
                    $c=$b.GetPixel($x,$y)
                    if($c.R -gt 249 -and $c.G -lt 5 -and $c.B -gt 249){throw "Shader failure $path"}
                    $min=[Math]::Min([int]$c.G,$min)
                    $max=[Math]::Max([int]$c.G,$max)
                    if($x -gt 300 -and $x -lt 932 -and $y -gt 160 -and $y -lt 529){
                        if($c.R -gt 80 -and $c.R -gt $c.G*1.45 -and $c.R -gt $c.B*1.35){$vermilion++}
                        if($c.R -gt 119 -and $c.G -gt 117){$pale++}
                    }
                }
            }
            if($max-$min -lt 47){throw "Obscured $path"}
            # Keep a stretched storefront from hiding the studio exhibition,
            # and the tower from vanishing when leaving the street.
            if($period -eq 0 -and $view -in 'banyan','studio','tower'){
                if($vermilion -lt 6 -or $pale -lt 28){throw "Lost studio prints or tower in $path ($vermilion, $pale)"}
            }
        }finally{$b.Dispose()}
    }
}
$rows | Where-Object {$_ -match '^ICE_(SIGHT|SUPPORTED|QUARTER_OK|DETAIL_RANGE) '}
Write-Output "ICE_QUARTER_VIEWS_OK $($seen.Count) frames. $log"
