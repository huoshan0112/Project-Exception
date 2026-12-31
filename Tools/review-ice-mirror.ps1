param(
    [Parameter(Mandatory=$true)][string]$Folder,
    [string]$Python='python'
)
$ErrorActionPreference='Stop'
$Folder=(Resolve-Path -LiteralPath $Folder).Path
$player=Join-Path $Folder 'IceRoom.exe'
$root=Join-Path $Folder ('Mirror-'+[guid]::NewGuid().ToString('N'))
$phases=@()
foreach($label in 'raw','filtered'){
    $dest=Join-Path $root $label
    New-Item -ItemType Directory -Path $dest | Out-Null
    $log=Join-Path $dest 'capture.log'
    $flags='-screen-fullscreen 0 -screen-width 1280 -screen-height 720 -iceReview -iceEdges -iceMirror'
    if($label -eq 'raw'){$flags+=' -iceMirrorRaw'}
    $start=[DateTime]::UtcNow
    $game=Start-Process -WindowStyle Hidden -FilePath $player -ArgumentList ($flags+' -logFile "'+$log+'"') -PassThru
    if(!$game.WaitForExit(240000)){throw "Timeout. Inspect PID $($game.Id) and $log"}
    $rows=Get-Content -LiteralPath $log
    if($game.ExitCode -ne 0 -or !($rows -match '^ICE_COVERAGE 1 TemporalAntiAliasing') -or
       !($rows -match '^ICE_EDGES_OK 60$') -or ($rows -match 'Exception:|ERROR: Shader|TAA is disabled|Incomplete ')){
        throw "Invalid mirror capture. Inspect $log"
    }
    $face=if($label -eq 'raw'){'-3.71750'}else{'-3.72050'}
    if(!($rows -match ('^ICE_MIRROR_FACE .+ '+[regex]::Escape($face)+'$'))){throw "Unexpected mirror plane. Inspect $log"}
    $phase=@($rows -match '^ICE_MIRROR_PHASE ')
    if($phase.Count -ne 4){throw "Missing mirror positions in $log"}
    $phases+=($phase -join '|')
    foreach($view in 0,1){
        foreach($mode in 'travel','sweep'){
            foreach($frame in 0..14){
                $item=Get-Item -LiteralPath (Join-Path $Folder ("edge-$view-$mode-{0:D2}.png" -f $frame))
                if($item.LastWriteTimeUtc -lt $start -or !$item.Length){throw "Stale image $item"}
                Copy-Item -LiteralPath $item.FullName -Destination $dest
            }
        }
    }
}
if($phases[0] -ne $phases[1]){throw "Different camera positions or jitter phases"}
Write-Output $root
& $Python (Join-Path $PSScriptRoot 'ice_mirror.py') (Join-Path $root 'raw') (Join-Path $root 'filtered')
if($LASTEXITCODE -ne 0){throw 'Mirror comparison failed'}
