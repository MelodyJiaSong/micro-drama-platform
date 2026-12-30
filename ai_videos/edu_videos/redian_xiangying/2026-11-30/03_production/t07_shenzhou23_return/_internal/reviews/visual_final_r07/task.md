# visual.final r07 · 原独立视觉审稿人复核

你是 `followup239-visual-final-r03`，继续本人 r03→r05 视觉审查链，可读取本人 r05 报告与播放脚本，不读概念报告。用户要求视频/图片更大并修复中段读音。作者将真实视频、训练照片和Seedance主画面统一由952×1080放大到1040×1160、位置由64,140改为20,100，横屏真实素材完整fit不裁切；中文l04换新take并延长s4到12秒，中文总长86秒；英文89秒。此前concat demuxer中间版造成声画错位，现已改为逐段fps=30、setsar=1、setpts=PTS-STARTPTS后concat；定点原帧确认l04对应s4、后续段对应正确。不要预设通过，不修改被审材料。

仓库：`C:/workspace/micro-drama-platform`，本期：`edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return`。

## 要求

1. 对当前中文 `[0,86]` 和英文 `[0,89]` 重新完整1x播放，不复用r05视频、SHA、日志或截图。复制本人播放脚本到本目录 `work/`，将中文预期时长改为86，全部输出写这里。保存实际SHA、played全区间、无seek、未静音、ended、呈现/丢帧、墙钟、七段节点和全部SRT中点截图。
2. 核对放大确实生效且没有裁掉真实素材内容；主画面下缘1260、caption起点1270，不压正文、字幕或来源。重点检查中文l04新字幕时间（38.35—48.994）与后续+2秒，s3仍仅前3秒训练照片，s7最后2秒落版。
3. 对照旧版，画面应更大但字幕、材料连续性、真实/AI身份与结尾不得回退。记录中文86秒、英文89秒的素材实际秒数与最长静态段。
4. `information/appeal/continuity/effects_rhythm/readability` 均须≥2且必改清零才 passed。若有 blocker写 `needs_changes`，不要登记。`production_approved=false`，ASR未提供，不冒称转写。

当前SHA：中文 `28e7c836e099c38d9d833c45ce2c02021d4143891e6edb2e5f440ed1a437879f`；英文 `478ce96228c1fb9cfd4bbead2f751047ddf8da2cd3aeb6b7e3e1e67237654a43`；中文timeline `24c50092a0b3b4d5b0d8b199f3ff9cb86996b3f34a1663d5da67afd67bc211b0`；英文timeline `f4eaced0b4c624c6f407677b1db308a12575af169d4bf29819800073d8068f3d`；中文SRT `9b749a8d5e3b29551b8c118718ad0104149cb7e536e752a476a706141ca25866`；英文SRT `21722c5560c5a1e16b401ed4193aa5c5766e330f5cfa0f64588092c8aa817281`。

## 报告与登记

- 写本目录 `report.md`：完整播放证据、放大/裁切/遮挡逐项复核、评分、真实/AI/静态秒数、最长静态段、必改、未验项、当前SHA。
- 若通过，写 `work/record.json`：`mechanism_version:2`、`reviewer/attested_by:followup239-visual-final-r03`、`runtime:kimi`、实际`frozen_at`、`status:passed`、`blockers:[]`、`production_approved:false`、`scores`、`inputs`、`coverage`、`motion_reviewed:true`、`media_seconds`、`playback_evidence`、`self_attestation`。
- `inputs` 至少 `video/video_en/edit_timeline/edit_timeline_en/subtitles/creative_plan`，均为仓库相对POSIX路径和实际SHA。`coverage={scope:actual_video,method:真实完整播放方法,duration_seconds:89,ranges:[[0,89]],unverified:[],motion_reviewed:true,languages:[zh,en],language_ranges:{zh:[[0,86]],en:[[0,89]]}}`。
- 在仓库根目录本人运行：`python tools/hotspot_review_gate.py record edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return --item visual.final --record <r07目录>/work/record.json --reviewer followup239-visual-final-r03`。
- 回复结论、评分、报告与登记实际结果。
