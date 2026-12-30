---
worker_id: edit306
stage: script
role: validator
level: bilingual
work_unit_id: t41_sql
status: complete
blockers: []
confidence: high
runtime: Codex
lines_sha256: 24ce01c2a3be249f321c8a175e7ea5d16aa9fdde90f82b5314b7a725a8023d76
learning_sha256: e8b688d6f2697ddd960da011c495dc7053175520906c023d709c1308e0957695
---

# SQL 版中英语义复核

逐句对照 20 条口播和本期学习目标。没有发现单一语言独有的必改偏差。两版在 l04 同时漏掉前文的事实，和精炼报告是同一项，合并处理。下表“记录”含已核对且可保留的句子。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 一致。两人登录、报表三人，评语同时肯定逻辑和建议改表名。 | 保留。 |
| l02 | 双语 | 记录 | 一致。都问改了指令后能找回多少漏掉的错误，并点出几百条评论的人工成本。 | 保留。 |
| l03 | 双语 | 记录 | 一致。另一个大语言模型按人定的标准逐条评，名称对应。 | 保留先解释再命名的次序。 |
| l04 | 双语 | 必改 | 共同漏点。两版都把裁判看到的评论缩成了改表名建议，和 l01、l14 直接冲突。 | 同事会先看需求单。裁判要是只看到这条评论，能知道报表该统计什么吗？ / Your teammate would open the ticket first. If the judge sees only the comment, can it tell what the dashboard should count? |
| l05 | 双语 | 记录 | 一致。当天，同一个人无论登录几次都只记一次。 | 保留。 |
| l06 | 双语 | 记录 | 一致。小林上午、下午各一次，小周一次，共三行两人。 | 保留。 |
| l07 | 双语 | 记录 | 一致。数行得三，按用户编号去重得二。 | 保留。 |
| l08 | 双语 | 记录 | 一致。断言二的结论限于给定例子，没有外推。 | 保留“刚才这个例子”与 “this example”。 |
| l09 | 双语 | 记录 | 一致。评审对象都是评论有没有向开发者解释人数偏高的原因。 | 保留。 |
| l10 | 双语 | 记录 | 一致。满分十、可能给八均为假设，理由都是建议够具体。 | 保留可能语气。 |
| l11 | en | 建议 | 轻重不一。中文明确是实际执行的输出，英文 “test results” 也可以只是一枚红叉。 | “Include the ticket, the original query, the three rows, the actual counts from running the queries, and the assistant’s comment.” 中文保留。 |
| l12 | 双语 | 记录 | 一致。明确 rubric 针对这一处错误的解释，未扩大到整条评审质量。 | 保留。 |
| l13 | en | 建议 | 轻重不一。中文把重复登录当一般情况，英文以两次为准。作为例子成立，作为评分标准容易被理解成必须明确提到两次。 | “The review must explain that repeated logins count the same person more than once, inflating the user count. Miss either point and it fails this check.” 中文保留。 |
| l14 | 双语 | 记录 | 一致。都是预期的判定，未称已运行模型。引用原句对应，多算一人对应。 | 保留“期望”和 “we’d expect”。 |
| l15 | 双语 | 记录 | 一致。“去重”和 “deduplicate” 各自都能在下一句原样找到。开头没命中，恰好判对。 | 保留。 |
| l16 | 双语 | 记录 | 一致。“读反了”与忽略 “no” 都使否定去重的评论被放行。 | 保留否定词和关键词相邻的写法。 |
| l17 | en | 建议 | 漏点。两版结论一致，英文省掉了触发误拦的具体条件。单听英文需要自己回想有无关键词。 | “The keyword check rejects it because it never says ‘deduplicate.’ But it explains the bug, so the judge should pass it.” 中文保留。 |
| l18 | 双语 | 记录 | 一致。复用调试题会有成绩偏高的风险，双方都要求调试之前留出新题。 | 保留风险语气。 |
| l19 | 双语 | 记录 | 一致。材料相同、独立判定、工程师讨论分歧、分开查两类误判均齐全。 | 可在统计前补“以工程师商定的答案为准。” / “Use the engineers’ agreed verdicts as your reference.” |
| l20 | 双语 | 记录 | 一致。比较同题上的新旧助手。测试核计数，裁判查对多算一人的解释。 | 保留。 |

## 最重要的 3 条

1. l04 的问题两版共有。评论可见，需求不可见。删去“只看到建议”即可。
2. l11 英文点出实际跑出的数，l13 英文让标准覆盖多次登录，能让两版工程师拿到同样的判据。
3. l17 英文把“没写关键词”和“被误拦”直接连起来，和 l16 形成完整对照。

## 做得好的、别改掉的

- **g1** 两版 l02–l06 都讲了人工成本与需求信息差。结合 l07–l09，观众有依据回答下载人数变下载次数、谁查返回行数两道迁移题。
- **g2** 两版 l11–l14 都有证据清单、两项标准、判定和引文，可迁移到遗漏超时请求的题。l10 的八分与 l14 的不通过都保留假设语气。两版均无外部出处陈述，未把示例包装成研究结果。
- **g3** 两版 l15–l19 都展示了误放、误拦，给出留题和人工独立判定的方法，足以解释原题验收的风险。以上为稿件覆盖判断，真人理解尚未测试。
