# 好老师独立审稿：script 第 7 轮

## 问题表

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | en | 建议 | 英文冷开场第一句就抛出未解释的 “MT-Bench”，观众还未进入换序谜题就先遇到一个机构式名称；中文此处只保留“官方记录”，更聚焦。 | 改为：“One question from the official evaluation records asks about business etiquette in Japan. The two answers stay exactly the same from start to finish.” 名称可在 l07 之后的来源卡中保留。 |
| l07 | 双语 | 建议 | 上一轮指出的 s2 术语密度问题仍在：l05 刚解释 LLM 与 LLM-as-a-Judge，l07 又口头引入 MT-Bench；英文还在 l01 提前出现一次。普通观众需要记的名称多过本段真正要学的概念。 | 中文改为：“这期我们不重新让模型评判，直接检查一项公开评测留下的 GPT-4 记录，看看同一组答案换个顺序，它会怎么判。”英文改为：“We won’t run new judgments. We’ll check existing GPT-4 records from a public evaluation, where the same answers were tested in both orders.” MT-Bench 的全名与出处放在来源卡。 |
| l09 | zh | 建议 | “每组的答案一模一样”仍可能短暂听成同一组里的两份回答彼此相同；实际要表达的是同一对回答在两次评判中内容不变。这个歧义会削弱冷开场建立的换序逻辑。 | 改为：“每对都按两种顺序各评一次，一共一千五百组、三千次评判。同一对回答在两次评判中内容完全相同，只是位置对调，我们全都核对过。” |
| l19 | 双语 | 建议 | 本轮删掉了“同一个回答可能两次都选错”，剩下“一致不等于正确”的结论和检查要求，却少了最直观的理由。这个例子正好能驳倒“换序稳定就能自动放行”，也是全片核心心智模型，不宜当重复删掉。 | 中文改为：“两次都选同一个回答，也可能两次都选错。所以，别急着让模型直接决定通不通过。先留一些题让人检查，或者用客观测试，看看它判得对不对。”英文改为：“Picking the same answer twice can still mean picking wrong twice. So don’t let the judge decide what passes on its own. Have people review cases, or use objective tests to check whether it is actually right.” |
| l23 | 双语 | 建议 | 客服例子的边界和英文说法还可收紧：中文“客服回答没有唯一标准答案”容易泛化成所有客服题；英文 “Hold out” 是开发术语，“real cases” 又比中文“接近真实对话”要求更窄。 | 中文改为：“有些客服回答没有唯一标准答案，就留一批没参与调试、又接近真实对话的题，请人检查。看看模型有没有放走不合格的回答，拦下合格的回答。数学题能核对答案，代码能跑测试，就再用这些办法核对。”英文改为：“Customer-service replies may have no single right answer. Set aside realistic cases during development, and have people check whether the judge wrongly approved or rejected them. For math, check reference answers. For code, run tests.” |
| l24 | 双语 | 建议 | “数据分布 / data distribution”虽已换成口语，但“数据情况变了 / data start looking different”过于含混，观众不知道要观察什么变化才触发重审；这是把术语换成了模糊表述。 | 中文改为：“以后换了模型、提示词或评分规则，要重新检查。题目类型或各类题目的占比变了，也要重新检查，旧结果不能直接套用。”英文改为：“Repeat the audit whenever you change the model, prompt, or scoring rules. Do the same when the types of questions or their mix changes. Don’t reuse the old audit results.” |

## 必查项核对

1. **例子与类比**：l01–l04 的真实记录例逐点对应为“回答内容不变＋只换位置 → 赢家改变 → 裁判对顺序敏感”，判“留”；l18 明确原因、偶然性和其他模型都尚不能确定，限制了外推。l08–l18 的数值例依次支撑双顺序、固定身份、错误排除、冲突率和首位选择率，判“留”，按表中建议消除 l09 中文歧义。l23 的客服、数学、代码是三个应用例，分别对应人工检查、答案核对和代码测试，判“改”：保留例子与比较，只收紧表述。全片没有使用类比，因此不存在需要另补的类比失效点。
2. **两个不同例子并比较**：l23 把“可能没有唯一答案的客服回复”与“可核对答案的数学、可跑测试的代码”并排比较，且匹配不同验证办法，满足要求。
3. **认知提升与为什么**：l15、l19、l26 仍提供“先查换序稳定性，再独立查正确性”的两步方法；但 l19 删除“两次都选错”后，对核心原因的直观解释变弱，建议恢复。其余“为什么”证据是 l15 所说记录没有人的偏好或客观答案，不能据一致性推出正确性。
4. **误解**：l15 点名并驳斥“冲突率就是错误率、一致率就是正确率”，l18 驳斥“首位选择率代表质量或正确率”；l19、l26 能阻止“稳定即可自动放行”的操作误解，恢复 l19 的直观反例会更有力。逐句未发现把 54.6% 说成正确率、把报错静默删除或把旧模型结果外推到所有模型的新误导。
5. **启发**：l25 的“换个顺序，它还这么判吗？”回扣冷开场，并能成为观众检查其他模型裁判的固定问题；l26 紧接今天可执行的两步行动。没有“学习即压缩”一类过度引申。
6. **术语**：回答一、回答二随固定回答移动，而 l10 的 A/B 只表示位置，两种标记承担的角色已分清；l05 英文已展开 LLM。主要遗留是 MT-Bench 在英文 l01 和双语 l07 过早、重复增加记忆负担。讲稿顺序是先给换序现象再命名 LLM-as-a-Judge；实际画面是否先于名字，单凭讲稿“存疑”，需用分镜或成片时间轴核实。
7. **learning.json**：g1 有 l09–l14 的 1,500 组、固定身份映射、234/1497、平局与解析失败处理支撑；g2 有 l16–l18 的 1,554/2,844、非平局单次评判分母及“不是正确率”支撑；g3 有 l20–l24 的双顺序、原始结果保存、异常升级与重新审计支撑。l24 按建议说清触发条件后，操作目标会更可执行。

## R：第 6 轮好老师问题复核

第 6 轮 `issues.md` 的“处理”列为空，没有作者“不采纳”的理由可审核；以下按第 7 轮现稿判断。

| 上一轮句号 | 状态 | 复核证据 |
|---|---|---|
| l05 en：LLM 未展开 | 已解决 | 现稿先说 “LLM stands for large language model”，再用 “that kind of AI” 定义 LLM-as-a-Judge，连接清楚。 |
| l07 双语：s2 同时引入 LLM-as-a-Judge 与 MT-Bench | 未解决 | l07 仍口头引入 MT-Bench，英文 l01 还提前出现该名称；见问题表 l01、l07。 |
| l09 en：1,500 records 混淆配对与评判单位 | 已解决 | 现稿明确为 “1,500 pairs and 3,000 judgments”，中文也写成“一千五百组、三千次评判”。 |
| l10 en：固定模型身份不够醒目 | 已解决 | 现稿明确 “A and B are just slots, not fixed model identities”，再要求 “map each winner back to the actual model”，关键映射已说出口。 |
| l11 en：漏掉保留报错原始记录 | 已解决 | 现稿有 “while keeping the raw records”，并保留列出排除项的要求。 |
| l23 zh：“错放和错拦”不直观 | 已解决 | 现稿改为“放走不合格的回答，拦下合格的回答”，两类错误可直接听懂；例子边界的新建议另列问题表。 |
| l24 双语：“数据分布”术语未解释 | 改出了新问题 | 术语已删，但“数据情况变了 / data start looking different”没有说明观察题型还是题目占比，触发条件变模糊；见问题表 l24。 |

## 最重要的 3 条

1. **l19 恢复“两次都选同一个回答，也可能两次都选错”**：这是观众理解稳定不等于正确、拒绝自动放行的最直观理由。
2. **收敛 MT-Bench 的口头出现**：不要让它占据英文冷开场，并与 LLM-as-a-Judge 挤在 s2；把完整名称放到来源卡。
3. **l24 把重审触发条件说具体**：用“题目类型或各类题目的占比变化”替代含糊的“数据情况不同”。

## 做得好的，别改掉

1. l09 现在同时给出 1,500 组与 3,000 次评判，l16 再区分评判次数和答案组数，分母教学很扎实。
2. l10–l11 已把位置与固定身份、排除与原始留痕分别说清，l14 的平局规则也保留了完整计算口径。
3. l25–l26 仍是简洁有力的收束：“换顺序再问一次”，然后把稳定性与正确性分开检查。
