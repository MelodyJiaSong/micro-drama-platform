---
worker_id: cr450_facts
stage: 2
role: validator
level: fact
status: complete
round: 3
verdict: pass_with_stated_limits
blockers: []
handoff_state_pending: []
script_fact_pending:
  - 中文与英文l01须区分12月5日报道日和近日定型
---

# R4采用稿与机器合同复核

模块2事实内容及此前机器状态待办均通过。当前03_handoff v4明确CR450从400公里/小时紧急制动至停车不超过6500米，比较CR400从350紧急制动至停车的相同上限；干燥、平直工况与指标示意身份均保留。没有新增正式开行日期或将400目标当已运营。R4P1公众旅程及R4P2世界位置与制动证明，仍在已授权范围。

selection现有两个正式点定义、candidate_routes、selling_points、final_selling_point_ids、current_route及confirmed状态一致指向R4；旧日期和未确认字段已清除。creative_plan revision5的handoff/final_plan/confirmation散列均绑定当前采用稿。recommended_combination残留R3是旧推荐字段，当前content_route和正式确认都明确R4，不影响本次采用版本，非阻断。

topic_dedup revision4已更新R4签名与九期逐题理由，记录重扫无新增及同题接续排除自身。本人重新机核其中55个输入文件指纹全部匹配，缺失/过期为0。前次“当前签名及逐题依据未同步”的待办关闭；本轮未独立重读全部55份旧稿，不将指纹检查冒充重新全量语义排重。

## 中英讲稿关键事实附核

实际读取script.md与script.en.md全文，仅核关键事实口径，不代替语言、口语、概念、画面或音频审查。

- l03–l05：现有最快约一小时、新线未来约50分及门到门限制区分成立；不作不同站点精确节省，不含开行日期。
- l06–l08：E5与INOUI代表运营资料、中国已运营350及CR450目标400分开，不是世界完整排名。
- l09–l11：两版均有紧急制动、至停车、6500米上限、干燥平直及CR400从350的比较，技术限定齐备。英语level明确平直中的平坡条件，可用。
- l12–l13：工程进展与未来生活期待分开，自豪感为作者立场，不当民意或已实现收益。

两版l01均将12月5日报道日写得像精确定型日；F01原文是记者12月5日获悉“近日”定型。这是讲稿附核的唯一待修项：将日期归属到消息公开/报道，保留“已完成定型”；不需要补研究或重问用户。此项未关闭前，模块2合同通过不能被当作讲稿事实项全部通过。

## 输入绑定

模块2实际输入SHA256：

| 文件（相对于选题目录） | SHA256 |
|---|---|
| 03_handoff.md | af8ee64afcb931c0e93fc6585b39f09ef53af8b437ebfea210102cfcc87551a4 |
| _internal/creative_plan.json | 71001c1d7dd768e8de383d8a7a5261a063bd9b8fde47c87ba56cc2b0060a8a25 |
| _internal/selection.json | e39b11bd24d6b5b6727ed6bfce523ed7a2026b5f36af93e5163e56d77670000b |
| _internal/topic_dedup.json | 3e853100efec4a81b49a71e8fa9764ec47c446e0e4034723f16d76b6cd8a04b5 |
| _internal/claims.json | 755c9d18d0982763ce3a9d6dcbbec437fd5e2c688bd0eec9b30eda4f2778b556 |

讲稿实际输入位于同日03_production/t10_cr450_design_finalization/：script.md SHA为e57481201be22bb0c232c213f91d88fa5cd8daa5e7891af8ecd7a84f1b832c00；script.en.md SHA为a7978b55cc546d2a5ac2d00cb1159dc27bca035fd6c71214684b3a008b7390ae。上述版本仅l01事实精度待修，其余所列关键口径通过。旧review、inputs与freeze_receipt未改；本轮未上网、未调用收费服务。本文件冻结后不改写；修后讲稿可另记追加复核。
