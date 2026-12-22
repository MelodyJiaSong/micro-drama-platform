---
worker_id: case_expert
stage: 3
role: validator
level: data-engineering
work_unit_id: event176-case
status: complete
blockers: []
confidence: high
---

# 一次调岗案例：独立数据工程核查

结论：当前拍点的四概念连接成立，没有必须修正的技术错误。一次 02-01 生效、02-05 才被本表记录的调岗，已足够区分当前状态、业务历史、变更事件与历史认知。无需增加第二次调岗、更正事件实例或其他业务字段。

## 冻结输入与范围

- 唯一内容输入：`edu_videos/data_history/t01_scd_quant/beats.md`。
- SHA256：`2460cdad0b0243e0a0a88df2c6aeeca2011e91d34939cd0302fd6040b3360614`。
- 审查日期：2026-11-28；独立 Codex 上下文。未读旧稿、他人审稿或其他创作材料；共用规则仅用于执行约束。
- 员工、事件与日期按输入的自建模拟处理，不冒充来源中的真实案例。未调用收费服务，未委派，未改拍点或稿件。

## 一手来源与核对

1. [Kimball：Slowly Changing Dimensions](https://www.kimballgroup.com/2008/08/slowly-changing-dimensions/)，“Type 1: Overwrite”：覆盖的是所选属性的历史。输入限定“单看该行无旧值”，没有把 Type 1 说成整个系统没有任何日志或备份，准确。
2. [Kimball：Type 2: Add New Row](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-2/)：新属性值形成新行、使用新代理键，并带有效和失效时间。输入的稳定员工编号不变、版本编号不同及 Type 2 不限两版均成立。来源本身不要求所有 Type 2 必须以业务生效时间而非装载时间组织；输入已明确限定“本例普通 SCD2 按业务生效时间组织”，没有泛化。
3. [Martin Fowler：Bitemporal History](https://martinfowler.com/articles/bitemporal-history.html)，“The Two Dimensions”“Perspectives for Record Time”“Storing and Processing Bitemporal Histories”：区分 actual/valid/effective 与 record 时间；不同记录方可以有各自的获知时间；可用双区间结构或带两类时间的事件支撑。输入反复限定“本表”，正确保留了记录视角。
4. [Microsoft：Event Sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing)，“Solution”“Problems and considerations”：事件存储成为权威数据源，实体事件流有顺序，可回放重建状态；投影、补偿、幂等与顺序均需规则。输入只是把 e1/e2 定义为变更消息，并明确“追加表本身不等于完整 Event Sourcing 架构”，边界正确。
5. [PostgreSQL：Transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html)，3.4：事务把多步骤绑定为全部成功或全部不发生的操作。输入要求关闭旧版与新增版本同一事务，符合其所声称的“避免只成功一半”；没有夸大为单靠事务就解决全部并发约束。

以上网页均于本次审查实际打开核读。半开端点是输入自行规定的表示法；Fowler 的按日示例使用另一种端点展示，不影响本例在统一半开规则下成立。

## 关键判断

- **单轴 SCD2 不保留旧认知：成立。** 02-05 将旧销售有效终点从无穷改成 02-01，并加入研发版本后，只留下最新掌握的业务历史。单看该表，无法区分“02-03 已知调岗”和“02-05 才获知调岗”这两种到达过程；两者可产生同一份当前有效历史。不能据此推断所有 SCD2 实现均无审计能力，输入没有这样说。
- **三行双时态：成立。** 第一行保留五日前所持有的整段销售认知；第二、三行表达五日起所持有的业务历史。固定系统截点后，有效轴不重叠；固定业务日后，系统轴在 02-05 切换。业务日 02-03、系统截点 02-03 返回销售；系统截点改成 02-06 返回研发。
- **事件与状态版本：区分成立。** e2 表示收到的一次部门变更，带生效和记录时间；SCD2 行表示某一有效区间的状态。完整事件可以形成不同状态投影，但有事件表并不能单独证明已采用 Event Sourcing。
- **物理 append-only 边界：成立。** 输入明确先更新旧认知行的 system_end，再插入两行，因此这个区间状态表不是物理只追加表。Fowler 所说 record history 的追加性是保留既往认知的语义；不能用来否认这里实际发生的 system_end 更新。输入已排除该混淆。

## 本地实测区间查询

实际使用 Python 标准库 SQLite 3.45.1 内存数据库执行；未使用 PostgreSQL 服务器，不把此结果声称为 PostgreSQL 集成测试。无穷终点用 `NULL`，ISO 日期字符串按同一年内日期比较。装入的三行正是输入三行：

| id | 部门 | valid 区间 | system 区间 |
|---|---|---|---|
| 1 | Sales | [2026-01-01, ∞) | [2026-01-01, 2026-02-05) |
| 2 | Sales | [2026-01-01, 2026-02-01) | [2026-02-05, ∞) |
| 3 | Engineering | [2026-02-01, ∞) | [2026-02-05, ∞) |

```sql
SELECT id, department FROM history
WHERE employee = :employee
  AND valid_start <= :v
  AND (valid_end IS NULL OR :v < valid_end)
  AND system_start <= :s
  AND (system_end IS NULL OR :s < system_end)
ORDER BY id;
```

每项断言均核对完整结果列表，保证不是从多行中任选一个答案。

| 业务日 v | 系统截点 s | 实测唯一结果 | 断言 |
|---|---|---|---|
| 02-03 | 02-03 | id 1 / Sales | 通过 |
| 02-03 | 02-06 | id 3 / Engineering | 通过 |
| 02-03 | 02-05 | id 3 / Engineering | 通过：系统边界 |
| 02-01 | 02-06 | id 3 / Engineering | 通过：业务边界 |
| 01-20 | 02-03 | id 1 / Sales | 通过 |
| 01-20 | 02-06 | id 2 / Sales | 通过 |
| 02-01 | 02-03 | id 1 / Sales | 通过：获知前的边界认知 |

另对 e1/e2 运行下列本例投影，共 2 项断言：`v=02-03,s=02-03` 返回 e1/Sales，`v=02-03,s=02-06` 返回 e2/Engineering，均通过。总计 9 项断言通过。

```sql
SELECT event_id, department FROM events
WHERE employee = :employee
  AND effective <= :v AND recorded <= :s
ORDER BY effective DESC, recorded DESC, event_id DESC
LIMIT 1;
```

这条简化查询只验证本例两个不同生效日的“设为部门”事件；不是通用于任意更正、同日冲突或多字段事件的重放算法。拍点已经要求明确回放与更正规则，无需把这些额外场景加入本片。

## 必须修正与建议

- 必须修正：无；blockers 为 0。
- 建议：无需为技术准确性增补情节。后续措辞和屏幕应保留输入已有的“本例按业务生效时间组织”“本表记录”“区间状态表更新系统终点”三个限定，避免删减后产生过度概括。这是保持当前正确边界的提醒，不是新增验收条件。

本人已核读以上来源，并亲自执行、检查本地断言结果；结论仅对应所列输入 SHA。
