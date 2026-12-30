# 《世界机器人发展：厂商、产品、真实进展与下一步》制作方案 · v3

**用户定案**：不要跳舞或表演式机器人；开场直接进入世界机器人发展、主要厂商、代表产品、真实 reference 图片/视频与研究进展。删除主持人情景引入，不用虚构实验室替代厂商现场。

**形式**：16:9研究型产业影像，林、凯双语旁白；一套画面，中英两版，约6分钟。6场24镜。画面主体是厂商官方图片、产品视频与工业现场；原创机制图只补模型、数据和任务闭环，持续标“原理示意/非实测”。

**核心问题**：世界机器人发展到哪一步？主要厂商分别做什么产品，哪些已经用于真实任务，下一步准备怎样扩大？

## 六场推进

|场|内容|代表厂商与产品|画面策略|
|---|---|---|---|
|S1 世界机器人产业地图|工业机械臂、移动机器人、人形机器人与模型平台正在汇合；直接列出全球主要玩家|整机：Tesla、Figure、Agility、Apptronik、Boston Dynamics、Unitree、优必选、智元、小鹏；工业：ABB、KUKA、FANUC、PAL；平台：NVIDIA、Google DeepMind、Physical Intelligence|ABB工业现场、Agility Digit、Figure BotQ、NVIDIA生态；无跳舞、无主持人重复人物|
|S2 美国厂商：产品与部署|看产品、真实任务和下一步，不做“美国软件强”的概括|Figure 03/Helix/BotQ；Agility Digit；Apptronik Apollo 2；Boston Dynamics Atlas；Tesla Optimus|Figure官方产品与BotQ、Digit官方形象、Google/Apollo、Boston Atlas；真实数字限定任务与口径|
|S3 中国厂商：产品线与落地|产品线和场景扩展很快，但交付不等于有效自主工作|Unitree R1/G1/H2；优必选Walker S2；智元A2/X2/G2；小鹏IRON；EngineAI T800|全部换为厂商官方reference图；门店、换电、制造基地等视频挂官方来源|
|S4 欧洲、日本与工业自动化|人形不是唯一答案；工业集成、精密操作、可靠性与安全是另一条主线|ABB、KUKA、FANUC、PAL Robotics、Toyota|ABB、KUKA官方/报道图；工业现场与模型平台交叉；不把平台合作写成已普遍部署|
|S5 研究到底进展到哪里|VLA、全身控制、精细操作、仿真与真实数据进步明显；新场景和失败恢复仍未解决|Google Gemini Robotics、Figure Helix、Physical Intelligence π系列、NVIDIA Isaac/GR00T/Cosmos|Google、NVIDIA官方研究图和视频；机制图仅作辅助，不伪造实测|
|S6 下一步宏伟计划与验证|2027成为多个出货/量产目标节点；扩产之后仍要用有效工作和客户结果验证|Figure扩BotQ；Agility扩站点；Apptronik扩Apollo；Boston扩大Atlas训练；Tesla/小鹏2027目标；智元强调有效工作|真实计划与愿景分色；结尾只留有效自主小时、合格任务全成本、复购扩点三个指标|

## 视觉与来源规则

- 本期以**真实厂商reference为主**，不是以主持人示意图为主。24镜使用16张经目检的官方/发布方图片，位于 `assets/references/`；红毯、舞台和错配图片已标为rejected。
- 每张图片保留来源页、原图URL、SHA和使用状态；当前全部是 `reference_preview_only / pending_clearance`，不能直接视为正式成片清权。
- 分镜为每个产品挂官方视频或发布页；视频仍需完整观看、选定时间段、记录动作/介入和许可，未核前不得声称可直接商用。
- 删除旧 `s2/s4/s5` 的重复主持人画面；旧图不再进入预览或分镜。机器人成队出现若是厂商真实产品图，不属于人物重复bug。
- 不用PPT式20家公司名录占满整片；正片按产品和任务讲，完整20家公司表放 `research/competitors.md`。

## 事实边界

- Figure累计350台包括研发、数采与商业开发，不等于350个客户部署。
- Digit超过10万料箱是任务量；GXO尚未实现人形ROI是客户个案，不能外推全行业。
- Apollo 2的96%只限定奔驰配料proof-of-concept；Tesla/小鹏2027均为目标。
- 优必选自主换电减少充电停机，不等于任务无需接管；TI产线合作仍需核实际投产规模。
- EngineAI首批交付不等于现场任务跑顺；Unitree科研/表演/开发平台不等于工业部署。
- 工业机器人、平台模型与人形整机不放在同一销量榜；产能、产量、交付、部署、自主小时与ROI严格分开。

## 出片状态

v3讲稿、分镜和reference预览替换v2；v2音频不再代表当前版本。中英文新音频须重新生成并由用户听审。真实视频完整内容/许可、独立事实复核、九项清单和Seedance出片仍分别验收，不因图片已下载而提前放行。
