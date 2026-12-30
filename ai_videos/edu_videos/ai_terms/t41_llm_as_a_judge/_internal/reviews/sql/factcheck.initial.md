---
worker_id: teach306
stage: script
role: validator
level: factcheck
work_unit_id: t41_llm_as_a_judge_sql
status: complete
blockers: []
confidence: high
---

# 事实复核 · SQL 版

核过双语 l01 至 l20、五条台账、研究说明、实验源码和四份原文。实验和引文无独立必改项。l02 的测量目标问题见教学报告。画面仅核到数据源和段标题，未核渲染画面。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l04 | 双语 | 建议 | 开头评论除了改表名，还肯定了逻辑。只传评论时模型仍能看到这两部分。 | 只把评论发给裁判，它能读到“逻辑正确”，也能看到改表名的建议。可它知道报表要统计什么吗？ / The judge sees both claims in that comment. But can it tell what the dashboard is supposed to count? |
| l15 | en | 记录 | 程序做小写字符串包含检查，不查词边界。三条示例不受影响。 | I wrote a check that passes any review containing the text “deduplicate.” |
| l18 | 双语 | 建议 | 台账给本句的两段摘录分别讲二元判定和人工校准。正文关于留样的建议合理，台账可再直接一些。 | 台账在 calibration 另注明「OpenAI 指南的摘要评测示例将样本留出。本片把这个做法用于裁判，避免只验证改提示词时用过的题。」 / “The guide’s summarization example uses held-out cases. Here we apply the same idea to the judge.” |
| l20 | 双语 | 建议 | 先统计误判，未必就能放心采用裁判。新旧版本的输入相同，待评评论应重新生成。 | 如果两种误判都少到团队能接受，就拿同一批需求和代码给新旧助手，用同一套标准评它们各自的评论。 / If your team can live with both error rates, give both versions the same tickets and code. Have the same judge grade the new reviews against the same rubric. |

## 最重要的 3 条

1. 保持实跑、预期判词、假想分数三者的区别。后两者不能用来报告模型准确率。
2. l04 把缺少的材料准确说成报表需求。
3. 将 l18 的留样建议指向实际讨论保留样本的段落。

## 做得好的、别改掉的

1. l08 将断言的证明范围限定到这一例。
2. l10 用「假设」「可能」，l14、l17 用期望语气，未将模型演示说成实测。
3. l19 把误放与误拦分开看，两种分歧都能检查。

## 必查项证据

1. **逐条核台账**
   - **fixture**。只调用 `scenes/data.py` 的 `experiment()`，没有写出新数据文件。09:00 和 14:00 为 Lin，16:00 为 Zhou。两条查询返回的标量依次为 3、2，均只返回一行。三条评论的人工预期依次为不通过、不通过、通过，关键词程序实跑为不通过、通过、不通过，中英相同。一次误放、一次误拦均属关键词程序。l02 的几百条为假想工作量，l10 的十分制八分为设想，均非统计值。
   - **judge**。[Zheng 等论文第 3.1 节](https://arxiv.org/pdf/2306.05685)有对应原句，单条评分、两两比较和参照答案评判均在该节。l03 选单条讲解，「另一个模型」是本例做法，未要求模型必须异构。第 3.2 节支持批量迭代的动机。
   - **criteria**。[Hamel Husain 指南第 3 步](https://hamel.dev/blog/posts/llm-judge/)的小标题与台账摘录相符，建议初期由专家做二元判定并说明理由。l12 至 l14 是本期为评论设计的标准，未冒称原文给出了这条 SQL 标准。
   - **calibration**。[OpenAI 评测指南](https://developers.openai.com/api/docs/guides/evaluation-best-practices)的 Evals tips 有台账所引的人工校准建议，摘要评测示例另用保留集。l18 的「可能」保留不确定性，l19 的讨论分歧和分开统计为本片操作方案。
   - **sql**。[SQLite 聚合函数文档](https://www.sqlite.org/lang_aggfunc.html)第 2 节前的 DISTINCT 说明和第 3 节 count 条目与台账、本例相符。COUNT(*) 数行，COUNT(DISTINCT user_id) 数不同的非空编号。三条记录都来自同一天，编号与人一一对应，研究说明与脚本相符。
2. **过度推断与画面**。l01 至 l09 的报表差异可复算。l10 至 l14 无真实裁判调用的主张。l15 至 l17 仅表明这一条程序会犯两类错误，不能推出任何模型必然优于它。l18 至 l20 给出检验方法，无实测准确率。中英文评论文本与数据源对应。若另有画面说明八分或判词为实测，需另查，当前材料未提供该画面。
3. **翻译**。四条英文引文均能定位。台词转述分别保留了单条评判、起步用二元判断、人工校准、总行数的适用范围。虚构评论中否定句与正确复述没有翻反。
4. **专业概念与简化**。l08 检查的是查询返回的数值。learning.json 的 q3 单独问返回行数，答案采取固定输入和断言，成立。若直接借用本片 SQL 问数值，宜改成「查询返回的人数对不对，怎么验证？」 / “How would you check the user count returned by this query?”
5. **漏登检查**。未发现台账外的实测数字、第三方业绩或外部引语。fixture 全句覆盖的范围过宽，l11 可加到 criteria 对应材料一项，l18 的证据定位见表。l19 的分歧处理和 l20 的比较流程是应用建议。

审稿快照 SHA-256 前 16 位为 lines.md `24CE01C2A3BE249F`，claims.json `475FB3849CDC8FDF`，research.md `8C37BF2F327B4F95`，scenes/data.py `8EADA85A8705B6C2`，learning.json `E8B688D6F2697DDD`。
