---
worker_id: edit306
stage: script
role: validator
level: editor
work_unit_id: t41_sql
status: complete
blockers: []
confidence: high
runtime: Codex
lines_sha256: 24ce01c2a3be249f321c8a175e7ea5d16aa9fdde90f82b5314b7a725a8023d76
learning_sha256: e8b688d6f2697ddd960da011c495dc7053175520906c023d709c1308e0957695
---

# SQL 版讲稿精炼复核

按有工程经验、未必学过 AI 的观众审读。全片 20 条均有作用，可删的是局部复述。l04 有一处事实矛盾，两版都要修。下表“记录”含核对后建议保留的句子。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 必需。两人变三人，助手还说逻辑正确，开头就能参与打分。 | 保留原评语，方便 l14 回引。 |
| l02 | 双语 | 建议 | 必需。每改一次、每改一次就得读，重复强调批量成本。提示词对初学者也可以说得更直接。 | 假设你在开发这款助手。每改一次给它的指令，你都想知道，原来漏掉的错误，现在能抓住几个？总不能老让同事重读几百条评论吧？ / You’re building this assistant. You change its instructions. How many bugs does it catch now that it missed before? That could mean hundreds of reviews for your team to read all over again. |
| l03 | 双语 | 建议 | 必需。先出现“大语言模型”，定义仍要求观众懂这个术语。 | 你可以让另一个 AI 按你定的标准，逐条给评论打分。让大语言模型来做这件事，就叫大模型当裁判，英文叫 LLM as a Judge。 / Another AI can grade each review using criteria you set. When a large language model does that job, we call it an LLM judge. |
| l04 | 双语 | 必改 | 必需。中间一句可删。评论还包含“逻辑正确”，只看到改表名的说法和 l01、l14 冲突。 | 同事会先看需求单。裁判要是只看到这条评论，能知道报表该统计什么吗？ / Your teammate would open the ticket first. If the judge sees only the comment, can it tell what the dashboard should count? |
| l05 | 双语 | 记录 | 必需。需求决定重复登录如何处理，承接上一问。 | 保留“只算一个人”。 |
| l06 | 双语 | 记录 | 必需。三次登录可以心算，结尾压成“三行记录，两个人”有助于核对。 | 保留。 |
| l07 | 双语 | 记录 | 必需。按行计数、按用户计数分别落在短句中，三个和两个清楚。 | 保留。 |
| l08 | 双语 | 建议 | 有帮助。中文尾句“查……这就够验证”拗口。 | 写个单元测试，断言结果等于二，不就行了吗？对。这个例子里，测试就能告诉你，人数算对了没有。 / Why not just assert that the result is two? That works. The test tells you whether the query got this case right. |
| l09 | 双语 | 建议 | 必需。第一句可删，l02 已交代身份，直接换评测对象。 | 可助手写的评论呢？它有没有讲清楚，为什么多算了一个人？ / What about the assistant’s review? Does it explain why the count is one too high? |
| l10 | 双语 | 记录 | 有帮助。八分的假想例子说明了泛泛打分的局限。 | 保留“可能”和 “might”。 |
| l11 | 双语 | 记录 | 必需。五项输入各有用途，清单念完后要留停顿。 | 保留，分两拍读材料和评论。 |
| l12 | 双语 | 记录 | 必需。先说怎么判通过，再引入 rubric，和 l09 的问题分工清楚。 | 保留。 |
| l13 | 双语 | 记录 | 必需。原因和影响同属一个判据，末句交代两项缺一不可。 | 保留，读完重复计数后稍停。 |
| l14 | 双语 | 建议 | 必需。第二次“逻辑正确”和末句“这就是……理由”可删。用同样时间把引文与两项判据连起来。 | 拿开头那条试试。咱们希望裁判这么判。“不通过。助手说‘逻辑正确’，没指出同一个人被重复计算，也没说这会让人数偏高。” / Here’s the verdict we’d expect. “Fail. The review says ‘The logic is correct.’ It never explains that repeat logins count the same person more than once and inflate the total.” |
| l15 | 双语 | 记录 | 有帮助。说明简陋的关键词检查也能过第一关，为两条反例设问。 | 保留问句。 |
| l16 | 双语 | 建议 | 必需。用“读反了”形容关键词检查，容易让人误以为代码会读懂意思。 | 代码只找“去重”两个字。前面明明有个“不用”，它也放行了。 / The check looks for “deduplicate.” It passes the review even though it says “no need to deduplicate.” |
| l17 | 双语 | 记录 | 必需。把误拦和上一条的误放放在同一段 SQL 上，刚好互证。 | 保留。 |
| l18 | 双语 | 记录 | 必需。先讲重复用题的风险，再给出留题的时点，因果完整。 | 保留“动手改之前”。 |
| l19 | 双语 | 建议 | 必需。独立判、处理分歧、数两类错误各是一件事。分成三拍，点明拿什么作对照。 | 工程师和裁判看同一份材料，各自判。工程师意见不一，就对照需求和测试结果，先定下参考答案。再跟它比，裁判放过了多少坏评论？误拦了多少好评论？ / Engineers and the judge grade the same material independently. Engineers resolve disagreements using the ticket and test results. Compare the judge’s calls with theirs. How many bad reviews got through? How many good ones got blocked? |
| l20 | 双语 | 建议 | 必需。前一句从检验裁判直接跳到使用裁判，后两句是有用的首尾呼应。 | 首句换成“确认裁判的误判率能接受，再用同一批题比较新旧两版助手。” / “Once the judge’s error rates are acceptable, compare both versions of the assistant on the same cases.” 后两句保留。 |

## 最重要的 3 条

1. l04 只需问“缺了需求能判吗”，删掉对评论内容的错误概括。
2. l03 先说谁按什么标准评谁，再报术语。按每秒约 4 个中文字、英文每分钟 135 词估算，原稿 l01 约 13 秒，前 3 句约 38 秒，反差在首句开头就出现。45 秒内讲完定义有余量，但未计片头、停顿，需试听确认。
3. l14 用省出的时间示范按两条判据解释“不通过”，l19 再示范与人工结果对照。

## 做得好的、别改掉的

- l05–l08 用同三行数据把需求、查询和断言连起来，不要求机器学习知识。
- l15–l17 两次改评论方向相反，不能合并成一条。
- l20 回答开头的评审问题。相邻段落没有整段重复或空转，局部可压缩处已列在表里。
