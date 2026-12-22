---
worker_id: teach311
stage: script
role: validator
work_unit_id: teacher
status: complete
---

# t41 第三轮独立教学审稿

受众为熟悉接口、测试和日志、无需机器学习背景的软件工程师。只审指定的双语讲稿、学习目标和教学对标材料。四步主线能复述，照着写程序前还要补齐三个判断。人工验收答案按哪把尺定，什么返回值算有效，以及一个几乎全交人工的裁判能否通过验收。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l03 | 双语 | 建议 | 留两位工程师的分歧。l02 已指定评解释，第一位却改答修法。交代他看到的是更含糊的问题，才讲得通为什么两人会各挑一条标准。 | 中：要是只问两位工程师“这条评论能过吗”，一个说“改法对，能过”，另一个说“错在哪儿都没讲，怎么过？”一个看改法，一个看解释。<br>英：Ask two engineers, “Would you accept this comment?” One says, “Sure, the fix works.” The other says, “It never explains the bug.” They’re grading different things. |
| l08、l10 | 双语 | 必改 | 第一步先让人打分，第二步才定标准。核对需求和测试只能确认事实，无法裁定 l03 中“改法对就过”和“要解释才过”哪条算数。若直接用第一步的票作验收答案，第四步可能把遵守新标准的模型算错。 | 中（l08）：找些真实代码和评论，先分成调试和验收两批。先让工程师各自试评调试那批，看看大家分歧在哪儿。<br>英：Split real reviews and their code into two sets. Save one for the final check. Have engineers grade the practice set independently and see where they disagree.<br>中（l10 末）：标准定好，再请工程师照这两条独立评验收题。有分歧就对着原文和测试结果商量，定下人工答案，调提示词的人先别看这批题。<br>英：Now have engineers apply both checks independently to the saved cases. Resolve disagreements using the comments and test results. Keep those cases and labels out of prompt tuning. |
| l10 | en | 记录 | 中文先示范两点再说术语，英文先抛 rubric。工程师能听懂，调换顺序会更好记。 | “Was this helpful?” is too vague. Did the comment explain how one person got counted twice? Did it say that made the total too high? We require both for a pass. That’s our rubric. |
| l13、l14、l15 | 双语 | 必改 | 改测试引文的反例，保留原数字。现稿只说检查格式、查找原话，没明确判定的合法取值，也没把“引文来自测试”接到“无效”分支。照抄时还可能把空串当作匹配成功，或把缺材料的弃判拦成无效。 | 中（l13 开头）：让模型用 JSON 返回判定、引文和理由。判定只收三种，过、不过，或材料不足时弃判。<br>英：Ask for a JSON verdict, quote and reason. Accept only pass, fail or abstain. Use abstain when there’s too little evidence to decide.<br>中（l14）：程序先查字段和判定值。判过或不过，都得引一段非空的评论原话。比如“测试返回三，预期二”，数字对，可评论没说过，这份返回就无效。引文对得上，判定也可能错。<br>英：Check the fields and verdict first. A pass or fail needs a nonempty quote from the comment. “Actual three, expected two” comes from the test, so reject that response as invalid. Even a real quote can support a wrong verdict.<br>中（l15）：缺了需求，判断不了，就弃判，理由写缺什么，引文可以留空。弃判和无效分开记，都交人复核。材料齐全，评论漏了解释，就判不过。<br>英：If a missing ticket prevents a decision, abstain and say what’s missing. The quote can be empty. Log abstentions and invalid replies separately and send both for human review. With the evidence in hand, a missing explanation is a fail. |
| l16、l17 | 双语 | 建议 | 留九十比十的反例。“好评论”“坏评论”把单项判定说成整体质量，容易抹掉 l11 的亮点。明确两组分母，观众更容易答出 q4 的 5/5。 | 中：先把人工答案藏起来，等模型判完再比。人工判解释不过的那组，有几条被模型放过？人工判解释合格的那组，又有几条被错拦？假设人工判九十条过，十条不过。程序一律放行，一致率九成，可该拦的十条放了十条，误放率百分之百。<br>英：Keep the human labels hidden until the judge finishes. Of the explanations engineers failed, what fraction did it pass? Of those they passed, what fraction did it fail? Say ninety passed and ten failed. Passing everything gets ninety percent agreement. It also lets ten out of ten inadequate explanations through. |
| l19 | 双语 | 必改 | l15 已允许转人工，验收却只看误放和误拦。若一百条全弃判，按两组人工标签作分母，两种错都是零，团队仍得重看一百条。只按模型已判的题算，两种比率都没法算。这会直接教错何时能批量用。 | 中：再数数一百条里有多少要交给人。要是全都弃判，没放错、没拦错，可一条活儿也没省。误放、误拦和转人工的量，团队都能接受了，再固定模型版本和提示词。<br>英：Also count how many cases go back to people. A judge that abstains on all hundred makes no wrong calls and saves no work. Once the team can live with both error rates and the review workload, lock the judge version and prompt. |
| l20 | 双语 | 建议 | 结尾回扣准确。可再用一个独立业务场景让观众先判，检验能否迁移。为保留 q2 的盲测价值，避开秒与毫秒。 | 中：换个 bug，助手只说“把小于改成小于等于”。改法对，它解释了为什么漏掉最后一天吗？<br>英：Try another review. “Change less than to less than or equal to.” That fixes the query. Did it explain why the last day went missing? |

## 最重要的 3 条

1. 先用调试题暴露分歧，再用同一套标准确定验收答案。两位工程师掌握相同事实，依然可能在评不同的事。
2. 给程序明确分支。评论缺解释判不过，证据不足可弃判，引用了测试原话的判定无效。后两种分开记，再交人工。
3. 验收同时看两种错和转人工量。拿全放行与全弃判各试一次，就能看出这三项为何缺一不可。

## 做得好的、别改掉的

1. **保留同一道题的两轮对照。** l05–l07 的三行记录对应两个人，断言查结果，裁判查解释。l09 固定评论换标准，l11 固定标准换评论。只给修法和只给原因与影响是两个明确比较过的样例，能教会观众控制变量。它们共享一个业务场景，跨场景迁移目前主要靠 q2。
2. **保留人和模型各自能做的事。** l01 第一句能直接复述，符合 g1。l02–l04 把“裁判”对应到第二次模型调用，明确同事可查工单、这次模型无工具、批量会放大错误。这个角色类比有边界，无需再加生活类比。l09–l11 支撑 g2，直接驳倒“改法对就算讲清楚”。对工程师而言接口、断言、JSON 属于已知概念，l15 先给缺材料的情境再说弃判，术语负担合理。只提供了台词，实际画面先后未核实。
3. **保留错例驱动的验收。** l12–l15 支撑 g3 的请求组装、引文出处与缺证据分流，补齐表中校验条件后即可照做。l16–l19 支撑 g4 的留题、分组看错、改后换新题和同一批代码比版本。l17 反驳“九成一致就可靠”，l19 问哪些条目退步，给出了能带回工作的排查方法。以上为讲稿审查，真人迁移效果仍待测。
