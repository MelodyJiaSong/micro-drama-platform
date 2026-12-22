---
worker_id: /root/elephant_language_en_r1
stage: language.en
role: validator
status: complete
blockers:
  - l11 的 support blade-making 是研究报告式搭配，需改为直接口语。
  - l12–l13 重复抽象结论，且 refits connect that ability 费听，需重写或合并。
confidence: high
---

# 英文口语独立审查 r1

审稿人及本人确认身份：`/root/elephant_language_en_r1`；运行时：Codex。仅以 `script.en.md` 为内容输入，按 s1、s2 两条独立短片分别顺序读审。未读中文、提案、证据、其他审稿或作者解释。下列判断只覆盖口语、句间衔接与自然度，不作事实或选题结论；未听合成音频。

结论：**不通过，需修复必改项后由本审稿链复核。** 没有修改源脚本，没有登记通过。

## 逐句：先说给朋友听，再对照原句

覆盖 14/14 句（100%）。每行先写独立口语表达，再判断当前原句；候选表达仅供作者核证，不是事实修订授权。

| 句号 | 我会先怎样跟朋友说 | 与当前原句对照 |
|---|---|---|
| s1 l01 | “How do you get meat off a ten-ton elephant with stone tools—2.6 million years ago?” | 原句悬念清楚，可以说出口。`roughly`、`carcass` 和插入时间让起句稍重，但不构成必改；`with stone tools` 比 `with stone` 更顺。 |
| s1 l02 | “A study published in Nature on December ninth looks at hundreds of stone tools found beside elephant bones in Ethiopia.” | 原句可理解，新闻口播也成立。`A December ninth Nature study examines` 较紧、略像新闻稿；改成左侧属于可选润色。 |
| s1 l03 | “The sharp edge came from a flake chipped off a rock.” | 原句具体、简短，`knocked off a rock` 自然。无需改。 |
| s1 l04 | “Some flakes still fit right back onto the rocks they came from.” | 原句 `the same original stone` 稍重复，但能一遍听懂；无需必改。 |
| s1 l05 | “Chip off a fresh edge, and you've got a cutting tool.” | 原句清楚，口气略像解释步骤，但不生硬。无需必改。 |
| s1 l06 | “And there are tiny marks on the rib that researchers think were made by stone tools.” | 原句可口播。`the actual rib` 有演示讲解感，但 `actual` 稍用力；不是必改。这里只判断措辞，不判断画面是否已交代该肋骨。 |
| s1 l07 | “So a sharp flake could do the cutting. Next, let's take a closer look at this site.” | 原句收尾和下集预告衔接自然。`this particular site` 稍正式，可选改成 `this site`。 |
| s2 l08 | “How did people get meat off an elephant with stone tools? This site in Ethiopia is 2.6 million years old, and it gives us some clues.” | 原句能独立开场，提问到现场线索的衔接顺；`with stone` 可选改成 `with stone tools`。不要求观众看过 s1 才能理解这句。 |
| s2 l09 | “The rib has a few tiny grooves running side by side.” | 原句 `a group of tiny, parallel grooves` 比朋友聊天略精确，但属于自然科普用语。无需改。 |
| s2 l10 | “Those grooves—and the finer scratches inside them—helped researchers recognize cuts made by stone tools.” | 原句 `finer lines inside` 省去了 `them`，略紧但指代仍能跟上。可选补成 `finer lines inside them`；不是必改。 |
| s2 l11 | “Some flakes fit back together. Where they were found among the bones suggests people were making stone tools right beside the carcass.” | 原句前半具体自然，后半 `Their locations among the bones support blade-making at the carcass` 突然转成报告摘要：地点成了主语，`support blade-making` 需要听众自己补成行为。列为必改 M1。 |
| s2 l12 | “That suggests they were making tools here to cut up this elephant.” | 原句 `This links making stone tools with processing this particular elephant` 把具体动作写成抽象关系，`processing this particular elephant` 也明显偏论文表达；单句能懂，但与 l13 连用成为重复总结。与 l13 一起列为必改 M2。左侧含目的关系，作者如无此依据，应采用下面 M2 更保守的合并候选。 |
| s2 l13 | “So a sharp flake could cut meat. Here, the marks on the rib and the stone pieces that fit back together connect those tools to this elephant.” | 原句 `bone marks and refits connect that ability to the carcass` 是本稿最费听处。`refits` 此前没有按口语命名，`that ability` 又要求回指抽象能力；整句像给研究结论写标签。与 l12 重复，列为必改 M2。 |
| s2 l14 | “But we still don't know whether they hunted the elephant, worked together, or shared the meat.” | 原句自然、边界清楚，三项并列是正常口语，不属于机械清单。可选把 `it` 换成 `the elephant`；无需必改。 |

## 必改项与直接修法

### M1：l11 后半句

原文：`Their locations among the bones support blade-making at the carcass.`

问题：`support blade-making` 不是普通讲述里的自然搭配，听者要把名词关系重新翻成“人在哪里做了什么”。不涉及评价 blade 的科学分类。

直接替换候选（l11 全句）：`Some flakes fit back together. Where they were found among the bones suggests people were making stone tools right beside the carcass.`

### M2：l12–l13 合并重复总结，去掉抽象回指

原文：`This links making stone tools with processing this particular elephant.` / `Sharp flakes made cutting possible. Here, bone marks and refits connect that ability to the carcass.`

问题：两句都在说“工具制作/切割能力与这具象尸联系起来”，信息推进小，表达却越来越抽象。`processing`、`refits`、`that ability` 连用，在短视频里不像人顺着具体证据讲事。

保守合并候选：将 l12 改为 `Together, the marks on the rib and the stone pieces that fit back together link making tools here to cutting up this elephant.`，删除 l13 后直接接现有 l14。该句保留“证据形成联系”的限定，没有写成证明狩猎或协作。作者可继续压短，但须核对事实强度。若 l12、l13 都保留，则需分别给出不同的新信息，不能仅换词保留重复结论。

## 分数与范围

| 维度 | 0–3 | 依据 |
|---|---:|---|
| naturalness | 2 | 大部分句子自然，s1 能顺口讲完；s2 l11–l13 局部转成论文摘要语体。 |
| logical_flow | 2 | 两条各自开场成立；s2 从骨痕到石片再到结论可跟上，但 l12–l13 连续总结让结尾停滞。此分数只评口语衔接。 |
| no_ai_tone | 1 | l11–l13 的抽象关系、术语换称和重复结论形成明显模板式解释感，尚未达到通过线。 |

必改项：M1、M2。可选润色不会单独阻止通过。首次审查已经完成；修复后的通过尚未发生。报告冻结后不覆盖修改，复核应另留新版本。
