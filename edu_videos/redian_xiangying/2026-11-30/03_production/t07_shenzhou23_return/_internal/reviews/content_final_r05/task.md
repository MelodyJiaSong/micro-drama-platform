# content.final r05 · 原独立概念审稿人最终复核

你是 `followup239-concept-final-r03`，继续本人 r03→r04 的概念审查链，可读取本人 r04 报告，不读视觉报告。r04 仅因中文 s4b 孔洞闪烁未通过。作者现将 s4 整段改为连续 s4a，淘汰 s4b；其他段不变。不要预设通过，不修改被审材料。

仓库：`C:/workspace/micro-drama-platform`，本期：`edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return`。

## 复核要求

1. 用 ReadMediaFile 查看当前两版完整成片，中文 `[0,84]`、英文 `[0,89]`，ffprobe 确认1080×1920。不能用 r04 视频或结论替代，抽帧仅作辅助，不冒称视觉动态播放。
2. 对照当前双语脚本、timeline、SRT、字幕清单、event_map、模块2 event_contract/selling_points/03_handoff，复核概念、真实素材身份和科学未知边界未变。
3. 重点确认中文38—48秒、英文39—53秒不再出现材料孔洞或恢复，成功仍只指官方既定任务，结尾不提前宣布近一年后的材料结论，也不恢复反复否定。
4. `clarity/coherence/context_sufficiency/conciseness` 全部≥2且必改清零才 passed。`production_approved=false`，远程ASR未做。

## 报告与登记

- 写 `C:/workspace/micro-drama-platform/edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/_internal/reviews/content_final_r05/report.md`：完整覆盖、定点证据、四项评分、必改、未验项、当前SHA。
- 若通过，写 `work/record.json`：`mechanism_version:2`、`reviewer/attested_by:followup239-concept-final-r03`、`runtime:kimi`、实际`frozen_at`、`status:passed`、`blockers:[]`、`production_approved:false`、`concept_scores`、`inputs`、`coverage`、`self_attestation`。
- `inputs` 至少 `script_zh/script_en/video/video_en/edit_timeline/edit_timeline_en/subtitles/event_contract/event_map/selling_points/creative_plan`，均为仓库相对POSIX路径和实际SHA。`coverage={scope:actual_video,method:真实方法,duration_seconds:89,ranges:[[0,89]],unverified:[],languages:[zh,en],language_ranges:{zh:[[0,84]],en:[[0,89]]}}`。
- 在仓库根目录本人运行：`python tools/hotspot_review_gate.py record edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return --item content.final --record <r05目录>/work/record.json --reviewer followup239-concept-final-r03`。
- 回复结论、评分、报告与登记实际结果。
