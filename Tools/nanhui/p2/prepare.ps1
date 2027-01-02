param(
    [string]$Root = 'D:/NanhuiArt',
    [string]$Unity = 'D:/Unity/Hub/Editor/2022.3.62f3/Editor/Unity.exe',
    [string]$Blender = '',
    [ValidateRange(0,128)][int]$Samples = 32,
    [switch]$FetchSky,
    [switch]$FetchProps,
    [switch]$Clay,
    [switch]$Build
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$root = (Resolve-Path $Root).Path
if (!$Blender) { $Blender = Join-Path $root '11_Tools/Blender-4.5.9/blender.exe' }
$work = Join-Path $root '12_JiangwanP2'
$data = Join-Path $work 'Data'
$sky = Join-Path $root '00_Reference/kloofendal_38d_partly_cloudy_puresky.hdr'
$sha = 'A24BDE75B46707FB51770626FAD7DBD6986EB80754E4B05BC76739D4F3122CD7'
$oldPath = $env:PYTHONPATH
$oldWrite = $env:PYTHONDONTWRITEBYTECODE
try {
    $env:PYTHONPATH = (Join-Path $root '11_Tools/py') + ';' + $oldPath
    $env:PYTHONDONTWRITEBYTECODE = '1'
    New-Item -ItemType Directory -Force -Path $data,(Split-Path $sky) | Out-Null
    if (!(Test-Path -LiteralPath $sky) -and $FetchSky) {
        $uri = 'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/kloofendal_38d_partly_cloudy_puresky_2k.hdr'
        Invoke-WebRequest -UseBasicParsing -Uri $uri -OutFile "$sky.part"
        if ((Get-FileHash "$sky.part").Hash -ne $sha) { throw 'Sky download differs from reviewed file' }
        Move-Item -LiteralPath "$sky.part" -Destination $sky
    }
    if (!(Test-Path -LiteralPath $sky)) { throw 'Missing P2 sky. Use -FetchSky for the reviewed Poly Haven 2K HDR.' }
    if ((Get-FileHash $sky).Hash -ne $sha) { throw 'Unexpected sky file' }
    python "$PSScriptRoot/../library.py" --root $root
    if ($LASTEXITCODE) { throw 'Check the P0 scans first' }
    $fetchArgs=@()
    if ($FetchProps) { $fetchArgs+='--fetch' }
    python "$PSScriptRoot/collection.py" --root $root @fetchArgs
    if ($LASTEXITCODE) { throw 'Check P2 counter assets or use -FetchProps' }
    python "$PSScriptRoot/landing_assets.py" --root $root @fetchArgs
    if ($LASTEXITCODE) { throw 'Check P2 landing scans or use -FetchProps' }
    python "$PSScriptRoot/street_assets.py" --root $root @fetchArgs
    if ($LASTEXITCODE) { throw 'Check P2 street fixtures or use -FetchProps' }
    if (!(Test-Path -LiteralPath "$root/08_GameReady/CounterLite.fbx")) { throw 'Generate the P0 bay first' }
    $argsWorkshop = "--background --factory-startup --python-exit-code 1 --python ""$PSScriptRoot/workshop.py"" -- ""$root"""
    $p = Start-Process -FilePath $Blender -ArgumentList $argsWorkshop -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$work/tree.log" -RedirectStandardError "$work/tree.err"
    if ($p.ExitCode) { throw "Workshop failed, inspect $work/tree.log" }
    python "$PSScriptRoot/coatings.py" $root $data
    if ($LASTEXITCODE) { throw 'Packing failed' }
    $opts = @('--samples', $Samples)
    if ($Clay) { $opts += '--clay' }
    python "$PSScriptRoot/district.py" $data @opts
    if ($LASTEXITCODE) { throw 'District failed' }
    $manifest = 'measure.txt','frames.txt','routes.txt'
    foreach ($item in $manifest) { Copy-Item -LiteralPath "$PSScriptRoot/$item" -Destination $data }
    if ($Build) {
        $argsBuild = "-batchmode -quit -projectPath ""$repo/Game"" -executeMethod JiangwanLandingBuild.Build -logFile ""$work/build.log"""
        $player = Start-Process -FilePath $Unity -ArgumentList $argsBuild -WindowStyle Hidden -Wait -PassThru
        # A shader error can still leave the previous player on disk with
        # a zero Unity process code. Never pair it with a new lighting atlas.
        if ($player.ExitCode -or
            (Select-String -LiteralPath "$work/build.log" -Pattern 'Shader error in|error CS[0-9]' -Quiet) -or
            !(Select-String -LiteralPath "$work/build.log" -Pattern 'Build Finished, Result: Success' -SimpleMatch -Quiet)) {
            throw "Build failed, inspect $work/build.log"
        }
        $dest = "$repo/Game/Builds/Jiangwan/Landing"
        New-Item -ItemType Directory -Force -Path $dest | Out-Null
        foreach ($item in ($manifest + @('ambient.bin','river.bin','coatings.bin','daylight.bin','landing.bin'))) {
            Copy-Item -LiteralPath "$data/$item" -Destination $dest
        }
        Write-Output "$repo/Game/Builds/Jiangwan/Jiangwan.exe"
    }
} finally {
    $env:PYTHONPATH=$oldPath
    $env:PYTHONDONTWRITEBYTECODE=$oldWrite
}
