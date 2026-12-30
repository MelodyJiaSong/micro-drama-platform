# 课程与 YouTube 对标：怎样组合概念

> 当前为Data Engineering独立主题，无观看依赖和课次编号。现行顺序为append-only事件表→SCD1→SCD2→双时态，用五列员工数据、迟到PATCH和工时事实说明来源、读表及下游用途。以下保留早期课程分组研究；其中分季、固定总集数和观看前置已停用，现行内容以[主题列表](课程表.md)为准。

核对日期：2026-11-28；执行：当前 Codex 主会话直接研究（parent-direct）。目标是优化本系列的概念分组、先修顺序与单集负担，不评价课程商业价值。

## 证据范围

已检查公开课程目录、项目材料、官方视频文字稿，以及搜索索引可读的 YouTube 发布说明与章节。Confluent 的 Kafka Connect / Flink 入门页提供可读文字稿；YouTube watch 页多次读取失败，**未完整观看或取得这五个视频的完整字幕**。下文只把已读取的标题、说明和章节当作分组证据；不据此声称其动画、讲解效果或所有技术定义已经核验。技术结论另由 [research.md](research.md) 中的一手文档支持。

## 六组课程如何分组

| 对标对象与直接来源 | 公开材料中的组织方式 | 适合借鉴的部分 | 对本系列的取舍 |
|---|---|---|---|
| [DeepLearning.AI Data Engineering / Joe Reis](https://www.deeplearning.ai/specializations/data-engineering) | 按数据工程生命周期串起生成、接入、存储、转换和服务，并从需求进入设计；公开介绍为四门课程 | 先知道服务谁、回答什么，再选实现 | 采用问题和生命周期主轴；云环境搭建不占本系列开篇。该页全文读取 403，依据公开索引中的课程官方介绍 |
| [DataTalksClub Data Engineering Zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp) | 仓库按基础设施、编排、数仓、分析工程、数据平台、批处理、流处理及项目组织；不同年度目录有变化 | 分模块、有代码、有最终贯通项目 | 保留末尾端到端案例；压缩与本题无关的 Docker / Terraform / 云平台教学。课程精确年度结构以其仓库为准 |
| [Confluent Kafka Connect 101](https://developer.confluent.io/courses/kafka-connect/intro/) | 从 source / sink 与集成用途进入运行方式、配置、转换、练习与运维 | 把「拿出变化」和「写入目标」画成不同职责 | CDC 成一季；事件、快照、事务、删除、结构演进分别处理。部署命令后置 |
| [Confluent Apache Flink 101](https://developer.confluent.io/courses/apache-flink/intro/) | 官方文字稿明确以 streaming、state、time、state snapshots / recovery 四个核心概念展开，穿插练习 | 状态、时间、恢复彼此有关但不混成一个词 | 去重、Watermark、Exactly-once、Replay 同属可靠处理；每集用故障反例检验 |
| [Confluent Designing Event-Driven Microservices](https://developer.confluent.io/courses/microservices/overview/) | 通过一个银行系统案例串联异步事件、发布订阅、Outbox、CQRS、Event Sourcing 等模式 | 一个案例持续加需求，模式从问题自然出现 | Outbox 和事件架构作进阶；不让微服务架构压过 CDC / SCD 的主线 |
| [DataInterview：Slowly changing dimensions — types 1, 2 and 6](https://www.datainterview.com/courses/google-data-engineer/slowly-changing-dimensions) | 公开课程说明把同一批源变更用于多种 SCD，继而手算 type 2、重跑安全的写入、事实时点关联 | 通过相同输入比较方案，且讲读取和写入 | SCD1 / SCD2 为重点；历史关联、迟到与重跑各有演示。未进入付费练习，依据公开索引的课程说明 |

另外用 [Kimball 官方技术目录](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/) 校正 SCD 类型定义。这是技术参考资料，不把它计作已上过的一门课程。

## 五个 YouTube 视频／演讲如何分组

| 视频与发布方 | 本次实际取得的分组证据 | 对我们的作用与限制 |
|---|---|---|
| [Understanding Slowly Changing Dimensions — David Data](https://www.youtube.com/watch?v=MBJO9fXCPXw) | 发布章节：0:00 introduction；1:43 type 0；2:30 type 1；3:17 type 2；5:20 type 3；5:52 type 4；7:10 type 6 | 说明「按类型快速扫一遍」适合总览；本系列把写入、关联、迟到另拆成集。仅核对公开章节，不采用其未读取的具体定义 |
| [Debezium Snapshots Revisited! — Confluent](https://www.youtube.com/watch?v=Lp0Rg8_nxUs) | 发布说明从初始快照提出单表重快照、暂停恢复、与日志并行三类问题，进而介绍增量快照；[同发布方 Vimeo 说明](https://vimeo.com/872432856)可交叉核对 | 快照与流衔接值得独立一集；并行快照等深层细节只在资料里提示，不塞进 3–5 分钟入门片 |
| [Bitemporal Databases: What They Are and Why They Matter — Developer Voices / James Henderson](https://www.youtube.com/watch?v=3sRKQg9-In8) | 发布说明先谈何时需要两种时间、为什么选择此类数据库，再谈 XTDB 的设计与构建 | 双时态先解释动机，再引入模型。说明未给细章节，本研究不推断具体分钟顺序 |
| [Event Streaming Architectures and Temporal Databases — Strange Loop / Jon Pither 与 Jeremy Taylor](https://www.youtube.com/watch?v=ykbYNBE-V3k) | [XTDB 作者自己的活动回顾](https://xtdb.com/blog/dev-diary-oct-19)直接链接并确认演讲主题；发布时使用旧名 Crux | 把事件流和时态库视为可组合的系统职责；只作架构主题证据，不从活动回顾推断演讲内部章节 |
| [Design and Implementation of a Bitemporal Database — Håkan Råberg / ClojuTRE](https://www.youtube.com/watch?v=YjAVsvYGbuU) | 同一份 [XTDB 作者活动回顾](https://xtdb.com/blog/dev-diary-oct-19)确认标题、演讲者和原始链接，官方[参考目录](https://v1-docs.xtdb.com/resources/bibliography/)也收录 | 双时态的数据库内部实现是独立深水区；本系列教会语义和查询即可，存储引擎不列为必修 |

## 三种编排方式的比较

以下是本系列作者基于上述证据的设计判断，不是课程学习效果实验，也不声称存在脱离受众的唯一最优解。

| 候选结构 | 优点 | 对本次目标的代价 | 结论 |
|---|---|---|---|
| 按工具排：Postgres → Debezium → Kafka → dbt → Flink | 能快速找到操作教程 | 同一个时间概念反复出现；工具的 history / snapshot 叫法容易混淆 | 用于最后的实现组，不作主线 |
| 按术语排：CDC → SCD0 → SCD1 → … → SCD7 → Bitemporal | 目录完整、检索方便 | 容易把编号误读成升级路线；早早投入少见混合方案，推迟核心问题 | 保留术语可检索，按需求合并进阶类型 |
| 按问题排，辅以术语与案例 | 每组有明确目的；能从错误结果反推需要的新机制 | 需要设计统一数据与前置关系 | 采用；再以主线／进阶控制总负担 |

## 组合决定与落点

| 设计决定 | 依据 | 在本系列的落实 |
|---|---|---|
| 从一张历史报表的变化开始 | 生命周期课程重视下游需求；SCD 练习使用同一输入比较结果 | t01 先展示三种答案，贯穿客户与订单 |
| CDC 单独成组，SCD 单独成组 | Connect 的集成边界与 Kimball 的属性历史策略不同 | 第 2 季捕获，第 3 季存储与查询；不教「CDC 就是 SCD2」 |
| SCD1 / SCD2 优先，混合类型放进阶 | 核心需求是当前值与当时值；混合型增加分析灵活性也增加复杂度 | t13–17 主线；t18–20 分别讲有限口径、mini-dimension、历史与当前并存 |
| 双时态单独七集，逐层增加维度 | 专题的动机导向，加上 [Fowler 的追溯纠正案例](https://martinfowler.com/articles/bitemporal-history.html) | t21–27 从时间含义走到可复现查询和 Point-in-Time 数据 |
| 稳定性在模型之后，故障在工具之前 | Flink 对状态、时间、恢复的明确分组 | 第 5 季让迟到、重复、失败可见，再讲工具能力 |
| 使用比较实验和末尾贯通案例 | DataInterview 的共同输入与 Zoomcamp 的项目收束 | 各集一个反例，t40 比较满足同一需求的最小方案 |

最终 **40 集 = 30 主线 + 10 进阶**。季数由六个学习问题产生；每季集数分别是 5、7、8、7、7、6，不为凑齐集数平均切分。各集主题、前置和演示只在[课程表](课程表.md)维护。

## 仍需验证

讲稿阶段检查 SCD4/5、SCD6/7 的组合是否能在 3–5 分钟内听懂，过载就拆分并更新课程表；首批四集做真人前后测与讲回来，确认术语迁移能力。尚未获取的视频完整字幕和逐帧讲解效果不列为已完成研究；后续若借鉴其具体画面或讲述节奏，应先补看相应片段并另留证据。
