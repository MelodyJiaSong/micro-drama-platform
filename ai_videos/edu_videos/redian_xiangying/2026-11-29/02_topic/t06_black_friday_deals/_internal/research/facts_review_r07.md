---
worker_id: fact-review-black-friday-r07
stage: 2
role: researcher
angle: fact_check
status: complete
blockers: []
confidence: high
---

# 黑五模块2事实核查 r07

- 范围：v4以R2C为baseline新增的R2C1/R2C2/R2C3；只审事实与口径，不评吸引力，不改作者文件，保留旧审原件。
- 结论：**`must_fix=[]`、`warnings=[]`，可交用户讨论；`production_approved=false`。**

## R2C1 · 任务与测量边界正确

- 59%及推荐、礼物灵感、清单、预算、跨店找价五种用途均为[NRF节前计划](https://nrf.com/media-center/press-releases/183-million-consumers-expected-to-shop-during-thanksgiving-weekend)，用途可并存，不是实际完成比例；只口播59%不改变事实。
- 100%为[CMSWire转述Adobe](https://www.cmswire.com/digital-experience/who-won-black-friday-conversions-ai-in-a-landslide/)的实际AI引荐流量同比增长，只覆盖从AI服务点击链接到零售网站的环节，不覆盖整个研究过程。
- 站内助手与自动订单未被该指标测到；现实中可能存在自动下单，但不能由本组数据推出。59%计划与100%实际没有拼成同一人的过程。

## R2C2 · 组间差与双解释正确

- 68%仍是AI引荐访问相对非AI访问的实际组间差，CMSWire二手转述身份保留。
- Reuters另一个“较一年前高68%”未与CMSWire互证，F15和V3均继续区分基准。
- “推荐改善匹配”和“高意图用户更常使用AI”均以可能性呈现；没有随机实验或因果拆分，不能分配两种解释各占多少，也未把假设画成已证人群。
- AI有效与用户自选择可以同时存在，组间差只回答谁更可能转化，不单独回答为什么。

## R2C3 · 增速、转化与规模分开

- 主口播只保留100%与绝对份额未知；68%仅作标有“组间差”的辅助卡。
- 绝对份额未披露，也没有与搜索、社交等渠道的规模对比，因此未推出主渠道或渠道预算建议。
- 低基数只保留为可能性，未写成事实；规模卡写“未披露”而不是0。
- 份额未知不妨碍小规模测试，但成本、增量与最终Adobe原稿仍未知，未形成预算建议。

## 规格、绑定与批准状态

- 当前`03_handoff.md` SHA256为`1f42cfce03d4249ae3e6d3f9ff80158c212e5bc9284f573c4b57d33425d928b4`，与`creative_plan.handoff.sha256`一致。
- selection、creative_plan和handoff均为**9:16、1080×1920、60—90秒Shorts**；R2C1/R2C2/R2C3分别约75/70/70秒。
- 推荐R2C2及V2双解释、V3简短标注一致。
- 用户只把R2C设为baseline；`creative_plan.status=discussion`、`selected_visuals=[]`、`user_confirmation=null`，新子路线与详细方案未确认，制作未批准。

## 未知

- NRF计划用途的实际完成比例与逐人购物过程未知。
- Adobe最终AI原稿仍未直接取得，AI引荐与转化明细仍是CMSWire二手转述。
- AI绝对份额、搜索/社交规模对比、成本与增量未知。
- 站内助手、自动订单、随机实验与因果拆分未知，两种解释的贡献无法分配。
- Reuters与CMSWire的68%基准差异仍待Adobe原稿或方法说明裁定。
- 低基数只是可能性；新子路线、拍法与详细方案尚未确认。

## 当前输入与SHA256

均位于`edu_videos/redian_xiangying/2026-11-29/02_topic/t06_black_friday_deals/`。

| 文件 | SHA256 |
|---|---|
| `03_handoff.md` | `1f42cfce03d4249ae3e6d3f9ff80158c212e5bc9284f573c4b57d33425d928b4` |
| `01_topic.md` | `01f1fcf9384f6cf31cb198cdb46730f0b2e1f78003609bd688286eebc0948b69` |
| `_internal/creative_plan.json` | `765ea62a255820d3ef5cdffe8a172b45758d0d9068ef45f9491a017e07dcbc69` |
| `_internal/selection.json` | `72d0983d0d1a8841013b90ea26387e6483b7f53ea024fa6b628e5b6b58998dd7` |
| `_internal/claims.json` | `f143d8907d08987bc1ab9b2810fcc4874f336cbc277c19cbc75a190a5b838121` |
| `_internal/event_contract.json` | `61d382f8308bbc2612e32f9c3b0f0a0d73818d77cc8df87c1699302f5a661beb` |
| `_internal/topic_dedup_r2c_variants.json` | `475dea669943f26982c79d1bdf95acd1661af3ce7cfa3825cbde73652ce31a3f` |
| `_internal/research/selling_points.md` | `6ce05aae9275ebc0571c62dc55c7c71b280056711ec5224e3dac7ecbe36806ac` |
| `_internal/research/audience_evidence.json` | `3d7ed217180462a52f14c042ddbe9788b80ae8e7cf0d9ca76a6933e904aaed73` |
| `_internal/research/dossier.md` | `bb0b4d702abd228f9e11502770cc68d7a0217596067f24631c65d22f73de6cfa` |

## 最终结论

**必改0项、警告0项，可交用户讨论。** 本轮不评吸引力，不代替用户选择子路线或详细方案，不批准制作。
