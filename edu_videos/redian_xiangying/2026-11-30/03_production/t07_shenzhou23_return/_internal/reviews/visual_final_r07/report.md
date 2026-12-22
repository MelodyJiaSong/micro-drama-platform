# visual.final r07 · 原独立视觉审稿人最终复核

- 审查人：`followup239-visual-final-r03`（延续本人 r03→r05 视觉审查链）
- 运行时：`kimi`
- 审查时间：2026-12-01T21:59:11+08:00
- **status：`passed`**
- **production_approved：`false`**
- **必改：0。r06 的 concat 声画错位在当前 30fps 版本中已消除。**

本轮只读取本人 r05 报告与播放脚本及 r07 指定材料，未读概念报告，未修改被审材料。r06 中间版已确认错位并废弃，未用于通过依据；两版当前视频均重新完整播放并重新生成全部日志和截图。

## 1. 当前 30fps 完整 1x 播放证据

方法：在仓库根目录运行本轮 `work/play_full.py`，由本机 Google Chrome + Playwright 经 `127.0.0.1` 临时 HTTP 服务播放实际 MP4。浏览器 headless；从 0 开始，`playbackRate=1`、`muted=false`、`volume=1`，不 seek，直至自然结束；截图不暂停播放。另直接读取两版实际视频复核动态内容。

| 项目 | 中文版 | 英文版 |
|---|---|---|
| 当前视频 SHA256 | `28e7c836e099c38d9d833c45ce2c02021d4143891e6edb2e5f440ed1a437879f` | `478ce96228c1fb9cfd4bbead2f751047ddf8da2cd3aeb6b7e3e1e67237654a43` |
| 范围 / 原生尺寸 / fps / 总帧数 | `[0,86]` / 1080×1920 / 30 / 2580 | `[0,89]` / 1080×1920 / 30 / 2670 |
| 播放开始 / 结束 | 21:40:25 / 21:41:55 +08:00 | 21:41:56 / 21:43:28 +08:00 |
| 墙钟时长 | 86.844 秒 | 89.735 秒 |
| 最终时间 / ended | 86 / true | 89 / true |
| `played` | `[[0,86]]`，单一连续区间 | `[[0,89]]`，单一连续区间 |
| seek / 速率 / 声音状态 | 无 seek；全程 1x；未静音；音量 1 | 无 seek；全程 1x；未静音；音量 1 |
| 呈现回调帧数 | 2579 | 2669 |
| `totalVideoFrames / droppedVideoFrames` | 2580 / 0 | 2670 / 0 |
| 七段节点截图 | 7 | 7 |
| SRT 中点截图 | 31 / 31 | 43 / 43 |
| 每秒状态日志 | `work/zh_playback.jsonl` | `work/en_playback.jsonl` |
| 完整摘要与截图实际时间 | `work/zh_playback_summary.json` | `work/en_playback_summary.json` |

`work/evidence_validation.json` 已再次校验当前 SHA、连续 `played`、最终状态、逐秒速率与未静音状态、截图数量及尺寸。全部检查通过。

动态主审为两版实际 MP4 的完整连续播放与直接视频读取。全部中点图用于稳定状态复核；`work/zh_s4_every_frame_01.jpg`—`zh_s4_every_frame_12.jpg` 和 `work/en_s4_every_frame_01.jpg`—`en_s4_every_frame_14.jpg` 为逐帧辅助接触表，不代替完整播放。

## 2. r06 声画错位修复复核：通过

- 两版七段节点均恢复正确对应：s2 为返回信息，s3 为训练/任务内容，s4 为石墨烯与铝，s5 为划痕实验，s6 为任务成功，s7 为祝贺与欢迎回家。
- 中文 l04 的 cue15—18 覆盖 38.350—48.994 秒，实际画面全程为 s4 同一双样品实验架。38.333、43.167、48.900 秒原生帧均对应 s4；49.500 秒仍为 s4，50.333 秒已切至 s5。
- 后续段落不再落后一段：中文 68.500 秒为 s6、80.010 秒为 s7；英文各节点也分别对应正确。
- 中文 84.100/85.000 秒、英文 87.100/88.000 秒均为简洁祝贺落版；`work/zh/ended.png` 与 `work/en/ended.png` 保持该结尾。

**r06 的 concat 错位 blocker 清零，声画可见内容关系与材料连续性不再回退。**

## 3. 放大、裁切与遮挡复核

- 主画面已由旧版 952×1080、`64,140` 放大到 **1040×1160、`20,100`**。设计坐标下缘为 **1260**，caption 起点为 **1270**，保留 10 像素设计间距；最终统一缩封不引入额外裁切。
- s2/s3/s6/s7 的横屏真实素材采用完整 `decrease + pad` fit。节点与原生帧中左右边缘、新闻台标和原视频底栏均完整可见，留边属于完整 fit，不是内容裁掉。
- Seedance 主画面同尺寸放大；样品、实验架与模拟标识清楚。真实素材与 AI 模拟的来源/身份标识未混用。
- 中文 31 张、英文 43 张 SRT 中点图全部逐条查看，未发现正文压主画面、字幕压正文、来源被遮或整体出框。英文长句仍在安全区，来源保持独立底栏。
- 全片 1x 播放中检查换句与段落切换，未见持续双句叠印或稳定遮挡。

**放大生效，真实素材完整 fit，正文/字幕/来源分离；readability 通过。**

## 4. s4 全帧连续性与 s3/s7 边界

| 项目 | 中文版 | 英文版 |
|---|---:|---:|
| s4 实际区间 | 38≤t<50 | 39≤t<53 |
| 帧率 / 逐帧检查数 | 30 fps / **360 帧** | 30 fps / **420 帧** |
| 接触表 | 12 张，每张连续 30 帧 | 14 张，每张连续 30 帧 |
| 材料外形与安装关系 | 同一双样品、同一实验架，连续横移/环绕 | 同一双样品、同一实验架，连续横移/环绕 |
| 孔洞、撕裂、异常恢复 | **未发现** | **未发现** |
| 错段或拼接误导 | 未出现 | 未出现 |

中文 45.533 秒附近亦无旧缺陷复发，模拟标识持续可见。

- s3 仍仅前 3 秒为训练照片：中文 26.333/28.967 秒、英文 26.100/28.967 秒为照片；两版 29.100 秒均已切换为真实任务视频，之后不延续照片主体。
- s7 最后 2 秒落版：中文 84—86 秒、英文 87—89 秒，祝贺合作与欢迎回家收束保留，未恢复反复否定式结尾。

## 5. 素材实际秒数与最长静态段

以当前实际时间轴和成片为准：

| 类型 | 中文 | 英文 | 范围 |
|---|---:|---:|---|
| 真实原视频（可见动态） | 56 秒 | 59 秒 | 中文 s1=11、s2=15、s3=9、s6=11、s7=10；英文=11、15、10、11、12。 |
| AI 视频 | 25 秒 | 25 秒 | 中文 s4+s5=12+13；英文=14+11。 |
| 图片/冻结主体 | 5 秒 | 5 秒 | s3 前 3 秒训练照片＋s7 最后 2 秒落版。 |
| 合计 | 86 秒 | 89 秒 | 与当前成片一致。 |

最长连续静态主体：中英均为 s3 开头训练照片 **3 秒**；末尾静态落版 **2 秒**。真实照片和后期推拉未计作真实原视频。

## 6. 五项评分

0–3 分；每维至少 2 且必改清零才 passed。评分为本视觉审稿人的编辑判断，不代表真实留存实验。

| 维度 | 中文 | 英文 | 理由 |
|---|---:|---:|---|
| information | 3 | 3 | 七段声画对应正确，实验设计、模拟身份与成功边界清楚。 |
| appeal | 3 | 3 | 放大后的真实任务/返回动态与 AI 微距更清楚，节奏和结尾有吸引力。 |
| continuity | 3 | 3 | r06 错位消除；全部 780 帧 s4 外形与安装关系一致，无孔洞或异常恢复。 |
| effects_rhythm | 3 | 3 | s3 仅前 3 秒照片，s4 延长后动作连续，s7 最后 2 秒干净收束。 |
| readability | 3 | 3 | 真实素材完整 fit；全部字幕中点与换句未见稳定遮挡，来源独立且未出框。 |

**必改清单：无。整体 `passed`。**

## 7. 未验能力与声音边界

- 远程 ASR 未提供，未做远程转写。
- 未静音播放只证明浏览器状态，不等于配音发音、转写或 ASR 通过。
- 本视觉复核不冒称已审中段新 take 的实际读音、口型或精确音频对齐；声画结论仅限可见字幕与画面内容关系。
- `production_approved=false`，不锁片、不终混、不发布。

## 8. 当前输入 SHA256

| 输入 | 仓库相对 POSIX 路径 | SHA256 |
|---|---|---|
| video | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.mp4` | `28e7c836e099c38d9d833c45ce2c02021d4143891e6edb2e5f440ed1a437879f` |
| video_en | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.en.mp4` | `478ce96228c1fb9cfd4bbead2f751047ddf8da2cd3aeb6b7e3e1e67237654a43` |
| edit_timeline | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/timeline.json` | `24c50092a0b3b4d5b0d8b199f3ff9cb86996b3f34a1663d5da67afd67bc211b0` |
| edit_timeline_en | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/timeline.en.json` | `f4eaced0b4c624c6f407677b1db308a12575af169d4bf29819800073d8068f3d` |
| subtitles_zh | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.srt` | `9b749a8d5e3b29551b8c118718ad0104149cb7e536e752a476a706141ca25866` |
| subtitles_en | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.en.srt` | `21722c5560c5a1e16b401ed4193aa5c5766e330f5cfa0f64588092c8aa817281` |
| subtitles | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/production/subtitles.json` | `aabb0e8772fd883647183f985ea36220f041f8514e2027a79658ce0e7ef081b7` |
| creative_plan | `edu_videos/redian_xiangying/2026-11-30/02_topic/t07_shenzhou23_return/03_handoff.md` | `7117ac08295868bf203a446e2837fb0fb5f44cf7f8b6a9e7b56afdecdef5e47a` |

## 9. 本人登记

本人以 `followup239-visual-final-r03` 写入 `work/record.json`，并在仓库根目录执行 `hotspot_review_gate.py record`。本报告、回执和登记绑定上述当前 SHA；不替其他审稿人登记。
