param([string]$Root="D:/NanhuiArt",[string]$Game="$PSScriptRoot/../../Game",
      [string]$Unity="D:/Unity/Hub/Editor/2022.3.62f3/Editor/Unity.exe")
$ErrorActionPreference="Stop"
$lab=Join-Path $Root "09_Preview/P0-Import"
if ((Test-Path $lab) -and !(Test-Path "$lab/.nanhui")) {throw "Not a Nanhui lab"}
foreach ($dir in "Assets/Editor","Assets/P0","Packages","ProjectSettings") {
    New-Item -ItemType Directory -Path "$lab/$dir" -Force | Out-Null
}
New-Item -ItemType File -Path "$lab/.nanhui" -Force | Out-Null
Copy-Item -LiteralPath "$PSScriptRoot/NanhuiImport.cs" -Destination "$lab/Assets/Editor"
foreach ($f in "Packages/manifest.json","Packages/packages-lock.json","ProjectSettings/ProjectVersion.txt"){
    Copy-Item -LiteralPath "$Game/$f" -Destination "$lab/$f"
}
foreach ($model in "Service_LOD0","Service_LOD1","CounterProps","CounterLite","Pavement") {
    Copy-Item -LiteralPath "$Root/08_GameReady/$model.fbx" -Destination "$lab/Assets/P0"
}
$scans=(Get-Content "$Root/08_GameReady/Service.json" -Encoding UTF8 -Raw | ConvertFrom-Json).scans
$base="$Root/02_AssetLibrary/PolyHaven"
foreach ($tex in $scans.PSObject.Properties.Value){
    Get-ChildItem -LiteralPath "$base/$tex" -Filter "*.jpg" | Copy-Item -Destination "$lab/Assets/P0"
}
foreach ($key in "wooden_crate_01","caged_hanging_light"){
    Get-ChildItem -LiteralPath "$base/$key/textures" -Filter "*.jpg" | Copy-Item -Destination "$lab/Assets/P0"
}
$log="$lab/check.log"
$p=Start-Process -FilePath $Unity -WindowStyle Hidden -PassThru -Wait -ArgumentList "-batchmode -nographics -quit -projectPath `"$lab`" -executeMethod NanhuiImport.Check -logFile `"$log`""
if ($p.ExitCode -ne 0 -or !(Select-String -Path $log -Pattern "NANHUI_IMPORT_OK" -Quiet)) {throw "Inspect $log"}
Get-Content "$lab/import.csv"
