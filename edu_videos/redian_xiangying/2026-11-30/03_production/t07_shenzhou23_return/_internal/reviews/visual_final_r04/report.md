# visual.final r04 · 原独立视觉审稿人复核

- 审查人：`followup239-visual-final-r03`（延续本人 r03 审查链）
- 运行时：`kimi`
- 审查时间：2026-11-30T23:31:35+08:00
- **status：`needs_changes`**
- **production_approved：`false`**
- 总结：**B1 通过，B2 中文版仍未通过，B3 通过。**因中文 s4b 仍有孔洞状损伤闪烁，整体不能登记 passed，不锁片、不终混、不发布。

本轮只读取本人 r03 报告与播放脚本及 r04 指定材料，未读概念报告，未修改被审材料。两版均重新完整播放，未复用 r03 视频、日志或截图。

## 1. 本轮完整 1x 播放证据

方法：在仓库根目录运行本轮 `work/play_full.py`，由本机 Google Chrome + Playwright 经 `127.0.0.1` 临时 HTTP 服务播放 HTML5 video。浏览器 headless；从 0 开始，`playbackRate=1`、`muted=false`、`volume=1`，不 seek，直至自然结束。截图不暂停播放。

| 项目 | 中文版 | 英文版 |
|---|---|---|
| 当前视频 SHA256 | `d746281ad2c4873f04d5cb75915936ea4609a2be06ffe42f9734d53a0291d5d8` | `acb321e2b13bb0408a06834c0c2e0cd06895b8a95a8e1338f2914f183d24aab7` |
| 范围 / 原生尺寸 / fps | `[0,84]` / 1080×1920 / 30 | `[0,89]` / 1080×1920 / 30 |
| 播放开始 / 结束 | 23:21:57 / 23:23:32 +08:00 | 23:23:32 / 23:25:03 +08:00 |
| 墙钟时长 | 86.313 秒 | 89.203 秒 |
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

动态主审为两版实际 MP4 的完整连续播放与直接视频读取。全部中点图用于稳定状态复核；`work/zh_full_01.png`、`zh_full_02.png`、`en_full_01.png`—`en_full_03.png` 为全片 1 fps 辅助接触表，`work/zh_s4b_contact.png`、`en_s4b_contact.png` 及转场接触表只辅助定位，不代替完整播放。

## 2. B1 复核：通过

r03 点名字幕在当前中点的结果：

| 字幕 | 当前截图实际时间 | 结果与证据 |
|---|---:|---|
| 中文 cue16 | 41.870 | 三行口播缩为两行，正文两行完整分离，底栏独立。`work/zh/cues/cue_16.png`。 |
| 英文 cue16 | 32.248 | 字幕与两行正文完全分离，底栏独立。`work/en/cues/cue_16.png`。 |
| 英文 cue35 | 68.838 | 三行字幕位于正文下方，不再压住“All assigned tasks completed / A result worth celebrating”。`work/en/cues/cue_35.png`。 |
| 英文 cue41 | 82.701 | 两行字幕与祝贺正文、底栏分离，无出框。`work/en/cues/cue_41.png`。 |

- 已逐条检查中文 31 张、英文 43 张中点图；未发现 r03 同类稳定正文遮挡、来源遮挡或整体出框。
- 来源仍为独立单行底栏。
- 对中文 40.0—40.8 秒、英文 67.2—68.0 秒和 81.0—81.8 秒做 10 fps 换句辅助检查，旧句退出与新句进入干净，未见持续双句叠印。证据：`work/zh_cue16_entry_contact.png`、`en_cue35_entry_contact.png`、`en_cue41_entry_contact.png`。
- 全片 1x 播放中同时检查其余换句，未见需要退回的稳定遮挡。

**B1 blocker 清零，readability 达到通过线。**

## 3. B2 复核：英文未见同类孔洞；中文仍未通过

### 中文：孔洞在 s4b 短促出现并消失

| 时间 | 当前实际画面 | 证据 |
|---:|---|---|
| 44.581 | 左侧样品完整 | `work/zh/cues/cue_17.png` |
| **45.533** | **左侧深色样品中央仍有明确不规则孔洞/撕裂状黑斑** | `work/zh_s4b_45_533.png` |
| 46.313 | 同一位置又恢复完整 | `work/zh/cues/cue_18.png` |

因此，当前中文版并非单纯去掉孔洞时段后全程完整；它在约 45.533 秒仍有损伤闪烁，前后又恢复，仍会形成“材料受损—自动恢复”的视觉误导。中文 45—48 秒已做全段动态播放和 2 fps 接触表复核，不能用两个干净中点替代整段结论。

### 英文：本轮未见同类缺陷

英文 46—53 秒完整播放、2 fps 接触表、全部相关 SRT 中点，以及 47.000、47.500、48.000、48.266、48.491、48.500、49.000、51.777 秒定点帧，均未见 r03 的孔洞出现—恢复现象。证据包括 `work/en_s4b_contact.png`、`en_s4b_48_266.png`、`en/cues/cue_24.png`、`en/cues/cue_26.png`。

**必改：**中文版 s4b 必须去掉约 45.533 秒仍含孔洞的源帧，保证 45—48 秒每个时段材料都完整、无补丁式闪烁。修版后中英两版都需重新连续播放复核；英文当前结果不能替中文版放行。

## 4. B3 复核：通过

- **s2（11—26 秒）：**已换为真实任务视频。CCTV 分屏中的返回与在轨主体随时间变化，不再是合影照片推拉。
- **s3（中文26—38秒；英文26—39秒）：**仅前 3 秒为训练照片，之后为真实任务视频。中文约 29 秒、英文约 29 秒后可见返回主体运动；训练/任务身份底栏清楚。
- **s6（中文61—72秒；英文64—75秒）：**为近距离返回舱动态段，返回主体与烟尘变化明确，不再使用 r03 静态出舱照片。
- **s7（中文72—84秒；英文75—89秒）：**改用不同的返回轨迹动态段，与 s6 不重复；成功、合作与欢迎回家收束保留，没有恢复反复否定式结尾。
- **最后 2 秒：**中文 82—84 秒、英文 87—89 秒均为干净祝贺落版，见 `work/zh/ended.png`、`work/en/ended.png`。
- 静态主体只剩 s3 开头训练照片和最后祝贺落版，最长连续静态主体为 3 秒，B3 的 23/25 秒长静态问题已消除。

## 5. 逐段与素材实际秒数

| 段落 | 中文真实动态 | 英文真实动态 | 图片/冻结主体 | 复核摘要 |
|---|---:|---:|---:|---|
| s1 | 11 | 11 | 0 | 真实返回开场。 |
| s2 | 15 | 15 | 0 | 真实任务视频。 |
| s3 | 9 | 10 | 3 / 3 | 前 3 秒训练照片，余为真实任务视频。 |
| s4+s5 | 23（AI） | 25（AI） | 0 | 四段 Seedance 均有真实动态与模拟标识；中文 s4b 仍有 B2 缺陷。 |
| s6 | 11 | 11 | 0 | 真实返回动态与成功庆祝。 |
| s7 | 10 | 12 | 2 / 2 | 返回动态后接 2 秒干净落版。 |
| **合计** | **56 真实原视频 + 23 AI** | **59 真实原视频 + 25 AI** | **各 5 秒** | 中文 84 秒，英文 89 秒。 |

最长连续静态主体：中英均为 s3 开头训练照片 3 秒；末尾静态落版 2 秒。真实照片和后期推拉未计作真实原视频。

## 6. 五项评分

0–3 分；每维至少 2 且必改清零才 passed。

| 维度 | 中文 | 英文 | 理由 |
|---|---:|---:|---|
| information | 2 | 3 | 信息、模拟身份和成功边界清楚；中文孔洞闪烁仍造成材料结果误导。 |
| appeal | 3 | 3 | 真实任务/返回动态与 AI 微距有效结合，PPT 感显著下降。 |
| continuity | 1 | 3 | 中文同一样品在 45.533 秒出现孔洞、前后又完整；英文未见同类问题。 |
| effects_rhythm | 3 | 3 | s2/s3/s6/s7 动态替换有效，最后 2 秒收束干净。 |
| readability | 3 | 3 | 全部中点和所查换句无稳定遮挡，来源独立且未出框。 |

**整体 `needs_changes`：中文 continuity=1 且 B2 blocker 未清零，不能登记 passed。**

## 7. 未验能力与声音边界

- 远程 ASR 仍未提供，未做远程转写。
- 未静音播放只证明浏览器状态，不等于配音发音、转写或 ASR 通过。
- 不冒称已审人名读法、发音、口型或精确音频对齐；声画结论仅限可见字幕与画面内容关系。
- `production_approved=false`，不锁片、不终混、不发布。

## 8. 当前输入 SHA256

| 输入 | 仓库相对 POSIX 路径 | SHA256 |
|---|---|---|
| video | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.mp4` | `d746281ad2c4873f04d5cb75915936ea4609a2be06ffe42f9734d53a0291d5d8` |
| video_en | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.en.mp4` | `acb321e2b13bb0408a06834c0c2e0cd06895b8a95a8e1338f2914f183d24aab7` |
| edit_timeline | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/timeline.json` | `cb3118c5239bbeecd5a2798253ac6a4703f7912cce074fae073e6599865eb828` |
| edit_timeline_en | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/timeline.en.json` | `f4eaced0b4c624c6f407677b1db308a12575af169d4bf29819800073d8068f3d` |
| storyboard | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/storyboard.json` | `e49708e80cc90e08310797dcabf972cba8cee4b0d273920e23d076f525d6c459` |
| subtitles | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.srt` | `ac1b98ea0af75373c97d8ad631c6bbf6a6a24f2428c8a77abece1fc7377ef904` |
| subtitles_en | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.en.srt` | `21722c5560c5a1e16b401ed4193aa5c5766e330f5cfa0f64588092c8aa817281` |
| subtitles_manifest | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/production/subtitles.json` | `fb67528d2aea00c19c1db870f709c34fb34f0252da71e316aea87d48fab11185` |
| event_map | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/production/event_map.json` | `ceebbab97d7f556a5e47adae2345ccfae88c266285dcca8cc01424ffceaef18d` |
| handoff | `edu_videos/redian_xiangying/2026-11-30/02_topic/t07_shenzhou23_return/03_handoff.md` | `7117ac08295868bf203a446e2837fb0fb5f44cf7f8b6a9e7b56afdecdef5e47a` |
| creative_plan | `edu_videos/redian_xiangying/2026-11-30/02_topic/t07_shenzhou23_return/_internal/creative_plan.json` | `b61dfed143af5faeda73527cbe00db30bcf75a551982d43024439ca4afaaafaf` |

## 9. 登记处置

本轮仍有 B2 blocker，按任务规则不生成 `work/record.json`，不执行 `hotspot_review_gate.py record` 的 passed 登记，不替其他审稿人登记。当前结论以本报告 `status=needs_changes` 为准。
