# visual.final r04 · 原独立视觉审稿人复核

你是 `followup239-visual-final-r03`，本次继续你本人 r03 的同一独立视觉审查链，不是换一位审稿人。你可读取自己 r03 的 `report.md`、`work/play_full.py` 和本任务；不要读概念报告。作者已按你的 B1/B2/B3 做局部重剪，不要预设通过，也不要修改被审材料。

仓库：`C:/workspace/micro-drama-platform`。本期：`edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return`。

## 本轮必须重查的实际改动

- B1：竖屏字幕字号/底边距已调整；来源仍是独立单行底栏。检查 r03 点名的中文 cue16、英文 cue16/35/41 及其余全部字幕中点和换句，不得只查静帧。
- B2：s4b 不再使用出现孔洞的时段，改为原视频 0—1.8 秒与 5.2—7.042 秒两个完整样品区间，按各语言时长变速衔接。检查中文45—48秒、英文46—53秒，不能再有孔洞、自动恢复或明显补丁/跳切误导。
- B3：s2 改为真实任务视频（源115秒起）；s3 只在前3秒保留训练照片，之后为真实任务视频（源128秒起）；s6/s7 使用不同返回动态段（源960/850秒起）。s7 最后2秒为简洁祝贺落版。真实照片和后期推拉不得计作真实原视频，逐段重新统计素材秒数与最长静态主体。
- 结尾仍必须庆祝既定实验任务成功、祝贺合作和欢迎回家，不得恢复反复否定式收束。

## 实际动态证据与评分

1. 对当前中文 `[0,84]` 和英文 `[0,89]` 重新完整 1x 播放，两版均1080×1920，不能复用 r03 的视频或播放日志。复制你 r03 的播放脚本到本目录 `work/`，输出全部写本目录 `work/`。必须保存实际视频SHA、`played` 全区间、无seek、未静音、ended、呈现帧数/丢帧、墙钟时长、七段节点和全部SRT中点截图。辅助接触表不能代替完整播放。
2. 逐项写 B1/B2/B3 复核证据和时间码。若仍有必改，报告 `status=needs_changes`，不得登记 passed。
3. 只有五项 `information/appeal/continuity/effects_rhythm/readability` 均≥2且必改清零才 passed。记录真实原视频、AI视频、图片/冻结主体实际秒数、最长静态主体和 `production_approved=false`。远程ASR仍未提供，不冒称转写或发音质检。

## 报告与本人登记

- 报告：`C:/workspace/micro-drama-platform/edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/_internal/reviews/visual_final_r04/report.md`，包含完整播放证据、B1/B2/B3复核、五项评分、素材秒数、必改、未验项与当前SHA。
- 若通过，写 `work/record.json`：`mechanism_version:2`、`reviewer/attested_by:followup239-visual-final-r03`、`runtime:kimi`、实际`frozen_at`、`status:passed`、`blockers:[]`、`production_approved:false`、`scores`、`inputs`、`coverage`、`motion_reviewed:true`、`media_seconds`、`playback_evidence`、`self_attestation`。
- `inputs` 至少含 `video/video_en/edit_timeline/edit_timeline_en/subtitles/creative_plan`，均为仓库相对POSIX路径与实际SHA。`coverage={scope:actual_video,method:真实完整播放方法,duration_seconds:89,ranges:[[0,89]],unverified:[],motion_reviewed:true,languages:[zh,en],language_ranges:{zh:[[0,84]],en:[[0,89]]}}`。
- 在仓库根目录由你本人执行：`python tools/hotspot_review_gate.py record edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return --item visual.final --record <r04目录>/work/record.json --reviewer followup239-visual-final-r03`。
- 最后回复三项复核结论、评分、报告路径与登记实际结果。
