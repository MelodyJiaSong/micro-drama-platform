---
worker_id: engteach
stage: 2
role: validator
status: complete
level: script
work_unit_id: t40_agent_eval_script_r6
confidence: high
---

# 第六轮事实复核

核过中英 24 句、四组 claims、research.md 和 [示例程序](../../../../scenes/data.py)。**无必改。** 未提供独立画面稿，未核画面文字。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01–l04 | 双语 | 记录 | 第二条模拟记录返回 200、终态正确、综合失败。l03 配合 l20 明示模型自主选工具，符合 [Anthropic 的说明](https://www.anthropic.com/research/building-effective-agents)。l04 是一种可行评测，未声称几次就足以证明稳定。 | 保留。 |
| l05–l08 | 双语 | 记录 | 初态按轮复制，会议 17 改到 15 时。撤回、先查列表作为假设，追加日志与已知编号两个前提齐全。 | 保留。 |
| l09–l12 | 双语 | 记录 | 重跑 experiment()，三条数据按回复、终态、终态加发送记录分别过 3、2、1 条。与真实模型重复尝试分开。 | 保留。 |
| l13–l16 | 双语 | 记录 | [τ-bench 论文](https://arxiv.org/html/2406.12045v1) 的模拟用户、目标数据库核对均准确。“有一项”也容纳必要答复核查。接口缺字段触发默认发送，l16 明确假设。 | 保留。 |
| l17–l20 | 双语 | 记录 | 禁发和要求发送两题，旧版都记录 A、B，静音版都为空，各过一道。透传版分别记录空和 A、B，两题通过。l18 已改查发送日志，未宣称送达。 | 保留。 |
| l21–l24 | 双语 | 记录 | 失败用例、人工校准、回归、留出题属于设计建议。邮件是迁移练习，无额外实测主张。 | 保留。 |

## 最重要的 3 条

- l18 额外试验中，向正确的 A、B 日志再加 C，评分器判失败。程序还排除了发给其他人。
- [Anthropic 评测指南](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)、[OpenAI 评测实践](https://developers.openai.com/api/docs/guides/evaluation-best-practices) 和论文三处引文均与原文一致。四组登记覆盖全稿，未见未登记的实测数字、误译或因果夸大。
- 六项负控均通过，程序未调用真实模型或发送通知。

## 做得好的、别改掉的

保留模拟数据范围、发送日志口径与整套测试边界。
