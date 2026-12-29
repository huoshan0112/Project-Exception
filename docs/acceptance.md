# M1 · 规则模拟验收

环境为 Windows x64、.NET Framework csc、PowerShell。仓库根目录运行 .\test.ps1。M1 基线共 107 项顶层检查，包含两组循环验证，未把循环次数重复计入总数。

| 证据 | 覆盖 |
|---|---|
| [Examples](../Tests/Examples.cs) | 14 项旧实验，包括三条规则全部六种顺序 |
| [ScopeOracle](../Tests/ScopeOracle.cs) | 枚举 3 种来源、3 种目标、3 种方式，直接生成集合，逐一比对 112×112 对范围。只证明这个有限域 |
| [SimulationTests](../Tests/SimulationTests.cs) | 权限、交换、延期、清算、悖论、重置、演示 |
| [BoundaryTests](../Tests/BoundaryTests.cs) | 同步伤害、单次扣费、过期、记忆、律令、死亡撤单。9 种消耗配置 × 5 个截止 × 4 种延期 × 2 种换位，共 360 组。比较连续推进与逐步推进的日志及预期结果 |
| [BridgeTests](../Tests/BridgeTests.cs) | 两种失败、三种成功、交接后的债务 |

## 白塔七日

[30 项新增检查](../Tests/TowerTests.cs)覆盖提前登顶、三轮保护、最后时段异议、同行与迷失、履约和解约、虚假情报纠正、跨轮回行为改变，以及连续重置后的独立路线。复现与边界见 [白塔实验](tower.md)。

## 夜桥复现（含解法）

~~~powershell
.\test.ps1 play wait
.\test.ps1 play wait wait wait wait wait wait wait swap swap
.\test.ps1 play wait wait wait wait wait wait wait wait share
.\test.ps1 play blue
~~~

1. 不行动。第 8 步和第 10 步两次命中，守卫死亡。
2. 在第 8 步结算前换位，第一枚球落空。回岗承受第二次命中。
3. 守卫先受一次伤，再和信使交换当前生命，两人各剩一点。
4. 延期蓝球。第 10 步交接时守卫活着，继续模拟到第 13 步仍会死亡。是否把未清债务计入失败留给试玩决定。

## 边界与风险

- 已实现一维站点、条件和结果。没有真实弹道、碰撞、动画、AI 自主行动、通用术式编辑器、存档或网络。
- 事件用列表按步扫描，适合小场景。长时间运行要测日志增长、队列扫描和回收策略。记忆只有一个布尔标记。没有持久化。
- 当前是显式指令顺序。测试覆盖同一逻辑帧的投掷接触，未处理多人同时提交相斥意图。重复性验证未覆盖 Unity 物理或跨平台。
- 游戏可理解性尚待真人试玩。建议给一个队友三次机会，记录他能否解释一次落空、预测下一次命中并找出第二种解法。

## M2 试演

[SessionTests](../Tests/SessionTests.cs) 在基线上增加 35 项检查，覆盖七条终端对照路线、输入有效期和空间检查。Windows 渲染复验与待办见[夜桥](night-bridge.md)。

## M3 机制预研

[旧站调度](transfer.md) 增加 22 项检查，此时合计 164 项。组合枚举不重复计入总数。

## M2 第二轮

回放、非法记录与交班后债务提示增加 9 项，当前共 173 项。仅计算独立脚本检查，Unity 实机检查另记。
