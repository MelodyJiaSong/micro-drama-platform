# content.final r07 · 原独立概念审稿人最终复核报告

- reviewer / attested_by：`followup239-concept-final-r03`
- runtime：`kimi`
- mechanism_version：2
- status：**passed**
- production_approved：**false**
- blockers：**无**
- frozen_at：2026-12-01T21:41:49+08:00

本轮继续本人 r03→r05 的同一独立概念审查链，只读取本人 r05 报告、r06/r07 任务和当前审查材料，未读取视觉报告，未修改被审材料。r06 concat demuxer 中间版的声画错位已实际复核并废弃；本结论只绑定 r07 任务书所列修复后的 30fps 文件，不沿用 r05/r06 的视频、SHA或通过结论。

## 1. 实际查看方式与完整覆盖

- 用 `ReadMediaFile` 重新查看当前 `final/t07_shenzhou23_return.mp4` 与 `final/t07_shenzhou23_return.en.mp4`，完整覆盖中文 **[0,86]**、英文 **[0,89]**，包括音轨、口播顺序及声画关系。
- `ffprobe` 实测：两版均为 **1080×1920、30 fps**；中文 86.000 秒，英文 89.000 秒，音视频流时长一致。
- 当前视频 SHA256 分别为 `28e7c836…879f`、`478ce962…4a43`，与 r07 任务书完全一致，且不同于已废弃的 r06 文件。
- 在本人 r07 `work/frames/` 重新抽帧：中文 **38–50 秒按 2 fps** 覆盖 24 个取样点，中文 **50–74 秒、74–86 秒按 1 fps** 各覆盖 24、12 个取样点，英文 **39–53 秒按 1 fps** 覆盖 14 个取样点；另抽取与 r06 错位复核相同的原尺寸定点帧。
- 抽帧仅作定点辅助，不冒称完整动态视觉播放；完整覆盖来自上述两版实际视频查看。本报告不打视觉吸引力分。

## 2. r06 声画错位定点复核

**r06 的段落错位已消除，未残留到 r07。**

| 定点 | 当前实际画面与口播/字幕 | 复核结论 |
|---|---|---|
| 中文 00:38.500 | s4「石墨烯和铝」双样品模拟，字幕“四项里，先看石墨烯屏蔽材料” | l04 与 s4 同步，不再停留在 s3 |
| 中文 00:45.500 | 仍为完整连续的石墨烯/铝参考样品，字幕“接受一年的太空辐射和冷热考验” | 比较条件与画面一致，无错位或结果预告 |
| 中文 00:50–01:02 | s5 划痕/无划痕对照与监测，l05 依次说明另一项实验 | 50 秒切点正确，开放问题保持 |
| 中文 01:03.500 | s6 真实返回画面与“各项既定任务圆满完成”，l06 官方通报 | 成功段进入正确，不再停留在 s5 |
| 中文 01:14.500 | s7「祝贺神舟二十三号」，l07 准备、在轨实干与归来 | 74 秒切点正确 |
| 中文 01:25.000 | s7 简洁祝贺落版，字幕“欢迎回家！” | 片尾未再缺段或错用 s6 |
| 英文 00:39.500 | s4「Graphene and aluminium」，l04 开始 | 英文声画顺序同步恢复 |
| 英文 01:04.500 | s6「A successful experiment mission」，l06 官方通报 | 64 秒切点正确 |
| 英文 01:15.500 | s7「Congratulations, Shenzhou 23」，l07 开始 | 75 秒切点正确 |
| 英文 01:28.000 | s7 英文祝贺落版 | 89 秒英文片尾完整 |

中文 l04 的 24 个等间隔取样点均为 s4，英文 s4 的 14 个取样点也全部对应本段；r06 中 l04 配 s3、后续段整体滞后及 s7 缺失的问题不再出现。

## 3. 中文 l04 慢节奏与放大画面

- 当前 timeline 将 s4 从 10 秒延长到 **12 秒**，l04 音轨为段内 **0.35–10.994 秒**；SRT 四个信息拍依次为 **38.350–41.311、41.311–45.037、45.037–47.503、47.503–48.994 秒**。
- 实际音轨中，较慢语速仍按“石墨烯屏蔽材料 → 等面积密度铝参考 → 一年辐射和冷热 → 回收后比较”连续推进；信息拍之间没有破坏理解的断裂，48.994 秒结束后至 50 秒转场衔接自然。
- s5/s6/s7 相对原结构统一顺延 2 秒至 **50/63/74 秒**，各自口播、字幕和画面顺序一致；中文总长 86 秒，未挤压片尾。
- 主画面已放大为 **1040×1160**。当前双样品、支架和模拟身份标签均仍清楚，左右材料保持完整，没有因裁切产生材料孔洞、性能优劣、自动修复或回收结果已出的新暗示。
- s5 仍以预置划痕与无划痕样品提出“最后能恢复到什么程度”的开放问题，没有把实验名称当成已验证结果。

## 4. 事件、成功限定与科学未知边界

当前双语脚本、timeline、SRT、字幕清单、`event_map`、模块2 `event_contract`、`selling_points` 与 `03_handoff` 相互一致；除中文 l04 节奏及整体画面放大外，事件和事实边界未改。

| 段落 | 中文时间码 | 英文时间码 | 概念复核 |
|---|---:|---:|---|
| l01 / s1 | 00:00–00:11 | 00:00–00:11 | 神舟二十三号返回、三人出舱与两项材料实验继续构成唯一片头反差，未说实验从返回日才开始。 |
| l02 / s2 | 00:11–00:26 | 00:11–00:26 | 11 月 30 日 05:21 着陆、06:13 三人出舱、阿里五天及首次中外联合飞行完整。 |
| l03 / s3 | 00:26–00:38 | 00:26–00:39 | 安装样品/装置、参与四项中巴合作实验、约七个月准备对应五天在轨；训练与任务素材身份未混同科研结果。 |
| l04 / s4 | 00:38–00:50 | 00:39–00:53 | 石墨烯与等面积密度铝参考、一年辐射和冷热、回收后比较的条件完整，未预判性能优劣。 |
| l05 / s5 | 00:50–01:03 | 00:53–01:04 | 预置划痕/无划痕、近一年环境与恢复程度仍为开放问题，未展示已修复结论。 |
| l06 / s6 | 01:03–01:14 | 01:04–01:15 | “官方通报/official report”“各项既定任务/all assigned tasks”“按计划开展”继续限定成功对象。 |
| l07 / s7 | 01:14–01:26 | 01:15–01:29 | 以准备、在轨实干、平安归来收束，祝贺中巴/国际合作并欢迎回家，简洁落版。 |

- 庆祝对象仍只是官方确认的**既定实验任务完成**，不是科研数据、材料性能或近一年后的科学结论已经完成。
- “人回来了，实验却没结束”只在片头出现一次；结尾没有恢复反复否定或堆叠未知声明。
- 四项实验仍只展开两项；人员返回、持续暴露、回收与材料结论的时间表保持区分。
- 最强反方“常规运营不应包装成技术领先或科学突破”仍成立且被遵守：全片没有领先、世界纪录或科研成果宣称。

## 5. 概念评分

| 维度 | 分数（0–3） | 理由 |
|---|---:|---|
| clarity | **3** | 返回事件、主体职责、两个对照及时间尺度清楚；r07 声画同步后，实验条件与真实/模拟素材身份均明确。 |
| coherence | **3** | 真实返回、短任务职责与准备、持续实验、官方完成、合作与回家祝贺顺序连贯；l04 慢节奏和后续顺延未破坏接续。 |
| context_sufficiency | **3** | 日期、人员、任务、比较条件、一年/近一年及官方完成口径充分，成功限定与科学未知边界完整。 |
| conciseness | **2** | 仍只展开四项中的两项，结尾落版简洁；s6 成功措辞和 s7 约七个月准备的总结性复现可接受，不构成必改。 |

四项均至少 2 分，且必改清零，故 `status=passed`。

## 6. 必改清单

**无。**

`production_approved=false`。本报告不锁片、不终混、不发布，也不代替其他审查或人工批准。

## 7. 未验项

- 远程 ASR 未提供，**未做远程 ASR 转写质检**，不以字幕文本或本地结果冒充 ASR 通过。
- 实际观看用于判断音轨、口播顺序、节奏和声画关系，不声称完成逐字转写、发音或语言审复验。
- 未打视觉吸引力分，未验证未公开的在轨原始操作、科研数据或未来材料结论。

## 8. 当前输入 SHA256

以下路径均为仓库相对 POSIX 路径，哈希于本报告写入前实际计算。

| 输入 | 路径 | SHA256 |
|---|---|---|
| script_zh | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/script.md` | `6884d7a768e5f46023de234ae8884ad23661eb4215aa628a433719e6f2c004f7` |
| script_en | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/script.en.md` | `17fc2b13f865e05b76bff7c4d81047181f281486c8acbd5e05e94487821bbce6` |
| video | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.mp4` | `28e7c836e099c38d9d833c45ce2c02021d4143891e6edb2e5f440ed1a437879f` |
| video_en | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.en.mp4` | `478ce96228c1fb9cfd4bbead2f751047ddf8da2cd3aeb6b7e3e1e67237654a43` |
| edit_timeline | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/timeline.json` | `24c50092a0b3b4d5b0d8b199f3ff9cb86996b3f34a1663d5da67afd67bc211b0` |
| edit_timeline_en | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/timeline.en.json` | `f4eaced0b4c624c6f407677b1db308a12575af169d4bf29819800073d8068f3d` |
| subtitles | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/production/subtitles.json` | `aabb0e8772fd883647183f985ea36220f041f8514e2027a79658ce0e7ef081b7` |
| subtitles_zh（清单内实际文件） | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.srt` | `9b749a8d5e3b29551b8c118718ad0104149cb7e536e752a476a706141ca25866` |
| subtitles_en（清单内实际文件） | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.en.srt` | `21722c5560c5a1e16b401ed4193aa5c5766e330f5cfa0f64588092c8aa817281` |
| event_contract | `edu_videos/redian_xiangying/2026-11-30/02_topic/t07_shenzhou23_return/_internal/event_contract.json` | `5b3d10b16ebb2b21324898cd34c69b2673266c6979443c58b29115cf527b152c` |
| event_map | `edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/production/event_map.json` | `ceebbab97d7f556a5e47adae2345ccfae88c266285dcca8cc01424ffceaef18d` |
| selling_points | `edu_videos/redian_xiangying/2026-11-30/02_topic/t07_shenzhou23_return/_internal/research/selling_points.md` | `94e0ef47418ac9abf1ba8f17c8c840950c579a58a6ebf733a71811498ffe0578` |
| creative_plan | `edu_videos/redian_xiangying/2026-11-30/02_topic/t07_shenzhou23_return/03_handoff.md` | `7117ac08295868bf203a446e2837fb0fb5f44cf7f8b6a9e7b56afdecdef5e47a` |

字幕清单中的两份 SRT 实际 SHA256 与 `production/subtitles.json` 内登记值一致。
