# Project Exception · 例外

> 交班铃响时，守卫必须站在三号岗。两枚标记球都注定会击中他。你还有十步。

第三人称 3D 单机游戏的规则原型。半写实的中式都市废墟，阵营、时间循环与由执念产生的个人能力。**M2 试演中**。在 Windows 仓库根目录运行 `./preview.ps1` 即可进入夜桥 3D 灰盒。使用系统自带组件，无需 Unity、密钥或在线服务。Unity 工程在 Game 文件夹，版本为 6000.7.1f1。打开 Assets/NightBridge/Bridge.unity 后按 Play。

[试演操作与 Unity 接入](docs/night-bridge.md) · [模拟核心](Game/Assets/Simulation/) · [验证步骤](docs/acceptance.md)

## 旧站调度 · M3 机制预研

运行 `./test.ps1 transfer`，处理一次限时发车。输入 list 查看队伍，check 核票，leave 等到发车。[调度指令与复现](docs/transfer.md)

## 新实验 · 白塔七日

在仓库根目录运行 `.\test.ps1 tower`。顾言抢证、林秋救人、许遥查证。输入 phone 看手机，help 看行动。前三轮对手不能强制结束游戏。第四轮起的最后一天，你可以抢先登顶、与顾言同行，或见证他登顶后迷失。终局不会把新律令写进下一轮。用 `.\test.ps1 trace` 观察规划过程。

[白塔玩法与实现](docs/tower.md) · [自动化案例](Tests/TowerTests.cs)

## 夜桥 · 先玩一局

在 Windows 64 位 PowerShell 中进入仓库根目录。需要系统 .NET Framework 4.x 的 csc.exe。

~~~powershell
.\test.ps1 play
~~~

每次输入一条指令并回车。第 10 步结算后，**守卫和信使都要活着，守卫必须回到三号岗**。你在调度几名角色，每人仍只拥有一种例外。

| 指令 | 作用 |
|---|---|
| wait | 观察一回合 |
| swap | 信使让守卫与五号岗的箱子换位 |
| share | 信使与守卫交换当前生命值 |
| red 或 blue | 计时员让尚未接触的对应标记球延期三步 |
| off 或 on | 守卫关闭或开启拒绝 |
| restart 或 quit | 重新开始或退出 |

两枚球最初瞄准三号岗。每次命中扣一点生命，归零死亡。观察 Waiting（等待）、Locked（僵持）、crack（裂纹）和 anomaly（异常）。失败指令不消耗回合。重开会新建实验，轮回保留机制在独立测试中验证。

## 开发与复现

~~~powershell
.\test.ps1
.\test.ps1 demo
~~~

第一条编译并运行全部检查，第二条输出一次逐步裁定。脚本只在临时目录生成可执行文件。也可在 play 后追加一串指令，尾部自动补 wait。

| 入口 | 使用场景 |
|---|---|
| [架构书](docs/architecture.md) · [技术选型](docs/engineering.md) | 成员第一次加入 |
| [立项方向](docs/vision.md) · [能力档案](docs/abilities.md) | 设计人物和关卡 |
| [裁定规范](docs/rules.md) · [验收与解法（含剧透）](docs/acceptance.md) | 复现、调参和排错 |
| [共同开发准则](AGENTS.md) · [Gemini 入口](GEMINI.md) | 人类与 AI 协作 |
| [模拟核心](Game/Assets/Simulation/) · [试玩](Sandbox/) · [测试](Tests/) | 修改代码 |

下一步是让未读解法的队友解释一次失败。确认哪些线索有效后，再评估 Unity 白盒。
