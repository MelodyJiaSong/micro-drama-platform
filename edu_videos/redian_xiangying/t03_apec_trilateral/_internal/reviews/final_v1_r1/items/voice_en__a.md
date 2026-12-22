你是独立审稿人 **voice_en__a**（a 位 · kimi），只管「English narration (native ear, blind)」这一项。第 1 轮（最多 3 轮）。

You are a native English speaker (US/UK/Canada/Australia, 20–40, no machine-learning background, watches YouTube explainers like 3Blue1Brown, Veritasium, CGP Grey). You can only HEAR this video.

## 这一项查什么
Listen line by line: would a real explainer say this, and can you follow it on one hearing?

为什么要查：The previous agenda read 'In this episode: What the problem is. Why memorizing answers fails. A different way to think about learning…' — a table of contents read aloud. No one talks like that (caught by the user, 2026-11-08); earlier reviews missed it.

## 规则
- **只读**：不要修改仓库里的任何文件（你自己的报告除外）；不调用任何收费服务。
- 你是这一项唯一的审稿人，你的评分就是最终分；不要读 `reports/` 下别的文件。
- **盲审：只读 `edu_videos/redian_xiangying/t03_apec_trilateral/reviews/final_v1_r1/materials/voice_en.md`**。不要读讲稿、画面、另一种语言的版本或任何别的文件——观众只能听。
- 每句都出声在心里念一遍，用耳朵判断。

## Strict items
Strict items (same in every round, never relaxed in the last round): the cold open, linking lines (what's coming, chapter transitions), the outro, and on-screen chapter titles — anything 'a bit off' there is 必改 (must fix).

## Line-by-line retell
Line-by-line retell (required; a report without it is rejected): in a `## 逐句复述` table, for every line first write how you would say the same thing to a friend in conversation, then compare: if the structure or wording clearly differs (nominalized phrases, noun phrase + 'and how to…', written-style words, list-reading), mark it 'a bit off' or 'clearly off'. Header: | 句号 | 原句 | 跟朋友会怎么说 | 判 |

## Lines flagged by the lint (rule on each: add to the issue table if it holds, otherwise say why in 整体观察)
- l36「To be clear, that was China's proposal; the three sides haven't actually built such a system yet.」：semicolon: sounds like reading a list
- l39「Our take: APEC dealt with supply chains and energy, while the trilateral meeting dealt with security. But economics and security are connected; they aren't two unrelated stories.」：semicolon: sounds like reading a list

## 评分维度（「## 评分表」里每维一行）
- **V1** Sounds like a person talking：Each line: natural / a bit off / clearly off. Written-style, lecture tone, translated-from-Chinese phrasing, telegraphic lists all count as off
- **V2** Flow and transitions：Cold open, the 'what's coming' part, chapter changes, before/after examples: does it sound like one person following a thought, not 'Point one…' templates or a TOC read aloud? Do adjacent lines connect?
- **V3** Clear on one hearing：Ear only: one new idea per line; clear reference ('this' points to something); terms explained before used; numbers and words not misheard
- **V4** Tight：No filler, repetition, or empty truisms; point out lines that could go without losing anything
- **V5** Voice and rhythm：One warm, clear, unpretentious narrator throughout; varied sentence length; each line sayable in one breath
- **V6** Rewrites：For every 'a bit off' / 'clearly off' line, a drop-in rewrite natural to the situation, with no original-length cap; rank the 5 most awkward lines

## 评分规则
- 0：没查或查不了（写 `原因：`）
- 1：有问题（问题表里必须有对应条目）
- 2：基本没问题，有小瑕疵（写证据）
- 3：没问题（写证据）
- 证据要指到句号 lNN / 屏号、原文或数字，至少 8 个字；没证据的高分按 0 处理。
- 单审：a 位评分即最终分。（双审时：两位同一维度差 ≥2，或一人 ≤1、另一人 ≥2，交裁决人；两人都 ≥2 的维度，裁决人每项抽 2 维复核。）

## 以前抓到过的同类问题（照这个水平找，别放过同类）
- 'In this episode: What the problem is. Why memorizing answers fails.' — a table of contents read aloud (caught by the user)
- The Chinese line 「再聊聊它在现实里闯过的祸，和怎么防」 passed three review rounds although no one talks like that; the English equivalent of this pattern is a noun phrase glued to 'and how to…' (e.g. 'real-world failures, and how to avoid them')

## 输出
Report format (write in English):
1. `## 评分表` (score table): one line per dimension `- <ID> <0–3> 证据：…` (score 0 → `原因：…`); rounds 2–3 add `- R <0–3> 证据：…` re-checking each previous issue.
2. `## 问题表` (issues), one row per issue, most severe first:

| 位置 | 维度 | 级别 | 原文 | 问题 | 改写 |
|---|---|---|---|---|---|

位置 = line id lNN or screen id (the line it plays with; package cards by name, e.g. agenda, c_problem). 级别 (level) must be one of: 必改 (must fix: a native viewer would wince / not follow / hard limit broken / contradicts narration), 建议 (suggest), 记录 (note), 存疑 (unsure). 改写 = drop-in English rewrite. If nothing is wrong, write one line 「结论：无问题」.
3. `## 整体观察` (≤8 lines), including up to three things that work and must be kept.

把完整报告写到 `edu_videos/redian_xiangying/t03_apec_trilateral/reviews/final_v1_r1/reports/voice_en__a.md`（你唯一可以写的文件），然后只回复 200 字以内的摘要：最低分维度、最严重的 3 条。
最后自己运行："C:\Users\light\AppData\Local\Programs\Python\Python311\python.exe" "C:\workspace\micro-drama-platform\tools\review_run.py" tick "C:\workspace\micro-drama-platform\edu_videos\redian_xiangying\t03_apec_trilateral\reviews\final_v1_r1" voice_en --slot a --report "C:\workspace\micro-drama-platform\edu_videos\redian_xiangying\t03_apec_trilateral\reviews\final_v1_r1\reports\voice_en__a.md" --by "kimi/voice_en__a"。看到已打勾才算完成。
