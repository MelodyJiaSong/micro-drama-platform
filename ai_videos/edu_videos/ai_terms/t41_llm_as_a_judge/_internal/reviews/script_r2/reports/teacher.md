---
worker_id: teach305
stage: 2
role: validator
level: teacher
work_unit_id: t41_llm_as_a_judge_script_r2
status: complete
blockers: ["l14–l15 区分示范判定和模型实测"]
confidence: high
---

# 好老师审稿 · 第 2 轮

按工程师观众审读中英文 l01–l20。顺序符合要求。l01–l03 比较人和模型，l04–l05 把差别变成取证、列标准、独立检验三个动作，l06 起在同一订单上分别展示笼统打分和按记录审核。建议保留这个结构。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l02 | 双语 | 建议 | g1 讲到批量发送，成本差别还要观众自己推。 | 中「程序能把回复分批交给模型，省下人逐条读的时间。调用模型也要算成本。」英 “A program can send replies to the model in batches. That can save reviewers time, though the calls have a cost too.” |
| l11–l13 | 双语 | 建议 | 同一份订单快照能补齐事实，老员工还知道店规。把这两层知识拆开，观众更容易明白为何要再写标准。 | 中「现在，两边看到的是同一份订单记录。可老员工还知道店里的规矩。怎样把这条规矩写给模型？」英 “Now they’re looking at the same order record. The rep also knows the store’s policy. How do we turn that into a rule the model can apply?” |
| l14–l15 | 双语 | 必改 | 前面的九分明确是假设，此处却预设模型已经判对。示例只跑了关键词程序，观众可能带走“补上证据和标准就验证成功”的误解。 | 中「咱们期待的判定是‘不通过’。记录写着‘等待商家确认’，回复却说‘已经取消了’。就算模型这次答对了，够吗？」英 “Here’s the verdict we’d expect. Fail. The record says ‘Waiting for the seller to confirm.’ The reply says ‘your order has been canceled.’ Even if the model gets this one right, is that enough?” |
| l18 | 双语 | 建议 | q4 教了另留样例，没直接解释为什么，还漏掉用同一批题反复改提示的情况。 | 中「老拿同一批回复调提示，容易高估模型。先留一批，写标准、调提示时都别碰。等提示定了，人和模型再照同一套标准、看同样的记录，各自判。」英 “If we keep tuning on the same replies, the judge can look better than it is. Save fresh cases until the prompt and rubric are final. Then have people and the model grade independently using the same rules and records.” |
| l19 | 双语 | 建议 | “放过、拦错”能讲清错误方向，容易把标签当成实际发送动作。缺记录怎样判也可直说。 | 中「裁判只给回复打标签。记录缺了，先标‘待核实’，交给人查。材料齐全的，再看该拦的漏了多少、该过的错拦多少。」英 “The judge labels the reply. If the record is missing, flag it for human review. For the rest, count missed errors and false alarms separately.” |

## 最重要的 3 条

1. l14–l15 明说是期望结果，保留“答对一次够吗”的反问。
2. l11–l13 让观众看清订单记录给事实，店规给判断依据。
3. l18 给出保留新题的原因，等提示和标准都定下才用。

## 做得好的、别改掉的

1. **留** l01–l10。工作量对应扩展性，查订单对应信息来源，老员工拦下回复对应业务标准。l10 给人同样少的材料，直接驳倒靠身份就能补足事实的误解。l05 点出人工也会分歧。
2. **留** l06–l14 同一订单。高分和实际错误可以并存，回复时的快照决定核对时点。这个案例属于直接演示，无需另造跨领域类比。“裁判”对应按标准评价回复，边界见 l19 建议。
3. **留** l15–l17。相同状态下，含关键词的准确回复被拦，不含关键词的错误承诺被放过。这两个变体已构成显式比较，点破关键词的局限。程序只作反例，不能推断模型内部怎样判断。

## 覆盖核对

- g1 见 l01–l05、l10–l13，已讲经验、取证与规模，成本可补。g2 见 l11–l14，可逐字复核两处引文。g3 见 l18–l19，独立比较两类错误。q1 与 q3 有直接支撑，q2 能把“申请和办成”迁移到订位，q4 的解释宜补。
- l02 先写程序分批审查才命名裁判，l12 先讲各人关注点再引入 rubric，每段一个核心名词，后续叫法稳定。l20 的两个问题可复用到其他审核任务。仅审稿件与数据，未见渲染时间线，无法验证术语实际出画顺序或真人理解效果。
- 稿本 SHA-256 为 `3BF42F52E65209FD076A02C1BA12655F2B0921204C063109A3491060931DE1CA`。
