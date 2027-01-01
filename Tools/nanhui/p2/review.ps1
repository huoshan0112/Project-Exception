param(
    [string]$Player,
    [string]$Checks = 'D:/NanhuiArt/12_JiangwanP2/Checks',
    [switch]$SingleRun
)
$ErrorActionPreference='Stop'
if (!$Player) { $Player = "$PSScriptRoot/../../../Game/Builds/Jiangwan/Jiangwan.exe" }
$Player = (Resolve-Path $Player).Path
$work = Split-Path $Player
$tags = @('release-routes','release-first','release-hot','release')
$options = @()
if ($SingleRun) {
    $tags = @('release-routes','release-first','release')
    $options = @('--single-run')
}
foreach ($tag in $tags) {
    $mode = switch ($tag) { 'release-routes' { 'routes' } 'release' { 'frames' } default { 'measure' } }
    $d = Join-Path $Checks $tag
    New-Item -ItemType Directory -Path $d -Force | Out-Null
    $style = if ($mode -eq 'measure') { 'Normal' } else { 'Hidden' }
    $opt = "-$mode -screen-width 1280 -screen-height 720 -screen-fullscreen 0 -out ""$d"" -logFile ""$d/player.log"""
    $p = Start-Process -FilePath $Player -WorkingDirectory $work -WindowStyle $style -ArgumentList $opt -PassThru
    $peak = 0
    $timer = [Diagnostics.Stopwatch]::StartNew()
    while (!$p.WaitForExit(500)) {
        if ($timer.Elapsed.TotalSeconds -gt 120) { throw "Timeout for $tag, player PID $($p.Id)" }
        $p.Refresh()
        $peak = [Math]::Max([long]$peak,[long]$p.PeakWorkingSet64)
    }
    if ($p.ExitCode) { throw "Check $d/player.log" }
    Set-Content -Path "$d/peak-bytes.txt" -Value $peak -Encoding ascii
    Write-Host "$tag peak working set $peak bytes"
}
python "$PSScriptRoot/review.py" $Checks @options | Tee-Object -Variable report
$report | Set-Content -LiteralPath "$Checks/summary.csv" -Encoding ascii
if ($LASTEXITCODE) { throw "Check $Checks/summary.csv" }
