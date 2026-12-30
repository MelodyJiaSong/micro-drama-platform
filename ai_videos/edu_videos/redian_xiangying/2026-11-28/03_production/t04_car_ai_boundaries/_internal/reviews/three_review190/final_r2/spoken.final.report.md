---
worker_id: /root/spoken190
stage: final-subtitle-text-review
role: validator
level: final-text-and-grouping
work_unit_id: t04_car_ai_boundaries_three_review190_final_r2
status: complete
blockers: []
confidence: high
---

# 最终字幕局部同链复核 r2

**中文 scope-pass；英文 scope-pass。EN-L23-WRAP 已修复，当前职责必改清零。** 本人 `/root/spoken190`，runtime `codex`。本结论仅限最终字幕文本、cue语义分组、否定范围及行内折行；**unheard：未听实际音频、未做ASR、未连续动态观看，未检验音画同步或真实口播对应时间**。不以技术播放前进代替听声。

## 本轮实际输入

| final_r2 冻结文件 | SHA-256 |
|---|---|
| captions.zh.srt | 4c703ed82b9a57ba173bb2e35e5dd08f3f5d1b9d34ff1c3750bf44b9e75412dd |
| captions.en.srt | a4b9c97372cb253373491cc5f895218ac8809196d825da01fe3bae08647ef9ab |
| captions.zh.ass | 164c7331e1d0c8486b31bc3d68086fe1ee96c13ac239c7136d7bc296c3c9d86a |
| captions.en.ass | afdb94224905d7e786aa71e865434513874946e0e59c6ce890f2ab2c7b8e6937 |

影片版本仅从本轮 `source_bindings.json` 识别：中文影片 SHA `f15d346f9249e4b9bcd657246fb9a9da3786315528423a6020b101682c1105cf`；英文影片 SHA `afa587419896c2b47fb099c49d2d61da558dc67f94100824c3657d842e861934`。这不表示本人完整观看或听审了这两条影片。价格画面、画面重复及视觉质量仍由对应职责复核。

## 唯一修复项

英文 l23第1个cue、SRT cue54，`00:02:41,350–00:02:45,037`，现为：

```text
The concrete options here are
Deepal's two AI LiDAR editions,
```

两行29/31字符，专有词组 AI LiDAR 保留同一行。与 final_r1 逐cue比对，**英文仅此处行内换行改变**，文字、标点、cue数量及所有SRT时码没有改变；中文SRT字节完全未变。两语ASS的 `Caption` 事件文本与各自最终SRT逐cue一致。

本人实际查看 `frames/en_018_163.194.jpg`（163.194秒），图中两行与上述修法一致，AI LiDAR 未再跨行。只抽查这张局部静帧，不宣称本轮完整动态观看或逐帧验证。

## 一致性核对

- 中文74/74个cue、英文69/69个cue，分别对应已审27/27条讲稿。全量SRT及ASS `Caption` 事件按序与 caption_r3 冻结计划一致，没有漏句、加句、调序或新增cue；已审数字显示保持原样。
- 24项既有明确行内折行全部精确保留：中文16项、英文8项。另核对本轮新增的英文cue54修法。全部SRT cue最多两行，中文每行≤18字，英文每行≤48字符。
- 两语 l17 的否定框架与收费命题仍在同一个cue、共同两行显示，没有退回独立肯定字幕。
- ASS另有 Source / Head / Tag 事件；本轮只核 Caption 事件，不把来源条、画面标签或视觉审查计入本职责通过。

**必改：无。** 本报告与record冻结后，仅给当前字幕文本/分组范围的通过。原 `language.zh` / `language.en`、caption_r3及final_r1旧记录均保留未动；未听审、ASR、完整视频播放与音画同步边界不因这次局部通过而改变。
