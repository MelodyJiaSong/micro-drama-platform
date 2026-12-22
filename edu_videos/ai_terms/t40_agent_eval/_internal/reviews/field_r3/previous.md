# 台词审汇总：field_r2

处理状态：待处理 0 · 已改 15 · 不改 2 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=3 V2=3 V3=3 V4=2 V5=3 V6=3 R=3 | 0 | 通过 |
| voice_en | V1=3 V2=3 V3=3 V4=2 V5=3 V6=3 R=3 | 0 | 通过 |
| screen_zh | P1=1 P2=1 P3=3 P4=1 P5=3 P6=3 R=3 | 0 | 不通过 |
| screen_en | P1=1 P2=1 P3=3 P4=2 P5=3 P6=3 R=3 | 0 | 不通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | l02 | P2 | 必改 | a | Who picks the patch? / Pick one / Pass every time | The cold open compares two ways to choose an assistant. The heading asks a different question and the figure omits the A/B mapping. Save the question about the picker for l24. | Which assistant? / A with reliable selection · B for consistency |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I2 | screen_en | l10 | P2 | 必改 | a | import get_annotation | This Python statement imports a module. The narrator describes a function. A short caption avoids implying that this is the original code. | Function name · get_annotation |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I3 | screen_en | l11 | P4 | 建议 | a | Preserves order / Unwanted sort | Use matching verbs to make the difference visible. | Preserves order / Sorts tags |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I4 | screen_en | l18 | P4 | 建议 | a | Read / Diff / Test result | The events are easier to follow as parallel actions. | Read files / Edit code / Run tests |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I5 | screen_en | l19 | P1, P2 | 必改 | a | Agent test / Held-out test | The two rows form one 14-word graphic. The second test is ours, but the speaker never says it was formally held out. Group each sequence into one code token. | Agent · ABA → AB / Ours · BAB → AB |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I6 | screen_en | l22 | P2 | 建议 | a | Group failures, add a counterexample | The first phrase repeats the heading. A changed request is distinct from the counterexample used to challenge a patch on l20. | Reverse the request |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I7 | screen_en | l23 | P4 | 建议 | a | Sort requested / Keep order | The two cases should read as matching user instructions. | Sort tags / Preserve order |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I8 | screen_zh | l02 | P2 | 必改 | a | 谁来挑补丁？／挑一份、每次都过 | 开场讲两种选择标准，图上没有标哪种情形选谁。谁负责挑选是片尾要追问的问题。 | 怎么选助手？／能挑出好补丁选甲 · 三次全过选乙 |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I9 | screen_zh | l07 | P4 | 建议 | a | 应得 | 工程师更熟悉「预期」这个测试标签。 | 预期 |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I10 | screen_zh | l10 | P2 | 必改 | a | import get_annotation | 这条 Python 语句导入模块，口播说测试导入内部函数。 | 按名导入 get_annotation |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I11 | screen_zh | l12 | P4 | 必改 | a | 实跑测试，模拟补丁 | 串场「实跑」拗口，两段还容易被读成先后动作。 | 模拟补丁，真跑测试 |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I12 | screen_zh | l13 | P4 | 必改 | a | 横看一行是一题 | 「横看一行」赘余，刚转进读表时不易断句。 | 每行一道题 |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I13 | screen_zh | l18 | P4 | 建议 | a | 读文件／改动／测试结果 | 动作和结果混排，改成三个动作更容易沿箭头读。 | 读文件／改代码／跑测试 |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I14 | screen_zh | l19 | P1 | 必改 | a | 助手自测／独立验收 | 两行各 9 字，合为一图 18 字，超过 16 字。 | 自测／验收 |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I15 | screen_zh | l22 | P2 | 建议 | a | 同类归组，再加反例 | 复述标题，又易与 l20 推翻补丁的反例混淆。 | 再把要求反过来 |  | 已改：明确选择条件、改函数名示意、精简图注和串场、压缩两组标签为连续串。 |
| I16 | voice_en | l20 | V4 | 建议 | a | Run both versions several times. Until we test it, we don’t know if it helps. | The last sentence repeats the idea of testing. It could be folded into the instruction about running both versions. | We could ask the agent to find a counterexample to its own fix before submitting it. Change just that instruction. Run both versions several times to see if it helps. |  | 不改：保留两处口播。（理由：英文保留干预未经验证的提醒。中文明确模拟对象是补丁，重复一次强化实测与模拟的边界。） |
| I17 | voice_zh | l12 | V4 | 建议 | a | 我们给它们各准备了十二份模拟补丁。补丁是模拟的 | 「模拟」连续出现，可省去第一处。现有说法用于强调也成立。 | 现在给两个助手打分。我们给它们各准备了十二份补丁。补丁是模拟的，测试我们真用 Python 跑了一遍。开头那两张成绩单，就是这么来的。 |  | 不改：保留两处口播。（理由：英文保留干预未经验证的提醒。中文明确模拟对象是补丁，重复一次强化实测与模拟的边界。） |
