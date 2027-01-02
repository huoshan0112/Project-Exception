# 江湾旧城 P2G · 从轮渡外阶穿入玻璃连桥

2027-01-02，CITY-25。依据 [05B](../ice-review/jiangwan-p1/jiangwan-05b-interlock.png)，在 [P2F1](jiangwan-p2f1.md) 的轮渡平台上调整连桥。**仍在 P2，未开放轮渡候船大厅。** 图片来自独立程序 1280 × 720 的玩家相机。未更换出生点、视野、速度或楼梯高度。

## 从街下往上看

![上轮主阶前](../ice-review/p2f1-first.png)
![同一机位，右上方的转角](../ice-review/p2g-first.png)
![沿现有街面望向连桥和外廊](../ice-review/p2g-turnStreet.png)

上一版从街边看，右上角的玻璃桥与住宅阳台挤在一起。现在从轮渡平台折出一段面向街口的弧窗。下方仍有骑楼和外廊，中间门洞后保留一小段水面。没有另外搭楼，新增部分沿原有轮渡楼板布置。

## 从楼梯上来，再回望街道

![首轮平台过亮，三角形图案也容易误导方向](../ice-review/p2g-floor.png)
![同一位置返工后，石材接缝与江湾渡口牌面](../ice-review/p2g-turnStair.png)

首轮脚下接近白色，进桥又接近黑色。保留楼下浅色檐底，平台改用带接缝的暖灰铺地，桥内用略冷的灰石。沿楼梯上来，从“江湾渡口”牌左侧进，木凳旁能回望榕树。绕过花槽进入原有直廊，再从江面一侧回到平台。也能沿原路线直接上桥。长凳暂不可坐。

![花槽右侧连接原直廊](../ice-review/p2g-turnIn.png)
![从弧窗向老树和街上看](../ice-review/p2g-turnView.png)
![回头能看见楼梯和平台](../ice-review/p2g-turnBack.png)

## 走测与复核

- 先把新增路线装入上一版的独立副本。正向停在纵坐标 8.22 米处，反向停在 8.81 米处。旧的玻璃、横档和扶手挡住新路线。修订后 24 条路线通过，共 19,039 步，零报错，含外阶进桥、反向回程、原来直廊和三条街道路线。
- `check_turn.py` 检查入口、原玻璃线与桥上直道。每段取中心和左右 25.6 厘米三个位置，各测五种高度。旧版碰到原窗档，最终包 45 条检查线都通过。另查座面、花槽与屋顶确实存在。同期复查裁缝铺入口、绕台、桌沿、布卷、报亭、檐下净空和天光方向。
- 87 个实机位置全部采集，核对文件名、数量与尺寸。人工对照主阶、街面仰视、外阶、进桥、窗内和反向出口。渲染三角面从 657,754 到 661,536，增加 3,782，约 0.57%。碰撞三角面从 4,388 到 4,556。渲染分组保持 58 个。天空采样 32 次，日照贴图共 11,887 个区域。沿用原有扫描材质与笔画，不增加贴图数量。
- 本轮未重复完整性能验收。上版沿江 73.548 毫秒的单次长帧仍需要在架构验收时复核，详见 [P2F1 记录](jiangwan-p2f1.md)。分组数和面数不能证明帧率达标。
- 新版五机位的慢转检查在录制时失焦，程序拒绝了这次采集。新增窗框和扶手的运动稳定性待复核。没有引用上一版跳点数作新版结论。


## 与 05B 的差距

高处入口和原来被截断的路线已接通。从主阶看过去，住家仍会遮住玻璃桥的一部分。门洞后江面偏窄，榕树根部和挡墙缺少接触细节。楼上回看时能直接看见重复的住家窗格、成排的远楼和简化的树冠。下一步优先处理人在街下和桥上都会看到的树根、旧墙与沿街住宅，继续控制重复窗型和空白墙面。暂不向远处扩建。

## 复现路线

从 P0 环境按 [P2F 的准备步骤](jiangwan-p2f.md) 以 32 次采样构建，使用单独的检查目录。以下命令对实包检查。回归时可以把新版的 routes.txt 和 frames.txt 放进旧包的副本，用同样路线复现玻璃墙阻挡。独立运行时从榕树埕向轮渡一侧转，走外阶上平台，从弧窗与站牌之间穿入。

```powershell
$env:PYTHONPATH = 'D:/NanhuiArt/11_Tools/py'
$game = 'Game/Builds/Jiangwan'
$root = 'D:/NanhuiArt/12_JiangwanP2/Checks'
python Tools/nanhui/p2/check_turn.py "$game/Landing"
python Tools/nanhui/p2/check_alterations.py "$game/Landing"
python Tools/nanhui/p2/check_quay.py "$game/Landing"
foreach ($test in @('routes','frames')) {
    $dir = "$root/turn-$test"
    New-Item -ItemType Directory -Path $dir
    $params = "-$test -screen-width 1280 -screen-height 720 -screen-fullscreen 0 -out $dir -logFile $dir/player.log"
    $p = Start-Process "$game/Jiangwan.exe" -WindowStyle Hidden -ArgumentList $params -PassThru -Wait
    if ($p.ExitCode) { throw "Check $dir/player.log" }
}
```
