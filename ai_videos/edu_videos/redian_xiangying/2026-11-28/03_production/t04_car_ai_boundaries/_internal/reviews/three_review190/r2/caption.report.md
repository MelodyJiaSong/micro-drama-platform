---
worker_id: /root/spoken190
stage: caption-grouping-review
role: validator
level: semantic-grouping
work_unit_id: t04_car_ai_boundaries_three_review190_caption_r2
status: complete
blockers: [CAP-ZH17, CAP-EN17]
confidence: high
---

# 字幕短句分组独立复核

**结论：failed，须修改两种语言 l17 的否定句分组。** 本项为 **semantic grouping only / actual timing not ASR**。没有生成或听审音频，没有验证实际字幕时间、播放速度、画面或动态折行。此前中英文讲稿通过记录保持原样；本报告仅对本次两份字幕计划作结论。

本人 `/root/spoken190`，runtime `codex`。读取当前两份字幕计划，程序比对它们与本人已审的 r2 冻结讲稿，并逐个检查全部 cue 的语义边界。未读他审、旧184报告或作者写作解释；不因分组沿用旧版而自动继承通过。

| 输入 | SHA-256 | 实际覆盖 |
|---|---|---|
| production/caption_plan190.zh.json | 0eb6a00ccdb98e08afccc89221a27aebd589abd31dbf64f592a95f8b221d7de7 | 27/27 条，76/76 cue |
| production/caption_plan190.en.json | b7c7d036012cd8cc4a6736f067b9cf0b8ce9884a324dd9ff6c116de24314551f | 27/27 条，70/70 cue |

对照冻结稿：中文 SHA `9e5d621fd44ca0c5140b5ba0ae72dcf1a1c38897c278cacfb1833fd115fa3257`；英文 SHA `90e5a7bef0b2fa98aa9f4652275ccfd33f44c7d416733f7d6c2c48372b3b2e88`。每条 `text` 与冻结稿相同；中文直接拼接、英文以单个空格连接 `spoken_groups`，均完整按序还原，没有漏字、增字、调序。两语 spoken/display 分组数量逐条相同。

## 必改与精确替换

**CAP-ZH17**：现有最后三条 cue 为“这也不能说明，”／“前面承诺免订阅费的那些车主，”／“以后一定要交钱。”。在一次只显示一个 cue 时，最后一句失去否定框架，字幕独立变成肯定收费。应把这三个 cue 合为一个。合并后29字，可在两行18字内显示，不必改任何原文。

中文 l17 的 `spoken_groups` 和 `display_groups` 均替换为：

```json
[
  "哪天之前买车能享受免费升级，",
  "今后向谁收费、收什么、什么时候收，",
  "细则还没出全。",
  "这也不能说明，前面承诺免订阅费的那些车主，以后一定要交钱。"
]
```

最后一个 cue 建议行内折为：

```text
这也不能说明，前面承诺免订阅费的
那些车主，以后一定要交钱。
```

两行分别16/13字，同一时刻共同显示，否定框架始终保留。

**CAP-EN17**：现有最后两条 cue 为“That alone doesn’t mean”／“buyers promised free access will later have to pay.”。后者同样会独立显示为肯定命题。应合并，75字符可在两行48字符内显示。

英文 l17 的 `spoken_groups` 和 `display_groups` 均替换为：

```json
[
  "We still don’t know the cutoff for free access,",
  "who would be charged later,",
  "for which services, or when.",
  "That alone doesn’t mean buyers promised free access will later have to pay."
]
```

最后一个 cue 建议行内折为：

```text
That alone doesn’t mean buyers promised
free access will later have to pay.
```

以上是行内折行，不是再拆成两个依次显示的 cue。替换后中文应为74个 cue、英文69个 cue；原文及先后顺序均不变。

## 姓名、价格与专有名词

现有 cue 边界未拆开靳玉志、房楠、Jin Yuzhi、Fang Nan；品牌名、S07/L07、ADS、AI LiDAR、God's Eye 均未被拆坏。中文 display 对年份、车名数字、价格和版本数作了可对照的数字显示；没有改变149,900–159,900及149,900–169,900两个区间、限时/起价或车型对应关系。

中文共15个 display cue 超过18字，最长27字；英文共29个超过48字符，最长82字符。均有可在两行上限内保留名字/数字的折法。计划尚未提供实际折行结果，因此只能确认“能安全折行”，不能声称实际渲染已验收。禁止机械按第18字或第48字符截断，不能靠删掉名称/数字适配宽度。

中文全部超18字 cue 的安全折行建议如下；`／`仅标识同一 cue 内换行，不新增 cue：

| 条目 / 当前cue序号（1起） | 建议两行 |
|---|---|
| l01 / 2 | 引望首席执行官靳玉志／发布了辅助驾驶新品牌：星驰。 |
| l06 / 1 | 另一个品牌，华为的ADS，／未来主要面向自动驾驶。 |
| l07 / 2 | 但这不意味着，／装在车上的功能和体验就一样。 |
| l08 / 1 | 这次首搭，具体是／深蓝S07和L07的AI激光版， |
| l09 / 1 | 而且，深蓝十月就介绍过／S07的部分泊车功能。 |
| l10 / 3 | 这些车交付就能用／城区领航和泊车等辅助。 |
| l12 / 2 | 哪天推送、具体多哪些功能，／目前还没讲清楚。 |
| l13 / 3 | 限时权益价是／14.99万到15.99万元。 |
| l16 / 1 | 但同一次采访，他也提到，／以后会收订阅费。 |
| l20 / 2 | 就已经有厂商公布过／普通家用车价位的辅助驾驶车型。 |
| l21 / 1 | 比亚迪也分／600、300和100版本。 |
| l23 / 1 | 这次的具体选择，／就落在深蓝这两款AI激光版上， |
| l25 / 1 | 真到选车时，／还是得拿具体车型、具体版本来比。 |
| l29 / 1 | 官方预计，2027年会有／超过10款搭载星驰的新车上市。 |
| l30 / 1 | 接下来就看，／正式升级哪天推、加了什么， |

英文按空格选词边界即可形成两行；需把姓名、品牌词组、年份念法与价格单位当整体保护。几个重点折行可直接使用：

| 条目 / 当前cue序号 | 建议两行 |
|---|---|
| l06 / 1 | Huawei's other brand, ADS, is meant to／focus on automated driving in the future. |
| l06 / 2 | That doesn't mean today's ADS-equipped cars／can already drive themselves. |
| l10 / 1 | In a November twenty-seventh interview,／Deepal’s Fang Nan said |
| l13 / 1 | The L07 AI LiDAR edition's limited-time／offer ranges from 149,900 to 159,900 yuan. |
| l15 / 1 | Fang said AI LiDAR editions already sold／would get the twenty twenty-seven upgrade |
| l18 / 2 | much earlier, on February tenth,／twenty twenty-five. |
| l24 / 2 | with the upgrade planned／for twenty twenty-seven. |

其余 cue 分组可保留。l01 日期、l13完整价格、l22比较句、l23车型与起价、l24免费承诺都可在同一 cue 两行显示，不需要为了视觉宽度再砍成几个残句。英文 l06 的 doesn't mean 与后续命题在同一个 cue；中文 l07 的“但这不意味着”也和后续命题在同一个 cue，没有像 l17 那样切成独立肯定字幕。

复核只需检查两份 l17 替换、拼回一致性与对应行内折法，并重新取字幕计划 SHA。实际配音后仍须核对真实起止时间、速度与声画同步；本报告不作这部分通过结论。
