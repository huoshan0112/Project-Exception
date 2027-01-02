# 江湾旧城 P2F · 沿上坡进入裁衣间

2027-01-02，CITY-24。延续 [05B](../ice-review/jiangwan-p1/jiangwan-05b-interlock.png) 和 [P2E1](jiangwan-p2e.md)。**仍在 P2。** 在原有楼下做一处能进能出的日常空间。下列画面来自独立程序的玩家相机，1280 × 720。对照图由上一版 P2E1 在同一位置采集。

后续 [P2F1 实机复查](jiangwan-p2f1.md) 修正了桌沿穿布，记录了沿江段长帧与三次定点复测。下文保留 P2F 当时的画面与无效计时。

## 从榕树埕上坡

![P2E1 原出生点](../ice-review/p2e-arrival.png)
![P2F 同一出生点](../ice-review/p2f-arrival.png)

原来坡道在阴影中成了黑色的直线。改为从外廊方向斜照，把树影落在路面、压顶和黄凳上。调试中运行时阳光与预先计算的方向一度不一致，该次预览作废。新增检查将运行时方向换算回建模坐标后与离线光照比较，统一后重算。未改变起点、眼高、视野或玩家速度。

![旧版只有临街展窗](../ice-review/p2f-before.png)
![新版可从布架右侧进店](../ice-review/p2f-seamster.png)

旧铺面背后是一块封死的实墙。在楼上住家投影以内开出约 4.92 × 3.90 米的房间，入口接坡道的高侧。临街缝纫机、踏板和手轮仍在原处。剪刀圆牌在篷边，窗扇向侧面收起。上街店面和下街的装订铺分别用布料、纸本来辨认。

![进门望向裁台和布架](../ice-review/p2f-fitting.png)
![站在裁台后回看临街工作区和榕树](../ice-review/p2f-seamRoom.png)

工作台下留实腿和牵枨。桌上放量尺、剪刀、线轴和裁到一半的布。墙面用布样、衣架和试衣帘区分工作区和试衣区。原库茶杯、闹钟和芦荟由 Blender 处理后复用。四种自制棉布印版写入已有颜色贴图的空闲通道，随距离过滤，不增加贴图层数。本轮沿用两批共 16 项 Poly Haven CC0 资源，63 个文件全部命中本地缓存。印版用于外观，针线、衣架和裁台暂未提供交互。

![回到主街，看向黄凳与门洞](../ice-review/p2f-first.png)
![住家的外开窗与门洞](../ice-review/p2f-workWindow.png)

门洞上方原先一排近似平窗，中间一扇改为外开窗。花架后有木桌、旧收音机、簿册和一盏灯。此处仍是可见的住宅片段，楼上未开放。

## 复核方法与失败记录

- 先给 P2E1 旧包加载相同的两条新增路线，分别从坡下和坡上靠近。两次都停在横坐标约 −9.32 米的旧墙前。新版保持相同的玩家碰撞半径、跨步高度和通行容差。两条路线绕裁台的方向相反。控制器通过后还在导出的可见网格上检查 24 条视线，避免没有碰撞的布帘、门扇挡住实际行走空间。另向下探测台面和衣架，防止空屋误过。
- 实包采集通过 22 条路线，共 17,629 步，零错误。检查 82 个机位的文件与尺寸，人工复看上坡、门洞和回程等代表画面。上版报亭檐口、告示牌、三段净空和取货窗检查保留。32 次天空采样，日照图 2048²，11,681 个区域。几何共 650,962 个渲染三角面和 4,388 个碰撞面，58 个渲染分组。相较 P2E1 多 28,157 个渲染三角面和两个分组。
- [慢转补偿后对照](jiangwan-p2f-pan.csv) · [静止与慢转帧差](jiangwan-p2f-glint.csv)。慢转沿用五处同机位，每处 19 组三帧，按相机旋转补偿后，比较中间帧亮度超出相邻帧区间 32 以上的像素样本。P2E1 骑楼方向的 33 个样本均指向远处外阶或外廊。沿楼梯斜率改成有厚度的连续浅色矮墙、压顶和少量扶手支座。P2F 的骑楼方向剩 4 个，榕树埕 1 个，连桥 0 个，浮桥回望 2 个，柜台 1 个。只表示这些视角的变化，不能据此宣称所有物品都不闪。

![从骑楼远看外阶与连廊](../ice-review/p2f-arcade.png)

## 核显计时待复测

[三次采集的前台帧数](jiangwan-p2f.csv)按路段列出。Intel 核显，1280 × 720，限制 60 帧。每次计划采集 14 段共 3,372 帧，包含原 12 段、上坡进店 m 和室内 360° 转身 n。三次分别仅有 544、316 和 0 帧处于前台。最后一次启动后约 3 秒切回其他窗口。全部作废，包括失焦前的片段。没有计算合并均值、百分位或卡顿次数。P2E 的数字仅适用于 P2E。

**下一轮仍做 P2。** 先修近看最破坏真实感的部位。布卷收头、试衣帘折痕与衣模底座还偏硬，盆栽叶面反光过于一致，住宅和江边远景的墙面转折仍平。对照早晨的 05B，继续保留能从树下同时读出的上坡、下阶、穿楼与外廊。楼上暂不做假入口。保留同一份包和全部路线，等前台空闲再测，核显数据和画面均过关后才进入下一阶段。

## 复现

在已配置 P0 环境的 D 盘，以空输出目录运行。单次阶段检查保留原十二段，增加沿坡进店和店内 360° 快转。正式架构验收仍须两轮。慢转基线 trackE1 来自上版独立程序。

```powershell
$env:PYTHONPATH = 'D:/NanhuiArt/11_Tools/py'
& ./Tools/nanhui/p2/prepare.ps1 -Samples 32 -Build
$game = 'Game/Builds/Jiangwan'
$root = 'D:/NanhuiArt/12_JiangwanP2/Checks'
python Tools/nanhui/p2/check_alterations.py "$game/Landing"
python Tools/nanhui/p2/check_quay.py "$game/Landing"
& ./Tools/nanhui/p2/review.ps1 -SingleRun -Checks "$root/reviewF"
New-Item -ItemType Directory -Path "$root/newTrackF"
Start-Process "$game/Jiangwan.exe" -Wait -ArgumentList "-glint -trace -track -screen-width 1280 -screen-height 720 -screen-fullscreen 0 -out $root/newTrackF -logFile $root/newTrackF/player.log"
python Tools/nanhui/p2/test_pan_edges.py
python Tools/nanhui/p2/pan_edges.py "$root/trackE1" "$root/newTrackF" --locate-after "$game/Landing"
python Tools/nanhui/p2/compare_edges.py "$root/trackE1" "$root/newTrackF"
python Tools/nanhui/p2/trace_edges.py "$game/Landing" "$root/newTrackF" --arches --stair
```
