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
$options=@('120')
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
Write-Output 'PASS 41 configurations, 1720 rounds, 12040 days'
} finally {$env:EXCEPTION_VOICES=$old
foreach($f in 'Sim.dll','View.dll','Probe.exe'){ $p=Join-Path $d $f; if(Test-Path -LiteralPath $p){Remove-Item -LiteralPath $p} }
if(!(Get-ChildItem -LiteralPath $d)){Remove-Item -LiteralPath $d.FullName}
}
