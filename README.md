# Project Exception · 例外

**一座会重置的城市。一个必须按时完成的目标。每个人都有自己无法接受的现实。**

3D 单机游戏立项原型 · Windows 优先 · 未来评估联机。Project Exception 是暂定项目名，「例外」是能力体系名。当前只有可执行的 C# 规则实验，尚无 Unity 场景或可玩版本。

## 玩家在做什么

在有限的时间里观察 NPC 的路线、承诺与阵营关系，谈判、结盟或自建阵营。发现某人的例外可以怎样改变一条律令，造出自己的术式，用下一轮验证猜想。失败会重置世界，部分角色可能记得发生过什么。

## 项目入口

- [立项与首个试玩目标](docs/vision.md) · 已确认方向和可推翻的假设
- [裁定规范草案](docs/rules.md) · 必达、拒绝、悖论与未来事件
- [技术选型与协作](docs/engineering.md) · Unity、C#、版本管理与迭代顺序
- [裁定原型](Core/Resolver.cs) · [14 项可执行检查](Tests/Examples.cs)

## 在 Windows 上跑一次裁定

克隆后，在仓库根目录打开 PowerShell。需要 64 位 .NET Framework 自带的 csc.exe，不需要 Unity 或在线推理服务。

~~~powershell
./test.ps1
~~~

脚本将两个 C# 文件编译至临时目录，执行后清理，成功时最后一行为 14 checks passed。其他平台目前没有配套脚本。

**试着改一条规则**　在 Tests/Examples.cs 中找到 narrow。先预测把它的目标从 Person.B 放宽为 Person.Any 会改变哪几项，再改动并运行。失败的断言表示原先的预期已经不成立。完成后还原这一处即可。
