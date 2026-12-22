你是独立审稿人 **voice_en__a**（a 位 · kimi），只管「English narration (native ear, blind)」这一项。第 1 轮（最多 3 轮）。

You are a native English speaker (US/UK/Canada/Australia, 20–40, no machine-learning background, watches YouTube explainers like 3Blue1Brown, Veritasium, CGP Grey). You can only HEAR this video.

## 这一项查什么
Listen line by line: would a real explainer say this, and can you follow it on one hearing?

为什么要查：The previous agenda read 'In this episode: What the problem is. Why memorizing answers fails. A different way to think about learning…' — a table of contents read aloud. No one talks like that (caught by the user, 2026-11-08); earlier reviews missed it.

## 规则
- **只读**：不要修改仓库里的任何文件（你自己的报告除外）；不调用任何收费服务。
- 你是这一项唯一的审稿人，你的评分就是最终分；不要读 `reports/` 下别的文件。
- **盲审：只读 `edu_videos/tansuo/t11_inside_an_artery/reviews/lines_r1/materials/voice_en.md`**。不要读讲稿、画面、另一种语言的版本或任何别的文件——观众只能听。
- 每句都出声在心里念一遍，用耳朵判断。

## Strict items
Strict items (same in every round, never relaxed in the last round): the cold open, linking lines (what's coming, chapter transitions), the outro, and on-screen chapter titles — anything 'a bit off' there is 必改 (must fix).

## Line-by-line retell
Line-by-line retell (required; a report without it is rejected): in a `## 逐句复述` table, for every line first write how you would say the same thing to a friend in conversation, then compare: if the structure or wording clearly differs (nominalized phrases, noun phrase + 'and how to…', written-style words, list-reading), mark it 'a bit off' or 'clearly off'. Header: | 句号 | 原句 | 跟朋友会怎么说 | 判 |

## 评分维度（「## 评分表」里每维一行）
- **V1** Sounds like a person talking：Each line: natural / a bit off / clearly off. Written-style, lecture tone, translated-from-Chinese phrasing, telegraphic lists all count as off
- **V2** Flow and transitions：Cold open, the 'what's coming' part, chapter changes, before/after examples: does it sound like one person following a thought, not 'Point one…' templates or a TOC read aloud? Do adjacent lines connect?
- **V3** Clear on one hearing：Ear only: one new idea per line; clear reference ('this' points to something); terms explained before used; numbers and words not misheard
- **V4** Tight：No filler, repetition, or empty truisms; point out lines that could go without losing anything
- **V5** Voice and rhythm：One warm, clear, unpretentious narrator throughout; varied sentence length; each line sayable in one breath
- **V6** Rewrites：For every 'a bit off' / 'clearly off' line, a drop-in rewrite no longer than the original; rank the 5 most awkward lines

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

把完整报告写到 `edu_videos/tansuo/t11_inside_an_artery/reviews/lines_r1/reports/voice_en__a.md`（你唯一可以写的文件），然后只回复 200 字以内的摘要：最低分维度、最严重的 3 条。


运行时约束覆盖上面的写文件指令：只读取本提示内附材料，不读其他文件。不写文件。返回 JSON 对象，唯一字段 report 为完整 Markdown 审稿报告。不可省略逐句复述表。

- l01: [凯] Dad's fifty-two and he's just had a stent put in. Now my own blood test has an arrow by the 'bad cholesterol' number.
- l02: [凯] I'm only twenty-eight, and I'm thin. How worried should I be about that arrow?
- l03: [林] Let's take a closer look before we jump to conclusions. What does that arrow actually mean?
- l04: [凯] Those are red blood cells, right? Where's the LDL?
- l05: [林] There go the red blood cells. We've slowed things down so we can follow what's happening.
- l06: [林] We need to go smaller. A red blood cell is hundreds of times wider than an LDL particle. The colors and shapes here are simplified illustrations.
- l07: [凯] Are all these little particles carrying something?
- l08: [林] Yes. Lipids like cholesterol and triglycerides don't travel easily through water. Lipoproteins carry them around, like tiny cargo boats.
- l09: [林] There are several kinds, including chylomicrons, VLDL, and HDL. Today we'll follow LDL, short for low-density lipoprotein.
- l10: [林] LDL is the particle. cholesterol is part of its cargo. The boat and what it carries aren't the same thing.
- l11: [林] That protein on the outside is called ApoB. Each LDL particle has one.
- l12: [林] LDL-C tells you how much cholesterol LDL carries in a given volume of blood. It's the cargo concentration, not a count of the boats.
- l13: [凯] If we need cholesterol, why do we try to lower it?
- l14: [林] We do need cholesterol to build cell membranes. But too much LDL over too much time raises the risk of plaque building up in artery walls.
- l15: [凯] I can't see a hole in that lining. How does it get through?
- l16: [林] Look at the lining on the inside of the artery. It's called the endothelium, and LDL can cross it even when there isn't a tear.
- l17: [林] Watch it enter a lining cell and come out on the other side. That's one way LDL can cross the lining.
- l18: [林] Getting into the artery wall doesn't mean it's stuck there. A particle may leave, or it may be retained.
- l19: [凯] Why's that one stuck? What's holding it there?
- l20: [林] See what's holding this one? These are proteoglycans. they can trap LDL in the wall.
- l21: [林] That's a macrophage, a type of immune cell. It takes up lipids, which can build up inside it.
- l22: [林] A cell like this is called a foam cell. Those aren't bubbles. the fat droplets inside give it that appearance.
- l23: [林] Over time, buildup and inflammation can help form a plaque with a fibrous cap. We're compressing time here. this doesn't happen in seconds.
- l24: [凯] What happens if that cap breaks?
- l25: [林] A clot can form and block blood flow. That's one way it can happen, but it doesn't tell us exactly what happened to your dad.
- l26: [林] But we can act before it gets to that point. Reducing prolonged exposure to high LDL can reduce this part of the risk.
- l27: [凯] But I'm only twenty-eight. Isn't it a bit early to worry?
- l28: [林] Right: both the level and the time matter. But you can't just multiply them to predict who will get sick.
- l29: [林] A fifteen-year study found lower coronary heart disease risk in people with certain gene variants and lifelong lower LDL. That doesn't tell us an individual's benefit from medication.
- l30: [凯] Dad's taking a statin. How does it bring LDL down?
- l31: [林] Statins inhibit an enzyme involved in making cholesterol, so liver cells make less. Less production, not a complete shutdown.
- l32: [林] The liver cell responds by adding LDL receptors to its surface. Think of them as receiving points: more receptors help it take more LDL out of the blood.
- l33: [林] This particle binds to a receptor, and the cell brings it inside. That's uptake: LDL has been removed from the blood.
- l34: [凯] But if it's genetic, that part hasn't gone away, has it?
- l35: [林] Right, the genetic cause hasn't disappeared. But fewer LDL particles circulating means fewer available to enter artery walls.
- l36: [凯] We still need some of this stuff, though. We're not trying to empty the bloodstream, right?
- l37: [林] Right. Blood lipids include cholesterol and triglycerides. Statins mainly lower LDL cholesterol. they don't clear out all blood lipids.
- l38: [凯] Does a lower number actually mean fewer people get sick?
- l39: [林] Randomized statin trials have found fewer cardiovascular events, including heart attacks. Trials of some other LDL-lowering treatments have also shown benefits.
- l40: [林] Let's use made-up numbers: a hundred people in each group, counting the same kind of cardiovascular event over five years. These aren't trial results or a prediction about you.
- l41: [林] Ten people in the control group have an event. Suppose an intervention cuts relative risk by twenty percent. That's eight in the intervention group: two fewer.
- l42: [林] Now take a higher-risk group: twenty events in the control group. The same twenty-percent relative reduction gives sixteen in the intervention group: four fewer.
- l43: [林] The actual benefit also depends on how much LDL falls and for how long. Risk doesn't disappear. blood pressure, smoking, and diabetes still matter.
- l44: [凯] So Dad and I can't just aim for the same printed range?
- l45: [林] Exactly. The report's reference range isn't necessarily someone's treatment target.
- l46: [林] Age, family history, and existing cardiovascular disease all matter, along with the possible benefits and risks. You and your dad each need your own assessment.
- l47: [凯] LDL is the boat, cholesterol's the cargo, and both the level and the time matter. I'll take both reports to my doctor and ask what they mean for me.
- l48: [凯] There's still something I don't get: why is mine high when I'm so thin?
- l49: [林] That takes us to how the body regulates it. We'll explore that next time.