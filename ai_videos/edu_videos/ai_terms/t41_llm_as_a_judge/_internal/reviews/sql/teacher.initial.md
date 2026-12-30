---
worker_id: teach306
stage: script
role: validator
level: teacher
work_unit_id: t41_llm_as_a_judge_sql
status: complete
blockers: ["l02 发现错误与解释清楚的判据不一致"]
confidence: high
---

# 教学复核 · SQL 版

面向有 IT 背景、未必懂 AI 的工程师。双语 l01 至 l20 逐句复核，1 项必改。范围为讲稿和演示数据，未审成片与真人理解效果。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l02 | 双语 | 必改 | 开头想数「抓住了几个以前漏掉的错误」，l09、l12、l13 却要求解释完整。评论「同一用户会被重复计算」已经发现缺陷，按本题标准仍少了影响。两个问题会得出不同数字。 | 假设你在做这款代码助手。每改一次提示词，你都想知道，上回没讲清楚的错误，这回有几个讲明白了？可每改一回，同事就得重读几百条评论。 / Imagine you’re building this code assistant. You tweak its prompt. How many bugs that got a poor explanation last time does it explain clearly now? Your team could end up reading hundreds of reviews after every change. |
| l04 | 双语 | 建议 | 「只有那句建议」容易让人漏掉裁判也看得见「逻辑正确」。欠缺的证据是需求。 | 同事会先看需求单。只把评论给裁判，它看得见那句“逻辑正确”。可它知道报表要统计什么吗？ / Your teammate would check the ticket. The judge can read “The logic is correct.” But from that comment alone, can it tell what the dashboard should count? |
| l14 | 双语 | 建议 | 引文能指出矛盾，但没有示范如何逐项对照 l13。少说一次「逻辑正确」，能腾出空间给可复核理由。 | 咱们希望裁判这么答。“不通过。评论说‘逻辑正确’，没指出小林被算了两次，也没解释为什么多算了一人。” / Here’s the verdict we’d expect. “Fail. The review says ‘The logic is correct.’ It never mentions that Lin was counted twice or that this put the total one too high.” |
| l20 | 双语 | 建议 | l18 的保留材料含评论。比较助手时要固定代码、需求、裁判和标准，评论由各版本重新生成。还应说明误判过多时不能据此选版本。 | 要是误放、误拦都在能接受的范围内，就把同一批需求和代码交给新旧助手。让同一个裁判按同一标准评它们各自写的评论。测试查人数，裁判看评论讲没讲清楚为什么多算了一人。 / If both kinds of errors are rare enough for your team, give both versions the same tickets and code. Grade their new reviews with the same judge and rubric. The test checks the count. The judge checks whether the review explains that extra person. |

## 最重要的 3 条

1. 开头与结尾都问「评论能否讲清原因和影响」，避免把解释质量当成检出数。
2. 用评论原话说明哪两项缺失，观众可以独立复核。
3. 先验收裁判，再用固定题目比较新旧助手各自写出的评论。

## 做得好的、别改掉的

1. l01 先让工程师给评论打分，l10 让观众看到评分问题问得太宽会怎样。
2. l07 至 l09 把可执行断言和评审意见拆开。对工程师来说，「写个单测不就行了？」正是最自然的问题。
3. l15 至 l17 固定 SQL，只换评论，分别触发误放、误拦。

## 必查项证据

1. **例子与类比**。l01、l04 至 l09 留。三条登录事件映射到行，两个唯一编号映射到人，人数与次数之差解释原评论漏掉的错误。限定一天、一人一号，换成登录次数就应保留三。l10 留。「八分」示范笼统提问的风险，保留假设语气。l11 至 l14 改判词，见表。l15 至 l17 留。含关键词的否定句与不含关键词的正确解释构成反例，只推翻这一条关键词规则。
2. **类比边界**。唯一比喻是「裁判」。l03 指向按标准评评论的模型，l11 说明它需要材料，l18、l19 让工程师检查它的误判，限制了「裁判一定对」的联想。无需另加生活类比。
3. **对比例**。同一需求下有三条评论，后两条在关键词法和人工标准下的判定恰好相反。两种失误已得到比较。跨任务迁移留给 q1 和 q2。
4. **方法和原因**。l05 至 l09 确定可执行事实，l11 至 l14 将人的判断写成条件，l15 至 l19 找反例并查误判。测试能定位错误，无法单凭返回值证明评论解释了错误。
5. **逐句误解检查**。l01 提问留悬念，l02 目标需改，l03 给出可选做法，l04 信息范围宜澄清，l05、l06 限定今天和每人一次，l07 数行与数人有别，l08 明说只验此例，l09 切换到评论，l10 反驳高分等于抓到缺陷。l11 补证据，l12 限定本题，l13 双条件，l14 为期望判词。l15 是简单程序，l16、l17 双向反驳关键词万能，l18 反驳原题验收，l19 对照人判，l20 宜说清可复用的是哪部分。
6. **启发**。l15 邀请观众构造能骗过规则的输入。可迁移到其他审核任务，无需额外理论。
7. **术语**。l03 先说评价行为再命名，l12 先说明什么算通过再给 rubric。l18 和 l19 用普通话描述留样和误判。SQL 与断言符合受众背景。画面先后顺序需要看实际画面才能确认。
8. **学习目标**。g1 对应 l02 至 l06 的人工成本和证据差异。g2 对应 l07、l11 至 l14 的执行结果、双条件和引文。g3 对应 l16 至 l19 的两种错误与独立参照。q1 迁移自 l05，q2 迁移自 l13，q3 由 l08、l09 支撑，q4 由 l18、l19 支撑。讲回来要点在 l07、l10、l14 齐全。

审稿快照 SHA-256 前 16 位为 lines.md `24CE01C2A3BE249F`，learning.json `E8B688D6F2697DDD`，scenes/data.py `8EADA85A8705B6C2`，explainer_benchmark.md `4757901159C7065C`。
