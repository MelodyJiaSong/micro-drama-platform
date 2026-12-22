# 台词审汇总：field_r1

处理状态：待处理 0 · 已改 21 · 不改 0 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=1 V2=1 V3=1 V4=2 V5=2 V6=3 | 0 | 不通过 |
| voice_en | V1=1 V2=1 V3=1 V4=2 V5=2 V6=3 | 0 | 不通过 |
| screen_zh | P1=0 P2=0 P3=0 P4=1 P5=0 P6=0 | 0 | 不通过 |
| screen_en | P1=0 P2=0 P3=0 P4=1 P5=0 P6=0 | 0 | 不通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | c_problem, c_experiment, c_lens, c_real, c_fix | P3, P5 | 必改 | a | Empty screenshot paths | Only the titles are supplied. Layout and reading time are unknown. | Include a screenshot and duration for each card. |  | 已改：修复脚本语法，重新抓取场景和章卡静帧，章标题改成提问。 |
| I2 | screen_en | c_lens | P4 | 必改 | a | Same score, opposite rankings | The heading skips the change in criterion between l14 and l15. The tie cannot explain the reversal on its own. | Who wins under each rule? |  | 已改：修复脚本语法，重新抓取场景和章卡静帧，章标题改成提问。 |
| I3 | screen_en | l01–l24 | P1, P2, P3, P5, P6 | 必改 | a | 0 blocks, 0 words / screen unchanged from previous line | All 24 English captures are blank. All 48 files across both languages are identical. This is a review package failure. The actual cut remains unverified. | Recapture the rendered slides and extract visible text, including chart labels. Check the scores at l01 and rows at l13 before resubmitting. |  | 已改：修复脚本语法，重新抓取场景和章卡静帧，章标题改成提问。 |
| I4 | screen_zh | c_problem、c_experiment、c_lens、c_real、c_fix | P3、P5 | 必改 | a | 截图路径均为空 | 五张章卡仅有标题，无画面及停留时间。 | 补齐五张章卡截图和时长，保留可读的标题文字供复核。 |  | 已改：修复脚本语法，重新抓取场景和章卡静帧，章标题改成提问。 |
| I5 | screen_zh | c_lens | P4 | 必改 | a | 同分，排名却反过来 | 「同分」与「反过来」之间缺少比较标准的变化。l14 和 l15 比的是两套规则。 | 换个标准，谁赢？ |  | 已改：修复脚本语法，重新抓取场景和章卡静帧，章标题改成提问。 |
| I6 | screen_zh | l01–l24 | P1、P2、P3、P5、P6 | 必改 | a | 0 块，0 字／屏幕同上一句 | 中文 24 张均为纯色空白。中英文共 48 张图字节完全相同。属送审材料缺失，不能据此判定成片空白。 | 重新提取每屏文字与图表标签并抓取实际显示帧，核对 l01 的成绩单及 l13 的表格后重送。 |  | 已改：修复脚本语法，重新抓取场景和章卡静帧，章标题改成提问。 |
| I7 | voice_en | l02 | V3 | 必改 | a | Ask which one solved more tasks three times in a row, and I’ll take B. | On first hearing, this could mean B won three rounds of a contest. Make the three tries apply to each task. | Give me three patches per task and a reliable way to pick a good one, and I’ll take A. But count only the tasks an agent got right all three times, and B wins. |  | 已改：明确挑选条件、区分三个指标，补充排序补丁是模拟，收尾复述过去发生的事。 |
| I8 | voice_en | l11 | V2, V3 | 必改 | a | That’s why I test my grader with two patches first. A different implementation that preserves the order should pass. | A listener has to identify a new tool and figure out which order a Python diagram has to preserve. The word “tags” comes too late. | So I test the code that scores the patches, too. Take our tag example. A different fix that keeps the original order should pass. The patch that sorts the tags should fail. |  | 已改：明确挑选条件、区分三个指标，补充排序补丁是模拟，收尾复述过去发生的事。 |
| I9 | voice_en | l14 | V1 | 建议 | a | A covers all four tasks. B covers just two. | “Covers” can sound like test coverage to a developer. The agents are earning points here. | Give the agent a point for each task where at least one patch passes. That’s four points for A and two for B. If we can reliably pick a passing patch, A wins. |  | 已改：明确挑选条件、区分三个指标，补充排序补丁是模拟，收尾复述过去发生的事。 |
| I10 | voice_en | l16 | V2, V4 | 必改 | a | At least once or every time? Pick one of the twelve attempts at random for each agent | The listener expects an answer to the either-or question. Instead, the narration gives a third scoring rule without signaling the change. | So far we’ve looked at three tries per task. What if we pick just one of each agent’s twelve attempts at random? Either way, it’s fifty-fifty. |  | 已改：明确挑选条件、区分三个指标，补充排序补丁是模拟，收尾复述过去发生的事。 |
| I11 | voice_en | l19 | V2, V3 | 必改 | a | Back to our simulated patch. | After “twelve simulated patches for each” in l12, the listener needs a clue about which one to recall before hearing “the first example.” | Remember the patch that sorted the tags? Suppose the agent tried only the first example. It passed. Our B, A, B test failed. What would you change first? |  | 已改：明确挑选条件、区分三个指标，补充排序补丁是模拟，收尾复述过去发生的事。 |
| I12 | voice_en | l22 | V1 | 建议 | a | Add a contrasting case to catch the agent doing more than the user asked. | “Add a contrasting case” sounds like a written assignment. Say which part to change. | Group similar mistakes. Pick one worth fixing and turn it into a task you can run again. Then change what the user asks for and see if the agent does too much. |  | 已改：明确挑选条件、区分三个指标，补充排序补丁是模拟，收尾复述过去发生的事。 |
| I13 | voice_en | l24 | V1, V5 | 必改 | a | Every task had at least one passing patch out of three | The quote reads like a results table. “Out of three” lands after the listener has had to interpret “at least one.” | Next time someone says, “We gave it three tries on each task, and it got every one right at least once,” ask them this. Who picks a working patch for the user? |  | 已改：明确挑选条件、区分三个指标，补充排序补丁是模拟，收尾复述过去发生的事。 |
| I14 | voice_zh | l02 | V1、V3、V5 | 必改 | a | 假如每题给你三份补丁，有能用的你就能挑出来，我选甲。 | 第一次听还不知道三份补丁从哪儿来，条件里又套进「有能用的」，很难在「我选甲」前理清。 | 每题给你三份补丁。只要有一份能用，你就能挑出来，那我选甲。要是比哪家能在更多题上连过三次，我选乙。 |  | 已改：补足话题衔接、打分规则及模拟范围，明确结尾仅陈述这批样本。 |
| I15 | voice_zh | l08 | V1、V2 | 必改 | a | 这次是错的也能过。 | 转场开头听成「这次是错的」，接下来的「也能过」没了主语。 | 刚才，补丁写错了，测试却过了。那反过来呢？补丁明明写对了，测试会不会判它错？ |  | 已改：补足话题衔接、打分规则及模拟范围，明确结尾仅陈述这批样本。 |
| I16 | voice_zh | l11 | V2、V3 | 必改 | a | 一份用另一种写法，顺序保留得好好的 | 上一题在讲画图，突然说顺序，得听到「偷偷排序」才猜到已换题。 | 所以，打分程序写好了，我得先试试它。就拿刚才那道去重题来说，换个写法也能保留原来的顺序，那就该过。偷偷排了序的那份，就得拦住。 |  | 已改：补足话题衔接、打分规则及模拟范围，明确结尾仅陈述这批样本。 |
| I17 | voice_zh | l12 | V1 | 建议 | a | 用 Python 真的跑了测试 | 「真的」放在 Python 后，容易听成特意强调工具。 | 现在给两个助手打分。我们给它们各准备了十二份模拟补丁。补丁是模拟的，测试我们真用 Python 跑了一遍。开头那两张成绩单，就是这么来的。 |  | 已改：补足话题衔接、打分规则及模拟范围，明确结尾仅陈述这批样本。 |
| I18 | voice_zh | l14 | V1、V3 | 建议 | a | 甲有四道，乙只有两道。要是能可靠地挑出通过的补丁，甲占优。 | 「有四道」少了过没过，「可靠地挑出」略书面。 | 三份补丁里只要有一份通过测试，这道题就算过。这样算，甲过了四道，乙只过了两道。你要是每回都能挑出过关的那份，甲就更合适。 |  | 已改：补足话题衔接、打分规则及模拟范围，明确结尾仅陈述这批样本。 |
| I19 | voice_zh | l16 | V1、V3、V4 | 必改 | a | 一个问，三次里至少能不能过一次？另一个问，能不能次次都过？ | 这段收束要靠口头对比两种算法。「至少」和「一次」中间隔着「能不能过」，听着拧巴。 | 刚才咱们先看三次里有没有一次能过，再看能不能三次全过。要是从各自的十二次里随便抽一次，两边通过的概率都是一半。 |  | 已改：补足话题衔接、打分规则及模拟范围，明确结尾仅陈述这批样本。 |
| I20 | voice_zh | l22 | V3 | 建议 | a | 再加一道相反的 | 要等下一句才知道要反过来要求助手做什么。 | 把相似的错归到一起。挑一类值得先修的，做成能重跑的题。再把要求反过来出一道，看看助手会不会多做一步。 |  | 已改：补足话题衔接、打分规则及模拟范围，明确结尾仅陈述这批样本。 |
| I21 | voice_zh | l24 | V1、V3 | 必改 | a | 这批题，每题三份补丁里至少有一份能过。 | 片尾引语连着报「批、题、份、份」，拖慢最后的反问。 | 下次有人跟你说，“每道题试三次，至少能过一次。”你就问一句，“谁来替用户挑出能用的那份？” |  | 已改：补足话题衔接、打分规则及模拟范围，明确结尾仅陈述这批样本。 |
