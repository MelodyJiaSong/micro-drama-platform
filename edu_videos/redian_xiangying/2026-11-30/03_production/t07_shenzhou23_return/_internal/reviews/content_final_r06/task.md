# content.final r06 · 原独立概念审稿人复核

你是 `followup239-concept-final-r03`，继续本人 r03→r05 概念审查链，可读取本人 r05 报告，不读视觉报告。用户反馈后主画面统一由952×1080放大到1040×1160；中文l04使用更慢的新配音，s4由10秒延长到12秒，后续段顺延2秒，中文总长86秒；英文89秒。台词和事实边界未改。不要预设通过，不修改被审材料。

仓库：`C:/workspace/micro-drama-platform`，本期：`edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return`。

## 要求

1. 用 ReadMediaFile 查看当前两版完整成片，中文 `[0,86]`、英文 `[0,89]`，ffprobe确认1080×1920。不得沿用r05视频、SHA或结论。
2. 对照当前双语脚本、timeline、SRT、字幕清单、event_map、模块2 event_contract/selling_points/03_handoff，确认事件、成功限定与科学未知边界未变。
3. 重点检查中文38—50秒l04更慢的节奏是否仍连贯，后续顺延是否保持声画顺序；放大画面不造成新的概念误导。其余内容不应改变。
4. `clarity/coherence/context_sufficiency/conciseness` 全部≥2且必改清零才 passed。`production_approved=false`，远程ASR未做。

当前SHA：中文 `59112d386001faf357a5d99f1684a178e433fbd532c7c45a283c5ce434d1f376`；英文 `ad4a0566860bae1d614e62504749c4be2f2bd5d699284f43a15520437f982bb3`；中文timeline `24c50092a0b3b4d5b0d8b199f3ff9cb86996b3f34a1663d5da67afd67bc211b0`；中文SRT `9b749a8d5e3b29551b8c118718ad0104149cb7e536e752a476a706141ca25866`。

## 报告与登记

- 写本目录 `report.md`：完整覆盖、定点证据、四项评分、必改、未验项、当前SHA。
- 若通过，写 `work/record.json`：`mechanism_version:2`、`reviewer/attested_by:followup239-concept-final-r03`、`runtime:kimi`、实际`frozen_at`、`status:passed`、`blockers:[]`、`production_approved:false`、`concept_scores`、`inputs`、`coverage`、`self_attestation`。
- `inputs` 至少 `script_zh/script_en/video/video_en/edit_timeline/edit_timeline_en/subtitles/event_contract/event_map/selling_points/creative_plan`，均为仓库相对POSIX路径和实际SHA。`coverage={scope:actual_video,method:真实方法,duration_seconds:89,ranges:[[0,89]],unverified:[],languages:[zh,en],language_ranges:{zh:[[0,86]],en:[[0,89]]}}`。
- 在仓库根目录本人运行：`python tools/hotspot_review_gate.py record edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return --item content.final --record <r06目录>/work/record.json --reviewer followup239-concept-final-r03`。
- 回复结论、评分、报告与登记实际结果。
