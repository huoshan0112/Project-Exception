param(
    [ValidateSet("Build","Review","Play")][string]$Task="Play",
    [string]$Editor="D:\Unity\Hub\Editor\2022.3.62f3\Editor\Unity.exe",
    [ValidateRange(960,3840)][int]$Width=1280,
    [ValidateRange(540,2160)][int]$Height=720
)
$ErrorActionPreference="Stop"
$game=(Resolve-Path (Join-Path $PSScriptRoot "../Game")).Path
$player=Join-Path $game "Builds/Jiangwan/LastTrain.exe"
$log=Join-Path $env:TEMP ("Jiangwan-"+$Task+"-"+[guid]::NewGuid()+".log")
if($Task -eq "Build"){
    $process=Start-Process -PassThru -WindowStyle Hidden -FilePath $Editor -ArgumentList ('-batchmode -quit -projectPath "'+$game+'" -executeMethod JiangwanBuild.Build -logFile "'+$log+'"')
    $limit=1200000
    $expected="JIANGWAN_BUILT"
}else{
    if(!(Test-Path $player)){throw "Run ./Tools/jiangwan.ps1 Build first."}
    $argsLine="-screen-fullscreen 0 -screen-width $Width -screen-height $Height"
    if($Task -eq "Play"){
        Start-Process -FilePath $player -ArgumentList $argsLine
        return
    }
    # A visible graphics surface is required for end-of-frame readback.
    $process=Start-Process -PassThru -FilePath $player -ArgumentList ($argsLine+' -stationReview -logFile "'+$log+'"')
    $limit=180000
    $expected="JIANGWAN_OK"
}
Write-Output $log
if(!$process.WaitForExit($limit)){throw "Timed out. Inspect process $($process.Id) and $log"}
$lines=Get-Content -LiteralPath $log
$lines | Select-String 'JIANGWAN_'
if($process.ExitCode -ne 0 -or !($lines -match $expected) -or
   ($lines -match '^FAILED |Exception:|error CS[0-9]|Shader error|ReadPixels was called|Scripts have compiler errors')){
    throw "Verification failed. See $log"
}
