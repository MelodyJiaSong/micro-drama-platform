---
worker_id: followup237-language-zh-r03
stage: 3
role: validator
work_unit_id: shenzhou23_l04_audio_r06
status: passed
blockers: []
confidence: 0.96
production_approved: false
audio_listened: true
remote_asr: not_performed_unavailable
current_video:
  path: edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.mp4
  sha256: 59112d386001faf357a5d99f1684a178e433fbd532c7c45a283c5ce434d1f376
  fps: 30
current_srt:
  path: edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.srt
  sha256: 9b749a8d5e3b29551b8c118718ad0104149cb7e536e752a476a706141ca25866
new_take:
  path: edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/audio/repair/l04_r06/lines/l04_s2.wav
  sha256: df4b24dc9d79794c6540c2b79de40141685f1c3c36174a8d82bb4dbae339f046
---

# 中文 l04 实际配音定点复核（r06）

## 实际回听范围与方法

- 用 ReadMediaFile 回听当前中文成片及旧版 r05 成片，并分别截取 **36—53 秒**连续复听，覆盖 l03 收尾、完整 l04（38—50 秒）及 l05 开头转场。
- 将新 take `l04_s2.wav` 与旧 take `l04_s1.wav` 分别无滤镜封装为 MP4 后回听干声，区分配音自身问题与成片配乐底声。未使用本地模型转写。
- 当前成片经 ffprobe 确认为恒定 30fps、86 秒；本轮只审音频与字幕同步，不重审视觉或概念。

## 旧新对照与听感结论

- **节奏**：旧版 l04 的长句推进偏急，尤其“把它和单位面积重量相同的铝样品一起放到舱外”字间较拥挤。新 take 明显更从容，句内层次与句间停顿更清楚，没有为填满画面而赶字，也没有拖出异常空停。
- **清晰度**：新 take 中“石墨烯屏蔽材料”“单位面积重量相同”“太空辐射和冷热考验”等词组均能一遍听清，字尾完整；未听到明显吞字、咬字破损或音节缺失。
- **杂音与音色**：新干声及当前成片混音中均未再听到旧版那种明显杂音或毛刺；未听到明显电流声、爆音或断裂。与 l03、l05 相比，说话人音色、远近感和音量衔接自然，没有突兀的换声或修词接缝。
- **相邻转场**：l03 收尾至 l04 起句、l04 收尾至 l05“另一项更有意思”的进入都顺畅。其余六句只核对了本次范围内的衔接，未重新逐句审文本。

## 四组字幕同步

| 字幕组 | 时间 | 可听句子 | 结论 |
|---|---|---|---|
| 15 | 38.350—41.311 | 四项里，先看石墨烯屏蔽材料 | 起止与发声对应 |
| 16 | 41.311—45.037 | 把它和单位面积重量相同的铝样品一起放到舱外 | 长句完整落在组内，切点跟得上停顿 |
| 17 | 45.037—47.503 | 接受一年的太空辐射和冷热考验 | 与可听句子同步 |
| 18 | 47.503—48.994 | 再拿回来比谁更能扛 | 收尾与字幕消失点对应 |

四组均未听到明显抢字、滞后或跨组错位；字幕分段与实际停顿一致。

## 必改项与结论

**必改项：0。结论：`passed`。**

新 l04 相比旧版更从容、清晰，原先语速偏快与明显杂音的问题在本次定点回听中已不再构成必改；当前四组字幕同步，邻近句衔接无突兀。

本结论仅为当前中文成片 l04 的实际听审，**不表示制作批准，不写 gate record**。远程 ASR 不可用，未做远程或本地转写；完整视觉审查、完整概念审查及其余六句逐句复审不在本轮范围内。
