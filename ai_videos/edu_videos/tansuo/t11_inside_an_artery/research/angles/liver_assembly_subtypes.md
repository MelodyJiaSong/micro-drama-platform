---
worker_id: assembly
stage: 3
role: researcher
angle: liver-assembly-and-ldl-subtypes
status: complete
blockers: []
confidence: high
---

# 肝脏如何装配脂蛋白，以及 LDL 的分类边界

检索：2026-11-15；6 个搜索 query，另有原文打开与定位。范围为机制研究与画面边界，不提供个人医疗或检测建议。`complete` 指本角度研究与限制记录完成，不代表独立事实核查通过。

已读入口：CONVENTIONS 的 State surfaces、外部服务审计、Prompt triage、Tool scoping、General coding；edu 总 README、探索系列 README、dossier 的现行口径提醒及机制事实表、t11 根目录 `claims.json`。任务所写 `research/claims.json` 不存在，实际台账在上一级。既有工作区有大量其他会话改动，本 worker 只新增本文件及自己的审计。

## 1. 可进入讲稿的机制主张

下表出处编号对应第 3 节的直接 URL、阅读范围与证据类型；“可画/不能画”为根据证据作的制作判断，不冒充论文结论。

| ID | 经核实的主张 | 出处与置信 | 可画 | 不能画 |
|---|---|---|---|---|
| LA01 | apoB100 在翻译过程中转入内质网腔；MTP 帮助新生 apoB 脂化，TG（甘油三酯）和 CE（胆固醇酯）参与装配。 | S1 Formation of VLDL；S3 Introduction；高（基础过程），精细时序中 | 核糖体位于内质网膜胞质侧，新生链跨膜；腔侧脂质逐渐加入 | 在细胞核里组装 VLDL；先造好一条机械腰带再装球；把 MTP 画成合成胆固醇的酶 |
| LA02 | 中性脂质核心主要含 TG、CE；外层为磷脂与游离胆固醇单层，嵌有载脂蛋白。 | S7 Main；高；此句为原研究采用的既有结构背景 | 剖面区分疏水核心、单层表面和 apoB；分子朝向用示意 | 把脂蛋白画成有水腔的双层膜囊泡，或画成全实心蛋白球 |
| LA03 | 新生脂蛋白经历 ER→Golgi 的囊泡运输；Golgi 后运输囊泡可向细胞膜递送 VLDL。 | S2 原研究摘要；S3 原研究检索正文；路线高，人体精细装置中 | 囊泡包着颗粒；囊泡膜与目的膜融合，释放内部颗粒 | 囊泡本身直接变成 LDL；把大鼠实验中的直径、囊泡蛋白全套当成人体固定事实 |
| LA04 | 这条肝源主线先输出富 TG 的 VLDL，随后在血中重塑成 IDL/LDL；不能把肝细胞直接生产整排成熟 LDL 当作典型流程。 | S1 Endogenous pathway；S7 Main；高 | 明确切换“肝细胞内→循环”；保留同一颗粒的 apoB100 身份线索 | 说肝脏绝不释放任何 LDL 密度颗粒；把 VLDL、IDL、LDL画成毫无联系的三种工厂产品 |
| LA05 | 毛细血管腔面 LPL 水解 VLDL 的 TG，释放脂肪酸；apoC-II 是辅因子。颗粒趋小、成为 IDL，CE 相对富集。 | S1 LPL / VLDL Metabolism；高 | 酶在内皮腔面接触颗粒，脂肪酸向组织去；缩小连续发生 | 把 TG 直接变成胆固醇；把 LPL 画在颗粒内部；把 apoC-II 画成水解酶 |
| LA06 | IDL 有分叉：apoE 帮助肝受体识别回收；另一部分经肝脂酶继续去脂并失去可交换载脂蛋白，形成 LDL。apoB100 留随颗粒。 | S1 VLDL Metabolism；S7 Main；高 | 画明确分叉；用不同标记区分 apoE（回收识别）与 apoC-II（LPL 辅因子） | 每个 VLDL 必到 LDL；把回收支线隐藏；把肝脂酶与 LPL 合成一个名字；把 apoB 剪成多个 LDL |

上述是便于教学的主路线；分泌、交换和清除同时发生，不是交通灯式整齐流水线。S1 明确表示精确分泌路径尚未完全解决。S3、S6 对脂质大量追加所处区室的历史细胞模型并非完全一致，故不给每次加脂锁定唯一空间和唯一时点。

## 2. LDL 不是一个固定大小，也不是两种“好坏小球”

| ID | 经核实的主张 | 出处与置信 | 可画 | 不能画 |
|---|---|---|---|---|
| LS01 | LDL 在大小、密度与组成上有异质性；small dense LDL 是偏小、较密的一组描述。超速离心、梯度凝胶、NMR、离子迁移等所得亚组和边界不完全一致。 | S4 Advanced Lipoprotein Tests / LDL Size；高 | 连续大小分布，旁列“按密度/按大小”等分法 | 宣称固定只有 A/B 两种粒子；把不同仪器的编号一一对应；不给方法就画全球统一切点 |
| LS02 | 小而密与较高风险常相关，但调整其他风险因素后关联可明显减弱；大 LDL 也可致动脉粥样硬化。 | S4 LDL Size；高（限定说法） | 大小颗粒都保留进入/滞留的可能；数量与暴露仍是主叙事 | “小坏大好”“只要颗粒大就无风险”；从亚型单独推导个人治疗结论 |
| LS03 | LDL 可按表面电荷分离；研究有十组编号，也有五组 L1–L5。它不是大小/密度亚型的另一套同义名字。 | S5、S8 原研究摘要；中高 | 若必须展开，用独立坐标或实验分离示意，明确“研究分法” | 把 L5 叫第五种大小；把电荷画成肉眼可见颜色；直接将负电程度等同氧化程度或确定临床危险级 |
| LS04 | 2025 Nature apoB100 结构采用筛出的较小 LDL 亚群；论文中的半盘状形态不能代表所有 LDL。 | S7 Cryo-EM reconstruction；高 | 用该结构解释一种研究亚群，并保留形态分布 | 全血 LDL 复制成同一个扁盘；把 Figure 4 的“可能构象运动”表现成拍到的真实动态 |

**“密”不要用挤满小珠子表现成唯一含义。** 此处密度是实验分离意义上的浮力密度，和颗粒的组成有关；不是血液“黏稠度”。画面以实验标签解释，避免伪造内部均匀分子计数。亚型扩展应服务观众理解，不在 t11 插入仪器分类目录。

## 3. 来源、实际阅读范围与短引

来源均为作者教材章节或原始研究；原研究的引言仍属于已有知识总结，不升级为该实验直接证明。网页打开失败的来源保留真实阅读层级。短引总量每源不超过 25 个英文词；正文为中文综合。

| 源 | 直接 URL / 文献信息 | 实际读到的范围、证据类型、适用限制 | 短引 |
|---|---|---|---|
| S1 | [Feingold, Introduction to Lipids and Lipoproteins, Endotext，2024-01-14](https://www.ncbi.nlm.nih.gov/sites/books/NBK305896/?report=printable) | 作者教材原文章节：Structure/Table 1、apoB100/apoE、LPL/Hepatic Lipase/MTTP、Endogenous pathway（web 行 29–68、103–158、180–198、235–255）。用于通行机制；非本次新实验。 | “The precise pathway … is not resolved.”（省略中间限定语，完整定位为行246的新生VLDL分泌句） |
| S2 | [Siddiqi SA. Biochem J. 2008;413:333–342. DOI 10.1042/BJ20071469](https://pubmed.ncbi.nlm.nih.gov/18397176/) | PubMed 完整摘要（行239–244）：大鼠原代肝细胞分离的 ER、出芽与融合体外实验；证明有载 apoB100 的封闭囊泡向 cis-Golgi 递送。未读全文；不能代表人肝所有运输细节。 | “transports nascent VLDL from the hepatic ER to the Golgi” |
| S3 | [Hossain et al. Biochem J. 2014;459:47–58. DOI 10.1042/BJ20131215](https://pmc.ncbi.nlm.nih.gov/articles/PMC4450808/) | 实际读到 PMC 检索返回的 Introduction 与 Results Figure 2 段；PubMed核到题名、作者、DOI。直接打开多次验证码，未读完整全文。原研究：大鼠原代肝细胞 TGN 出芽/膜递送。共翻译转位句来自引言背景，不是该研究新测结果。 | “apoB100 … is co-translationally translocated into the ER lumen” |
| S4 | [Feingold, Utility of Advanced Lipoprotein Testing in Clinical Practice, Endotext](https://www.ncbi.nlm.nih.gov/sites/books/NBK355893/?report=reader) | 作者教材原文 Advanced Lipoprotein Tests 与 LDL Size（行78–90）；在线不同视图元数据有更新差异，核查日2026-11-15，本文不用其治疗指南年份或推荐。用于异质性、测法不统一及大小风险限制。 | “large LDL particles are also pro-atherogenic” |
| S5 | [Characteristics of ten charge-differing subfractions isolated from human native LDL. No evidence of peroxidative modifications. PMID 8541333](https://pubmed.ncbi.nlm.nih.gov/8541333/) | 原研究 PubMed 搜索返回完整摘要：人血浆 LDL 阴离子交换十组，脂质/氧化指标及细胞结合检测；直接页面只返回页脚。仅支持电荷分组与氧化并非同义，不推临床预测。 | 无 |
| S6 | [Apolipoprotein B100 exit from the ER is COPII-dependent, and its lipidation to VLDL occurs post-ER. PMID 12960170](https://pubmed.ncbi.nlm.nih.gov/12960170/)；[另一 McA RH7777 原研究](https://www.jbc.org/article/S0021925820828099/pdf) | 两篇均仅读检索返回原文摘录：前者追加脂化定位 post-ER；后者标题与摘录明确定位 ER 而非 Golgi。实验条件不等同，不判谁推翻谁。此处只作为不确定性提示，未读全文，不用于锁定动画的精确区室。 | 无 |
| S7 | [Berndsen & Cassidy. The structure of apolipoprotein B100 from human LDL. Nature 638:836–843 (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11839476/) | 原研究全文 Main、Cryo-EM reconstruction、Atomic model、β-belt及图4说明；核心范围行84–103、135–145。人体血清分离颗粒的冷冻电镜＋结构预测/拟合。单层组成和代谢主线在引言；亚群选择与形状是本研究结果。 | “a monolayer of phospholipid and free cholesterol” |
| S8 | [Isolation, characterization, and functional assessment of oxidatively modified subfractions of circulating LDL. PMID 12689919](https://pubmed.ncbi.nlm.nih.gov/12689919/) | 原研究 PubMed 检索返回完整摘要：正常脂质与纯合FH受试者LDL经离子交换分L1–L5；另做细胞实验。支持存在另一种电荷分法，不将其样本比例或体外效应推广到所有人。 | 无 |

## 4. 给主代理的落实建议与未解决项

1. 组装镜头和 LDL 回收镜头要分清方向：分泌时货物为 VLDL；回收时可以是 IDL/LDL。不能只换箭头却保留同一“LDL生产线”模型。
2. ER/Golgi 的运输囊泡和脂蛋白颗粒分成两个嵌套对象。前者是膜运输结构，后者是单层包裹中性脂质的载货颗粒；避免同一外壳在镜头间悄悄改变物理身份。
3. S7 结构模型仅供结构理解，不直接复制论文插图、视频或模型资产进商业成片。可依据事实自建示意；原文图片使用许可需另核。
4. 尚不能保证：人体全部分泌步骤的唯一模型、每阶段囊泡统一直径、MTP独自完成全部脂化、亚型之间全球统一数值切点、电荷亚型的确定性临床等级。以上均不补造答案。
5. 新数字如需进片，应由主代理另登当前 `claims.json` 并过独立事实核查。本文件未更动现行讲稿、台账和故事板。

冻结：本 worker 完成时冻结本版本；审计 `output.md` 为本文件逐字副本，`sources.json` 记录实际搜索与访问限制。
