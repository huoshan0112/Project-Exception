param([Parameter(Mandatory=$true)][string]$Folder)
$ErrorActionPreference='Stop'
$player=(Resolve-Path -LiteralPath (Join-Path $Folder 'IceRoom.exe')).Path
$log=Join-Path $env:TEMP ('Ferry-'+[guid]::NewGuid().ToString('N')+'.log')
$started=[DateTime]::UtcNow
$flags='-screen-fullscreen 0 -screen-width 1280 -screen-height 720 -iceReview -iceFerry'
$process=Start-Process -FilePath $player -ArgumentList ($flags+' -logFile "'+$log+'"') -WindowStyle Hidden -PassThru
if(!$process.WaitForExit(240000)){throw "Timed out, inspect PID $($process.Id) and $log"}
$rows=Get-Content -LiteralPath $log
$rows | Where-Object {$_ -match '^ICE_FERRY_'}
if($process.ExitCode -ne 0 -or ($rows -match 'Exception|Missing |Blocked |[Mm]ismatch|ERROR: Shader|CollisionMeshData') -or
   @($rows -match '^ICE_FERRY_MESH [1-9][0-9]+ [1-9][0-9]+ ').Count -ne 1 -or
   @($rows -match '^ICE_FERRY_PATH [01] [0-9]+ [0-9]+ ').Count -ne 2 -or
   @($rows -match '^ICE_FERRY_SIGHT [01] (gallery|chairs) True$').Count -ne 4 -or
   !($rows -match '^ICE_FERRY_SUPPORT [1-9][0-9]{4,} 63$') -or
   !($rows -match '^ICE_FERRY_TIMELINE 102 12953 ') -or
   !($rows -match '^ICE_FERRY_OK 18 [1-9][0-9]+$')){
    throw "Check the high and low entrances in $log"
}
Add-Type -AssemblyName System.Drawing
$seen=@{}
foreach($view in 'approach','fork','terrace','crown','threshold','gallery','estuary','vault','bow',
                  'flight','hall','chairs','ticket','wharf','bank','landing','market','clock'){
    $path=Join-Path $Folder "ferry-$view.png"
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
Write-Output "ICE_FERRY_VIEWS_OK $($seen.Count) frames. $log"
