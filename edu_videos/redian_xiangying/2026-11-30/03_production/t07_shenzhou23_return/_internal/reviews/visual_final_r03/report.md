# visual.final r03 · 独立视觉动态终审

- 审查人：`followup239-visual-final-r03`
- 运行时：`kimi`
- 审查时间：2026-11-30T22:47:55+08:00
- **status：`needs_changes`**
- **production_approved：`false`**
- 结论：两版均完成实际整片 1x 连续播放，但有 3 组必改问题，不能通过，不锁片、不终混、不发布。

本报告只依据本轮指定的实际成片、时间轴、字幕和制作输入。未读取作者会话、概念审稿报告或既往评分，未修改任何被审材料。

## 1. 两版完整 1x 播放证据

播放方法：在仓库根目录运行本轮 `work/play_full.py`，通过 `127.0.0.1` 临时 HTTP 服务，以本机 Google Chrome + Playwright 播放 HTML5 video。浏览器 headless；从 `currentTime=0` 开始，`playbackRate=1`，`muted=false`，`volume=1`，不 seek，直至自然 `ended=true`。截屏操作不暂停播放。

| 项目 | 中文版 | 英文版 |
|---|---|---|
| 实际范围 | `[0,84]` | `[0,89]` |
| 原生尺寸 / fps | 1080×1920 / 30 | 1080×1920 / 30 |
| 播放开始 / 结束 | 22:32:22 / 22:33:51 +08:00 | 22:33:51 / 22:35:24 +08:00 |
| 实际墙钟时长 | 84.703 秒 | 89.656 秒 |
| 最终媒体时间 / ended | 84 / true | 89 / true |
| `played` | `[[0,84]]`，单一连续区间 | `[[0,89]]`，单一连续区间 |
| seek 事件 | 无 `seeking` / `seeked` | 无 `seeking` / `seeked` |
| 速率与声音状态 | 全程 1x；未静音；音量 1 | 全程 1x；未静音；音量 1 |
| 呈现回调帧数 | 2519 | 2669 |
| `totalVideoFrames / droppedVideoFrames` | 2520 / 0 | 2670 / 0 |
| 七段节点截图 | 7 | 7 |
| SRT 中点截图 | 31 / 31 | 43 / 43 |
| 每秒状态日志 | `work/zh_playback.jsonl` | `work/en_playback.jsonl` |
| 完整摘要、实际截图时间 | `work/zh_playback_summary.json` | `work/en_playback_summary.json` |

视频 SHA256：

- 中文：`c23450d66678ed184b3bd0b40ea767c555b20435d7b74c1a971ba5c9b5d556fc`
- 英文：`8c6a20f394694d96bc5e11b5bd516a72e8c648cae1214ff3000873a419e3422d`

已再次校验：两版最终状态、连续 `played`、截图数量、截图尺寸和当前视频 SHA 均与摘要一致。

**真实观看与辅助抽帧的边界：**动态主审覆盖两版完整实际 MP4 的连续播放，并结合直接视频读取检查运动、转场、字幕换句与结尾。七段节点、逐条 SRT 中点图用于核对稳定状态；`work/zh_full_01.png`、`zh_full_02.png`、`en_full_01.png`—`en_full_03.png` 为全片 1 fps 辅助接触表，`work/zh_ai_contact.png`、`en_ai_contact.png` 为 AI 段辅助接触表。接触表只用于定位与复核，不替代完整播放证据。

## 2. 必改问题

### B1 · 两版多条稳定字幕压住正文，readability 不通过

以下不是转场瞬间的偶发叠影，而是 SRT 中点截图中仍稳定存在的遮挡：

| 版本 / 字幕 | 时间码 | 实际问题与证据 |
|---|---|---|
| 中文 cue 16 | 40.201—43.441；中点实拍 41.837 | “把它和单位面积重量相同的铝样品一起放到舱外”三行大字侵入“石墨烯 × 等面积密度铝参考 / 一年舱外暴露 · 回收后比较”。见 `work/zh/cues/cue_16.png`。 |
| 英文 cue 16 | 30.998—33.310；中点实拍 32.167 | “samples and equipment and help run”三行大字压住“5 days in orbit / ~7 months preparing”和“Samples and equipment · Four joint experiments”。见 `work/en/cues/cue_16.png`。 |
| 英文 cue 35 | 67.402—70.098；中点实拍 68.776 | “including the planned China-Pakistan experiments.”首行压住“All assigned tasks completed / A result worth celebrating”。见 `work/en/cues/cue_35.png`。 |
| 英文 cue 41 | 81.244—84.147；中点实拍 82.707 | “Congratulations to Shenzhou 23 and everyone”首行压住“Congratulations to both teams · Welcome home”。见 `work/en/cues/cue_41.png`。 |

全部 74 条中点截图均已检查。其余中点未见同等级稳定正文遮挡，未发现字幕或来源标签整体出框；底部来源标签在上述截图中仍可见。换句动画另有短暂新旧字幕叠印，节奏偏忙，但本 blocker 不依赖转场瞬间判断。

**必改：**重排字幕与正文的安全区，逐条限制行宽、行数和字号；至少修复以上四处，并复核所有换句动画，确保任何时刻不压正文和来源、不溢出。

### B2 · s4b 石墨烯样品出现孔洞状损伤后又消失，构成误导性材料变化

- 中文 46.330 秒：`work/zh/cues/cue_18.png`，左侧深色样品中央出现明显不规则孔洞/撕裂状黑斑。
- 英文 48.523 秒：`work/en/cues/cue_24.png`，同一模拟段可见同一损伤。
- 英文 51.802 秒：`work/en/cues/cue_26.png`，孔洞又消失，样品恢复完整。

这不是单纯霜感或光照变化。它会被观众理解为材料在暴露中受损、随后又恢复，提前暗示性能或修复结果，破坏两段模拟的材料连续性，也不符合“材料保持完整、不展示性能优劣”的边界。

**必改：**重做或替换 s4b，保持同架两块样品外形、安装关系和表面完整；不得出现孔洞、撕裂、自动恢复或可被解读为实验胜负的变化。中英两版同步修复。

### B3 · 静态主体占比过高，结尾长时间推拉，effects_rhythm 不通过

实际画面中，真实来源照片/冻结主体不能计作真实原视频。s2 为静态合影推拉；s3 手部与多人画面均为静态主体，s3 手部 27—29 秒媒体区差分逐像素一致；s6/s7 使用同一返回照片/冻结主体，配合推拉和文字动画。帧对齐比较见 `work/motion_s2.jpg`、`motion_s3.jpg`、`motion_s3_group.jpg`、`motion_s6.jpg`、`motion_s7.jpg` 与 `work/motion_analysis.json`。这些差分仅辅助素材分类，不设凑数通过线。

- 中文静态/文字主体共 50 秒，占 84 秒的 59.5%。
- 英文静态/文字主体共 53 秒，占 89 秒的 59.6%。
- s6+s7 同一静态主体连续 23 秒（中文）/ 25 秒（英文），为最长连续静态主体段。
- s4/s5 的 AI 段是真实动态，但不足以消除其余段落的 PPT 感。
- 最后 2 秒仍是同一返回背景、正文和来源界面，并非分镜所述的干净收束落版；祝贺与欢迎文字明确，但视觉节奏拖长。

**必改：**用有帮助的真实动态素材替换或明显缩短 s2/s3/s6/s7 的静态主体，重新组织结尾节奏；尤其处理连续 23/25 秒的同一静态返回主体，并按分镜给最后 2 秒简洁的“祝贺神舟二十三号 / 欢迎回家”落版。不能用缓慢推拉和文字动画冒充真实运动。

## 3. 逐段动态审查

| 段落 | 中文时间 | 英文时间 | 动态、信息、特效与可读性结论 |
|---|---:|---:|---|
| s1 | 0—11 | 0—11 | 返回/近地真实动态影像，烟迹与亮部随时间变化；钩子只出现一次。字幕在灰背景上清楚，未压来源。 |
| s2 | 11—26 | 11—26 | 在轨合影为静态照片推拉，非真实人物运动；时间信息清楚，但 15 秒 PPT 感明显。来源标为 CCTV 在轨素材，没有冒充返回出舱视频。 |
| s3 | 26—38 | 26—39 | 手部到多人协同以划像转场；两者均为静态主体，标“地面训练 / Not in-orbit experiments”，身份边界清楚。英文 cue 16 压正文。 |
| s4 | 38—48 | 39—53 | 两段 Seedance 都有可见镜头运动、地球背景与光照/霜感变化，不是 PPT；底部持续标“Seedance 科学模拟 · 非样品实拍 / Not sample footage”。s4b 孔洞出现又消失为 blocker；中文 cue 16 压正文。 |
| s5 | 48—61 | 53—64 | 两段 Seedance 有扫描光、微距横移和拉远，确实动态且有助于辨认划痕组/无划痕组；模拟标签持续可见。划痕保持可见，未展示自动愈合或最终结果。 |
| s6 | 61—72 | 64—75 | 返回舱与出舱静态主体＋金色成功条和文字，明确庆祝“既定任务完成 / 实验任务成功”，不再反复强调科学未知。英文 cue 35 压正文。 |
| s7 | 72—84 | 75—89 | 延续同一静态返回主体，金色祝贺与“欢迎回家”明确，情绪方向正确；无“结论未知/人回实验未结束”的重复否定。英文 cue 41 压正文，长静态收尾削弱节奏。 |

可见字幕与画面主题在各段对应，s4/s5 的说明与实验模拟同段，s6/s7 的成功、祝贺和欢迎回家方向一致。此处只评价可见字幕—画面关系；实际配音发音与精确声音对齐未获远程 ASR 验证。

## 4. 四段 Seedance 实际秒数与连续性

| 片段 | 中文实际区间 | 英文实际区间 | 审查结论 |
|---|---:|---:|---|
| s4a 石墨烯/铝同架、粒子与环境建立 | 38—45，7 秒 | 39—46，7 秒 | 有横移/环绕与材质细节，双样品关系清楚。 |
| s4b 日照/阴影、冷热循环 | 45—48，3 秒 | 46—53，7 秒 | 有光照和霜感变化；左样品孔洞状损伤后出现又消失，必须修复。 |
| s5a 划痕/无划痕对照与扫描 | 48—54.5，6.5 秒 | 53—58.5，5.5 秒 | 扫描光与横移真实可见，对照关系有帮助。 |
| s5b 舱外暴露、拉远与持续监测 | 54.5—61，6.5 秒 | 58.5—64，5.5 秒 | 有微距到拉远变化，划痕未消失，不提前宣布修复。 |

四段均有模拟标识，未把模拟当作在轨实拍。除 s4b 材料损伤连续性外，未见另一项自动愈合或材料性能结论被提前展示。

## 5. 素材实际秒数

按**实际成片中的可见运动**分类，而不是按素材来源名称分类：

| 类型 | 中文 | 英文 | 范围说明 |
|---|---:|---:|---|
| 真实原视频（可见动态） | 11 秒 | 11 秒 | s1。 |
| AI 视频（Seedance） | 23 秒 | 25 秒 | 中文 s4+s5=10+13；英文=14+11。 |
| 图片/冻结主体＋文字与后期推拉 | 50 秒 | 53 秒 | 中文 s2+s3+s6+s7=15+12+11+12；英文=15+13+11+14。 |
| 合计 | 84 秒 | 89 秒 | 与成片和时间轴一致。 |

最长连续静态主体段：中文 s6+s7 为 61—84 共 23 秒；英文为 64—89 共 25 秒。诊断数据只描述实际成片，不设素材比例凑数通过线。

## 6. 五项评分

0–3 分；每维至少 2 且必改清零才可 `passed`。两版问题相同，评分如下：

| 维度 | 中文 | 英文 | 理由 |
|---|---:|---:|---|
| information | 2 | 2 | 事件、实验设计与成功收束基本清楚，模拟标识明确；s4b 孔洞又恢复造成视觉信息误导。 |
| appeal | 2 | 2 | 真实返回开场与中段 AI 微距有吸引力，但约六成静态主体和字幕争位削弱整体观感。 |
| continuity | 1 | 1 | 大多数转场可跟随，但 s4b 同一样品孔洞时隐时现，破坏材料连续性。 |
| effects_rhythm | 1 | 1 | 四段 AI 有有效动态；其余静态/文字达 50/53 秒，结尾同一静态主体 23/25 秒，PPT 感仍强。 |
| readability | 1 | 1 | 多数中点字幕可读且来源未出框，但中文 1 处、英文 3 处稳定压住正文，另有换句叠印。 |

**结论：`needs_changes`。评分和 blocker 均不满足通过条件。**

## 7. 未验能力与声音边界

- 远程 ASR 未提供；未做远程转写。
- 未静音播放只证明浏览器声音状态未关闭，不等于配音发音、转写或 ASR 通过。
- 不冒称已审配音发音、人名读法、口型或精确音频对齐；声画结论仅限可见字幕与画面内容关系。
- `production_approved=false`；本轮不锁片、不终混、不发布。

## 8. 当前输入 SHA256

| 输入 | 仓库相对 POSIX 路径 | SHA256 |
|---|---|---|
| video | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.mp4` | `c23450d66678ed184b3bd0b40ea767c555b20435d7b74c1a971ba5c9b5d556fc` |
| video_en | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.en.mp4` | `8c6a20f394694d96bc5e11b5bd516a72e8c648cae1214ff3000873a419e3422d` |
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

本轮存在 blocker，按任务规则不生成 `work/record.json`，不执行 `hotspot_review_gate.py record` 的 `passed` 登记，不替其他审稿人登记。当前正式结论以本报告 `status=needs_changes` 为准。
