---
worker_id: recycling
stage: 3
role: researcher
angle: liver_recycling_statins
status: complete
blockers: []
confidence: high
---

# 肝脏回收：识别、分选、HDL 与他汀

核查日：2026-11-15。研究交接稿，未替代独立事实核查。执行范围仅本文件与对应审计目录；未调用收费服务，未改分镜、讲稿或 claims.json。已读系列 README、research/dossier.md、期根目录 claims.json（任务写成 research/claims.json，该路径不存在）。现有 C05 的主链条成立，但画面必须补清「受体与颗粒分开走」。

## 主张—证据—动作

下表的来源编号对应文末 URL、证据类型与实际阅读范围。置信度为本次研究判断；画面方案是作者建议，不是论文实拍。

| 编号 | 可使用的主张 | 证据与确定性 | 可画动作与限定 |
|---|---|---|---|
| R01 | LDLR 识别颗粒表面的 apoB100 或 apoE，因此也参与残粒回收。 | [S1](https://www.ncbi.nlm.nih.gov/sites/books/NBK305896/)，教材机制；高。 | 对接点落在表面蛋白；不可画扫描器先检测胆固醇多少、判定好坏再放行。apoB48 不能被当作 apoB100 的同款识别点。 |
| R02 | LDL–LDLR 复合物经包被凹陷内吞；酸性内体促进 LDL 解离，受体可回到膜上再次使用，颗粒继续送入溶酶体。 | [S2](https://pmc.ncbi.nlm.nih.gov/articles/PMC2526098/)，原始实验论文的机制导言；[S3](https://www.ncbi.nlm.nih.gov/sites/books/NBK395573/)交叉支持；高。 | 同一次跟拍在内体处分岔：受体留在囊泡膜上回膜，颗粒走另一支。不能把 LDLR 当一条贯穿膜的输送管，也不能让受体每吞一次便消失。 |
| R03 | 溶酶体处理 LDL 并释放胆固醇；回收到肝细胞不等于已经排出身体。胆固醇可经胆汁排出，或先转为胆汁酸。 | [S1](https://www.ncbi.nlm.nih.gov/sites/books/NBK305896/)，LDLR 与逆向转运小节；高，具体去向比例未核。 | 颗粒解体，载荷进入细胞内处理区，再画有选择的胆汁去向。不得画所有回收胆固醇当场销毁、直接由肝细胞喷回血液，或全部直通粪便。NPC1/2、再酯化储存和再装入 VLDL 的逐分子动画需另补针对性来源，本轮不凭记忆画死。 |
| R04 | 肝残粒清除是多入口网络：LDLR、LRP1 与 HSPG（尤其 syndecan-1）参与，不能说肝只认 LDL。 | [S4](https://pubmed.ncbi.nlm.nih.gov/23846497/)，小鼠组合基因缺失研究摘要；[S5](https://www.jci.org/articles/view/38251)，小鼠基因实验与离体肝细胞；高于「存在这些路线」，中等于人体各路线权重。 | apoE 丰富残粒可在不同入口结合；避免画 LDLR→LRP1→HSPG 三关必经的传送带。S4 显示贡献随饮食及缺失背景变化，不能把小鼠权重标成人体百分比。 |
| R05 | HSPG 不只是把残粒递给 LDLR 的被动挂钩；实验支持独立清除，蛋白聚糖链与颗粒上的蛋白/脂肪酶可发生多点作用。 | [S4](https://pubmed.ncbi.nlm.nih.gov/23846497/)、[S5](https://www.jci.org/articles/view/38251)；高于小鼠机制；人体定量未定。 | 后续片可画膜外糖链暂留、聚集和内吞的简图；不把 apoE 画成唯一万能钥匙，不把肝脏清除与动脉壁滞留的后果混为一谈。 |
| R06 | HDL 形成涉及肝、肠产生 apoA-I，ABCA1 帮其获得脂质，LCAT 促游离胆固醇酯化；HDL 不是从肝脏一次装好后永远不变的球。 | [S1](https://www.ncbi.nlm.nih.gov/sites/books/NBK305896/)，HDL 小节；高。 | 后续片用两站：脂贫 apoA-I 获脂→表面胆固醇变成酯并进入颗粒内部。不要把 ABCA1 画成只从血中抓整颗 HDL 的受体。 |
| R07 | SR-BI 可使 HDL 选择性递送胆固醇脂质，不需要连蛋白外壳整颗吞下。 | [S6](https://pubmed.ncbi.nlm.nih.gov/8560269/)，SR-BI 原始发现论文摘要；[S1](https://www.ncbi.nlm.nih.gov/sites/books/NBK305896/)明确胆固醇酯；高。 | HDL 停靠、部分核心货物进入、颗粒继续离开。这是指定的 SR-BI 路线，不据此宣布所有 HDL 永不内吞；不得画 HDL 被 LDLR 同样整颗吞走作为唯一机制。 |
| R08 | 人体 HDL 所载胆固醇还有 CETP 介导的间接回肝路径：胆固醇酯可换给含 apoB 颗粒，再由这些颗粒送肝。 | [S1](https://www.ncbi.nlm.nih.gov/sites/books/NBK305896/)，HDL metabolism / reverse cholesterol transport；高于存在此路线，未给比例。 | 画货物交换，不画 HDL 转生成 LDL。SR-BI 与 CETP 两路线并列；不能套用小鼠没有 CETP 的模型，宣称人只走 SR-BI；也不能反说人只走 CETP。 |
| R09 | 他汀竞争性抑制 HMG-CoA 还原酶，降低肝细胞内质网的胆固醇供应，启动 SREBP 反馈并提高 LDLR 表达，从而增加循环 LDL 清除。 | [S3](https://www.ncbi.nlm.nih.gov/sites/books/NBK395573/)，机制小节；高。 | 酶处的反应减少→胞内反馈→新受体经膜运输出现→更多结合/内吞机会。不可画他汀堵住回收口、直接吸走血中 LDL、腐蚀壁内斑块，或吃药瞬间受体无限复制。 |
| R10 | 更细的反馈链是低 ER 胆固醇→SCAP/SREBP 运输至高尔基体→SREBP 裂解活化→核内转录；胆固醇通路重点为 SREBP-2。 | [S7](https://pmc.ncbi.nlm.nih.gov/articles/PMC4525717/)，原发现者历史综述的检索原文片段；[S3](https://www.ncbi.nlm.nih.gov/sites/books/NBK395573/)正文交叉支持后半链；高，SCAP 全文未完整取得。 | 留 t15：ER→Golgi→核→新蛋白→细胞膜；不要把检测点放成血浆化验单数字，也不要把 SCAP 画成跨细胞追船的信号。无需给阈值或秒数。 |
| R11 | SREBP-2 也可提高 PCSK9；PCSK9 结合 LDLR 后促其进入溶酶体降解，减少回膜。它限制受体存量，不等于「他汀失效」。 | [S2](https://pmc.ncbi.nlm.nih.gov/articles/PMC2526098/)原始论文导言、[S3](https://www.ncbi.nlm.nih.gov/sites/books/NBK395573/)PCSK9 机制；高。 | 后续片并排两条受体去路：常规回膜 / 与 PCSK9 相关的降解。主片只画净增加，不必加入另一种药。 |
| R12 | 不宜将 PCSK9 画成直接切碎 LDLR 的剪刀。分泌后 PCSK9 调节 LDLR 并不依赖其蛋白酶催化活性；「楔子卡住折叠就必然降解」也过度简化。 | [S8](https://pmc.ncbi.nlm.nih.gov/articles/PMC1948958/)活性缺失实验；[S2](https://pmc.ncbi.nlm.nih.gov/articles/PMC2526098/)构象与结构域实验；高于否定简单机械图，完整分选机制不在本轮展开。 | 把颜色编码放在复合物与目的地，避免编造剪刀、强制锁扣、魔法分解光束。 |

## 给 t11 的取舍

主片值得讲透的只有一条连续动作：**表面蛋白对接→膜内吞→颗粒与受体分路→受体回膜；他汀让可用的回收受体增加。** R01/R02/R09 为核心，R03 用一个卸货/处理镜头收口。可补一句「肝脏还有别的回收路线」，避免排他错误。画面慢动作、时间压缩、颜色编码均常驻「示意」，膜内外和细胞器边界不能为华丽而倒置。

将 R06–R08 留给 t12 HDL，将 R04/R05 留给代谢拓展，将 R10–R12 留给 t15 机制或独立加长段。观众不用背一串缩写才能看懂 t11；主片表面点位可仅标「识别蛋白」，apoB100 放第二层注释；不要用「好船免检、坏船销毁」来省解释。

建议镜头语法：先固定同一颗 LDL 和同一枚受体的编码，内体分路时保持追踪；随后拉远对比同等血流、同等视野内可见受体增加与更多摄取事件。此为机制演示，不把几颗示意球推算成患者 LDL 降幅，也不承诺斑块马上缩小或个人结局。

## 来源登记与阅读边界

本轮 2 次搜索工具调用、共 6 条搜索 query；其余为打开/定位原文。部分 NCBI 普通路径触发验证码，改用同站可访问的 `/sites/books/` 读取正文。未把搜索摘要写成全文阅读。

| 源 | URL / 文献 | 证据类型与本轮实际阅读范围 | 可复核短引 |
|---|---|---|---|
| S1 | [Feingold, Introduction to Lipids and Lipoproteins，2024-01-14](https://www.ncbi.nlm.nih.gov/sites/books/NBK305896/) | 医学作者教材，非原始试验；正文 apolipoproteins、LDLR/LRP1/SR-BI/ABCA1、LCAT/CETP、HDL formation/metabolism、reverse cholesterol transport；约网页行 129–204、228–232、306–341。 | “It recognizes Apo B-100 and Apo E” （8词） |
| S2 | [Zhang et al., PNAS 2008，10.1073/pnas.0806312105](https://pmc.ncbi.nlm.nih.gov/articles/PMC2526098/) | 原始结构域、培养细胞/蛋白实验；打开成功读摘要与导言（行105–121）；检索原文片段读到讨论中 doorstop 模型限制；后续重新打开遇验证码。未宣称逐图复核全文。 | “reroutes the receptor from endosomes to lysosomes rather than to the cell surface” （14词） |
| S3 | [Feingold, Cholesterol Lowering Drugs，2026-04-23](https://www.ncbi.nlm.nih.gov/sites/books/NBK395573/) | 医学作者教材；正文 statin 机制（118–126）、PCSK9 机制（593–607）；不采用剂量与适应证表作为观众方案。 | “a decrease in cholesterol in the endoplasmic reticulum” （9词） |
| S4 | [Foley et al., Hepatic Remnant Lipoprotein Clearance… 2013，PMID 23846497](https://pubmed.ncbi.nlm.nih.gov/23846497/) | 原始小鼠组合受体缺失研究；读到原站索引的完整摘要及 PMC 检索片段。PubMed 打开只返回页脚，PMC 打开验证码，未获得全文。 | “HSPGs work independently of LDLR and LRP1” （8词） |
| S5 | [Stanford et al., JCI 2009，10.1172/JCI38251](https://www.jci.org/articles/view/38251) | 原始小鼠敲除、恢复表达和离体肝细胞实验；正文引言尾、Results 图1–3/6描述与 Discussion（约185–208、240–266）。 | 未直接引用 |
| S6 | [Acton et al., Science 1996，10.1126/science.271.5248.518](https://pubmed.ncbi.nlm.nih.gov/8560269/) | 原始 SR-BI 发现实验；仅原站索引完整摘要；直接打开只返回页脚，未取得全文方法/图。 | “selectively delivers its cholesterol, but not protein” （8词） |
| S7 | [Goldstein & Brown, Cell 2015，10.1016/j.cell.2015.01.036](https://pmc.ncbi.nlm.nih.gov/articles/PMC4525717/) | 原发现者综述，非新随机试验；读到原文检索结果 Scap: A Sterol Sensor 与 statin/SREBP-2 段、PubMed 图注索引；全文打开验证码。 | 未直接引用 |
| S8 | [Li et al., Biochemical Journal 2007，10.1042/BJ20070664](https://pmc.ncbi.nlm.nih.gov/articles/PMC1948958/) | 原始蛋白功能实验；正文摘要（155–158）直接读取，未逐图读取实验方法。 | “the protease activity of PCSK9 is not necessary for LDL-R regulation” （12词） |

## 不确定与交接条件

- 无机制级阻塞；定量部分主动不主张：人体残粒通路占比、SR-BI/CETP 回肝比例、单受体统一循环次数与时间、药后受体上升速度、肝内胆固醇各去向百分比。
- 胆固醇进入细胞之后的详细 NPC1/2、SOAT/ACAT、VLDL 再输出链，本轮未补足专门原始来源；如后续片逐分子展开，应另查，不把这项写成已完整核实。
- 本稿只验证机制，不评估疗效绝对数、斑块消退幅度、临床推荐或个人用药；既有 dossier 的其他时效性主张不在本轮复核范围。
- 正式讲稿须由主代理把实际采用的主张写入期根目录 claims.json，再交独立上下文事实核查。此处 status: complete 指研究子任务完成，不指已获审稿/出片批准。

冻结：recycling 研究文件于本轮提交后不再改写；后续更改需明确修订版本。
