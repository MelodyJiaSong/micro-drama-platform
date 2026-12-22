---
worker_id: cr450_facts
stage: 3
role: validator
level: fact
status: complete
round: 3
verdict: pass_with_stated_limits
blockers: []
script_fact_pending: []
---

# 双语讲稿受影响事实最终复核

结论：前次两版l01的报道日精度问题已关闭；当前两版受影响的关键事实口径通过，无遗留事实blocker。本轮只读当前双语讲稿、claims源ID与event_contract新增facts映射，未读语言审报告、未扩研、未改作者源、未调用外部服务。该结论不替代语言、观众、视听、完整音频或成片审查。

| 检查项 | 结果 |
|---|---|
| l01消息日期 | pass。中文为12月5日消息已定型；英文明确reports said及had finalized，不再将报道日断定为精确评审日，符合F01“近日”边界。 |
| 中文l06去型号 | pass。“日本和法国，两国都有高铁按320运营”是存在性陈述，由已审JR E5与SNCF INOUI代表资料支持；不泛指两国所有列车、全程均速或全球完整排行。英文仍明确代表产品与up to，同样可用。 |
| l02/l07/l08 | pass。中国已运营350与CR450运营目标400分别陈述，未将目标写成已常态商业运营。 |
| l09/l10紧急制动 | pass。中文明确400至停车、紧急制动及不超过6500米；英文emergency stop within six and a half kilometers表述要求，6.5×1000=6500米。后句均给干燥平直条件，英文dry, straight, level明确；均与CR400从350的距离上限比较。英文l10的braking承接l09 emergency stop上下文，不另指常用制动。 |
| l03–l05规划与旅程 | pass_with_limits。现有约一小时和规划约50分分开，不宣称新线已经开通、不作不同站点精确节省。后句保留到站、候车与接驳，50分不能作为门到门或全部归功CR450的承诺。 |
| l12/l13情绪与愿望 | pass。第一人称自豪与未来希望明确；未伪装全民民意或已实现的人群收益，不含正式开行日期。 |
| EC facts映射 | pass。20项与claims的source_ids逐项完全一致，缺失/多余/错映为0；J项沿用F项引用关系，未制造新外部来源，claims事实正文SHA未变。 |

仍须在实际画面中保持既有“目标/规划/原理”身份：制动同终点是相同设计要求示意，不是两列车逐米实测轨迹、不是各次都恰好6500米，也不是所有天气工况承诺。当前讲稿通过只覆盖下列字节版本。

## 实际输入SHA256

| 文件 | SHA256 |
|---|---|
| 同日03_production/t10_cr450_design_finalization/script.md | 65b6a27e7c3770ad243a22012bade45ffbf3ec9912e660d10a2abf1a30bdac2f |
| 同日03_production/t10_cr450_design_finalization/script.en.md | 0679e11ccd7c4df4b456472a89a2a2c3499b191af827965b626b37bf33b2a466 |
| 本选题_internal/event_contract.json | 1952b6065bbaec3442aa5c6b06878c2679894ed578057d0565451d2b66f95b87 |
| 本选题_internal/claims.json | 755c9d18d0982763ce3a9d6dcbbec437fd5e2c688bd0eec9b30eda4f2778b556 |

本文件已冻结，旧报告及旧回执不改。输入后续改变时须重新核对应事实，不把本报告当未来修改版本的通过章。
