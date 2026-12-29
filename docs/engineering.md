# 开发环境与协作

[首页](../README.md) · [架构书](architecture.md) · [验收](acceptance.md)

## 第一次打开

1. 使用 Windows x64，安装 Unity Editor 6000.7.1f1 和随附的 Windows Mono 支持。无需其他平台模块。先激活符合自身条件的许可证。
2. 克隆仓库，在 Hub 添加 **Game** 文件夹。版本由 [ProjectVersion](../Game/ProjectSettings/ProjectVersion.txt) 锁定，依赖见 [manifest](../Game/Packages/manifest.json) 和 [包锁](../Game/Packages/packages-lock.json)。请勿为解决单机导入问题擅自升级团队版本。
3. 等待首次导入，打开 [Bridge.unity](../Game/Assets/NightBridge/Bridge.unity)。点击 Play。场景中的 Night Bridge 对象在运行时生成街道与人物。查看[操作说明](night-bridge.md)。

## 依赖

Unity 自带 Universal 3D 空模板提供初始场景和 PC 管线配置。URP 17.7.0 负责材质与照明，Input System 6.7.0 负责输入。物理、IMGUI、图像编码与音频监听使用内置模块，按 Unity 对应许可管理。夜桥模型由代码生成。Windows 中文文字使用运行机器的系统字体。

命令行规则检查使用系统 .NET Framework 编译器，核心保留 C# 5 兼容性。Unity 适配层可使用引擎支持的语法。运行不依赖外部推理服务。

## 提交约定

使用短分支，先同步基线，提交前检查差异与是否误带本机路径。保留 .meta、Packages 与 ProjectSettings。不要提交 Library、Builds、日志、个人账号信息或私有剧本。主场景一次由一人修改。跨角色改动先写一个失败例和要观察的结果。

离开工作前记录项目版本、已跑命令、失败重现和未验证范围。团队和 AI 都从 [AGENTS.md](../AGENTS.md) 开始。
