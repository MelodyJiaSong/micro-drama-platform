# visual.final r05 · 原独立视觉审稿人最终复核

- 审查人：`followup239-visual-final-r03`（延续本人 r03→r04 审查链）
- 运行时：`kimi`
- 审查时间：2026-11-30T23:46:26+08:00
- **status：`passed`**
- **production_approved：`false`**
- **B1/B2/B3 全部通过，必改清零。**连续 s4a 已消除 r04 中文孔洞闪烁，B1/B3 未回退。远程 ASR 未提供，不锁片、不终混、不发布。

本轮只读取本人 r04 报告与播放脚本及 r05 指定材料，未读概念报告，未修改被审材料。两版均重新完整播放，未复用 r04 视频、SHA、日志或截图。

## 1. 本轮完整 1x 播放证据

方法：在仓库根目录运行本轮 `work/play_full.py`，由本机 Google Chrome + Playwright 经 `127.0.0.1` 临时 HTTP 服务播放 HTML5 video。浏览器 headless；从 0 开始，`playbackRate=1`、`muted=false`、`volume=1`，不 seek，直至自然结束。截图不暂停播放。

| 项目 | 中文版 | 英文版 |
|---|---|---|
| 当前视频 SHA256 | `54a25c93fb9b6ee927ba420f8d82620115c08e2c9f202619272bf8464b32d7fb` | `c8fe7383bbdd23d5bf695ea738ae03ba53eb6d765624a2df68024324c53efdf8` |
| 范围 / 原生尺寸 / fps | `[0,84]` / 1080×1920 / 30 | `[0,89]` / 1080×1920 / 30 |
| 播放开始 / 结束 | 23:40:35 / 23:42:02 +08:00 | 23:42:02 / 23:43:33 +08:00 |
| 墙钟时长 | 84.688 秒 | 89.203 秒 |
| 最终时间 / ended | 84 / true | 89 / true |
| `played` | `[[0,84]]`，单一连续区间 | `[[0,89]]`，单一连续区间 |
| seek / 速率 / 声音状态 | 无 seek；全程 1x；未静音；音量 1 | 无 seek；全程 1x；未静音；音量 1 |
| 呈现回调帧数 | 2519 | 2669 |
| `totalVideoFrames / droppedVideoFrames` | 2520 / 0 | 2670 / 0 |
| 七段节点截图 | 7 | 7 |
| SRT 中点截图 | 31 / 31 | 43 / 43 |
| 每秒状态日志 | `work/zh_playback.jsonl` | `work/en_playback.jsonl` |
| 完整摘要与截图实际时间 | `work/zh_playback_summary.json` | `work/en_playback_summary.json` |

已再次校验当前视频 SHA、最终状态、连续 `played`、截图数量及尺寸，均一致。

动态主审为两版实际 MP4 的完整连续播放与直接视频读取。全部中点图用于稳定状态复核；`work/zh_s4_every_frame_01.png`—`zh_s4_every_frame_10.png` 和 `work/en_s4_every_frame_01.png`—`en_s4_every_frame_14.png` 为逐帧辅助接触表，不代替完整播放。

## 2. B2 复核：连续 s4a 通过

对 s4 全部解码帧逐一检查：

| 项目 | 中文版 | 英文版 |
|---|---:|---:|
| 实际区间 | 38≤t<48 | 39≤t<53 |
| 帧率 / 检查帧数 | 30 fps / **300 帧** | 30 fps / **420 帧** |
| 接触表 | 10 张，每张连续 30 帧 | 14 张，每张连续 30 帧 |
| 材料外形与安装关系 | 同一双样品、同一实验架，连续横移/环绕 | 同一双样品、同一实验架，连续横移/环绕 |
| 孔洞、撕裂、短时恢复 | **未发现** | **未发现** |
| s4b 或拼接误导 | 未出现，整段为连续 s4a | 未出现，整段为连续 s4a |

中文 45.533 秒附近的 r04 缺陷不再存在。两版均只保留连续 s4a，未通过避开某个坏帧来放行；全部 720 帧的材料外形、固定关系和画面连续性均满足要求。模拟标识持续可见，未把模拟当成在轨实拍。

**B2 blocker 清零，continuity 达到通过线。**

## 3. B1 复核：通过，未回退

- 中文 cue16（当前实拍 41.909 秒）与英文 cue16（32.227 秒）、cue35（68.761 秒）、cue41（82.730 秒）均保持正文、字幕、来源分离。
- 已逐条检查中文 31 张、英文 43 张中点图，未发现稳定正文遮挡、来源遮挡或整体出框。
- 来源仍为独立单行底栏；全片 1x 播放中检查换句，未见需要退回的持续双句叠印。

**B1 保持通过，readability 达到通过线。**

## 4. B3 复核：通过，未回退

- s2 仍为真实任务视频；s3 仅前 3 秒为训练照片，之后为真实任务视频。
- s6/s7 仍为不同的返回动态段，成功、合作与欢迎回家收束保留，没有恢复反复否定式结尾。
- 中文 82—84 秒、英文 87—89 秒均为简洁祝贺落版，见 `work/zh/ended.png`、`work/en/ended.png`。
- 静态主体仍只剩 s3 开头训练照片和末尾落版，最长连续静态主体为 3 秒。

**B3 保持通过，effects_rhythm 达到通过线。**

## 5. 素材实际秒数

| 类型 | 中文 | 英文 | 范围 |
|---|---:|---:|---|
| 真实原视频（可见动态） | 56 秒 | 59 秒 | 中文 s1=11、s2=15、s3=9、s6=11、s7=10；英文=11、15、10、11、12。 |
| AI 视频 | 23 秒 | 25 秒 | 中文 s4+s5=10+13；英文=14+11。 |
| 图片/冻结主体 | 5 秒 | 5 秒 | s3 前 3 秒训练照片＋s7 最后 2 秒落版。 |
| 合计 | 84 秒 | 89 秒 | 与当前成片一致。 |

最长连续静态主体：中英均为 s3 开头训练照片 3 秒；末尾静态落版 2 秒。真实照片和后期推拉未计作真实原视频。

## 6. 五项评分

0–3 分；每维至少 2 且必改清零才 passed。

| 维度 | 中文 | 英文 | 理由 |
|---|---:|---:|---|
| information | 3 | 3 | 事件、实验设计、模拟身份与成功边界清楚，无材料结果误导。 |
| appeal | 3 | 3 | 真实任务/返回动态与 AI 微距结合有效，节奏与结尾有吸引力。 |
| continuity | 3 | 3 | 全部 720 帧连续 s4a 外形和安装关系一致，无孔洞、恢复或拼接误导。 |
| effects_rhythm | 3 | 3 | B3 动态结构未回退，最后 2 秒干净收束。 |
| readability | 3 | 3 | 全部字幕中点与换句未见稳定遮挡，来源独立且未出框。 |

**必改清单：无。整体 `passed`。**

## 7. 未验能力与声音边界

- 远程 ASR 未提供，未做远程转写。
- 未静音播放只证明浏览器状态，不等于配音发音、转写或 ASR 通过。
- 不冒称已审人名读法、发音、口型或精确音频对齐；声画结论仅限可见字幕与画面内容关系。
- `production_approved=false`，不锁片、不终混、不发布。

## 8. 当前输入 SHA256

| 输入 | 仓库相对 POSIX 路径 | SHA256 |
|---|---|---|
| video | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.mp4` | `54a25c93fb9b6ee927ba420f8d82620115c08e2c9f202619272bf8464b32d7fb` |
| video_en | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.en.mp4` | `c8fe7383bbdd23d5bf695ea738ae03ba53eb6d765624a2df68024324c53efdf8` |
| edit_timeline | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/timeline.json` | `cb3118c5239bbeecd5a2798253ac6a4703f7912cce074fae073e6599865eb828` |
| edit_timeline_en | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/timeline.en.json` | `f4eaced0b4c624c6f407677b1db308a12575af169d4bf29819800073d8068f3d` |
| storyboard | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/storyboard.json` | `e49708e80cc90e08310797dcabf972cba8cee4b0d273920e23d076f525d6c459` |
| subtitles_zh | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.srt` | `ac1b98ea0af75373c97d8ad631c6bbf6a6a24f2428c8a77abece1fc7377ef904` |
| subtitles_en | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.en.srt` | `21722c5560c5a1e16b401ed4193aa5c5766e330f5cfa0f64588092c8aa817281` |
| subtitles | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/production/subtitles.json` | `fb67528d2aea00c19c1db870f709c34fb34f0252da71e316aea87d48fab11185` |
| event_map | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/production/event_map.json` | `ceebbab97d7f556a5e47adae2345ccfae88c266285dcca8cc01424ffceaef18d` |
| creative_plan | `edu_videos/redian_xiangying/2026-11-30/02_topic/t07_shenzhou23_return/03_handoff.md` | `7117ac08295868bf203a446e2837fb0fb5f44cf7f8b6a9e7b56afdecdef5e47a` |
| creative_plan_state | `edu_videos/redian_xiangying/2026-11-30/02_topic/t07_shenzhou23_return/_internal/creative_plan.json` | `b61dfed143af5faeda73527cbe00db30bcf75a551982d43024439ca4afaaafaf` |

## 9. 本人登记

本人将以 `followup239-visual-final-r03` 写入 `work/record.json`，并在仓库根目录执行 `hotspot_review_gate.py record`。本报告、回执和登记绑定上述当前 SHA；不替其他审稿人登记。
