# t08 概念表达独立复审 · concept_r03

- reviewer：`t08-concept-r03`
- runtime：`kimi`
- mechanism_version：`2`
- frozen_at：`2026-12-02T22:10:50+08:00`
- 结论：**未通过，不登记 passed**；必改 **1**
- 范围：重读当前 `event_contract.json`、`event_map.json`、中英讲稿，核对两个结构化卖点、事实映射与素材投影。未审视觉，未读其他审稿报告，未修改作者源文件。

## 本次冻结输入

| 输入 | SHA256 |
|---|---|
| 模块2 `_internal/event_contract.json` | `0592b8cccf4d2de5a0f6ab029adf0dbacc4c295ee316068379da5cf878221177` |
| 模块3 `production/event_map.json` | `27b65b4385aeadbf46a62ea17ab8fdf307ad3f4d18461e69fc45d6eed06ea0f6` |
| 模块3 `script.md` | `d6c35a617a25a5d2364ff06363dce14d1d4ea26e9750ed25442078446aa6e552` |
| 模块3 `script.en.md` | `b3f0738482aa250f10ba1af80f5850ef18aa4fbc330a67ca5af638e5613cc69f` |

## 两个 ID 与素材对应

- `selling_points` 恰好包含两个不同 ID：**R2P1、R2P2**，与 `selected_final_points` 的两个 `point_id` 及 `event_map` 使用的 ID 一致，没有第三个正式卖点或重复 ID。
- R2P1 的 `fact_ids` 与 `selected_final_points.current_fact_ids` 一致；`asset_ids` 为 **M02、M03、M04、M05、M06**，与最终材料投影一致。
- R2P2 的 `fact_ids` 与 `selected_final_points.current_fact_ids` 一致；`asset_ids` 为 **M01、M02、M03、M06、M07、M08、M09**，与最终材料投影一致。
- 两个卖点均至少有一个 `current_event: true` 且带 `sources` 的事实进入对应台词映射：R2P1 有 F01/F08/F10/F11/F12/F19，R2P2 有 F01/F07/F09/F15/F19。素材数组无缺失、无额外 ID。

## 事实映射逐行核对

- **l01：通过。** F01 对应 12 月 1 日死亡事件，F19 对应截至 12 月 2 日未见死亡后新申报；台词没有承诺揭晓执行人姓名。
- **l02：通过。** F03/F04 分别对应 CEO 与董事长交接；台词仍把职位与剩余表决权执行分开。
- **l03：通过。** F08 对应 6,150 股 A 转 9,225,000 股 B 并捐赠，F11 对应 1:1,500 转换比例；台词未把股数增加写成财富增加。
- **l04：通过。** F11/F12 对应 A/B 票权、1→0.15 与单股机制减少 85%；总表决权和死亡当天降幅的排除仍在。
- **l05：通过。** F10 对应 11 月 16 日后的 29.6% 快照，F19 支持死亡后尚无新申报的边界。
- **l06：通过。** F07/F15 对应早于死亡的 2034 捐赠目标，F09 对应四个基金会的十一月 B 股分配；收股方不等于执行人的概念不变。
- **l07：通过。** F08/F09 对应本次转换和捐赠；gift 不等于当天市场卖出，基金会以后可能出售及回购反方均未改变。
- **l08：未通过。** F01/F03/F04/F19 均有结构化定义并对应台词，但映射还引用 **F02**；当前 `facts` 数组没有 F02，无法由结构化合同核验“下一届年会”这一事实及其来源。

## 必改问题与修法

### B01 · l08 引用了未定义的 F02

- 位置：模块3 `production/event_map.json` 的 l08 映射；模块2 `_internal/event_contract.json` 的 `facts` 数组。
- 问题：`verified_current_fact_ids` 和 `new_action` 仍使用 F02 及下一届年会安排，l08 也保留“年会消息”追踪入口，但新增 `facts` 投影漏掉 F02，造成事件映射引用悬空。不是台词事实被改写，而是当前结构化事实链不完整。
- 修法：由模块2作者按既有 claims 补齐 **F02** 的结构化事实，包括准确的 `id`、`fact`、原始 `source`、`published_at`、`status`、`current_event` 和非空 `sources`，并确认与 M02 及 l08 年会入口对应。若作者决定撤回年会事实，则须同步调整映射与台词，不能只删除 F02 而保留无来源的年会承诺。
- 复审要求：补齐后重新冻结 event_contract SHA，并复核 l08 映射；本轮不登记 passed。

## 内容概念检查

中英讲稿仍保留本次死亡事件、R2P1 单股转换机制、R2P2 职位/收股/执行/出售区分及所有关键限定。l07 指代与 l08 表决权口径没有新内容问题。热点替换后具体数字、日期、文件和执行未知不能原样成立；最强反方仍由 l07 保留；l08 仍直接回答执行人待披露。唯一阻断是上述 F02 结构化映射缺项。

## 概念四维评分

| 维度 | 分数（0—3） | 理由 |
|---|---:|---|
| clarity | 3 | 台词中的事件、两个卖点、指代与未知边界仍清楚。 |
| coherence | 3 | l01—l08 的事件→机制→区分→回答结构未变。 |
| context_sufficiency | 3 | 台词理解所需上下文完整；结构化 F02 缺项单列为映射必改。 |
| conciseness | 3 | 未新增离题或重复内容。 |

**最终判定：概念分数均≥2，但存在 B01 映射必改，因此本轮未通过，不写 passed 记录、不执行登记。**
