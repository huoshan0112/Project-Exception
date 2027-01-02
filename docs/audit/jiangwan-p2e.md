# 江湾旧城 P2E · 穿过下街，回望榕树埕

[05B 错层街巷](../ice-review/jiangwan-p1/jiangwan-05b-interlock.png) · [12 临江码头](../ice-review/jiangwan-p1/jiangwan-12-quay.png) · [P2D1](jiangwan-p2d.md) · [阶段条件](roadmap.md)

2027-01-01 至 02，CITY-23。**继续返工 P2，暂缓 P3。** 本文新图均取自修订包 P2E1，1280 × 720，眼高 1.62 米，垂直视野 68 度。保留原出生位置、速度和镜头。对照图来自 P2D1 独立程序在新增机位的采集。

## 从榕树埕去江边

![上街、黄凳与穿楼口、外廊同框](../ice-review/p2e-arrival.png)

沿用上坡、穿楼和外廊三条路。树池增加出土根、落叶与宽叶草本。Blender 重做近处树叶的弧线，藤蔓叶片沿中脉折叠。树冠下部仍硬，上街转角过暗，裁缝铺布料和窗后空间显得过于平整。

![P2D1 走出门洞时的封窗](../ice-review/p2e-old-outlet.png)
![P2E1 同一机位，侧窗和报亭之间露出渡船](../ice-review/p2e-outlet.png)

原来两面相似的封窗改为船具铺取货窗与三面营业的报亭。移除藏在墙后的旧店铺，消除穿墙盆栽。侧窗和临江正面橱窗共用一间铺面和货品。楼上侧窗放下竹帘。

![侧窗转向临江橱窗](../ice-review/p2e-house.png)
![江湾报和渡口图案，柜台后是店员位置](../ice-review/p2e-read.png)

第一版报亭的柜台铺满整间亭子。返工后柜内留出约 1.80 × 1.26 米的工作区和圆凳。十二种自制印版复用原有颜色贴图的空闲透明通道。文字只作报头与排版，未接入可阅读的剧情资料或任务。报亭、住宅和船具铺目前仅供观察，装订铺和原有公共通道可进入。

## 江面与回望

![P2D1 原浮桥视角](../ice-review/p2e-before.png)
![P2E1 渡船、水线、桥岸与楼群](../ice-review/p2e-wake.png)

首版新船体轮廓太直。按横截面重做收尖的船首、上扬舷缘、敞开甲板和驾驶舱。两艘船仍停泊。远楼体量和高度有变化，但树带仍成团，山体显平，近船舱窗欠缺内部层次。远岸只作景深。

![从浮桥辨认轮渡外阶、红砖楼、白砖铺与转角住家](../ice-review/p2e-bank.png)
![阳台在通往上街的长楼梯侧面收口](../ice-review/p2e-cantilever.png)

临江转角住宅沿用原占地。楼板挑出弧形转角，部分楼层封窗、晾晒，铁门旁布置信箱。第一轮近看阳台压顶在转角漏光，改成沿同一轮廓连续接合的内外边。码头增加护舷、系缆、岸墙潮痕和跳板连接件。住宅与轮渡大厅仍需后续室内设计。

## 资源和实机验收

D 盘 Blender 4.5.9、Unity 2022.3.62f3、原有天空和两批共 16 项 Poly Haven CC0 资源。63 个源文件均命中缓存。日照图 2048²，11,445 个区域，每米基础密度 8 像素，32 次天空采样。根据场景几何预计算岸线、渡船和远楼反射，叠加两组运动波纹。原始数据合计 4.25 MiB。没有增加反射相机。离开码头时倒影会有近似误差，动态人物和活动船只需要另行设计。

叶片按冰室、埕地与江边合批，176,166 个叶面三角形各保存一份，双面着色。相比 P2D1，渲染三角面从 687,197 降至 622,805，碰撞三角面从 4,268 降至 4,220。渲染分组从 52 增至 56。分组数与每帧实际绘制调用数需分开看。

**通行与空间**　P2E 和 P2E1 各完成 20 条路线、16,296 步，均为零错误。各核对 73 张机位图的输出和尺寸。抽查 P2E1 不透明网格，穿过报亭的视线约 40.52 米后碰到物体，船具铺侧窗约 4.29 米。以挑檐下三级踏面上方 5 毫米为起点，向上测得约 2.20、2.37、2.54 米。这些数值只代表所测位置。楼梯侧面 120 处抽查无空洞，六处骑楼拱券几何检查通过。

**帧时**　[P2E 阶段测量](jiangwan-p2e.csv)使用 Intel Arc 核显、Direct3D 11、1280 × 720 窗口，内部比例 1.25，时间抗锯齿，60 帧上限。一次前台采样覆盖 12 段、3,078 帧，均值 16.668 毫秒，P95 为 17.163，P99 为 17.649，最慢 19.414。360°、180°、90° 快转最慢分别为 17.547、17.404、18.104 毫秒。超过 33.33 毫秒的帧数为 0。GPU 均值 8.059 毫秒，比 P2D 的 7.552 多 0.507 毫秒。该进程峰值工作集 911.13 MiB。仅适用于此段独立试玩。P2E1 只修正表面相交，未重复整轮性能测试。

## 返工与闪烁

[首次慢转](jiangwan-p2e-pan.csv) · [修正后慢转](jiangwan-p2e1-pan.csv) · [首次帧差](jiangwan-p2e-glint.csv) · [修正后帧差](jiangwan-p2e1-glint.csv)

每处取 19 组三帧。按相机转动补偿后，统计中间帧亮度超出前后帧区间 32 以上的像素样本。每处约 1,743 万样本，保留水面波纹。这些计数用来定位可疑点，不等于玩家看见的闪烁次数。

|位置|P2D1|P2E|P2E1|
|---|---:|---:|---:|
|榕树埕|0|1|1|
|连桥|0|0|0|
|骑楼|19|31|33|
|浮桥回望|2|807|2|
|柜台|2|1|1|

浮桥回望出现退步。追查 807 个样本，其中 805 个落在报亭。木背板与檐底在同一平面重叠，背板顶从 2.760 米下收至 2.564 米。售票窗的告示字条也与金属竖框重叠，前缘从 13.241 米移至 13.295 米。新增检查对原包报错，对修订包通过。骑楼仍有远处金属细线需要处理。下一轮回到起点与穿楼口，优先检查树冠透光、窗内纵深和走动中的边缘稳定性。

## 复现

使用 P0 已配置的 D 盘资源和工具。下列单次帧时复查沿用原阈值，默认架构验收仍需两轮。既有 P2E 帧时来自修订前的包。当前提交复现 P2E1。两个版本需分别保留程序、数据和输出目录。

```powershell
$env:PYTHONPATH = 'D:/NanhuiArt/11_Tools/py'
& ./Tools/nanhui/p2/prepare.ps1 -Samples 32 -Build
$game = 'Game/Builds/Jiangwan'
$root = 'D:/NanhuiArt/12_JiangwanP2/Checks'
python Tools/nanhui/p2/check_quay.py "$game/Landing"
& ./Tools/nanhui/p2/review.ps1 -SingleRun -Checks "$root/verifyE1"
New-Item -ItemType Directory -Path "$root/newTrackE1"
Start-Process "$game/Jiangwan.exe" -Wait -ArgumentList "-glint -track -trace -screen-width 1280 -screen-height 720 -screen-fullscreen 0 -out $root/newTrackE1 -logFile $root/newTrackE1/player.log"
python Tools/nanhui/p2/test_pan_edges.py
python Tools/nanhui/p2/trace_edges.py "$game/Landing" "$root/newTrackE1" --arches --stair
# trackFix 为用 P2D1 程序按上面参数采集的对照目录
python Tools/nanhui/p2/pan_edges.py "$root/trackFix" "$root/newTrackE1" --locate-after "$game/Landing"
python Tools/nanhui/p2/compare_edges.py "$root/trackFix" "$root/newTrackE1"
```
