# visual.final r03 · 独立视觉动态终审

你是全新上下文的独立 Kimi 视觉观众，身份 `followup239-visual-final-r03`。不要读作者会话、概念审稿报告或其他评分，不修改任何被审材料。只审两版实际成片的视觉吸引力、动作连续性、特效/节奏、可读性和声画关系。不能以设计通过代替本次动态通过。

## 必读材料（仓库根目录 C:/workspace/micro-drama-platform）

- `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.mp4`
- `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.en.mp4`
- 同期 `timeline.json`、`timeline.en.json`、`storyboard.json`
- 同期 `final/t07_shenzhou23_return.srt`、`final/t07_shenzhou23_return.en.srt`、`production/subtitles.json`
- 同期 `production/event_map.json`
- `edu_videos/redian_xiangying/2026-11-30/02_topic/t07_shenzhou23_return/03_handoff.md`

## 实际动态审查（必须做）

1. 两版分别完整 1x 连续播放 `[0,84]` 与 `[0,89]`，不得只用静帧或接触表冒称动态审查。优先使用本机 Chrome + Playwright 经 `127.0.0.1` 临时 HTTP 服务播放 HTML5 video，保存每版播放日志和摘要到本人 `work/`：0 开始、`playbackRate=1`、无 seek、ended=true、played 覆盖整片、呈现帧数、实际墙钟时长、实际视频 SHA。浏览器可以 headless，音轨不得 muted。
2. 可参考旧播放脚本 `_internal/reviews/visual_final_r02/play_full.py` 的方法，但不得使用旧播放结果充当本轮；中文时长断言必须改为 84，输出全部写本目录 `work/`。需要脚本就复制到本目录 `work/` 后修改。
3. 播放中保存七段节点和每条 SRT 中点截图；检查后确认字幕不压正文/来源、不溢出，中文 84 秒、英文 89 秒且均 1080×1920。另用接触表检查特效前后和转场，明确真实观看与辅助抽帧各自覆盖。
4. 逐段检查：s4/s5 四段 Seedance 是否真正动态、有帮助且标为模拟，是否有 PPT 感、错误或误导性材料变化；s6/s7 是否有明确庆祝成功和欢迎回家的视觉收束，不再以“结论未知/人回实验未结束”反复强调。科学未知只在必要的中段保留，不能把模拟当在轨实拍。
5. 给 `information/appeal/continuity/effects_rhythm/readability` 各 0–3 分，每维至少 2 且必改清零才 passed。记录真实原视频、AI 视频、图片/文字实际秒数及最长连续静态主体段；诊断指标不设凑数通过线。
6. 远程 ASR 未提供；未静音播放不等于转写通过，不冒称配音发音或 ASR 已审。`production_approved=false`，不锁片、不终混、不发布。

## 交付与本人登记

- 写报告 `C:/workspace/micro-drama-platform/edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/_internal/reviews/visual_final_r03/report.md`，包含两版完整 1x 播放证据、逐段时间码、五项评分、素材秒数、必改清单、未验能力和当前输入 SHA256。若有 blocker，`status` 必须为 `needs_changes`，不得强行 passed。
- 若无 blocker，写 `work/record.json`，字段：`mechanism_version:2`、`reviewer/attested_by:followup239-visual-final-r03`、`runtime:kimi`、`frozen_at`（实际 ISO 时间）、`status:passed`、`blockers:[]`、`production_approved:false`、`scores`、`inputs`、`coverage`、`motion_reviewed:true`、`media_seconds`、`playback_evidence`、`self_attestation`。
- `inputs` 至少含 `video/video_en/edit_timeline/edit_timeline_en/subtitles/creative_plan`，每个都是 `{path:仓库相对POSIX路径,sha256:实际值}`。`coverage` 必须是 `{scope:actual_video,method:真实完整播放方法,duration_seconds:89,ranges:[[0,89]],unverified:[],motion_reviewed:true,languages:[zh,en],language_ranges:{zh:[[0,84]],en:[[0,89]]}}`。
- 由你本人运行（工作目录必须是仓库根目录，记录路径用本任务目录下的 `work/record.json` 绝对路径）：
  `python tools/hotspot_review_gate.py record edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return --item visual.final --record <本目录>/work/record.json --reviewer followup239-visual-final-r03`
- 不替其他审稿人登记，不让作者代写报告/评分/回执。最后回复结论、必改、报告、完整播放证据和登记实际结果。
