# 岭南冰室 · W0-B1 / B2 首件复验

[美术项目书](art-project.md) · [来源表](art-assets.csv)

用 Unity 2022.3.62f3 打开 Game，双击 Assets/IceRoom/IceRoom.unity 后 Play。点击窗口锁定鼠标，WASD 行走，鼠标环视，Esc 释放，T 切换午后与夜间营业，G 开关降雨，R 切换单独的地面干湿。独立第一人称建筑检查，未接入街区、第三人称或存档。Windows 使用系统中文字体，不分发字库。

## 制作与构建
推荐在 Windows PowerShell 7 执行 `./Tools/review-ice.ps1 -Game <验收副本的Game目录> -Build`。去掉 -Build 可单独验收已有的独立包。脚本检查本次运行的时间戳、日志标记、分辨率、重复文件、低对比度和九对昼夜的亮度差。每图按 16 像素间距取 3600 点，要求亮度标准差至少 5，午后均值比夜间至少高 2（8 位 RGB 加权值）。阈值只用于当前机位的回归，无法替代构图检查。

手动复现从仓库根目录运行，以下示例的 $unity 与 $blender 指向本机对应程序。只复验已提交场景时跳过 Blender。用独立工作树运行，关闭该副本的编辑器。

```powershell
$game=(Resolve-Path Game).Path
Start-Process -FilePath $unity -ArgumentList "-batchmode -quit -projectPath `"$game`" -executeMethod IceRoomBuild.Build -logFile `"$game/Builds-ice.log`"" -Wait
$player=Join-Path $game 'Builds/IceRoom/IceRoom.exe'
$p=Start-Process -FilePath $player -ArgumentList '-screen-fullscreen 0 -screen-width 1280 -screen-height 720 -iceReview' -PassThru -Wait
if ($p.ExitCode) { throw "IceRoom review failed $($p.ExitCode)" }
```

重制模型时用 Blender 4.5.9 LTS 在新目录执行下列命令。脚本从空文件生成 .blend 和 .fbx，以脚本为源，手工修改先另存。保留项目 .meta。用 IceRoomBuild.GenerateAndBuild 替换上面的 IceRoomBuild.Build 会重建场景与预制体，保留已有材质调整。不要直接在手工布置的唯一副本运行。

```powershell
$out=Join-Path $env:TEMP ("IceRoom-"+[guid]::NewGuid())
& $blender -b --factory-startup --python-exit-code 1 -P Tools/ice_room.py -- $out
if ($LASTEXITCODE) { throw "Blender export failed" }
Copy-Item "$out/IceRoom.fbx" Game/Assets/IceRoom/IceRoom.fbx
```

坐标原点在门槛，Blender +Y 对应 Unity +Z。8 米开间，桌高约 0.8 米。生成时检查店招宽 7.69 米、中心高 4.16 米、距门面 2.237 米。按构件与材质分组，局部投影 UV。无图集和烘焙 UV 验收。模型与碰撞分离，移桌或改墙需同步调整 IceRoomBuild 的碰撞布局。
沿用江湾登记的三张 Poly Haven CC0 色图，墙体拱券、木饰与地面分别使用 rough_plaster_03、wood_table_worn 和 concrete_pavement_02。室内水磨石和墙漆由 IceRoomSurfaces 生成，其他细节使用材质参数和接触阴影。实际获取时间以原资产日志为准。

## 验收轨迹
在 Windows 独立包执行 -iceReview。输出在 exe 同目录的 ice0.png 至 ice8.png 和 night0.png 至 night8.png，依次为店面、拱下、右桌、左桌、桌后、窗边、门内、柜台回望、出门。用同一角色控制器连续移动，额外向左撞桌凳，检查高度和水平位移。退出码 2 表示路径卡住，3 表示碰撞异常，4 表示空画面，5 表示扇叶未转或误入静态合批，6 表示降雨与退水时序异常。非黑检查只排除空帧，还需逐张查看构图与穿插。

初测曾爬上桌，俯仰也会带动控制器。已分离相机与直立碰撞体，桌凳改用盒体。隐藏窗口曾读取到黑帧，改为显式离屏绘制。首件只验进出、绕桌与基础表面。临街两侧为封闭样板边界，后厨、交互、磨损层、天气、光照烘焙、正式角色、跨机性能和异场均待验。

## 首轮实测 · 2026-12-31
Unity 2022.3.62f3、Windows DX11、Intel Arc、1280 × 720。在基线 2c8e233 的独立副本中加入上述资产并构建。九个机位输出、进出与桌凳阻挡通过，日志 ICE_OK 9 (-0.57, 1.64, 1.82)。已修正招牌裁切、反字穿墙和拱底台阶。对街是布景，斜看能见边界。当前没有跨机或帧时间结论。

![入口](ice-review/ice0.png)
![窗侧望向柜台](ice-review/ice5.png)
![从柜台望向街道](ice-review/ice7.png)

## B3 营业灯光试验
T 在两套本地灯光之间切换。店招双灯、门廊、四盏桌灯、柜台、冰柜及对街灯分区照明。只用于检查可读性，不推进世界时钟。风扇绕实物转轴旋转，复验固定转过 34.5 度后锁住角度，便于昼夜比较。九对图完成同一路线，门口、菜单和桌面在两态下可辨。实时灯还需校准高光、遮蔽和能耗。

![夜间门面](ice-review/night0.png)
![夜间桌面](ice-review/night5.png)
![夜间回望](ice-review/night7.png)

## B2 / B3 · 水磨石、墙漆与营业痕迹
室内水磨石每 1.2 米一格。铜条与深绿围边在门洞处接独立门槛，保留原有地面碰撞。墙漆按 4 米重复，瓷砖收口附近带局部水印。色图和光滑度共用 RGBA，URP Lit 从 Alpha 读取光滑度。程序贴图是 512 × 512 的可重复样品，不含真实法线或动态湿润。IceRoomSurfaces.Bake 在隔离工程中重建，两张同名派生图会被覆盖，手工贴图请另存。自定义底图存在时中止，以免丢失替换。
挂钟固定在下午四点半，作为构图道具，与世界时间无关。观察计算器、笔、单据、挂巾和不同桌上的餐具。从店门往里看，检查瓷砖修补与地面边界。从窗边看桌腿接触、墙面和桌上投影。近处继续检查细线闪烁、贴图平铺和玻璃排序。

![水磨石与侧墙](ice-review/surface-ice5.png)
![夜间柜台与挂钟](ice-review/surface-night6.png)

## B3 · 骑楼雨后
R 控制店前路面，约 1.8 秒湿透、7 秒退干。T 独立切换昼夜。时间为便于观察的试验值，不驱动世界模拟。屋檐边界以模型的前沿为准，局部水洼随水量和连续噪声出现。只覆盖店前 19 × 8 米铺面，水磨石和门内陈设不变。降雨与屋檐滴水见下节，尚未模拟脚印和其他材质的吸水。反射使用 640 × 360 平面相机，避开水层，裁掉地面以下几何。干燥或镜头避开湿区时跳过反射绘制，实际成本待测。
脚本追加门前低头视角的 dry-ice0、wet-ice0、dry-night0、wet-night0，合计 22 张。对应昼夜分别对比干湿图，中央 x=320–959，y=290–329 为门口对照，y=480–699 为露天铺面，按 8 像素间距抽样。RGB 每通道平均绝对差在门口不超过 1，露天至少为 3。固定构图专用，变更机位须校准区域。

![夜间干地](ice-review/dry-night0.png)
![同机位雨后](ice-review/wet-night0.png)

## B3 · 阵雨与檐口
G 开始阵雨，雨线在约 0.45 秒内增强，拱檐约 1.3 秒开始充分滴水，路面约 1.8 秒湿透。再次按 G，雨线先停，檐滴在 4.5 秒内消退，地面在 7 秒内退干。R 切换路面状态并停止阵雨。时间仅供本地画面对比。雨线固定在室外空间，檐口高度继承拱券椭圆。水纹按局部积水强弱扰动反射，独立生成，未逐滴求碰撞。当前只覆盖店前街面，未验证其他建筑与极端天气。
验收先演算干燥、满雨、雨停留滴、滴停留湿和退干，再在固定湿度下追加 rain-ice0、rain-night0、later-night0 和 drips-night0 四张图，共 26 张。比较门面上部，要求昼夜均有雨线、间隔 0.26 秒的夜雨位置有变化、仅余檐滴时变化点少于阵雨。此检查与脚本原有干湿对照独立，固定画面无法替代帧时间实测。

2026-12-31，Windows 独立包复验 26 帧通过。白天和夜间阵雨各有 177 个采样点变化，夜雨两帧之间有 319 点变化，仅余檐滴时有 51 点变化。与积水静态对照使用相同灯光与相机。初测的等距亮圈已改为随机落点与强度衰减。接下来测反射与雨幕各自的帧时间成本。

![阵雨中的街面](ice-review/rain-night0.png)
