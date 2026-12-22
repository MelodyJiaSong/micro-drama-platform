---
worker_id: trench_factcheck
stage: research
role: validator
level: science
work_unit_id: t31_challenger_deep_research
runtime: codex
independent: true
status: complete
blockers: []
confidence: high
---

# 《下潜一万一千米》独立研究事实核查

核查日期：2026-12-06。结论：**研究放行，带下述 minor 限定进入对白；不等于造型、静帧、视频或声音验收。** 27 条 claim 已逐条核查：24 supported，3 needs_qualification，0 unsupported；critical=0，major=0。这三个限定项不改变当前 beats 的知识链。

本次独立 Codex 审稿人未读任何对白、其他剧或旧审稿，未改研究输入，未调用收费服务、生成或转委派。只读本期四份研究稿/索引、对应生物和地球物理证据、beats，以及 AGENTS/CONVENTIONS 必读约定。浏览读取了一手原文；未把页面能打开当作支持结论。完整输入 SHA256、来源读取范围和逐条结果随 `receipt.json` 冻结。

## 必须带入下游的三条限定

1. **BIO09：数值 supported，原位体色仍未核实。** [PLOS 2012 Results 与图1A](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0042727)支持10897米采样、研究个体2–5厘米和食腐端足类；图1A是诱饵采样/回收照片，图中呈黄橙色，不能据此认定原位就是这个颜色，也不能反向证明原位必为浅色透明。资产文字先写“厘米级、侧扁分节、触角和多对附肢；体色待原位影像核准”。没有新原位参考时，不在对白讲透明体色，不给高饱和色相赋予物种识别意义。先实际尺度后标放大；不能复制诱饵瓶内密集数量为自然密度。
2. **BIO12：潜在酶活不能写成原位实时测量。** [2024原研究 Methods/Extracellular enzyme activity](https://pmc.ncbi.nlm.nih.gov/articles/PMC10902237/)明确在室温测潜在酶活，可能不反映原位酶活。可说“在这里取出的沉积物中，研究者发现微生物群落和有机物分解的潜力”，或正片只说“沉积物里也有微小生命”。不展示有数值依据的原位实时代谢动画。
3. **BIO13：坡面汇聚是证据支持的解释。** 同一[2024研究 Abstract、Discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC10902237/)以同位素/沉积结构推断间歇坡面输送与地形汇聚。可写“除了从上方落下，坡面输送也会把有机物带向深处”；剖面标机制示意。不能说本次正在经历一次滑坡，也不定量声称坡面是所有食物的唯一或主要来源。

当前研究文字已有不少上述边界；这里把仍可能被下游省略的限定显式冻结，不要求重写无关材料。

## 27条逐项判定

来源编号沿用研究索引；“V”为本审稿人补读的一手来源。范围详见后表。supported 仅在 claim 自带的适用范围内成立。

| ID | 判定 | 核证与拍法支持 |
|---|---|---|
| G01 | supported | [S01](https://oceanexplorer.noaa.gov/ocean-fact/ocean-depth/)、[S02](https://repository.library.noaa.gov/view/noaa/33477)支持地点及约10.9km。题目11000取整可用，抵达不伪造11000.00；不称最新唯一精确值。 |
| G02 | supported | S02作者摘要直接给10935±6m、95%CI及修正项。S12用于历史差异与定位/测量局限；不把摘要读取写成全文逐页审查。 |
| G03 | supported | [S11](https://www.ccom.unh.edu/research/research-areas/law-sea/mariana-trench-west-mariana-ridge-pacific-ocean)、[S12](https://www.pmel.noaa.gov/pubs/PDF/dzia4367/dzia4367.pdf)支持公里级地貌，[S06](https://www.whoi.edu/what-we-do/explore/underwater-vehicles/deepseachallenger/)灯光仅局部。开放水柱和不必遇沟壁是几何制作推论，不是某条虚构航线实测；不得反说全海床绝无陡坡。 |
| G04 | supported | S11逐图明确3x/5x/10x纵向夸大；示意标水平/垂直尺度合理。不能把全景地图改造成艇灯照亮的等比例实景。 |
| G05 | supported | [S03](https://oceanservice.noaa.gov/facts/light_travel.html)正文、[S13](https://www.noaa.gov/jetstream/ocean/layers-of-ocean)光区段一致。200/1000m是概略分区；下潜逐渐变暗，千米以下不以阳光布光。 |
| G06 | supported | [S04](https://oceanservice.noaa.gov/facts/pressure.html)和[S05](https://www.whoi.edu/ocean-learning-hub/ocean-facts/why-is-pressure-different-in-the-ocean/)支持每约10m增1atm与最深处约1100atm。只显示约数，区分压力和重力。 |
| G07 | supported | S05正文明确水从各方向施压。均匀箭头是局部静水压力示意；不要用单一向下重物代替全部水压。 |
| G08 | supported | S05有真实缩小泡沫杯示教；气泡受压是基础物理解释，不能推广到等量压扁组织/岩石。当前beats改为独立虚拟实验，避免向海洋丢垃圾，成立。 |
| G09 | supported | S02修正方法摘要、S09海水密度/浮力计算支持常密度公式仅教学近似。若显示ρgh须称表压近似，绝对压另加表面气压。 |
| G10 | supported | [S07](https://www.whoi.edu/what-we-do/explore/underwater-vehicles/hov-alvin/faqs/)现行6500m，历史[S08](https://www.whoi.edu/oceanus/feature/building-the-next-generation-alvin-submersible/)明确舱内海面气压原理；不能拿历史文章的4500m当当前值，也不能让Alvin到本片万米底部。 |
| G11 | supported | S06金属球舱、浮力材料、小视窗、单人规格与清水灯光局部距离有正文。双人艇必须维持虚构科普设计；来源不证明其工程认证。 |
| G12 | supported | 亲读S09 PDF第5–6页并看第6页图6，支持几摄氏度、深层原位温度缓升。画面只用“几摄氏度/约2℃”；不把低分辨率曲线读取伪装为高精度现场值。 |
| G13 | supported | [S10](https://www.whoi.edu/ocean-learning-hub/ocean-topics/how-the-ocean-works/seafloor-below/ocean-trenches/)一般俯冲机制、S11太平洋板块向菲律宾一侧俯冲支持；本期用“上覆板块/马里亚纳一侧”即可，不必增加尺度不同的板块命名。 |
| G14 | supported | S07抛钢压载与推进器原理，S09海试配平支持。当前虚拟解除压载演示成立；不放出舱内空气解释上浮，不暗示任何艇关机必浮。 |
| BIO01 | supported | S03/B-S01概略光区支持。没有太阳光不等于没有生物发光；艇灯仍可照明。 |
| BIO02 | supported | [B-S02](https://www.whoi.edu/news-insights/content/fish-with-flashlights/)中层发光动物和觅食/防御/交流支持全球生态重建；不能当本潜点调查名录或必遇保证。 |
| BIO03 | supported | [B-S03](https://www.whoi.edu/ocean-learning-hub/ocean-facts/lanternfishes/)腹侧、侧面发光器与反照明支持。约10cm只是创作个体尺寸，科级自然外形、离散光点可用，不指定未经核实的当地种。 |
| BIO04 | supported | [B-S04](https://oceanservice.noaa.gov/facts/marinesnow.html)组成、被摄食/分解及食物作用直接支持。非发光絮状物合理；不是冰雪，也不是每片直达海底。 |
| BIO05 | supported | [B-S05](https://www.mapress.com/zt/article/view/zootaxa.4358.1.7)作者摘要明确37标本、6898–7966m；约7500m生态重建在范围内。未把摘要当完整种级造型终审。 |
| BIO06 | supported | [B-S06/V01](https://www.jamstec.go.jp/e/about/press_release/20170824/)亲读HTML及PDF第1页：8178m、诱饵着陆器、等待与形态判断保留。约7500m另外站位重建可用；不写成当前窗外目击或正式种鉴定。 |
| BIO07 | supported | [B-S07](https://oceanexplorer.noaa.gov/ocean-fact/what-is-the-deepest-living-fish/)8336m和约8400m可能性直接支持；补读[V02](https://research-repository.uwa.edu.au/en/publications/new-maximum-depth-record-for-bony-fish-teleostei-scorpaeniformes-/)、[V03](https://www.uwa.edu.au/news/Article/2023/April/Scientists-break-new-record-after-finding-worlds-deepest-fish)确认伊豆—小笠原，区别马里亚纳与捕获记录。当前beats不用该数口播也成立。 |
| BIO08 | supported | [B-S08](https://www.pnas.org/doi/10.1073/pnas.1322003111)Significance、Abstract、Discussion明确7000m克马德克样本、TMAO/渗透外推及可证伪性；不能解释成软体耐压或统一生物硬边界。 |
| BIO09 | needs_qualification | 数值与采样supported；回收照不能证明原位浅色透明体色，采用上文限定。小型侧扁端足类、先实际尺度后放大可用；原位体色留资产核图。 |
| BIO10 | supported | [B-S10](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0042727)植物多糖消化酶实验支持利用能力；不证明每个个体只吃木头。正片用“小型食腐动物/有机碎屑食源”即可。 |
| BIO11 | supported | [B-S11](https://www.jamstec.go.jp/j/about/press_release/archive/2005/20050202.pdf)亲读PDF第1–2页，支持表层样本大量软壁有孔虫和单细胞真核分类。只能明确微观示意；不作细菌或裸眼小虫。 |
| BIO12 | needs_qualification | 样点10816m、群落及酶活差异supported；“活跃过程”不能升格为原位实时酶活，采用上文限定。 |
| BIO13 | needs_qualification | 同位素与沉积结构支持坡面/汇聚解释；机制和因果强度保留研究推断语气，采用上文限定。 |

## 当前beats拍法支持

| 场 | 结论 | 执行约束 |
|---|---|---|
| S1 | supported | 约10.9km+11000米取整标题；西太平洋定位和虚构航次标示保留。 |
| S2 | supported | 变暗是连续过渡；中层分层生态示意不是挑战者本潜点必遇；底部无自然蓝色阳光。 |
| S3 | supported | 虚拟含气物体实验与耐压舱区分；人物全程舱内。软组织不等于自动耐压。 |
| S4 | supported | 已写为舱内屏幕“马里亚纳其他地点/潜次生态重建”，不再让7500m鱼贴窗；来源、地点、重建性质须在成片可见。 |
| S5 | supported_with_minor_visual_limit | 沉积物和厘米级端足类有依据；不保证灯刚开就出现、不能承诺具体原位体色。普通有机碎屑是食源机制，不伪造每只动物的实时饮食证据。 |
| S6 | supported | 地形/板块剖面明确科学示意、夸大纵轴须标注；局部海床不承诺必见巨大峭壁。虚构抛载返航演示可用。 |

## 本审稿人实际读取的一手来源

范围是实际读到的内容，未读章节不计通过。机构科普属于机构一手解释，不能冒充本地点实测；研究摘要用于它明确记载的数字与方法，不能扩展成图像造型许可。

| 来源 | 实际读取范围与局限 |
|---|---|
| S01 | NOAA深度正文，网页行59–69；深度与测量结果差异。 |
| S02 | NOAA作者摘要/Description，行46–48、69–72；2021论文精确数字与修正项。未逐页读论文PDF。 |
| S03=B-S01 | NOAA全文及信息图转录，行0–19；概略光区，不是当地光强实测。 |
| S04 | NOAA压力正文，行11–12；不采用鲸类段的记录或泛化。 |
| S05 | WHOI正文与杯子图注，行43–65；压力方向、缩杯和深沟约1100倍；气体压缩解释标为基础物理推论。 |
| S06 | WHOI车辆结构、灯光、球舱、视窗与Specifications，行518–544；不采用“唯一可达”等旧时态概括。 |
| S07 | WHOI What is Alvin/How does it work/specifications，行518–539；只采相关工程事实。 |
| S08 | WHOI 2008历史文章行29–50，尤其球舱海面气压段；当前能力用S07。 |
| S09 | 本地原始PDF第4–6页（印刷77–79），体积/补偿油、配平海试与图5–8；亲眼看第6页图6。没有把全文逐公式验证写成已做。 |
| S10 | WHOI行43–49的一般俯冲；排除10911m及旧探访人数。 |
| S11 | CCOM图文说明，行68–70、124–168；3/5/10倍纵向夸大、南部地形与俯冲。历史10994m不作本片精确值。 |
| S12 | NOAA/PMEL原始PDF第1–3页，地形、定位及历史测深局限。 |
| S13 | NOAA JetStream行90–95光区/温跃层；排除该页8372m旧鱼记录和海沟“日本海岸”宽泛表述。 |
| B-S02 | WHOI全文知识段行18–38；全球中层生态与发光功能。 |
| B-S03 | WHOI About Lanternfishes行43–46；发光器位置/伪装，不采用生物量估计。 |
| B-S04 | NOAA全部正文行0–7；海雪组成和食物作用。 |
| B-S05 | Zootaxa出版页作者摘要行52–54；未取得完整种描述正文，本轮不认证细节造型。 |
| B-S06/V01 | JAMSTEC PDF第1页，HTML行33–43复核；页面与PDF一致。 |
| B-S07 | NOAA鱼类记录正文行57–61；其示例视频是阿拉斯加1365m，不可作纪录影像。 |
| B-S08 | PNAS Significance/Abstract、Results相关外推、Discussion及Alternative Hypotheses，行138–208。 |
| B-S09 | PMC原研究Abstract、Sampling、酶活Methods/Results、Discussion，行221–225、252–257、268–273、294–305、338–376。 |
| B-S10 | PLOS Abstract、Results首段/图1图注、酶实验论证、采样Methods；亲眼看图1A（缩放仅为阅读）。 |
| B-S11 | urllib内存读取JAMSTEC原PDF第1–2页；概要、背景、成果和有孔虫定义。不采用旧11034m世界纪录与进化等级叙事。 |
| V02 | UWA论文库作者摘要行23–26，DOI 10.1016/j.dsr.2023.104132；8336m的地点、影像与捕获区别。只读摘要。 |
| V03 | UWA参与研究机构发布正文行132–148；2022调查、伊豆—小笠原地点与2023报道。 |

补读[V01 HTML](https://www.jamstec.go.jp/e/about/press_release/20170824/)、[V02作者摘要](https://research-repository.uwa.edu.au/en/publications/new-maximum-depth-record-for-bony-fish-teleostei-scorpaeniformes-/)、[V03调查机构发布](https://www.uwa.edu.au/news/Article/2023/April/Scientists-break-new-record-after-finding-worlds-deepest-fish)填补了原研究者关于8336m地点只读搜索摘要的缺口；仍不声称已读2023论文全部正文。

## 不影响核心结论的证据备注

- S09注册表引用的 `lu2021_fig6_page.png` 在本轮目录中未找到；审稿人直接把现有PDF第6页内存渲染后看图，未依赖缺失PNG。上游可删去失效引用或补回渲染件，本轮不改被审材料。
- S09图7纵轴标MPa却列到约10000，存在单位/刻度疑点；文中“根据图7”的温度解释应对图6。不要把该压力图刻度照抄进成片；本片压力近似由NOAA/WHOI支持。温度图6读数与文字趋势仍相符。
- PLOS同一论文Results与Methods的采样月日、时长表述不一致；两处对10897m和185个体一致，2–5cm来自Results。只采用年份2009及核实的深度/尺寸，不增加精确月日和时长叙事。
- web打开两份JAMSTEC PDF、S09 PDF与PLOS大图曾失败；PDF改用urllib在内存读取，S09用现有本地PDF，PLOS图1用原出版页已列出的图像URL读取并查看。没有用失败页面或搜索摘要冒充正文。
- 未采用2026测深线索；未下载制作素材或核清媒体商用授权。事实可供原创示意，不表示原始图像已获成片授权。

## 输入指纹及冻结

以下是本轮实际审阅的本地输入。相对路径以仓库根为基准；JSON中保留完整路径映射。四份角度稿、beats或其事实证据改变时，本回执不自动覆盖新版本。

| 输入 | SHA256 |
|---|---|
| AGENTS.md | 774a682d6ec7fd0a8b6f05b5c3b2e8c51b741fd518516ee66754a78719e8f246 |
| CONVENTIONS.md | fdd62e6cc0b1bebce9786a7c0837a00f824b44b458e9fcd602fb2e97f052e896 |
| t31/beats.md | d31de932e2e5af7f2eb0af23d11aab13a48792500c5c1fee537d2f430660c52f |
| angles/geophysics.md | 1fdda7d899e3e26f06791b9a4849985451062489bbb8ea8ae66a662ebe8e9043 |
| angles/geophysics.claims.json | be95d171df3b7d63b8d561f7351d7a47a3b0bc19498e5e0052101e7644774754 |
| angles/biology.md | b28a7884a4223dc1067bb99e5107f433b74655b0cc886927de7d3a1588b0b2e8 |
| angles/biology.claims.json | 2e05adb66b1beb4b06c11cf26cd5b24f49a10fbdf22525939b9fa7f57df4f39d |
| sources/geophysics/source_registry.json | 5ba66f6898e2f8df68aa6f5b74f996aaf253d0619d7e2494ab62c741692d4a01 |
| sources/geophysics/lu2021_buoyancy_research.pdf | 490f4a78f39c8b6bd122b1af3700f80cb807c4027ec0eafe49a854367b688bf5 |
| sources/biology/evidence.json | c9dcd470a754ae6eaf4bd4b08309a2f2cc15363809a301f8254ec5f4bde980f1 |

本审稿人确认上述核查与限定，亲自生成并冻结 `receipt.json`。主代理只需转引，不得将本结论扩展为未审对白/资产/成片通过。仓库全局配置、技能、目录与follow-up检查由主代理收尾执行；本受限事实核查未读取其他任务状态来替代这些检查。
