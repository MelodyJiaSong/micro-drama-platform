# append_case_v2 最终 claims 针对性引用复核

## 结论

- **通过；Blocker：0。**
- C1/C3/C4/C5/C6 的引文均能在所给公开一手来源找到，并支持对应 claim 的核心概念。
- C2 改标 `experiment` 正确：PATCH 缺省合并、快照生效日边界和缺失输入不可补造，均来自本例明确协议与可执行反例，不再伪装成某一外部来源的直接事实。
- 非阻断引用格式提醒：C4、C5 的 `quote` 都由同页不同段落的原文摘句直接拼接，未用省略号标示中间省略；语义没有扭曲，但若 `quote` 字段要求连续逐字原文，应加省略号或拆成多段 quotes。

## 实际范围

读取当前 `claims.json`，并只读必要的 `case_model.py` 事件/合并逻辑及 `beats.md` 案例、源信息边界和来源清单。实际打开以下来源核对原文；未调用收费服务，未修改源文件。

- [Microsoft Azure Architecture Center — Event Sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing)
- [Kimball Group — Type 1](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-1/)
- [Kimball Group — Type 2](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-2/)
- [Martin Fowler — Bitemporal History](https://martinfowler.com/articles/bitemporal-history.html)
- [PostgreSQL Tutorial — Transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html)

## 当前 claims.json SHA256

`1ffc50d86ceef7d5572c9e181abdc15b3de321393f1d33fb9442194e9f37e630`

## 逐条结果

### C1 — 通过

- **原文核对：** quote 逐字出现在 Event Sourcing 页面的 “Pattern advantages” 中。
- **支持关系：** 原文明确 append-only event storage 提供 audit trail，并可通过 replay 重建 materialized views/projections，直接支持审计、回放和独立读表。
- **claim 边界：** 同页还明确事件 immutable、事件顺序重要、完整回放有时间和计算成本。固定输入、规则、顺序和代码版本的“精确重现”条件在 `beats.md:73` 被明确限定为本例确定性投影协议；quote 本身不单独证明任意系统都能精确重现，因此当前限定是必要的且已存在。

### C2 — 通过，experiment 标法正确

- **PATCH 协议：** `case_model.py:14-18` 的 e4 只提供 `city`，e5 只提供 `dept/city`；`case_model.py:36-40` 仅在应用 PATCH 时将 payload 合并到旧状态。`beats.md:24` 明确缺省保留且不等于显式 NULL。这是本例实现的 merge contract，不是无需限定的通用 PATCH 外部事实。
- **快照与生效日：** `beats.md:70-71` 明确 e5 的生效日来自源消息，并用 02-01/02-04 两种调岗日期产生相同端点快照的反例，证明无生效日时不能断言具体日期。
- **缺失输入边界：** `beats.md:72` 明确任何读表都不能恢复未发送、漏采或快照间先改又改回的历史。
- 因此 `source: "experiment"` 与 `evidence: "case_model.py / scenes/data.json / explicit PATCH and snapshot contracts in beats.md"` 准确，且比外部 URL 更贴合证据性质。

### C3 — 通过

- **原文核对：** quote 与 Kimball Type 1 页面正文一致；网页的 `reﬂects` 排版连字在 JSON 中规范化为 `reflects`，不构成措辞改变。
- **支持关系：** 原文直接说明旧属性值被新值覆盖、属性反映最新分配、该技术破坏历史，支持当前值覆盖及该视图丢失旧属性。
- **范围：** “不增加维度行、易于实现”也在同页正文中；本案例的一员工一当前行和工时归属由实验模型验证，未要求该 quote 独自证明具体案例数据。

### C4 — 通过；有非阻断摘句格式提醒

- **原文核对：** quote 的两句话分别存在于 Kimball Type 2 页面第一段和第二段；中间省略了关于 surrogate key 的一段，当前 JSON 未标省略号。
- **支持关系：** 原文直接支持 Type 2 为更新属性新增维度行，并要求 row effective 与 row expiration 日期/时间戳，因而支持完整版本行和有效区间核心定义。
- **范围：** 日期区间工时归属、区间连接和迟到修正维护是本模型的应用及实现代价，案例结果由实验证据支撑；quote 主要证明 SCD2 定义，不应解读为它逐字给出了本例三员工结果。
- **非阻断格式问题：** 若 quote 必须连续逐字引用，应在两句之间加省略号或拆分存储。

### C5 — 通过；有非阻断摘句格式提醒

- **原文核对：** “actual history / record of the history” 一句位于 “The Two Dimensions”；双参数 `salaryAt` 一句位于其后的编程接口说明。两句都是原文，但当前 quote 将不同段落直接拼接且未标省略。
- **支持关系：** 原文明确区分实际历史与记录历史，并用 actual/valid/effective 与 record/transaction 对应两套时间；双参数查询直接支持两个时间截点。页面后续还用 record date range 与 actual date range 表格及四个起止字段示例支持独立区间和重建旧记录答案。
- **非阻断格式问题：** 与 C4 相同，若要求连续 quote，应加省略号或拆段；不影响引用所表达的事实。

### C6 — 通过

- **原文核对：** quote 逐字出现在 PostgreSQL Transactions 教程开头。
- **支持关系：** 原文明确 transaction 将多个步骤打包为 all-or-nothing 操作，并继续说明失败时所有步骤均不生效、并发事务看不到中间状态。
- **应用关系：** 将“关闭旧系统区间”和“插入修正版本”放入同一事务，正是该原子性定义的直接应用，能够避免只完成部分修正的中间状态。引文支持事务保证；具体哪些行被修改仍由本例双时态模型定义。

## 非阻断提醒汇总

1. C4：两个原文段落摘句拼接，建议显式标省略。
2. C5：两个原文位置摘句拼接，建议显式标省略。

这两项是引用格式严谨性问题，不造成来源错配、语义扭曲或 claim 事实错误，因此不计为 blocker。

## Blocker 清单

无（0 项）。
