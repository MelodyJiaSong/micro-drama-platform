---
worker_id: /root/spoken190
stage: caption-grouping-review
role: validator
level: semantic-grouping
work_unit_id: t04_car_ai_boundaries_three_review190_caption_r3
status: complete
blockers: []
confidence: high
---

# 字幕语义分组同链复核 r3

**结论：中文 passed，英文 passed；两项必改清零。** 本人 `/root/spoken190`，runtime `codex`。范围为 **semantic grouping only / actual timing not ASR**，没有生成或听审音频，没有检验实际时轴、播放速度、渲染画面或同步。原 `language.zh` / `language.en` 冻结记录未改。

| 本轮实际读取的冻结计划 | SHA-256 |
|---|---|
| caption_r3/caption_plan.zh.json | 4a699f5575a31e97b887178dfc857b0f38b8eccca966daff4bb818eebfbed320 |
| caption_r3/caption_plan.en.json | cbc74aac04adbd7c4f3101ab856e0b2631ff99ca679c3a42a44c2fe06c534fbf |

核对 r2 冻结失败计划，旧字节 SHA 分别为 `0eb6a00ccdb98e08afccc89221a27aebd589abd31dbf64f592a95f8b221d7de7` / `b7c7d036012cd8cc4a6736f067b9cf0b8ce9884a324dd9ff6c116de24314551f`，与旧失败报告一致。实际差异只有两语 l17 的 spoken/display 分组合并以及 `wrap_overrides`；其余讲稿、分组、场镜位置和计划顶层字段没有变。未读其他审稿人的报告或作者解释。

## 必改复核

| 问题 | 当前修法与证据 | 本人结论 |
|---|---|---|
| CAP-ZH17 | 最后三组合为一个29字 cue：“这也不能说明，前面承诺免订阅费的那些车主，以后一定要交钱。”；第4个 cue 的 `wrap_overrides` 为同 cue 两行，16/13字。 | 已修复。否定框架与收费命题共同显示，不再出现脱离限定的独立肯定字幕。 |
| CAP-EN17 | 最后两组合为一个75字符 cue：“That alone doesn’t mean buyers promised free access will later have to pay.”；第4个 cue 的两行38/36字符。 | 已修复。同一 cue 保留 doesn't mean，不再单独显示肯定命题。 |

上述替换与本人 r2 精确建议完全相同。行内 `\N` 不增加 cue；本报告按两行共同显示的计划语义判断，不声称已验证播放器实际执行。

## 变更与完整拼回检查

- 中文27/27条、74/74个 cue；英文27/27条、69/69个 cue。逐条 `text` 均与已审 r2 冻结讲稿相同，`spoken_groups` 仍完整按序拼回，没有新增、漏字或调序；spoken/display 分组数量逐条对应。
- 前轮22项安全折行均已逐个写入并与原建议核对相同；另加两语 l17 各1项，共24项：中文16项，英文8项。逐项验证 `\N` 两侧仍属于同一 cue，中文各行≤18字，英文各行≤48字符，均恰为两行。
- 去掉中文行内换行、将英文行内换行还原为单个空格后，24项均精确还原对应 display cue。姓名、品牌、车型、年份、价格和单位没有在这些折行中被截坏；没有为适配行宽删字。
- 原本没有改动的 cue 沿用前轮语义结论，不扩大重审。其余英文自动折行仍须按词边界保护姓名、数字和专名；本轮仅确认已写入的24项 override及现有分组，不继承为最终渲染通过。

**必改：无。** 本报告只放行上述冻结计划的语义分组及明确行内折法。音频生成后，真实起止时间、阅读速度与声画同步继续保持未验；不以本次文本比对代替 ASR 或听审。
