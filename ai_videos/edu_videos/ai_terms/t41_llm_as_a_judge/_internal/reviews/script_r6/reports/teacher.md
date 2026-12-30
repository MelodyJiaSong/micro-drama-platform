# 好老师独立审稿：script 第 6 轮

## 问题表

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l05 | en | 建议 | 面向非专业观众，英文先用宽泛的 “AI”，随后直接给 “LLM-as-a-Judge”，没有展开 LLM，术语与刚才的大模型概念少了一层明确连接。 | 改为：“Asking a large language model, or LLM, to score answers, pick a winner, or give feedback—using the question and a set of rules—is called LLM-as-a-Judge.” |
| l07 | 双语 | 建议 | s2 刚引入 LLM-as-a-Judge，又引入 MT-Bench，一段出现两个新名称；后一个名称对理解本期方法并非必需，会分散注意力。 | 中文改为：“这期我们不重新跑模型，直接检查一项公开评测留下的 GPT-4 记录，看看同一组答案换个顺序，它会怎么判。”英文改为：“We won’t run the models again. We’ll check existing GPT-4 judgments from a public evaluation, where the same answers were tested in both orders.” MT-Bench 的名称与出处留在来源卡即可。 |
| l09 | en | 必改 | “giving 1,500 records” 单位含混：前文是 1,500 个答案对，每对又评两次；后文还要区分答案对数与评判次数。这里容易让观众把 1,500 当成单次评判数，正好混淆本期的分母。 | 改为：“Each pair is judged in both orders, giving 1,500 paired comparisons. We checked all of them. The answers are identical both times. Only the positions change.” |
| l10 | en | 建议 | 英文说 A/B 是位置，但没有像中文那样明说 Model 1、Model 2 的身份固定；而“换序后映射回固定身份”正是 g1 的关键动作，不能只让观众自行推断。 | 改为：“A and B are only positions; Model 1 and Model 2 keep their identities. Before comparing the two runs, map each winner back to the fixed model, not the slot.” |
| l11 | en | 建议 | 中文明确说“原始记录不能直接删掉”，英文只讲排除和列出排除项，没有明确保留报错原始记录；这会削弱英文版对留痕做法的支撑。 | 改为：“The second run has three errors. We’ll leave those three pairs out of the calculations and list every exclusion, but keep the raw records. That leaves 1,497 complete pairs.” |
| l23 | zh | 建议 | “错放和错拦”是压缩后的业务说法，普通观众需要多想一步才能还原成两类错误；本句已经同时讲留出题和人工检查，宜把这两类错误直接说白。 | 改为：“比如客服回答没有唯一标准答案，就留一些开发时没拿去调裁判、又接近真实对话的题，让人检查：有没有把坏回答放行，有没有把好回答拦下。数学题能核对答案，代码能跑测试，就再用这些办法核对。” |
| l24 | 双语 | 建议 | “数据分布 / data distribution”没有解释，是本段新术语；用“题目类型和占比”表达同一操作条件，更容易让观众知道什么时候该重审。 | 中文改为：“以后只要换了模型、提示词或评分规则，或者题目类型、各类题目的占比变了，就重新检查一遍，旧结果不能直接套用。”英文改为：“Repeat the audit whenever you change the model, prompt, or scoring rules, or when the types or mix of questions change. Don’t reuse the old audit results.” |

## 必查项核对

1. **例子与类比**：l01–l04 是真实记录例，逐点对应为“答案不变＋只换顺序 → 赢家改变 → 裁判对顺序敏感”，判“留”；l15、l18 已限定它不能被解释为正确率或其他模型的普遍结论。l08–l14 是完整配对的计算例，对应固定身份、冲突率、平局与错误处理，判“留”，但 l09 英文单位须改。l16–l19 是首位选择率例，对应非平局评判分母及“不是正确率”，判“留”。l23 的客服、数学、代码是三个应用例，判“留”，中文按表中建议说白。全片没有使用类比，因此没有需要另补的“类比在哪里失效”；真实例子的外推边界已由 l18 交代。
2. **两个不同例子并比较**：l23 明确比较“无唯一答案的客服回复”与“可核对答案的数学、可跑测试的代码”，并分别匹配人工留出检查与客观核对，满足要求。
3. **认知提升与为什么**：l15、l19、l25–l26 给出“先查换序稳定性，再独立查正确性”的两步心智模型；l19 用“同一个回答可能两次都选错”解释为什么稳定仍不等于正确，不只是下定义。
4. **误解**：l15 直接驳斥“冲突率就是错误率、一致率就是正确率”，l18 驳斥“首位选择率代表质量或正确率”，l19 驳斥“两次一致就能自动通过”。除表中单位与留痕表述外，未发现会反向制造这些误解的句子。
5. **启发**：l25 的“换个顺序，它还这么判吗？”既呼应冷开场，也能转化为观众以后检查任何模型裁判的问题；l26 紧接可执行下一步。没有“学习即压缩”一类过度引申。
6. **术语**：冷开场先给换序现象，l05 再命名，顺序正确；主要问题是 l05 英文未展开 LLM、s2 又引入 MT-Bench，以及 l24 未解释的“数据分布”。叫法整体一致。讲稿无法证明实际画面是否先于术语出现，此项对分镜或成片仍“存疑”，需按时间轴核实。
7. **learning.json**：g1 有 l08–l14 的身份映射、234/1497、平局和错误处理支撑；g2 有 l16–l19 的 1554/2844、非平局评判分母及非正确率解释支撑；g3 有 l20–l24 的双顺序、原始结果保存、冲突或解析失败升级和重新审计支撑。英文版按 l09–l11 的建议修改后，单位与留痕会更清楚。
8. **R／上一轮问题**：任务指定的 `edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/script_r5/issues.md` 不存在；在同轮目录定位 `issues.md` 也无结果。因此无法逐条判定“已解决／未解决／改出了新问题”，也无法审核作者“不采纳”的理由。需补齐该文件后再复核，不能用更早期问题替代第 5 轮结论。

## 最重要的 3 条

1. **l09 英文单位必须改清**：1,500 是配对数，不是单次评判数；这是理解两个指标分母的基础。
2. **s2 降低术语密度**：展开 LLM，并把非必要的 MT-Bench 名称移到来源卡，让观众先抓住“模型当裁判”。
3. **l10 英文补出固定身份**：把 Model 1、Model 2 跨换序保持不变直接说出口，完整支撑 g1。

## 做得好的，别改掉

1. l15、l18、l19 连续划清冲突率、首位选择率、一致性与正确性的边界，且每次都有简明理由。
2. l23 用客服与数学、代码作对照，并明确客服留出题不能在开发时拿去调裁判，避免了把调参样本当验证样本。
3. l25–l26 把全片收束成一个可记住的问题和两步行动：“换顺序再问一次；稳定性与正确性分开查”。
