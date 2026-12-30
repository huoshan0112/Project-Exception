# 开发环境与协作

[首页](../README.md) · [架构书](architecture.md) · [验收](acceptance.md)

## 第一次打开

1. 使用 Windows x64，安装 Unity Editor 2022.3.62f3 和随附的 Windows Mono 支持。无需其他平台模块。先激活符合自身条件的许可证。
2. 克隆仓库，在 Hub 添加 **Game** 文件夹。版本由 [ProjectVersion](../Game/ProjectSettings/ProjectVersion.txt) 锁定，依赖见 [manifest](../Game/Packages/manifest.json) 和 [包锁](../Game/Packages/packages-lock.json)。请勿为解决单机导入问题擅自升级团队版本。
3. 等待首次导入，打开 [Bridge.unity](../Game/Assets/NightBridge/Bridge.unity)。点击 Play。场景中的 Night Bridge 对象在运行时生成街道与人物。查看[工程输入表](night-bridge.md)。

### 从 Unity 6 切换

保留原工作目录，在独立工作树或新克隆中打开本分支的 `Game`。让编辑器重新生成 Library、Temp 和 Builds，避免复制旧缓存。不要直接让 2022 打开旧场景，也不要用旧工程的 Packages 或 ProjectSettings 覆盖本分支。首次导入需能访问 Unity 包源。

### Windows 构建

在仓库根目录打开 PowerShell，把下面第一行换成自己安装的 Unity 编辑器路径。先关闭正在打开这个项目的 Unity 窗口。脚本会使用项目里已经准备好的场景。

~~~powershell
$editor = 'D:\Unity\Hub\Editor\2022.3.62f3\Editor\Unity.exe'
./Tools/unity-check.ps1 -Editor $editor -Task Build
~~~

看到 `NIGHTBRIDGE_BUILT` 后，双击 `Game/Builds/Windows/NightBridge.exe`。把整个 Windows 目录留在一起。编辑器内验证可跳过构建。

## 依赖

PC 管线和渲染器使用 Unity 2022 重新生成。URP 14.0.12 负责材质与照明，Input System 1.14.0 负责输入。物理、IMGUI、图像编码与音频监听使用内置模块，按 Unity 对应许可管理。夜桥模型由代码生成。Windows 中文文字使用运行机器的系统字体。

命令行规则检查使用系统 .NET Framework 编译器，核心保留 C# 5 兼容性。Unity 适配层可使用引擎支持的语法。运行不依赖外部推理服务。

## 提交约定

使用短分支，先同步基线，提交前检查差异与是否误带本机路径。保留 .meta、Packages 与 ProjectSettings。不要提交 Library、Builds、日志、个人账号信息或私有剧本。主场景一次由一人修改。跨角色改动先写一个失败例和要观察的结果。

离开工作前记录项目版本、已跑命令、失败重现和未验证范围。团队和 AI 都从 [AGENTS.md](../AGENTS.md) 开始。

## 人与 AI 的工作分配

从[构造书](plan.md)选一个任务，记录目标、影响路径、不可变规则、失败例、通过条件和负责人。Codex 与 Gemini 各用独立工作树和短分支，同一场景、预制件或核心契约指定单一编辑者。先在接口与失败输入上达成一致，再分别做核心和表现。交叉审阅实际差异与断言，不能仅据生成摘要合并。第三人优先负责独立验证、证词内容和授权记录。

每个 PR 写明任务编号、设计决策、修改范围、实际运行命令、未验证部分、兼容影响、回退点和下一步。逻辑与展示不同步时先保存回放，回到最后通过的版本复现。修改设计时同步[决策记录](decisions.md)与[验收矩阵](verification.md)。
