---
worker_id: teach304
stage: script_r1
role: validator
level: teacher
work_unit_id: t41_llm_as_a_judge
status: complete
blockers: ["l09", "l14"]
confidence: high
---

# 教学审查

审的是本轮双语讲稿，读者有工程经验，无需 AI 基础。讲稿 SHA-256 为 `958BCC73799A4D52D9AD093D45A8BCDD741C49CB29A9344F111FCC0CC38525EC`。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l07 | 双语 | 建议 | 改。先给了术语，后面才出现能执行的规则。用正面陈述示范如何写标准，便于迁移到 q1。 | 中「咱们定一条规矩。记录说原因还在查，通报却说原因已经确定，就判它不通过。这样的评分标准，英文叫 rubric。」英 “Here’s our rule. If the cause is still under investigation and the draft says it’s settled, fail the draft. That rule is our rubric.” |
| l09 | 双语 | 必改 | 改。紧跟 l08 的两条新写法，观众会在那两句里找「已经确认」，但这四个字只出现在 l02。教摘原话时应让人能找到对应原文。 | 中「回到开头那份通报。让裁判从两边各摘一句。记录里写着『故障原因还在查』，通报却说『已经确认，故障是新版引起的』。你可以对着原文复核这一判。」英 “Go back to the original draft. Ask the judge to quote both sources. The notes say ‘still investigating.’ The draft says ‘We’ve confirmed.’ Check those quotes against the originals. Do they justify a fail?” |
| l13 | 双语 | 建议 | 留假裁判，点名它反驳的误解，同时交代分母，直接支持 q3。 | 中「一百条里跟人工一致的有九十条。九成一致，就能放心放行吗？单看人工否决的十条，它漏了十条。」英 “It agreed on 90 out of 100. Would you trust it to catch mistakes? Look at the ten drafts the reviewer rejected. It missed ten out of ten.” |
| l14 | 双语 | 必改 | 改。没有说明该比较稿件身份还是位置。两次都选第一，初学者可能恰好算成一致。q4 还要求知道示例如何处置翻转，正文只说了证据对不上时的处置。 | 中「两份稿子，先摆甲、乙，让模型挑一份。再摆乙、甲，重新判。要是两次都选排第一的，头一次选甲，第二次就选了乙。碰到这种改判，我们请人复核。」英 “Show the judge draft A followed by B. Ask which is better. Now put B first and ask again. If it picks the first draft both times, it’s switched from A to B. In our project, we’d send that pair to a reviewer.” |
| l16 | 双语 | 建议 | 留稳定与正确的区分，补上 learning 中第三项误解的边界。 | 中「这个数看换序后判得一不一样。判得对不对，得另外核实。只看一对翻了盘，也不能断定模型偏爱排第一的答案。」英 “That figure measures consistency. You need a separate check for correctness. And one flip alone can’t establish a preference for the first answer.” |
| l18 | 双语 | 建议 | 改。l17 先取错例，观众照做若仍只抽坏样本，就无从检验误拦。 | 中「再找一批没拿来改标准的通报，好坏都要有。人和模型各自判。人工否决的里面，模型漏了几条？人工通过的里面，它又误拦了几条？」英 “Test on fresh drafts, good and bad. Have people and the model grade them independently. Of the drafts people rejected, how many got through? Of the ones they approved, how many got blocked?” |

## 最重要的 3 条

1. l09 指回原稿再摘引，观众才能照做。
2. l14 让观众看见位置相同但选择已改变，并说明本例如何复核。
3. l13、l18 分开数两类错误，交代各自的分母。

## 做得好的、别改掉的

1. 留 l01–l06、l08、l20 的值班案例。原始记录提供证据，草稿是待判对象，八分演示模糊打分，l08 把先后与因果两种说法并排比较，l20 回到修订稿设问。只通过这一条规则并不保证整条通报可以发。
2. 留「裁判」和「假裁判」。l03 先体验审稿，l04 再命名。l10 把规则、判定、处置分开，也说明了裁判没有最终发布权。l11–l13 让人先猜再看漏判，假裁判只模拟恒定输出。两个例子分别检查稿子和检查裁判，l14–l16 又换成真实研究，补足稳定性视角。没有把教学演算当作模型表现。
3. 学习目标 g1 有 l07–l10，g2 有 l05、l09、l19，g3 的漏判有 l11–l13、l18，换序还需补上述对应关系。l17–l19 先改规则，再用新样本验证，给出了能带回项目的方法。术语按场景分段，除 l07 外无须另加名词。未见其余逐句误导，不对画面同步或真人学习效果下结论。
