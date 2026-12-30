# 台词审汇总：socratic_v2_r1

处理状态：待处理 0 · 已改 23 · 不改 0 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=1 V2=2 V3=1 V4=2 V5=2 V6=3 | 0 | 不通过 |
| voice_en | V1=1 V2=3 V3=1 V4=2 V5=2 V6=3 | 0 | 不通过 |
| screen_zh | P1=1 P2=1 P3=1 P4=3 P5=2 P6=3 | 0 | 不通过 |
| screen_en | P1=1 P2=1 P3=1 P4=2 P5=3 P6=3 | 0 | 不通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | l08 / s3 | P2, P3 | 建议 | a | 50 questions, 30 matchups | This can sound like 30 matchups in total, although the narration specifies 30 per question; “matchups” also departs from “answer pairs” below. | 50 questions × 30 answer pairs |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I2 | screen_en | l09 / s3 | P2, P3 | 必改 | a | Round 1 A \ | B; Round 2 B \ | A |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I3 | screen_en | l15 / s4 | P2 | 必改 | a | Conflict ≠ error rate | The narration distinguishes a “conflict rate” from an error rate. Dropping the first “rate” makes the on-screen comparison imprecise. | Conflict rate ≠ error rate |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I4 | screen_en | l18 / s5 | P4 | 建议 | a | First-position rate is not accuracy | “First-position rate” leaves the measured event unstated; the preceding screen and narration specifically concern wins. | First-position win rate is not accuracy |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I5 | screen_en | l23 / s6 | P2 | 建议 | a | Math: answers · Code: tests | “Answers” loses the narration’s crucial “reference answers” and is less precise as a validation instruction. | Math: reference answers · Code: tests |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I6 | screen_en | l25 / s7 outro | P1, P2, P3 | 必改 | a | Same verdict after a swap? / Also ask: does the verdict survive a swap? | The strict outro asks the same question twice, and the second card is a full narration-style sentence rather than an outline. | One question to keep / Not just: who won? / Same verdict after swap? |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I7 | screen_zh | c_experiment | P2、P3 | 必改 | a | 同一答案，评两次 | 实验对象是同一组两份回答，「同一答案」易误读成单份答案，也与内屏持续使用的「回答」不一致；章名须从严修正。 | 同组回答，再评 |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I8 | screen_zh | l18 | P2、P3 | 建议 | a | 首位选择率 ≠ 正确率 | 口播未使用「首位选择率」，上一屏已用「首位获胜」；同一指标换名增加理解成本，宜沿用已经建立的说法。 | 首位获胜 ≠ 判得对 |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I9 | screen_zh | l25 | P1、P2 | 必改 | a | 换顺序，还这么判吗？／别只问：谁赢？／还要问：换序后呢？ | 三块近乎复写结尾口播，且大标题与两张卡片反复表达同一问，观众需同时听相同的话、读相同的句子；应只留检索结构。 | 换序复检／胜负／换序后的胜负 |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I10 | voice_en | l11a | V3 | 必改 | a | The second run has three errors. | After “use only the first round” in `l08a`, “the second run” can sound like a second round rather than the reversed-order run. The referent should be explicit. | The run with the answers in reverse order has three errors. |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I11 | voice_en | l15b | V1, V3 | 建议 | a | These judgment records include neither human preferences nor objective labels, so we cannot call the 84.4 percent accuracy. | “Include neither … nor objective labels” is formal and technical, and “call the 84.4 percent accuracy” is awkward rather than conversational. | These records don’t include human preferences or objective answers, so we can’t treat that 84.4 percent as an accuracy score. |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I12 | voice_en | l16a | V1, V4 | 建议 | a | Now let’s use those same pairs to count individual judgments, not answer pairs. | “Pairs … not answer pairs” is a clunky, repetitive contrast; the intended shift is simply from pair-level to judgment-level counting. | Now let’s count each judgment separately instead of counting answer pairs. |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I13 | voice_en | l18c | V1 | 建议 | a | We don’t know why, whether chance explains the gap, or whether other models do the same thing. | “We don’t know why” lacks a clear event to attach to, making the three-part coordination sound clipped and slightly unpolished. | We don’t know why this happens, whether chance explains the gap, or whether other models do the same thing. |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I14 | voice_en | l23a | V1, V3, V5 | 必改 | a | Customer-service replies may have no single right answer, so have people review real cases held out during development for bad approvals and rejections. | This is a dense written sentence. “Held out during development for bad approvals and rejections” momentarily sounds as though the cases were held out for those failures, and “held out” is unexplained jargon for the target listener. | Customer-service replies may have no single right answer, so set aside some real cases during development. Then have people check whether the judge approved or rejected those cases correctly. |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I15 | voice_en | l24a | V1, V3 | 建议 | a | Repeat the audit whenever you change the model, prompt, or scoring rules, or when the question types or data distribution change. | The long double condition is written-style, and “data distribution” is unexplained jargon for a listener without a machine-learning background. | Repeat the audit if you change the model, prompt, or scoring rules, or if you start seeing different kinds of questions or data. |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I16 | voice_zh | l10 | 记录里的甲、乙只表示位置，模型一、模型二才固定不变。比较两场结果前，先确认赢的到底是哪个模型。 | 记录 | a | 自然；「固定不变」承前能指到模型身份。 |  | l11 |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I17 | voice_zh | l11 | V1、V4 | 建议 | a | 第二种顺序里有三条记录报错，对应的三组不纳入后续计算。排除后，还剩一千四百九十七组完整记录。报错数量会单独报告，原始记录不能直接删掉。 | 「不纳入」与「排除」重复；三条已经报出，「报错数量会单独报告」显得像补一句流程承诺，「不能直接删掉」也偏生硬。 | 换成第二种顺序时，有三条记录报错，这三组不算进后面的结果，还剩一千四百九十七组完整记录。报错的三组单独记下来，原始记录也保留。 |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I18 | voice_zh | 章节卡（l12 前） | V2 | 必改 | a | 换个顺序，多少判决变了？ | 「多少判决」是书面名词搭配，和前后自然问法不齐；章节卡按从严标准处理。 | 换个顺序，多少组结果变了？ |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I19 | voice_zh | l14 | V1 | 建议 | a | 平局变成某方获胜，也算冲突。两场都平局，才算一致。 | 「某方」是书面词，口头会直接说「有一方赢了」。 | 一场平局、另一场有一方获胜，也算冲突；两场都平局，才算一致。 |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I20 | voice_zh | l18 | V1、V5 | 建议 | a | 百分之五十四点六，只说明模型多少次选了排在前面的回答，不代表这些回答更好，更不是判对的比例。为什么会这样、是不是碰巧、其他模型是否也这样，都还不能确定。 | 后半句把三个问题压成一排，尤其「其他模型是否也这样」偏书面，像列研究问题。 | 百分之五十四点六，只说明模型更常选排在前面的回答，不代表这些回答更好，更不是判对的比例。现在还不知道原因，也可能只是碰巧。换成别的模型还会不会这样，也得另外检查。 |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I21 | voice_zh | l19 | V1、V3 | 必改 | a | 两次都选同一个回答，也可能两次都选错。所以，想让评判结果自动通过，得先留一些题让人检查，或者用客观测试，确认它到底判得对不对。 | 「评判结果自动通过」像把流程术语直接搬进句子，听不出是回答被放行还是结果被采用。 | 两次都选同一个回答，也可能两次都选错。所以，想让模型评完就自动放行，得先留一些题让人检查，或者用客观测试确认它到底判得对不对。 |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I22 | voice_zh | l23 | V1、V3、V5 | 必改 | a | 比如客服回答没有唯一标准答案，就留一些开发时没拿去调裁判、又接近真实对话的题，让人检查错放和错拦。数学题能核对答案，代码能跑测试，就再用这些办法核对。 | 「开发时没拿去调裁判、又接近真实对话」两个长定语挤在「题」前；「调裁判」「错放和错拦」都需观众自行解码，一遍听容易断。 | 比如客服回答没有唯一标准答案，那就另外留一些接近真实对话的题。这些题在开发时不能拿来调整裁判，要交给人工检查：不该通过的有没有被放行，该通过的有没有被拦下。数学题可以核对答案，代码可以跑测试，再用这些办法检查裁判判得对不对。 |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
| I23 | voice_zh | l24 | V1、V3、V5 | 必改 | a | 以后只要换了模型、提示词或评分规则，或者题目类型、数据分布变了，就重新检查一遍，旧结果不能直接套用。 | 两类条件连续堆叠；「数据分布」是未解释的专业词，普通观众难以当场换成具体画面。 | 以后只要换了模型、提示词或评分规则，或者题目的类型和构成变了，就得重新检查一遍，别直接套用旧结果。 |  | 已改：完成身份术语、反向顺序、未解析记录、自然口播、双语限定语、片尾与屏幕同步修复；待 r2 复核。 |
