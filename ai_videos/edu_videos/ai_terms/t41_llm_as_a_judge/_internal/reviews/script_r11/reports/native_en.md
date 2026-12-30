# English native-ear blind review · script r11 · scoped

审查范围：仅依据 `materials/lines_en.md`，集中检查 **l12/l13 的 verdict 表述与 l14 的平局处理**，并核对相邻的 l15/l16 是否保持一致。不扩展为全稿润色。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l12 | en | 建议 | “map them back to the same models” 听起来像把 verdict 映射到“相同的模型”，没有自然表达出按每次位置还原两个实际模型身份；“them” 也需要听众自行解析。 | In 234 pairs, the judge reaches different verdicts once we identify the actual model behind each answer. That’s a conflict rate of 15.6 percent. |
| l13 | en | 建议 | “pairs give the same verdict, or 84.4 percent” 把百分比放在句尾，听觉上容易短暂理解为 “verdict” 的同位语；拆成两句更清楚。 | The remaining 1,263 pairs account for 84.4 percent. For those pairs, the judge gives the same verdict both times. |
| l14 | en | 必改 | “A tie becoming a win” 只明确覆盖 tie→win，没有覆盖反向的 win→tie；作为 conflict 的定义会显得不完整。改成两个方向的并列条件，同时消除书面名词化。 | If one judgment is a tie and the other has a winner, that counts as a conflict. Two ties count as consistent. |

## 最别扭的 5 句（scoped 排序）

指定范围内只有三句需要改动，因此只列三项，不把自然句凑入排名：

1. **l14**：只写 tie→win，平局定义的方向不完整。
2. **l12**：“map them back to the same models” 指代与模型身份还原都不够自然。
3. **l13**：句尾百分比存在短暂的修饰歧义。

第 4、5 名留空：相邻的 l15、l16 英语自然，无需为凑数制造问题。

## 最重要的 3 条

1. **l14**：明确“一次平局、另一次有胜者”无论顺序都算 conflict。
2. **l12**：直接说识别每个答案背后的实际模型，避免 “map them back” 的技术腔与指代负担。
3. **l13**：先给剩余对的数量和百分比，再说两次 verdict 相同。

## 做得好的、别改掉的

1. **l12–l13**：保留 234 / 1,263 与 15.6% / 84.4% 的对应关系，数量信息完整。
2. **l14**：“Two ties count as consistent” 本身简洁清楚，应原样保留。
3. **l15–l16**：前者明确 consistency 不等于 accuracy，后者明确平局因没有 winner 而不进入后续 winner 计数；两处区分清楚。

## 已检查且无其他问题的证据

已逐句听读检查指定范围及其相邻上下文。l12/l13 改写后可按自然停顿一口气播读，l14 的两个条件句没有绕口令式音群或听觉指代歧义。l15 的 “So 84.4 percent is not an accuracy score” 与 l16 的 “A tie has no winner” 均自然，无需改动。指定范围内没有 v1 “Four things.” 那种过度切碎的 agenda 句。
