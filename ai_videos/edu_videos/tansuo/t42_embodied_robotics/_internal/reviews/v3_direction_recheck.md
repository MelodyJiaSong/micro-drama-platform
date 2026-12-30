• 我会逐项对照当前中英文脚本、分镜、参考清单和四张图，按原严重级别复核。

• 当前版本已替换四张关键图片；我再定位上一轮审查原文，确保 4 项 major、6 项 minor 与整改项一一对应。

• 主要整改项已能在当前分镜中对应到；我最后核对素材数量、目检字段及旧审查提到的 `beats.md`，避免只修分镜而留下清单矛盾。

• # v3 整改复核结论

  **pass。原 4 项 major、6 项 minor 均已解决，未发现新增问题。**

  | 级别 | 当前剩余 |
  |---|---:|
  | critical | **0** |
  | major | **0** |
  | minor | **0** |

  ## 4 项 major

  | 原问题 | 复核结果 | 当前证据 |
  |---|---|---|
  | **Major 1：R16 厂商错配** | **已解决** | R16 改用 `pal_tiago.jpg`，图中为 PAL 官方 TIAGo Pro 产品形象，来源也指向 PAL Robotics；不再使用 KUKA 图片。`storyboard/storyboard.json:535-564` |
  | **Major 2：R08 场景错误且缺少 Atlas** | **已解决** | `apollo_atlas.jpg` 左侧为 Mercedes-Benz Sindelfingen 现场的 Apollo 2 与料箱，右侧为有 Boston Dynamics 标识的 Atlas，底部分别标注身份。已替换原家庭演示图，并补齐 Atlas 与 Boston 来源。`storyboard/storyboard.json:255-291`、`assets/references/references.json:355-371` |
  | **Major 3：Tesla、小鹏使用活动展示画面** | **已解决** | R09 改为带“Optimus Gen 2”字样的官方产品封面，并明确标注“非产线”；R13/R23 改为带 XPENG 标识的 IRON 官方产品视频封面，无观众、红毯或发布会挥手画面，并标注“非量产现场”。`storyboard/storyboard.json:294-325`、`:431-460`、`:783-812` |
  | **Major 4：KUKA 目标用途写成当前应用** | **已解决** | 中英文均改为“刚发布 AMP／has just launched AMP”，统一编排是目标，客户部署“还待披露／remain undisclosed”。`script.md:24`、`script.en.md:24` |

  ## 6 项 minor

  | 原问题 | 复核结果 | 当前证据 |
  |---|---|---|
  | **Minor 1：企业自报数字缺少归属** | **已解决** | 已分别加入“Google 披露”“Tesla 管理层称”“据媒体报道”“智元与 ASD 宣布”“EngineAI 发布称”；英文同步标明来源。`script.md:13-20`、`script.en.md:13-20` |
  | **Minor 2：π0.5 被笼统归为精细操作** | **已解决** | 现已单独表述为“重点验证机器人进入新家庭后的泛化能力”；Gemini Robotics 和 Helix 才并列强调精细操作与泛化。中英文一致。`script.md:30`、`script.en.md:30` |
  | **Minor 3：“这些厂商都在建工厂”覆盖过度** | **已解决** | 已改为“有的在扩产品和产能，有的在建产线、找场景”，不再把建厂归为所有厂商的共同事实。`script.md:21`、`script.en.md:21` |
  | **Minor 4：素材数量与目检状态不一致** | **已解决** | 实测当前分镜为 **24 镜、16 张不同图片**，与 `beats.md:22` 一致；16 张均已登记为 `success`，且带 `visual_review_passed` 状态，没有使用中的 `visual review required` 条目。两份脚本的 SHA 也与分镜记录一致。 |
  | **Minor 5：R03 图片来源页不一致** | **已解决** | R03 使用 `figure_botq.jpg`，图片页与视频来源均已改为 `ramping-figure-03-production`。`storyboard/storyboard.json:102-114` |
  | **Minor 6：Toyota 特殊权利限制未同步** | **已解决** | R17 已明确写入 `editorial use only` 及广告、营销和其他商业用途限制；素材索引同步标为 `editorial_only_commercial_use_restricted`。`storyboard/storyboard.json:597`、`assets/references/references.json:278-292` |

  ## 专项扫查

  - **跳舞／表演画面：未发现。** 当前四张替换图均为产品或工业现场资料；旧 Tesla 红毯、小鹏舞台图在索引中保持 `rejected / used_in_v3: false`，未进入当前分镜。
  - **重复人物：未发现。** 24 镜 `cast` 全部为空，没有旧主持人重复人物图。
  - **厂商错配：未发现。** R08 的 Apollo／Atlas、R09 的 Tesla、R13/R23 的 XPENG、R16 的 PAL 均已与各自台词和来源对应。
  - **中英文口径：一致。** 本轮涉及的发布方归属、目标／实际状态、π0.5 和分层表述均已同步。

  **最终判定：pass，适用于当前 v3 讲稿与静态 reference 预览。** reference 视频完整审核与许可待核不作为本轮预览 blocker；正式成片仍须逐镜清权，Toyota 素材还须取得适用于具体使用方式的授权。

