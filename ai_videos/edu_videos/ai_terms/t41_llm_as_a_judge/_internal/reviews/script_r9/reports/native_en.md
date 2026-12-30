# English native-ear blind review · script r9

审查范围：仅依据 `materials/lines_en.md`，逐句检查自然度、书面翻译腔、指代、普通观众可理解性与口播节奏，并复查前轮遗留问题。本轮未发现必改项。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | en | 记录 | “from start to finish” 没有明确对应哪段过程；直接说答案本身不变更利落。 | One question from an official public dataset asks about business etiquette in Japan. The two answers themselves never change. |
| l02 | en | 记录 | “answer one” 与 “one” 连续重复，意思清楚，但口播略显笨拙。 | First, GPT-4 sees answer one, then answer two. It chooses the first one it sees. |
| l14 | en | 记录 | “A tie becoming a win” 仍偏书面名词化；条件句说出来更自然。 | If a tie becomes a win, that counts as a conflict. If both judgments are ties, the result is consistent. |
| l16 | en | 记录 | “Using those same complete pairs” 开头略有书面感，且 “pairs” 紧接重复；“leave those results out” 也可直接说成排除平局。 | Now let’s use those same complete pairs to count individual judgments instead of answer pairs. There are 2,844 judgments with a winner. Since a tie has no winner, we’ll leave the ties out. |
| l23 | en | 建议 | “keep some realistic customer-service cases unused” 搭配不自然，像把“保持未使用状态”直译成英语；虽然能推断意思，但不如直接说留作审查、不用于构建或调整。 | Customer-service replies may have no single right answer. When you build the judge, set aside some realistic customer-service cases for review. Don’t use them to build or adjust the judge. Have people check whether it wrongly approved or rejected those replies. For math, check the reference answers. For code, run tests. |

## 最别扭的 5 句（按程度排序）

1. **l23**：“keep … cases unused” 是本轮唯一明显不自然的搭配。
2. **l02**：“answer one … answer one … one” 重复明显。
3. **l14**：名词化结构仍有书面腔，改为条件句更顺口。
4. **l01**：“from start to finish” 指代的时间段不够具体。
5. **l16**：开头稍厚重，但意思和指代都清楚，仅属润色。

## 最重要的 3 条

1. **l23**：将 “keep … unused” 改成 “set aside … for review”，再明确不用于构建或调整 judge。
2. **l02**：减少 “answer one” 的重复，让冷开场更顺滑。
3. **l14**：用两个条件句替代书面化的名词结构。

## 做得好的、别改掉的

1. **l09、l24**：分别补出 “Across the whole set” 和 “differ from what you used before”，前轮的计数逻辑与比较对象问题均已解决。
2. **l10、l15、l18**：位置与模型身份、准确率限制及 “this pattern” 的指代都表达自然，保持现稿。
3. **l25–l26**：结尾简洁有行动感，“when the answers trade places” 保持自然口语。

## 已检查且无其他问题的证据

已逐句检查 **l01–l26**。除表内句子外，**l03–l13、l15、l17–l22、l24–l26** 的自然度、指代和口播节奏均可接受，建议保留。全片未发现绕口令式音群；数字均能按正常英语读法顺畅播读。v1 “Four things.” 那种过度切碎的 agenda 句没有复现。l05 的术语展开、l22 的处理对象指代均保持清楚；l23 已移除前轮的 “tuning” 术语，仅剩表中记录的措辞问题。
