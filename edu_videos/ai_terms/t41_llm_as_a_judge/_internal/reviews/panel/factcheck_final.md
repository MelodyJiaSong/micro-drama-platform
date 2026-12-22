---
worker_id: teach304
stage: panel_final
role: validator
level: factcheck
work_unit_id: t41_llm_as_a_judge
status: complete
blockers: []
confidence: high
---

# 事实终审

通过，无必改。审查对象为 `panel/lines.md`，SHA-256 为 `5AAEAA0CB5014EDC1735199ED6DB2679602833673E007FECA56187EB9F7FB5E5`。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l15 | zh | 建议 | 「把相似的回答两两配对」能表达成对比较，但可能让人联想到事后按相似度筛选。原文为每道首轮问题生成两份回答。 | 「研究团队让 GPT-3.5 把每道题答两遍，再请当时的 GPT-4 用团队默认的提示词评这两份相似的答案。把顺序倒过来再评，只有百分之六十五的题前后判得一样。」 |

## 最重要的 3 条

1. l10 明确程序决定是否退回，未将业务动作说成模型判定的必然后果。
2. l15 的裁判、提示词归属、相似答案、换序与 65% 均符合 [Zheng 等第 3.3 节表 2](https://arxiv.org/pdf/2306.05685#page=5)。保持「结果一样」可涵盖平局。l16 区分一致与正确，人工复核是本例选择。
3. l17 给出团队实践建议，未当作研究结论。l18 留出新样本，l19 对代码核数加了适用条件。未把少量既有错误用作上线表现的估计。

## 做得好的、别改掉的

1. **fixture**。l01–l03、l06、l11–l13、l20 为案例或假设。l09 逐字对应 l01 和 l02。演示脚本哈希未变，沿用实算结果，90/100 一致，10/10 漏判，0/90 误拦。新版英文明确为坏通报占比，未混淆通报条数与单个错误数量。
2. **judge、order**。[论文第 3.1 节](https://arxiv.org/pdf/2306.05685#page=4) 支持单条和成对评判。l14 还原稿件身份正确。表 2 的 GPT-4 默认提示行四项依次为 65%、30%、5%、0%，中英未扩大到当前所有模型。
3. **criteria、calibration**。[Husain 第 3 步](https://hamel.dev/blog/posts/llm-judge/) 支持二元判断并写理由，[OpenAI 评测指南](https://developers.openai.com/api/docs/guides/evaluation-best-practices) 支持用人工判断校准且有留出测试样本的实例。依据本轮已核原文与未变的资料，五项登记覆盖二十句，无漏登外部事实。核查范围不含渲染画面。
