# Final spec — ai_video_management

## 游戏逐场取材（follow-up 464、465、467、470）

采集方按剧内规范交付原始实录和有来源时码的批次清单。使用者在剧导航进入素材库，每次审一个游戏场景。固定链接可恢复场景、类别和选中的素材。页面展示场界与停点，独立展示取景参考、现用素材和已替换的旧版。允许按类别、人物、台词或补采标记查找，支持放大图片、逐页核字、播放视频和原声、查看来源及下载原件。

本机目录中每场只追加新批次。导入先校验场号、文件边界、媒体和字段，按类检查重复内容。按人物分别统计正、侧、背，保留实际斜向和缺向说明。可要求单件或整场补采，记录理由，并将问题同步到复制给采集会话的交接单。替换要明确关联到有效旧件，保留原件和原顺序。保留单件不会自动通过整场。未解决的缺项、文件异常或补采意见阻止通过。通过后留在本场，由用户决定是否继续。

此入口由剧显式开启，属于调研。逐场审阅不改变剧集制作状态、审查结论或游戏存档。

默认定位最早尚未通过的场。剧内索引可用 `preview_scene` 点名紧邻的一场。只有前一场已完整入库且待审时才打开相邻场的预采和预览，不能连续越过两场。页面与写入端都按顺序控制整场通过，前场未通过时保留本场补采和单件标记。不同勘景批次的时码分别对应本批原片，不能拿支线时间去定位主线。

多场试剪里，素材库进入故事板、声音排练和有声试片时定位本场。指定场内镜号时从该镜开始，排练与剪辑分别按自己的时间轴定位。重复镜号按场区分，反馈文本同时保留场名、镜号和本次画面出现的时刻。单场试片继续使用原标签。

左栏展示关卡、地点、场景、类别及人物筛选。当前场可从原件或动作关键帧回看整段实录，时间取采集时码减去对应实录的起点。材料的图像和视频尺寸由文件读取。按需提供场内 `continuity.json`，校验登记批次、动作引用、原片时段、关键帧顺序和文件指纹。对照数据损坏时提示并停用对照，原批次可继续查看。对照图不占用收件数。

试片和故事板可与游戏原件双向定位。音频预览可进入 `<集>/previews/<版本>`，以 `kind: "storyboard"` 声明有声试片。场、镜、镜中静帧和字幕统一使用音轨上的绝对秒数。多条混音切换时保持当前时间与播放状态，支持全屏、字幕、左右切镜和窄屏时间线。网页意见按试片版本和每次画面出现的时刻暂存，允许跳回并导出文本。下载仅使用当前版本下列出的 ZIP 文件。原有剧集、教学片和普通对白预览沿用原模式。此处不渲染视频，不写入制作或审阅结论。

## 逐场人物试镜（follow-up 468、469）

素材库按剧和场号读取独立的试镜清单，将人物试镜和角色筛选放在当前游戏场景的左栏。页头显示试镜轮次和当前筛选范围的试镜照张数，试片定妆仅作对照，不计入张数。提供编号、大图、双图对照、试片定妆和游戏人物回看。每个角色在同一组内只选一张。意向只存于使用者的浏览器，按版本、编号和文件指纹恢复，可复制给制作会话。清单或候选有误时提示异常，原始游戏素材与试片仍可访问。候选不参与游戏素材的计数、批次、审核与正式定妆。

## 媒体服务中文文件（follow-up 466）

HTTP 客户端为服务返回的文件地址做路径编码，保留既有转义、查询参数和分隔符。已完成任务即使首次下载失败也可沿用原任务号取回，避免重复生成。

## Eval Suite 与首个 Test Case（follow-up 447，澄清446）

- follow-up 549 收紧[公共用例的通用性复核](../../../../projects/ai_video_management/README.md#公共用例的通用性复核follow-up-549)。以实际判据跨作品仍然成立为准。项目特定的叙事、导演偏好和固定脚本参数退出公共目录，冻结历史只读。新用例和改版须有匹配本版的通用性复核。过往编号和入口要求仅适用于仍在用的命题。

- follow-up 540–542 将通用命题与样本绑定分开。每条命题有唯一永久 ID、直达地址和一个主测对象。目录按对象分组。定义无需了解原剧，样本背景按需展开。同一材料的不同任务分别定位，旧链接继续可用。Prompt 只看文字，图片只看画面或可核对的画面审查意见，跨类型的独立判断须拆分。
- follow-up 543–545 更新为标准 v2。每个用例必须提供多维观察、证据、分档、权重、关键项和通过线。模型仅作必要的独立语义观察，Python 分开计分和裁决。页面简列规则，样本和执行结果分开。TC-0019 按原始道具清单核对数量和位置，并区分样本是否合格与验证器是否有效。
- follow-up 538 对存量及后续用例统一执行 [Test Case 统一准入标准 v2](../../../../projects/ai_video_management/README.md#test-case-统一准入标准-v2)。缺命题、可定位证据、期望、判据、正反例、边界或评分流程不得发布。重复、指纹失配和程序复跑不一致均阻断。工作区写入与新运行都须验证，失败记录不能直接复制入库。历史隔离只保留追溯能力。

- follow-up 535 将每条 Test Case 直接列在左栏，按缺陷命名。每例在 `ai_videos/_internal/eval_cases/<id>/` 自持所需输入、图像、规则及可下载副本。剧集路径只保留为溯源信息。不得通过软链接、硬链接或读取当前剧集文件代替副本。
- follow-up 536、537、539 要求用例对没有看过原作的人也完整可读。左栏和链接按通用问题命名，旧链接保留跳转。详情和离线说明先写任务、已知输入、角色关系与场景前提，再写可观察的问题、具体期望、逐项评分标准、通过条件与判定边界。原剧人名、集号和镜号不作为理解前提。样本中必须精确匹配的原文或代号另附解释。
- 图片要能支持旁边的描述。检查道具来源时应直接展示两份资料包中实际用于参考的道具图片。文字、时间轴与清单检查优先展示被核对的数据，场面示意单独折叠。每例 `guide.json` 保存完整说明，`case.zip` 随附相同内容、可阅读的 README 和本例材料，保留 Runner 原始输入包及历史指纹。判定用程序或人工须明确标识。
- 新增程序回归须以固定正负例验证，解压到仓库外并各复跑两次。用例声明适用范围，受控负例与原始缺陷分开标记。脚本仅判断可复算的条件，原有人工观察保持独立。每条回归有独立数据集和执行记录。当前制作输入另行复核，不能用冻结样本通过替代当集验收。

- follow-up 480 以 ST17 单帧检出为首例，将期望拆成逐项锚点、权重、关键项和引文证据。Test Case 只展示规则，Runner 与 Report 对照原文重评并独立显示分数、关键项、历史与可比版本。规则按案例冻结，未知不计总分，关键项未满分不得通过。语义评审不覆盖自动判定。

- 当前MVP按follow-up452收敛为Test Case、Runner、Report三入口，替代此前五模块导航。Expectation和案例评分标准归Test Case，通用grader保留为底层能力，被测配置与评分记录归每次运行。
- Dataset下提供「Test Case · 图片占比」条目，点击后右侧主面板直接并排展示「错误 / 正确」及简短原因，路径为 `/evals/dataset/image-proportion`。
- 当前只呈现图片占比这一例：左侧冻结原帧，右侧用同一素材作正确方向的构图示意，标为待用户确认；原生产预览不变。
- 图片占比规则仅适用于9:16竖屏内容画布，如1080×1920、360×640（follow-up454）。画布比例是评分的适用性前提，不以网页播放器或照片自身比例替代；其他画幅不套用本规则判定通过/失败。范围说明在案例目录和子页均可见，不改写历史冻结版本或评分。
- 第二个Test Case为素材性质提示（follow-up457/458），入口`/evals/dataset/no-material-labels`。规则适用所有画幅：正文图片/视频不得叠加真实发掘照片、真实拼合图、AI生成图等制作身份提示（含同义改写/其他位置）；只允许片头/片尾的独立提醒页，首尾正文镜头不豁免。普通知识标注、标题、台词和比例尺不按此类提示处理。
- 新案例以`previews/zh455ep01`的34秒实际视频为输入，定义唯一源为作品`_internal/eval_cases/no_material_labels_v1/case.json`；保留视频、预览描述、1/7/17秒原帧及SHA清单，六个边界样例区分正文与提醒页。任一确定正文命中即不合格，完整核验且仅合法例外才通过，材料或覆盖不足为待审。已知AI标签未在该片观察到，不补造命中；右侧移除提示行的网页构图只作示意。此轮只新增案例，不修视频、不产生运行/评分结果。
- 素材提示案例实际首轮验收（follow-up459）评测已有视频，不重新生成。独立上下文只收到规则、例外与均匀抽帧，不传已知负例锚点、旧报告或评分结果。任一确定正文违规足以FAIL；每秒取样无命中不能证明逐帧通过。观察原文、取样/原尺寸观看的区别、原帧和计数来源显式保留，未知费用和完整观看覆盖率保持null。
- 已导入的真实独立评分可经`assess_reviewed_evidence`/CLI `review`形成不可覆盖assessment；聚合不自造语义结论，需核验来源、当前trial输出和正文违规镜头计数。未评分待审、来源或计数失效为INVALID，原run历史不覆盖。新run的案例链接与文案按实际目标显示，不能套用旧图片占比V01规则；Report无run参数时选择API最新运行。
- Test Case目录及子页只展示案例输入、错对对比与验收标准，不读取run接口，不含运行ID、时间、测量结果、评分历史或执行结果链接（follow-up450）；页面只读，无配置、评分或执行表单。
- Runner左导航按北京时间YYYY-MM-DD分文件夹，新日期/运行在前，同名运行按ID区分；点击具体运行才读取其详情，首页不默认打开最新记录。直接链接与刷新绑定该ID，读取失败不得回退其他运行。实际运行与其grader重评严格区分，不用重评数量扩充运行列表（follow-up451）。
- 运行详情及Report以最新评分结论开场：醒目PASS/FAIL，其他状态显式PENDING/INVALID，接Summary和关键测量，再列评分依据、Observations、Measurements（follow-up453）。摘要原因来自评分记录，测量绑定assessment.evidence_id；历史通过不替代缺失的新评分。来源、运行配置/原始输出、评分规则/版本/历史默认折叠，精确测量原值仍可展开查看；不得把原样本质量结论混为流程评测结论。
- 验证三个入口、案例不读run、首个案例点击、图片实际加载、双列布局、日期分组/运行切换、报告绑定及无写请求。旧Target/Grader链接分别跳转Runner/案例定义。
- 首次审查检出eval（follow-up 448）：以单trial真实运行冻结任务，目标上下文不含作者反馈与oracle；另一独立上下文核验输出和证据。Report只读呈现该run结果、原图判断、评分项及证据，明确测试通过与样本合格的区别；不自动把待确认构图示意标成正例，不执行制作重放。

### 显式证据和首个MVP grader（follow-up 449）

- 每个run的observations与measurements先落不可覆盖记录，再供grader使用。observation保留源输出原文、镜头、JSON位置、观察者和未知/已知观察时刻；measurement记录数值/null、单位、实测/推导/未测、方法、公式、输入、源SHA、限制。事后补录显式标记，不伪造历史采集。
- 首次输出补录3条观察、10项测量。原文逐项覆盖、来源指纹及trial输出绑定均核对；缺失记录明确`not_recorded`，未测项不填0。自报看图覆盖与实际工具轨迹、几何比例与吸引力、墙钟时长与纯模型耗时必须区别。
- 第一版可执行grader限定V01与`image_dominance_insufficient`。重新核对照片矩形与原素材像素、面积公式；仅V11同类问题不能代替V01。原输出未报告V01则未通过；V01被提及但语义类型不明则待审；来源或测量冲突为记录失效；全项通过才通过。面积不作为全作品通用阈值。
- 新规则评分原输出，另存assessment及定义/实现SHA和源码快照，保留旧规则原结论；`target_rerun=false`，不冒充第二次模型运行。
- Test Case不依赖run；Runner详情读取被选run的冻结输入、Target实际配置、观察测量与来源、Grader规则/版本/结果及评分历史，Report显式绑定run显示结论；不增加前端写入表单（follow-up450–452）。
- 本例验证视觉审查的已知缺陷检出能力，不代表生成能力或整个视频流程验收。有效性来自固定题目、明确标准和真实证据，仍须通过认可正例及保留样本校准grader的误报/漏报，不把单负例通过率当通用可靠性。

Reader图片预览提供浅/深背景切换，透明素材可读且原媒体URL/像素不变；视频与PDF行为保持（follow-up421）。

热点模块二素材按两个卖点子目录展示，每项媒体有独立树叶与现有Reader预览入口（图片、视频、PDF）；未采用旧素材另列，不计正式素材。逐项预览检查应验证媒体真正加载，视频可播放及跳转，不能仅凭阅读页HTTP200判通过（edu_videos follow-up131）。

热点追踪左导航（follow-up 418、419）：对启用 `hotspot_tracking.json` 的系列，根为系列，第二层为 `YYYY-MM-DD`（新到旧），第三层固定三个模块。模块 1 直接展示当天唯一报告/JSON/JSONL，重复研究 consolidate + overwrite，URL 不变，不建时间批次目录；新模块 2 的每个选题独立保存于 `YYYY-MM-DD/02_topic/tNN_<slug>/`，展示研究、事实和素材；模块 3 独立位于同日 `03_production/tNN_<slug>/`，展示讲稿、制作、预览、成片与审查，绑定模块二输入散列。已有根目录各期无需搬迁，仍按明确日期登记投影，文件点击与媒体/预览 URL 使用原始路径。未登记/非法日期不能猜测或隐藏作品；其他教学系列的课程表/直接列期行为保持。符号链接、越界和排除目录仍不得展示。

创作导航（follow-up 380）：图片、视频、配音、音乐作为左侧「创作工作台」的四个子入口；页面不再显示创作类型 tabs。当前入口高亮，URL 保持 `?mode=`，切换保留已输入内容与结果。

## Follow-up 376 — 按创作能力组织的工作台（替代 373 / 375 的脚本目录 UI）

`/tools` 主界面只提供图片、视频、配音、音乐四类创作入口，左侧填写提示词、模型支持的参数，右侧展示当前任务状态、媒体与下载。导航不枚举内部脚本，不展示脚本数量、源码或 CLI 使用说明。切换类别保留本页输入和结果，刷新后的任务恢复通过原任务 ID 查询。各类型页提供持久历史、图片/视频/音频预览与下载、搜索和分页；历史来自已保存任务与产物，不重新生成。配音页提供统一原文音色试听库，按音色名或 ID 搜索，同名不同 ID 分别保留，显示批量完成数量。

复用现有生成接口：图片使用 Codex，视频使用 Seedance 2.5 480P 文生视频，配音提供文本朗读和全能配音纯文本，音乐使用 SeedMusic。仅展示已接通的参数，不提供未实现的素材上传、多模型切换。登录状态分为缓存存在与服务端验证；收费操作由人确认，视频与音乐提交前离线参数预览，修改参数使待提交预览失效；配音由一个明确标注积分的生成按钮授权，后台沿用 prepare/submit，前端自动查询同一任务最多 60 次，每次间隔 5 秒，完成后展示音频，异常或达到上限后保留原任务供恢复；超时与未知结果只查原任务，不自动重提。请求审计、Origin/Host 校验、下载路径限制与底层工具维护接口继续有效。验证使用模拟生成，不扣积分。

## Follow-up 369 — 当前会话单审与原生交接

当前规则覆盖 366 / 368 的固定 Kimi 运行时：审查单、单镜头 QC、教学台词审和专家任务书按当前会话选 Kimi 或 Codex，每项一个独立上下文。共用 resolver 只依据会话标记，不靠安装状态推断；显式 `--reviewer` / `--runner` 优先，识别冲突或缺失报错，无静默 fallback。新名册可声明单 a 位 `runner/model=auto`，新建时解析；未完成派单切换保留历史，已完成不得改写来源。教学台词审以本人 tick 和当前材料 / 报告指纹为完成依据，历史来源不重标。

`qc_review.py --review-run --native-handoff --item <id>` 只准备一项 Codex 原生 fresh-context 任务及派单审计，不调用 CLI、模型或 tick。协调者以 `fork_turns=none` 委派一位审稿人，实际代理 ID 与原始回复经 `dispatch --reply-file` 保存；由审稿人自行读材料、写本人报告 / work、执行本人 tick。未完成重派备份原报告，不伪称恢复旧线程；仍拒绝材料漂移、路径越界、已完成重审或双审单。权限是当前会话能力与任务契约，不宣称原生委派有额外 OS 隔离。

CLI `--resume-id` 只接受当前项最近实际 `thread.started` 的线程；调用启动失败无新线程时保留原绑定。Codex 正式任务权限 profile 只给仓库 / 工具安装目录读取、当前审查 / 临时任务 / 单项审计目录写入，禁止工具联网。不改全局权限、不复制可执行程序、不关闭 sandbox；为兼容旧用户权限配置，仅本次忽略冲突配置层并原样保留非权限模型 / 推理强度 / 服务档。2026-11-15 本机 MXC 文件读取 helper 缺 SYSTEMROOT，正式 shell 环境设置未修复 `exec/resume`，仍记录为运行时能力缺口；不得把 sandbox 命令探测通过当作完成独立审稿。

验收覆盖自动 / 显式运行时、历史来源、未完成切换与已完成拒改、教学本人 tick、原生交接无 CLI / 无代勾、权限范围、材料漂移 / 报告 SHA、失败停止队列。评分、盲审范围、收轮与人工批准不放宽。

## Follow-up 368 — 独立审查单恢复

`qc_review.py --review-run` 承载现有 `review_run` 的 Kimi 单审任务：每项独立空工作目录与新上下文，只给该项任务书；保留材料指纹与原报告校验，已审项目不重跑。报告写入和本人 `tick` 均由 Kimi 完成；协调执行器不能代勾。进程错误、超时、未自勾均记录为失败，不等于审过。最多并发三项，原始输出、任务与执行结果逐项保存到 `.audit/`。专用 agent 排除委派和收费服务工具；其读写/命令范围是显式任务契约，不宣称操作系统级隔离。原有单镜头 JSON 审稿入口与评分、收轮和人工确认规则不变。

## 地图通行研究增量 · follow-up 308

现有地图资产页面读取可选 navigation 清单。整图与16区使用同一原版坐标，在原图和数据地形重建图上同步开关静态禁行、树木保守占地、地形层变化、坡道候选及单位缓冲。两点直线路段检查只报告静态证据与32游戏单位方形余量，不自动寻路、不批准角色通过。所有机位保留本区约束，默认俯视与原图对照继续有效。出图审查结论绑定SHA；未通过或未配准的候选不替换现用机位，显示返工对照及来源说明。

## Follow-up 366 — Kimi / Codex 共用流程与管理

Kimi 与 Codex 共用 AGENTS/CONVENTIONS、skills、specs 和审计，均可作为主代理。MCP 由 `.agents/mcp.json` 唯一定义并生成两端项目配置；工作流目录收录两端配置及用户设置（只读脱敏）。管理页提示两者都可修改共用源。Claude 不再作为活跃入口或新任务执行器；历史来源保持不变。独立审稿继续使用 Kimi 单审。

## Follow-up 199 — 工作流覆盖与接续契约

工作流目录除模块/指南外，须索引制作模板、编译实现、工具声明默认值及执行规则；历史专用来源标历史，不自动加入三模块输入。覆盖页同时显示源可读性、稳定编号、分类可达性、共用文档现存引用未登记，以及平铺/系列剧已保存 run 的全局来源。静态 Python 投影包含函数与 CLI 默认值、嵌套常量、环境名称，不执行代码或取秘密值。局部输入继续在剧导航与冻结快照；外部隐藏上下文不能声称全部覆盖。接续维护要求在 AGENTS/CONVENTIONS 与共用 ai_video_workflow.md；UI仍只读，源正文不复制到代理私有入口。

Follow-up197：Seedance无配乐生成规则由compiler v3固定编译：保留本镜指定对白、自然环境声和动作声，禁止背景音乐或配乐，无对白镜声明没有人说话。key首行不变，声音规则位于key后及末尾；相同输入/版本确定性输出。旧编译版本标待更新，不改故事/分镜或自动确定版本；音轨须出片试听核对，新音乐流程另行设计。

**Follow-up196（2026-10-05）**：删除 legacy BGM 公共库、旧集 cue 文件、固定情绪分类、UI/API/自动创建与导入分支；旧 BGM 相关需求全部停用。新配乐流程从创作需求设计，不继承 bgm.md 契约或默认预设。历史规格/审计与独立音乐资产保留，通用音频处理工具继续供对白/响度等功能使用。

Run: ai_video_management-20260505-002710
Stage: 4 (spec compilation)
Inputs consumed: `revised_prompt.md`, `interview/qa.md`, `findings/dossier.md`, `findings/angle-{spec-driven-parallel-audit, ai-video-render-mode-design, regen-prompt-ai-video-semantics, ai-video-tree-and-detection}.md`

> **Follow-up 039 amendment (2026-05-13):** wherever this spec says `backend/`, read `apps/api/`. Wherever it says `frontend/`, read `apps/ui/`. Wherever it says `backend/libs/`, read `libs/{infrastructure,domain,application,common}/` per the DDD+CQRS layering in `.agents/references/project/development.md` §1–6. Wherever it says `backend/static/`, read `apps/api/static/`. HTTP routes, JSON request/response shapes, and externally observable behavior are unchanged. New blocker added at stage 5: cross-layer imports violating the dependency arrows defined in `development.md` §1.

## Goal

教学整集预览与导航（follow-up 416）：有场镜元数据的教学成片在播放器下提供 Scene 与场内 st 标签，左侧提供对应目录层级及镜头素材。场镜选择须跳到当前语言成片的对应时间，切换语言仍定位同一场镜；保留生产素材编号与磁盘引用。未知场镜的数据不补造编号。

Build an interactive viewer/editor SPA + FastAPI backend at `projects/ai_video_management/`, paralleling `projects/spec_driven/` for the **ai_video** half of the spec-driven workflow. The webapp visualizes and manages two trees side-by-side: `ai_videos/{name}/` (output artifacts — character bibles, Seedream立绘 prompts, style guides, scripts, shotlists, dual Kling+Seedance shot prompts, publish metadata) and `specs/ai_video/{name}/` (workflow trail — intake, interview, findings, final_specs, validation, changelog, follow_ups). It reuses spec_driven's security posture (Origin/Host gate, EXPOSED_TREE sandbox, RFC 7232 mtime concurrency, IPv4 loopback only) and pinning model (`<stage>/promoted.md` sidecars). It adds three ai_video-specific view modes (ShotPairView, ShotlistTableView, ImageRefView) and an ai_video-specific regen-scope axis (`scope=project | episode N | episodes M..N` for novels; shorts force `project`). It manages two cross-drama asset pools under `ai_videos/`: `_actors/` (face + body identity, follow-up 014+) and `_voices/` (auditory identity — follow-up 115; prompt-only, no external HTTP). Bound port: **8766** (parallels spec_driven's 8765 for simultaneous run).

## Out of scope

- Render-API integration with Kling / Seedance / Seedream (text-prompt management only; user runs render externally).
- **AI voice synthesis API calls** (ElevenLabs / MiniMax / CosyVoice / OpenAI TTS / etc.) — explicitly never (follow-up 115). The voice pool composes Chinese prompts locally and stores user-supplied audio samples; voice rendering is the user's manual external step. No real-time voice cloning, no in-browser TTS, no waveform visualization.
- Multi-tenant / multi-user; auth; WebSockets / SSE real-time collaboration; mobile-responsive layout.
- Storyboard horizontal-scroll view with auto-frame thumbnails (v2; needs externally rendered shot `.png` files).
- Cross-publish manager (one-click 抖音 / 视频号 metadata variants); English-language publish translation.
- Compare-two-ai_videos-projects diff view.
- File create / delete / upload through the webapp (explicitly never; same as spec_driven).
- Dark-mode chrome toggle (per `agent_refs/project/development.md` rule 1).
- File-system watcher / auto-refresh on filesystem mtime change (manual refresh + post-PUT auto-bump only).
- Polling for new `.png` files in `ref_images/` (manual refresh).

## Primary flows

The user is the sole actor — a creator running the pipeline manually. Webapp is a localhost productivity tool.

1. **Browse projects** — open `http://127.0.0.1:8766/`, see recursive sidebar with three sections: AI Videos / Specs / Context.
2. **View shot prompt as pair** — click any `prompts/shot{NN}_{kling|seedance}.md` → ShotPairView renders both files side-by-side with copy buttons.
3. **View shotlist as navigable table** — click any `shotlist.md` under `ai_videos/` → ShotlistTableView; each shot id in column 1 is a button that opens that shot's ShotPairView.
4. **Preview Seedream立绘 ref** — click `characters/ref_images/{role}_seedream.md` → ImageRefView; left pane shows prompt, right pane shows companion `.png` (or fallback message if not generated yet).
5. **Edit a file** — click "Edit" on any markdown view → `Editor` (textarea + save) → `PUT /api/file` with `If-Unmodified-Since` mtime; 409 → "file changed externally — Reload?".
6. **Pin an item** — on any qa.md / dossier / spec / strategy view, click pin → `POST /api/promote` writes to `<stage>/promoted.md`.
7. **Generate a regen prompt** — click "Generate regen prompt" on any stage → RegeneratePanel surfaces stage selector + scope toggle (gated on `sub_type === "novel"`) + INTERACTIVE/AUTONOMOUS mode → `POST /api/regen-prompt` returns assembled prompt → user copy-pastes into Claude Code CLI.
8. **Cross-tree jump** — when viewing a file under `ai_videos/{name}/`, sidebar shows "查看规格" link → click jumps to `specs/ai_video/{name}/`.

## Functional requirements

### Backend module layout

- **FR-1** Backend libs at `projects/ai_video_management/backend/libs/`: `repo_root.py`, `file_reader.py`, `file_writer.py`, `promotions.py`, `safe_resolve.py`, `exposed_tree.py`, `tree_walker.py`, `regen_prompt.py`, `stages.py`, `api_security.py`, `api.py`, `sub_type_lookup.py`, `media_renamer.py` (follow-up 007), `media_archiver.py` (follow-up 008), `downloads_importer.py` (follow-up 009), `actor_pool.py` + `casting.py` (follow-up 014), `main.py`. **No `render_views.py`** (view dispatch is purely client-side).
- **FR-2** `main.py` is ≤15 lines: argparse → call `api.create_app()` → `uvicorn.run(app, host="127.0.0.1", port=8766, timeout_graceful_shutdown=2)`. Default mode passes the `"libs.asgi:app"` import-string with `reload=True, reload_dirs=["libs"], timeout_graceful_shutdown=2` (follow-up 012 default + follow-up 037 timeout). The 2-second graceful-shutdown ceiling lets uvicorn reload / SIGINT force-close pending sync `def` requests (Kling 30–120s, frame extract 1–5s, import-from-downloads 5–20s) instead of waiting forever on `Waiting for connections to close`. **Follow-up 042 amendment**: `main.py` (after `parser.parse_args()`) and `libs/asgi.py` (after the standard imports) both call `libs.uvicorn_force_exit.install()`. That helper idempotently monkey-patches `uvicorn.Server.handle_exit` so the first shutdown signal — in addition to setting uvicorn's own `should_exit` — arms a daemon `threading.Timer((config.timeout_graceful_shutdown or 0) + 2.0, lambda: os._exit(0))`. uvicorn's normal graceful path still runs first; the watchdog is a hard-deadline backstop for the case where the Python interpreter cannot exit because non-daemon anyio threadpool threads are still blocked in long-running syscalls (Kling HTTP, `/api/media` range stream, ffmpeg subprocess). Total wall-clock from reload signal to process death is capped at ~4 s on both startup paths (`--reload` worker imports `libs.asgi:app` → install runs there; `--no-reload` calls install in `main.py` before `uvicorn.run`). The patch only touches `Server.handle_exit` + adds a boolean `_force_exit_installed` flag on `uvicorn.Server`; it does NOT modify `Server.config`, `Server.run`, or any endpoint.

### Bind + serve

- **FR-3** Backend binds **`127.0.0.1`** (IPv4 loopback) only. IPv6 (`[::1]`) and `0.0.0.0` are explicitly rejected.
- **FR-4** Default bound port: **8766** (parallels spec_driven's 8765 for simultaneous run).
- **FR-5** Single-process production mode: `make run-prod` builds the frontend bundle into `backend/static/` and serves SPA + API from one FastAPI process.
- **FR-6** Dev mode: backend on `127.0.0.1:8766`; Vite dev server on `127.0.0.1:5174` (parallels spec_driven's 5173). Vite proxy forwards `/api/*` to backend with `Origin` rewrite to `http://127.0.0.1:8766` (per spec_driven follow-up 006).

### EXPOSED_TREE membership

- **FR-7** EXPOSED_TREE includes exactly these 5 roots (recursive globs auto-pick subfolders):
  1. `ai_videos/**/*.{md,json,jsonl,yaml,yml,txt,png,jpg,mp3,wav,m4a}` <!-- Per follow-up 115: audio extensions added so voice-sample files under `ai_videos/_voices/voice_NNNN/` are reachable via `/api/media` and the voice grid playback affordance. Same `_EXCLUDED_DIRS` filter still applies. -->
  2. `research/**/*.{md,json,jsonl,yaml,yml,txt,png,jpg}` (added by follow-up 003 — free-form reference dumps; NOT spec-pipeline output)
  3. `specs/ai_video/**/*.{md,json,jsonl,yaml,yml,txt}`
  4. `CLAUDE.md`
  5. `.claude/{skills/agent_team/{SKILL.md, playbooks/*.md}, agent_refs/**/*.md}`
- **FR-8** `is_inside` predicate (port from `spec_driven/backend/libs/exposed_tree.py:65-92`): drop `projects/` from allowed top-level set; admit `ai_videos/` and `research/` (added by follow-up 003 — same `_EXCLUDED_DIRS` filter applies); tighten `specs/**` to `specs/ai_video/**`.

### Mutation surface

- **FR-9** Exactly 4 state-changing endpoints, no more: `PUT /api/file`, `POST /api/regen-prompt`, `POST /api/promote`, `DELETE /api/promote`. No file create / delete / upload endpoints. <!-- Per follow-up 001: regen-prompt + promote endpoints are dropped. Per follow-up 007: drama-scoped `POST /api/rename-media` added (rename-only, no create/delete/upload — see FR-9b). Per follow-up 008: per-file `POST /api/archive-media` + `POST /api/unarchive-media` added (rename-only via `Path.rename`; archive/ subfolder is auto-created on demand and auto-rmdir'd when emptied — see FR-9c / FR-9d). Per follow-up 009: drama-scoped `POST /api/import-from-downloads` added — moves recent Downloads media into the drama tree (first read from outside EXPOSED_TREE; source-side hardening per FR-9e); chains into MediaRenamer afterward. Per follow-up 011: batch multi-select archive / unarchive is a PURELY FRONTEND feature — loops the existing FR-9c / FR-9d endpoints serially with continue-on-error; NO new backend endpoint added. Per follow-up 014: `POST /api/actors/generate` + `POST /api/casting/assign` + `DELETE /api/casting/assign` added (see FR-9f / FR-9g / FR-9h); `POST /api/actors/generate` is the first endpoint that makes outbound HTTP calls (Kling text-to-image per follow-up 025). -->
- **FR-9b** (follow-up 007) `POST /api/rename-media` — drama-scoped batch rename for image+video files. Body `{path: "ai_videos/{drama}"}` (must resolve to an immediate child directory of `ai_videos/`). Recursively scans, renames each media file to `{immediate-parent-folder-name}.{ext}` (one file per ext) or `{name}{N}.{ext}` (multiple, lexicographic order, N starting at 1). Two-pass via temp names to avoid intra-folder collisions. Returns `{renamed:[{from,to}],skipped:[],errors:[{path,message}]}`. Origin/Host gate applies. No file create/delete/upload — rename only. <!-- Per follow-up 008: archive/ subfolder is NOT excluded from the recursive scan — files inside `archive/` are renamed under their parent ("archive") name, intentionally. -->
- **FR-9c** (follow-up 008) `POST /api/archive-media` — per-file move into a same-folder `archive/` subfolder. Body `{path: "ai_videos/.../<file>.<ext>"}` (must resolve to a media file inside the EXPOSED_TREE sandbox; ext ∈ MEDIA_EXTENSIONS). The archive subfolder is `mkdir`'d on first use. Errors: `400 invalid_path` (empty / outside sandbox shape), `400 extension_not_allowed` (non-media ext), `400 already_archived` (source already inside an `archive/` folder), `404 not_found` (file missing / symlink / outside sandbox), `409 target_exists` (`archive/<basename>` already exists), `500 move_failed` (OSError on rename / mkdir). Success returns `{from: <old rel>, to: <new rel>}`. Origin/Host gate applies. No If-Unmodified-Since (single atomic rename, no edit race).
- **FR-9d** (follow-up 008) `POST /api/unarchive-media` — per-file move out of an `archive/` subfolder back to its parent. Body `{path: "ai_videos/.../archive/<file>.<ext>"}`. The source's immediate parent folder name MUST be exactly `archive`; otherwise `400 not_in_archive`. Other errors mirror FR-9c (`400 invalid_path` / `400 extension_not_allowed` / `404 not_found` / `409 target_exists` / `500 move_failed`). After a successful move, if the now-empty `archive/` directory contains no files or subdirs, it is `rmdir`'d (best-effort; rmdir failure does not fail the request). Success returns `{from, to}`. Origin/Host gate applies.
- **FR-9e** (follow-up 009) `POST /api/import-from-downloads` — drama-scoped one-click import + rename. Body `{path: "ai_videos/{drama}"}` (same drama-shape validation as FR-9b). Scans the user OS Downloads folder (default `Path.home() / "Downloads"`; override via env `AI_VIDEO_MGMT_DOWNLOADS_DIR`) for **immediate-children** media files (ext ∈ MEDIA_EXTENSIONS) with `mtime ≥ now − 7×86400`. For each candidate, computes destination by substring-matching the filename against the drama's `characters/c*/`, `scenes/s*/`, and `episodes/ep*/prompts/shot*/` folders (tokens = full folder name + underscore-split parts of length ≥ 2 + for shots: parent `epNN_shotNN` + `epNN`); the longest-substring match wins, with tiebreaker `shot > scene > character` then lexicographic order. **No match → the file is NOT imported at all**: it is left untouched in Downloads and only reported in `unmatched[]` (no `not_matched/` folder is ever created). The destination is `mkdir(parents=True, exist_ok=True)`; conflict at target name → recorded as `errors[]` (`target_exists`), source untouched. **Source-side sandbox break is restricted**: ONLY Downloads immediate children, ONLY media extensions, ONLY mtime within window, basenames must pass `_BASENAME_INVALID` regex + length ≤ 255, symlinks refused. Files are moved with `shutil.move` (cross-FS safe). After all moves, the endpoint calls `MediaRenamer.rename_drama(path, excluded_folder_names={"not_matched"})` (the `not_matched` exclusion is retained as a harmless no-op for any legacy tree that still has the folder). Response: `{moved: [{from, to, kind}], unmatched: [{from, kind="unmatched"}], errors: [{path, message}], rename: {renamed, skipped, errors}}` (`kind ∈ character|scene|shot|unmatched`; unmatched entries carry only `from` — the file was not moved). `from` is rendered as `~/<rel-to-home>` to avoid leaking absolute home path; `to` / `path` are repo-relative. Status codes: `200` (drama valid, even on partial failures), `400 invalid_drama_path`, `404 not_found`, `405 method_not_allowed`, `500 downloads_dir_missing`. Origin/Host gate applies.
- **FR-10** Read endpoints: `GET /api/tree`, `GET /api/file?path={path}`, `GET /api/media?path={path}` (added by follow-up 005 — bypasses 1 MiB cap with HTTP-range FileResponse). All honor EXPOSED_TREE sandbox.

### Security

- **FR-11** **Origin / Host gate** on every state-changing endpoint. Foreign / missing / wrong-port → **403**. Loopback aliases (`localhost` ↔ `127.0.0.1` at the bound port) admit. Port `8766` is the only valid port; `8765` (spec_driven) is foreign.
- **FR-12** **Path traversal hardening** — all probes (`..`, percent-encoded, ADS, Windows reserved names, 8.3 short names, mixed slashes, Vite CVE-2025-62522 trailing-backslash) collapse to a single **404** (no existence oracle). Symlinks / Windows junctions refused outright.
- **FR-13** **Extension allowlist** for reads: `.md`, `.json`, `.yaml`, `.yml`, `.jsonl`, `.txt`, `.png`, `.jpg`, `.mp3`, `.wav`, `.m4a` (audio added by follow-up 115). SVG NOT allowed (code-execution vector). Image AND audio extensions are NOT in the writeable list — `PUT /api/file` rejects them with 400; audio writes flow exclusively through `POST /api/voices/{id}/audio` (FR-9v5) which enforces the same sandbox + size cap.
- **FR-14** **1 MiB body cap** on `PUT /api/file`. 50 KiB soft warning logged. >1 MiB → 413.
- **FR-15** **`If-Unmodified-Since`** (RFC 7232 mtime) required on `PUT /api/file`. Stale mtime → **409** so the SPA can offer "file changed externally — Reload?".
- **FR-16** **Markdown sanitization** uses `rehype-sanitize` default schema; raw HTML, event handlers, `javascript:` URIs are stripped on render.
- **FR-17** **CSP header** on responses: `default-src 'self'; img-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'`. (`'unsafe-inline'` for styles is required by Vite-bundled CSS-in-JS; scripts stay strict.)

### Tree walk

- **FR-18** `GET /api/tree` returns a recursive `TreeNode[]` with sections in fixed order: **AI Videos**, **Research**, Specs (ai_video), Context. (Research added by follow-up 003 — walks `research/**` recursively. Specs / Context sections remain not-yet-implemented in current code; that drift is acknowledged and tracked separately. AI Videos and Research are live.)
- **FR-19** TreeNode shape (port from spec_driven `tree_walker.py` + 2 ai_video extensions):
  ```python
  @dataclass(frozen=True)
  class TreeNode:
      name: str
      path: str                       # path relative to repo root
      type: Literal["dir", "file", "image"]   # NEW: "image" for .png/.jpg leaves
      mtime: float                    # epoch seconds
      children: tuple["TreeNode", ...] = ()
      project_meta: ProjectMeta | None = None  # NEW: only on ai_videos/{name}/ dir nodes
  
  @dataclass(frozen=True)
  class ProjectMeta:
      sub_type: Literal["novel", "short"] | None
      shot_count: int | None
      episode_count: int | None
  ```
- **FR-20** Sort order: alphabetical, dirs first (port from spec_driven `tree_walker.py:105`). **Follow-up 040 amendment**: in the `AI Videos` section (`_ai_videos_section`), the immediate child directory named `_deleted` is hoisted to the end of the children array (after every drama folder and after `_actors/`); all other entries — including `_actors/` — retain alphabetical order. The reorder applies only to the top-level `ai_videos/_deleted/` slot; nested `_deleted/` subtrees (if any) remain alphabetical via `_walk_filtered`.
- **FR-21** Refresh semantics: manual button + auto-bump on `PUT /api/file` success (per spec_driven `App.tsx:13-31`). NO file-system watcher.

### Sub_type detection （已删除，follow-up 233）

- **FR-22** `sub_type_lookup.py` parses `specs/ai_video/{name}/interview/qa.md` for the canonical settled-facts pipe-table row using regex (multiline):
  ```
  ^\|\s*`?sub_type`?\s*\|\s*`?(novel|short)`?\s*\|
  ```
- **FR-23** Edge-case handling: qa.md missing / row missing / value typo / multiple rows → return `None`. Never crash, never invent a third value.
- **FR-24** Single source of truth: BOTH the sidebar badge AND the regen-scope toggle gating consume the same `sub_type_lookup.lookup(project_name)` result.

### `/api/file` (read)

- **FR-25** `GET /api/file?path={path}` returns:
  - For text files (`.md`, `.json`, `.jsonl`, `.yaml`, `.yml`, `.txt`): JSON `{content: str, mtime: float}`.
  - For images (`.png`, `.jpg`): raw binary with `Content-Type: image/png` or `image/jpeg`, `Cache-Control: private, max-age=0, must-revalidate`, `Last-Modified: <RFC 1123>`.
- **FR-26** Image route accepts `?mtime={float}` query-string for cache-busting; the value is informational (response is always fresh per Cache-Control); the browser uses URL-uniqueness to skip its cache when the user re-renders the立绘.

### `/api/file` (write — `PUT`)

- **FR-27** `PUT /api/file` body schema (JSON): `{path: str, content: str}`. Headers: `If-Unmodified-Since: <RFC 1123>` required.
- **FR-28** Rejects:
  - Path outside EXPOSED_TREE → 404.
  - Extension not in writeable allowlist (image extensions excluded) → 400.
  - Body >1 MiB → 413.
  - Stale mtime → 409.
  - Missing/foreign Origin → 403.
- **FR-29** On success: writes atomically (write to temp file in same directory + rename). Returns `{mtime: float}` (the new mtime). Triggers tree auto-bump on the client.

### `/api/promote` and `/api/promote` DELETE

- **FR-30** `POST /api/promote` body schema: `{stage: str, source_path: str, item_id: str, item_text: str}` where `stage ∈ {"interview", "findings", "final_specs", "validation"}`. Appends to `specs/ai_video/{name}/<stage>/promoted.md` per the spec_driven `promotions.py` contract.
- **FR-31** `DELETE /api/promote` body schema: `{stage: str, item_id: str}`. Removes the matching block from `<stage>/promoted.md`.
- **FR-32** Stage 6 (project code under `ai_videos/{name}/`) does NOT support promotion in v1. Endpoints reject `stage="execution"` or paths under `ai_videos/{name}/` (not `specs/ai_video/{name}/`) with 400.
- **FR-33** Port `_parse_promoted_text` and `_serialize_promoted_block` from spec_driven `promotions.py` byte-identically.

### `/api/regen-prompt`

- **FR-34** `POST /api/regen-prompt` body schema (JSON):
  ```typescript
  {
    project_name: string,            // ai_video project name (e.g., "wukong_juexing")
    project_type: "ai_video",        // hard-locked; "development" rejected with 400
    stage: "intake" | "interview" | "research" | "spec" | "validation_strategy" | "execution",
    modules: string[],               // optional, per-stage module slugs (defaults to all)
    mode: "INTERACTIVE" | "AUTONOMOUS",  // default INTERACTIVE
    scope: "project" | "episode" | "episodes",  // default "project"
    scope_episode: number | null,    // required iff scope === "episode"
    scope_episode_range: {start: number, end: number} | null,  // required iff scope === "episodes", start ≤ end
  }
  ```
- **FR-35** Response schema: `{prompt: string, scope: string, scope_resolved: string, byte_size: number}`.
- **FR-36** 4xx surface:
  - 400: bad scope, `project_type` not "ai_video", `scope=episode|episodes` on a `short` sub_type, missing required `scope_episode` / `scope_episode_range`.
  - 409: `sub_type` unknown (qa.md missing / unparseable) when scope ≠ "project".
  - 413: assembled prompt body >1 MiB hard cap. (50 KiB soft warning logged.)
- **FR-37** Stages 1–5 prompt body is **byte-identical to spec_driven** (modulo `project_type=ai_video` + optional `sub_type` line). Reuse `_READ_ZERO_CONTRACT` and `_AUTONOMOUS_IMPERATIVE` constants from `projects/spec_driven/backend/libs/regen_prompt.py` by **copying the bytes verbatim** into the new `regen_prompt.py` (no import; same-line text).
- **FR-38** Stage 6 has 4 prompt-body variants:
  - `short × project`: assembles `ai_videos/{name}/` delete contract + write contract per `agent_refs/project/ai_video.md` rule 10 short layout.
  - `novel × project`: same shape, novel layout.
  - `novel × episode N`: scoped delete to `ai_videos/{name}/episodes/ep{NN:02d}/` only; preserves `characters/`, `world.md`, `style_guide.md`, `arc_outline.md`, sibling episodes; forbids edits to preserved paths during regen.
  - `novel × episodes M..N`: explicit episode list expanded inline (e.g., `ep05`, `ep06`, `ep07`) — no `M..N` shorthand in the prompt body. No upper-bound cap.
- **FR-39** Every regen-prompt body inlines:
  - `revised_prompt.md` content
  - All `user_input/follow_ups/*.md` content
  - The stage's `<stage>/promoted.md` content (if non-empty)
  - The read-zero contract verbatim from `CLAUDE.md` (per stage row of the table)
  - Audit-event tags (`regen.delete.planned`, `regen.delete.completed`, `regen.write.completed`)
  - Execution-mode header (`# EXECUTION MODE: AUTONOMOUS` or `# EXECUTION MODE: INTERACTIVE`)

### Frontend layout

- **FR-40** Frontend at `projects/ai_video_management/frontend/`: `package.json`, `vite.config.ts`, `tsconfig.json`, `index.html`, `src/`.
- **FR-41** `src/` structure (port spec_driven shape, no `components/views/` subfolder):
  ```
  src/
  ├── main.tsx
  ├── App.tsx
  ├── components/
  │   ├── Sidebar.tsx
  │   ├── Reader.tsx
  │   ├── RegeneratePanel.tsx
  │   ├── Editor.tsx
  │   ├── BrokenLink.tsx
  │   ├── Breadcrumb.tsx
  │   ├── ShotPairView.tsx          # NEW
  │   ├── ShotlistTableView.tsx     # NEW
  │   └── ImageRefView.tsx          # NEW
  ├── markdown/
  │   ├── MarkdownView.tsx
  │   ├── QaView.tsx
  │   ├── JsonlView.tsx
  │   ├── CodeView.tsx
  │   ├── ParseFallback.tsx
  │   ├── QaErrorBoundary.tsx
  │   └── ImagePlaceholder.tsx
  ├── helpers/
  │   ├── linkResolver.ts
  │   ├── qaParser.ts
  │   ├── autonomousMode.ts
  │   ├── shotPairing.ts            # NEW
  │   └── shotlistParser.ts         # NEW
  └── styles/
      └── app.css                   # light-theme chrome + dark <pre> carve-outs
  ```
- **FR-42** Frontend dependencies (in `package.json`): `react ^18`, `react-dom ^18`, `react-markdown ^9`, `remark-gfm ^4`, `rehype-sanitize ^6`, `react-router-dom ^6`, **`react-resizable-panels ^4`** (NEW for ShotPairView + ImageRefView), `vite ^5`, `typescript ^5`. Dev deps: `@types/*`, `vitest`, `@playwright/test`. NO exotic dependencies beyond these.

### Sidebar

- **FR-43** Sidebar renders sections in fixed order: **AI Videos** / **Research** / **Specs** / **Context** (English labels for app chrome consistency; file content stays Chinese; **Research** added by follow-up 003 and is live; Specs and Context remain not-yet-implemented).
- **FR-44** For each `ai_videos/{name}/` directory node, render a sub-type badge: `短` (short) or `剧` (novel). When `sub_type=None` (qa.md missing / unparseable), render NO badge.
- **FR-45** When viewing a file under `ai_videos/{name}/...`, the file viewer's top toolbar shows a "查看规格" link → `?file=specs/ai_video/{name}/` (jumps to project root, not per-file mirror).
- **FR-46** Sidebar refresh button + auto-bump on PUT success. No fs-watcher.

### Reader (view dispatch)

- **FR-47** `Reader.tsx` dispatches by `(path, view-override)` pair. URL scheme: `?file={path}&view={mode}` where view override ∈ `{markdown, shot-pair, shotlist-table, image-ref, qa, jsonl, code}`. Default: inferred from path.
- **FR-48** Path-based default inference:
  - `path matches /prompts/shot\d+_(kling|seedance)\.md$/` → `shot-pair`
  - `path under ai_videos/.+/shotlist\.md$` → `shotlist-table`
  - `path matches /ref_images/.*_seedream\.md$/` OR `path ends .png|.jpg` → `image-ref`
  - `path matches /interview/qa\.md$` → `qa`
  - `path ends .jsonl` → `jsonl`
  - Other code (port spec_driven heuristics)
  - Fallback: `markdown`
- **FR-49** Every parse-on-render component is wrapped in `<ParseFallback>` (real React Error Boundary class, port from spec_driven).

### ShotPairView （已删除，follow-up 233）

- **FR-50** Renders `shotNN_kling.md` + `shotNN_seedance.md` side-by-side using `react-resizable-panels` v4 with `autoSaveId="shot-pair-split"`.
- **FR-51** `shotPairing.ts` regex: `^(.+/prompts/)shot(\d+)_(kling|seedance)\.md$`. Given the clicked file path, the partner is constructed by swapping `kling` ↔ `seedance`.
- **FR-52** When the partner file does NOT exist (404 from `/api/file`): render the clicked file in left pane only + a yellow banner: `"缺少配对文件: {partner_path}"` with a link to the partner's expected path (which itself opens a `BrokenLink` view).
- **FR-53** Each pane includes a "复制 Kling prompt" / "复制 Seedance prompt" button using `navigator.clipboard.writeText(content)`. Single app-root `aria-live="polite"` region announces "已复制" on success.
- **FR-54** Markdown content in each pane is rendered through the same `MarkdownView` component used elsewhere — same sanitization, same locked-block pill, same CJK rendering.

### ShotlistTableView （已删除，follow-up 233）

- **FR-55** Renders the shotlist `.md` file using `react-markdown` + `remark-gfm` + `rehype-sanitize`.
- **FR-56** Overrides `components.td` to detect shot-id text (regex `^shot\d+$`) in column 1; replaces text content with a `<button onClick={() => navigate(...)}>` that programmatically navigates to that shot's ShotPairView (`?file=...prompts/shot{NN}_kling.md&view=shot-pair`).
- **FR-57** Other table cells render plain (no special handling). Non-table content in shotlist.md (headings, paragraphs) renders as standard markdown.
- **FR-58** Shotlist column 1 must contain the shot id (per `wukong_juexing/shotlist.md` precedent + `agent_refs/project/ai_video.md` rule 4 implicit convention). Stage-6 validators in the ai_video pipeline can later enforce this; this webapp assumes it.

### ImageRefView （已删除，follow-up 233）

- **FR-59** Triggered when path matches `/ref_images/.+_seedream\.md$` OR path ends `.png|.jpg`.
- **FR-60** Layout: `react-resizable-panels` v4 with `autoSaveId="image-ref-split"`. Left pane: prompt markdown (when triggered by `_seedream.md`) or empty (when triggered by image directly). Right pane: image preview (when companion image exists) or fallback message.
- **FR-61** Image preview: `<img src="/api/file?path={enc}&mtime={mtime}" alt="{stem}立绘" />`. Mtime taken from tree node, baked into URL for browser cache-busting.
- **FR-62** Fallback when companion `.png` does NOT exist (only the prompt does): render the placeholder text **"尚未生成立绘 — 复制左侧 prompt 至 Seedream 后保存为 {expected-png-name}.png 并刷新"** in the right pane. No "Refresh" button (sidebar refresh + reclick handles it).
- **FR-63** Companion image discovery: same folder, same stem (e.g., `main_seedream.md` ↔ `main_seedream.png`). Case-sensitive on the stem; `.png` preferred over `.jpg` if both exist.
- **FR-64** Image extensions are read-only via `/api/file`. The Editor button is hidden when current view is `image-ref` and target is an image file.

### Actor pool + casting (follow-up 014) （已删除，follow-up 233）

- **FR-9f** `POST /api/actors/generate` — batch-generate AI actor faces via the **Kling text-to-image** provider (follow-up 025 collapsed the multi-provider chain from follow-ups 021 + 024 down to Kling-only; see § Open carve-outs #7 in `validation/security.md` for rationale). Body `{count: 1..50, ethnicity, gender, age_range, look, style, notes?, resolution?, seeds?}` (follow-up 027 raised the cap from 20 to 50; follow-up 029 added `resolution`; follow-up 032 added optional `seeds: list[int] | None` so the preview-then-confirm flow in FR-9j can guarantee byte-equal prompts — when `seeds` is provided its length must equal `count` and all entries must be int, else `InvalidAttribute`); each of the 5 enum fields must match the closed schema (see FR-86). Backend's per-image flow: (1) **race-safe ID allocation** via `mkdir(exist_ok=False)` (follow-up 027) — at the top of `generate_batch`, `_reap_incomplete_folders()` runs ONCE to drop stale jpg-less folders left by killed batches; thereafter `_allocate_actor_id()` walks forward through ids starting from `_next_actor_id_num()` calling `mkdir(exist_ok=False)` until one succeeds. The filesystem-level atomicity guarantees no collisions even when 9 concurrent `count=1` requests run in parallel from the frontend worker pool (each FastAPI sync endpoint call runs in its own threadpool worker). (2) **Rich per-image variance injection** (follow-up 029 expanded from follow-up 027's 5-pool prototype; follow-up 031 added an 18th photorealism / camera-stock pool) — `_variance_for(seed, gender)` now draws fragments from **18 English variance pools** (gender-specific look archetype + gender-specific face features + jawline + cheekbones + brow + nose + lips + eyes + hair length / style / color + skin tone / texture + expression + mood + lighting + photography style), seeded by the actor's seed for reproducibility. Pick counts (1–3 per pool, ~30–40 fragments total) are tuned to produce **≥ 1000 characters** of comma-separated descriptors per image, with a length-guard loop that appends more photography descriptors if the assembled string falls short. Follow-up 031 also rewrote `_build_prompt`'s base segments to remove the AI/CG-correlated tokens `"photorealistic"`, `"sharp focus"`, `"8k"` (those tokens nudge Kling toward smooth waxwork faces) and append a permanent anti-wax suffix: `"natural skin texture with visible pores and subtle imperfections, slight natural facial asymmetry, RAW unedited photograph aesthetic, no plastic skin, no waxy smoothness, no symmetrical perfection, no CG render look"`. The result is inserted between the enum-derived look and style segments of `_build_prompt`, so a batch of N actors gets N visually distinct prompts despite sharing the same base attrs. (3) **Resolution selector** (follow-up 029) — `resolution ∈ {"normal", "2k", "4k"}` (default `"normal"`). `"normal"` saves Kling's native JPEG output as-is (~1024×1024 for kling-v1 1:1). `"2k"` and `"4k"` decode the bytes via Pillow (`Image.open` + `convert("RGB")`), resample to the target square with `Image.LANCZOS`, and re-encode JPEG at quality 95. Upscaling does not add true detail — it is interpolation; recorded in the sidecar so the user knows. The aspect ratio remains 1:1 (square headshot). (4) The varianced prompt + chosen resolution are both what the Kling request body and the `actor_NNNN.md` sidecar's attribute table record, so users can reproduce a given image from seed + prompt + resolution. Per-image failure modes recorded in `errors[]`: `alloc_failed`, `http_failed`, `empty_response`, `resize_failed`, `write_failed` (follow-up 029 added `resize_failed`). **Credentials**: `KLING_ACCESS_KEY` + `KLING_SECRET_KEY` env vars are **required**. They are loaded at startup by `libs.env_loader.load_env_file()` from `projects/ai_video_management/backend/.env` (gitignored at repo root). Missing keys raise `RuntimeError` at `create_app()` time so the process refuses to start; existing shell / CI env wins over the file (`os.environ.setdefault`). **Kling flow**: JWT HS256 auth, stdlib `hmac`+`hashlib`+`base64`+`json` (no PyJWT dep); claims `{iss: access_key, exp: now+1800, nbf: now-5}`; POST `https://api.klingai.com/v1/images/generations` with `{model_name: "kling-v1", prompt, aspect_ratio: <enum from (w,h)>, n: 1}` → `{code: 0, data: {task_id}}` (code != 0 raises) → poll `GET /v1/images/generations?pageSize=500` every 2s (max 120s) until matched task has `task_status: "succeed"` (or `"failed"` → raise) → `task_result.images[0].url` → SSRF-vet → download (follow_redirects=True, 30s timeout, 5 MiB cap). Each response is written to `ai_videos/_actors/actor_NNNN/{ethnicity}__{gender}__{age_range}.jpg` (follow-up 033 renamed the jpg from the legacy `actor_NNNN.jpg`); sidecar `actor_NNNN.md` (sidecar name unchanged — folder name remains the stable actor id referenced by `casting.md`) records the attribute table + assembled prompt + seed + resolution. `ActorPool.__init__` runs `migrate_filenames()` once at startup — idempotent best-effort sweep that renames any legacy `actor_NNNN.jpg` to the new descriptive filename by reading the sidecar's attrs; OS errors are counted but never block startup. Per-image failure is recorded in `errors[]` without failing the batch. Response: `{generated:[{id,image_path,attrs,seed}], errors:[{requested_id,message}]}`. Status codes: `200` (request shape valid, even on partial failures), `400 invalid_attribute`, `405 method_not_allowed`, `500 actors_dir_unwritable`. **Source-side hardening for outbound HTTP**: base URL hardcoded; prompt JSON-bodied server-side from closed enum schema; per-fetch 30s timeout; per-fetch 5 MiB response cap; JWT secret-key never logged / never in URLs / never in responses; Kling-returned CDN URL hostname rejected if loopback / RFC1918 / link-local / multicast / reserved before download.
- **FR-9g** `POST /api/casting/assign` — upsert one role↔actor row in `ai_videos/{drama}/casting.md`. Body `{path: "ai_videos/{drama}", role: str, actor_id: "actor_NNNN", notes?: str}`. `path` must resolve to an immediate child directory of `ai_videos/` (drama shape per FR-9b); `actor_id` must resolve to an existing `ai_videos/_actors/actor_NNNN/` folder; `role` is free-text (typically a `c{N}_*` folder name from `characters/`) and is upsert key. The endpoint reads `casting.md` (creating it with header + empty table if absent), parses rows, removes any prior row with the same `role`, appends the new row, and rewrites the whole file (atomic temp+replace). **Per follow-up 043:** after the casting.md write, the backend ALSO writes `ai_videos/{drama}/characters/{role}/_cast.md` containing a Chinese metadata table (短剧 / 角色 / Actor ID / 备注), an inline `![face]` reference to the actor's first jpg/png/webp via `actor_pool.actor_face_filename(actor_id)` (relative path `../../../_actors/{actor_id}/{face_filename}`), and a `[查看演员档案]` link back to the actor sidecar md. Atomic temp+replace; OSError swallowed (casting.md row is the truth source). The `_cast.md` write is silently skipped when `characters/{role}/` is not a directory (the role is free-text and may not map to a folder). Response: `{path: "ai_videos/{drama}/casting.md", entries: [{role, actor_id, notes}]}`. Status: `200`, `400 invalid_drama_path` / `invalid_actor_id` / `invalid_role`, `404 not_found`, `405 method_not_allowed`. No If-Unmodified-Since (single-row upsert, race acceptable; conflicting concurrent edit via Editor still tracked by mtime).
- **FR-9h** `DELETE /api/casting/assign` — body `{path, role}`. Removes the row with matching `role` from `casting.md`; same shape validation as FR-9g. Response mirrors FR-9g. Removing the last row leaves the file with only header + empty table (NOT deleted from disk). **Per follow-up 043:** after the casting.md write, the backend ALSO removes the `_cast.md` sibling under `ai_videos/{drama}/characters/{role}/` (best-effort `unlink(missing_ok=True)`). Status: `200`, `400 invalid_drama_path` / `invalid_role`, `404 not_found` (drama or no such role), `405 method_not_allowed`.
- **FR-9j** (follow-up 032) `POST /api/actors/preview-prompts` — dry-run prompt computation. Body matches `GenerateActorsBody` (attrs + count + resolution; `seeds` field is ignored). Backend's `ActorPool.preview_prompts` validates attrs / count / resolution (same errors as FR-9f), computes a fresh `base_seed = int(time.time() * 1000)` and produces `{prompts: [{seed, prompt}], resolution}` — one entry per slot containing the EXACT prompt that `generate_batch` would send to Kling for that seed. NO files are written, NO Kling call is made, NO actor folders are allocated. Status: `200`, `400 invalid_attribute`, `405 method_not_allowed`. The frontend uses this to render a "review before send" modal; on confirm it calls `POST /api/actors/generate` with `seeds: [...]` set to the previewed seeds so the actual Kling submission is byte-equal to what the user reviewed. **Per follow-up 077** the 5 character-archetype `look` values (`righteous` / `sinister` / `seductive` / `cunning` / `innocent`) drive a per-pool index bias (`_LOOK_FEATURE_BIAS_ZH` in `libs/infrastructure/writers/actor__chinese_prompt.py`) on the 五官 + 轮廓 + 体型 lines so the OVERALL vibe of every preview prompt matches the picked look; an additional explicit `气质：{overlay}` line (e.g., `气质：阴邪冷峻, 似笑非笑, 隐含杀机, 城府难测, 阴险毒辣之气` for `sinister`) is appended right after `综合描述`. The 25% wild-card fallthrough in `_pick_biased` is preserved so individual eye / nose / lip / brow / contour cells still vary across the N preview slots while the overlay + bias keep the overall feel locked. 皮肤 stays uniform random (074 cross-archetype skin variety). The 8 物理 `look` values (`handsome` / `beautiful` / `cute` / `mature` / `rugged` / `soft` / `aristocratic` / `fierce`) are byte-identical to pre-077 — `_LOOK_FEATURE_BIAS_ZH.get(look, {})` returns `{}` so `_pick_biased(...)` degrades to uniform and no `气质：` line is appended.

- **FR-9r** (follow-ups 035 / 041) `POST /api/extract-frames` — extract a fixed set of reference PNGs from a scene reference mp4 (per `agent_refs/project/ai_video.md` rule #12.10 v3's 15s walk-through). Body `{path: "ai_videos/.../<scene>.<videoExt>"}`. Backend `FrameExtractor.extract(rel)` validates EXPOSED_TREE sandbox + extension allowlist (`VIDEO_EXTENSIONS`) + symlink-reject, resolves the source to its parent (the scene folder), `mkdir`'s `<scene>/frames/` if missing, **sweeps every `*.png` file at the top level of `frames/` before writing** (idempotent — clears v1 `_f{N}_{role}.png` files and any `MediaRenamer`-mangled `frames{N}.png` residue), then iterates `CANONICAL_FRAMES` invoking ffmpeg (`imageio-ffmpeg` wheel) once per frame with fast-seek `-ss <t> -i <src> -frames:v 1 -y`. **`CANONICAL_FRAMES` v2 (follow-up 041) is 8 tuples** `(timestamp, role, shot_size, rank)` ordered by timestamp for sequential ffmpeg seek: `(0.5, hero, wide, 2) / (2.5, side, wide, 6) / (4.4, reverse, wide, 4) / (7.9, vert, wide, 5) / (10.0, threequarter, oblique, 7) / (11.4, mid, medium, 1) / (13.0, mediumclose, medium, 8) / (14.6, detail, telephoto, 3)`. Output filename: `<scene>/frames/{scene_folder_name}_r{rank}_{role}_{shot_size}.png` — rank is the upload-priority order so lexicographic sort of the filenames in `frames/` matches "if you can only upload N references, take r1..rN". Rank rationale: r1=mid (35mm medium, default shot focal), r2=hero (24mm wide front, scene establish), r3=detail (85mm telephoto, material/texture); together these three cover three distinct focal scales. r4=reverse, r5=vert, r6=side, r7=threequarter, r8=mediumclose fill secondary axes. Response: `{src, frames: [{timestamp, role, shot_size, rank, path}], failures: [{timestamp, role, error}]}`. Status codes: `200` (request valid, even with partial failures); `400 invalid_path` / `400 not_a_video`; `404 not_found`; `500 ffmpeg_missing` (imageio_ffmpeg binary unavailable); `500 extract_failed` (every frame failed); `405 method_not_allowed` for GET/PUT/PATCH/DELETE. Origin/Host gate (FR-2) applies; no If-Unmodified-Since (extraction is idempotent overwrite). **`MediaRenamer` companion contract (follow-up 041)**: both `POST /api/rename-media` (FR-9b) and the trailing rename inside `POST /api/import-from-downloads` (FR-9e) must pass `excluded_folder_names` containing `"frames"` (the downloads-importer call already includes `"not_matched"`; it now adds `"frames"`). Without this exclusion the rename pass overwrites all `*_r{rank}_*.png` files to `frames{N}.png`, destroying the rank+role+shot_size semantics. Tests: smoke test asserts `(POST, "/api/extract-frames")` is in `app.routes` (the post-follow-up-012 boot-smoke matrix). No `FrameExtractor` unit tests in v1.
- **FR-9i** (follow-up 026, amended by follow-up 043) `POST /api/actors/delete` — soft-delete an actor folder. **Follow-up 043 changes the contract from cascade-unassign to refuse-on-assignment**: the cascade-then-delete model would silently break carefully-set casting links, so v2 requires the user to explicitly unassign first. Body `{actor_id: "actor_NNNN"}` (shape `^actor_\d{4,}$`). Backend (1) calls `casting.find_assignments_for_actor(actor_id)`; if the result is non-empty → returns `409 {kind: "actor_is_assigned", assignments: [{drama, role, notes, character_folder, character_folder_exists}, ...]}` and does NOT touch the folder. (2) If empty → atomically `Path.rename`s `ai_videos/_actors/actor_NNNN/` → `ai_videos/_deleted/_actors/actor_NNNN/`, mkdir-ing `_deleted/_actors/` parent on demand. Response on success: `{from, to, unassigned: []}` (the `unassigned` array is retained for backward compatibility with v1 clients but always empty in v2 since the cascade no longer runs). Status codes: `200`, `400 invalid_actor_id` (shape mismatch), `404 actor_not_found` (folder missing / symlink), `409 actor_is_assigned` (one or more casting.md rows reference this actor), `409 target_exists` (target path already populated), `500 assignments_scan_failed` (OS error scanning casting.md files), `500 move_failed` (OS error during rename / mkdir), `405 method_not_allowed`. Symlinks are refused. The actor-id allocator (`_next_actor_id_num`) only scans `_actors/`, NOT `_deleted/_actors/`, so deleted IDs become available for reuse. `Casting.unassign_actor_everywhere` is preserved as a callable method but no longer invoked by this endpoint (it remains available for admin tooling).
- **FR-9s** (follow-up 043) `GET /api/actors/assignments?actor_id=actor_NNNN` — list every drama+role this actor is currently assigned to. Backend calls `casting.find_assignments_for_actor(actor_id)`, which scans every non-`_`-prefixed immediate child of `ai_videos/`, parses each drama's `casting.md` if present, and emits one row per actor-id match sorted by `(drama, role)`. Response: `{actor_id, assignments: [{drama, role, notes, character_folder, character_folder_exists}, ...]}`. Status: `200`, `400 invalid_actor_id` (shape mismatch), `405 method_not_allowed`. Used by `ActorView` (FR-92 / FR-95) to render the assignments section and to gate the per-actor delete button; also used internally by FR-9i (delete refusal) and FR-9c / FR-9k (archive-media / delete-media refusal when path is under `_actors/actor_NNNN/`).
- **FR-9c / FR-9k extension** (follow-up 043) `POST /api/archive-media` and `POST /api/delete-media`: before delegating to `MediaArchiver`, the endpoint checks whether `body.path` is shaped `ai_videos/_actors/actor_NNNN/...`; if so, it extracts the actor_id and calls `casting.find_assignments_for_actor`. Non-empty → return `409 {kind: "actor_is_assigned", actor_id, assignments: [...]}` and do not move the file. Paths under `ai_videos/_deleted/_actors/...` are auto-exempt because `parts[1] == "_deleted"`, not `"_actors"`. Non-actor paths are unaffected.
- **FR-10b** `GET /api/actors` — list every actor in the pool. Response: `{actors: [{id, ethnicity, gender, age_range, look, style, notes, image_path, mtime}]}`, ordered by `id` ascending. Used by `CastingView` to populate the actor picker. Source: scan `ai_videos/_actors/actor_*/`; for each folder, parse the sidecar `actor_NNNN.md` for the attribute table (six fields). Folders missing the sidecar OR the jpg are skipped with a warning logged.
- **FR-10c** `GET /api/casting?path=ai_videos/{drama}` — read parsed entries from `casting.md`. Response: `{path, entries: [{role, actor_id, notes}]}`. If `casting.md` does not exist, returns `entries: []` with status `200`. Status `400 invalid_drama_path` / `404 not_found` for invalid drama.
- **FR-86** Attribute schema is closed (validated server-side; webapp dropdowns offer exactly these options):
  - `ethnicity` ∈ {`asian`, `east-asian`, `south-asian`, `caucasian`, `african`, `latino`, `middle-eastern`, `mixed`}
  - `gender` ∈ {`male`, `female`}
  - `age_range` ∈ {`18-25`, `26-35`, `36-50`, `51-65`, `65+`}
  - `look` ∈ {`handsome`, `beautiful`, `cute`, `mature`, `rugged`, `soft`, `aristocratic`, `fierce`}
  - `style` ∈ {`modern-casual`, `period-ancient-china`, `period-western`, `business`, `streetwear`, `sci-fi`, `fantasy`}
  - `notes`: free-form string, may be empty.
  - `resolution` ∈ {`normal`, `2k`, `4k`} (follow-up 029, default `normal` = Kling-native; `2k` / `4k` = Pillow Lanczos upscale).
- **FR-87** `_actors` is NOT a drama. `sub_type_lookup` returns `None` for it (no `episodes/`, no `script.md`/`shotlist.md`), the sidebar emits no sub-type badge for it, and the drama-row "📥 导入 + 重命名" button is NOT rendered on the `_actors/` row. <!-- RETIRED (follow-up — 演员库/背景音乐库 consolidation): the `_voices/` voice-pool library is removed from the UI. The on-disk `ai_videos/_voices/` folder was deleted, the left-nav `_voices/` buttons + the `/voices` (`VoiceGrid`) route + the sidebar `VoicePoolGenerator` were removed. The backend `/api/voices/*` endpoints remain defined but are no longer reachable from the nav. -->
 Instead, clicking the `_actors/` node opens the **演员库 main page** (`/actors`) on the right AND toggles the dropdown — the same double-duty pattern as a drama node. The 演员库 page (`ActorGrid`, FR-91) is the single home for the pool grid PLUS a toolbar with 🎭 生成演员 (opens the `ActorPoolGenerator` modal) and 📥 导入演员 (import-from-Downloads on `ai_videos/_actors`); these two actions + the old "🔲 网格" navigator were **relocated off the left nav onto the page** (the page IS the grid, so the 网格 button is retired). The left-nav `_actors/` row shows the Chinese label **演员库** (tree `display_name`, set by `_SYSTEM_FOLDER_LABELS_ZH` in `tree__reader`). The same pattern applies to `_bgm/` → label **背景音乐库**, node click opens the `/bgm` 背景音乐库 page (`BgmGrid`) which hosts 🎵 生成 BGM + 📥 导入下载音乐 + the grid. **Per follow-up 026 + 036**: every `ai_videos/_actors/actor_NNNN/` sub-row is rendered as a **single leaf** (TreeNode `type: "actor"`, see FR-93) — NOT an expandable directory; the jpg + sidecar md no longer appear as separate tree rows. The leaf row renders the 🎭 icon + actor_id label + a "🗑" delete button that calls `POST /api/actors/delete` (FR-9i) after a `window.confirm` and surfaces the `{unassigned: [...]}` count in the sidebar toast. The button is hidden on actor folders that already live under `_deleted/` (path-prefix check) so users cannot trigger nested `_deleted/_deleted/`. Clicking the leaf body navigates to `/file/ai_videos/_actors/actor_NNNN/actor_NNNN.md` so the Reader dispatches to `ActorView` (FR-92). Convention: any `ai_videos/{x}/` folder whose name starts with `_` is treated as a system folder (not a drama, no rename button, no sub-type detection). The `_deleted/_actors/` subtree is NOT affected by the collapse rule — entries under `_deleted/` retain the regular recursive directory shape so users can inspect soft-deleted actor contents.
- **FR-88** `ActorPoolGenerator` (modal). Follow-up 032 made the primary button trigger a **prompt-preview step** instead of starting the generate loop directly: "预览 prompt" calls `POST /api/actors/preview-prompts` (FR-9j) → renders a nested preview modal listing N {seed, prompt} cards with collapsible bodies → user clicks "✓ 确认发送 (N)" to start the actual 9-worker pool with `seeds=[previewed_seeds]` (byte-equal prompts) or "取消" to drop the seeds. **Seven dropdowns** (one per closed enum field per FR-86: ethnicity / gender / age_range / look / style / resolution; follow-up 029 added the seventh — `resolution`) + a free-form `notes` textarea + a `count` number input (1–50 per follow-up 027, default 5). The `resolution` dropdown defaults to "普通 (~1024px, Kling 原始)" per follow-up 029; the 2K / 4K options are explicit opt-ins for users who want a larger upscale even though it does not add real detail. "Generate" runs a **9-worker concurrent pool** (`CONCURRENCY=9` matches Kling's API limit per follow-up 027); each worker pulls the next slot from a shared counter and issues `POST /api/actors/generate` with `count=1` (per-image isolation: a single failure does not abort the batch; per-image progress reporting). Progress indicator shows `done + failed / total`, the per-color tally (✓ done / ✗ failed), plus an `⚡ 并发 N` chip when in-flight workers > 0. Result toast announces `已生成 N / 失败 E`. On success, triggers a tree refresh so newly-created actor folders appear in the sidebar.
- **FR-89** `CastingView` (Reader render mode). Triggered when path matches `^ai_videos/[^/]+/casting\.md$`. Two modes:
  - **Read mode** (default): renders the parsed casting table as a styled HTML table with one row per assigned role. Each row shows `role | actor thumbnail (<img>) | actor attributes | notes | actions`. The thumbnail is `<img src="/api/media?path=ai_videos/_actors/actor_NNNN/actor_NNNN.jpg" />`. Each row has a "▶ 复制 ref-video prompt" button that copies a paste-ready Seedance image-to-video prompt — assembled from `agent_refs/project/ai_video.md` rule #12.5's 2.9s turntable schema with the actor face path prepended as `[参考图: <actor jpg rel path>]`. Each row has an "🗑 取消" button calling `DELETE /api/casting/assign`.
  - **Assign mode** (toggled via "+ 添加角色" button): renders a role-name input + filter chips (ethnicity / gender / age_range / look / style) + actor thumbnail grid filtered by chips. Clicking a thumbnail opens an inline form (notes textarea + 确认 button) that calls `POST /api/casting/assign`. Returns to read mode on success.
- **FR-90** Sidebar `_actors/` icon: the `_actors/` folder row gets a distinct icon `🎭` (overrides the default 📁) and a `data-system-folder="true"` attribute for styling. Standard expand/collapse + folder navigation behavior is unchanged.
- **FR-92** (follow-up 034) `ActorView` — read-only dedicated view for actor sidecar markdown. Triggered in `Reader.tsx` when path matches `^ai_videos/_actors/actor_[^/]+/actor_[^/]+\.md$`. Renders three panels stacked / two-column responsive (`grid-template-columns: minmax(280px, 1fr) minmax(320px, 1.1fr)`, collapses to single column under 820px): (1) large face image resolved by scanning `knownPaths` for the first sibling file under the same folder whose lowercased name ends in `.jpg / .jpeg / .png / .webp` (sorted; first wins) and served via `mediaUrl()`; (2) a key/value `<dl>` rendering the markdown's attribute table — headers and `---` separator rows are dropped, every non-empty `字段 | 值` row becomes one `<dt>/<dd>` pair; (3) a "生成 prompt" card that extracts the first fenced code block from the sidecar content and renders it as `<pre>` in `--pre-bg / --pre-fg` styling with an absolutely-positioned `📋 Copy` button (writes prompt to clipboard via `navigator.clipboard.writeText`; flips to "✓ Copied" for 1.5s on success). NO `Edit` toggle inside the view itself — the global Reader-toolbar Edit button still flips to the raw-markdown editor for power users (mirrors the `isImageRef`/`isCasting`/`isShotPair` exemption pattern). **Reader dispatch must skip `SiblingMedia`** for actor markdown — the actor folder holds only the face image + sidecar, so the SiblingMedia bulk-selection toolbar (Select all / Clear / Archive Selected, follow-up 011) is dead surface; archive/unarchive of actor faces flows through grid bulk-delete (FR-91 follow-up 030) and per-actor delete (FR-9i follow-up 026) instead. View is pure-frontend; no new backend endpoint.
- **FR-94** (follow-up 038) **Bulk hard-delete from `ai_videos/_deleted/`**. The soft-delete bucket introduced by follow-up 023 gains an in-app irreversible purge path via three coupled surfaces:
  - **Backend** `POST /api/hard-delete-media` — body `ArchiveMediaBody` (`{path}`, reused shape from FR-9c/-9d/`delete-media`). `MediaArchiver.hard_delete(rel)` runs `_validate_media_source` (extension allowlist via `MEDIA_EXTENSIONS`, EXPOSED_TREE sandbox, symlink-reject, file-exists) and then enforces `relative.parts[0] == "ai_videos" && relative.parts[1] == "_deleted"` — non-`_deleted/` paths raise `NotInDeleted`. On pass it runs `src.unlink()`. No rmdir of the now-empty parent (mirrors follow-up 023's source-parent decision). Response: `{deleted: "ai_videos/_deleted/.../<name>.<ext>"}`. Status codes: `200`; `400 invalid_path` / `400 extension_not_allowed` / `400 not_in_deleted`; `404 not_found`; `500 delete_failed` (`OSError` on `unlink`); `405 method_not_allowed` for GET/PUT/PATCH/DELETE. Origin/Host gate (FR-2 / follow-up 002) applies; no If-Unmodified-Since (single atomic syscall). The `_deleted/` prefix gate is the load-bearing safety: a maliciously-crafted body cannot unlink anything outside `_deleted/` even if the frontend is bypassed.
  - **Frontend `DeletedView`** at React route `/deleted` (independent of `/file/*` Reader). Props `{tree, onChange}`. On mount, recursively walks the in-memory `tree` and collects every `type === "image" || "video"` node whose `path.startsWith("ai_videos/_deleted/")`, sorted by path ascending. Renders a responsive `grid-template-columns: repeat(auto-fill, minmax(180px, 1fr))` grid with one tile per entry — `<img>` for image, `<video preload="metadata" muted playsInline>` for video (covers via `mediaUrl(path)`), filename + `_deleted/`-stripped subpath. **Tile click** navigates to `/file/{path}` (default mode) or toggles selection (select mode). **Select mode** mirrors FR-91 (`ActorGrid` follow-up 030): header "✅ 选择" toggle, cross-page `selectedPaths: Set<string>`, sticky footer with `已选 N / 总 M` + 全选 + 全清 + `🗑 永久删除 (N)` + `✕ 退出选择`. Pagination at `PAGE_SIZE=50` with first/prev/indicator/next/last controls, only when `entries.length > 50`. Empty state: friendly text pointing at the source soft-delete buttons. Loading state inherits from the parent `tree` prop.
  - **Confirm modal** opens on `🗑 永久删除 (N)` click — REQUIRES the user to type the exact literal `DELETE` (uppercase, no trim) in an `<input>` before the primary button is enabled. Modal contains: red `[role="alert"]` banner "⚠ 此操作不可撤销 — 文件将从磁盘真删除，没有 in-app restore", first 10 paths listed verbatim + `+ N 个其他文件…` overflow tail, the typed-DELETE input, and red primary `永久删除 N 个文件` button. On confirm: `for (const p of paths) await hardDeleteMedia(p)`, per-file try/catch tallies ok/fail (mirrors FR-91 batch-delete pattern — single failure does not abort batch), toast `已永久删除 X / 失败 Y（详见 console）`, close modal, exit select mode, `onChange()` to bump `App.refreshKey` for a tree refetch. Backdrop click and `×` close are disabled while `busy`.
  - **Sidebar entry point** — the existing `ai_videos/_deleted/` directory row (detected via `dramaPathParts[1] === "_deleted"`, mirroring the `_actors/` detection) renders a sibling `🧹 永久清理` button (`className="drama-rename-btn"` to inherit the same chip styling) that `e.stopPropagation()` + `navigate("/deleted")`. The default disclosure-triangle click still toggles the tree row's expansion — only the button navigates. The button is the ONLY in-app surface; no right-click menu, no `/file/...` overlay.
  - **Coverage with FR-92 / FR-9i**: `_deleted/_actors/actor_NNNN/` (from FR-9i actor soft-delete) contains both `.jpg` (in `MEDIA_EXTENSIONS`) and `.md` (not). Hard-delete only purges the jpg — the `.md` raises `extension_not_allowed` at `_validate_media_source`. v1 accepts this asymmetry (the recycle bin clears the heavy bytes; orphan sidecars are a follow-up).
  - **No new audit / event surface** — the webapp is not part of the `agent_team` state machine; failures land in server log + frontend console.
- **FR-95** (follow-up 043) **ActorView assignments section + per-actor assign / unassign + delete refusal**. The `ActorView` (FR-92) gains a third panel "🎬 角色分配 (N)" below the metadata + prompt panels. On mount, `ActorView` calls `GET /api/actors/assignments?actor_id={id}` (FR-9s) and renders one row per assignment as `{drama} / {role}` (plus optional `notes` and a `⚠` glyph when `character_folder_exists === false`). Each row has a "✕ 取消" button that calls `DELETE /api/casting/assign` (FR-9h). A "＋ 添加分配" button reveals an inline form with two cascading `<select>`s: drama (populated from `lib/dramas.ts::extractDramas(tree)` — same source as `ActorGrid`'s bulk-assign modal, follow-up 030) + role (the selected drama's `characters/c{N}_*` subfolder names); plus a `notes` textarea (≤500 chars). Confirm calls `POST /api/casting/assign` with `path: ai_videos/{drama}`, `role`, `actor_id`, `notes`. On success the form closes, `onSaved()` bumps the tree refresh key, and `loadAssignments()` re-fetches. **Delete-button gating**: when `assignments.length > 0`, the header `🗑 删除` button is disabled with tooltip `actor 当前已分配到 N 个角色，无法删除（请先取消所有分配）` — visual reinforcement of the server-side 409 returned by FR-9i. The dramas list comes from a new shared module `src/lib/dramas.ts` (factored out of `ActorGrid.tsx` so both surfaces use one implementation). `App.tsx` passes `tree` through `<Reader>` to `<ActorView>`. The end-to-end side-effect chain on a successful assign is: (a) `casting.md` upsert; (b) `_cast.md` written under the character folder (per FR-9g amended); (c) tree refresh shows the new `_cast.md` leaf; (d) ActorView assignments list shows the new row.
- **FR-93** (follow-up 036) **Actor folder collapsed to a single leaf node** in the sidebar tree. Backend `TreeWalker._walk_filtered` detects immediate child directories of `ai_videos/_actors/` whose name matches `^actor_\d{4,}$` and emits a single non-recursive leaf node `{type: "actor", name: <actor_id>, path: "ai_videos/_actors/<actor_id>/<actor_id>.md", face_path: <first jpg/png/webp under the folder> | null, children: []}` instead of descending into the folder. `face_path` is filled by a lexicographic scan of the folder's files matching `_IMAGE_EXTENSIONS`; legacy `actor_NNNN.jpg` and the follow-up 033 `{ethnicity}__{gender}__{age_range}.jpg` filename both qualify, and `null` is recorded when no face image exists yet (mid-generation crash). Frontend `TreeNodeType` adds `"actor"` and `TreeNode` gains an optional `face_path?: string | null`. `linkResolver.collectFilePaths` includes both `node.path` (the md) and `node.face_path` (when present) in the returned `knownPaths` list so existing `ActorView.findFaceImage` resolution keeps working. `Sidebar.tsx` treats `type === "actor"` as a leaf (no disclosure triangle, click → `onSelect(node.path)` → Reader → `ActorView`); the existing follow-up 026 `🗑` delete button continues to render via the same `actorId` detection, now keyed on `type === "actor"`. The `_deleted/_actors/` subtree is exempt — its actor folders keep the regular recursive directory shape. `ActorView` (FR-92) gains a sibling `🗑 删除` button in its header that mirrors the sidebar delete: `window.confirm` → `POST /api/actors/delete` (FR-9i) → on success, `navigate("/")` + `onSaved()` so the sidebar reloads without the deleted actor row. Failure renders an inline red alert with `detail?.kind` or the error message. No new API surface; ActorView and Sidebar both reuse FR-9i.
- **FR-91** (follow-up 028 + 030) `ActorGrid` — paginated grid view of the actor pool at React route `/actors` (independent of the `/file/*` Reader route). On mount, fetches the full pool via `GET /api/actors` (FR-10b) and renders one tile per actor in a responsive CSS grid (`grid-template-columns: repeat(auto-fill, minmax(180px, 1fr))`). Default ordering is by `id` ascending (matches the endpoint's response order). Each tile is a `<button>` containing the actor thumbnail (`<img src="/api/media?path={image_path}&mtime={mtime}" loading="lazy">`), the `actor_NNNN` id, and a chip row with the four most-identifying attributes (`ethnicity / gender / age_range / look`); `style` and `notes` are intentionally kept off the tile to maximize visual density for comparison and live on the detail view. Tile click navigates to `/file/{image_path}` so the existing Reader image view becomes the detail surface (zero new detail UX). **Filter chips** (follow-up 033): three filter dropdowns in the grid header (民族 / 性别 / 年龄段) with a "全部" default; client-side filtering on the in-memory actors list; changing a filter resets page to 0; header count displays `filtered / total`. **Pagination** at 50 tiles per page (follow-up 032 bumped from 12); controls render only when `actors.length > 50` (per follow-up 032) and consist of first / prev / `第 N / M 页` indicator / next / last buttons; `aria-live="polite"` on the indicator. **Empty / loading / error** states each render a distinct surface: empty → friendly text plus a pointer to the sidebar 🎭 button; loading → `加载中…`; error → red banner + retry button (`reloadKey` state-bump re-runs the fetch). State is in-memory only — page index is NOT persisted in the URL or localStorage in v1; navigating away and back returns to page 1. **Select mode + bulk operations (follow-up 030)**: a "✅ 选择" header button toggles a `selectMode` state. While in select mode, tile click toggles membership in a cross-page `selectedIds: Set<string>` instead of navigating; tiles render a checkmark overlay and a blue selected-border; a sticky footer bar shows the selected count plus "全选 / 全清 / 🗑 批量删除 (N) / 🎬 分配角色 (N) / ✕ 退出选择" buttons. **Bulk delete** confirms once via `window.confirm("Delete N actors? ...")` and then loops `POST /api/actors/delete` (FR-9i) for each selected id — failures are reported per-actor without aborting the batch (mirrors the follow-up 011 batch-archive pattern). **Assign character** opens a modal with two dropdowns: drama (populated from the parent App's `tree` prop — immediate non-`_` children of `ai_videos/`) and character (the selected drama's `characters/c*/` subfolder names, regex `^c\d+(_.*)?$`); confirming loops `POST /api/casting/assign` (FR-9g) once per selected actor with `role = character_folder_name`. Since a per-drama `casting.md` already supports many-to-many via the actor_id field, one actor can be cast in multiple dramas without any new data store. Selection state is cross-page (selecting on page 1, navigating to page 2, and confirming keeps both pages' selections).

### Voice pool + casting (follow-up 115) （已删除，follow-up 233）

Mirror of the actor pool (FR-9f – FR-91 / FR-95) for the auditory identity leg of the character-bible triad. **Crucial distinction from actor pool**: no outbound HTTP. All voice generation is local Chinese-prompt composition; the user takes the generated prompt to an external AI voice model (ElevenLabs / MiniMax / CosyVoice / OpenAI TTS / etc.) to render audio and drops the resulting `.mp3` / `.wav` back into the voice folder for in-grid preview. None of the Kling / provider / 429-retry / rate-limit machinery applies.

- **FR-9v** `POST /api/voices/generate` — batch-generate voice profile prompts via **local text composition** (no external API). Body `{count: 1..50, archetype, gender, age_impression, tone?, pace?, pitch_register?, signature_inflection?, emotion_default?, notes?, seeds?}`. The 5 closed-enum fields (`archetype` / `gender` / `age_impression` / `pace` / `pitch_register` / `emotion_default`) are validated server-side per FR-86v; `tone`, `signature_inflection`, `notes` are free-form Chinese strings; `seeds` (optional) lets `preview-prompts` → `generate` round-trip produce byte-equal prompts the same way FR-9f does for actors. Backend per-voice flow: (1) race-safe ID allocation via `mkdir(exist_ok=False)` walking forward from `_next_voice_id_num()` (same pattern as actor `_allocate_actor_id`); a `_reap_incomplete_folders()` sweep at batch top drops stale md-less folders left by killed batches. (2) Variance injection seeded by the per-voice seed — draws fragments from archetype-keyed pools (timbre, breath quality, vowel coloration, accent dialect, signature inflection examples, character vibe descriptors, suitable-genre hints) and assembles a Chinese prompt string typically 400–800 chars. The `archetype` value drives a `_VOICE_ARCHETYPE_BIAS_ZH` overlay on the variance pools (parallel to the actor `_LOOK_FEATURE_BIAS_ZH` overlay introduced by follow-up 077) so 陰柔太監音 vs 雄壯將軍音 vs 柔美宮主音 produce systematically different prompts even when other fields match. (3) The assembled prompt + chosen attrs are written to `ai_videos/_voices/voice_NNNN/voice_NNNN.md` with the same Chinese metadata-table styling as actor sidecars (`字段 | 值` rows + fenced "生成 prompt" block). No audio file is written by the backend — the user drops the rendered sample in later via FR-9v5 or by manual copy. Per-voice failure modes: `alloc_failed`, `write_failed`. NO `http_failed` / `empty_response` / `resize_failed` (no HTTP). Response: `{generated: [{id, sidecar_path, attrs, seed}], errors: [{requested_id, message}]}`. Status: `200` (request shape valid, even on partial failures), `400 invalid_attribute`, `405 method_not_allowed`, `500 voices_dir_unwritable`.
- **FR-9v2** `POST /api/voices/preview-prompts` — dry-run prompt composition. Same body shape as FR-9v (sans `seeds`). Computes a fresh `base_seed = int(time.time() * 1000)` and returns `{prompts: [{seed, prompt}]}` without writing any files. Frontend uses this to drive a preview-then-confirm modal (mirrors FR-9j for actors). On confirm the frontend re-calls FR-9v with `seeds=[previewed_seeds]` to guarantee byte-equal output. Status: `200`, `400 invalid_attribute`, `405 method_not_allowed`.
- **FR-9v3** `POST /api/voices/generate-diverse` — diverse-mode bulk generation. Body `{count: 1..50, gender?, age_impression?, notes?}`. Mirrors actor diverse mode (follow-up 053 / 064): cycles across the archetype enum so the produced batch is evenly spread across `effeminate_eunuch / mighty_general / gentle_palace_mistress / aged_master / young_jianghu_swordsman / noble_emperor / cold_assassin / coquettish_concubine / wise_elder_monk / cunning_advisor`. When `gender` is omitted, archetype's gender hint is used. Response shape matches FR-9v.
- **FR-9v4** `POST /api/voices/delete` — soft-delete a voice folder. Body `{voice_id: "voice_NNNN"}` (shape `^voice_\d{4,}$`). Mirrors FR-9i: refuse-on-assignment via `casting.find_voice_assignments_for_voice(voice_id)` (non-empty → `409 voice_is_assigned`); on pass, atomic `Path.rename` to `ai_videos/_deleted/_voices/voice_NNNN/`. `_next_voice_id_num` only scans `_voices/`, so deleted IDs become available for reuse. Status: `200`, `400 invalid_voice_id`, `404 voice_not_found`, `409 voice_is_assigned`, `409 target_exists`, `500 move_failed`, `405 method_not_allowed`.
- **FR-9v5** `POST /api/voices/{id}/audio` — multipart upload of a single audio sample for an existing voice profile. Accepts `multipart/form-data` with a single `audio` part whose filename ends in `.mp3` / `.wav` / `.m4a` (extension allowlist enforced server-side; non-allowed → `400 extension_not_allowed`). Body cap: **10 MiB** (audio is larger than markdown; `PUT /api/file`'s 1 MiB cap does NOT apply). Server writes to `ai_videos/_voices/voice_NNNN/voice_NNNN.<ext>`, replacing any prior audio sample with the same stem (only one sample per voice in v1). Updates the sidecar's `audio_sample` row to point at the new filename (atomic temp+replace). Response: `{voice_id, audio_path, byte_size}`. Status: `200`, `400 invalid_voice_id` / `400 extension_not_allowed` / `400 missing_audio_part`, `404 voice_not_found`, `413 body_too_large` (>10 MiB), `500 write_failed`, `405 method_not_allowed`. Origin/Host gate applies. No If-Unmodified-Since (single-file overwrite; race acceptable since only the user can drop samples).
- **FR-9v6** `POST /api/casting/assign-voice` + `DELETE /api/casting/assign-voice` — voice-to-character binding, parallel to FR-9g / FR-9h. Upserts into `ai_videos/{drama}/casting.md` with a `voice_id` column alongside the existing `actor_id` column (one row per role, both `actor_id` and `voice_id` optional). Body `{path, role, voice_id, notes?}` for assign; `{path, role}` for unassign-voice. On successful assign, the backend also writes/updates `ai_videos/{drama}/characters/{role}/_cast.md` to include a "🎙 配音" section linking the voice sidecar + embedding the audio sample (`<audio>` markup) when present. Status codes mirror FR-9g/FR-9h with `invalid_voice_id` added.
- **FR-9v7** `GET /api/voices` — list every voice in the pool. Response: `{voices: [{id, archetype, gender, age_impression, tone, pace, pitch_register, emotion_default, notes, sidecar_path, audio_path, mtime}]}`, ordered by `id` ascending. `audio_path` is `null` when no sample has been dropped yet. Mirrors FR-10b for actors.
- **FR-9v8** `GET /api/voices/assignments?voice_id=voice_NNNN` — list every drama+role this voice is assigned to. Mirrors FR-9s. Drives the per-voice delete refusal in FR-9v4 and the VoiceView assignments panel.
- **FR-86v** Voice attribute schema is closed (validated server-side; dropdowns offer exactly these options):
  - `archetype` ∈ {`effeminate_eunuch`, `mighty_general`, `gentle_palace_mistress`, `aged_master`, `young_jianghu_swordsman`, `noble_emperor`, `cold_assassin`, `coquettish_concubine`, `wise_elder_monk`, `cunning_advisor`} (initial enum; extensible). Each value carries a Chinese display label (e.g., `effeminate_eunuch` → 陰柔太監音).
  - `gender` ∈ {`male`, `female`, `neutral`}
  - `age_impression` ∈ {`child`, `teen`, `young_adult`, `middle_aged`, `elderly`}
  - `pace` ∈ {`slow`, `medium`, `fast`}
  - `pitch_register` ∈ {`low`, `mid`, `high`}
  - `emotion_default` ∈ {`calm`, `authoritative`, `playful`, `menacing`, `mournful`, `flirtatious`, `solemn`, `whimsical`}
  - `tone`: free-form Chinese (e.g. 沉穩 / 尖利 / 渾厚 / 沙啞). May be empty.
  - `signature_inflection`: free-form Chinese (e.g. 喉音偏重 / 鼻音重 / 句尾上揚). May be empty.
  - `notes`: free-form string, may be empty.
- **FR-87v** `_voices` is a system folder per the convention extended in FR-87. Sidebar emits "🎙 生成配音" + "🔲 网格" buttons on the `_voices/` row; no drama-import / rename buttons. Each `ai_videos/_voices/voice_NNNN/` immediate child collapses to a single sidebar leaf (`TreeNode { type: "voice", path: "ai_videos/_voices/voice_NNNN/voice_NNNN.md", audio_path: <first .mp3/.wav/.m4a in the folder> | null, children: [] }`, parallel to FR-93). Clicking the leaf opens VoiceView; the leaf row also renders a "🗑" delete button calling FR-9v4.
- **FR-88v** `VoicePoolGenerator` (modal). Same shape as `ActorPoolGenerator` (FR-88) — primary button triggers preview-prompts first; preview modal lists `{seed, prompt}` cards; "✓ 确认发送 (N)" starts the actual generation with `seeds=[previewed_seeds]`. Six dropdowns (archetype / gender / age_impression / pace / pitch_register / emotion_default) + two free-form Chinese text inputs (tone, signature_inflection) + a `notes` textarea + a `count` number input (1–50, default 5). Two pickers at the top: **生成模式** = 统一 (Unified — all fields settable) / 多样 (Diverse — only count + optional gender + notes, calls FR-9v3) — parallel to the actor unified/diverse split per follow-up 064. **Worker pool**: since voice composition is local (no external rate limit), concurrency defaults to `min(count, 32)` (vs. actors' `CONCURRENCY=9` which matched Kling's API limit). Progress + result-toast UX matches FR-88.
- **FR-91v** `VoiceGrid` — paginated grid at React route `/voices`. Mirrors `ActorGrid` (FR-91). On mount fetches FR-9v7; renders one tile per voice with archetype Chinese label + gender chip + age chip + emotion chip + a small **play button** when `audio_path != null` (clicking the play button calls `new Audio(mediaUrl(audio_path)).play()` without navigating; a single Audio instance is shared so a second play stops the previous one). Tile body click navigates to `/file/{sidecar_path}` so VoiceView (FR-92v) becomes the detail surface. Filter dropdowns: 角色类型 (archetype) / 性别 / 年龄段 / 情绪 (with "全部" default). Pagination at 50/page (matches actors). Select mode + cross-page selection + sticky footer (🗑 批量删除 / 🎬 分配角色 / ✕ 退出选择), same as FR-91. Bulk-assign-character uses FR-9v6 once per selected voice.
- **FR-92v** `VoiceView` — read-only dedicated view at path `^ai_videos/_voices/voice_[^/]+/voice_[^/]+\.md$`. Three panels (or stacked under 820px): (1) optional `<audio controls src={mediaUrl(audio_path)}>` rendered above the metadata when `audio_path` is non-null, with a single "📎 上传新样本" button that opens the file picker → multipart POST to FR-9v5; when `audio_path` is null, renders an empty drop-zone with "尚未上传配音样本 — 拖入 .mp3 / .wav / .m4a 或点击选择" text accepting drag-drop or click. (2) `<dl>` metadata table parsed from the sidecar (same renderer as FR-92 ActorView). (3) "生成 prompt" card with the first fenced code block + 📋 Copy button (same as FR-92). Below those, an "🎬 角色分配 (N)" panel mirrors FR-95 (calls FR-9v8 + FR-9v6). A "🗑 删除" header button calls FR-9v4 (gated identically to FR-95's actor delete refusal). No `Edit` toggle inside the view; the global Reader toolbar Edit button still works for the underlying markdown.
- **No external HTTP / no provider machinery.** Explicitly NOT applicable to the voice pool (follow-ups 018 / 021 / 024 / 025 / 027 / 073 / 112 are all actor-side): no `KLING_*` env vars, no JWT, no SSRF vetting, no Kling 429 retry, no `_validate_outbound_url`, no per-fetch timeout / response-cap. The voice-side surface that DOES need security parity is the multipart upload in FR-9v5: extension allowlist + 10 MiB body cap + EXPOSED_TREE sandbox + Origin/Host gate + symlink-reject on the target path.
- **DDD + CQRS layering.** All files under `projects/ai_video_management/libs/` follow development.md §1 (one file per aggregate per role, one class per command/query file, one method per operation). New files: `apps/api/routes/voice__route.py` (own `APIRouter()` per follow-up 065); `libs/application/commands/voice__command.py` (`VoiceCommand` with `.generate`, `.generate_diverse`, `.delete`, `.upload_audio`); `libs/application/queries/voice__query.py` (`VoiceQuery` with `.list`, `.preview_prompts`, `.assignments`); `libs/application/dtos/voice__dto.py` (voice Qdtos + Cdtos); `libs/domain/value_objects/voice_archetype.py` (enum mirrored to infra per follow-up 067); `libs/domain/repositories/voice__repository.py` (Protocol); `libs/infrastructure/writers/voice__writer.py`; `libs/infrastructure/writers/voice__chinese_prompt.py`; `libs/infrastructure/daos/voice__dao.py`; `libs/infrastructure/errors/voice__error.py` (SRP per follow-up 068). Casting reuses the existing `casting.py` machinery; the voice column in `casting.md` is the only schema delta.

### Locked-block pill （已删除，follow-up 233）

- **FR-65** `MarkdownView` pre-processes the markdown source with regex (multiline + dotall):
  ```
  /【.+? · .+? · 锁定描述符 v\d+】[\s\S]*?禁用 .*?。/g
  ```
  Each match wrapped in `<span class="locked-block" data-version="vN">...</span>` BEFORE handing to `react-markdown`. Rendered with a small "锁定块" pill positioned via CSS `::before` on the wrapper.
- **FR-66** Pill CSS: light-theme compliant; positioned absolute top-right of the block; subtle background `#f3f4f6`; small monospace font; cursor `help` with a tooltip "byte-equality contract — see characters/main.md".

### CJK rendering

- **FR-67** Markdown render container has `lang="zh-Hans"` attribute.
- **FR-68** Font stack: `-apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif`.
- **FR-69** `word-break: normal` (default browser CJK wrapping).

### RegeneratePanel

- **FR-70** Stage selector (dropdown): `intake | interview | research | spec | validation_strategy | execution`.
- **FR-71** Module multi-select (per stage): renders the per-stage module slugs (port from `stages.py`).
- **FR-72** Mode toggle: `INTERACTIVE` (default) / `AUTONOMOUS`. Persists in `localStorage` under key `ai_video_management.autonomous_mode.v1` (NOT `spec_driven.autonomous_mode.v1` — keep state separate when both webapps coexist).
- **FR-73** Scope selector visible only when `stage === "execution"` AND `sub_type === "novel"`. Options: `project` (default) / `episode N` (with single number input, validated `≥1`) / `episodes M..N` (with two number inputs, validated `1 ≤ M ≤ N`). When `sub_type === "short"`, scope is hidden and forced to `project`. When `sub_type === None`, scope is hidden and forced to `project` (same as short).
- **FR-74** "Generate" button calls `POST /api/regen-prompt`; response prompt is rendered in a copy-ready dark `<pre>` block (carve-out from light theme per `agent_refs/project/development.md` rule 1 — fixed dark palette, NOT `prefers-color-scheme`-driven).
- **FR-75** Copy button on the prompt block uses `navigator.clipboard.writeText`; same `aria-live` pattern as ShotPairView.

### Editor （已删除，follow-up 233）

- **FR-76** Same UX as spec_driven `Editor.tsx`: textarea + save button. PUT with `If-Unmodified-Since`. 409 → toast: "file changed externally — Reload?".
- **FR-77** Hidden when current view is `image-ref` and target is an image file (FR-64).

### Cross-tree counterpart link

- **FR-78** When viewing a file under `ai_videos/{name}/`, the Reader's top toolbar shows "查看规格" link → `?file=specs/ai_video/{name}/`. When viewing a file under `specs/ai_video/{name}/`, NO reverse link in v1 (deferred to v2).

### Theme

- **FR-79** Light-theme chrome per `agent_refs/project/development.md` rule 1: `:root { color-scheme: light; }`, NO `@media (prefers-color-scheme: dark)` overrides on chrome surfaces.
- **FR-80** Dark `<pre>` carve-outs (regen-prompt panel + markdown code blocks + code view): fixed dark palette, NOT OS-toggled. WCAG AA contrast verified.

### Make targets

- **FR-81** `Makefile` targets at project root: `install`, `install-backend`, `install-frontend`, `run-prod`, `run-backend`, `run-frontend`, `run` (alias for `run-backend`), `test-backend`, `test-frontend`, `e2e`, `boot-smoke`, `clean`. Same shapes as spec_driven Makefile (port verbatim).

### Tests

- **FR-82** Backend pytest under `backend/tests/`: unit + boundary tests against EXPOSED_TREE (port spec_driven test files for `repo_root`, `safe_resolve`, `exposed_tree`, `tree_walker`, `file_reader`, `file_writer`, `promotions`, `regen_prompt`, `api_security`); add new tests for `sub_type_lookup` + ai_video-specific regen-scope variants.
- **FR-83** Boot-smoke test: `make boot-smoke` runs a pytest that starts the backend, hits root + `/api/tree`, asserts 200 + expected shape.
- **FR-84** Frontend Vitest unit tests for `shotPairing`, `shotlistParser`, `linkResolver`.
- **FR-85** Playwright e2e suite at `frontend/e2e/`: at minimum (a) browse-to-shot-pair flow, (b) shotlist-table-row-click navigation, (c) image-ref view with both image-present and image-absent cases, (d) regen-prompt scope toggle for short and novel, (e) Origin/Host gate rejection at 8765.

### Per-dimension AI prompt refinement (follow-up 117) （已删除，follow-up 233）

- **FR-96** Shot **视频 prompt** is authored as a basic skeleton at stage-6 generation per `agent_refs/project/ai_video.md` rule #12.4 (2026-05-31 amendment): every rule-#12.4 field present; 场景 / 镜头 / 动作(≥1 beat) / 台词 / 比例 / 时长 substantive; descriptive dimensions (运镜, multi-beat 动作, 光线/色调, 节奏, 渲染样式) emitted as a one-line stub to be refined in-app. This is a content/generation contract, not webapp code.
- **FR-97** `POST /api/prompt/suggest` — body `{dimension, current_value?, shot_context?, prompt_body?, drama?, scene?, count?}`; resolves to a read-only `PromptQuery.suggest_refinements` that calls the Anthropic Messages API (official `anthropic` SDK, system block marked `cache_control: ephemeral`) and returns `{dimension, suggestions: [{value, rationale}]}`. Model from `ANTHROPIC_SUGGEST_MODEL` env (default `claude-sonnet-4-6`); key from `ANTHROPIC_API_KEY` in `apps/api/.env` (same env file + loader as the Kling keys, FR-9f).
- **FR-98** Error mapping: missing key / SDK → `503 {kind: "suggestion_unavailable"}`; empty dimension → `400 {kind: "invalid_suggestion_request"}`; LLM call/parse failure → `502 {kind: "suggestion_failed"}`. The endpoint never writes files; it is suggestion-only.
- **FR-99** In `PromptStructuredEditor` (only when `blockKind === "video"` and shot context is supplied), each refinable dimension field (镜头/运镜/动作/台词·字幕/光线·色调/节奏/渲染样式) shows a `✨ 推荐` button opening a panel that fetches suggestions, lists them as selectable cards (value + rationale), and on confirm merges the chosen value into the field — **smart merge: empty field → fill, non-empty → append on a new line** — then persists via the existing per-block Save (PUT `/api/file` + If-Unmodified-Since).
- **FR-100** Graceful degradation: with no `ANTHROPIC_API_KEY`, the ✨ panel surfaces "未配置 ANTHROPIC_API_KEY" and all other editing/saving is unaffected. 起始帧/结束帧, actor, scene, character structured editing never show ✨.

### Episode concat — stitch shot renders into one episode mp4 (follow-up 118) （已删除，follow-up 233）

- **FR-101** When viewing any markdown file directly inside an episode folder (path matches `^ai_videos/[^_][^/]+/episodes/ep\d+/[^/]+\.md$` — i.e. `episode.md` / `shotlist.md` / `script.md` / `dialogue.md` / `publish.md`, but NOT the per-shot `shots/shotNN/shotNN.md`), the Reader toolbar shows a `🎬 合成本集视频` button. It calls `POST /api/concat-episode` with the current file path. The button is anchored on episode-level files (not a folder page) because the webapp has no folder view; the backend derives the episode dir from the path's `episodes/ep{NN}` ancestor regardless of which episode-level file triggered it.
- **FR-102** `POST /api/concat-episode` — body `{path}` (any path under the episode folder). Resolves to `EpisodeCommand.concat` → `EpisodeConcatBuilder` (new write-side `episode` aggregate). The builder derives the episode dir from the path's `episodes/ep{NN}` ancestor, walks `shots/shot{NN}/` in lexicographic order, and per shot selects the **newest** (`st_mtime`) `.mp4` directly resolvable under that shot's `renders/` subfolder. `archive/` segments are excluded; a `shot{NN}_chars.mp4` sitting in the shot folder root (not `renders/`) is never considered. Shots with no `renders/` mp4 are skipped (reported, non-fatal).
- **FR-103** The selected full-length clips are ffmpeg-concatenated (concat *filter*, no trim; per-input `setpts→scale→pad→setsar→fps` + `asetpts→aresample→aformat`, anullsrc for audio-less inputs) into `ep{NN}.mp4` (720×1280 9:16, H.264 + AAC, `+faststart`) written to the episode folder. Existing `ep{NN}.mp4` is overwritten (`ffmpeg -y`); output lives outside `shots/` so re-runs never re-ingest prior output. Response: `{episode, out, used:[{shot,video}], skipped:[{shot,reason}]}`.
- **FR-104** Error mapping (app_factory handlers): not under `episodes/ep{NN}/` → `400 {kind:"not_an_episode"}`; malformed/sandbox-rejected path → `400 {kind:"invalid_path"}`; missing episode dir → `404 {kind:"not_found"}`; no shots/ or empty → `400 {kind:"no_shots"}`; no shot has a render → `400 {kind:"no_shot_videos"}`; ffmpeg binary missing → `500 {kind:"ffmpeg_missing"}`; concat failure → `500 {kind:"concat_failed"}`.
- **FR-105** (drama production console) `POST /api/select-drama-takes` — **全局定版**: lock every episode's takes in one drama-wide pass. Body `{path}` (any file/folder under `ai_videos/{drama}`; drama-scope validation reuses `InvalidBatchScopeError` → `400 invalid_batch_scope`, like FR for export-production). `DramaTakesCommand.select_all` → `DramaTakesSelector` walks `episodes/ep{NN}/` (via `drama_layout.episodes_dir`, both flat-root and staged `5_6_分镜与prompt/` layouts) and delegates each episode to the SAME per-episode `EpisodeTakesSelector` the single-episode 定版 uses (no drift) — each shot's newest `renders/` mp4 is copied to a stable `shot{NN}.mp4` (`renders/` untouched). A single episode failing (no shots / no render mp4) is reported, not fatal — the other episodes still lock. Does NOT concat. Response: `{drama, outcomes:[{episode, episode_rel, ok, selected, skipped, reason}]}` (`reason` = the per-episode `EpisodeDomainError` class name when `ok=false`). Status: `200` (even on partial per-episode failure), `400 invalid_batch_scope`, `405 method_not_allowed`. Surfaced as the `🔒 全局定版` button on the `DramaDashboard` main page.
- **FR-106** (drama production console) `POST /api/list-drama-episodes` — list a drama's episodes to drive the dashboard's per-episode 拼接成片 rows. Body `{path}` (same drama scope + validation as FR-105). `DramaEpisodesQuery.list` → read-only `DramaEpisodesReader` walks `episodes/ep{NN}/` and reports `{episode, episode_rel, shots, locked, has_master}` per episode — `shots` = `shot{NN}` subfolder count, `locked` = shots with a 定版 `shot{NN}.mp4`, `has_master` = stitched `ep{NN}.mp4` exists. Response: `{drama, episodes:[…]}`. Status: `200`, `400 invalid_batch_scope`, `405 method_not_allowed`. The `DramaDashboard` renders one row per episode (status + a `🎬 拼接成片` button that calls `POST /api/concat-episode` (FR-102) with that episode's `episode_rel`, defaults `lang=original, rife=false, plan=null`; disabled when `locked=0`).
- **FR-107** (follow-up 280) Lazy tree. `GET /api/tree?lazy=1` returns the navigation skeleton plus the first real folder levels — two below a drama root; shot folders list their direct entries with deeper folders as stubs; any deeper folder is a stub `{type:"directory", path, children:[], lazy:true}` (listed only when a full walk would list it; keeps its label and obsolete mark). `GET /api/tree/subtree?path=ai_videos/…&depth=N` returns that folder with `N` levels expanded (`depth=0` = everything); `400 not_in_ai_videos` outside `ai_videos/` or with `..`, `404 not_found` for a missing / excluded / symlinked folder. Without `lazy` `/api/tree` is unchanged. The SPA loads the lazy tree, fills a stub when it is opened (sidebar), on the way to an opened file (plus that file's own sub-folders for the sibling panel), for the character gallery (each character folder) and the recycle bin (`_deleted` in full); a link into a still-unloaded folder is not flagged broken.
- **FR-108** (follow-up 280) Live changes. `GET /api/events` is a server-sent-event stream: one background watcher per process (watchfiles) on `ai_videos/`, debounced ~0.7 s, sends `event: change` with `{"paths":[repo-relative…]}` (`.git` / `__pycache__` / `node_modules` / `*.part` / `*.tmp` dropped; a subscriber that falls 64 batches behind gets `["*"]` = refresh everything), a `retry: 3000` line first and a `: ping` comment every 15 s. The SPA shares one `EventSource` across same-origin tabs through a SharedWorker (follow-up 456), with one-per-page fallback when unavailable. Page exit/return releases/resumes its port; the last subscriber closes the stream. The dev proxy closes its upstream SSE when the browser disconnects. Multi-tab playback checks keep real events enabled. Update behavior: the tree refetches the base when a change lands outside every lazy stub and refetches each opened folder that contains a changed path; the episode page refetches its data quietly (no blank, playing videos keep playing — the media cache-buster is not bumped on live updates); the edit panel refetches cuts; the reader reloads an open text file.
- **FR-109** (follow-up 284) 人物与道具的一层分组目录。`characters/` 与 `props/` 下的卡目录可直接放，也可放在一层不带键的分组目录下（`characters/近卫_sentinel/c65_Axe/`、`props/中立_neutral/p1_极速神符/`）；分组本身不是资产。判定只在 `libs/common/asset_group.py`（`grouped_dirs` / `character_dirs`，生产工具 `tools/*.py` 也引用它；前端 `lib/dramas.ts` `characterFolders`）：带键子目录是资产，不带键且含带键子目录的是分组（只下钻一层），不带键也不含带键子目录的照旧当资产，平铺剧行为不变。角色画廊列表与一键重生、三视图提取按钮判定、Downloads 导入候选、镜头参考解析（人物卡、道具卡）、系列冲突扫描都按此列卡；角色画廊按分组分段显示，文件树照常显示分组层。`background/` 本已任意嵌套，不变。
- **FR-110** (follow-up 286) 人物卡「样片与正片」。`GET /api/character-reel?path={人物目录}`（`…/characters/[{分组}/]{cN|mN}_…`，否则 `400 {kind:"not_a_character_dir"}`）返回 `{name, path, turntable, skills[], cuts:{draft[], final[]}, watch[]}`：`turntable` ＝ `{卡}_turntable.mp4`；`skills` 按 `skills/k{号}_…` 键号排，每个带技能名（`{目录}.md` 首个 `# ` 行）、图标（`icon/{键}_icon*.png`）、峰值图（`{目录}_peak.png`，否则版本号最大的 `_peak_v{N}.png`）、`drafts` 全部草稿与 `finals` 全部正式条（新的在前，读法同镜头生成记录 `ShotRendersReader`）、`final` ＝ 最新正式条；每条带 submit_id 前 8 位、积分、生成时间（`downloaded_at`，否则目录名时间戳）、时长（`duration_s`，没有为 null）。`cuts` ＝ 人物目录 `demo/edit/{draft,final}/cut_v{N}.json` 全部版本（follow-up 288：没有分集的剧把英雄 demo 放人物目录；`episode: "demo"`、`own: true`，排在前面）＋ `{剧}/episodes/ep*/edit/{draft,final}/cut_v{N}.json` 中任一 `events[].clip` 在人物目录下的版本（各组内新版本在前；剧没有 `episodes/` 照常），带 `note`、时长、成片（`output.file` 或 `output.files.clean.path`，文件不在为空）。SPA 在人物卡正文页（`{卡}/{卡}.md`）顶部显示「样片与正片」三个标签：正片 / 样片（按技能分组，含峰值图）/ 剪辑拼接（正片剪辑、草稿剪辑分开，人物目录的剪辑标「人物 demo」）；视频走 `/api/media`，时长缺省由播放器元数据补；`watch` 下的文件变化自动重取。只读；没有任何技能草稿或正式条的人物不显示。
- **FR-111** (follow-up 293) 资产总览。`GET /api/asset-overview?drama={剧根}`（`ai_videos/{剧}` 或系列成员；否则 `400 {kind:"invalid_drama_path"}`，不存在 `404`）返回 `{drama, sections[], watch[]}`：`sections` 固定为人物 / 背景 / 道具三节，人物与道具取 `{characters|props}/[{分组}/]{键}_{名}/`（有 `{目录}.md` 或图片 / 视频才算），背景取 `background/` 下任意深度的 `bg{N}_{主体}/`，系列成员连同 `_series/` 的（分组名前缀 `_series`）。节内按分组排（分组按组内最小键：英雄 c 在 m 前，再按号），组内按键号；每格 `{key, folder, path, card, name, title, portrait, images[], videos[], meta[]}`：`title` 是卡首个 `# ` 行，`name` 取其 ` · ` 前一段（没有卡用目录名），`meta` 是标题前的 `> ` 行；图片与视频只看目录顶层，封面为 `{目录}.{ext}`，否则以目录名开头的图，否则第一张，图片封面在前其余按自然序，视频新的在前。SPA `/assets?drama=`（剧页「🗂 资产总览」；六模块剧侧栏「1_资产库」点名字也进这里并展开，点箭头只展开，follow-up 294）：每个资产一格（封面 + 键 + 名，有视频标 ▶），可按键 / 名字过滤，顶部按节跳转；点一格开预览（`?open={资产目录}` 可直接打开）：大图可放大，切换该目录全部图片与视频，显示 `meta`，人物另取 `GET /api/character-reel` 列技能（点开看最新正片，没有则峰值图），← / → 按当前过滤顺序切换、Esc 关闭，「打开卡片」进卡正文；`watch` 下的文件变化自动重取。只读；角色画廊（三视图重提）保留不变。

### 外部服务请求日志（follow-up 181）

- 共用调用文档在 `.agents/references/project/paid_services.md`，覆盖 Dreamina CLI、ElevenLabs、Hyper3D/Rodin 与 Cascadeur 本地脚本 API，区分当前官方 API 和本仓库旧接口，不虚构实时费用。
- 每次仓库调用必须先追加 request 事件并落盘，再发送请求；日志写入失败即禁止调用。生成提交、状态查询、余额查询、结果下载及每次重试均留痕；CLI 内部不可观测的 HTTP 请求明确说明边界。
- 记录完整 prompt/台词/代码、实际 JSON/multipart 文本参数或 CLI argv、模型与输出参数、参考顺序/路径/大小/SHA256、时间、目标、PID、超时和请求指纹；媒体本体只记元信息，API key/cookie/签名 URL 鉴权字段脱敏。
- 请求和结果/错误由 request_id 关联；保存任务 ID、状态、返回的费用字段。未返回费用视为未知；提交结果未知不自动重复收费请求。
- 按既有路径归属：每个 epNN 一份 request_log.md；characters、scenes、props、equipment、voices、music、skills 等各自集合根共用一份；系列共用资产归 `_series`，不复制到成员剧。不修改既有剧目录。
- UI 侧栏「请求日志」进入 `/request-logs`，选择范围，最新事件在前，分页展开完整 JSON，可查看原始 Markdown。后端只提供 GET 列表和分页读取；普通文件编辑器和写入 API 禁止覆盖日志。
- 只接入日志能力，不替用户发起生成或增加审批流程；既有生成/剪辑授权规范继续有效。外部未更新插件及用户直接终端/MCP 调用不自动拦截，必须先接入记录入口。

## 全局影视改编知识（follow-up 191）

全局工作流的影视改编模块与侧栏提供 `/workflow/filming` 只读入口，不绑定具体剧或EP。镜头知识（follow-up 213）是目录登记的源页面：`modules/filming-shots.md`（镜头总纲）、`modules/filming-scenes.md`（场）及子页功能镜头、景别、取景、角度与高度、焦点与景深，经通用全局源页面渲染；原 `/workflow/filming/shot-sizes` 重定向到总纲，旧的单篇 `ai_video_shot_sizes.md` 已并入并删除。正文按定义、用途、不是什么、应该/不应该与片例整理；影视改编共用指南引用总纲；不新增filming.json字段、不修改故事、不新增硬性QC。

### 全局工作流导航树（follow-up 193）

#### 跨剧设置目录（follow-up194）

工作流下的三模块可继续展开共用模块指南；其他下一层分类为制作、服务与资源及代理与执行设置（原全局创作规则拆入各组，服务与模型设置、调研与共享资产并入制作组；follow-up 201/202）。共用目录在 `.agents/references/project/workflow_catalog.json`，登记源路径、分类及受控自动发现范围，正文沿用唯一源。新共用skill/参考文件自动出现；仓库级与用户级配置、缺失文件和历史参考显式标注。管理应用开发规则标明用途，不隐式附加到故事生产。

专用只读接口提供目录、源内容及run输入覆盖核对；只接受登记的source_id，拒绝路径穿越、链接与超限文件，不暴露通用任意文件读取。配置JSON/TOML脱敏，Python工具只解析源码常量，不执行。当前配置声明与运行时实际模型/权限分开。

历史输入保留冻结正文与SHA，跨剧来源增加当前全局源跳转；核对页列出每个已留存关联、登记状态与无法核验的索引，不把当前规则替换进旧run。魔兽世界EP1两run各三份共用规则纳入目录；未留存的历史代理上下文继续标未知。剧内世界规则、素材、profile、故事草稿及选用关系保留原归属。

“工作流”从工具栏按钮改为普通一级左nav项；展开后，故事创作、影视改编、Prompt编译为第二层项。影视改编按拍摄单位展开“镜头（shot）”与“场（scene）”；后续内容按子项组织。全局项共用普通树的行样式、缩进、展开/折叠、键盘导航与精确路由高亮，直接打开子项URL自动展开祖先；“折叠全部”包括工作流。故事和Prompt模块各显示对应说明，影视知识页保持只读、原URL可用；全局导航不依赖文件树API成功加载，各剧模块导航保持原有结构。

## Non-functional requirements

- **NFR-1 — Tool / library version pinning.** Backend: Python ≥3.11 (per `str | None` syntax); FastAPI ≥0.110; uvicorn[standard]; pip-only (NO `uv` per CLAUDE.md project rules + spec_driven precedent). Frontend: React ^18, Vite ^5, react-resizable-panels ^4. All other versions inherit from spec_driven `package.json` and `requirements.txt`.
- **NFR-2 — Performance.** (follow-up 280: the full walk had reached ~47k nodes / 8.8 MB / 10 s on every page load; the SPA now uses `?lazy=1` — ~7.8k nodes / 1 MB / ~0.35 s server-side on the same tree — and fetches deeper folders on demand.) `GET /api/tree` returns within 200 ms for trees ≤500 files (current `wukong_juexing` is 17 files; budget is forward-looking). `/api/file` reads any allowed file ≤1 MiB within 50 ms. ShotPairView renders within 300 ms after both partner fetches resolve.
- **NFR-3 — Coexistence with spec_driven.** Both webapps can run simultaneously: spec_driven on 8765, ai_video_management on 8766. Their localStorage keys are namespaced (`spec_driven.*` vs `ai_video_management.*`). Neither imports from the other.
- **NFR-4 — Test parity with spec_driven.** Boot-smoke + unit + e2e all pass against single-process AND backend+frontend-separately modes (one Playwright profile per advertised mode, like spec_driven).
- **NFR-5 — Audit / observability.** No structured logging beyond stdout. The webapp does NOT emit `events.jsonl` — that's the agent_team pipeline's surface, not the webapp's. (The webapp surfaces existing `events.jsonl` content via `/api/file` reads only.)
- **NFR-6 — Bilingual content.** App chrome (sidebar labels, button labels, toolbar text) in English. File content (rendered markdown, prompts, descriptors) in Chinese — passed through unmodified by the webapp; CJK font stack applied. NO auto-translation.
- **NFR-7 — Cross-platform.** Backend runs on Windows 10/11 + macOS + Linux. File path handling uses `pathlib.PurePath` consistently. Tests parameterize over `os.sep`.

## Acceptance criteria summary

Full criteria belong to stage 5. High-level shape:

- **Level 1 — file presence.** All backend/libs/* + frontend/src/* + Makefile + README + tests files exist at expected paths (FR-1, FR-40, FR-41, FR-81, FR-82–85).
- **Level 2 — schema.** API endpoint request/response shapes match (FR-9, FR-10, FR-25, FR-27, FR-30, FR-31, FR-34, FR-35); TreeNode shape (FR-19); regen-prompt body assembly (FR-37–39).
- **Level 3 — security.** Origin/Host gate rejects 8765 + foreign origins with 403 (FR-11); path-traversal probes return 404 (FR-12); extension allowlist enforced on read + write (FR-13); 1 MiB body cap (FR-14); If-Unmodified-Since concurrency (FR-15); markdown sanitization strips raw HTML (FR-16); CSP header on responses (FR-17); image extensions rejected on PUT (FR-28).
- **Level 4 — UI behavior.** Shot-pair view dispatches on regex (FR-50–54); shotlist-table view dispatches and links rows (FR-55–58); image-ref view shows image when present and fallback when absent (FR-59–64); locked-block pill renders on `【...锁定描述符 vN】` blocks (FR-65–66); cross-tree link from ai_videos → specs renders (FR-78); sub-type badge renders correctly per `sub_type_lookup` result (FR-44); regen-scope selector gated on novel sub_type (FR-73).
- **Level 5 — manual walkthrough.** User runs both `make run-prod` and `make run-backend` + `make run-frontend` separately; verifies all 8 primary flows; confirms no console errors / no a11y warnings; visual confirmation of light theme + dark `<pre>` carve-outs.

## Stage-6 work-unit decomposition (preview — stage 5 may rebalance)

| Unit | Outputs | Depends on |
|---|---|---|
| **U1 — backend libs core** | `backend/libs/{repo_root, safe_resolve, exposed_tree, file_reader, file_writer, promotions, sub_type_lookup, stages}.py` + their tests | none (port-verbatim majority) |
| **U2 — backend tree + regen** | `backend/libs/{tree_walker, regen_prompt}.py` + their tests | U1 |
| **U3 — backend api + main + security** | `backend/libs/{api, api_security, main}.py` + `requirements.txt` + boot-smoke test | U1, U2 |
| **U4 — frontend scaffolding** | `frontend/{package.json, vite.config.ts, tsconfig.json, index.html}` + `src/{main.tsx, App.tsx, styles/app.css}` | none |
| **U5 — frontend ported components** | `src/components/{Sidebar, Reader, RegeneratePanel, Editor, BrokenLink, Breadcrumb}.tsx` + `src/markdown/*.tsx` + `src/helpers/{linkResolver, qaParser, autonomousMode}.ts` | U4 |
| **U6 — frontend new ai_video views** | `src/components/{ShotPairView, ShotlistTableView, ImageRefView}.tsx` + `src/helpers/{shotPairing, shotlistParser}.ts` + Vitest unit tests | U5 |
| **U7 — Makefile + README + e2e** | `Makefile`, `README.md`, `frontend/e2e/*.spec.ts` | U1–U6 |
| **U8 — voice pool (follow-up 115)** | `apps/api/routes/voice__route.py`, `libs/application/{commands,queries,dtos}/voice__*.py`, `libs/domain/{value_objects/voice_archetype.py, repositories/voice__repository.py}`, `libs/infrastructure/{writers/voice__writer.py, writers/voice__chinese_prompt.py, daos/voice__dao.py, errors/voice__error.py}`, frontend `src/components/{VoicePoolGenerator, VoiceGrid, VoiceView}.tsx`, voice e2e specs | U3, U6 |

Sequential dependency: U1 → U2 → U3 (backend); U4 → U5 → U6 (frontend); U7 last. U1+U4 can run in parallel. U8 (voice pool, follow-up 115) lands after U6 and reuses the actor patterns from U3/U6 — strictly additive, no edits to actor code paths.

## Open questions

None blocking v1. All 12 questions surfaced in the dossier are pre-resolved as judgment calls (see `findings/dossier.md` § Open questions surviving research).

Deferred to potential v2 follow-up:
- Storyboard horizontal-scroll view with `.png` thumbnails per shot.
- Render-API integration with Kling / Seedance / Seedream.
- Cross-publish manager + English-language publish translation.
- Compare-two-ai_videos-projects diff view.
- File-system watcher for auto-refresh.
- Reverse cross-tree link (specs → ai_videos).
- A "compare two shots side-by-side across projects" power-user view.
- User-toggleable theme picker.

## 三模块 POC（follow-up 182–183）

故事 run 机制（共享 profile、run 索引与选用记录、run 页面与 API、`tools/story_run.py`）已于 follow-up 206 整体移除；故事模块从零重写，EP 导航中故事与其他两个模块同样每集直达 story.json。已确定状态仍可记在 EP/state_changes.md。

标识three-module-v1的剧以故事创作、影视改编、Prompt编译替换旧阶段。Research与资产独立；其他剧不批量迁移。
魔兽世界左侧保留0_research、1_资产库、2_故事、3_影视改编、4_prompt编译，并按 follow-up 364 增加「故事板（按集）」，无“EP1 创作”独立入口。2/3/4均为可展开stage目录，点击只展开/收起；当前各含EP1子项，选择子项后主工作区只读展示该集对应产物。集来自实际episodes目录，module/episode参数绑定所选内容；右侧不重复展示模块切换卡片。
统一故事板入口（follow-up 364）：所有三模块剧在剧名下另列「故事板（按集）」→ EP，链接到该集 filming 整集故事板；教学视频在实际存在 `storyboard/storyboard.json` 的期下显示「故事板」，链接到 `/storyboard-preview?path=<知识点>`。两种页面复用同一镜头卡组件，按场铺卡；规划期不显示不存在的教学故事板。
每模块独立JSON；保存/确定仅写当前模块，输入绑定已确定上游版本，冲突返回409。上游变化保留下游内容并显示待更新/等待上游。
故事仅方向及正文。分镜 content.scenes 按场组织，每场为 id（sN）、background（bgN 或空）、location、time、purpose、shots；镜头为 id（stN）、duration、cast（出场人物资产键）、action、blocking、beats、camera、lighting、dialogue，可选 props（道具资产键）与 background（本镜的环境视角，bg 编号；不写沿用场的 background，follow-up 261）。编译固定模板，相同输入、相同参考文件及编译器版本产生相同字节，不调用模型；v5 起每镜编译前读取参考，按上传顺序写在 prompt 最前并存入 prompts.json 的 refs，参考缺失拒绝编译（follow-up 227）；v6 起「参考：」一行，含运动参考（overhead 图；单独要 previz 的镜为 previz 视频，follow-up 281 起默认所有镜头都不做 previz）、每个出场人物的三视图与声样、背景图，人物外观与场景描写取自资产卡的 Shot prompt 段，上限 5000 字（follow-up 228）。v7 起「参考：」行写成 `key_id=>@` 占位，正文按 key_id 指认参考；每镜资料包复制全部参考并填上传编号，管理 UI 每镜显示资料包状态与文件（follow-up 229）。v8 起镜头可带可选 props（道具资产键，如 p475）：每件道具的锚点图排在人物三视图之后进参考行，另起「道具：」行写道具卡的 Shot prompt 外观段，道具卡或锚点图缺失拒绝编译（follow-up 231）。v9 起「要求」行的防分身只约束人物，镜内有动物（m 键）时另写「按「画面」写的数量出现」，负面词写「同一人物出现两次」，同一张卡的几只动物不被压成一只（follow-up 245）。编译可只编一场：只查、只替换这一场，其它场保留；每个编译场记 source（这一场分镜与所依据故事版本的指纹），资料包按场判过期，整集 Prompt 状态在全部场跟上前仍为过期（follow-up 259）。镜头写了 background 时，这一镜的场景图与「场景」段描写取它，缺卡、缺图、缺段拒绝编译；不写的镜不变（follow-up 261）。v12 起镜头可带可选 allow_negatives（剧负面词里的词语列表）：只在这一镜的「负面词」行去掉列出的剧级负面词，列了剧负面词里没有的词拒绝编译，空列表、重复、含逗号的写法保存时拒绝；不写的镜逐字不变（follow-up 282）。

Follow-up195：环境资产从场次概念中分离，魔兽世界资产目录改为 background，其他剧兼容旧 scenes。集→场→镜头层级在影视改编、Prompt 编译导航中展开；查询参数 scene/shot 精确定位。编译结果 content.scenes[].shots[].id 与 prompt 首行使用完整 ep1_s1_st1 key，派生 prompt.txt 位于 episodes/ep01/scenes/s1/shots/st1/。sN/stN 是稳定身份，同场镜头不能重号；调序以数组顺序播放，不能重新编号。下载导入仅按存在且唯一的完整 key 路由到该镜头 renders；未知、不完整或冲突 key 留在下载目录并报原因，其他参考资产 key 不抢占镜头归属。定版、拼接、字幕和计数识别新层级；首尾帧自动传递只在同场。保留旧剧的 shotNN 路径兼容、历史 run 与原媒体内容；不自动编写场次、不确定故事、不提交付费生成。
修改、保存、版本确定与编译通过Claude Code/Codex；UI不提供编辑或写入操作（例外：「审片串联」只在集目录 review_reel/ 下生成派生的审片视频，不改任何模块与生成条，follow-up 260）。

## 全局设置分类与稳定编号（follow-up 198）

工作流仅两类设置根：1_AI Video与2_系统与代码（follow-up 216：代码、工具脚本、软件运行与代理设置归后者，分代理与执行设置、管理应用、制作工具三组）。AI Video前三个子项为1.1_故事创作、1.2_影视改编、1.3_Prompt编译；其他共用制作/服务/资产规则继续归AI Video，代理配置归另一类。具体源三级编号保存在workflow_catalog.json的source_numbers，以scope:path为身份，不以列表位置计算，不重命名正文文件。标题变化保留编号；组号与源号连续并按编号显示，增删迁移后由 `tools/workflow_catalog.py --fix` 整理（follow-up 203）。自动发现未登记编号的项标待编号并被检查拦截；重复/非法号拒绝读取。run展示当前目录对应编号及名称、来源路径、冻结与当前指纹，不回写历史run或冒充当时已记录编号。三模块与历史source_id深链接继续可用，UI只读。

## 故事内容与执行导航（follow-up 200）

1.1故事创作只含三份源：1.1.1总览、1.1.2故事内容（人物动机、目标冲突、行动因果、世界边界、情绪变化、结构推进）、1.1.3执行与验证（输入冻结、创建运行、分工审稿、保存溯源、验证比较、选用交接）；三项平铺在同一层，点开即整篇，不拆主题页、无「查看完整原文」二次跳转（follow-up 205）。不改历史run或profile；旧主题深链接回到模块页。

## 删除旧流程功能（follow-up 233，2026-10-11）

用户要求删除旧流程、从零开始（clean start）。本应用随之删除只服务旧 0–7 阶段流程的功能，上文标「已删除，follow-up 233」的章节不再适用：

- 删除：评测中心（连同 `projects/ai_video_eval`，其需求记录移到 `specs/development/ai_video_eval/`）、编剧室与人物访谈、按块编辑 prompt 与 AI 改写建议、旧 shot 视图（Kling/Seedance 双栏、shotlist、Seedream 立绘、锁定块徽标）、人物视频截断与角色合辑、走查视频抽帧与方位背景板、末帧承接、人物卡烧录、导出 production、承接接缝补帧与评分、Previz 渲染接口、小说下载与小说目录浏览（沙箱只剩 `ai_videos/`）、项目类型徽章、演技库与镜头联动及演技库维护、声音库、公共演员库与选角、旧「出片三步」（定版、拼接成片、字幕）与剧集制作台、整文件编辑器、Downloads 里旧 shotNN 与旧方位背景板路由。
- 保留：集工作流（story / filming / prompts、编译器、资料包、生成记录）、全局工作流目录 / 总览 / 术语表、请求日志、通用浏览（树、文件读、媒体与归档、回收站）、Downloads 导入（renders/<条> 与 bg/p/e/c 资产键）、人物三视图提取与角色画廊、选题调研。剧页的「📥 导入」与「🎭 角色画廊」对六模块剧保留。
- 新增：剧根或系列根目录有 `OBSOLETE.md` 时，树节点带 `obsolete` 标记，侧栏、首页与剧页显示「已过时」徽标；向已过时的剧导入前提示确认。
- 依赖清单（pyproject / requirements / uv.lock / package.json）中已无代码使用的依赖留待单独清理。

## 整集审片串联（follow-up 260）

集页面顶部「审片串联」（URL `view=reel`）：选全集或一场，按分镜场序、镜序取每镜 `renders/` 下最新一条生成（与生成记录同一排序），拼成一条审片视频。

- 每条用 ffmpeg 重编码成统一规格（1280×720 等比缩放加黑边、30fps、yuv420p、AAC 48k 立体声；缺音轨补静音；按源画面长度截断——高码率素材上 `-shortest` 配 `apad` 会让音轨超长），再用 concat 接起来（视频不再编码，音频再编一次）。中间件按「源路径＋大小＋修改时间＋规格版本」缓存在 `review_reel/segments/`，没有清单再用的自动清掉。
- 最新一条打不开（例如还在下载写入）就退用上一条，章节里注明；一条都没有的镜头列为跳过（「还没有生成」/「最新几条都读不出」）。
- 产物 `episodes/epNN/review_reel/{epNN}_{all|sN}.mp4` 与同名清单 JSON（指纹、时长、章节：场、镜头 key、take 目录、起止秒、审核状态、备注；跳过的镜头）与 `.status.json`（进度）；整个目录在 `.gitignore` 里。章节起止按各段容器时长累加，与 concat 的偏移一致。
- 所选各条的路径、大小、修改时间不变（同一指纹）就直接返回上次结果；有了新条或文件变了，状态标「不是最新」，重新生成只重编码变了的段。审核状态读取时按 take 目录换成当前的 review.md 状态行。
- API：`GET /api/review-reel?episode_path=&scene=` 返回状态（none / running / done / failed / interrupted）、进度、清单、是否过期与场次选项；`POST /api/review-reel {episode_path, scene}` 开始（后台线程，经 Origin 守卫），同一份同一时间只跑一个；服务重启后残留的 running 显示为「上次拼接被中断」。视频经 `/api/media`（沙箱路径，支持 Range）播放。
- UI：范围选择、生成按钮（已是最新时不可点）、进度、播放器；右侧章节列表随播放高亮当前镜头，点击跳到该镜起点，另有「镜头页」链接回到该镜的 Prompt 页；下方列出跳过的镜头。

## previz 默认关闭（follow-up 281）

制作工具（`tools/`，不在管理应用内）：`tools/shot_overhead.py` 的 `previz_decision` 默认一律「免」，`planning/previz.json` 写 `previz: false`，编译器用 `_overhead_ref.png` 作运动参考；只有 overhead.toml 写 `[meta] previz = true` 且有 `previz_why` 的镜才要 previz 视频（缺理由报错）。`previz_triggers` 的判据（机位长距离移动、镜内多段硬切、多人同时走动、多对肢体接触、攻防）只写进「免」的理由作复杂镜提示。原因：绿幕人偶的僵硬被模型照搬（shengji EP1 s5 st2）。测试 `tools/tests/test_shot_overhead_previz_default.py`。

## Overhead 与 previz 的手持物（follow-up 262）

制作工具（`tools/`，不在管理应用内）：六模块剧的 overhead.toml 用 `[[carry]]`（who · what · on = 手 / 背 · t0 / t1 · key · len · grip · shape）写清谁什么时候带着什么；手里的盾仍是 `[[actor]] shield`。`tools/shot_overhead.py` 机检 carry 合法、同一件（同 key）同一时刻只在一处（含地上的 `[[prop]]`）、用兵器出手的 `[[hit]]` 那一刻手里有这件；审阅图侧栏列出每人带着什么。`tools/overhead_previz.py` 把它写成 previz 的 `[[角色.持物]]`：在手里的握法跟着那一刻 `[[pose]]` 的持物姿态，背着用引擎新姿态「斜背」（盾「背盾」）；用兵器、不落空的 `[[hit]]` 抄成 `[[命中]]`，渲染自检查兵器真的贴到目标。件的缺省长度与握法表只在 `tools/previz/planschema.py`（`CARRY_KINDS`、`HAND_GRIPS`、`SHIELD_GRIPS`、`BACK_GRIPS`、`SLUNG`）；引擎版本戳 `PREVIZ_ENGINE` 升为 262。

## 两步出片：草稿 → 用户通过 → 正式条（follow-up 265）

制作工具：`tools/shot_take.py submit` 默认 `--stage draft`，按资料包原样以剧 `workflow.json` 的 `prompt.draft_resolution`（缺省 480p）提交；`--stage final`（可带 `--from <条>`）只接受 `generation.json` 的 `stage` 为 draft、`review.md`「状态：」以「通过」开头的草稿条，以 `prompt.resolution`（720p）提交，资料包参考与 prompt 照旧，草稿统一成 1280×720、24fps、无声、≤15 s 一段后追加为最后的参考视频，「参考：」「参考用法：」两行补上它。`generation.json` 记 `stage`、实际分辨率，正式条另记 `from_take`；`shot_take.py approved <集目录>` 列出草稿已通过、还没出正式条的镜头。`tools/shot_pack.py cmd` 只打印草稿命令。

管理应用：`POST /api/shot-take/verdict {take_path, verdict: 通过|不通过}`（写路由，同源闸门照旧）只接受 `ai_videos/…/shots/stN/renders/<条>` 下有 `generation.json` 且 `stage` 为 draft 的条，把 `review.md` 的「状态：」行改成「通过（用户 时间，可出正式条）」或「不通过（用户 时间）」，没有 review.md 就按审核模板新建；生成记录每条显示「草稿 / 正式条」标签与「出自草稿 …」，草稿条有「通过，可出正式条」「不通过」两个按钮，点后重新读取。

草稿放每镜 `drafts/{条}/`（follow-up 266），生成记录与审片串联把 `drafts/` 与 `renders/` 合在一起按时间排。Prompt 编译模块的场次页有「镜头 / 草稿」两个 tab（`tab=drafts`，follow-up 267）：草稿 tab 每镜一格显示最新一条草稿的静音缩略视频、状态与条数，没有草稿的镜头也占一格；点开是放大预览（有声、通过 / 不通过、打开镜头页、← / → 切镜、Esc 关闭）。

## 剪辑模块：草稿剪辑与正片剪辑（follow-up 269）

数据（制作工具 `tools/scene_cut.py` 写，魔兽世界 follow-up 061）：每场 `{集}/scenes/{场}/edit/{draft|final}/cut_v{N}.json`，草稿剪辑只用各镜 `drafts/` 的条、正片剪辑只用 `renders/` 的条；决定里 `stage` 须与目录一致，`phase`、`version`、`base_version`、`status`、`approved_by`、`events`（条、入出点、可选 `audio_in/audio_out`、理由、notes；`placeholder` 为缺镜占位，带 `duration` 与 `text`）、`intentional_violations`、`output.files.{clean,label}.path`（同目录文件名）。

管理应用：`GET /api/scene-cuts?episode_path=` 按分镜顺序列出每场的 `draft` 与 `final` 版本（新的在前）：每版的阶段、状态、成片与标注版路径（文件不在或文件名带路径分隔符就给空）、时长、段数与缺镜占位数、时间线（每段在成片里的起点；只有声音区间与画面不同时才给 `audio_in/audio_out`）、备注与有意违例；读不出的 JSON、`stage` 与目录不一致的版本照列并带 `error`。导航「5_剪辑 → EP」在有剪辑时展开为场次，每场下面是「草稿剪辑 · vN」「正片剪辑 · vN」，链接 `module=edit&scene=&cut=draft|final`；声音与音乐、成片交付仍是占位。页面：「草稿剪辑 / 正片剪辑」两个 tab（`cut=final`，缺省草稿）；不选场次时列出全部场次与该阶段最新一版；选了场次显示版本切换（`v=`）、成片播放器（干净版 / 标注版）、时间线表（点起点跳到那一段）、备注与有意违例；正片剪辑为空时写明要等草稿「通过」、出了正式条再剪。只读。 后期试做（follow-up 290）：同一接口另给 `posts[]`——`{集}/post/trial/post_v{N}.json` 全部版本（新的在前），每版的状态、来源剪辑、成片与 .srt（`output.path` / `output.srt`，文件不在为空）、时长、整片响度与真峰值、字幕条数与语言、地名字卡、每场的声音层（环境声 `beds` 的文件名或合成种类、配乐 `music[]`，各带 dB）与声音说明；导航在剪辑 EP 下列「后期试做（声音、字幕、字卡） · vN」，链接 `module=edit&scene=post`；页面列在场次表最前，选中后显示版本切换、成片播放器与声音层表。只读。


## FR-112 · 系列公用资产（follow-up 295）

左侧 `series.json` 系列可选填 `shared_library`（`ai_videos/` 内含 `library.json` 的目录）。系列与“公用资产”子项链接 `/assets?library=`；普通子目录仍是具体剧。仙侠系列引用 `ai_videos/_shared/xianxia`，不复制或移动原图与审计记录。

总览只读展示分类、图片、用途、验收状态；支持名称/ID/别名/能力、类别和验收状态筛选，分页与 `open=ID`。预览显示条件、代价、失效、验收备注、关联资产和原图，规则/研究交现有阅读器。数量来自主库，缺图占位，未审不计通过。复用文件、媒体和变更通知接口；路径继续受文件沙箱约束。


### 公用资产中文分类树与三视图（follow-up296）

系列公用资产按 library.json.navigation 显示中文大类、小类、具体名称；每个资产恰归一处。类别链接定位 group/sub，叶项 open 定位图片预览，直达链接自动展开祖先；后台物理目录、prompt与日志不占资产分类位置。建筑与场景预览完整正面/侧面/背面三面板设定图、独立图像状态和审图备注，支持打开原图。未审图只计有图，不计已验收。

Follow-up311：三面图的左右顺序与侧视方向以 `views.panels` 为准，预览文字和图片替代文字均读实际元数据，不写死正侧背。标注修正不自动变更图像验收状态。


## 剧内基地布局（follow-up 297，2026-10-23）

现有管理站点新增 `/base-layout?path=<manifest>`。剧 `workflow.json` 可声明本剧目录内的 `base_layout` JSON 相对路径；合法且存在时，剧导航及剧首页展示「基地布局」。使用既有文件与媒体接口显示近卫/天灾坐标图（资产编号、数字编号、商店放大）、位置搜索、实例至资产卡/主图/三视图预览、游戏参考及来源。缺图状态按文件清单显示；重复建筑用实例号区分，共用真实资产编号。资料随目录文件事件与手动刷新更新。原有管理站点同源提供页面，不另起服务或嵌入独立 HTML。

基地布局可选 `assembly_file`：按阵营展示整体场景卡、米制平面图、摆放表、场地TOML、Blender下载、原版地形高程调查与技术取景图；只有确有文件且通过记录的电影概念候选才显示。技术体块和最终建筑外观分开标注。


### 文件阅读器初始链接状态（follow-up 298）

导航目录尚未返回时，`ai_videos/` 内的相对链接保持可点击，由既有文件/媒体接口检查真实目标；不得因为当前目录清单为空就显示断链。目录加载后恢复对已加载范围的缺失判断，尚未加载的子目录继续按未知处理。


### 地图区域资产管理（follow-up 299）

`workflow.json.map_regions` 声明剧内 JSON 清单，导航显示「地图资产」，路由 `/map-regions?path=...&region=...`。整图可点击区域标记，页面按大区/区域分层选择，查看远景/俯视/正面/侧面、原图下载、场景卡、构成资产与原版实例坐标。搜索区域及资产编号，深链接保存区域选择。未生成或失败的机位显示状态，不产生无效图片链接；素材使用现有文件/媒体 API。分区与电影候选的推定范围须可见。

泉水对照支持建筑、商店NPC、出生圈分色筛选（每方3＋8＋5）；原版截图与坐标俯视切换，目标点叠加由原版实例坐标实时计算。图片主体位置由人工观察标注；生成结果存在偏差时明确标为布局待核准，其他旧机位标为旧布局待更新。

机位连续性（follow-up 303）：每张派生机位可记录实际使用的俯视母图路径与SHA256；区域机位上方提供母图入口及切换俯视按钮。母图路径或指纹与当前俯视不一致时提示需要复核。记录证明生成参考来源，画面空间一致性仍须逐图检查。


泉水与大本营连接（follow-up 304）：区域清单可声明 `base_connection`（目标区域、古迹名称、全基地坐标图和说明）。泉水对照上方展示出口方位、可展开的完整基地坐标图及相邻大本营导航。近卫泉水向东北进入世界之树内庭，天灾泉水向西南进入冰封王座广场；俯视母图必须同时包含泉水、内部道路和古迹，其他机位记录这张母图来源。旧全基地图若未与当前连接统一，显示布局待复核。

机位复核记录可绑定当前俯视和当前机位的SHA256：母图局部修订后，保留生成时的真实参考，另显示按当前俯视的复核结论；任一图指纹变化后恢复待复核提示。


泉水五英雄空间（follow-up 305）：原图对照可勾选“五英雄活动空间”，在生成俯视上叠加净空范围及H1–H5活动占位，原版截图保持原样。标注绑定俯视SHA，换图后旧标注隐藏。占位依据画面人物尺度作概念检查，不是碰撞模拟或精确米制测绘。


区域进入/切换（含大区入口、地图、树、URL历史）默认俯视；机位tab中加入原图，所有生成机位默认并排本区原图，可关闭。`original_reference`声明文件、类型、说明、来源与地图局部框；区分当前实机、旧版外观与低清定位，不暗示同机位/同版本。

### 商店货单（follow-up 316）

剧的 `2_世界观人设/props/shop_items.json` 存在时，资产总览与地图资产页抬头显示「🛒 商店货单」入口，路由 `/shop-items?drama=...&seller=...&item=...`。左栏列出售方（键、中文名、类型、位置、件数），右侧为该出售方物品格（缩略图、中英文名、价格、合成路线），点物品显示「哪些出售方卖它」并可跳转。后端 `GET /api/shop-items?drama=...` 只读该 JSON，路径限制在剧目录内；无文件返回空 `source`，坏 JSON 在 `error` 中说明。地图区域中属于出售方的资产附「🛒 货单」深链接。


## Follow-up 388 — 独立发布后端

发布代码、平台流程与任务账本唯一归属 `C:/workspace/media_publisher_service`，提供 HTTP API、MCP、CLI 和 Python SDK。管理 UI 新增 `/publisher`；同源 API 只转发到 PUBLISHER_URL，不 import 发布服务或读取其数据目录。视频和封面经 HTTP 上传。制作侧保留素材、章节、署名、AI 事实、QC 和交付适配；发布状态只认独立 SQLite 账本，旧 uploads.json 只读历史并可幂等导入。生成后端 media_generation_service 与发布后端分离。

prepare 不调用平台；execute 才执行。默认私享、浏览器人工发布、未知结果不自动重提。同平台并发受原子锁约束；文件哈希与 QC 绑定。验收覆盖独立安装、HTTP 文件上传、幂等、认证、指纹漂移、执行状态、未知结果、历史导入与 UI 集成，平台调用均 mock。


## 独立教学主题（follow-up 424）

教学系列可通过无分季的 `课程表.md` 表格首列 `[主题标题](topic_slug.md)` 登记独立内容。左侧在系列下直接显示标题，打开同目录的 Markdown，不添加季、课次、前置关系或制作状态；对应入口称「主题列表」。仅接受存在且不是符号链接的同目录 Markdown，外链、跨目录及缺失目标不生成导航项。其他系列原有分季与知识点目录导航继续适用。当前使用者为 `edu_videos/data_history` 的 SCD1 与 SCD2。


### 无编号教学主题与制作目录（follow-up 425）

无分季主题表的同目录 Markdown 可与同名 `tNN_` 制作目录配对。左导航仅显示主题标题一次，展开现有故事板与真实材料；内部编号不出现在主题显示名。目录有成片预览时优先使用其预览地址，否则回到原主题文档。仅接受存在的本地非符号链接文件与目录，分季课程解析保持现有规则。


### ?????follow-up 439?

?????????????????3D ????????????????????????????`/api/tree/subtree` ???????????????????? `edu_videos/`?????????????????????????????????????????????????????????????????????????????????????????????


## 471 · 剧内连续性卡片

已启用游戏取材的剧在 `2_世界观人设/_internal/continuity.json` 提供分组卡片时，AI Video 左侧剧目树增加关卡分组、逐镜故事板和试剪入口。剧首页沿用 `/drama`，用 `deck` 和 `id` 定位。原游戏链接和带 `screen=1` 的试剪深链保留完整应用导航。镜头定位使用场号和镜号组合，离开试剪可从人物、场地、道具反查使用它的镜头。

卡片只读，图片、原作对照、试音、对戏、规划图和镜头代理需位于本剧目录。分组里用唯一卡号定位，鸟瞰图使用比例坐标关联场地。切换试音时暂停上一条，不自动替换整集台词或提交审批。没有卡片的剧保留原有目录。

## 472 · 故事板和有声预览共用剧页

有连续性卡片的游戏取材剧使用 AI Video 原有的剧目树。进入剧名默认打开「故事板与预览」。左栏的关卡下保留这一个审片入口、游戏素材和卡片分组。剧本原稿、分镜编辑及其他制作模块归入默认折叠的「制作与文件」。未启用此功能的剧沿用原页面。

- `/drama?drama=…&deck=board` 同时显示播放器、分场镜头列表与选中镜头的资料。用场号加镜号定位。点击缩略图从该镜播放，播放时列表跟随，保留字幕、音轨和逐镜意见。
- `deck=game` 沿用同一左栏，按游戏场景、类别、适用时按人物、单件展开。右侧显示素材、回放与审阅功能。切到游戏时暂停试片，点回故事板保留位置。切换分支后只突出一个当前项。
- 原故事板、对应版本的试剪和游戏素材链接在剧内解析，保留选中的镜头、素材或原片时码。其他集、其他版本和独立对白排练不改。此次调整不改采集登记、角色定稿和审批状态。

## 473 · 恢复编号模块和剧内资产库

本节取代 472 中有关左栏分组的安排。保留 0 至 7 一级模块，素材采集在调研下，故事板与有声试片合并在影视改编下。原剧集工作流、导入、审核和资料维护入口仍可用。未提供连续性清单的剧保持原导航。

「1_资产库」在剧页提供缩略图和按名称、身份、台词检索的能力。分组字段 `kind` 支持人物、道具、场景背景和其他资产。人物卡的可选 `audition` 引用剧内 MP4，`lines` 按场和镜索引署名对白。播放一个声样或试镜时暂停其他声音。人物试镜、试剪配音和正式视频审批各自保留状态。游戏系统提示不计作演员台词。

「4_Prompt编译与出片」保留现有视频编译，另按场镜读取故事板已有的首帧与插入画面提示词，支持复制和返回播放位置。这些画面提示词不能作为已编译视频包的凭证。

## 474、475 · 试音比较与统一资产卡

《仙剑奇侠传》的两位人物使用 `voiceTest` 展示同词试音，编号试听默认隐藏音色名。点击连听依次播放五个新版本，单点编号跳出连听。可单独播放相同台词的 Seedance 试镜原声，或者接上该场稳定的李逍遥回应。新版本只用于比较，标签页内的首选不改变角色定稿和试剪。

已有剧内卡片用 `origins` 关联本剧原始目录，一个实物或场景的多个角度可指向同一张卡。每个目录只能归入一张卡。原始资产清单里暂时没有注释的条目也显示在所属分类。保留导入、单人和批量重提功能。旧资产总览、角色画廊和具体资产链接在已启用的剧里直接解析到统一资产库或对应卡片。其他剧与共享库不变。
