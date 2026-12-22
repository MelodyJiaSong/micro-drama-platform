---
worker_id: /root/spoken190
stage: final-subtitle-text-review
role: validator
level: final-text-and-grouping
work_unit_id: t04_car_ai_boundaries_three_review190_final_r1
status: complete
blockers: [EN-L23-WRAP]
confidence: high
---

# 最终字幕文本与分组独立复核

**中文 scope-pass；英文 failed，仅一处专有词组折行必改。** 本人 `/root/spoken190`，runtime `codex`。本轮只审最终 SRT 的文本、cue 分组、否定范围和行内折行，并抽看四张对应字幕帧。范围不是完整成片语言听感审查；**实际音频未听审，没有 ASR 核验，没有连续动态观看或音画同步通过结论**。不以文件可播放、进度前进或技术导出成功代替听声。

原 `language.zh` / `language.en` 和 caption_r3 语义通过记录未修改。此前通过的是冻结讲稿及字幕分组计划；本轮发现的是自动折行在最终导出中的具体执行问题。

## 实际材料与覆盖

| 最终字幕 | SHA-256 | 实际核对 |
|---|---|---|
| renders/exports/three-review190/captions.zh.srt | 4c703ed82b9a57ba173bb2e35e5dd08f3f5d1b9d34ff1c3750bf44b9e75412dd | 74/74 cue，对应27/27条已审讲稿 |
| renders/exports/three-review190/captions.en.srt | 04773ead53f15fa2bc27ea8cf78decadfe0b85922d485f0663a0f4a7589a36ae | 69/69 cue，对应27/27条已审讲稿 |

对照 caption_r3 冻结计划：中文 SHA `4a699f5575a31e97b887178dfc857b0f38b8eccca966daff4bb818eebfbed320`，英文 SHA `cbc74aac04adbd7c4f3101ab856e0b2631ff99ca679c3a42a44c2fe06c534fbf`。

两份 SRT 每个 cue 去除行内换行后，均按序精确对应已审 `display_groups`，其 display/spoken 的数字显示与讲稿对应沿用已审计划。没有漏句、增句、调序或把一句再拆成额外 cue。全部24项明确 `wrap_overrides` 均精确保留，两语均最多两行，中文每行≤18字、英文每行≤48字符。

## 唯一必改：EN-L23-WRAP

英文 cue **54**，l23第1组，**00:02:41,350–00:02:45,037**：

```text
The concrete options here are Deepal's two AI
LiDAR editions,
```

虽然字符上限合格，且两行在同一个 cue 内，但自动折行把专有词组 **AI LiDAR** 拆开。前轮明确保留的“自动折行仍须保护专名”在此未做到。只调整该 cue 的行内换行即可，原文、标点、cue边界和时轴不变：

```text
The concrete options here are
Deepal's two AI LiDAR editions,
```

两行29/31字符。该修法是同 cue 两行共同显示，不是再加一个依次显示的字幕。本轮不要求改写其他字幕或已审旁白。

## 修法保留与实际帧抽查

| 核对点 | 最终 SRT 范围 | 实际抽看帧 | 结果 |
|---|---|---|---|
| 中文 l17 否定末cue，cue47 | 00:02:07,358–00:02:12,880 | frames/zh_039_130.119.jpg，130.119s | “这也不能说明”与完整收费命题同时两行显示，未回退到独立肯定字幕。 |
| 英文 l17 否定末cue，cue40 | 00:01:58,391–00:02:02,940 | frames/en_038_120.666.jpg，120.666s | “That alone doesn’t mean”与命题同时两行显示，否定修法保留。 |
| 中文 l13 价格，cue35 | 00:01:34,815–00:01:38,430 | frames/zh_024_96.623.jpg，96.623s | “限时权益价是”及完整14.99万到15.99万元共同显示，数字与单位未截断。 |
| 英文 l13 价格，cue29 | 00:01:28,350–00:01:32,530 | frames/en_024_90.440.jpg，90.440s | L07 AI LiDAR与完整149,900 to 159,900 yuan清楚显示，修法未丢。 |

以上路径相对本 final_r1 目录。实际按 frames.zh/en.json 的时间与路径选取并用图像查看工具逐张查看；四张静帧只证明这些采样时点，不宣称覆盖整段动态。其他姓名、品牌、数字与价格的检查来自全量 SRT；实际渲染没有逐帧穷举。

英文部分自动折行留下一个短词在第二行（如 offers、differ），属于可选排版优化；没有删词、拆价格或颠倒语义，不列为新增必改。只需修复 EN-L23-WRAP 并沿原链复核对应最终 SRT 的新 SHA。

**冻结结论：中文最终文本/分组 scope-pass；英文仍有上述一处必改。实际音频、ASR、完整播放和音画同步保持未审。**
