---
worker_id: fact-review-black-friday-r04
stage: 2
role: researcher
angle: fact_check
status: complete
blockers: []
confidence: high
---

# 黑五模块2事实核查 r04

- 范围：v3新增R2A/R2B/R2C的事实与口径；不评吸引力，不修改策划正文，保留r01—r03原件。
- 结论：**`must_fix=[]`、`warnings=[]`，可交用户讨论；`production_approved=false`。**

## R2A · 等待促销

- **64%/51%来源与样本正确**：`03_handoff.md:29`明确这是另一项NRF 10月调查、8,094人的节前计划，五年前为51%，不是实际等待行为。[NRF 10月趋势页](https://nrf.com/blog/2026-holiday-shopping-trends-what-consumers-are-planning)支持64%与51%。F08另记10月1—7日，并明确不与M06/F07的7,956人混样本。
- **旁证未混样本**：`selling_points.md:21-22`只把AE01的等待计划当另一项调查旁证，明确不能借M06的7,956人解释F08的8,094人。
- **实际支出与计划者分开**：`03_handoff.md:30-34`把131亿美元写为11月27日美国线上实际支出，并明确调查计划者不能被视为节后同一批买家；64%/51%也未写成已发生增长。[Reuters/Adobe报道](https://www.usnews.com/news/world/articles/2026-11-28/black-friday-online-shopping-rises-to-13-1-billion-in-the-us-adobe-analytics-data-shows)支持实际线上支出与日用品清单。

## R2B · 清单取舍

- `03_handoff.md:39`的82%、25%、24%、20%均标为计划，分别对应管理成本、买更便宜礼物、削减其他开支和减少送礼对象，与[NRF原文](https://nrf.com/media-center/press-releases/183-million-consumers-expected-to-shop-during-thanksgiving-weekend)一致。
- `selling_points.md:34`进一步说明这些是用途可并存的计划，不是实际完成比例。
- `03_handoff.md:40-44`只把清洁、宠物、个人卫生用品写成进入本次实际清单/占一部分，明确不证明份额、同比增长、更多人转向或每个人的购买动机；NRF计划与Adobe实际没有合成同一批人的逐单记录。

## R2C · AI入口

- **计划**：59%计划用AI、25%计划跨店找价，来源为NRF节前调查。
- **实际引荐**：AI流量同比增长100%明确经[CMSWire](https://www.cmswire.com/digital-experience/who-won-black-friday-conversions-ai-in-a-landslide/)转述Adobe，未与调查计划混写。
- **组间差**：68%明确为AI访问相对非AI访问的差异，不是AI因果、流量份额或自动下单；`03_handoff.md:49-54`与`selling_points.md:43-51`均保留自选择、绝对份额和自动订单未知。
- **Reuters不互证**：F15仍区分Reuters“较一年前高68%”与CMSWire“比非AI高68%”；`03_handoff.md:83`禁止并置成相互印证。

## 规格、绑定与批准状态

- 当前`03_handoff.md` SHA256为`1453c434733a25f4a20d3f199125f78ab935f9afdb325b4a5efe161e4c73f4b7`，已填入`creative_plan.handoff.sha256`，与本次实测一致。
- selection、creative_plan和handoff均为**9:16、1080×1920、60—90秒Shorts**；R2A/R2B/R2C分别约80/75/80秒。
- `creative_plan.status=discussion`，`selected_subroute=null`、`selected_visuals=[]`、`user_confirmation=null`；用户只聚焦R2母方向，子路线、拍法和详细方案未确认，故制作未批准。
- R2A若获选需补F08原文PDF，已在handoff与selling_points明示；这是选线后的素材待办，不影响当前事实讨论，也不冒充素材已齐。

## 未知与待办

- NRF计划是否兑现为实际等待、清单取舍或AI使用，不能由现有数据逐人追踪。
- 日用品份额、同比增长及个人购买动机未披露。
- Adobe最终AI指标原始新闻稿仍未直接取得；AI绝对份额、自动订单、因果贡献与独立复验未知。
- Reuters与CMSWire的68%基准差异仍待Adobe原稿或方法说明裁定。
- R2A如获选，F08原文PDF仍需补入正式素材包。
- 最终子路线、拍法与详细方案尚未由用户确认。

## 当前输入与SHA256

均位于`edu_videos/redian_xiangying/2026-11-29/02_topic/t06_black_friday_deals/`。

| 文件 | SHA256 |
|---|---|
| `03_handoff.md` | `1453c434733a25f4a20d3f199125f78ab935f9afdb325b4a5efe161e4c73f4b7` |
| `01_topic.md` | `208b8c53b4fa00064d0a98a789c1a687dd7bd1114a2bcbd6254be177143159c7` |
| `_internal/creative_plan.json` | `302a6846b277a69f5951fee3b8ac264c30b4d60bdf03be1f4caabc603ae815a8` |
| `_internal/selection.json` | `682e54193869ab3ac29b9f8104efaf7db64afa3bde5a30825f21d86c1a6ac5b3` |
| `_internal/claims.json` | `f143d8907d08987bc1ab9b2810fcc4874f336cbc277c19cbc75a190a5b838121` |
| `_internal/event_contract.json` | `61d382f8308bbc2612e32f9c3b0f0a0d73818d77cc8df87c1699302f5a661beb` |
| `_internal/topic_dedup_r2_variants.json` | `73f71a40dc2cbf17ef28b0d7b9e07e0bba3baaf0cb5dbb37e55db3561c2eac59` |
| `_internal/research/selling_points.md` | `34f120fb33c3b539244dc118555402f3d67c3fcbba05a2e906470663c497794a` |
| `_internal/research/audience_evidence.json` | `6dcefe958f40c7933f4371713475a846334d9ebd6c1685d5b3e9a4dd1cb6f457` |
| `_internal/research/dossier.md` | `b6e52bb046e026ca7e177da138b1465a9e67509c73c0511001a4f188be54d001` |

## 最终结论

**必改0项、警告0项，可交用户讨论。** 本轮只确认R2A/R2B/R2C的事实与统计口径，不评吸引力，不代替用户定案，不批准制作。
