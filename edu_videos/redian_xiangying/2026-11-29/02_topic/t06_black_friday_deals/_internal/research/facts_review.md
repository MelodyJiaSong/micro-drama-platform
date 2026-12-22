---
worker_id: fact-review-black-friday-r01
stage: 2
role: researcher
angle: fact_check
status: complete
blockers: []
confidence: high
---

# 黑五模块2独立事实核查

- 核查日期：2026-11-29
- 范围：候选研究、事实与素材台账、用户交接页；不评吸引力，不修改作者文件。
- 结论：**当前不可交用户讨论（`candidate_discussion_ready=false`）**，有3项必改；**不批准制作（`production_approved=false`）**。
- 作者的BLS CPI-U数值与采用决定保留；必须撤回的是“Reuters 3.8%与BLS原表不一致”的判断。

## 必改

### MF01 · Reuters 3.8%不是已证明的BLS冲突

**位置**：`_internal/claims.json:15`（F11）；`angles/02_shopper_pressure.md:9`；`dossier.md:72`；`01_topic.md:15`；`03_handoff.md:15,64`；`04_improvements.md:11`。

Reuters只写“inflation, running at 3.8%”，未注明指标。[BEA 11月25日10月报告](https://www.bea.gov/news/2026/personal-income-and-outlays-october-2026)明确：10月PCE价格指数同比**3.8%**，核心PCE同比3.3%。这与[BLS 9月CPI-U同比3.7%](https://www.bls.gov/news.release/archives/cpi_10142026.htm)、[10月总体CPI同比未发布](https://www.bls.gov/news.release/cpi.nr0.htm)可以同时成立。Reuters究竟指哪项指标仍未知，但现稿没有依据把它判成错误或不一致。

**最小修法**：保留“本片采用BLS CPI-U”的选择，把F11和上述正文改成指标说明：五年22.0%、9月CPI-U同比3.7%、10月季调环比0.4%、10月总体同比未发布；Reuters的3.8%未注指标，BEA 10月PCE同比也是3.8%。取消“Reuters/BLS差异”核查插段；F11增加BEA来源，不再标为`source_discrepancy`。

### MF02 · Reuters不能交叉证明“AI比非AI转化高68%”

**位置**：`_internal/claims.json:19`（F15 evidence）；`angles/03_ai_shopping.md:8`。

[CMSWire](https://www.cmswire.com/digital-experience/who-won-black-friday-conversions-ai-in-a-landslide/)转述Adobe最终数据：**AI引荐访问比非AI访问转化高68%**。[Reuters](https://www.usnews.com/news/world/articles/2026-11-28/black-friday-online-shopping-rises-to-13-1-billion-in-the-us-adobe-analytics-data-shows)原句却是：chatbots和AI浏览器流量“converting into purchases 68% more effectively **than a year earlier**”。前者比较非AI组，后者比较上年，不能叫同口径交叉支持。NBC已有自动字幕`nbc_black_friday_record.en.vtt:229-239`支持AI流量同比100%，但也只是媒体转述。

**最小修法**：删除“Reuters和NBC交叉支持68%/100%”及“Reuters也报道68%”所暗示的印证关系。保留CMSWire口径并继续标二手；另记Reuters的比较基准不同，待Adobe最终原稿核定。NBC只作为100%的媒体同述，不称独立复验。

### MF03 · 一个用户可见候选点漏掉NRF“节前计划”

**位置**：`03_handoff.md:30`；`selling_points.md:19-22`；`angles/04_audience_and_competition.md:17`。

“销售创新高，82%仍在管理成本”把节后实际支出与NRF节前计划并列，却省略“计划”，容易读成同一批人的节后实际行为。Adobe必需品观测和NRF计划调查也是不同来源、不同样本，不能合成一张实测购物清单。`claims.json` F07与`audience_evidence.json` AE01本身的限定正确。

**最小修法**：改为“Adobe记录黑五线上支出创新高；NRF另一项节前调查中，82%的节日购物者计划管理成本；Reuters转述Adobe称折扣也用于购买必需品”。同步在卖点与角度四补“节前计划”，不要写成实际82%或同一样本。

## 警告

1. **最低广告价的发言归属**：F05及`angles/01_discount_strategy.md:11`把“一周例外”和“系统卡住”都归为厂商说法。[NPR转写](https://www.npr.org/2026/11/27/nx-s1-6054055/the-strategy-behind-those-black-friday-deals)中前者由记者Malone概述，后者才是Marechal直接解释。建议写“NPR解释最低广告价可设一周例外；Marechal另称自动跟价可能卡住”。
2. **Target价保不是无条件全渠道互保**：[当前条款](https://www.target.com/help/article/000062256)列Target.com、Target门店、Target Circle，不列竞争对手匹配。节日条款是11月1日起购买的合格商品，若Target价格在12月24日或之前更低可申请匹配；一般规则含14天期限，且其他Target门店的店内价格匹配被排除。现有“自身渠道”方向正确，详细稿需保留合格商品和渠道限制。
3. **Bloomberg快照记录不完全一致**：F20/AE05/角度四写1,351次观看、7赞、4评论；已存`bloomberg_ai_shopping.info.json`为1,376、7、3。搜索与下载动态快照可不同，但应分别写观测时间和工具，不能混称同一下载时快照。本审查未把任何一组当成当前实时数。
4. **两项NRF调查样本不同**：F08的64%/56%来自10月调查；NRF检索记录显示样本为8,094名成年人、10月1—7日。11月感恩周末调查才是7,956人、10月30日—11月9日。现稿已提示不混分母，详细方案应直接列出各自样本。
5. **Adobe证据等级不要混升**：Adobe直接页面支持131亿美元/11.1%；本次直接读到的Adobe页面未给黑五AI流量100%、非AI组转化差68%及F16明细，这些仍只能归于CMSWire二手转述。

## 已确认

- **NPR桌游个案**：11月27日转写确有Target“50%-off games”陈列、《Sell Me A Sasquatch》和“placement and sale…almost a year”；Marechal称1—2月推介。现稿正确。
- **网络效应与价格卡住边界**：Daisy Ritz的“ignite”只证明厂商目标，未证明销量、利润或传播结果；“get stuck”是行业风险，现稿没有写成本款已发生。两个关键边界均正确。
- **Target活动与当前价保方向**：[Target官方](https://corporate.target.com/press/release/2026/11/target-announces-black-friday-deals-and-giveaways-to-help-families-save-big-on-gifts-they-ll-love-to)支持11月22—29日、数千礼品最高五折；商品搜索快照支持$9.99、reg $19.99。价保与零售商自动跟价不是一回事。
- **NRF 82%/59%及样本**：[NRF原文](https://nrf.com/media-center/press-releases/183-million-consumers-expected-to-shop-during-thanksgiving-weekend)支持82%及25%/24%/20%/20%分项、59%及32%/31%/25%/25%/25%用途；样本7,956名成年人，10月30日—11月9日，±1.1个百分点。都是计划，不是实际。
- **182.7 million中文数量**：等于**1.827亿人**，不是182.7万；原文为估计计划购物人数，F19处理正确。69%（126 million）计划黑五购物亦有原文支持。
- **BLS数值**：[五年页](https://www.bls.gov/opub/ted/2026/consumer-prices-up-22-0-percent-over-5-years-ending-october-2026.htm)支持CPI-U 22.0%、食品24.0%、能源33.2%，均为截至2026年10月的五年未季调变化；9月同比3.7%、10月季调环比0.4%及10月总体同比缺失均有原表支持。
- **Adobe支出**：[Adobe假日报告](https://business.adobe.com/resources/holiday-shopping-report.html)直接支持黑五131亿美元、同比11.1%；[9月预测](https://news.adobe.com/news/2026/09/adobe-us-holiday-shopping-season-to-hit-record)为129亿美元。现稿正确区别实际与预测、名义美元支出与实际购买力/件数/利润。
- **AI指标与限制**：CMSWire支持100%、68%、上年38%，以及加购61%、每次访问收入126%、停留84%。现稿没有把100%或68%误写成流量份额或AI因果，且正确保留自选择、低基数、站内助手未覆盖和供应商利益限制。
- **Adobe方法范围**：9月原文支持超过1万亿美国零售访问、1亿SKU、18品类；现稿未把总体方法冒充每项黑五AI指标的相同样本。
- **素材承诺与缺口一致**：8件正式素材确为1图、3视频、4 PDF；Target该款真实陈列/价格恢复、Adobe最终AI原稿与份额、全渠道及节后结果均列为缺口。BLS/Reuters打印失败、M04/M08未回听等限制一致，未承诺不存在的素材。

## 未知与未核

- Adobe黑五最终AI指标原始新闻稿仍未取得；Reuters与CMSWire的68%比较基准差异待原稿或方法说明裁定。
- Reuters未注明3.8%的指标和月份；BEA PCE提供一致解释，但不能证明其实际所指。
- AI流量绝对份额、自动订单占比、因果贡献、具体AI指标样本及独立复验仍未知。
- Target该款店内陈列、成本分担、销量利润、节后价格恢复及是否卡住仍未知。
- NRF完整原始问卷、抽样与加权细节、节后实际人数和全渠道实际结果仍未知。
- 本审查核的是NPR文字转写及NBC已有自动字幕相关段落；未回听NPR权威音频或M04/M08原声，未补读未取得的M04/M08完整字幕。
- YouTube快照的搜索与下载精确观测时刻未全部统一；不把快照当实时表现。

## 输入与读取时SHA256

| 输入（均位于`edu_videos/redian_xiangying/2026-11-29/02_topic/t06_black_friday_deals/`） | SHA256 |
|---|---|
| `_internal/claims.json` | `7fd9f4955e5862ee828018d72c79e406f20f8701ae0b2b9d507e246f57fe1f01` |
| `_internal/event_contract.json` | `61d382f8308bbc2612e32f9c3b0f0a0d73818d77cc8df87c1699302f5a661beb` |
| `_internal/selection.json` | `9d9ee6330bee43f43bf5765b683fbfc23954645cd342406b499d97119e231937` |
| `_internal/media_ledger.json` | `ab7b3257e85b55dd98f839c8af704843a0ab3bf78bd894ac21de975e0eeb452f` |
| `_internal/research/dossier.md` | `35a688bd8703ed6d419b6fd7146294c370dcb79ecae9fbd76c58a185f9c65b00` |
| `_internal/research/selling_points.md` | `ec8bb31c739cc00d6886c0b779c940ceccdaaf29e0281642bcca05d949337e15` |
| `_internal/research/audience_evidence.json` | `64f02e3bd4244ba1ed6975cbb732921709a611ada75a4e5ab40dc8492ec1497c` |
| `_internal/research/angles/01_discount_strategy.md` | `b48a984354f97b21ea2d8b810053afbeb208965f57db15079c13a75776833cfc` |
| `_internal/research/angles/02_shopper_pressure.md` | `d6528304b2c68107fb5bb17fbc051d8eeb2359ac1ebaaf3167b016b8b69dc86b` |
| `_internal/research/angles/03_ai_shopping.md` | `1f4a6f4fe628dffcede1bd02e661d87a2ecbd798b7e7915fb9b91c1113bb8d09` |
| `_internal/research/angles/04_audience_and_competition.md` | `af44f4d1aff2417927538878a82b851aa96cb2625640a13783c075e93513e1b0` |
| `01_topic.md` | `54f84e04945a87006cac602c70251df5ea887f294a03defa7a9979fdef438469` |
| `03_handoff.md` | `e367d14edc8aed904e168ba6e0045cc01ba6b73c1fdfa36ab2f7a9bdec0f3708` |
| `04_improvements.md` | `22d5420dcf537a133a2c4569f1a6b6bf2a547a0c4e9b2f8019a3495c9fca4fdd` |
| `assets/index.md` | `f34e851c944405b8655b480b5be5db8cfacd6816ae2a1c27a2b70b80c2890205` |

## 最终结论

完成MF01—MF03并同步受影响引文前，**不可交用户讨论**；完成后可重新评估候选讨论状态。本次审查不包含也不授予制作批准。
