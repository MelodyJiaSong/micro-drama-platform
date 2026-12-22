---
worker_id: teach304
stage: panel
role: validator
level: factcheck
work_unit_id: t41_llm_as_a_judge
status: complete
blockers: []
confidence: high
---

# 事实复核

复核通过，必改项已清零。依据为本轮 `panel/lines.md`，SHA-256 为 `676EF27A6E3DA78E209680CD22B4E4471B3288CD6DDB7310700E405F0A88CD08`。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l04 | zh | 建议 | 当前是合格判断的具体示例，后文另有成对比较。可用更宽的上位定义。 | 「让大语言模型按你给的标准评价回答，就叫大模型当裁判，英文叫 LLM as a Judge。咱们先让它判一条通报合不合格。」 |
| l16 | 双语 | 记录 | 一次观察不足以判定偏好，即使偏好并非每次都出现。可省去绝对频率词，直接回应系统性偏差。 | 中「只看到一次改判，还不能断定模型偏爱排第一的答案。」英 “One flip alone doesn’t establish a preference for the first answer.” |

## 最重要的 3 条

1. l09 的「故障原因还在查」「已经确认」和 “still investigating”“We’ve confirmed” 均能在新版开头找到，所指版本明确。
2. l14 还原稿件身份正确。l15 阐明研究团队默认提示、当时的 GPT-4 和相似答案，65% 表示换序一致率。l16 没有把它推成准确率，也没有把本项目转人工的做法归给论文。
3. l13 漏判分母为人工否决的十条。演示源码与首审同版，复算值 10/10 为 100%，与总体 90/100 一致可同时成立。

## 做得好的、别改掉的

1. **fixture**。l01–l03、l06、l11–l13 和 l20 中的数值均有案例或假设语境。8% 降到 1% 没有推出新版致错。预设标签和恒真函数没有冒充真实模型或人工实测。
2. **judge、order**。沿用本轮已查的 [Zheng 等原文第 3.1、3.3 节及表 2](https://arxiv.org/pdf/2306.05685#page=5)。单条判分和成对评判均有依据。相似回答由 GPT-3.5 生成，GPT-4 为裁判。默认提示行依次为 65%、30%、5%、0%。中英译义一致，保留「判定一致」可涵盖平局。
3. **criteria、calibration**。[Husain 第 3 步](https://hamel.dev/blog/posts/llm-judge/) 支持二元判断及理由。[OpenAI 评测指南](https://developers.openai.com/api/docs/guides/evaluation-best-practices) 支持人工校准并有留出样本示例。l17–l19 是应用建议。核完五条登记和二十句，未见遗漏的外部事实。未提供成片画面，未核屏幕文字。
