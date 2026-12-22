---
worker_id: followup237-visual-design-r05
stage: 3
role: validator
work_unit_id: shenzhou23_visual_design
status: complete
result: passed
blockers: []
confidence: 0.97
motion_reviewed: false
scores:
  information: 3
  appeal: 3
  continuity: 3
  effects_rhythm: 2
  readability: 3
r04_rechecks:
  s4_s5_flat_css_cards_replaced: pass
  s7_clean_celebration_card: pass
  subtitle_body_safe_area_retained: pass
  wrong_78s_absent: pass
media_seconds_design_estimate:
  real_total: 62.0
  real_original_video: 11.0
  real_photos_with_short_text: 51.0
  ai_seedance_simulation: 27.0
  pure_text_or_explanatory_cards_as_main_visual: 0.0
  note: "按storyboard拟议主画面估算；两张Codex图只是设计参考，不是已生成Seedance视频，不计作动态验收。"
coverage:
  scope: static_bilingual_design
  design_images_reviewed: 14/14
  reference_keyframes_reviewed: 2/2
  shots: [s1, s2, s3, s4, s5, s6, s7]
  languages: [zh, en]
  native_crops: [references/s4_seedance_keyframe, references/s5_seedance_keyframe, zh/s7]
  unverified: [动态, Seedance实际生成, 音频, 字幕烧录, 编码视频, 手机实机与平台安全区]
inputs_sha256:
  storyboard: e49708e80cc90e08310797dcabf972cba8cee4b0d273920e23d076f525d6c459
  references: 77107b1e97dda9443f9663c761e37da175ee1011153a6e74a10a6632abb2c66b
  event_map: ceebbab97d7f556a5e47adae2345ccfae88c266285dcca8cc01424ffceaef18d
  creative_plan: b61dfed143af5faeda73527cbe00db30bcf75a551982d43024439ca4afaaafaf
  handoff: 7117ac08295868bf203a446e2837fb0fb5f44cf7f8b6a9e7b56afdecdef5e47a
  previews:
    zh_s1: bdec77f0c5f73c16cb42327912998b7bb55794a95d21a31c40ff792142c86346
    zh_s2: 6698948965ec64b3140e1c8680f421fa2b6ae6412401d0f6b24de1ca3e3eeceb
    zh_s3: 8bd2cac759c23f106c2993f32074f3e12d9cb3998c0a8ed1499518dd79e5f388
    zh_s4: 0c17610341cbfc10d1c678f8fb35c4ce0c92125e110bd6910fd09cdfd4ad0527
    zh_s5: ce0638f587e9b7e9f00dc86baa0346a6c5904d66895e12481d1a698d38bb3c4c
    zh_s6: 508fa385d94fd726b48c688c98a9ac5c430d18487618073c03f594e9ab879fa3
    zh_s7: 4b4553cf4e2633976d0e463d43b595390fbf4816b097ebd9aecbd2384f13bc30
    en_s1: 55826e457f447c67fa76640c7a167257bc8f2240158eeea76329f40a4daa0cbb
    en_s2: aae00e34ade598749f1fd9aa1061936b50d7e6216f5d0ff50ec772c20e959680
    en_s3: 4b3da8b79971a4f8af8fdecd144d51f8ffb2698cc32b5dde1f803e6eeae5896c
    en_s4: 688e3a95c332d82ff3eaa70b4c91cd2de97d0a3b8a6588e29961a5c2586201a0
    en_s5: 0df006aca146067049b1a2ada50abe63efc7a0395ce3466ce1b7d62ae147a26b
    en_s6: 515cc5936cfc463b072e004986053de62feed7e07bcfa9b8fa1c1fa273fc6ad6
    en_s7: f28a03952f0715e6df665d551eaf4cf4209af0fa30ed60c8e675fe255328d1da
  reference_keyframes:
    s4: 6142e3f4d4638ef9c1b0a90110439a2b02b9724eee7335906d95b1fbba6a24bf
    s5: c6c6f9943a58027411b67fd08e317fa87ab29165bbbe48e31a2b7ba27ca71714
---

# visual.design r05 独立静态复核

**结论：通过。** r04两项必改均已清零，五项分数均不低于2，`blockers=[]`。本结论仅限当前静态双语设计，不是Seedance生成后的动态通过结论。

## 查看范围与方法

- 逐张使用 `ReadMediaFile` 核看当前 `previews/design/zh/s1—s7.png` 与 `previews/design/en/s1—s7.png`，共 **14/14张设计图**。
- 逐张核看 `previews/references/s4_seedance_keyframe.png` 与 `s5_seedance_keyframe.png`，共 **2/2张参考关键帧**。
- 对两张参考关键帧的样品区域及中文s7落版下半屏做原像素裁切，核对霜感、粒子轨迹、划痕、扫描光和文字层级。
- 只读取当前storyboard、design_references、event_map和模块2当前03_handoff；未读取其他评分。
- `motion_reviewed: false`：未验动态、Seedance实际生成、音频、字幕烧录、编码视频、手机实机或平台UI遮挡。两张Codex生成图仅作设计参考，不冒充Seedance视频。

## 分数

| 维度 | 分数（0–3） | 静态设计判断 |
|---|---:|---|
| information | 3 | 材料同架对照、辐射/冷热暴露、划痕/无划痕与回收检验均有明确视觉对应；s6/s7清楚庆祝既定实验任务成功，不把后续材料结果提前写成成功。 |
| appeal | 3 | s4/s5的照片级金属、碳纤维、地球与舱体细节显著提升写实感；s6/s7真实返回画面和暖金祝贺形成明确的成功与欢迎回家情绪。 |
| continuity | 3 | 中英7场模板、来源标识和短正文一致；s4/s5参考图与storyboard的电影级写实方向现已对齐，s7也与简洁成功落版一致。 |
| effects_rhythm | 2 | s4a/s4b与s5a/s5b的粒子、冷热循环、扫描监测、横移/推近/拉远具有信息目的，静态关键帧足以支持拟议动作设计；实际运动连续性、样品一致性和节奏仍须生成后审查，因此不在静态阶段给3分。 |
| readability | 3 | 中英标题、短正文和来源标签均清楚，无旧版字幕/正文叠字；s7只保留一组祝贺主文案和必要小来源，英文未溢出。 |

## r04两项必改复核

### 1. s4/s5平面CSS卡片与动作目的不足：清零

- **s4：** 中英预览及参考关键帧均显示同一金属实验架上的左侧深色蜂窝/编织纹理石墨烯与右侧银色拉丝铝参考样品。原像素下可见右侧样品及架体边缘的轻薄霜感、左侧强日照与右侧相对阴影，以及背景中的细长粒子轨迹。材料对照和环境暴露不再依赖平面文字卡解释。
- **s5：** 左块碳纤维有清晰斜向预置划痕，右块保持完整；一条窄蓝监测扫描光横过两块样品，扫描设备也进入画面。对照组与监测目的在一眼内可辨认，且没有展示划痕自动愈合。
- storyboard仍明确四段Seedance动作：s4a/s4b各7秒、s5a/s5b各6.5秒。当前两张Codex参考图只证明设计方向与关键帧信息成立，**不证明这些动作已经生成或通过动态审查**。

### 2. s7成功庆祝重复、缺少干净落版：清零

- 画面内旧“实验任务成功 / 欢迎回家”条已移除，返回舱与人物不再被成功条遮挡。
- 中文只保留“祝贺神舟二十三号”及“祝贺中巴合作 · 欢迎回家”；英文只保留对应的一组祝贺与欢迎回家文案。
- 下方保留大面积安静留白和必要的小来源标识，暖金标题与s6成功庆祝连贯，符合storyboard最后2秒简洁落版的静态设计。

## 其余初审项保持通过

- s2—s5短正文与下半屏字幕预留区仍在，未见字幕/正文重叠；最终烧录字幕未验。
- 14张设计图右上角均只有 `S1` 至 `S7`，未见错误 `78s`；storyboard总时长为89秒。
- s6继续明确“各项既定任务圆满完成 / 实验任务成功”，结尾庆祝对象未改变。

## 设计介质秒数估算

按storyboard拟议主画面估算，非生成后实测：

| 拟议介质 | 秒数 | 时段 |
|---|---:|---|
| 真实素材合计 | **62.0秒** | s1 11秒、s2 15秒、s3 12秒、s6 13秒、s7 11秒 |
| 其中真实原视频 | 11.0秒 | s1 |
| 其中真实照片＋短文字 | 51.0秒 | s2、s3、s6、s7 |
| AI / Seedance科学模拟 | **27.0秒** | s4 14秒、s5 13秒 |
| 纯图文/解释卡作为主视觉 | **0.0秒** | s4/s5已改用写实设计关键帧；最终介质仍以实际Seedance生成和剪辑为准 |

## 未验范围

本轮只通过 `static_bilingual_design`。未验四段Seedance实际动态、样品跨镜头一致性、字幕最终烧录、音频、编码成片、手机实机和平台安全区；这些不得以本报告替代。
