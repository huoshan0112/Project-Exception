# 江湾 P0 · 轮渡服务窗

![Blender 材料样段，无实机光照](../ice-review/p0-service.png)

## 判断

新方向用浅色修缮面、细凹槽、蓝绿钢框、木台沿、分块石基和橙色压边回应 04。首轮灰泥像剥落岩壁，文件夹继承了墙面，路面随建筑远景消失。已调低灰泥色差与法线，票夹改纸质，地面独立导出。日常经营由视线穿进柜台、查档和取票的动作解释。仍需人工精修票据、压条接头和下方标牌，暗处还要查吊灯。此图是 Cycles 试样，没有场景上下文。

## 资产与交接

[锁表](../../Tools/nanhui/polyhaven.json)按用途记录 [Poly Haven](https://polyhaven.com/license) 的作者、CC0、源 URL、文件大小与来源校验值。[登记](../art-assets.csv) 中 9 组扫描材质和 2 件道具合计 38 文件，复用本机匹配的 24 件，新增 14 件。朴树皮与沥青从已有目录复用，待树皮研究及车道使用。离线复查 38 件命中，构造损坏件和越界路径均被拒，原件不变。

- 原件放 D:/NanhuiArt/02_AssetLibrary/PolyHaven，证据在 10_Licenses，原画对照在 00_Reference。07_Blender 保留可编辑场景，08_GameReady 放五个 FBX 与 Service.json，09_Preview 放前后样图、导入实验和报告。成品着色与摆放留到 P2。未购买资源。
- 11_Tools 有现有 Blender 4.5.9 LTS 的便携副本、脚本、验证用 PyYAML 和[八项技能](../../Tools/nanhui/skills)。本机技能入口指向 D 盘，八项均通过结构校验。不同会话的自动选取仍需实际观察。路径均从项目根目录执行。Unity 与 Python 沿用 D 盘已有环境。
- 候选按用途排队。[榕树](https://www.fab.com/listings/b314e787-964f-4277-9272-57ac134aa734)先验证适配、授权与叶片过绘。[商住楼](https://www.fab.com/listings/797bed14-d998-4cce-b2dd-fd555566f3f5)只评估远景外壳。[港式街景](https://www.fab.com/listings/8cce67d3-acf7-4e1d-bf14-2c2186bf439f)与[八十年代街景](https://www.fab.com/listings/197e6a5f-55bb-439e-9e26-8c32fd05f93d)先查引擎、年代、预算和授权。这些都未取得。暂未安装无明确用途的付费套件。

## 复现

从仓库根执行，首次缺件可在 library.py 后加 --fetch。已有来源可用 --reuse 指向本机贴图库。脚本只获取锁表内文件，重建前另存任何手修的同名输出。Unity 只在专用目录建导入实验，复制当前项目的包锁和版本，不写游戏场景。

```powershell
python Tools/nanhui/library.py
& D:/NanhuiArt/11_Tools/Blender-4.5.9/blender.exe --background --factory-startup --python-exit-code 1 --python Tools/nanhui/bay.py -- D:/NanhuiArt --render
& ./Tools/nanhui/import.ps1
python Tools/nanhui/check.py --map --bay
```

|Unity 2022.3.62f3 隔离导入|三角面|材质槽|宽 × 高（米）|
|---|---:|---:|---|
|服务窗近景|10800|11|4.670 × 3.663|
|远景代理|120|4|4.670 × 3.628|
|独立地面|540|2|10.000 × 0.241|
|灯与箱原件|29469|2|2.634 × 3.178|
|灯与箱简化|5598|2|2.634 × 3.177|

五件核对法线、切线、两组 UV、面数、槽和尺寸。28 张贴图核对分级纹理、法线类型、粗糙度与 ARM 线性读入。未给游戏装入任何模型。近景 11 槽尚多，远景封窗代理只适合远处，进 P2 前要合并相似材料、检查简化后的灯链和窗背面，绑定 URP 材质与平滑度并验证切换距离。未做静态间接光烘焙或跑帧，不能宣称达到视频画质或帧率。
