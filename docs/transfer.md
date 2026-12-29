# M3 预研 · 旧站调度

运行 `./test.ps1 transfer`。这是用匿名编号做的独立调度实验，只覆盖时间、信息和座位账。没有与白塔共用存档，也未完成七人行动规划、正式剧本或 3D 场景。

## 操作

每次输入一条指令。list 查看当前编号，不耗时。check 核票，camera 查看侧门，call 回拨，recall 召回，seat 转让自己的工作席，ask 请司机接班，book 确认补接。有效调查与操作各耗一分钟。wait 等一分钟，leave 跳到发车，end 直接看后果，restart 重开，quit 退出。信息来自模拟时刻，提前调查不会揭示将来事件。

## 实验假设与风险

- 开场 17:40，六张票对应编号 1 至 6。第 2 分钟一人出门，第 5 分钟另一人进入。18:00 发车，18:10 封账。时间推进到节点时先处理该节点，不接受发车时刻才提交的让席请求。
- 召回后仍需处理容量。超员时按票号先后，未持票者排在末尾。这是试验排序，正式版应允许当事人谈判。接班人只认缺席持票人的凭证，不能用同一凭证接其他人。
- 返程须先获司机同意。终端用调查凭证模拟同意，尚无自主规划。召回会注销旧安排。返程窗口最早 18:05，登记至少提前两分钟。让席则走检修通道。角色不能同时出现在首班和补接名单中。
- 正式试演前仍需完成两次无提示纸面测试。不要先给盲测者看下面的路线。

## 自动复现

~~~powershell
./test.ps1 transfer end
./test.ps1 transfer leave camera ask book
./test.ps1 transfer wait wait call recall wait seat
./test.ps1 transfer wait wait camera recall leave
./test.ps1 transfer wait wait camera ask book recall seat
./test.ps1 transfer leave call ask book restart end
~~~

依次检查默认安置、对岸补接、让席误事、超员替换、取消重复补接和重开清理。[TransferTests](../Tests/TransferTests.cs) 另覆盖 31 个操作时刻与 16 组动作开关的组合，对比跳时和逐分钟结果。该枚举固定同一时刻内的动作顺序，不代表覆盖所有玩法。
