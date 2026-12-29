# 夜桥 · M2 交接

## Windows 独立试演

在 Windows PowerShell 里进入仓库根目录，运行 `./preview.ps1`。仅用系统 .NET Framework 的 WPF 和 C# 编译器。首次启动会在临时目录编译，正常关窗后清理。无需 Python 或额外下载。窗口是独立的检查工具，正式客户端仍采用 Unity。角色和建筑均由几何体组成。

- 青色人物是可移动的观察员。WASD 移动，Q 和 E 转向。两个标记球的原落点都在三号岗，地上短线数量表示岗号。橙衣守卫头顶青框表示拒绝。信使和计时员只通过调度指令行动。
- 用数字 1 至 7 或单击选择，Enter 确认，Esc 取消，R 重来，Tab 展开最近的输入和规则记录。每次有效确认推进一步。每次换位都在确认时重新检查站位。只要没确认，走动和考虑都不花时间。
- 第十步检查两人存活且守卫在三号岗。交接后的债务仍可存在。两球是离散事件的指示物，画面不负责命中判定。详细案例在[验收记录](acceptance.md)。

## 复核一次玩家的尝试

在 Windows 试演按 F5 保存文本，Unity 端按 Tab 后点「保存回放」。Unity 只向应用自己的 persistentDataPath 写入记录，具体文件位置由日志打印。回到仓库根目录运行 `./test.ps1 replay "路径.txt"`。回放输入包括命令、当时的空间观测和接受状态。程序会逐步重新裁定并核对接受状态。它不回放玩家移动、镜头或动画，也不能拿来证明提交的空间观测真实。

## Unity 6.7 工程

在 Unity Hub 里添加仓库的 Game 文件夹，版本 6000.7.1f1。选 Project Exception → Open Night Bridge Lab 或双击 Assets/NightBridge/Bridge.unity。按 Play 后生成桥面、人物、标记球与交互条。编辑态只显示相机、灯光、全局体积和入口对象。场景基于编辑器随附的 Universal 3D 空模板，沿用 PC 渲染配置。直接包版本以 Packages/manifest.json 为准，提交时保留 packages-lock.json、ProjectSettings 和 .meta。

### 本地验证

先退出占用同一项目的编辑器。在仓库根目录用 PowerShell 执行下列命令。将第一行替换为自己的 Unity 可执行文件路径。

~~~powershell
$editor = 'D:\Unity\Hub\Editor\6000.7.1f1\Editor\Unity.exe'
./test.ps1
./unity-check.ps1 -Editor $editor -Task Initialize
./unity-check.ps1 -Editor $editor -Task Build
./unity-check.ps1 -Editor $editor -Task Smoke
~~~

Initialize 打开已有场景并检查主相机、运行组件、管线与材质。Build 使用 Windows x64 生成 Game/Builds/Windows/NightBridge.exe。测试发行时必须保留同级依赖与数据目录。Smoke 只对本地构建执行，实际启动玩家程序，验证遮挡、占位、失去地面、原地失败、延期、换位回岗和重置，最后写一张开局图到 temporaryCachePath。日志在 Game/Logs，成功标志分别为 NIGHTBRIDGE_READY、NIGHTBRIDGE_BUILT、NIGHTBRIDGE_CHECK_OK。Smoke 依赖有图形桌面的环境，不能加 -nographics。

## 复核清单

1. 运行 `./test.ps1`。规则程序集禁用引擎依赖，BridgeView 共享转向、边界和输入，NightBridge 才引用引擎。命令行与两套视图只保留一份裁定代码。
2. 运行 `./preview.ps1 -Capture "$env:TEMP\night.png"`，自动渲染开局和换位回岗终局。脚本会检查胜利。图像仅验证本机 WPF，不覆盖硬件、键鼠事件或 Unity。
3. 在 Unity 测试时先选换位再走进落点边缘，确认拒绝后时间不变。再在场景内放有碰撞体的障碍，分别遮住视线、占住落点和移开地板。验证拒绝后没有扣血或半次交换。重开后不得执行上一局遗留操作。
4. 对照终端逐步重放等待、换位回岗和延期路线。交给三名未读解法的玩家，至少两人可独立解释一组变体后才考虑结束 M2。自动检查不能替代真人测试。
