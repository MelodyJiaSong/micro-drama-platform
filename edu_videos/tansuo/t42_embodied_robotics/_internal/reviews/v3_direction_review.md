• 我会先核对 v3 的开场、人物去重和 24 镜素材标注，再逐项验证厂商、产品、数字、应用与公开目标，全程只读。

• 初读确认 v3 已改为产业开场，24 镜均标注“仅内部预览、权利待清”。接下来要核对图片与台词是否真正对应，尤其是 Apollo、Figure、Digit、智元和 2027 年目标。

• 本地核对发现一处明确错配：R16 讲 PAL Robotics，却调用 `kuka_amp.jpg`；已下载的 Boston Atlas 图则没有被任何镜头使用。我会继续看图，区分“代表性配图”与会误导观众的产品错配。

• 看图后又确认两点：R13/R23 使用小鹏发布会舞台挥手照片，R09 使用红毯活动照，均不能支撑生产或真实工作叙述；R08 的静态图也不是奔驰配料现场。现在核对原始发布内容和时间口径。

• 关键数字和 2027 年目标大多能与公开发布对应；主要问题集中在画面错配、发布会素材残留，以及把 KUKA 新平台的用途说成了当前应用。结论将是 conditional，而非事实整体失真。

• # v3 独立产业审查

  ## 1）是否直接回应用户

  **整体方向已直接回应，但尚未完全满足。**

  - **开场合格**：第一句即进入工业机械臂、移动机器人、人形机器人和模型平台，随后直接列厂商、产品、应用与计划，没有主持人情景引入。
  - **内容结构合格**：24 镜覆盖全球厂商、代表产品、真实应用、研究进展和下一步计划；2027 年均写成目标，没有写成既成结果。
  - **重复人物已修复**：24 镜 `cast` 全为空，旧主持人重复图未进入当前分镜。厂商照片中的成队机器人、真实操作员不属于重复人物问题。
  - **真实 reference 部分合格**：24 镜均有图片和来源页，但部分图片与产品、任务不对应；视频仍全部是待完整审核的候选。
  - **“不要表演式机器人”尚未完全满足**：小鹏发布会挥手照片使用两次，Tesla 使用红毯首映活动照片，仍带有明显表演、活动展示性质。

  ## 2）问题计数

  | 级别 | 数量 |
  |---|---:|
  | critical | **0** |
  | major | **4** |
  | minor | **6** |

  ## 3）逐条问题、原文与修复

  以下路径均相对本期目录。

  ### Major 1：R16 把 KUKA 图片用于 PAL Robotics

  - **原文**：“PAL Robotics 有 TIAGo、StockBot 和 TALOS……”  
    `script.md:25`
  - **实际画面**：`kuka_amp.jpg`，图中是 KUKA 机械臂和人员；`visual_source` 却指向 PAL。  
    `storyboard/storyboard.json:527-555`
  - **问题**：厂商、产品和图片直接错配。
  - **修复**：R16 换用 PAL 官方 TIAGo、StockBot 或 TALOS 图片/视频；现有 KUKA 图可移到讲 KUKA AMP 的 R15。

  ### Major 2：R08 没有展示台词所述任务，Atlas 完全缺失

  - **原文**：“Apollo 2 在奔驰验证汽车零部件配料，特定任务成功率 96%；……Atlas 正在现代工厂学习零件排序。”  
    `script.md:13`
  - **实际画面**：只有 `google_apollo.jpg`，内容是 Apollo 家庭场景演示，并非奔驰配料；没有 Atlas 图片或 Boston 来源。  
    `storyboard/storyboard.json:255-284`
  - **问题**：静态图不能支撑 96% 所对应的任务，且已下载的 `boston_atlas.jpg` 未用于任何镜头。
  - **修复**：同镜使用 Google 页面中的**奔驰工厂 Apollo 2 配料片段**，再接 Boston 官方 RMAC/Atlas 素材；至少采用双画面，避免把家庭演示当成奔驰任务证据。

  ### Major 3：Tesla、小鹏仍使用活动展示画面

  - **原文与画面**：
    - R09 讲“已开始早期生产”，配图却是 **Disney《Tron: Ares》首映红毯照片**。`storyboard/storyboard.json:287-315`
    - R13、R23 讲小鹏量产目标，配图是**发布会舞台挥手、观众举手机**。`storyboard/storyboard.json:423-452`、`storyboard/storyboard.json:774-803`
  - **问题**：与用户要求的工作、产品和产业证据导向不符，也不能支撑生产或量产叙述。
  - **修复**：换官方产品近景、生产线或真实任务资料。若只有发布会素材，应选无舞台表演的产品图，并标注“产品发布资料，非生产/部署现场”。

  ### Major 4：KUKA AMP 的目标用途被写成当前应用

  - **原文**：“KUKA 用 AMP 管理自动化和车队。”  
    `script.md:24`
  - **公开来源**：AMP 是 GTC 2026 发布的平台，原文是“will be our foundational technology layer”“designed to orchestrate”，没有给出客户已部署证据。[PlasticsToday 原文](https://www.plasticstoday.com/automation/kuka-amp-bridges-ai-and-physical-automation-for-real-world-production)
  - **修复建议**：
    > KUKA 发布 AMP，目标是用统一平台编排机器人、车队、工作站和数字孪生；实际客户部署仍待披露。
    
    英文 `script.en.md:24` 同步改为发布与目标口径。

  ### Minor 1：若干企业自报结果缺少发布方归属

  - **原文**：
    - “特定任务成功率 96%” `script.md:13`
    - “Tesla Optimus 已开始早期生产” `script.md:14`
    - “100 台 X2 已进入 100 家门店” `script.md:19`
    - “T800 已开始首批交付” `script.md:20`
    - “德州仪器计划把它引入半导体产线” `script.md:18`
  - **问题**：分别来自 Google、Tesla 管理层、智元/ASD、EngineAI 发布稿及媒体转述；数字本身基本有据，但无归属表述会让观众误以为是独立验收。TI 一项现有材料还是二手报道。
  - **修复**：分别加上“Google 披露”“Tesla 管理层称”“智元与 ASD 宣布”“EngineAI 发布称”“据媒体报道，TI 计划……”。中英文同步。

  ### Minor 2：π0.5 被笼统归入“提高精细操作”

  - **原文**：“Gemini Robotics、……Helix、Physical Intelligence 的 π 系列，都在提高泛化和精细操作。”  
    `script.md:30`
  - **问题**：π0.5 原文明确说其重点是新环境泛化，“goal is not … exhibit high dexterity”。[π0.5 研究页](https://www.pi.website/blog/pi05)
  - **修复建议**：
    > Gemini Robotics 和 Helix 强调精细操作与泛化；Physical Intelligence 的 π0.5 重点验证机器人进入新家庭后的泛化能力。

  ### Minor 3：“这些厂商都在建工厂”覆盖过度

  - **原文**：“这些厂商都在扩产品、建工厂、找场景。”  
    `script.md:21`
  - **问题**：现有对比表不能证明点名的每一家都在建工厂。
  - **修复建议**：
    > 这些厂商有的在扩产品和产能，有的在建产线、找场景。

  ### Minor 4：素材数量和目检状态不一致

  - `beats.md:22` 写“已下载 14 张”，实际清单有 **17 张**，24 镜使用其中 **16 张**。
  - `storyboard.json:12` 写“已下载并目检”，但 `assets/references/references.json:16` 等条目仍为“visual review required”。
  - **修复**：统一为实际数量和同一审核状态；不能在分镜宣称已目检，而清单仍保留待目检。

  ### Minor 5：R03 图片来源页与图片身份不一致

  - **实际引用**：图片为 `figure_botq.jpg`，来源页却写 `introducing-figure-03`。  
    `storyboard/storyboard.json:102-114`
  - **修复**：若保留 BotQ 群像，来源改为 `ramping-figure-03-production`；若保留当前来源页，则改用 `figure03.jpg`。

  ### Minor 6：Toyota 的特殊权利限制未同步到 R17

  - 素材索引已注明 Toyota 页面为 **editorial use only**，禁止广告、营销及其他商业用途；R17 只有通用 `pending_clearance`。
  - **修复**：把该限制写入 R17 权利备注；未取得适用授权前，不以通用“待清权”处理其商业成片使用。

  ### 已核验、可保留的事实主干

  - **Figure 350+**：确为累计交付，且官方明确分配到内部研发、数采、家务和商业用例开发；讲稿的限定准确。[Figure 官方](https://www.figure.ai/news/ramping-figure-03-production)
  - **Apollo 2 的 96%**：确为 Mercedes-Benz 真实产线 proof-of-concept 中的汽车零部件配料成功率，不能外推为所有任务。[Google DeepMind](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/)
  - **Digit 10 万料箱、扩站点与 ROI**：三个口径均有公开依据；新增站点是 2027 年计划，ROI 尚未实现是 GXO 管理层原话。[GXO](https://gxo.com/news_article/gxo-and-agility-robotics-expand-partnership-to-accelerate-deployment-of-humanoids-in-u-s-operations/) · [FreightWaves](https://www.freightwaves.com/news/north-america-becomes-gxos-fastest-growing-market-in-q2-topping-782m)
  - **智元 100 家门店及人工分工**：与官方发布一致。[AGIBOT](https://agibot.com/news/newsroom/post-124)
  - **Tesla、小鹏 2027**：均已正确写为出货/量产目标；小鹏官方更具体地称计划 2027 年 1 月开始量产。[Tesla 报道](https://www.manufacturingdive.com/news/tesla-begins-optimus-humanoid-production-california-shipments-2027/872864/) · [XPENG 官方](https://www.xpeng.com/news/01a22a694384a1e838d68a02a211027c)
  - **Boston Atlas**：当前是零部件物流与排序训练，扩大训练及 2027 年迁入更大设施属于公开计划；没有写成当前已做装配，处理正确。[Boston Dynamics](https://bostondynamics.com/news/boston-dynamics-opens-robotics-metaplant-application-center-to-train-humanoid-robots-for-manufacturing-tasks/)
  - 研究档案中的 IFR 工业机器人安装量、机器人密度及约 7,000 台全尺寸人形销量，与对应 IFR 页面相符，且没有把不同口径混成同一销量榜。

  ## 4）24 镜 reference 使用与权利边界

  - **数量与状态**：24 镜齐全，使用 16 张不同图片；24/24 图片均为 `reference_preview_only / pending_clearance`，24/24 视频均为 `candidate_not_fully_reviewed / pending_clearance`。
  - **内部预览边界清楚**：文件明确说明已下载不等于可商用，视频还须完整观看、选定时间段、记录动作/介入并取得许可。
  - **正式使用权尚未取得**：当前不能据此放行商业成片；Toyota 的 editorial-only 限制还需单独处理。
  - **画面证据仍需修订**：R08、R09、R13、R16、R23 存在上述错配或活动展示问题。
  - 本次实际查看了 17 张本地图片并核对来源网页；**24 镜所挂视频尚未完整观看，因此不对视频动作、剪辑、介入程度或实际授权作通过结论**。

  ## 5）结论

  **conditional。**

  讲稿的产业事实主干和数字限定总体可靠，没有发现需要判 critical 的虚构数字或公开目标错写为既成成果。修复 4 项 major 后，讲稿与静态分镜可通过本轮审查；6 项 minor 建议同轮处理。

  正式成片仍须完成逐镜视频审核和清权，尤其不能用当前红毯、发布会或通用产品图代替真实生产、部署证据。

