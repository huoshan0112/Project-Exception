# Original print artwork for the window seats. Rebuild on Windows, no font files shipped.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$sheet=[Drawing.Bitmap]::new(1536,1024)
$g=[Drawing.Graphics]::FromImage($sheet)
$g.SmoothingMode='AntiAlias'
$g.TextRenderingHint='AntiAliasGridFit'
$paper='#ede5cf';$ink='#272d2a';$teal='#16544f';$red='#aa3425';$sand='#d0ad76'
function Fill-Ink($hex){[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($hex))}
function Draw-Bar($x,$y,$w,$h,$c=$ink){
    $b=Fill-Ink $c
    $g.FillRectangle($b,[float]$x,[float]$y,[float]$w,[float]$h)
    $b.Dispose()
}
function Draw-Type($s,$x,$y,$px,$c=$ink,$face='SimSun',$style='Regular'){
    $b=Fill-Ink $c
    $f=[Drawing.Font]::new($face,[float]$px,[Drawing.FontStyle]$style,[Drawing.GraphicsUnit]::Pixel)
    $g.DrawString($s,$f,$b,[float]$x,[float]$y)
    $f.Dispose();$b.Dispose()
}
Draw-Bar 0 0 1536 1024 $paper
Draw-Bar 22 25 724 6 $red
Draw-Type '南洄晚报' 14 35 98 $red 'KaiTi' 'Bold'
Draw-Type 'NANHUI   EVENING   NEWS' 34 140 21 $ink 'Georgia' 'Bold'
Draw-Type '七月十七日' 510 59 35 $ink 'SimHei'
Draw-Type '城 市 版    第 ０７ 版' 496 111 21
Draw-Bar 22 179 724 5
Draw-Bar 22 189 724 2
Draw-Type '江湾渡口今夏增开夜航' 18 204 65 $ink 'SimHei' 'Bold'
Draw-Type '两岸末班船延至十点   市民可在北站接驳公交' 35 292 28 $teal
# Two-colour block print of the landing, ferry, hills and evening skyline
Draw-Bar 27 352 449 271 '#9eb1a4'
$disc=Fill-Ink '#f1d599'
$g.FillEllipse($disc,289,366,115,115)
$disc.Dispose()
$r=[Random]::new(17)
for($i=0;$i -lt 43;$i++){
    $h=$r.Next(15,90);$x=27+$i*10
    Draw-Bar $x (506-$h) 13 $h '#547672'
}
Draw-Bar 27 497 449 126 $teal
for($i=0;$i -lt 145;$i++){Draw-Bar ($r.Next(28,425)) ($r.Next(506,617)) ($r.Next(3,43)) 2 '#a6b9a6'}
Draw-Bar 96 475 7 79 $paper
Draw-Bar 83 478 222 9 $ink
Draw-Bar 121 490 149 54 $paper
Draw-Bar 101 506 210 39 $paper
Draw-Bar 79 541 266 18 $ink
Draw-Bar 84 556 253 6 $red
for($i=0;$i -lt 11;$i++){Draw-Bar (110+$i*18) 510 13 20 $teal}
Draw-Type '图为试航中的江湾客轮' 28 631 18
Draw-Type '街坊来信' 502 352 42 $red 'SimHei'
function Draw-Column($t,$x,$y,$columns,$lines){
    for($i=0;$i -lt $lines;$i++){
        $n=$i*$columns
        if($n -lt $t.Length){Draw-Type $t.Substring($n,[math]::Min($columns,$t.Length-$n)) $x ($y+23*$i) 19}
    }
}
Draw-Column '每到夏天，母亲就带我去江边乘凉。那时我们还住在北岸，坐一次船就像出了远门。如今母亲走不远了，我想陪她再坐一次，听听码头的汽笛声。听说旧木椅修好了，等天气凉快一点，我们约在树下见。' 496 420 12 11
Draw-Bar 26 679 719 3
Draw-Type '北站移至骑楼下' 22 698 30 $ink 'SimHei'
Draw-Type '修伞铺又开门了' 267 698 30 $ink 'SimHei'
Draw-Type '旧相片征集' 519 698 30 $ink 'SimHei'
Draw-Column '经过江湾北站的乘客请留意新站牌。七路车往渡口方向停靠冰室对面，早班时间不变。路口有志愿者为街坊指路。遇到阵雨可在廊下候车，切勿在车道停留。' 25 755 11 10
Draw-Column '巷子尽头的铁闸一早就开了。师傅换了几根伞骨，说这把伞还能再撑过几个雨季。路过的孩子伸出手去，接住了伞沿落下的最后一滴水。' 267 755 11 10
Draw-Column '江湾照相馆向市民征集老街照片。店主说，背面写有日期和地名的最好。底片也可以送来，冲洗后会一并交还。月底选出一批在店门前展出。' 514 755 11 10
Draw-Bar 25 995 719 4
# Tear-off calendar. No weekdays or year inferred.
Draw-Bar 784 0 412 520 '#f7efda'
Draw-Bar 784 0 412 93 $red
Draw-Type '南 洄  茶 庄' 810 15 49 $paper 'SimHei'
Draw-Type '七  月     JULY' 846 113 37 $teal 'SimHei'
Draw-Type '17' 826 135 251 $red 'Georgia' 'Bold'
Draw-Bar 822 419 336 3 $teal
Draw-Type '江 湾 路 北 站 旁' 845 443 32 $teal
# Paired ferry ticket and takeaway sleeve
Draw-Bar 792 540 416 170 '#9bbdb3'
Draw-Bar 802 550 396 150 $teal
Draw-Bar 806 554 388 142 '#afcec2'
Draw-Type '南洄轮渡    单程' 808 560 28 $teal 'SimHei'
Draw-Type '江湾  →  南岸' 808 596 39 $ink 'SimHei'
Draw-Type 'NO.  051873     ￥2.00' 812 649 25 $red 'Georgia'
for($i=0;$i -lt 10;$i++){Draw-Bar 1104 (554+$i*15) 2 9}
Draw-Type '副' 1125 578 39
Draw-Type '券' 1125 621 39
Draw-Bar 790 730 420 285 $sand
Draw-Bar 802 742 396 259 $red
Draw-Bar 808 748 384 247 $sand
Draw-Type '岭南冰室' 827 782 79 $red 'KaiTi' 'Bold'
Draw-Type '每日鲜焗    趁 热 食' 849 914 31 $red 'SimHei'
$g.Dispose()
$sheet.Save((Join-Path $PSScriptRoot '../Game/Assets/Resources/IcePrints.png'),[Drawing.Imaging.ImageFormat]::Png)
$sheet.Dispose()
