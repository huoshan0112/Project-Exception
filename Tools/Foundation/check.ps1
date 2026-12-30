param([switch]$Baseline)
$Repo=(Resolve-Path "$PSScriptRoot/../..").Path
$ErrorActionPreference='Stop'
$c="$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$d=New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
$src="$Repo\Game\Assets"
$old=$env:EXCEPTION_VOICES
try {
$env:EXCEPTION_VOICES="$src\Resources\Voices"
& $c /nologo /warnaserror /codepage:65001 /target:library "/out:$d\Sim.dll" "$src\Simulation\*.cs"
if($LASTEXITCODE){throw "sim"}
& $c /nologo /warnaserror /codepage:65001 /target:library "/reference:$d\Sim.dll" "/out:$d\View.dll" "$src\BridgeView\*.cs"
if($LASTEXITCODE){throw "view"}
& $c /nologo /warnaserror /codepage:65001 "/out:$d\Probe.exe" "$src\Simulation\*.cs" "$PSScriptRoot\Probe.cs"
if($LASTEXITCODE){throw "probe"}
$options=@('120','frozen')
if($Baseline){$options+='old'}
$actual=@(& "$d\Probe.exe" @options | ConvertFrom-Csv)
if($LASTEXITCODE){throw "Invariant failure"}
$expected=Import-Csv "$PSScriptRoot/runs.csv"
if($actual.Count -ne 1720 -or $expected.Count -ne 1720){throw "Missing samples"}
$fields=$expected[0].psobject.Properties.Name | Where-Object {$_ -ne 'ms' -and ($Baseline -or $_ -ne 'bad')}
for($i=0;$i -lt $actual.Count;$i++){
    $a=$actual[$i]; $b=$expected[$i]
    foreach($key in $fields){
        if($a.$key -cne $b.$key){throw "First difference $($b.mode) R$($b.round) $key expected $($b.$key) got $($a.$key)"}
    }
}
Write-Output 'PASS frozen 41 configurations, 1720 rounds, 12040 days'
if (!$Baseline) {
    $current=@(& "$d\Probe.exe" 120 r4 | ConvertFrom-Csv)
    if ($LASTEXITCODE -or $current.Count -ne $actual.Count) { throw "R4 invariant failure" }
    $different=0
    for($i=0;$i -lt $actual.Count;$i++) {
        $row=$current[$i]
        if ($row.mode -cne $actual[$i].mode -or $row.round -ne $actual[$i].round -or [int]$row.bad -ne 0) { throw "R4 sample $i" }
        if ($row.hash -cne $actual[$i].hash) {
            if ([int]$row.round -eq 1) { throw "R4 unexpected first life divergence" }
            $different++
        }
    }
    if (!$different) { throw "R4 had no effect" }
    Write-Output "PASS R4 41 configurations, 1720 rounds, 12040 days, $different changed traces"
    $growth=@(& "$d\Probe.exe" 120 | ConvertFrom-Csv)
    if ($LASTEXITCODE -or $growth.Count -ne $current.Count) { throw "growth invariant failure" }
    $changed=0
    for($i=0;$i -lt $growth.Count;$i++) {
        $row=$growth[$i]
        if ($row.mode -cne $current[$i].mode -or $row.round -ne $current[$i].round -or [int]$row.bad -ne 0) { throw "growth sample $i" }
        if ($row.hash -cne $current[$i].hash) { $changed++ }
    }
    if (!$changed) { throw "no R4.5 changes" }
    Write-Output "PASS R4.5 41 configurations, 1720 rounds, 12040 days, $changed changed traces"
}
} finally {$env:EXCEPTION_VOICES=$old
foreach($f in 'Sim.dll','View.dll','Probe.exe'){ $p=Join-Path $d $f; if(Test-Path -LiteralPath $p){Remove-Item -LiteralPath $p} }
if(!(Get-ChildItem -LiteralPath $d)){Remove-Item -LiteralPath $d.FullName}
}
