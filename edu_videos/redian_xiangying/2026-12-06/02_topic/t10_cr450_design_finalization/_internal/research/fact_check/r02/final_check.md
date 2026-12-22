---
worker_id: cr450_facts
stage: 2
role: validator
level: fact
status: complete
round: 2
claims_revision: 4
verdict: pass_with_stated_limits
blockers: []
---

# r02采用稿短复核

结论：R2-01阻断已清零；采用稿在保留以下限定的前提下事实通过。此为原独立事实核查员对修后实际稿的复核，不覆盖吸引力、媒体执行或用户定案。

| 初审项 | 复核结果 |
|---|---|
| R2-01预留400缺原件 | 已从claims F12 limits与handoff实际说法删除，仅留有来源的350设计及车辆400目标，关闭。F12按线路资料与公开预期pass。无需补取S20或继续扩研。 |
| R2-02车辆与线路混淆 | 点1正文及8—23秒段明确先讲CR450成渝匹配计划，再讲线路建设预期；2027不挂CR450首发，关闭。列车设计目标验证与后续车地匹配亦已分开。 |
| R2-03产品身份 | 正文与38—53秒画面明确E5为车型、TGV INOUI为服务品牌，关闭。末段泛称“代表性车型对照”不改变已明确的图表实体身份。 |
| 标题未核人数 | 已改“会怎样影响出行”，不再承诺受益人数，关闭。 |

保留的有效边界：F11是线路预计2027、部分官方答复预计年底的计划；F12约292为正线长度、约50分为未来站间预期，不能当门到门或全归CR450提速；F13是媒体所述现有约一小时参照，未核实时12306，不作62→50同站精确节省；F14–F16只作代表性运营/行业背景，320、已运营350与未来目标400分组，不是全球穷尽排名或全天均速。F08成渝匹配计划不等于首发；F10只限本包已取资料未披露具体商业开行信息。J03/J04仍为合理期待与作者立场，qualify，不冒充已实现收益或全民民意。没有新增事实失败项。

本轮只重读修后claims revision4与03_handoff全文，逐项核必要修改；没有追加上网、没有收费调用。对照初审inputs.json逐件重新计算，只有claims与handoff变化，研究底稿、来源台账及全部列明源快照均保持原SHA。因此沿用r02已实际核过的证据，不沿用旧路线章。

## 当前实际输入SHA256

路径相对于选题目录：

| 输入 | SHA256 |
|---|---|
| 03_handoff.md | 3578944cdcc901c9e62f4aac2dc9c207806f45c84561bc56957103f34878b955 |
| _internal/claims.json（revision4） | 755c9d18d0982763ce3a9d6dcbbec437fd5e2c688bd0eec9b30eda4f2778b556 |
| _internal/research/dossier.md | 1e2f4b48a5b8547b713c8ade47b726e939a6970520ee336ea08bb553489729d4 |
| _internal/research/sources.json | aba914eba80526bd16bd11235a3e7ddefedb80162f91c48ca503c140a096375d |
| _internal/research/fact_check/r02/review.md | bec47dc4c0d38666a8277250cfd75eeedc8f14891eedc6fac431900f022eaab4 |
| _internal/research/fact_check/r02/inputs.json（逐件源快照清单） | 82b677e5e811d93e39d0758fbd63220e10635ee2fa199e5521b5627e0b68c2f5 |

本文件冻结后不再改写；初审报告、inputs.json及freeze_receipt.json原样保留。输入变更后本复核需重新核对；当前结论不等于已生成成片或已确认详细方案。
