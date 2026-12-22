# 具身智能与机器人研究包：独立事实核查 R1

**独立上下文事实核查，作者未代审；未联网。**

核查日期：2026-12-19。结论仅绑定本报告末尾列出的本地文件与 SHA256；URL 只与本地网页文本、抓取结果及检索记录核对，没有把检索结果当作独立验收，也没有下载或播放候选视频。

## 一、总结

### 问题计数与放行判断

| 级别 | 数量 | 摘要 |
|---|---:|---|
| critical | 0 | 未发现足以推翻整包核心论点的致命错误。 |
| major | 3 | ① IFR 的五年增幅被写成“同比”；② GXO 扩点计划被多处写成已经扩大部署；③ Agility 公司级 65,000 小时被收窄为 Digit 小时。 |
| verify | 2 | ① A03 的“文章有图/视频”中，本地只确认图片，未确认视频；② YouTube 候选仅有检索元数据，未核实际画面、完整性与发布时间，不能视作内容验收。 |
| minor | 6 | C01 引文不支持完整定义；C36 漏掉“人形”限定；“约3分钟”应改“3分钟内”；Toyota 2023 年日期需进入正文；国家能力概括应收窄；Toyota 素材须单列 editorial-only/禁商业用途条款。 |

**共同策划判断：研究主线和大部分事实可保留，但当前版本不能原样进入共同策划。完成本报告“必改项”后可进入共同策划；verify 项不阻塞文字策划，但阻塞对应素材进片、表述实测或声称已清权。**

claims.json 逐条结论合计：**支持 33 条、限定后支持 3 条、不支持 0 条、未核 0 条**。这里的“支持”是指本地原文支持该条在既定来源类型下的表述，不等于第三方独立审计；企业官方成功率、产量、节拍和部署仍须带发布方归属。

核心重点核查结果：

- Apollo 2 的 96% 确实是 Mercedes-Benz 两处真实产线汽车零部件 kitting proof-of-concept 的官方结果，研究包没有把它外推成通用成功率；仍应保留“企业发布、特定任务、未披露分母和全部监督细节”。
- Figure 02 的原文是 **supported the production of more than 30,000 BMW X3 vehicles**，研究包正确写成“支持生产”，没有写成独立制造 3 万辆汽车。
- Digit 超过 100,000 个料箱与 GXO“尚未实现 ROI”可以同时成立；但新增站点是扩展协议和 2027 年初部署计划，不能写成已经完成扩点。
- 智元 100 台 X2/100 家门店及三日直播有官方原文支持；机器人做接待、需求了解、介绍和推荐，促销、库存、交易由员工协作或接手，研究包的人机分工准确。
- Walker S2 的“自主”修饰换电，不证明任务自主；研究包对此区分正确。
- Figure 超 350 台是官方累计交付口径且含内部研发、数采等分配；智元第 20,000 台下线是累计产量且产品组合不限全尺寸人形；IFR 约 7,000 台是 2025 年、140 cm 以上、商业与专业用途全尺寸人形销量。三者不可相加或直接比较。
- Worken 在原文中是 AGIBOT 提出的、仍在演进的框架，研究包多次明确“不是行业标准”，没有误写成行业标准。
- IFR 安装量与机器人密度的数值本身正确，但 `03_china.md` 的“同比 147%”错误；原文是 **2020—2025 年增长 147%**。

## 二、C01—C36 逐条核查

| ID | 结论 | 本地依据 | 需要的限定或修改 |
|---|---|---|---|
| C01 | 限定后支持 | `GOOGLE_ROBOTICS25.txt` 第10行只有“learn faster for the real world”口号，并未给出完整定义；`CASS_EMBODIED.txt` 第56行支持“模型嵌入物理载体、感知、决策、动作”。 | 定义为编辑综合可以保留，但不能用当前 Google 引文冒充定义出处。改引 CASS 的对应句，或明确标注“本期编辑定义”；“传感器、执行器、反馈”作为综合表述，不放在该引语的直接证据范围内。 |
| C02 | 支持 | `GOOGLE_ROBOTICS25.txt` 第14、29行：tested/evaluated across over 200 distinct tasks。 | 必须说“官方评估/测试超过200种任务”，不是200个真实部署或200种已商业验证任务。 |
| C03 | 支持 | 同文件第19、38—44行：Apollo 2 在 Kecskemét 与 Sindelfingen  active production lines 做 automotive kitting，96% success rate。 | 保留 proof-of-concept、汽车配料、特定产线和 Google 官方归属；不得外推为所有步骤、通用自主或无人监督。96%的尝试分母、失败定义和全部介入情况本地未披露。 |
| C04 | 支持 | `FIGURE_HELIX.txt` 第24—25、43、49行：S2 7–9 Hz，S1 200 Hz，输出上半身连续控制。 | 只描述 Helix 架构，不泛化为所有 VLA；200 Hz 不是整机任务成功率或规划频率。 |
| C05 | 支持 | 同文件第39行：多机器人、多操作员、多样遥操作行为，约500小时。 | 遥操作示范是训练数据，不能计作部署中的全自主工作小时。 |
| C06 | 支持 | `PI_PI05.txt` 第30—33、292—329行：在训练未见过的新家庭执行多类整理任务，同时明确不总能一次成功并含失败样本。 | 标为2025年研究实验，不写成家庭产品已普及；保留失败与人工干扰样本。 |
| C07 | 支持 | `FIGURE_RAMP.txt` 第2—4行：2026-04-29，delivering over 350 third generation humanoid robots。 | 是 Figure 官方累计交付，不是活跃客户数或全自主工作机队。第11行还说明 BotQ 机器人分配至内部研发、数据采集、家务和商业用例开发，不能统称为客户现场交付。 |
| C08 | 支持 | 同文件第4、7行：从每天1台到每小时1台；已成功展示一小时一台 cycle time。 | 只能写“展示/达到过该节拍”，不得换算成全年持续平均产量。 |
| C09 | 支持 | `BMW_FIGURE03.txt` 第30行：Figure 02 在十个月里支持超过30,000辆 BMW X3 生产，具体是焊装前插入钣金件。 | 坚持“支持这些车辆的生产”，不能写“独立造车”。这是 BMW 官方客户来源，但也未给出独立审计的成功率和介入时长。 |
| C10 | 支持 | `AGILITY_GXO26.txt` 第86—90行：Digit 在 Flowery Branch 累计搬运超过100,000个料箱并放上输送线。 | 是单一站点、重复物流任务产出，不等于全自主小时、普遍可靠性或 ROI。 |
| C11 | 限定后支持 | 同文件第40行原文主语是 **Agility Robotics said it has more than 65,000 hours of real-world operation**，没有明确写成“Digit has”。 | 改为“Agility 称其公司累计真实世界运营超过65,000小时”。不得直接归为 Digit、GXO 项目或全自主小时；`04_deployment_economics.md` 同改。 |
| C12 | 支持 | 同文件第101—105行：2026年8月二季度财报电话会中，GXO CEO 表示尚未实现人形 ROI，认为还需“a couple of years”；报道发布于2026-10-26。 | 保留“GXO 公开表示”和估计语气，不把“数年”写成确定回本日期；该表态与扩点计划并不矛盾。 |
| C13 | 支持 | `AGIBOT_RETAIL.txt` 第11—17、36、50行：官方称100台 X2/100家门店，9月28—30日直播，每场连续10小时、每天最多10小时。 | 标“智元与 ASD 官方宣布/展示”，不冒充第三方对100店逐店验收；直播公告不等于本地已取得全程未剪辑录像。不得由100店推成独立销售。 |
| C14 | 支持 | 同文件第18—19、31—35行：机器人接待、询问、讲解和推荐；员工处理促销、库存及最终交易，必要时交接。 | 现有“人机分工”表述准确；不要把“works alongside”剪成机器人独立完成整个销售流程。 |
| C15 | 支持 | 同文件第65行及 `AGIBOT_STUDIO.txt` 第57行：2026年9月第20,000台机器人下线；公司简介同时列人形、四足、灵巧系统和商用清洁方案。 | 是智元机器人产品组合的累计产量，不是年度销量、活跃部署或2万台全尺寸人形。与 IFR 7,000 台并列时必须再次说明口径。 |
| C16 | 支持 | `AGIBOT_STUDIO.txt` 第31—33行：PIA pilot validation line 上三台 G2，精密上下料和装配成功率高于99.9%，每次操作不超过13秒。 | 必须绑定 PIA 试点验证线、三台 G2、具体 BMS 操作和企业发布；不得外推到所有产线、家庭或零售。 |
| C17 | 支持 | `UBTECH_S2.txt` 第15—22行：Walker S2 able to swap battery autonomously **within 3 minutes**。 | 将“约3分钟”统一改成“3分钟内”。自主仅指换电；24/7是连续在线目标/能力宣传，不是全天自主完成高价值任务。 |
| C18 | 支持 | `UNITREE_R1.txt` 第22—26行：R1 AIR 4,900美元、R1 5,900美元，税运另计。 | 起价随配置变化，不含税运、集成、维护和 supervision；不能与完整企业方案直接比价。 |
| C19 | 支持 | `UNITREE_G1.txt` 第3、128—130行：Price from $13.5K，税运另计。 | 同上加配置与总任务成本限定。 |
| C20 | 支持 | `UNITREE_H2.txt` 第14—16行：H2 29,900美元，税运另计。 | 同上；硬件售价不是单位任务成本。 |
| C21 | 支持 | `AGIBOT_WORKEN_OFFICIAL.txt` 第9、14、18—24行：AGIBOT 提出 Worken 及三项乘积，称其为 proposed/evolving framework。 | 现有“企业提出、不是行业标准”准确。效率比须针对定义任务和参照基准；Worken 本身不含折旧、集成、接管等成本，研究包另加成本指标是必要的。 |
| C22 | 支持 | `IFR_FIVE_MILLION.txt` 第7行：2025年运行存量500万台，年新增超过60万台。 | 明确为工业机器人，不是人形或具身智能模型部署量。 |
| C23 | 支持 | 同文件第14—15行：中国2025年安装354,000台，占全球59%，同比增20%。 | 是年度安装规模，不是运行存量、密度或人形份额。 |
| C24 | 支持 | 同文件第15行：中国供应商国内安装195,000台，占国内市场55%；2024年为57%。 | 是本土工业机器人供应份额，不是具身模型份额；不要由195,000/354,000重新制造另一套口径。 |
| C25 | 支持 | 同文件第24—26行：美国近38,500台，超过日本成为全球第二大市场。 | 使用“约/近38,500”；均为工业机器人安装量。 |
| C26 | 支持 | 同文件第16—17行：日本36,219台，同比降19%，全球由第二降至第三。 | 下降不能解释成日本工业能力消失。 |
| C27 | 支持 | 同文件第37—38行：德国不足25,000台，占欧盟41%，同比降8%，全球第五。 | 保持“不足”而非精确25,000；与密度分开。 |
| C28 | 支持 | `IFR_DENSITY.txt` 第6、14、17、19行：中国193、美国323、日本452、德国469台/万名制造业员工；中国全球第19。 | 数值正确。若补充147%增幅，必须写“2020—2025年累计增长147%”，不能写“同比”。密度是运行存量/制造业就业，不是年度安装量或人形密度。 |
| C29 | 支持 | `IFR_PRO26.txt` 第1行：2025年专业服务机器人全球出货近250,000台，同比增长24%。 | 包括物流、hospitality、清洁等，不是人形销量。 |
| C30 | 支持 | 同文件第10—13行：2025年约7,000台 full-size humanoids，140 cm以上，面向商业与专业用途且超出 R&D 和娱乐口径。 | 每次与智元2万或 Figure 350 并列都保留“年度销量、全尺寸、140 cm以上、用途口径”。 |
| C31 | 支持 | 同文件第12—13行：当前应用多仍专业化且常需遥操作；安全、训练维护成本和商业案例限制普及。 | 是 IFR 对行业总体评价，不代表每台机器人都需持续遥操作；影片应要求具体项目披露介入数据。 |
| C32 | 支持 | `TOYOTA_LBM23.txt` 第275、283—294行：发布日期2023-09-19，已用 Diffusion Policy 教会超过60种技能，可由几十次示范部署新行为。 | 必须在正文/画面标“2023年研究”，不能作为2026年新部署。原定的后续数百/1,000种是目标，不可写成已完成。 |
| C33 | 支持 | `CASS_EMBODIED.txt` 第47行逐字支持2025年首次写入政府工作报告、2026年“十五五”规划纲要继续布局。 | 来源为中国社科院转载的跨学科讨论，不是本地所存政策原件；作为政策背景，不推出商业结果。 |
| C34 | 支持 | 同文件第53行：稳定复现、持续商业订单和单位经济性闭环的场景仍有限，并讨论技术经济时滞。 | 是研究机构讨论中的评价，不是对每家公司或全部场景的量化普查。 |
| C35 | 支持 | `BEIJING_ETHICS.txt` 第22、28—30行：北京日报转述《指引》，要求人类主导、有效监督、授权、可中止及控制权切换。 | 本地证据是政府网站转载报道而非《指引》原文；引用时写“北京日报转述《指引》”更严谨。画面保留接管和停止是创作要求，不等于所有产品已具备。 |
| C36 | 限定后支持 | `XINHUA_WORK.txt` 第17行：何小鹏说“我国当前大部分**人形机器人**属于软件规则控制的类型”，并谈到自主决策、运动控制体系、泛化和商业落地。 | C36 主句漏掉“人形”，会扩大为所有机器人。改回“国内多数人形机器人”；整条始终标为个人/行业代表观点，而非量化行业统计。 |

## 三、专题问题

### 3.1 国内外比较框架

**通过的部分：**

- 没有缩成中美两极。`02_international.md` 单列欧洲与日本，包含 Mercedes/BMW、Toyota、德国和日本安装量及密度；日本 Toyota 的2023年研究也没有被直接写成2026年部署。
- 没有简单重复“美国只会软件、中国只会硬件”。Figure BotQ、现场服务和智元 Genie Studio/Worken 被用于反向纠偏。
- 工业机器人安装量、运行密度、人形销量、公司累计产量和交付已大多分开；IFR 数据被用作工业基础，而非直接证明具身模型排名。
- 企业宣传基本标明来源类型。Apollo、Figure、智元和优必选的指标没有被写成第三方验收；BMW 是客户官方来源，GXO 表态由行业媒体引述，也不是审计报告。

**需要收窄的部分：**

- `research.md` 的“美国……强”“中国……强”和 dossier 的“美国……有优势”仍是国家层面的概括，而证据是选择性企业案例，不是统一基准或完整国家样本。建议改成“本研究样本显示，美国企业在这些模型/平台环节有代表性布局，中国企业在制造与多场景复制上提供了较多案例”。保留比较，但不把企业样本升级为确定的国家排名。
- 欧洲“工业集成、安全话语权较强”、日本“精密制造强”属于分析判断，不能仅由密度或单一 Toyota 案例完成因果证明。可保留为编辑判断，但不要写成由 IFR 数据直接推出的技术因果。
- Toyota 超过60种技能发生于2023年。`claims.json` 虽标了年份，正文和素材条目也应显式标年份，防止剪辑后变成“2026年最新部署”。

### 3.2 未来3—5年、产量/部署与自主性

- `05_future_safety.md` 使用情景 A/B/C，而非确定年份和点预测，属于可证伪的编辑判断；“概率相对最高”没有数据化概率，不应在后续台词中改成百分比或确定预言。
- 当前证据支持“限定工业/商业任务优先”的审慎判断，但不足以证明未来3—5年必然扩张。跨任务复制仍须由新场景部署时间、监督成本、失败恢复和单位成本验证；家庭通用保持怀疑是合适的。
- VLA、世界模型、传统控制、仿真和现实已分开；遥操作训练数据、人员监督、人工接管和自主小时也没有混写。后续不得把 Figure 仿真到现实的楼梯控制示例外推为所有任务都消除 sim-to-real gap。
- Worken 只组合活跃机器人、自主小时和产出效率，不是成本或 ROI 公式。研究包另加人工介入与全生命周期成本，处理正确。
- **GXO 是当前最明显的部署时态问题。** 原文是扩展协议、计划向两个仓库 rollout、预计2027年初开始部署 Digit 4；研究包多处“扩大部署/更多站点部署/已开始扩大部署”会让观众以为新增站点已经运行，必须改成“宣布扩大合作，计划2027年初部署”。
- Figure 350、智元2万和 IFR 7,000 的现有口径区分基本正确；后续脚本仍须防止把累计交付、累计产量和年度销量排成同一张无注释排行榜。

### 3.3 视听真实性与素材链接

- `assets/index.md` 开头明确“未下载、未清权、未认定可直接商用”，`research.md` 与 `06_media.md` 也一致；**没有把视频存在写成已下载、已清权或可商用，此项通过。**
- 本次用本地结果文件逐条匹配了 A01—A07、B01—B09、C01—C06 的 URL，均能在本地抓取/检索记录中找到对应记录；这只证明“本地记录过该 URL”，不证明本次联网可达、文件已下载、视频内容符合标题或获得许可。
- A03 的 `context_results.json` 对文章记录了两张图片且 `videos: []`，所以“文章有图/视频，待核”中的视频存在性仍未确认。应改成“已确认文章图片；视频与拟用时间段待核”。
- `media_results.json` 对 YouTube 候选提供标题、频道、播放量等检索元数据，但 `upload_date` 均为 null，也没有本地媒体文件或逐帧内容证据。不得据此声称已看过完整视频、存在某段动作或已确认未剪辑。
- Toyota 原文第416行明确：材料仅限 editorial use，禁止广告、营销或其他商业用途，且不得除裁切外修改。B06 不能只保留泛化的“待核”，应在素材台账中单列该限制；它与索引的“未认定可商用”一致，但进片前必须专门处理。
- AI/Seedance 仅作人物、机制、遥操作、世界模型和未来情景，且标“示意/AI重建”，真实品牌与实测数据不得贴到虚构机器人上；现有规则充分，后续静帧和动态审查仍需执行。

## 四、必改项（精确到文件与原文片段）

1. **修正 IFR 增长周期。**  
   文件：`research/angles/03_china.md`。  
   原文：“中国机器人密度为193台/万人，虽同比增长147%……”  
   改为：“中国机器人密度为193台/万人，**2020—2025年累计增长147%**……”  
   依据：`IFR_DENSITY.txt` 第19行。

2. **把 GXO 新站点恢复为计划/协议，不写成已完成部署。**  
   - `research.md`：“GXO扩大部署，同时承认尚未实现人形ROI” → “GXO宣布扩大 Digit 合作并计划新增站点，同时承认尚未实现人形ROI”。  
   - `research/dossier.md`：“GXO扩大Digit部署但明确尚未实现人形ROI” → “GXO宣布扩大 Digit 合作、计划新增站点，但明确尚未实现人形ROI”。  
   - `research/angles/02_international.md`：“扩展到更多站点” → “宣布扩至更多站点，预计2027年初开始部署”。  
   - `research/angles/04_deployment_economics.md`：“更多站点部署” → “已签扩展协议，计划2027年初在新站点部署”；“真实客户已开始扩大部署” → “真实客户已宣布扩大合作与后续部署计划”。  
   - 同文件：“GXO尚未宣布人形ROI” → “GXO明确表示尚未实现人形ROI”，避免把“未宣布”误作“未实现”。  
   依据：`AGILITY_GXO26.txt` 第35、108—116行。

3. **修正65,000小时的归属。**  
   - `claims.json` C11：“Agility称Digit真实世界运营超过65,000小时” → “Agility称其公司累计真实世界运营超过65,000小时”。  
   - `research/angles/04_deployment_economics.md` 表格：“超过65,000小时真实运营” → “Agility称公司累计真实世界运营超过65,000小时”。  
   保留“真实运营不等于全自主，也未披露其中 Digit/GXO 的分配”。依据：`AGILITY_GXO26.txt` 第40行。

4. **修正 C01 的证据绑定。**  
   文件：`claims.json` C01。  
   当前 Google quote 只是“learn faster for the real world”，不证明完整定义。保留“本期编辑定义”并换用本地 CASS 第56行的“感知环境、形成决策并实施动作”作为证据，或删除当前引语与完整定义之间的直接证明关系；不要让引号看似覆盖传感器、执行器和反馈全链条。

5. **补回 C36 的“人形”限定。**  
   文件：`claims.json` C36。  
   原文：“国内多数机器人仍以软件规则控制为主” → “国内多数人形机器人仍以软件规则控制为主”。  
   依据：`XINHUA_WORK.txt` 第17行；继续标为何小鹏观点，不作行业量化结论。

6. **统一换电时间措辞。**  
   文件：`claims.json` C17、`research/angles/03_china.md`、`research/angles/04_deployment_economics.md`。  
   “约3分钟内/约3分钟自主换电”统一为“**3分钟内自主换电**”；不改成“每次实测均为3分钟”，也不扩展成任务自主。依据：`UBTECH_S2.txt` 第17行。

7. **把 Toyota 的历史日期写进叙事与素材条目。**  
   文件：`research.md` 的“Toyota的示范学习”、`research/angles/02_international.md` 的 Toyota 段、`assets/index.md` B06。  
   分别写成“Toyota在2023年公布的示范学习研究”“Toyota Research Institute 2023年的 Diffusion Policy 研究”“Toyota 2023年教机器人新行为研究”。不能把当时的数百/1,000种目标写成已实现。

## 五、建议项

1. **收窄国家能力措辞。** `research.md` 第11—13、28—30行和 `research/dossier.md` 国内外证据矩阵，将“某国强/有优势”改为“本研究样本中的代表性布局/案例”，避免企业样本被当成国家统一排行榜；保留日本、欧洲与跨美欧亚合作。
2. **把数量口径再写白话一点。** 在 Figure 350 附近补“含内部研发与数采分配，不等于客户活跃机队”；在智元2万附近补“智元全产品组合累计产量，不限全尺寸人形”；IFR 7,000 始终保留“2025年度、140 cm以上、商业与专业用途销量”。
3. **A03 改素材状态。** `assets/index.md` A03 的“文章有图/视频，待核”改为“本地已确认文章图片；视频、拟用时间段和许可待核”。
4. **B06 单列权利限制。** `assets/index.md` B06 权利状态由泛化“待核”细化为“Toyota 页面注明 editorial use only，禁广告/营销/其他商业用途；具体使用方式待权利审核”。
5. **YouTube 候选不得只凭标题写画面。** 正式分镜前核对完整播放内容、发布日期、作者/频道、时间段、剪辑情况、是否含失败与人工介入，并写入 `media_ledger.json`；目前检索元数据不能替代这些验收。
6. **保持对成功率和运营的追问。** Apollo 96%、智元99.9%、Digit 任务量和 Agility 运营小时均缺完整介入/失败/成本口径，后续台词不能把“真实进步”改写成“已经普遍回本”。

## 六、输入绑定

### 6.1 实际读取的研究包文件

- `.audit/adhoc_agents/2026-12-19/embodied-robotics/factcheck/prompt.md`
- `edu_videos/tansuo/t42_embodied_robotics/research.md`
- `edu_videos/tansuo/t42_embodied_robotics/research/dossier.md`
- `edu_videos/tansuo/t42_embodied_robotics/claims.json`
- `edu_videos/tansuo/t42_embodied_robotics/assets/index.md`
- `edu_videos/tansuo/t42_embodied_robotics/research/angles/01_technology.md`
- `edu_videos/tansuo/t42_embodied_robotics/research/angles/02_international.md`
- `edu_videos/tansuo/t42_embodied_robotics/research/angles/03_china.md`
- `edu_videos/tansuo/t42_embodied_robotics/research/angles/04_deployment_economics.md`
- `edu_videos/tansuo/t42_embodied_robotics/research/angles/05_future_safety.md`
- `edu_videos/tansuo/t42_embodied_robotics/research/angles/06_media.md`

### 6.2 实际读取的本地原始网页文本

以下均位于 `.audit/adhoc_agents/2026-12-19/embodied-robotics/`：

- `latest_raw/GOOGLE_ROBOTICS25.txt`
- `latest_raw/FIGURE_RAMP.txt`
- `latest_raw/NVIDIA_PHYSICAL26.txt`
- `latest_raw/IFR_SERVICE26.txt`
- `latest_raw/IFR_PRO26.txt`
- `latest_raw/AGIBOT_RETAIL.txt`
- `latest_raw/AGIBOT_STUDIO.txt`
- `official_raw/FIGURE_HELIX.txt`
- `official_raw/PI_PI05.txt`
- `official_raw/UBTECH_S2.txt`
- `official_raw/UNITREE_R1.txt`
- `official_raw/UNITREE_G1.txt`
- `official_raw/UNITREE_H2.txt`
- `official_raw/X_HUMANOID.txt`
- `context_raw/BMW_FIGURE03.txt`
- `context_raw/AGILITY_GXO26.txt`
- `context_raw/AGIBOT_WORKEN_OFFICIAL.txt`
- `context_raw/IFR_FIVE_MILLION.txt`
- `context_raw/IFR_DENSITY.txt`
- `context_raw/TOYOTA_LBM23.txt`
- `context_raw/CASS_EMBODIED.txt`
- `context_raw/BEIJING_ETHICS.txt`
- `context_raw/XINHUA_WORK.txt`

### 6.3 实际读取/程序化只读汇总的结果与检索记录

- `official_results.json`
- `latest_results.json`
- `context_results.json`
- `extra_results.json`
- `media_results.json`
- `search_log.jsonl`
- `latest_search_log.jsonl`
- `context_search_log.jsonl`
- `extra_search_log.jsonl`
- `worken_search_log.jsonl`
- `media_search_log.jsonl`

结果文件用于核对 URL、HTTP 抓取状态、原始文本路径、已记录的图片/视频和 YouTube 检索元数据；素材 URL 另以本地只读脚本逐项匹配上述结果记录。未执行任何网络请求。

### 6.4 SHA256

| 文件 | SHA256 |
|---|---|
| `claims.json` | `ccb49b39c708212b1041eb1e1a82c2d8d8b679bc5021854f60bcbea3334f7a21` |
| `research.md` | `12c52de66a97e50cc28644e0787fcf09aec6405a8ff189fc68063f20cf2bfe45` |
| `research/dossier.md` | `ff87c1be7052d6550e6695db3e2bff8bb218f43c938d76d25a434ac1ed2ac3b4` |

---

流程说明：本报告已独立完成。调用任务书未提供本人 `review_run.py tick` 的具体命令，因此未擅自猜测或执行 tick，也未要求作者代勾。
