# 数据变化与历史建模：概念研究

> 当前为Data Engineering独立主题，无观看依赖和课次编号。从append-only事件表开始，再讲SCD1、SCD2和双时态，各自说明用途与代价。现行案例包含员工号、姓名、部门、城市、状态五列，区分完整快照、局部PATCH与CDC；02-01生效的调岗02-05才记录，工时事实用于比较不同下游。以下保留早期研究，旧行业案例、分季与固定总集数已停用，现行入口以[主题列表](课程表.md)为准。

核对日期：2026-11-28；当前 Codex 会话直接检索与综合。以下为围绕 CDC、SCD 和双时态的有边界概念集合，不宣称穷尽整个数据工程学科；播放分组见[课程表](课程表.md)，课程与视频对标见[benchmark.md](benchmark.md)。

## 先画清关系

```text
业务变化 → 源数据库 → CDC 事件 → 清洗／排序／去重 → 目标模型 → 查询
                                                 ├─ SCD1：当前值
                                                 ├─ SCD2：一条时间轴的版本
                                                 └─ 双时态：生效历史＋记录历史
```

CDC 负责观察和传送源变化，SCD 是维度属性历史的处理策略，双时态给数据两条独立时间轴。它们能组合，不能互相替代。源库提交时间通常不能自动代表业务生效时间；日志也未必包含业务意图或接入前的全部历史。以上综合依据 [Debezium](https://debezium.io/documentation/reference/stable/connectors/postgresql.html)、[Kimball](https://www.kimballgroup.com/2013/02/design-tip-152-slowly-changing-dimension-types-0-4-5-6-7/) 与 [XTDB](https://docs.xtdb.com/intro/what-is-xtdb.html)。

## 概念集合与教学归属

表中的短定义用于规划；单集制作仍需将可检验事实登记到该期事实台账。

### 基础对象

| 概念 | 在本专题中的含义／边界 | 归属 |
|---|---|---|
| OLTP / OLAP | 事务操作与分析查询的不同用途；作为背景，不展开全套数据库架构 | t02 |
| Grain（粒度） | 一行所代表的业务对象或测量单位，决定哪些记录能相加、怎样关联 | t02 |
| Fact / Dimension / Star Schema | 测量与描述上下文，以及它们的关联；历史策略常施加到维度属性 | t02 |
| Business / Natural Key | 业务身份标识；跨源、多租户时还需定义唯一范围 | t03 |
| Durable Key / Surrogate Key | 持久身份与仓库代理键；SCD2 的版本行需要能区分的键 | t03、t20 |
| State / Event / Snapshot | 当前状态、发生的变化与时点观察；两次观察不能证明中间没变化 | t04 |
| Batch / Incremental / Streaming | 处理方式与捕获范围；增量不必是实时，流式也不自动保证历史完整 | t04、t06 |
| Event / Effective / Commit / Ingestion / Processing Time | 事件或业务生效、源提交、进入管道、处理时刻需按契约分别定义；并非始终同一时间 | t05、t21、t28 |

基础建模出处：[Kimball 技术目录](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/)；状态与处理时间出处：[Flink 时间概念](https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/)。

### 捕获与传输

| 概念 | 含义／关键边界 | 归属 |
|---|---|---|
| CDC（Change Data Capture） | 捕获源中增删改以供下游使用；是否包含全部变化取决于捕获方法、配置与保留范围 | t06 |
| Full Extract / Timestamp Polling | 全量读取或按时间列增量读取；轮询可能看不到中间更新与已消失的硬删除 | t06 |
| Trigger-based / Log-based CDC | 用触发器记录，或读取事务日志；需比较源库负载、权限与信息完整性 | t06 |
| WAL / Binlog / LSN / Offset | 源日志、源位置及消费进度的不同概念；不是跨所有数据库的统一时间戳 | t07、t09 |
| Before / After / Operation / Metadata | 旧值、新值、操作及源信息；旧值是否完整依赖 replica identity 等源配置 | t07 |
| Initial / Incremental Snapshot | 首次存量引导与分块补快照；快照 READ 不等于业务新插入 | t08 |
| Snapshot–Stream Handoff | 存量与日志衔接须处理并发变化和重复；初始快照不能还原接入前已丢失的历史 | t08 |
| Transaction Boundary / Partition Ordering | 源事务内的关系与跨流输出不同；不能无条件承诺跨分区总序 | t09 |
| Hard / Soft Delete / Tombstone | 物理删行、业务删除标记、日志键清理信号；三者不能只用 null 代替解释 | t10 |
| Schema Evolution / Compatibility / Data Contract | 字段与类型变化、读写兼容及生产消费双方约定 | t11、t39 |
| Transactional Outbox | 业务行与待发事件同一事务落库，再投递；消费者仍需处理重复 | t12 |

主要出处：[Debezium PostgreSQL 连接器](https://debezium.io/documentation/reference/stable/connectors/postgresql.html)、[架构](https://debezium.io/documentation/reference/stable/architecture.html)、[Outbox Event Router](https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html)。这些是具体实现的能力说明，不能把一个连接器行为推广到所有 CDC 系统。

### 历史存储与维度

| 概念 | 采用的定义／边界 | 归属 |
|---|---|---|
| SCD0 | 属性保留原始值 | t13 |
| SCD1 | 用新值覆盖所选属性，不保留该属性旧值；同表不同属性可选不同策略 | t13 |
| SCD2 | 为跟踪属性的变化增加版本行，通常带起止时间、版本键与当前标识 | t14 |
| Tracked Attributes / Change Detection / Hash Diff | 明确哪些字段构成新版本；哈希是检测手段，需处理 null、规范化和碰撞风险 | t15 |
| Atomic Close-and-Insert / MERGE / Upsert | 关旧开新需满足事务与幂等约束；一条通用 MERGE 语句本身不是正确性的证明 | t15、t36 |
| Half-open Interval / As-of Join | 用 from ≤ t < to 关联时点；避免共享端点双命中 | t16 |
| Late-arriving Dimension / Fact / Inferred Member | 维度或事实晚到；可先有占位身份，之后补信息，但必须声明重关联与重算策略 | t17 |
| Correction / Restatement | 纠错和重述需要决定哪些旧报表应改变；与真实业务变化分开解释 | t17、t23 |
| SCD3 | 增列保存有限的替代值或旧口径；不等于无限次数的行版本 | t18 |
| SCD4 / Mini-dimension | 采用 Kimball 2013 定义：把部分属性组合拆成小维度；不是把普通历史表统一称为 type 4 | t19 |
| SCD5 | mini-dimension 加主维度上的当前画像引用，当前引用按 type 1 更新 | t19 |
| SCD6 | type 2 版本行带当前值属性；更新当前值时对同一持久身份的相关历史行同步覆盖这些属性 | t20 |
| SCD7 | 事实保留版本键和持久身份键，分别支持当时与当前两种视图 | t20 |
| As-was / As-is Reporting | 按事件当时属性或当前属性汇总旧事实，是报表口径选择 | t16、t20 |
| Transaction / Periodic / Accumulating Snapshot Fact | 事实表自身也有事件、周期状态与过程推进等形态；不是所有历史问题都应用 SCD 维度解决 | t02、t40 |

类型口径统一按 [Kimball 2013 原文](https://www.kimballgroup.com/2013/02/design-tip-152-slowly-changing-dimension-types-0-4-5-6-7/)及[官方建模目录](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/)。不同资料对 type 4、6 等叫法不完全一致，讲稿首次出现必须声明来源，不用编号代替机制。

### 时间建模

| 概念 | 定义／边界 | 归属 |
|---|---|---|
| Valid / Effective / Application Time | 记录在业务世界被认为生效的范围；允许追溯或预定未来 | t21 |
| System / Transaction / Record Time | 数据库或明确指定的记录系统保有某项判断的时间范围；必须说明是哪一个系统 | t21 |
| System-versioned Table | 数据库维护记录版本；若无业务生效维度，不能因此称为完整双时态 | t22 |
| Unitemporal / Bitemporal | 一条或两条时间轴；双时态可同时回答生效历史与某时系统的认知历史 | t23、t24 |
| Bitemporal SCD2 | 本系列指采用版本行、同时记录 valid 与 recorded 两组区间的历史维度设计；不是 Kimball 0–7 中的新编号 | t24 |
| Retroactive / Prospective Change | 追溯修正或预先生效的业务变化；记录时间不必等于生效时间 | t25 |
| Interval Split / Coalescing | 修正只影响部分生效范围时切分；相邻等值记录能否合并需保留相关审计语义 | t25 |
| Dual As-of Query | 同时限定业务时点和记录时点；两个参数少一个，问题就变了 | t26 |
| Point-in-Time / Availability Time / Leakage | 训练或回测只用当时可用的信息；业务时点正确仍可能用了后来获知的修正 | t27 |

出处：[Fowler：Bitemporal History](https://martinfowler.com/articles/bitemporal-history.html)、[XTDB 概念](https://docs.xtdb.com/intro/what-is-xtdb.html)、[SQL Server Temporal Tables](https://learn.microsoft.com/sql/relational-databases/tables/temporal-tables?view=sql-server-ver17)、[Feast Point-in-time joins](https://docs.feast.dev/getting-started/concepts/point-in-time-joins)。Feast 文档支持时点关联的目标，但不据此宣称默认配置就解决所有晚到修正的可用时间问题；后者是本系列根据双时态语义增加的检查要求。

IBM 官方检索结果也确认双时态结合 business time 与 system time（[建表](https://www.ibm.com/docs/en/db2/12.1.0?topic=bt-creating)、[查询](https://www.ibm.com/docs/en/ias?topic=bt-querying)）；其全文读取返回 403，作为补充，不据摘要逐字编写数据库方言。

### 可靠处理、工具与治理

| 概念 | 关键问题／边界 | 归属 |
|---|---|---|
| Event Time / Watermark / Allowed Lateness | 事件时间进度及迟到处理策略；Watermark 不是现实里再无旧事件的保证 | t28 |
| Temporal Join / Lookup Join / Versioned Table | 按事件相应版本关联，或查当前可见值；时间语义必须明确 | t29 |
| Deduplication / Per-key Order | 去重身份与单实体版本顺序不同；只按载荷相同去重可能误删真实变化 | t30 |
| At-most-once / At-least-once / Exactly-once | 投递与处理保证须注明边界；消息幂等不自动覆盖外部副作用 | t31 |
| Idempotency / Checkpoint / Sink Commit | 重跑效果稳定；计算状态、位置与外部写入需协调 | t31 |
| Replay / Backfill / Rebuild | 重放已知事件、补录历史范围、重建目标模型；不能把今天才知道的事实记成过去已知道 | t32 |
| Retention / Compaction / TTL / Recovery Horizon | 日志与状态可用期限、按键清理和恢复所需范围；最新值不能重建全部中间历史 | t33 |
| Event Sourcing / CQRS / Projection | 以业务事件为权威记录、读写职责分离和派生读模型；与物理行 CDC 是不同设计选择 | t34 |
| dbt Snapshot / Timestamp Strategy / Check Strategy | 观察可变源表形成 type 2 记录；两次运行间的中间状态可能不可见 | t35 |
| Lakehouse CDF / MERGE | 目标表的变更输出与合并写入；不自动等价于源库全历史 | t36 |
| Time Travel / MVCC / Backup | 存储版本查询、并发可见性、灾难恢复分别有用途，均不自动定义业务生效历史 | t37 |
| Temporal Invariant / Reconciliation / Freshness | 时点唯一、区间合法、源目标对账及延迟监测，区别语义正确与运行正常 | t38 |
| Lineage / Ownership / Retention Policy / Deletion Policy | 字段来源、时间定义负责人、保留与删除传播约定；本期只讲工程契约，不提供法律结论 | t39 |
| Model Selection / Minimal Sufficient History | 以要回答的查询、迟到、审计和成本要求决定模型，复杂度有明确收益才增加 | t40 |

出处：[Flink 时间与迟到](https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/)、[Flink Joins](https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/sql/reference/queries/joins/)、[Kafka Exactly-Once FAQ](https://cwiki.apache.org/confluence/spaces/KAFKA/pages/33293069/FAQ)、[Fowler Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html)、[dbt snapshots](https://docs.getdbt.com/docs/build/snapshots)、[Delta CDF](https://docs.delta.io/delta-change-data-feed/)、[Delta MERGE](https://docs.delta.io/delta-update/)、[Snowflake Time Travel](https://docs.snowflake.com/en/user-guide/data-time-travel)、[PostgreSQL MVCC](https://www.postgresql.org/docs/current/mvcc-intro.html)。t38 的检验组合与 t39 的教学契约是本系列的工程综合建议，不冒充某厂商统一规范。

## 双时态的最小可验算例

以下为本系列自建教学数据，非外部案例改写。为便于阅读用日期粒度，实际系统需声明时区与精度；∞ 为示意，不是可直接运行的 SQL 日期。

客户 C001：一月一日记为上海；二月十日收到「二月一日起北京」；三月五日纠正为「一月二十五日起北京」。两条轴均使用左闭右开区间：

| 城市 | valid_from | valid_to | recorded_from | recorded_to |
|---|---|---|---|---|
| 上海 | 2026-01-01 | ∞ | 2026-01-01 | 2026-02-10 |
| 上海 | 2026-01-01 | 2026-02-01 | 2026-02-10 | 2026-03-05 |
| 北京 | 2026-02-01 | ∞ | 2026-02-10 | 2026-03-05 |
| 上海 | 2026-01-01 | 2026-01-25 | 2026-03-05 | ∞ |
| 北京 | 2026-01-25 | ∞ | 2026-03-05 | ∞ |

- 问「截至二月二十日所知道的一月二十八日城市」：上海。
- 问「截至三月六日所知道的一月二十八日城市」：北京。
- 问「截至二月二十日所知道的二月三日城市」：北京。

示意查询，参数绑定与日期类型按具体数据库实现：

```sql
SELECT city
FROM customer_history
WHERE customer_id = :customer_id
  AND valid_from <= :business_as_of
  AND :business_as_of < valid_to
  AND recorded_from <= :known_as_of
  AND :known_as_of < recorded_to;
```

单时态 SCD2 若只保留「现在认可的生效历史」，修正后通常只剩最后两行表达的业务区间；没有额外记录历史时，不能直接还原二月二十日曾经认可的另一套区间。双时态也不会自动计算依赖报表的补偿、退款或下游重述，这些仍需业务规则。

## 写讲稿时必须保留的限定

1. SCD2 的时间轴要声明是生效时间还是观察／记录时间；仅有两列起止时间并不能证明业务历史正确。
2. 「current」要说明指最新认知、开放区间还是此刻业务生效。预定未来生效时，这些不一定是同一行。
3. 双时态中同一实体可有多行 recorded_to=∞，代表当前认知下的多个生效区间；不能错误限制为全实体只有一行。
4. 双时态不重叠要按同一实体的两轴矩形判断；跨不同记录时期的 valid 区间重叠可以完全合法。
5. 是否要求业务历史无空隙，取决于实体存在区间及业务规则；删除、未知值、未生效状态不能都硬补成连续。
6. Exactly-once、重放与保留期都要写清边界，不承诺「开了一个选项就永不丢、永不重」。
7. 双时态中的记录系统要明确。源库、消息系统和仓库可以在不同时间获得同一信息，不能任意替换彼此的 recorded 时间。
8. 不把「后来纠正的事实」叫绝对真相；用「截至某时所认可的事实」。

## 范围边界与制作接续

Data Vault、锚点建模、完整 SQL 标准沿革、分布式数据库内部实现及各云平台安装是邻接领域，本轮只记录边界，不列为已深入研究或必拍集数。若目标扩展成完整数据工程课，再另做课程设计。

本轮未调用收费媒体服务、未生成媒体。实现章节尚未搭建 Kafka / Flink / dbt 实验环境；算例和导航可做本地确定性校验，视频讲稿仍需独立审稿，理解效果仍需真人测验。
