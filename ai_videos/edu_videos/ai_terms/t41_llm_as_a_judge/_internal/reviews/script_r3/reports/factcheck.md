---
worker_id: fact311
stage: script
role: validator
level: factcheck
work_unit_id: factcheck
status: complete
blockers:
  - "l19 的验收条件遗漏有效判定覆盖率，全部弃判也可能被当成零错误。"
confidence: high
---

# t41 · 第 3 轮独立事实核查

核对了中英 l01–l20、七条事实登记、四处公开原文、实验代码和本例评审输入输出。**讲稿有一处必改，位于 l19。** 两次查询、模型判定和假设算例的数字均可复核。任务包只有中英讲稿，未提供本轮成片画面，无法核验实拍屏幕文字。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l06 | 双语 | 建议 | SQL 没有日期过滤。原输入明确表里只有当天的记录，且每人有唯一、非空的编号。尤其英文只说三条记录，工程师容易把查询直接套到跨日表上。 | 中「这张表只存今天的登录记录，每人都有唯一的用户编号。小林登了两次，小周一次。原查询数行，得到三。按编号去重再数，得到二。」英 “This table only holds today’s logins. Each person has a unique ID. Lin logged in twice and Zhou once. That’s three rows, but only two distinct user IDs.” |
| l08 | 双语 | 建议 | 同一需求的几条改写如果分到调试和验收两组，题面不同也可能泄露。研究稿已给出按来源隔离的做法。 | 中「先按需求单分组，留一批做验收。调提示词时，连这些题的改写也别用。」英 “Hold out entire tickets for testing. Keep every comment on those tickets out of prompt tuning.” |
| l09 | 双语 | 建议 | a 和 c 出自同一批中文评审，证据支持同一句话按两种标准得到不同判定。交代一次实验范围，可避免听成两次独立调用或英文复测。 | 中「这次，我们把同一句评论放进同一批评审里，按两条标准分别打分。改法对不对？通过。有没有解释人数为什么偏高？不通过。」英 “In one batch, we had the judge grade the same Chinese comment twice. Did it give the right fix? Yes. Did it explain the overcount? No.” |
| l13 | 双语 | 建议 | 原始数组每项还有 id，程序剥除 id 才检查三个判分字段。英文引文译意正确，逐字核验发生在中文原文上。 | 中「每条结果看三项。第一条判了不通过，引的是‘按用户编号去重就行’，理由是只给了改法，没解释为什么多算。」英 “Check three fields in each JSON result. The first verdict was fail. The quote translates as ‘Count each user ID once.’ The reason was that the fix didn’t explain the overcount.” |
| l19 | 双语 | 必改 | l15 允许弃判和无效输出。只用两类错误率验收，会漏掉几乎不作有效判定的裁判。按研究稿的分母，用原脚本将 90 条好评论全部弃判、10 条坏评论全部判为无效，得到误放 0/10、误拦 0/90、有效判定 0/100。 | 中「还要看这批题里，有多少拿到了有效的通过或不通过。这个比例够高，误放、误拦也够低，再用验收过的同一版模型和提示词比较新旧助手。」英 “Check what fraction of cases got a valid pass or fail. Once coverage is high enough and both error rates are low enough, use the same model and prompt you tested to compare the two assistants.” |

## 最重要的 3 条

1. l19 要把有效判定覆盖率与两类错误一起验收。有效判定数为通过数加不通过数，分母为送评总数。按团队需求定门槛。
2. l09、l13 明示同批中文评审及英文译述，区分单条请求设计和真实批次的 id。
3. l08 让同一需求的改写留在同一组，避免验收题提前进入调试。

## 做得好的、别改掉的

1. l06–l07 把 SQL 断言能验证的结果和评论是否解释清楚分开。
2. l11 让解释充分、没有修复建议的评论通过，与第一条形成可核对的反例。
3. l14–l17 区分引文命中、判定正确、弃判、输出无效，且把九成一致明确归给假设中的全通过程序。

## 逐项核查依据

- **definition**　[Zheng 等，§3.1–3.3](https://arxiv.org/pdf/2306.05685#page=4)列出单答评分、成对比较及参考答案辅助评分，允许平局。l01 举两种用法，没有宣称穷尽，也没有把论文中的人机一致率挪给本例。l04 批量重评是应用设想。
- **scenario**　l02–l05 为设想中的工程师、调用和需求单，l04 的几百条是可能的业务规模，未声称实测。l10 的两项要求对应 E 判据，原始要求还排除自相矛盾的说法。l12–l15 所说的 JSON、引用、弃判是本例工程选择。l14 用假设语气，伪引文来源为测试，未冒充模型真实输出。
- **count**　[SQLite 聚合函数原文](https://www.sqlite.org/lang_aggfunc.html)核对了按行计数、去重和非空语义。用 SQLite 3.45.1 在内存中重跑脚本的 `experiment()`，两条 SQL 依次返回 3 和 2，误差为一人。样本只支持本题的断言。
- **case**　逐项核对 `judge_input.txt` 与 `judge_output.md`，a–f 依次为 FAIL、PASS、PASS、FAIL、FAIL、FAIL。a/c 同文不同判据，b/f 同文不同判据。六条引用都命中各自中文评论。l11 的英文保留了重复计数和偏高一人两层含义。l13 的英文保留了按用户编号去重的意思。没有把同批评审推成模型准确率。
- **test**　[Hamel Husain 的验证问答](https://hamel.dev/blog/posts/llm-judge/#how-do-you-validate-an-llm-judge-against-human-labels)区分提示词示例、开发集、隐藏测试集，要求分别看正负两类表现。l18 用前面演示的对照例子，再换新题验证，符合该原则。原文举例是 5% 错误下的 95% 一致，l17 是另构的 90/10。
- **always-pass**　重跑 `audit()` 得到人工合格 90、不合格 10，程序均通过，一致 90/100，误放 10/10，误拦 0/90，弃判和无效均为 0。l19 的零覆盖反例也由同一函数复算，属于额外构造的边界测试。
- **calibration**　[OpenAI 评估指南](https://developers.openai.com/api/docs/guides/evaluation-best-practices)明确支持人工反馈校准、持续评估和扩充测试集。l19 固定已验收版本再对照新旧助手，属于合理的实验控制。覆盖率要求由本例的四种输出及反例推出。

四处台账原文引句均与来源一致。l01–l20 每句至少映射一条登记，未发现另行声称的外部事实或把相关性说成因果。若采纳 l19，建议 `always-pass` 增记 l19 的覆盖率反例及计算口径。

## 其他

本次读取时，研究稿链接的 `practice.html` 仍展示关键词练习，未见可改判据、验引文、算分母的功能，且 `判分提示词.md` 末段称实验脚本执行关键词检查，与本轮 `scenes/data.py` 不符，发布前应同步。

## 输入版本

以下为核查时 SHA-256，便于区分后续修订。

```text
4a95cff08cc85aaee7c80da6b7b00b7802f14381b8a37132dc79c23efbe83f0f  _internal/reviews/script_r3/materials/lines.md
9cc32ae61fdbb95d6fdf9456570fa2d84900b1c59e45a37421edb9e533742d14  claims.json
df28f05546ba1c159950e6bf9dfeac354f1671eca780217f42dc092454787c1d  research.md
6acf956219089c3949fbd8a1c62d9b85effd914480bb4ef3f94b6b2befed425b  scenes/data.py
1b60e657b3bd786248ef3d87b62890ceb930bbeb59b49824c61f13479f533af9  _internal/reviews/engineering/judge_input.txt
0d7791a401fff121c077fc83a9d1d70118796159a853f99e35cc964cdf04b6b4  _internal/reviews/engineering/judge_output.md
60caae78739d141a35dc8542bef062db1c86ca0d462402c92c6b4f4f0e307a49  判分提示词.md
df38571f2319a86974911338851cc9793778382331b8d5ffbe4e27ce93177071  practice.html
```
