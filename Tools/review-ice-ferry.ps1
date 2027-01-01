param([Parameter(Mandatory=$true)][string]$Folder,[switch]$Tea,[switch]$Studio,[switch]$Afternoon)
$ErrorActionPreference='Stop'
$player=(Resolve-Path -LiteralPath (Join-Path $Folder 'IceRoom.exe')).Path
$log=Join-Path $env:TEMP ('Ferry-'+[guid]::NewGuid().ToString('N')+'.log')
$started=[DateTime]::UtcNow
$flags='-screen-fullscreen 0 -screen-width 1280 -screen-height 720 -iceReview -iceFerry'
if($Studio -and $Tea){throw 'Choose one building route'}
$root=if($Studio){'studio'}elseif($Tea){'tea'}else{'ferry'}
if($Studio){$flags+=' -iceStudio'}
if($Tea){$flags+=' -iceTea'}
if($Afternoon){$flags+=' -iceAfternoon'}
$time=if($Afternoon){'990 270 270'}else{'480 480 480'}
$process=Start-Process -FilePath $player -ArgumentList ($flags+' -logFile "'+$log+'"') -WindowStyle Hidden -PassThru
if(!$process.WaitForExit(240000)){throw "Timed out, inspect PID $($process.Id) and $log"}
$rows=Get-Content -LiteralPath $log
$rows | Where-Object {$_ -match '^ICE_(HOMES |BENCH |NORTH_BAYS |REGULATOR |DOOR |LOFT |PRINTS |PROOFS |PRINTROOM |STUDIO_|FERRY_|PIER_|HOUSE |FIG |AVENUE |COURT |CLOCKS |PLATE |CAMERA |SQUARE_|STALL_|CANVAS_|COUNTER |TEA_|PAIR |PAVING |FOOTWAY |FREIGHT |QUAY |QUAY_WALK |QUAY_RANGE |QUAY_TIMELINE |CART )'}
if($process.ExitCode -ne 0 -or ($rows -match 'Exception|Missing |Blocked |[Mm]ismatch|ERROR: Shader|CollisionMeshData|Check IceDistance bounds') -or
   !($rows -match "^ICE_CLOCKS 0 $time$") -or
   !($rows -match ("^ICE_REGULATOR 0 "+($time -split ' ')[1]+' 3$')) -or
   @($rows -match '^ICE_HOMES [1-9][0-9]+$').Count -ne 1 -or
   @($rows -match '^ICE_NORTH_BAYS 18 [1-9][0-9]+ [1-9][0-9]+$').Count -ne 1 -or
   @($rows -match '^ICE_BENCH [1-9][0-9]+$').Count -ne 1 -or
   @($rows -match '^ICE_QUAY [1-9][0-9]+$').Count -ne 1 -or
   @($rows -match '^ICE_PAVING 2048 12 DXT1$').Count -ne 1 -or
   @($rows -match '^ICE_FOOTWAY 4096 1024 13 DXT1$').Count -ne 1 -or
   @($rows -match '^ICE_FREIGHT [1-9][0-9]+$').Count -ne 1 -or
   @($rows -match '^ICE_LOFT [1-9][0-9]+$').Count -ne 1 -or
   @($rows -match '^ICE_PRINTROOM 17 [0-9]+ ').Count -ne 1 -or
   @($rows -match '^ICE_PRINTS 8 [0-9]+ ').Count -ne 1 -or
   @($rows -match '^ICE_COURT [1-9][0-9]+$').Count -ne 1 -or
   @($rows -match '^ICE_AVENUE [1-9][0-9]+ [1-9][0-9]+$').Count -ne 1 -or
   @($rows -match '^ICE_FIG [1-9][0-9]+$').Count -ne 1 -or
   @($rows -match '^ICE_HOUSE [1-9][0-9]+$').Count -ne 1 -or
   @($rows -match '^ICE_FERRY_MESH [1-9][0-9]+ [1-9][0-9]+$').Count -ne 1 -or
   @($rows -match '^ICE_STUDIO_MESH [1-9][0-9]+ [1-9][0-9]+$').Count -ne 1 -or
   @($rows -match '^ICE_TEA_MESH [1-9][0-9]+ [1-9][0-9]+$').Count -ne 1){
    throw "Check the scene and mesh imports in $log"
}
if($Studio){
    if(!($rows -match '^ICE_PAIR studio 84$') -or
       @($rows -match '^ICE_DOOR (inside|outside) ').Count -ne 2 -or
       @($rows -match '^ICE_STUDIO_PATH [01] 19 ').Count -ne 2 -or
       !($rows -match '^ICE_STUDIO_TIMELINE 40 3813 ') -or
       @($rows -match '^ICE_PLATE (station|house|soffit|west|repair|upstairs) [1-9][0-9]+ [1-9][0-9]*$').Count -ne 6 -or
       !($rows -match '^ICE_STUDIO_OK 37$')){
        throw "Check the portrait studio in $log"
    }
    $views='station','station-clay','house','house-clay','soffit','soffit-clay','west','west-clay','roots','kerb','street-west','street-east',
           'stop-return','repair','repair-clay','bench','tray','upstairs','upstairs-clay','return-dial','bakery','oven',
           'front','row','shop','window','lobby','album','inside','bellows','roof','lens','set','store','reverse','strip','file'
}elseif($Tea){
    if(!($rows -match '^ICE_PAIR tea 88$') -or
       !($rows -match '^ICE_TEA_GLASS turn ') -or !($rows -match '^ICE_TEA_GLASS aisle ') -or
       @($rows -match '^ICE_DOOR (room|tower) ').Count -ne 2 -or
       @($rows -match '^ICE_TEA_PATH [01] 37 ').Count -ne 2 -or
       !($rows -match '^ICE_TEA_PATH 2 13 ') -or !($rows -match '^ICE_PROOFS 3$') -or
       !($rows -match '^ICE_TEA_SUPPORT [1-9][0-9]{3,} 63$') -or
       !($rows -match '^ICE_TEA_TIMELINE 79 9953 ') -or
       !($rows -match '^ICE_PAIR westLane 30[01]$') -or
       !($rows -match '^ICE_PAIR backLane 29[01]$') -or
       !($rows -match '^ICE_TEA_OK 20$')){
        throw "Check the tea rooms and public lane in $log"
    }
    $views='arch','counter','well','light','table','up','stair','turn','gallery','down','office','room','tower','window','lane','return','back','flue','proofs','post'
}else{
    if(!($rows -match '^ICE_PAIR upper 105$') -or
       !($rows -match '^ICE_PAIR canopy 214$') -or
       @($rows -match '^ICE_PLATE (terrace|crown|square|fork|loft) [1-9][0-9]+ [1-9][0-9]*$').Count -ne 5 -or
       !($rows -match '^ICE_PAIR lower 109$') -or
       !($rows -match '^ICE_PAIR flight 114$') -or
       !($rows -match '^ICE_PAIR square 96$') -or
       !($rows -match '^ICE_CART 817$') -or
       !($rows -match '^ICE_CART west [1-9][0-9]{2}$') -or
       @($rows -match '^ICE_FERRY_PATH [01] [0-9]+ [0-9]+ ').Count -ne 2 -or
       @($rows -match '^ICE_FERRY_SIGHT [01] (gallery|chairs) True$').Count -ne 4 -or
       !($rows -match '^ICE_FERRY_SUPPORT [1-9][0-9]{4,} 63$') -or
       !($rows -match '^ICE_FERRY_TIMELINE 102 12953 ') -or
       !($rows -match '^ICE_QUAY_RANGE 7 18 23 45$') -or
       !($rows -match '^ICE_QUAY_TIMELINE 45 5673 ') -or
       !($rows -match '^ICE_SQUARE_PATH 85$') -or
       @($rows -match '^ICE_PIER_COMPARE approach[0-3] [1-9][0-9]+ [01] 0 0 [1-9][0-9]{3,}$').Count -ne 4 -or
       !($rows -match '^ICE_PIER_COMPARE verandah 0 [01] 0 0 [1-9][0-9]{3,}$') -or
       !($rows -match '^ICE_STALL_WALK 3 8$') -or
       !($rows -match '^ICE_COUNTER [1-9][0-9]+$') -or
       !($rows -match '^ICE_QUAY_WALK 11 2$') -or !($rows -match '^ICE_PAIR quay 40[45]$') -or
       !($rows -match '^ICE_PAIR freight 28[01]$') -or
       !($rows -match '^ICE_CANVAS_TIMELINE 24 4418 ') -or
       !($rows -match '^ICE_CANVAS_WALK 5 5$') -or
       !($rows -match '^ICE_FERRY_OK 42 [1-9][0-9]+$')){
        throw "Check the high and low entrances in $log"
    }
    $views='approach','fork','terrace','crown','threshold','gallery','estuary','vault','bow',
           'flight','hall','chairs','ticket','wharf','bank','landing','market','clock','street','square','verandah',
           'clerk','packing','delivery','depot','loft','eyelet','balcony','loft-clay','fork-clay','bend','homes','returns','breakfast','fruit','watch','service','terrace-clay','crown-clay','square-clay','soil','stone'
}
Add-Type -AssemblyName System.Drawing
$seen=@{}
foreach($view in $views){
    $path=Join-Path $Folder "$root-$view.png"
    if((Get-Item -LiteralPath $path).LastWriteTimeUtc -lt $started){throw "Stale capture $path"}
    $sha=(Get-FileHash -LiteralPath $path).Hash
    if($seen.ContainsKey($sha)){throw "Duplicate capture $path"}
    $seen[$sha]=$path
    $b=[Drawing.Bitmap]::new($path)
    try {
        if($b.Width -ne 1280 -or $b.Height -ne 720){throw "Wrong size $path"}
        $min=255
        $max=0
        $pink=0
        for($y=5;$y -lt 720;$y+=11){
            for($x=5;$x -lt 1280;$x+=11){
                $p=$b.GetPixel($x,$y)
                $luma=($p.R*3+$p.G*6+$p.B)/10
                $min=[Math]::Min([double]$min,$luma)
                $max=[Math]::Max([double]$max,$luma)
                if($p.R -gt 215 -and $p.G -lt 55 -and $p.B -gt 215){$pink++}
            }
        }
        if($max-$min -lt 50 -or $pink -gt 8){throw "Check colour and contrast $path"}
    }finally{$b.Dispose()}
}
Write-Output "ICE_$($root.ToUpperInvariant())_VIEWS_OK $($seen.Count) frames. $log"
