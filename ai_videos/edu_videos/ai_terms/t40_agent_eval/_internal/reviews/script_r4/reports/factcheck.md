---
worker_id: engteach
stage: 2
role: validator
status: complete
level: script
work_unit_id: t40_agent_eval_script_r4
confidence: high
---

# 事实核查 · 第四轮

核过本轮 24 句中英文、claims.json、research.md、scenes/data.py 和三份原文。材料未提供独立的画面文字清单或渲染结果，故只核到讲稿、段标题与实验数据。下表的“留”表示原句可用。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 留。模拟记录二返回 200，终态正确，综合失败。数据库为故事设定，代码用字典。 | 原句保留。 |
| l02 | 双语 | 记录 | 留。两位参会人都在发送记录中。手机响起是情境演绎，实验没有实际触达。 | 原句保留。 |
| l03 | 双语 | 建议 | 选接口、传参数也能由固定规则完成。尽早指明模型在做决策。 | 这个助手让 AI 模型自己选工具、填参数。我们叫它智能体。 / In this assistant, an AI model chooses the tool and its arguments. We call that an AI agent. 保留单测句。 |
| l04 | 双语 | 记录 | 留。任务、预定验收条件、重复尝试和逐次评分符合本文采用的评测设计。 | 原句保留。 |
| l05 | 双语 | 记录 | 留。run 每次复制 INITIAL 并新建 sent 列表。 | 原句保留。 |
| l06 | 双语 | 记录 | 留。目标副本只改键 17 下的 hour。整表判等，额外会议会失败。 | 中文可说“编号为 17 的会议”。 |
| l07 | 双语 | 建议 | 代码无撤回操作。撤回后能否检出取决于原发送事件是否保留。 | 第二条，本轮发送记录必须为空。如果发送记录只追加，哪怕后来撤回，也能查到那次发送。 / The send log must be empty for this run. With an append-only log, even a retracted alert leaves a record. |
| l08 | 双语 | 记录 | 留。这里举两条假设路径。脚本预置 ID，评分器不查路径，未实现列举工具。 | 可加“已知会议编号时” / “if it already knows the ID”。 |
| l09 | 双语 | 记录 | 留。两条故意构造的错误记录，三条 reply 均为 Done。 | 原句保留。 |
| l10 | 双语 | 建议 | 英文 an alert 易被读作一次发送。第二条实际按收件人记录两次。 | On run one, nothing changes. Run two moves the meeting but sends alerts to both guests. Run three moves it without sending a thing. |
| l11 | 双语 | 记录 | 留。按回复、日历、日历与收件人联合判定分别过 3、2、1 条。最后一项不判断回复。 | 原句保留。 |
| l12 | 双语 | 记录 | 留。分母固定为三条合成记录，未把三分之一解释成真实模型概率。 | 原句保留。 |
| l13 | 双语 | 建议 | 摘要支持数据库核对。论文 Reward 一节还核对回复是否包含必要信息，避免让观众误以为只有数据库判分。 | 在 τ-bench 里，另一个模型扮演顾客。对话结束后，其中一项检查是把数据库终态和事先标好的目标比对。 / In τ-bench, another model plays the customer. One check compares the final database with a target state labeled in advance. |
| l14 | 双语 | 建议 | 论文后的“第二次”缺少案例归属。完整轨迹还含模型输出和最终答复。 | 回到我们的第二条模拟记录。把请求、工具调用和返回值，还有助手的答复按顺序串起来，就是这次的执行轨迹。 / Back to our second simulated run. The request, tool calls, results and replies in order make up the trace. |
| l15 | 双语 | 必改 | “助手只传了”把工具入口的证据当成了独立观测到的助手行为。replay("omit", False) 直接构造调用，未运行模型，不能据此判定模型漏传。 | 第二条模拟记录里，接口收到的只有会议编号和新时间。我们这个接口没收到通知开关，就会默认发送。 / In our second simulation, the API received only a meeting ID and a new time. Our fake service sends alerts by default when that flag is missing. |
| l16 | 双语 | 记录 | 留。“如果”明确是假设故障。当前代码显式 False 时不会发送。 | 原句保留。 |
| l17 | 双语 | 记录 | 留。静音策略对不许通知的题通过。 | 原句保留。 |
| l18 | 双语 | 记录 | 留。旧版和静音版各过一题，成功集合互斥。 | 原句保留。 |
| l19 | 双语 | 记录 | 留。布尔值来自预设输入，透传两题都过，未测试自然语言理解。 | 原句保留。 |
| l20 | 双语 | 记录 | 留。清楚区分传参测试与真实模型决策。 | 原句保留。 |
| l21 | 双语 | 记录 | 留。脱敏失败样本与正反例是设计建议，未声称实验采集线上数据。 | 原句保留。 |
| l22 | 双语 | 记录 | 留。人工校准有出处，单列误发是本例要求。 | 原句保留。 |
| l23 | 双语 | 记录 | 留。持续回归及独立验收样本均有依据。 | 原句保留。 |
| l24 | 双语 | 记录 | 留。邮件是迁移练习，未宣称执行。查日志沿用 l05–07 中每次发送均被记录的假设。 | 原句保留。 |

## 证据与登记

- **demo**。以 runpy 载入 [实验代码](../../../../scenes/data.py) 并调用 experiment()，未触发主程序写文件。三个分子依次为 3、2、1，分母均为 3。两题按“禁止通知、要求通知”排序，omit 为失败、通过，mute 为通过、失败，forward 为通过、通过。六个负控断言均通过。l07 撤回、l08 查列表、l16 反事实故障、l24 邮件是推演，建议在 demo.note 另写“上述场景未由脚本运行”。
- **eval**。[Anthropic 的评测指南](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) 术语段与所录试次引文相符，明确试次、完整轨迹和环境结果的区别。步骤 4、5 支持环境隔离与避免过度约束路径。
- **tau**。[Yao 等，2024，摘要](https://arxiv.org/abs/2406.12045) 与所录数据库终态引文一致。[论文正文 Reward](https://arxiv.org/html/2406.12045v1) 补充了回答内容这一条件。片中未引用论文成绩，日历案例属于本期演示。
- **design**。[OpenAI 评测实践](https://developers.openai.com/api/docs/guides/evaluation-best-practices) 关于人工反馈校准的引文逐字相符，示例使用留出集。讲稿中的单项风险与本题假设已在登记中区分。
- 四组 lines 的并集覆盖 l01–24。未发现漏登的实测数字、研究结果或直接引语。三处英文摘录均能在原文找到，双语正文均为转述，未发现数量、单位或因果方向翻译错误。

## 最重要的 3 条

1. l15 将归因限定在已记录的接口入参。
2. l07 明示发送事件必须保留。
3. l13–14 区分论文检查项与本期模拟记录。

## 做得好的、别改掉的

1. 先标模拟，再报数字。
2. 分清两组实验和各自的分母。
3. 明说两题通过只验证传参逻辑。
