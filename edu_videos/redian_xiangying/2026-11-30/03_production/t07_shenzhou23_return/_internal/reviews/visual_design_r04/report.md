---
worker_id: followup237-visual-design-r04
stage: 3
role: validator
work_unit_id: shenzhou23_visual_design
status: complete
result: fail
blockers:
  - "s4/s5：storyboard已提出有信息目的的Seedance动作，但当前中英文静态主视觉仍是平面样品卡、线框和通用光线，未形成与电影级科学模拟一致的画面设计；s4的冷热循环、s5的暴露与监测过程在静态设计中未被清楚建立。"
  - "s7：虽有成功庆祝与欢迎回家，但当前落版同时保留画面内成功/欢迎文字、下方祝贺标题、重复正文及页脚，不是storyboard所述最后2秒干净落版。"
confidence: 0.94
motion_reviewed: false
scores:
  information: 3
  appeal: 2
  continuity: 2
  effects_rhythm: 1
  readability: 3
initial_review_rechecks:
  subtitle_body_safe_area: pass
  seedance_action_and_purpose: fail
  celebration_and_final_card: partial
  wrong_78s_removed: pass
media_seconds_design_estimate:
  real_total: 62.0
  real_original_video: 11.0
  real_photos_with_short_text: 51.0
  ai_seedance_simulation: 27.0
  pure_text_or_explanatory_cards_as_main_visual: 0.0
  note: "按storyboard拟议主画面估算，不是已生成媒体实测；s4/s5若继续按当前平面预览执行，则27秒应归为图文而非AI视频。"
coverage:
  scope: static_bilingual_design
  images_reviewed: 14/14
  shots: [s1, s2, s3, s4, s5, s6, s7]
  languages: [zh, en]
  native_crops: [zh/s4, zh/s5, zh/s7]
  unverified: [动态, Seedance生成结果, 音频, 字幕烧录, 编码视频, 手机实机与平台安全区]
inputs_sha256:
  storyboard: e49708e80cc90e08310797dcabf972cba8cee4b0d273920e23d076f525d6c459
  references: ab10fbce0f28ccba4bfb45a29bba8aeac0f08aff11cdd999399d456176d8361e
  event_map: ceebbab97d7f556a5e47adae2345ccfae88c266285dcca8cc01424ffceaef18d
  creative_plan: b61dfed143af5faeda73527cbe00db30bcf75a551982d43024439ca4afaaafaf
  handoff: 7117ac08295868bf203a446e2837fb0fb5f44cf7f8b6a9e7b56afdecdef5e47a
  previews:
    zh_s1: bdec77f0c5f73c16cb42327912998b7bb55794a95d21a31c40ff792142c86346
    zh_s2: a2b21cea0cac80ce05106296e0fb99c625b308d6f390805baf9bb83cd53bdc28
    zh_s3: 8bd2cac759c23f106c2993f32074f3e12d9cb3998c0a8ed1499518dd79e5f388
    zh_s4: 6527a97582381573a8fe7c9d0c31a7b7a8b92e76501b471a30bc602ad1f85c91
    zh_s5: 80eaa536a1c3acf67bcdb49ac06f03fae9ca54d396594e06eaff8b3ce6d83121
    zh_s6: 508fa385d94fd726b48c688c98a9ac5c430d18487618073c03f594e9ab879fa3
    zh_s7: d219a7594fcb5d913a9e866472f674041b3db35f119b3743b371c60c7c3f9758
    en_s1: 55826e457f447c67fa76640c7a167257bc8f2240158eeea76329f40a4daa0cbb
    en_s2: aae00e34ade598749f1fd9aa1061936b50d7e6216f5d0ff50ec772c20e959680
    en_s3: 4b3da8b79971a4f8af8fdecd144d51f8ffb2698cc32b5dde1f803e6eeae5896c
    en_s4: 6d61e1786685b20216149d7e6482a5d67d8b120ee37fc25bff36b87914218ac1
    en_s5: d60d5d7779cb66f6f8d1aca5cc07c3c2b6d3323addae81ef65bc6c55c7c80681
    en_s6: 515cc5936cfc463b072e004986053de62feed7e07bcfa9b8fa1c1fa273fc6ad6
    en_s7: 347289d368ff48b4c843096b37e084f17ba37a6b0adeafcc9a553b542acbe79b
---

# visual.design r04 独立静态复核

**结论：不通过。** `effects_rhythm=1`，且有2项必改；本轮不登记 `visual.design=passed`。结论只针对当前拟议静态画面，不代表生成后的动态已经通过或失败。

## 查看范围与方法

- 逐张使用 `ReadMediaFile` 查看 `previews/design/zh/s1—s7.png` 与 `previews/design/en/s1—s7.png`，共 **14/14张**，重点检查s3—s7。
- 对中文s4、s5主视觉及s7下半屏做原像素裁切，确认样品纹理、光线、文字层级和落版留白。
- 核对当前 `storyboard.json`、`production/design_references.json`、`production/event_map.json` 与模块2当前 `03_handoff.md`；未采用其他新评分。
- `motion_reviewed: false`：未查看或评价动态，未验证Seedance实际生成、音频、字幕烧录、编码视频、手机实机或平台UI遮挡。

## 分数

| 维度 | 分数（0–3） | 静态设计判断 |
|---|---:|---|
| information | 3 | s3把信息收紧为5天/约7个月与职责，s4/s5保留对照、暴露和回收检验，s6/s7明确庆祝既定实验任务成功；短正文层级清楚。 |
| appeal | 2 | 真实人物与返回现场仍有吸引力，暖金色成功信息改善了结尾情绪；但中段两幅主视觉仍是平面矢量式样品卡，削弱电影感。 |
| continuity | 2 | 中英模板、来源标签和场景编号一致，s6/s7成功口径连贯；但s4/s5预览与storyboard的电影级写实模拟不对齐，s7落版也与“最后2秒干净落版”不完全一致。 |
| effects_rhythm | 1 | 文本方案已有粒子、冷热循环、扫描监测与两段式动作，且信息目的明确；当前静态设计却没有把这些动作阶段转化为足够的视觉差异，仍像在同一PPT构图上替换纹理。此项不评价实际动态，只评价拟议视觉表达。 |
| readability | 3 | 中英正文均缩短，标题与正文无重叠，下半屏留出字幕空间，英文长标题和来源标签未溢出；旧版正文/字幕团块在当前静态排版中消失。 |

## 初审四项逐项复核

### 1. 字幕/正文安全区：通过静态复核

- s2只留返回时间、在轨5天和联合飞行；s3只留两个时长数字及一行职责，s4/s5也只保留两行短说明。
- s3—s7中英文均未出现初审的字幕压正文；下半屏存在可预留给后续字幕的空白区，来源标签独立在底部。
- 此处仅确认当前静态排版和短正文，最终烧录字幕的最长行、两行换行与平台安全区仍未验。

### 2. s4/s5减少PPT并转为Seedance动作设计：未通过

**已改善：** storyboard为s4a/s4b和s5a/s5b写出两段动作，包括同架样品、粒子径迹、日照/阴影冷热循环、划痕/无划痕对照及监测扫描；这些动作有解释目的，也有“不预判性能、不展示已修复”的边界。中英文来源标签均明确“Seedance科学模拟 / 非样品实拍”。

**仍必改：** 当前14张中的s4/s5预览并没有呈现上述电影级写实方向。两幅图都沿用居中方框、两块平面纹理、地球半圆、斜线和顶部 cyan 光线；s5只是将s4的右侧铝样品替换为碳纤维纹理并增加一条黄色划痕。原像素裁切后，样品仍是规则平面纹理，s4看不到日照/阴影或冷热状态差异，s5也没有清楚区分舱内监测与舱外暴露阶段。因此不能以storyboard中的动作文字替代静态画面设计本身。

**最小修法：** 保留现有短标题和AI来源标签，只替换s4/s5主视觉预览为符合既定prompt的写实关键帧：s4明确同架石墨烯/铝及辐射、冷热环境状态，s5明确划痕/无划痕与扫描监测；两段动作是否成立留待生成后的动态审查，不在本轮宣称通过。

### 3. s6/s7成功庆祝与最后落版：部分通过，s7仍必改

- **s6通过：** 中文“各项既定任务圆满完成 / 实验任务成功”和英文对应文案在暖金色信息条中清晰可见，庆祝对象保持为既定任务，不再出现“结论未知”或重复否定句。
- **s7已有庆祝：** “祝贺神舟二十三号 / 祝贺中巴合作 / 欢迎回家”与金色标题能形成成功、合作和回家的情绪。
- **s7落版仍不干净：** 画面内部已有“实验任务成功 / 欢迎回家”，下方又出现祝贺标题及“实验任务成功·欢迎回家”正文，信息重复；同时还保留完整页脚。它是一张场景总结页，不是storyboard明确的最后2秒简洁终版。
- **最小修法：** 最终落版只保留“祝贺神舟二十三号 / 欢迎回家”一组主文案及必要的小来源标识，撤掉画面内重复成功条和下方重复正文；保留暖金色即可，不需新增特效。

### 4. 错误78s：通过

14张预览右上角均只显示 `S1` 至 `S7`，未见旧版 `78s`；storyboard总时长也已改为89秒。本轮未发现错误总时长残留。

## 设计估算介质秒数

按storyboard的拟议主画面估算，非生成后实测：

| 拟议介质 | 秒数 | 时段 |
|---|---:|---|
| 真实素材合计 | **62.0秒** | s1 11秒、s2 15秒、s3 12秒、s6 13秒、s7 11秒 |
| 其中真实原视频 | 11.0秒 | s1 |
| 其中真实照片＋短文字 | 51.0秒 | s2、s3、s6、s7 |
| AI / Seedance科学模拟 | **27.0秒** | s4 14秒、s5 13秒 |
| 纯图文/解释卡作为主视觉 | **0.0秒** | 这是拟议目标；若按当前平面预览直接执行，s4/s5的27秒仍应计为图文 |

## 登记决定

本轮存在必改，**不写入passed `record.json`，不执行通过登记命令**。修复s4/s5静态主视觉与s7干净落版后，需重新复核当前图像及输入散列。
