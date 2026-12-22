# 问题清单：_internal · 台词审（口播＋屏幕文字）第 1 轮

由双审评分（最终分 ≤1 的维度）与问题表推出。严重＝某维 0 分、任一「重出」、或关键维度 ≤1；主要＝其余 1 分维度与「可剪」；待核实＝「存疑」；记录＝「记录」。每条用 `review_run.py fix <审查单> <I编号> --solution "…" --status planned|implemented|wontfix` 记方案；严重与主要都 implemented（或 wontfix 写理由）后才能开下一轮。

| 级别 | 条数 | 未处理 |
|---|---|---|
| 严重（critical） | 12 | 12 |
| 主要（major） | 3 | 3 |
| 待核实（verify） | 0 | 0 |
| 记录（minor） | 0 | 0 |

| 问题 | 级别 | 类别·维度 | 镜头 | 问题 | 来源 | 建议改动 | 成本 | 状态 | 方案 |
|---|---|---|---|---|---|---|---|---|---|
| I1 | 严重 | 中文屏幕文字（PPT 式画面）·P1 只列纲要 |  | P1 只列纲要 最终 0 分：每屏只放关键词、短语、关键数字、标签；不是口播整句的复述。按硬上限逐屏数字数，超了就报 | kimi/screen_zh__a |  | — | open |  |
| I2 | 严重 | 中文屏幕文字（PPT 式画面）·P2 与口播分工 |  | P2 与口播分工 最终 0 分：屏幕给结构、数字、对比，口播负责解释；不和口播逐字重复，也不出现口播没说过的新说法；术语、叫法与口播一致 | kimi/screen_zh__a |  | — | open |  |
| I3 | 严重 | 中文屏幕文字（PPT 式画面）·P3 层级与体例 |  | P3 层级与体例 最终 0 分：一眼先看到什么、第二眼看什么；标题—要点—注释不超过三级；编号、标签、章节名、目录项前后一致（例：目录写的和章节卡写的是不是同一个说法） | kimi/screen_zh__a |  | — | open |  |
| I4 | 严重 | 中文屏幕文字（PPT 式画面）·P4 中文措辞与排版 |  | P4 中文措辞与排版 最终 0 分：短语化、不带句末句号；标点、引号、空格规范；不半中半英；**标题、章名读出来要顺**：名词堆砌、生造的名词短语（如「现实里的祸」）算必改 | kimi/screen_zh__a |  | — | open |  |
| I5 | 严重 | 中文屏幕文字（PPT 式画面）·P5 看得完 |  | P5 看得完 最终 0 分：按截图和停留时间：文字量在停留时间内读得完（约 6 字/秒，还要分神看字幕和图） | kimi/screen_zh__a |  | — | open |  |
| I6 | 严重 | 中文屏幕文字（PPT 式画面）·P6 改写 |  | P6 改写 最终 0 分：每处超限或不顺的屏幕文字，都给出更短、可直接替换的写法 | kimi/screen_zh__a |  | — | open |  |
| I7 | 严重 | English on-screen text (slides)·P1 Outline, not prose |  | P1 Outline, not prose 最终 0 分：Only keywords, short phrases, key numbers, labels; no full narration sentences. Count words | kimi/screen_en__a |  | — | open |  |
| I8 | 严重 | English on-screen text (slides)·P2 Divided from narration |  | P2 Divided from narration 最终 0 分：Screen carries structure, numbers, contrasts; narration explains. No verbatim repetitio | kimi/screen_en__a |  | — | open |  |
| I9 | 严重 | English on-screen text (slides)·P3 Hierarchy and consistency |  | P3 Hierarchy and consistency 最终 0 分：What reads first, second; ≤3 levels (title, point, note); numbering, labels, chapter | kimi/screen_en__a |  | — | open |  |
| I10 | 严重 | English on-screen text (slides)·P4 Native phrasing and style |  | P4 Native phrasing and style 最终 0 分：Sentence case headline style; no Chinglish; consistent punctuation (no trailing peri | kimi/screen_en__a |  | — | open |  |
| I11 | 严重 | English on-screen text (slides)·P5 Readable in time |  | P5 Readable in time 最终 0 分：From the screenshot and how long it stays: readable in time (~3 words/s while also reading su | kimi/screen_en__a |  | — | open |  |
| I12 | 严重 | English on-screen text (slides)·P6 Rewrites |  | P6 Rewrites 最终 0 分：For every breach or awkward phrase, a shorter drop-in rewrite | kimi/screen_en__a |  | — | open |  |
| I13 | 主要 | 中文口播（母语听感，盲审）·V1 像真人在讲 |  | V1 像真人在讲 最终 1 分：逐句：自然 / 有点怪 / 很怪。书面腔、讲解腔、翻译腔、念稿感、报菜名式罗列都算怪 | kimi/voice_zh__a |  | — | open |  |
| I14 | 主要 | 中文口播（母语听感，盲审）·V2 衔接与过渡 |  | V2 衔接与过渡 最终 1 分：开场、本期内容、章节转换、举例前后：像一个人顺着思路往下讲，而不是「下面讲第一点」式的模板或目录朗读；上下句接得上 | kimi/voice_zh__a |  | — | open |  |
| I15 | 主要 | 中文口播（母语听感，盲审）·V3 一遍听懂 |  | V3 一遍听懂 最终 1 分：只靠耳朵：一句只带一个新意思；指代清楚（说「这个」时观众知道指什么）；术语先解释再用；数字、同音字不会听错 | kimi/voice_zh__a |  | — | open |  |

## 证据

### I1 严重 · 中文屏幕文字（PPT 式画面） · P1 只列纲要
- a（0 分）：l01–l32 全部标注「无截图」，截图目录也为空，无法取得任何屏幕文字，不能逐屏核对字数、块数或是否只列纲要。
- b（-1 分）：
- 分数：a 0 / b -1 → 最终 0

### I2 严重 · 中文屏幕文字（PPT 式画面） · P2 与口播分工
- a（0 分）：材料只有口播，没有可对照的屏幕原文，无法判断屏幕与口播是否逐字重复、是否引入新说法及术语是否一致。
- b（-1 分）：
- 分数：a 0 / b -1 → 最终 0

### I3 严重 · 中文屏幕文字（PPT 式画面） · P3 层级与体例
- a（0 分）：没有任何截图或可见文字块，无法核验字号层级、阅读顺序、编号、标签与章节名体例。
- b（-1 分）：
- 分数：a 0 / b -1 → 最终 0

### I4 严重 · 中文屏幕文字（PPT 式画面） · P4 中文措辞与排版
- a（0 分）：没有屏幕中文原文和排版画面，无法审查措辞、标点、标题顺口程度及实际排版。
- b（-1 分）：
- 分数：a 0 / b -1 → 最终 0

### I5 严重 · 中文屏幕文字（PPT 式画面） · P5 看得完
- a（0 分）：虽然材料列出部分时长，但 l01–l32 均无截图且无可读屏幕文字，无法结合画面与停留时间判断观众是否看得完。
- b（-1 分）：
- 分数：a 0 / b -1 → 最终 0

### I6 严重 · 中文屏幕文字（PPT 式画面） · P6 改写
- a（0 分）：未能取得屏幕文字，无法定位超限或不顺的原文，也就不能给出可靠的直接替换写法。
- b（-1 分）：
- 分数：a 0 / b -1 → 最终 0

### I7 严重 · English on-screen text (slides) · P1 Outline, not prose
- a（0 分）：No on-screen text is supplied for any screen. Every entry from l01 through l32 contains narration only and explicitly says “(no screenshot)”, so outlines, prose, and hard-limit word counts cannot be checked.
- b（-1 分）：
- 分数：a 0 / b -1 → 最终 0

### I8 严重 · English on-screen text (slides) · P2 Divided from narration
- a（0 分）：With no visible slide copy at l01–l32, division of labor, verbatim repetition, terminology, and narration consistency cannot be assessed; narration alone is not evidence of screen content.
- b（-1 分）：
- 分数：a 0 / b -1 → 最终 0

### I9 严重 · English on-screen text (slides) · P3 Hierarchy and consistency
- a（0 分）：The authorized screenshot directory `materials/screen/en/` is empty, and `screen_en.md` supplies no hierarchy, labels, titles, or text blocks to inspect.
- b（-1 分）：
- 分数：a 0 / b -1 → 最终 0

### I10 严重 · English on-screen text (slides) · P4 Native phrasing and style
- a（0 分）：There is no on-screen English anywhere in s1–s6 to evaluate for native phrasing, headline style, punctuation, parallelism, or awkward headings.
- b（-1 分）：
- 分数：a 0 / b -1 → 最终 0

### I11 严重 · English on-screen text (slides) · P5 Readable in time
- a（0 分）：No screenshots or readable dwell-time evidence is available; moreover, entries such as l03 (−9.2s), l05 (−18.6s), and l32 (−217.4s) have negative durations, so readability in time cannot be established.
- b（-1 分）：
- 分数：a 0 / b -1 → 最终 0

### I12 严重 · English on-screen text (slides) · P6 Rewrites
- a（0 分）：No source screen phrases or specific textual breaches are visible, so responsible drop-in English rewrites cannot be provided without inventing slide content.
- b（-1 分）：
- 分数：a 0 / b -1 → 最终 0

### I13 主要 · 中文口播（母语听感，盲审） · V1 像真人在讲
- a（1 分）：l26「交付、产量是厂商的规模」「客户还得看合格任务」是明显的书面名词堆叠，不像真人顺口讲解；l11「拿实际部署来看」也有念稿感。
- b（-1 分）：
- 分数：a 1 / b -1 → 最终 1

### I14 主要 · 中文口播（母语听感，盲审） · V2 衔接与过渡
- a（1 分）：l11 用「拿实际部署来看」硬起实例，l15「那要是不只在工厂，换到门店呢」绕着换场景；两处串场都不够顺口，按从严条目必改。
- b（-1 分）：
- 分数：a 1 / b -1 → 最终 1

### I15 主要 · 中文口播（母语听感，盲审） · V3 一遍听懂
- a（1 分）：l02 开场直接说「Digit」「GXO」却不交代分别是谁，l07 的「模型」指什么也未说明；l26「看合格任务、人工帮助」缺少明确指标，听一遍不易落实意思。
- b（-1 分）：
- 分数：a 1 / b -1 → 最终 1

