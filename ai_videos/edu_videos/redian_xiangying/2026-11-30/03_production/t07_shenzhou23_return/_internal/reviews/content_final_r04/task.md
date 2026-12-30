# content.final r04 · 原独立概念审稿人复核

你是 `followup239-concept-final-r03`，本次继续你本人 r03 的同一独立概念审查链。你可读取自己 r03 的报告与本任务，不要读视觉报告。视觉重剪已落实：s2/s3/s6/s7改用现有真实任务/返回视频，s4b避开孔洞时段，s7最后2秒简洁祝贺落版，竖屏字幕缩小下移。不要预设通过，不修改被审材料。

仓库：`C:/workspace/micro-drama-platform`。本期：`edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return`。

## 复核要求

1. 用 ReadMediaFile 查看当前两版完整成片，中文 `[0,84]`、英文 `[0,89]`，ffprobe 确认1080×1920；不能用 r03 视频或结论替代。可抽帧辅助，但不能冒称视觉动态播放或做视觉吸引力评分。
2. 对照当前 `script.md`、`script.en.md`、两份timeline、两份SRT、`production/subtitles.json`、`production/event_map.json`，以及模块2的 `event_contract.json`、`selling_points.md`、`03_handoff.md`，复核概念和事实/未知边界未因重剪改变。
3. 特别检查：真实视频没有误导事件身份；s4b不再出现材料孔洞又恢复；s6/s7仍庆祝官方既定任务成功并欢迎回家，不提前宣布近一年后的材料结论，不恢复结尾反复否定。
4. `clarity/coherence/context_sufficiency/conciseness` 每项0–3，全部≥2且必改清零才 passed。`production_approved=false`，远程ASR未提供，不冒称转写质检。

## 报告与本人登记

- 报告：`C:/workspace/micro-drama-platform/edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/_internal/reviews/content_final_r04/report.md`，写明完整覆盖、逐段证据、四项评分、必改、未验项和当前SHA。
- 若通过，写 `work/record.json`：`mechanism_version:2`、`reviewer/attested_by:followup239-concept-final-r03`、`runtime:kimi`、实际`frozen_at`、`status:passed`、`blockers:[]`、`production_approved:false`、`concept_scores`、`inputs`、`coverage`、`self_attestation`。
- `inputs` 至少含 `script_zh/script_en/video/video_en/edit_timeline/edit_timeline_en/subtitles/event_contract/event_map/selling_points/creative_plan`，均为仓库相对POSIX路径与实际SHA。`coverage={scope:actual_video,method:真实方法,duration_seconds:89,ranges:[[0,89]],unverified:[],languages:[zh,en],language_ranges:{zh:[[0,84]],en:[[0,89]]}}`。
- 在仓库根目录由你本人执行：`python tools/hotspot_review_gate.py record edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return --item content.final --record <r04目录>/work/record.json --reviewer followup239-concept-final-r03`。
- 最后回复复核结论、评分、报告路径与登记实际结果。
