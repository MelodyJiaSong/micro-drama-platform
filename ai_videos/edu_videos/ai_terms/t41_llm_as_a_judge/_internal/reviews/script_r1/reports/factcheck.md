---
worker_id: teach304
stage: script_r1
role: validator
level: factcheck
work_unit_id: t41_llm_as_a_judge
status: complete
blockers: ["l09"]
confidence: high
---

# 事实核查

审的是本轮讲稿，SHA-256 为 `958BCC73799A4D52D9AD093D45A8BCDD741C49CB29A9344F111FCC0CC38525EC`。核了五条登记、研究笔记、演示源码和公开原文。材料不含成片画面，无法核对实拍或渲染后的屏幕文字。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l04 | zh | 建议 | 单条合格判断是一种用法。目前中文定义容易限定为二选一，英文 evaluate 范围较准确。 | 「让大语言模型按给定的标准评价回答，就叫大模型当裁判，英文叫 LLM as a Judge。咱们先让它判一条通报合不合格。」 |
| l09 | 双语 | 必改 | l08 两句均无「已经确认」或 “we’ve confirmed”。实际引自 l02。摘录教学需要明确切回哪版稿件。 | 中「让裁判把原始记录和开头那份通报里的原话摘出来。记录写『故障原因还在查』，通报说『已经确认』。再对照原文，看看判它不通过有没有道理。」英 “Ask for quotes from the notes and the original draft. The notes say ‘still investigating.’ The opening draft says ‘We’ve confirmed.’ Check both passages to see if they justify the verdict.” |
| l15 | 双语 | 建议 | 65% 准确。中文的「默认提示词」可能被听成系统自带提示。研究团队用 GPT-3.5 对各首轮问题作答两次，GPT-4 负责评。 | 中「研究团队让 GPT-3.5 给同一道题答两遍，得到一对相似的答案。按团队设计的默认提示词，当时的 GPT-4 在百分之六十五的题上，换序前后判得一致。」英 “Researchers had GPT-3.5 answer each question twice. They asked GPT-4 to judge the two similar answers using the team’s default prompt. On 65 percent of the questions, swapping the answers left the verdict unchanged.” |
| l16 | 双语 | 记录 | 口径正确。若加画面短标签，需区分换序前后判定的一致与 l13 人机的一致。 | 中「换序前后判定一致率 65%」英 “Same verdict after swapping answers · 65%” |

## 最重要的 3 条

1. l09 的引文要能在注明的版本里逐字找到。
2. l15 保留相似回答、当时模型与团队默认提示的范围。研究允许平局，旁白宜保留「判定一致」，避免窄化成「选中相同赢家」。
3. 保留 l11 的「假设」与 l12 的恒真函数，避免观众把教学演算当实测。

## 做得好的、别改掉的

1. **fixture**。直接调用 `scenes/data.py` 的 `experiment()`，得到 90/100 一致，人工判坏的 10 条中漏掉 10 条，判好的 90 条中误拦 0 条。8% 到 1% 为自编数据。l06 的八分是设问，l03 几百条为假设，无真实人工标注或服务调用。
2. **judge、order**。[Zheng 等原文第 3.1、3.3 节及表 2](https://arxiv.org/pdf/2306.05685#page=5) 支持单条评分、成对比较与本次实验口径。GPT-4 默认提示行四栏依次为 65%、30%、5%、0%。l16 区分稳定与正确，译义忠实，未推广到今天的模型或把换序当作已证实的唯一原因。
3. **criteria、calibration**。[Hamel Husain 第 3 步](https://hamel.dev/blog/posts/llm-judge/) 支持先用二元判断、写理由。[OpenAI 评测指南](https://developers.openai.com/api/docs/guides/evaluation-best-practices) 支持按人工判断校准，并举出留出样本的例子。双边逐字摘引、代码核数及转人工属于本片应用设计，没有冒充原作者的实验结论。claims 覆盖 l01–l20，未见漏登的外部事实性断言。
