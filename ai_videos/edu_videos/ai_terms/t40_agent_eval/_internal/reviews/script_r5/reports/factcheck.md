---
worker_id: engteach
stage: 2
role: validator
status: complete
level: script
work_unit_id: t40_agent_eval_script_r5
confidence: high
---

# 第五轮事实复核

逐句复核双语讲稿和四组 claims，**无必改**。l15 只描述接口入参，已解决第四轮归因问题。未提供独立画面稿，画面文字未核。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01–l04 | 双语 | 记录 | 接口成功但整项失败成立。手机响起是情境设定，实际为模拟。任务、尝试、评分表述准确。 | 保留原句。 |
| l05–l08 | 双语 | 记录 | 每轮重置，会议 17 的 hour 改为 15，日志按次追加。撤回和查列表为假设，未宣称运行。 | 保留原句。 |
| l09–l12 | 双语 | 记录 | 三条合成记录按回复、日历、联合检查依次通过 3、2、1 条，分母始终为 3。 | 保留原句。 |
| l13 | 双语 | 记录 | 论文确有模拟顾客与终态检查。“有一项”给必要回复核查留出了位置。 | 保留原句。 |
| l14–l16 | 双语 | 记录 | 已切回自编日历。接口省略 notify 会默认发送。显式关闭仍发送是反事实排障题。 | 保留原句。 |
| l17 | 双语 | 记录 | 明示只运行参数处理代码，静音用例确实通过。 | 保留原句。 |
| l18 | 双语 | 建议 | “收到”用于描述需求，模拟器仅记录向谁发送，未测送达。建议用日志明确本例的成功标准。 | 这次要求通知所有人。发送日志里，两位参会人各出现一次，不能多也不能少。 / Now notify everyone. The send log must list both attendees exactly once, with no other entries. 保留版本对比。 |
| l19–l20 | 双语 | 记录 | 两题按禁止、要求通知排序。旧版错对，静音版对错，透传版全对。无真实模型结果。 | 保留原句。 |
| l21–l24 | 双语 | 记录 | 脱敏、验证评分器、人工校准和代表性留出题均作为建议。邮件为迁移题。 | 保留原句。 |

## 最重要的 3 条

- demo 绑定的 [实验代码](../../../../scenes/data.py) 与复跑时 SHA-256 一致，六个负控断言通过。
- tau 对照 [Yao 等的原文](https://arxiv.org/html/2406.12045v1) 摘要与 Reward 段。eval 和 design 分别核对 [Anthropic](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) 和 [OpenAI](https://developers.openai.com/api/docs/guides/evaluation-best-practices) 原文，三处引文均相符。
- 四组登记覆盖全部句号。未见漏登数据、误译或因果夸大。l18 可进一步区分发送和送达。

## 做得好的、别改掉的

保留模拟标识、论文范围限定及传参测试与模型评测的分界。
