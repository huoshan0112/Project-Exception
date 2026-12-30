# 历史审计与当前复验
原审计的两次副本实验只作诊断，未带入临时工程、机器日志或个人路径。基线原始数据见 [runs.csv](../../Tools/Foundation/runs.csv)。用 pwsh 执行 ./Tools/Foundation/check.ps1 -Baseline，在冻结版本核对异常日、轨迹和首差异。当前版本以不带参数的检查为准。



- runs.csv 是 1,720 行原始轨迹摘要，标准错误为诊断。本地审计副本分别只改次单日期和记录箭头。mode 和 round 是配对键。probe 程序退出成功仅表示采样结束，须再读 bad 和日志。
- idle 原样无人，repeat 同初态复跑。seat 每天补一席。random 每天选择无操作、补席、交付、未来协助、保护、示警、出示登记之一，随机种子为 344。一次尝试未必执行。noBait、noForecast、noPact、noRitual、noAdapt 分别关单项，其余不变。mask0–31 低位到高位依次为五项，1 代表开，各跑 20 轮随机输入。mask31 与 random 前 20 轮逐轮摘要相符。
- accepted 是成功输入数。bad 为当轮触发至少一项报警的日数。awake 是资格人数，mem 是可读取记录条目总数，不能视为字节数。won 为街区目标达成人数，seats 为取得席位人数，daywork 为白天完成数，均非通关。aims 是 VoiceBook.Cast 顺序的七个晚间目标。ms 只测 Begin 至末日含诊断，不含 Return、摘要与存盘，不适合作性能承诺。
- feint、fooled、verify、pacts、transfer、ritual、variant、change 对应佯动、中计、核验、结盟、共享、联合、变体、改志的内部计数。hash 是当轮 Trace 文本摘要，无私人状态等价保证。gate 为换轮后非空个人记忆与上轮本人觉醒是否一致的独立异常标记，未记入 bad。
- 同一轨迹跨轮依赖，不做显著性推断。未开展大规模并发、显存、GC 峰值、全城寻路或多人网络测试。实际内容未超过固定七人。未用真人试玩代替自动测试，亦未将自动测试写作真人观察。
