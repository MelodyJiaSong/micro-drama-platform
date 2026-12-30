---
worker_id: bi311
stage: script
role: validator
work_unit_id: bilingual
status: complete
---

# t41 第三轮双语语义审稿

按熟悉接口和测试、无需机器学习背景的软件工程师来读。逐句核对了 l01–l20。两版的案例、数字和判定结果一致。英文有一处会影响程序分支的限定语遗漏，另有几处可以把验收和校验动作说得更明确。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l08 | en | 建议 | 中文明确要求调提示词时别碰验收题。英文只交代何时留题，直到 l16 才说明用途。 | Set aside some cases for the final test. Keep them out of prompt tuning. |
| l14 | 双语 | 建议 | 两版都讲了查格式和查引文，却都让听众自己推断判定值超出约定范围、引文在评论中找不到时该怎么处理。g3 和 q3 要求能实际处置这种返回。 | 中：假如它引用“测试返回三，预期二”呢？数字没错，可这话出自测试。程序先检查格式、判定值，再到评论里找原话。哪一项没过，输出就记为无效。都过了，也可能判错。<br>英：Suppose it quotes “Actual three, expected two.” That’s from the test. Check the format, make sure the verdict is one you allow, and look for the exact quote in the comment. If any check fails, mark the response invalid. Even if all three pass, the judge could still be wrong. |
| l15 | en | 必改 | 中文把判不通过限定在“材料齐全”时。英文末句无条件判失败。遇到工单缺失、无法判断且评论只给修法时，英文首尾两句会给出相互冲突的处理办法。 | If the ticket is missing and the judge can’t decide, have it abstain. Log abstentions and invalid responses separately and send both for human review. When the judge has all the evidence it needs and the comment leaves out the explanation, that’s a fail. |
| l19 | en | 记录 | “Spot-check”明确只抽查一部分，中文只说挑出判定变化的案例看看，没有规定抽样。 | Look at the cases where the verdict changed. Which went from fail to pass? Which went the other way? |
| l20 | en | 建议 | “check hundreds of explanations”把待评对象说成现成的解释。中文收束在同一批评论里找出哪些真正说清了原因，恰好包括完全没给解释的反例。 | Once your team agrees on that distinction and you’ve checked that the judge gets it too, you can use it to see which comments actually explain the bug, hundreds at a time. |

## 核对依据

- **逐句和出处。** l01–l04 都是先让助手评论，再让裁判评价评论。两位同事的分歧相同，无工具和可能重复犯错的限定都保留了。l05–l07 的需求来自工单，三条登录记录涉及两个人，查询结果从三变二。两版各自对同一条评论的引用在 l02、l07、l13、l20 保持一致。
- **标准和判定。** l09–l11 都给出同一修法在两个标准下先过后不过，以及只解释原因和影响也能过的反例。l12–l14 的三类输入、三个输出字段和测试引文来源一致。l16–l18 都先藏起人工结论再对照，九十条好、十条坏，一律通过得到九成一致率，十条坏评论全部漏过。改动后换新题复验也一致。
- **学习目标。** 两版都覆盖 g1（l01–l04 的定义及人工追问和模型批量重跑）、g2（l09–l11 的两次判定）和 g4（l08、l16–l19 的留题、两类错误和版本比较）。g3 在两版均有请求及引文校验示例，中文明确交代弃判与不通过的边界，英文需要补上 l15 的条件。以上判断仅针对讲稿，未做真人听审或迁移测验。

## 最重要的 3 条

1. l15 先补齐英文判不通过的前提，避免证据不足时把弃判记成失败。
2. l14 明说判定值或引文校验失败的处理办法，让两版听众都能写出对应分支。
3. l08 把英文验收题的用途和调试禁用范围放在同一句群里。

## 做得好的、别改掉的

1. l02 两次调用的分工清楚，工程师能立即定位评测对象。
2. l09–l11 用正反例把修法正确和解释清楚拆开，换语言也保留了判断依据。
3. l17 用同一组数同时呈现高一致率和坏评论全漏，便于两种语言的观众心算复核。

## 其他

learning.json 的 q4 英文只问漏掉了什么，可与中文一并要求算出两个比率，改成 “Engineers pass 95 of 100 reviews. The judge passes all 100. How often does it agree with the engineers, and what fraction of the bad reviews slip through?”
