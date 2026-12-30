---
worker_id: edit304
stage: script_r1
role: validator
level: script
work_unit_id: t41_llm_as_a_judge
status: complete
blockers: ["l14–l16 缺少按答案身份复核换序结果的示范，影响 g3、q4"]
confidence: high
---

# 双语语义审查

核对本轮 lines.md（958BCC73）与 learning.json（D08CC9D6）。以下仅比较两版传达的意思与学习目标。原研究全文不在本次材料中，出处核对限于两版所述信息。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 一致。值班、回滚、8% 降至 1%、原因未明均在。 | 保留。 |
| l02 | en | 建议 | 轻重不一。outage 容易让人理解为服务中断，中文「故障」和错误率升高未说明中断。 | “We’ve confirmed that the new release caused the incident.” |
| l03 | 双语 | 记录 | 一致。几百条和 hundreds 都是设问，未当作实测。 | 保留。 |
| l04 | 双语 | 记录 | 一致。给定标准、评价回答、方法名称均在。 | 保留。 |
| l05 | 双语 | 记录 | 一致。原始记录、草稿和缺少标准的疑问相同。 | 保留。 |
| l06 | 双语 | 记录 | 一致。8/10 都无法区分文笔与事实核查。 | 保留。 |
| l07 | 双语 | 记录 | 一致。rubric 和唯一检查点对应，均关注未证实的归因。 | 保留。 |
| l08 | en | 建议 | 轻重不一。因果与时间先后、通过与否均对应，outage 与 l02 同处需统一。 | “The new release caused the incident.” |
| l09 | 双语 | 记录 | 一致。两处引文与原文的关键信息对应，足以让人复核。 | 保留。 |
| l10 | 双语 | 记录 | 一致。标准、判定与程序退回分别对应 rubric、verdict、code。 | 保留。 |
| l11 | 双语 | 记录 | 一致。假设共 100 条，人工通过 90 条，发现问题 10 条。 | 保留。 |
| l12 | 双语 | 记录 | 一致。一行代码、全放行、猜一致次数齐全。 | 保留。 |
| l13 | 双语 | 建议 | 一致。两版均给出 90 次和漏掉 10 条，q3 的分母可说透。 | 人工判有问题的十条，它漏掉了十条。十除以十，漏判率百分之百。 / The reviewer flagged ten updates and the judge missed all ten. That’s ten out of ten, a hundred percent miss rate. |
| l14 | 双语 | 必改 | 共同漏点。两版都只教交换顺序，缺少认出答案、识别翻转和复核的示例，g3、q4 受影响。 | 甲排第一，裁判选了甲。换位后又选第一，选的就成了乙。遇到这种翻转，先请人复核。一次还看不出它是不是总爱选第一。 / A comes first and wins. Swap the drafts and the first one wins again. Now B wins. Flag that switch for human review. One switch can’t establish a pattern. |
| l15 | en | 建议 | 轻重不一。研究团队、相似答案对、GPT-4、默认提示词、65% 一致。英文未明说「当时的」，中文「很多对」英文只说 pairs。 | One team tested many pairs of very similar answers. They used the version of GPT-4 available at the time and their default prompt. When they swapped the answers, the judgments stayed consistent just sixty-five percent of the time. |
| l16 | en | 建议 | 漏点。两版均区分一致和正确。independent check 没有点明中文的另一位核对者。 | To check whether the choice was right, ask another person to review it independently. |
| l17 | 双语 | 记录 | 一致。真实错例、移除敏感信息、业务人员判断和用分歧修订规则齐全。 | 保留。 |
| l18 | 双语 | 记录 | 一致。未用于改标准的样例、人和模型独立判、两类错误均在。 | 保留。 |
| l19 | 双语 | 记录 | 一致。能用代码时查数字，模型看猜测与事实，证据不符交人。 | 保留。 |
| l20 | 双语 | 记录 | 一致。回滚后 8% 降至 1%，保留调查状态，均邀请观众判断。 | 保留。 |

| 目标 | 中文 | English |
|---|---|---|
| g1 | l07–10 可按标准、判定、处置复述，能迁移到 q1、q2。 | l07–10 对应三个概念与示例，可达成。 |
| g2 | l09 给出记录与通报的冲突原话，可达成。 | still investigating 和 we’ve confirmed 可直接对照，可达成。 |
| g3 | l13 展示漏判，l14–16 提到换序，未示范 q4 的判法。部分达成。 | 同样能找出十条漏判，缺少把位置还原为答案的操作。部分达成。 |

两版均以研究团队概称来源，没有给出不同论文名或作者。未发现事实数字互相矛盾。以上为文本覆盖判断，未做真人测验。

## 最重要的 3 条

1. 补两次选第一却换了答案的例子，并交代本例如何复核。
2. 用 incident 统一英文的事故范围。
3. 英文 l15–16 补明当时版本与人工核对。

## 做得好的、别改掉的

- 两版均保留初始通报与修订通报的数字。
- l09 都让观众直接比较证据。
- l16 两版都提醒观众，选得稳定仍要核对选得对不对。
