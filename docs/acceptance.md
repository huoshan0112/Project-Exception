# 验收与复盘

[首页](../README.md)　/　现有实验与构建。正篇另见[验收矩阵](verification.md)

冰室独立样板按[临窗客席与实机验收](ice-room.md)复验。程序回归与美术定稿分别判断。

## 从仓库根目录复验

关闭占用同一工程的编辑器。PowerShell 中设置本机 Unity 路径，依次运行。

~~~powershell
$editor = 'D:\Unity\Hub\Editor\2022.3.62f3\Editor\Unity.exe'
./Tools/check.ps1
./Tools/unity-check.ps1 -Editor $editor -Task Initialize
./Tools/unity-check.ps1 -Editor $editor -Task Build
./Tools/unity-check.ps1 -Editor $editor -Task Smoke
~~~

| 环节 | 证据与限制 |
|---|---|
| 规则 | [检查集](../Tools/Checks/) 验证范围包含、边界、重置、七日协议、渡口、预览和回放。以实际输出计数，枚举的组合不重复计数 |
| Initialize | 打开已提交场景，检查缺失脚本、主相机、夜桥组件、URP 渲染器、材质和后处理配置。Build 也先运行这组检查 |
| Build | 生成 Game/Builds/Windows/NightBridge.exe。保留同目录依赖，勿分发备份文件夹 |
| Smoke | 运行独立玩家程序检查六个目标的射线选取、镜头避障、落点碰撞、能力反馈、胜负与重置，渲染相机图像。日志位于 Game/Logs。离屏相机不包括 IMGUI，也不证明真实键鼠体验 |

基线 f757fc4 记录了 182 项检查，后续以实跑输出为准。Unity 构建检查还会核对退出码、成功标志、脚本异常与资源解析日志。相机画面检查会拦截全灰或大面积品红，仍需人工查看构图。详见 [RuntimeChecks](../Game/Assets/NightBridge/RuntimeChecks.cs)。

## 复现路线

1. 连续等待十步。第八步和第十步命中，守卫死亡。
2. 等待七步，换位，再换回，最后等待。守卫回岗并活下来。
3. 首步延期蓝球，之后等待到交班。确认交接成功时仍有未清事件。
4. 选换位后再走到落点边缘。确认被拒绝，岗点与步数不变。走开后重新选择，检查是否可以成功。

调试栏导出的文件保存在 Unity 的 persistentDataPath，实际路径写入玩家日志。执行 `./Tools/check.ps1 replay "路径.txt"`。回放验证命令和接受状态，使用记录下的空间观测，不能复现镜头或证明观测来源。

## 人物实验复验

运行 ./Tools/check.ps1 ferry-report。对照无干预、第五分钟向梁素琴报告一号缺席、仅梁素琴保留前一轮经历三条日志，Support 依次为 False、True、True。Trace 记录内部审计，禁止直接用于人物对白。另见[专项计划](npc.md)。

## 七人场景与台词复验

在仓库根目录执行 ./Tools/check.ps1 cast-report 查看 7 × 3 种定向通知的轨迹。逐行显示分钟、角色、首步、实际结果、候选路径、分值和排除原因。省略等待及无关角色个人行动。主检查另跑 7 × 3 × 2 × 3 组有无封路与离场时间组合，逐人检查动作归属、时限与单次结算。以[场景测试](../Tools/Checks/ConcourseTests.cs)、[记忆测试](../Tools/Checks/MemoryTests.cs)、[表演测试](../Tools/Checks/VoiceTests.cs)为准。自动化不能判断文字是否有感染力。

## 站内互助复验

执行 `./Tools/check.ps1` 和 `./Tools/check.ps1 aid-report`。核对[第三批场景](npc.md)。Tools/Checks/CoalitionTests.cs 包含 504 组组合，覆盖七人、三档关系、三类凭条、两档紧迫度、道路和停留条件。另测冲突复判、失约后单人记忆和主动退出。Unity 夜桥启动检查只证明已有入口可启动。

## 七日排班复验

运行 `./Tools/check.ps1` 后执行 `./Tools/check.ps1 week-report`。按[第四批](npc.md)核对五条轨迹。每条有 49 条行动与 49 条进度。对比第一轮和第二轮第一天沈听澜对纪衡的答复，再检查基准轮第五天的换约与第六天退组。场景启动检查不能替代这组逻辑复演。

## 人物动机复验

运行 `./Tools/check.ps1` 和 `./Tools/check.ps1 motives-report`。按[第五批记录](npc.md)复查第一、四、五、六天的班次与信用，检查两人锚定后的首日垫班。后七局只比较各自被移除偏好的角色。邀约变化和实际出工变化分别计数。

## 社交对照

运行 `./Tools/check.ps1` 和 `./Tools/check.ps1 social-report`。核对[六条时间线](npc.md)。分别检查第四天取舍前的相同记录、当日主动帮助和反向旧债，检查第七天路遥的进度。不要将单独构造的求证条件计入自然轨迹。

## 个人视角复演

运行 `./Tools/check.ps1` 和 `./Tools/check.ps1 belief-report`。按[第七批](npc.md)核对第三天路遥的不同印象，第四天原局与 04 组罗建国的去向，第六天原局与 07 组许观山对唐见微的解释。检查落空的回访、具体事项猜错与保留判断分开记录。

## 内心模拟验收

核对[第八批](npc.md)的第三天误判与第五天分支。匿名收件不可泄露姓名。旧排演只交付 1 点，新用法交付 2 点，沈听澜两组都完成 9/9。关闭情感影响时路遥达到 10/11。分别确认主动补偿花掉一班、拒绝合奏不会被强制同步。

## 自然觉醒验收

在仓库根目录用 PowerShell 7 复现。报告仅包含独立排班模拟。

```powershell
./Tools/check.ps1
./Tools/check.ps1 awakening-report | Set-Content -Encoding utf8NoBOM "$env:TEMP/awakening.txt"
python Tools/chronicle.py "$env:TEMP/awakening.txt" "$env:TEMP/awakening.html"
```

种子 17 的十二轮应有 588 次个人行动，29 人次觉醒，16 人次成功使用能力。每轮首次使用必须晚于觉醒结算，未使用仍带走个人经历。另看 AwakeningTests 的固定边界。下节仅回放旧 D23。

## 十轮无人干预

按[第九批](npc.md)复验。逐轮对读「达成」「回望」与下一轮「醒来」。第五轮唐见微有机会但未留下，第六轮许观山试探失败。对照组仅路遥记得时他完成 8/11，双方都记得时完成 11/11。验收覆盖逻辑，Unity 启动仍只验证夜桥。

## 真人验收

三位没看过解法的玩家中，至少两人能预测一组新变体并解释结果。记录首次误解、尝试的行动和改变决定的依据。M3 另按[渡口试演](transfer.md)验证。自动化通过不等于这两轮真人测试通过。

## 渡口 E1 / E2

运行 `./Tools/check.ps1`。ErrandTests 覆盖 837 组时序组合、反向注册、三层委托、私约、撤回、时限和局部信息。运行 `./Tools/check.ps1 event-report` 与 [17 组记录](event-trace.txt) 对照。[离线回放](event-report.html) 内的 trace 是同一文本的 JSON 字符串，更新时同步替换。此项不包含 Unity 实机验收。

## 七日预约 E2.5 至 E2.7

运行 `./Tools/check.ps1 campaign-report` 对照[十组日志](campaign-trace.txt)。`./Tools/check.ps1` 内 CampaignTests 检查七个人 × 两阶段 × 128 种日期组合、顺序置换、登记证据与私人反应。回放 HTML 内 trace 使用同一日志的 JSON 字符串。未做 Unity 实机验收。

## E2.8 至 E2.12

运行 `./Tools/check.ps1 loop-report`，对照[完整日志](loop-trace.txt)。`./Tools/check.ps1` 覆盖单次示警、重复示警、128 组连续三轮的干预日历与记忆断链。回放中 trace 是同一日志的 JSON 字符串。结果与未验证范围见[说明](loop-plans.md)。

## E2.13–17

运行 `./Tools/check.ps1 district-report` 对照[50 轮轨迹](district-trace.txt)。完整检查包括三类资源各 128 种日期组合，目标替换、逆向推理和关闭机制的反例。详见[边界](district.md)。

## E2.18–22

运行 `./Tools/check.ps1 intrigue-report` 对照[完整记录](intrigue-trace.txt)。完整回归包含 32 组开关组合，每组四轮。[验收边界](intrigue.md)

## R0 复现

在仓库根目录用 pwsh 运行 ./Tools/check.ps1，另跑 ./Tools/Foundation/check.ps1。后者分编逻辑、视图，再用独立探针比对 41 组轨迹，差异报告第一组、轮、字段。-Baseline 仅用于 R0 提交，需切到独立 R0 副本。R0 实测 531 项旧检查通过，无输入第 2 轮第 2 天次单未记日，第 3 天冲突，383 个异常日。默认门禁此时必须失败。历史 CSV 只用作预期值，ms 不比较。Unity 验收与逻辑分层，未改场景。


## R1 验收

ShiftChecks 检查 R2 D2/D3 两日分别结账、重复交件和双整班拒绝、跨日保留及轮回清空。546 项通过。默认 ./Tools/Foundation/check.ps1 的 12040 日零异常，原 1720 行除计时与预期修复的 bad 外全部相符。R0 失败基准使用 e547326 的独立副本。


## R2 验收

pwsh 下依次运行 ./Tools/check.ps1 和 ./Tools/Foundation/check.ps1。557 项检查通过。ExchangeChecks 覆盖方向、旁人隔离、伪造文本、沉睡与恢复、12 轮日记改写。探针只在测试层保留冻结中文判断，每日末比较 7 × 6 个有向关系的四项旧读法和结构化读法，共 2,022,720 次相符。41 组、1720 轮、12040 日，工时报警 0，门禁逐轮通过。没有更改 Unity 场景，本次未复跑客户端。


## R3.1 验收范围

运行 ./Tools/check.ps1 中的 ClockChecks 与 ./Tools/Foundation/check.ps1。分别在站内和街区模式检查分钟推进、跳时、在途存取、午夜结算、撤单后票据、过期前一刻与同刻、每日预约、命令去重、损坏记录和完整七日移动记录。两模式各枚举 18 个发起时刻，逐分钟重建并比较后续。原审计的 41 组验证独立旧排程未漂移，不代表新入口全世界已统一。未改 Unity 场景或复跑客户端。


## R3.2 验收

运行 ./Tools/check.ps1 与 ./Tools/Foundation/check.ps1。647 项通过。ClockChecks 使用真实委托接口复现午夜在途、提前撤回、事后撤回、次日释放与读档重建。两种排程中梁素琴无委托时在本地出工，在途时只占渡口班次。另构造 128 种七人子集，逐日轮换，两种排程共 1792 个日结，检查重复占班、日程一致性、库存与能力。此项证明排他规则覆盖七人，不代表每人都已自然接到渡口工作。原 41 组 1720 轮 12040 日零异常。未修改引擎，未复跑 Unity。


## R3.3 复核

ResourceChecks 覆盖最后一席竞争、他人释放、倒序与重复提交、撤销后复用、六人加工作席与七人让座、跨地库存隔离、补给及重置。GameSession 通过召回、让座、发车前后各一分钟和同刻到达，比较跳时与重放。ClockChecks 要求每份非法记录都失败。./Tools/check.ps1 和 ./Tools/Foundation/check.ps1 分别检查完整回归与冻结对照。未改 Unity 场景、未复跑客户端。

## R3 整体复核

按 docs/audit/roadmap.md 的 R3 范围，已迁入的 GameSession 路径通过。运行以下 PowerShell 命令。

```powershell
./Tools/check.ps1
./Tools/Foundation/check.ps1
./Tools/Storage/check.ps1
./Tools/Storage/check.ps1 -Mono "D:/Unity/Hub/Editor/2022.3.62f3/Editor/Data/MonoBleedingEdge/bin/mono.exe"
```

- R3.1–3.3 重跑时钟、核票窗口、跨日排他、库存和座位守恒，连同新增检查共 686 项通过。冻结对照 41 组、1720 轮、12040 日通过。冻结对照不计作读档样本。
- R3.4 在第一日为七人分别写入无法从输入重放生成的私人判断、见闻、日记及 42 个方向的愧疚值。街区另查七份计划、未关闭信件和双方身份。正常开局第 3 天复制后独立推进，接着第 2–6 轮逐日重载。旧格式导入、截断、改动和版本拒绝均通过。
- R3.5 单独编译模拟程序集。基线进程跳时连续推进，退出后另一个进程逐分钟前进，核对完整存档文本。每轮在午夜、移动途中、第 3 天和第 7 天直接加载基线档，继续核对。两种排程各有无人干预与主动干预路线，每条 12 轮，每轮 13 点。干预交替撤单和转交，另测移动、街区接受协助与站内拒绝。Windows .NET 和 Unity 2022 自带 Mono 各通过 624 点、192 次续读。另验首次创建、替换备份、损坏拒写和临时文件清理。
- 曾复现 Mono 站内无人干预第 3 轮开局差 4 字节。Chapter.Exchanges 的空数组共享导致编号变化，现统一编码空数组，仍逐字比较。两种运行时各自写读，未测跨运行时互读。
- 实际 Unity 2022.3.62f3 在临时副本初始化时报告无有效许可证。RuntimeChecks 已加入续跑断言，编辑器编译、构建与实机未验。尚无玩家存档菜单。现有路径通过不代表全部场景迁移、无限轮次、断电安全、V16 全开局可解或 R4 记忆资格正确。

## R4 整体复核

继续使用 R3 四条命令。Foundation 先对照原 runs.csv，再独立运行当前逻辑。新轨迹验证资源、日程、记忆资格和交涉记录，并逐一比较第一轮轨迹。不能将新旧轨迹差异解释成同版本读档差异。详见 [R4 验收记录](r4-verification.md)。

## R4.5 · 人物成长

R4.5 复用 R3 的四条验收命令。Foundation 会依次运行冻结、R4 和当前规则。[逐人结果、迁移与边界](r45-growth.md)。

## R4.6–R4.7 · 南洄七人

运行 ./Tools/check.ps1 canon 复现三轮。跨进程检查扩展到每运行时 936 点，Unity 编辑器另验。 见[人物档案与验收](r47-biographies.md)。

## F1 · [江湾站三维单局](jiangwan.md)

执行 Tools/jiangwan.ps1 Build 和 Review。验收 Windows 玩家、实际渲染、输入与裁定，区分脚本模拟和真人体验。
