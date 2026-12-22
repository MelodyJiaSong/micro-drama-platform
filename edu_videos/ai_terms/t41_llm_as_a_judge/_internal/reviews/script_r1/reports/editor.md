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

# 讲稿编辑审查

材料为本轮 lines.md（958BCC73）与 learning.json（D08CC9D6）。面向有工程背景、无 AI 前置知识的观众。按 lNN 评估整行，行内可删的短句另标。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 必需。回滚、数字和未知原因是后文核查依据。 | 保留。 |
| l02 | 双语 | 建议 | 必需。「两个数字」和 includes both numbers 可删，l03 已说数字对。先让冲突落地。 | 助手却写道，“已经确认，故障是新版引起的。”这条通报你敢发吗？ / Your assistant writes, “We’ve confirmed the new release caused the incident.” Would you send that? |
| l03 | 双语 | 建议 | 有帮助。批量审查给出使用理由，连问两次会推迟定义。 | 数字都对，原因却没查清。每天几百条通报，能让 AI 帮你挑错吗？ / The numbers are right, but the cause is still unknown. Could AI catch that in hundreds of updates a day? |
| l04 | 双语 | 建议 | 必需。先说操作再报名称，免得观众要先懂「大语言模型」。 | 你定好规则，让 AI 照着规则检查回答能不能过。让大语言模型做这件事，就叫大模型当裁判，英文是 LLM as a Judge。 / You set the rules. AI checks whether an answer meets them. When a large language model does this, we call it LLM as a judge. |
| l05 | 双语 | 建议 | 有帮助。「还差一样东西」和 One thing’s missing 可删，问句已经提示缺项。 | 裁判拿到了原始记录和通报草稿。按什么标准判？ / The judge has the notes and the draft. What should it check for? |
| l06 | 双语 | 记录 | 必需。八分可指文笔或事实，直接说明评分的歧义。 | 保留。 |
| l07 | 双语 | 记录 | 必需。先说评分标准再给术语和单一检查点，短句可分别配音。 | 保留。 |
| l08 | 双语 | 记录 | 必需。两句各给一种判定，紧接解释，保留停顿。 | 保留。 |
| l09 | 双语 | 记录 | 必需。回到原文取证，对比「还在查」与「已确认」，没有重复 l08 的功能。 | 保留。 |
| l10 | 双语 | 建议 | 必需。三个概念已分句，但末句主语出现太晚。 | 你的程序再决定，把通报退给值班员复核。 / Your code then sends the draft back to the on-call engineer for review. |
| l11 | 双语 | 建议 | 必需。「咱们做个小实验」可删，紧接的假设已说明怎么测试。 | 怎么知道裁判靠不靠谱？假设有一百条通报，人工判了九十条合格，十条有问题。 / 英文保留。 |
| l12 | 双语 | 记录 | 必需。只会通过的假裁判和猜数让观众先预测再看结果。 | 保留。 |
| l13 | 双语 | 建议 | 必需。最后一句又说全漏，换成 q3 可迁移的算法。 | 九十次。再看人工判错的十条，裁判放过了十条。十除以十，漏判率百分之百。 / Ninety times. Of the ten updates the reviewer flagged, the judge missed all ten. Ten out of ten gives us a hundred percent miss rate. |
| l14 | 双语 | 必改 | 必需。只提换位，没示范两次选第一实际选了谁，q4 没法靠本段学会。 | 现在让裁判从甲乙两份通报里选一份。头一次，甲在前，它选了甲。换个顺序，它又选了第一份。这回选的可就是乙了。 / Ask the judge to pick the better draft. A comes first and wins. Swap the drafts. It picks the first one again. This time B wins. |
| l15 | 双语 | 建议 | 必需。中文最后一句同时塞进模型、提示词、操作与比例，宜拆句。 | 有个团队用一对对很相似的答案做了测试。他们用的是当时的 GPT-4，配上默认提示词。换序再判，前后判断一致的比例只有百分之六十五。 / 英文已分句，保留。 |
| l16 | 双语 | 建议 | 必需。首句复述 l15，缩短后能补上单次翻转的处置和推断范围。建议将前两句紧接 l14。 | 选的答案变了，先请人复核。一次翻转，还看不出模型是不是总偏爱第一项。……这百分之六十五说的是换序后判断有多稳定。选得对不对，得另请人核对。 / If the choice changes, flag it for review. One switch can’t establish a pattern. … That sixty-five percent measures consistency. Ask another reviewer to check whether the choices were right. |
| l17 | 双语 | 记录 | 必需。短句分别交待脱敏、人工给理由和修订标准。 | 保留。 |
| l18 | 双语 | 记录 | 必需。新样例、独立判断和两类错误各自有一句或可停顿的位置。 | 保留。 |
| l19 | 双语 | 记录 | 必需。代码核数字、模型查语义、人复核，分工逐句明确。 | 保留。 |
| l20 | 双语 | 记录 | 必需。开头未决问题回到观众手中，修改后的材料能检验规则。 | 保留。 |

开场仅按文字估算，未听音频。原稿 l01–02 约 76 个汉字、51 个英文词，按每秒 4 个汉字或每分钟 145 词约 19 秒、21 秒。反差出现在问句之前，英文停顿稍长就可能晚于 20 秒。l04 的操作定义结束时，中文累计约 140 字，英文 95 词，约 35 秒和 39 秒。时间有余地，术语可往后放。没有整行可删，未见目录式开场或长铺垫。

## 最重要的 3 条

1. 用甲乙换位演示怎样识别翻转，再讲研究数字。
2. 用十除以十教会观众选分母。
3. 缩短开场，引出操作后再报术语。

## 做得好的、别改掉的

- l06 的八分和 l07 的明确标准相接，观众能听出改进在哪里。
- l12 先让人猜，l13 再揭晓。
- l20 把最终判断交还观众。
