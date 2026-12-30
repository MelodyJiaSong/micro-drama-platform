# Final spec — ai_video_management

## 页面归属与逐场核对（follow-up 640 至 649）

- 管理端页面按[仓库交付检查](../../../../CONVENTIONS.md#页面交付与左侧导航)区分常驻（permanent）与临时（transient）。共用唯一左栏，子项挂在所属节点。清空第五项 `_transient` 后，所有留存资料仍须能从各自的常驻入口打开。只有清理后不影响使用、复核和交接的一次性展示可登记到临时栏。主区域以 `data-page-lifetime` 标出结果。文件树上的 `persistent` 是已有的持久化标记。
- 临时标题可用 ` › ` 分层。分组只负责展开和折叠，每个地址独立登记、选中与移除，原有平铺标题继续可用。直达文件或刷新时展开当前项的上级路径。移除最后一项后隐藏空组，保留所有文件。
- 逐场核对按剧目、集和场次登记到左侧目录。同号场次必须以集区分。一页只展示一场。选镜、切换原片、选择剪辑版或打开对照都保持该场选中。有对应剪辑记录的正片按影片指纹和场号跳回同版。
- 镜头列表按实际剪辑顺序排列，每镜独立折叠。指定镜号或首镜默认展开。主播放器和下载地址指向完整生成原片，起播为零。指定提交时优先打开指定文件，其次是本镜采用的扣费原片、最近一次扣费原片和实际剪入来源。提示词、参考输入、缩略图和下载链接随原片切换。分镜预览和正片对照单列，默认折叠。没有原片时可以看分镜或草稿，拟用参考不得冒充已提交输入。
- 同一剧、集、场、镜的扣费历史在不同剪辑版中保持一致。以生成当时清单明确的唯一目标归属，按提交编号去重，核对成功终态与正数扣费回执。排除失败、免费、已退款、重复查询、下载及剪辑副本。不得由组名、出现次数、画面内容、素材引用或出现在正片的次数推断扣费。缺回执或金额冲突必须提示核对或阻止错误数据发布。
- 每镜收起和展开时都展示扣费次数、总积分和剪前各次完整整数秒。以实际提交时间升序排列，相同秒数保留，禁止按媒体时长取整或按秒数估价。例 `5+5+6+7 → 3 秒` 表示四笔。第三笔剪入时，只把 **6** 标红加下划线，不随播放选择变化。多个来源均采用时逐一标红。其他任务的采用来源可点红色「剪入原片」，不增加本镜次数、秒数或费用。镜头页不分列制作类别。
- 没有本镜独立扣费记录且已剪入原片时，展示去重后的来源整数秒、原片扣费次数和金额。原片用于多镜时标明「同笔只计一次」。没有剪入且提交计划明确点名本镜的原片也可显示时长和金额，不能标为采用。不得只因账单未独属于本镜就隐藏剪前时长、显示零积分或把别镜的历史次数全部加上。播放器、来源选择和对照表始终可读出原片的实际金额。
- 箭头后按所选剪辑版本中本镜实际占用的时间线帧数除以帧率，重复出现的片段相加，混合叠层不重复。未剪辑、该版未剪入或证据不足时显示状态，不能填零秒。整条未用于本版的本镜扣费计入「本版未用」，不拆分部分采用的费用，不将旧版用过的素材直接认定为浪费。
- 原片目录默认收起，按提交编号去重。可从目录逐条打开历史原片。背景和连续性检查放在列表外，按场核对人物位置、出入口、方向、动作与道具。可放大背景并定位相关镜头。有成对片段时支持逐帧核对。查看标记在本机按剪辑版本隔离，不改变制作审批。剪辑指纹、场号或素材归属不符时提示错误。

## 整集与分场看片复盘（follow-up 613、614、616、617、618、619、620）

复盘验证以实际送拍前可得的证据为主，提出提交前改进。生成后检查折叠为补充。整集页、分场页和每轮都提供有声预览与成片的独立链接，保留历史版本，分场按各自时间轴定位。

同一问题在整集、分场和后续各轮使用相同的可复制编号，支持回查。复制不展开卡片或提交审批。各问题独立展示成因、漏检原因、流程改进与新增评测建议，并注明依据和现有相似用例的覆盖局限。

每条建议先按[公共用例的通用性复核](../../../../projects/ai_video_management/README.md#公共用例的通用性复核follow-up-549)筛选，默认不新增。剧内取舍、执行漏项及证据不足的反馈保留在复盘中。

整集主页面按场次展示各轮反馈，保留分场固定链接。每次看片对话在对应场次追加一轮。左栏展示问题与细节，右栏展示方案与状态。可展开核对前后片段、镜号、提示词与输入参考。剪辑先做。只有整集页底提供复盘出片清单，按各场最新状态汇总去重，由本人一次授权。资料未齐时不能生成，有新反馈时旧审批失效，已确认项保留回执。操作见[管理应用说明](../../../../projects/ai_video_management/README.md#逐场看片复盘)。

## 视频生成清单（follow-up 611）

**短剧素材用途（follow-up 638、639）**。适用于所有短剧的新批次。按[素材用途约定](../../../../.agents/references/project/preview_standard.md#短剧新批次的素材用途)核验每份图像、视频及其版本。清单明确列出发给模型和仅作预览的文件。无声明、用途冲突、预览副本、未批准或被替换的原件均须在上传前阻止。本人网页确认、聊天确认与恢复上传共用检查。历史预览和回执可读，旧清单不能直接再用。只记录问题时用 `noted`，同目录其他集的独立复盘不得影响本集待拍范围。

从管理侧栏进入[视频生成清单](http://127.0.0.1:8766/video-review)。脚本只准备指定组，逐镜核对原因、时长、模型、原文与参考，区分资料总镜数和本批实际生成镜数、条数、时长与积分估算。用户可在当前对话明确下令「出片」，由 tools/video_chat.py 核验会话原文与清单，或在页面本人点击。两种入口共用同一份提交记录，当前版本仅能提交一次。旧入口拒绝视频提交，失败不自动重发，图片和声音仍按原流程处理。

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

- follow-up 540–542 将通用命题与样本绑定分开。每条命题有唯一永久 ID、直达地址和一个主测对象。目录按对象分组。定义无需了解原剧，样本背景按需展开。同一材料的不同任务分别按永久编号定位。只使用 `/evals/dataset/TC-xxxx` 访问登记用例，未登记地址不选择用例。Prompt 只看文字，图片只看画面或可核对的画面审查意见，跨类型的独立判断须拆分。
- follow-up 543–545 更新为标准 v2。每个用例必须提供多维观察、证据、分档、权重、关键项和通过线。模型仅作必要的独立语义观察，Python 分开计分和裁决。页面简列规则，样本和执行结果分开。TC-0019 按原始道具清单核对数量和位置，并区分样本是否合格与验证器是否有效。
- follow-up 538 对存量及后续用例统一执行 [Test Case 统一准入标准 v2](../../../../projects/ai_video_management/README.md#test-case-统一准入标准-v2)。缺命题、可定位证据、期望、判据、正反例、边界或评分流程不得发布。重复、指纹失配和程序复跑不一致均阻断。工作区写入与新运行都须验证，失败记录不能直接复制入库。历史隔离只保留追溯能力。

- follow-up 535 将每条 Test Case 直接列在左栏，按缺陷命名。每例在 `ai_videos/_internal/eval_cases/<id>/` 自持所需输入、图像、规则及可下载副本。剧集路径只保留为溯源信息。不得通过软链接、硬链接或读取当前剧集文件代替副本。
- follow-up 536、537、539 要求用例对没有看过原作的人也完整可读。左栏和链接按通用问题命名。详情和离线说明先写任务、已知输入、角色关系与场景前提，再写可观察的问题、具体期望、逐项评分标准、通过条件与判定边界。原剧人名、集号和镜号不作为理解前提。样本中必须精确匹配的原文或代号另附解释。
- 图片要能支持旁边的描述。检查道具来源时应直接展示两份资料包中实际用于参考的道具图片。文字、时间轴与清单检查优先展示被核对的数据，场面示意单独折叠。每例 `guide.json` 保存完整说明，`case.zip` 随附相同内容、可阅读的 README 和本例材料，保留 Runner 原始输入包及历史指纹。判定用程序或人工须明确标识。
- 新增程序回归须以固定正负例验证，解压到仓库外并各复跑两次。用例声明适用范围，受控负例与原始缺陷分开标记。脚本仅判断可复算的条件，原有人工观察保持独立。每条回归有独立数据集和执行记录。当前制作输入另行复核，不能用冻结样本通过替代当集验收。

- follow-up 480 以 ST17 单帧检出为首例，将期望拆成逐项锚点、权重、关键项和引文证据。Test Case 只展示规则，Runner 与 Report 对照原文重评并独立显示分数、关键项、历史与可比版本。规则按案例冻结，未知不计总分，关键项未满分不得通过。语义评审不覆盖自动判定。

- 用例库按准入名册列出通用问题，Runner 和 Report 保留各次运行配置与证据。案例定义与运行结果分开展示。
- 图片占比规则仅适用于9:16竖屏内容画布，如1080×1920、360×640（follow-up454）。画布比例是评分的适用性前提，不以网页播放器或照片自身比例替代；其他画幅不套用本规则判定通过/失败。范围说明在案例目录和子页均可见，不改写历史冻结版本或评分。
- 素材性质提示用例（follow-up 457、458）按公共用例目录定位。规则适用所有画幅：正文图片/视频不得叠加真实发掘照片、真实拼合图、AI生成图等制作身份提示（含同义改写/其他位置）；只允许片头/片尾的独立提醒页，首尾正文镜头不豁免。普通知识标注、标题、台词和比例尺不按此类提示处理。
- 素材性质提示的旧运行只保留冻结输入、实际送审画面和当时的审核证据，复用时以当前准入名册的定义和适用范围为准。
- 素材提示案例实际首轮验收（follow-up459）评测已有视频，不重新生成。独立上下文只收到规则、例外与均匀抽帧，不传已知负例锚点、旧报告或评分结果。任一确定正文违规足以FAIL；每秒取样无命中不能证明逐帧通过。观察原文、取样/原尺寸观看的区别、原帧和计数来源显式保留，未知费用和完整观看覆盖率保持null。
- 已导入的真实独立评分可经`assess_reviewed_evidence`/CLI `review`形成不可覆盖assessment；聚合不自造语义结论，需核验来源、当前trial输出和正文违规镜头计数。未评分待审、来源或计数失效为INVALID，原run历史不覆盖。新run的案例链接与文案按实际目标显示，不能套用旧图片占比V01规则；Report无run参数时选择API最新运行。
- Test Case目录及子页只展示案例输入、错对对比与验收标准，不读取run接口，不含运行ID、时间、测量结果、评分历史或执行结果链接（follow-up450）；页面只读，无配置、评分或执行表单。
- Runner左导航按北京时间YYYY-MM-DD分文件夹，新日期/运行在前，同名运行按ID区分；点击具体运行才读取其详情，首页不默认打开最新记录。直接链接与刷新绑定该ID，读取失败不得回退其他运行。实际运行与其grader重评严格区分，不用重评数量扩充运行列表（follow-up451）。
- 运行详情及Report以最新评分结论开场：醒目PASS/FAIL，其他状态显式PENDING/INVALID，接Summary和关键测量，再列评分依据、Observations、Measurements（follow-up453）。摘要原因来自评分记录，测量绑定assessment.evidence_id；历史通过不替代缺失的新评分。来源、运行配置/原始输出、评分规则/版本/历史默认折叠，精确测量原值仍可展开查看；不得把原样本质量结论混为流程评测结论。
- 验证各入口、案例与运行分离、图片实际加载、日期分组、运行切换、报告绑定及只读页面无写请求。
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

## Follow-up 369 — 当前会话单审与原生交接

审查单、单镜头 QC、教学台词审和专家任务书按当前会话选 Kimi 或 Codex，每项一个独立上下文。共用 resolver 只依据会话标记，不靠安装状态推断；显式 `--reviewer` / `--runner` 优先，识别冲突或缺失报错，无静默 fallback。新名册可声明单 a 位 `runner/model=auto`，新建时解析；未完成派单切换保留历史，已完成不得改写来源。教学台词审以本人 tick 和当前材料 / 报告指纹为完成依据，历史来源不重标。

`qc_review.py --review-run --native-handoff --item <id>` 只准备一项 Codex 原生 fresh-context 任务及派单审计，不调用 CLI、模型或 tick。协调者以 `fork_turns=none` 委派一位审稿人，实际代理 ID 与原始回复经 `dispatch --reply-file` 保存；由审稿人自行读材料、写本人报告 / work、执行本人 tick。未完成重派备份原报告，不伪称恢复旧线程；仍拒绝材料漂移、路径越界、已完成重审或双审单。权限是当前会话能力与任务契约，不宣称原生委派有额外 OS 隔离。

CLI `--resume-id` 只接受当前项最近实际 `thread.started` 的线程；调用启动失败无新线程时保留原绑定。Codex 正式任务权限 profile 只给仓库 / 工具安装目录读取、当前审查 / 临时任务 / 单项审计目录写入，禁止工具联网。不改全局权限、不复制可执行程序、不关闭 sandbox；为兼容旧用户权限配置，仅本次忽略冲突配置层并原样保留非权限模型 / 推理强度 / 服务档。2026-11-15 本机 MXC 文件读取 helper 缺 SYSTEMROOT，正式 shell 环境设置未修复 `exec/resume`，仍记录为运行时能力缺口；不得把 sandbox 命令探测通过当作完成独立审稿。

验收覆盖自动 / 显式运行时、历史来源、未完成切换与已完成拒改、教学本人 tick、原生交接无 CLI / 无代勾、权限范围、材料漂移 / 报告 SHA、失败停止队列。评分、盲审范围、收轮与人工批准不放宽。

恢复独立审查时，`qc_review.py --review-run` 只派发尚未完成的项目。先核对冻结材料、报告和本人打勾记录。报告缺失、指纹不一致、执行超时或未自勾时均须明确失败。每项使用独立工作目录，保留原始输出和执行审计。

## 地图通行研究增量 · follow-up 308

现有地图资产页面读取可选 navigation 清单。整图与16区使用同一原版坐标，在原图和数据地形重建图上同步开关静态禁行、树木保守占地、地形层变化、坡道候选及单位缓冲。两点直线路段检查只报告静态证据与32游戏单位方形余量，不自动寻路、不批准角色通过。所有机位保留本区约束，默认俯视与原图对照继续有效。出图审查结论绑定SHA；未通过或未配准的候选不替换现用机位，显示返工对照及来源说明。

## Follow-up 366 — Kimi / Codex 共用流程与管理

Kimi 与 Codex 共用 AGENTS/CONVENTIONS、skills、specs 和审计，均可作为主代理。MCP 由 `.agents/mcp.json` 唯一定义并生成两端项目配置；工作流目录收录两端配置及用户设置（只读脱敏）。管理页提示两者都可修改共用源。Claude 不再作为活跃入口或新任务执行器；历史来源保持不变。审查按上文「当前会话单审与原生交接」执行。

## Follow-up 199 — 工作流覆盖与接续契约

工作流目录除模块/指南外，须索引制作模板、编译实现、工具声明默认值及执行规则；历史专用来源标历史，不加入当前制作输入。覆盖页同时显示源可读性、稳定编号、分类可达性、共用文档现存引用未登记，以及平铺/系列剧已保存 run 的全局来源。静态 Python 投影包含函数与 CLI 默认值、嵌套常量、环境名称，不执行代码或取秘密值。局部输入继续在剧导航与冻结快照；外部隐藏上下文不能声称全部覆盖。接续维护要求在 AGENTS/CONVENTIONS 与共用 ai_video_workflow.md；UI仍只读，源正文不复制到代理私有入口。

生成条保留本镜指定对白、自然环境声和动作声，禁止背景音乐或配乐。无对白镜明确没有人说话。声音说明随当前输入编译，出片后核对音轨，独立配乐遵守声音与音乐模块。

**Follow-up196（2026-10-05）**：删除 legacy BGM 公共库、旧集 cue 文件、固定情绪分类、UI/API/自动创建与导入分支；旧 BGM 相关需求全部停用。新配乐流程从创作需求设计，不继承 bgm.md 契约或默认预设。历史规格/审计与独立音乐资产保留，通用音频处理工具继续供对白/响度等功能使用。

## Goal

教学整集预览与导航（follow-up 416）：有场镜元数据的教学成片在播放器下提供 Scene 与场内 st 标签，左侧提供对应目录层级及镜头素材。场镜选择须跳到当前语言成片的对应时间，切换语言仍定位同一场镜；保留生产素材编号与磁盘引用。未知场镜的数据不补造编号。

管理端提供本机制作资料、逐场核对、资产和审查入口。页面归属按本文件开头的交付要求执行。共用指南和配置从工作流读取，历史材料保持原始出处。

## Functional requirements

### Backend module layout

- **FR-1** 后端路由在 `projects/ai_video_management/apps/api/`，领域、应用、基础设施和共用实现分别在同项目 `libs/` 的对应包中。
- **FR-2** 项目入口为 `python -m apps.api.main`。启用重载时使用 `apps.api.asgi:app`，监看 `libs/`、`apps/` 与本仓库 `tools/`。关闭重载使用 `--no-reload`。两种模式均使用当前应用工厂。

### Bind + serve

- **FR-3** Backend binds **`127.0.0.1`** (IPv4 loopback) only. IPv6 (`[::1]`) and `0.0.0.0` are explicitly rejected.
- **FR-4** Default bound port: **8766** (parallels spec_driven's 8765 for simultaneous run).
- **FR-5** `make run-prod` 将前端构建到 `apps/api/static/`，由同一 FastAPI 进程提供页面和 API。
- **FR-6** 开发模式的 Vite 默认监听 `127.0.0.1:5174`。API 代理跟随后端的实际端口，只改写来自开发站自身的合法来源。

### EXPOSED_TREE membership

- **FR-7** 文件和媒体只在 `libs/common/exposed_roots.py` 及 `libs/common/exposed_tree.py` 指定的公开范围内访问。跨剧工作流源另由目录登记，使用只读专用接口。
- **FR-8** 访问前按公开根、排除目录和路径边界检查。共用规则只从 `AGENTS.md`、`CONVENTIONS.md` 和 `.agents/` 对应源维护。

### Mutation surface

- **FR-9** 每个写入路由必须覆盖合法来源与外部来源两类测试。路由级业务校验独立于来源检查。
- **FR-9b** `POST /api/rename-media` 在所属剧合法路径内执行重命名，保留具有语义的原件名及受保护的目录，返回变化、跳过项和错误。
- **FR-9c** (follow-up 008) `POST /api/archive-media` — per-file move into a same-folder `archive/` subfolder. Body `{path: "ai_videos/.../<file>.<ext>"}` (must resolve to a media file inside the EXPOSED_TREE sandbox; ext ∈ MEDIA_EXTENSIONS). The archive subfolder is `mkdir`'d on first use. Errors: `400 invalid_path` (empty / outside sandbox shape), `400 extension_not_allowed` (non-media ext), `400 already_archived` (source already inside an `archive/` folder), `404 not_found` (file missing / symlink / outside sandbox), `409 target_exists` (`archive/<basename>` already exists), `500 move_failed` (OSError on rename / mkdir). Success returns `{from: <old rel>, to: <new rel>}`. Origin/Host gate applies. No If-Unmodified-Since (single atomic rename, no edit race).
- **FR-9d** (follow-up 008) `POST /api/unarchive-media` — per-file move out of an `archive/` subfolder back to its parent. Body `{path: "ai_videos/.../archive/<file>.<ext>"}`. The source's immediate parent folder name MUST be exactly `archive`; otherwise `400 not_in_archive`. Other errors mirror FR-9c (`400 invalid_path` / `400 extension_not_allowed` / `404 not_found` / `409 target_exists` / `500 move_failed`). After a successful move, if the now-empty `archive/` directory contains no files or subdirs, it is `rmdir`'d (best-effort; rmdir failure does not fail the request). Success returns `{from, to}`. Origin/Host gate applies.
- **FR-9e** `POST /api/import-from-downloads` 按剧目、系列归属和完整路由键匹配下载文件。镜头只匹配本集登记的 `productionKey`，不按局部场号猜测。歧义和缺项留在下载目录。
- **FR-10** 导航只使用 `GET /api/tree/index`、`GET /api/tree/branch` 和 `GET /api/tree/subtree`。`GET /api/file` 读取文档，`GET /api/media` 处理媒体和范围请求。范围见 FR-7、FR-8。

### Security

- **FR-11** 所有状态变更请求核对 Origin 和 Host。只接受本机 `127.0.0.1` 与 `localhost` 在实际绑定端口形成的组合，缺失、外部或端口不符返回 403。
- **FR-12** **Path traversal hardening** — all probes (`..`, percent-encoded, ADS, Windows reserved names, 8.3 short names, mixed slashes, Vite CVE-2025-62522 trailing-backslash) collapse to a single **404** (no existence oracle). Symlinks / Windows junctions refused outright.
- **FR-13** 文件接口以 [exposed_tree.py](../../../../projects/ai_video_management/libs/common/exposed_tree.py) 为准。可读文本和允许的图片，可写仅限允许的文本。音视频流、模型和下载走媒体接口。请求日志和复用链接不接受通用覆盖。
- **FR-14** **1 MiB body cap** on `PUT /api/file`. 50 KiB soft warning logged. >1 MiB → 413.
- **FR-15** 修改已有文件需提供 `If-Unmodified-Since`，缺失返回 400，陈旧版本返回 409。
- **FR-16** **Markdown sanitization** uses `rehype-sanitize` default schema; raw HTML, event handlers, `javascript:` URIs are stripped on render.
- **FR-17** 页面与 API 响应的 CSP 由 [origin.py](../../../../projects/ai_video_management/libs/common/origin.py) 的 `CSP_HEADER` 统一声明。只为 3D 渲染允许 WebAssembly 编译，禁止普通内联脚本、外部脚本和任意脚本求值。

### Tree walk

- **FR-18** 左侧导航按页面归属和剧目索引加载。首页只读 `/api/tree/index`，打开剧时只请求相应 `/api/tree/branch`。
- **FR-19** 剧目、剧集、工作流、审看资料和资产登记分别标识。资产导航按 [FR-111](#fr-111) 投影。
- **FR-20** 已登记场次和镜头沿用主版顺序。
- **FR-21** 目录支持手动刷新和变更通知，见 FR-107 与 FR-108。

### `/api/file` (read)

- **FR-25** 文件响应包含路径、内容、编码、大小与版本。文本按 UTF-8 读取，允许的图片以 base64 编码返回。原始媒体字节使用 `/api/media`。
- **FR-26** 媒体链接根据文件版本区分浏览器缓存。在原件更新后核对实际显示的字节。

### 文件写入

- **FR-27** `PUT /api/file` 请求为 `{path: str, content: str}`。修改已有文件时使用 FR-15 的版本头。
- **FR-28** Rejects:
  - Path outside EXPOSED_TREE → 404.
  - Extension not in writeable allowlist (image extensions excluded) → 400.
  - Body >1 MiB → 413.
  - Stale mtime → 409.
  - Missing/foreign Origin → 403.
- **FR-29** On success: writes atomically (write to temp file in same directory + rename). Returns `{mtime: float}` (the new mtime). Triggers tree auto-bump on the client.

### Frontend layout

- **FR-40** 前端在 `projects/ai_video_management/apps/ui/`。入口为 `src/App.tsx`，共用界面在 `src/components/`，路径与数据契约在 `src/lib/`。
- **FR-43** 页面进入唯一左栏。跨剧知识、剧内材料、教学资料和临时交付按各自归属挂载。页面内不再生成并列的第二套导航。
- **FR-47** 阅读器显示所选文件。文件浏览不参与推断人物、环境、选包或工作流版本。

### CJK rendering

- **FR-67** Markdown render container has `lang="zh-Hans"` attribute.
- **FR-68** Font stack: `-apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif`.
- **FR-69** `word-break: normal` (default browser CJK wrapping).

### Theme

- **FR-79** Light-theme chrome per `.agents/references/project/development.md` rule 1: `:root { color-scheme: light; }`, NO `@media (prefers-color-scheme: dark)` overrides on chrome surfaces.
- **FR-80** Dark `<pre>` carve-outs (markdown code blocks + code view): fixed dark palette, NOT OS-toggled. WCAG AA contrast verified.

### Make targets

- **FR-81** `Makefile` targets at project root: `install`, `install-backend`, `install-frontend`, `run-prod`, `run-backend`, `run-frontend`, `run` (alias for `run-backend`), `test-backend`, `test-frontend`, `e2e`, `boot-smoke`, `clean`. Same shapes as spec_driven Makefile (port verbatim).

### Tests

- **FR-82** 后端验证文件边界、来源检查、读写契约、剧目与场镜归属、登记表内容及失效状态。
- **FR-84** 前端验证深链接、左栏精确选中、内容加载和下载归属。损坏一张审看卡时须验证其它资产与整棵登记树仍然可用。

### 回收站

- **FR-94** 左栏 `ai_videos/_deleted/` 的「永久清理」打开 `/deleted`。多选媒体删除和清空回收站分别确认，两种操作都要求精确输入 `DELETE` 才能执行。处理期间禁止重复提交。
  - 选中删除逐个调用 `POST /api/hard-delete-media`，只允许回收站内通过路径和媒体扩展名校验的文件。失败项单独呈现，已删除项刷新。
  - 清空回收站调用 `POST /api/purge-deleted`，范围固定为整个回收站，含文档、子目录等非媒体内容。清空前必须明确告知这一范围，完成后刷新并显示删除数量。

### Navigation and registered sources

- **FR-107** 首页只取 `/api/tree/index`。展开项目、系列成员、教学系列或刷新深链接时，`/api/tree/branch` 按项目登记构建分支。展开文件夹通过 `/api/tree/subtree` 加载，`depth=1&shallow=1` 只取直接子项。同一镜头在多个模块复用同一物理路径的读取结果。目录读取不能替代剧目或系列根导航。
- **FR-108** (follow-up 280) Live changes. `GET /api/events` is a server-sent-event stream: one background watcher per process (watchfiles) on `ai_videos/`, debounced ~0.7 s, sends `event: change` with `{"paths":[repo-relative…]}` (`.git` / `__pycache__` / `node_modules` / `*.part` / `*.tmp` dropped; a subscriber that falls 64 batches behind gets `["*"]` = refresh everything), a `retry: 3000` line first and a `: ping` comment every 15 s. The SPA shares one `EventSource` across same-origin tabs through a SharedWorker (follow-up 456), with one-per-page fallback when unavailable. Page exit/return releases/resumes its port; the last subscriber closes the stream. The dev proxy closes its upstream SSE when the browser disconnects. Multi-tab playback checks keep real events enabled. Update behavior: the tree refetches the base when a change lands outside every lazy stub and refetches each opened folder that contains a changed path; the episode page refetches its data quietly (no blank, playing videos keep playing — the media cache-buster is not bumped on live updates); the edit panel refetches cuts; the reader reloads an open text file.
- **FR-109** 剧内原件从 `2_世界观人设/` 下的 `characters/`、`props/`、`equipment/`、`background/` 读取。系列共用原件由 `_series/` 直接持有。人物卡可以位于一个未编号分组下。物理分组不定义资产导航。
- **FR-110** (follow-up 286) 人物卡「样片与正片」。`GET /api/character-reel?path={人物目录}`（`…/characters/[{分组}/]{cN|mN}_…`，否则 `400 {kind:"not_a_character_dir"}`）返回 `{name, path, turntable, skills[], cuts:{draft[], final[]}, watch[]}`：`turntable` ＝ `{卡}_turntable.mp4`；`skills` 按 `skills/k{号}_…` 键号排，每个带技能名（`{目录}.md` 首个 `# ` 行）、图标（`icon/{键}_icon*.png`）、峰值图（`{目录}_peak.png`，否则版本号最大的 `_peak_v{N}.png`）、`drafts` 全部草稿与 `finals` 全部正式条（新的在前，读法同镜头生成记录 `ShotRendersReader`）、`final` ＝ 最新正式条；每条带 submit_id 前 8 位、积分、生成时间（`downloaded_at`，否则目录名时间戳）、时长（`duration_s`，没有为 null）。`cuts` ＝ 人物目录 `demo/edit/{draft,final}/cut_v{N}.json` 全部版本（follow-up 288：没有分集的剧把英雄 demo 放人物目录；`episode: "demo"`、`own: true`，排在前面）＋ `{剧}/episodes/ep*/edit/{draft,final}/cut_v{N}.json` 中任一 `events[].clip` 在人物目录下的版本（各组内新版本在前；剧没有 `episodes/` 照常），带 `note`、时长、成片（`output.file` 或 `output.files.clean.path`，文件不在为空）。SPA 在人物卡正文页（`{卡}/{卡}.md`）顶部显示「样片与正片」三个标签：正片 / 样片（按技能分组，含峰值图）/ 剪辑拼接（正片剪辑、草稿剪辑分开，人物目录的剪辑标「人物 demo」）；视频走 `/api/media`，时长缺省由播放器元数据补；`watch` 下的文件变化自动重取。只读；没有任何技能草稿或正式条的人物不显示。
<a id="fr-111"></a>
- **FR-111　全剧唯一资产导航（follow-up 711）**　剧页、工具栏与剧树的「1_资产库」都进入同剧 `/asset-library?drama={剧标识}`。剧名、年份、游戏取材、是否存在审看资料均不改变这一规则。新标准生效即替换原入口。旧剧自行更新登记，应用不维护并行页面、目录扫描入口或兼容跳转。
  - 资产身份由本剧 `_internal/asset_registry.json` 和 [剧级资产 Schema](../../../../tools/schemas/drama-assets.schema.json) 确定。校验器为 [asset_registry.py](../../../../tools/asset_registry.py)。`GET /api/asset-library` 与 `GET /api/environment-tree` 只读同一份经校验的登记。显式剧标识不得换剧，显式主体、版本、空间或实例无效时报告错误。未登记或校验失败时显示原因并支持重试。
  - 人物按角色 → 年龄阶段与造型版本展开，完整包同时核对定妆照、正侧背、开心悲伤愤怒三表情、人物卡及声样。草稿只作待补。道具及其他类别按登记主体查看，原件按编号、版本和摘要核对。
  - 场景背景由 [环境空间 Schema](../../../../tools/schemas/environment-spaces.schema.json) 与剧级登记共同确定，唯一入口为 `/drama?drama={剧路径}&deck=library&kind=background`。聚合空间 → 地点（site）→ 实例（instance）→ 楼层、房间或区域 → 机位。单实例也保留实例层，空间与机位链接携带所属实例。只有实例主页提供该实例的 Blender 工程和布局下载，按剧目、实例、登记路径和摘要校验。不在房间重复提供其他工程，继承的机位标明基准来源。
  - `continuity.json` 与 `review_navigation.json` 用于审看和证据，不能派生或替换资产库。审看卡的标识规则取自剧级 Schema。异常卡单独隔离并报告，审看资料整体缺失或损坏时，登记过的人物包、环境与下载仍可使用。

### 外部服务请求日志（follow-up 181）

- 共用调用文档在 `.agents/references/project/paid_services.md`，覆盖 Dreamina CLI、ElevenLabs、Hyper3D/Rodin 与 Cascadeur 本地脚本 API，区分当前官方 API 和本仓库旧接口，不虚构实时费用。
- 每次仓库调用必须先追加 request 事件并落盘，再发送请求；日志写入失败即禁止调用。生成提交、状态查询、余额查询、结果下载及每次重试均留痕；CLI 内部不可观测的 HTTP 请求明确说明边界。
- 记录完整 prompt/台词/代码、实际 JSON/multipart 文本参数或 CLI argv、模型与输出参数、参考顺序/路径/大小/SHA256、时间、目标、PID、超时和请求指纹；媒体本体只记元信息，API key/cookie/签名 URL 鉴权字段脱敏。
- 请求和结果/错误由 request_id 关联；保存任务 ID、状态、返回的费用字段。未返回费用视为未知；提交结果未知不自动重复收费请求。
- 日志位置遵守共用审计规则，由 `tools/service_request.py` 归属到集、资产集合、系列或独立任务。
- UI 侧栏「请求日志」进入 `/request-logs`，选择范围，最新事件在前，分页展开完整 JSON，可查看原始 Markdown。后端只提供 GET 列表和分页读取；普通文件编辑器和写入 API 禁止覆盖日志。
- 只接入日志能力，不替用户发起生成或增加审批流程；既有生成/剪辑授权规范继续有效。外部未更新插件及用户直接终端/MCP 调用不自动拦截，必须先接入记录入口。

## 全局影视改编知识（follow-up 191）

影视改编的镜头与场次知识按目录登记，使用通用工作流源页。修改指南不改剧目内容。

### 全局工作流导航树（follow-up 193）

#### 跨剧设置目录（follow-up194）

工作流含 AI Video 和系统与代码两类。六模块、制作资源与系统工具的组别、顺序、受控发现和源编号取自 `.agents/references/project/workflow_catalog.json`。正文只维护在登记源。

专用只读接口提供目录、源内容及run输入覆盖核对；只接受登记的source_id，拒绝路径穿越、链接与超限文件，不暴露通用任意文件读取。配置JSON/TOML脱敏，Python工具只解析源码常量，不执行。当前配置声明与运行时实际模型/权限分开。

历史输入保留冻结正文与SHA，跨剧来源增加当前全局源跳转；核对页列出每个已留存关联、登记状态与无法核验的索引，不把当前规则替换进旧run。魔兽世界EP1两run各三份共用规则纳入目录；未留存的历史代理上下文继续标未知。剧内世界规则、素材、profile、故事草稿及选用关系保留原归属。

工作流共用左栏的层级、键盘操作和路径选中规则。直接打开登记源时展开它所在的上级节点。

## Non-functional requirements

- **NFR-1** 实际运行环境和依赖由项目配置、锁文件和 README 维护。
- **NFR-2** 首页不扫描全剧资产、分集或教学期目录。索引在 500 个文件以内的基准样本上目标为 200 ms，普通文件读取在 1 MiB 以内的目标为 50 ms。记录测试平台、数据规模和冷热启动。
- **NFR-3 — Coexistence with spec_driven.** Both webapps can run simultaneously: spec_driven on 8765, ai_video_management on 8766. Their localStorage keys are namespaced (`spec_driven.*` vs `ai_video_management.*`). Neither imports from the other.
- **NFR-4 — Test parity with spec_driven.** Boot-smoke + unit + e2e all pass against single-process AND backend+frontend-separately modes (one Playwright profile per advertised mode, like spec_driven).
- **NFR-5** 外部请求审计、授权、审稿、运行与下载记录保持原始来源，绝不把历史记录作为新任务授权。
- **NFR-6** 界面标题和提示使用中文，路径和稳定标识保持原值。
- **NFR-7 — Cross-platform.** Backend runs on Windows 10/11 + macOS + Linux. File path handling uses `pathlib.PurePath` consistently. Tests parameterize over `os.sep`.

<a id="episode-workflow"></a>

## 六模块与逐镜数据（follow-up 719）

短剧按故事创作、影视改编、Prompt 编译与出片、剪辑、声音与音乐、成片交付组织。调研和资产独立。跨剧规则和模块来源由[共用工作流](../../../../.agents/references/project/ai_video_workflow.md)维护。剧目数据中的标识不切换工作流。标记过时的作品保留为资料，不续跑。

- `GET /api/episode-workflow` 按集展示故事、分镜与正式输入。`POST` 仅受理故事稿的版本化保存与确认，版本冲突报 409。
- 分镜以 `_internal/scene_shots/` 主版、索引和 `_internal/scene_assets.json` 逐镜选包为准，由 `tools/episode_shots.py` 统一读取。集内编号从 1 连续排列，场次为 `<分集>_sN`，镜头目录为 `scenes/<分集>_sN/shots/stM/`，完整键为 `<分集>_sN_stM`。局部重号不能串场。
- 编译数据按登记的 `shot_inputs.json` 与强 Schema 核对。一镜一组，试拍绑定同镜。首帧、走位图与技术核对资料按用途区分。缺失、错版或校验失败须显示原因，不能从散落文件重建另一个版本。
- 各剧按同一 [FR-111](#fr-111) 使用资产。出现未知标识、缺少登记或无效指纹时报告缺项，保留原件和审计。
- 教学视频按其系列规则组织。在实际存在 `storyboard/storyboard.json` 时从该期目录进入 `/storyboard-preview?path=<知识点>`。

工作流目录变更后运行 `python tools/workflow_catalog.py --fix` 和 `--check`。来源身份为作用域与路径。编号连续、来源可读、分类可达。冻结记录只追溯，不回写。

## 整集审片串联（follow-up 260）

集页面顶部「审片串联」（URL `view=reel`）：选全集或一场，按分镜场序、镜序取每镜 `renders/` 下最新一条生成（与生成记录同一排序），拼成一条审片视频。

- 每条用 ffmpeg 重编码成统一规格（1280×720 等比缩放加黑边、30fps、yuv420p、AAC 48k 立体声；缺音轨补静音；按源画面长度截断——高码率素材上 `-shortest` 配 `apad` 会让音轨超长），再用 concat 接起来（视频不再编码，音频再编一次）。中间件按「源路径＋大小＋修改时间＋规格版本」缓存在 `review_reel/segments/`，没有清单再用的自动清掉。
- 最新一条打不开（例如还在下载写入）就退用上一条，章节里注明；一条都没有的镜头列为跳过（「还没有生成」/「最新几条都读不出」）。
- 产物 `episodes/epNN/review_reel/{epNN}_{all|分集_sN}.mp4` 与同名清单 JSON（指纹、时长、章节：场、镜头 key、take 目录、起止秒、审核状态、备注；跳过的镜头）与 `.status.json`（进度）；整个目录在 `.gitignore` 里。章节起止按各段容器时长累加，与 concat 的偏移一致。
- 所选各条的路径、大小、修改时间不变（同一指纹）就直接返回上次结果；有了新条或文件变了，状态标「不是最新」，重新生成只重编码变了的段。审核状态读取时按 take 目录换成当前的 review.md 状态行。
- API：`GET /api/review-reel?episode_path=&scene=` 返回状态（none / running / done / failed / interrupted）、进度、清单、是否过期与场次选项；`POST /api/review-reel {episode_path, scene}` 开始（后台线程，经 Origin 守卫），同一份同一时间只跑一个；服务重启后残留的 running 显示为「上次拼接被中断」。视频经 `/api/media`（沙箱路径，支持 Range）播放。
- UI：范围选择、生成按钮（已是最新时不可点）、进度、播放器；右侧章节列表随播放高亮当前镜头，点击跳到该镜起点，另有「镜头页」链接回到该镜的 Prompt 页；下方列出跳过的镜头。

## 逐镜空间参考

本地俯视核对图和动作预演按登记用途展示。出片时使用正式输入中的带景参考、机位和逐镜凭证。哪些资料可以上传，由 `tools/seedance_schema.py` 和 `tools/scene_assets.py` 核验。

## Overhead 与 previz 的手持物（follow-up 262）

制作工具（`tools/`，不在管理应用内）：六模块剧的 overhead.toml 用 `[[carry]]`（who · what · on = 手 / 背 · t0 / t1 · key · len · grip · shape）写清谁什么时候带着什么；手里的盾仍是 `[[actor]] shield`。`tools/shot_overhead.py` 机检 carry 合法、同一件（同 key）同一时刻只在一处（含地上的 `[[prop]]`）、用兵器出手的 `[[hit]]` 那一刻手里有这件；审阅图侧栏列出每人带着什么。`tools/overhead_previz.py` 把它写成 previz 的 `[[角色.持物]]`：在手里的握法跟着那一刻 `[[pose]]` 的持物姿态，背着用引擎新姿态「斜背」（盾「背盾」）；用兵器、不落空的 `[[hit]]` 抄成 `[[命中]]`，渲染自检查兵器真的贴到目标。件的缺省长度与握法表只在 `tools/previz/planschema.py`（`CARRY_KINDS`、`HAND_GRIPS`、`SHIELD_GRIPS`、`BACK_GRIPS`、`SLUNG`）；引擎版本戳 `PREVIZ_ENGINE` 升为 262。

## 草稿与正式条（follow-up 265、719）

所有视频生成遵守[逐批清单与授权](../../../../.agents/references/project/media_generation_service.md#视频生成清单)。草稿、正式条、补拍、重试均须单独确认本批。草稿审核仅记录选条意见，既不提交也不授权下一批。`tools/shot_take.py` 只接续已登记的任务。

`POST /api/shot-take/verdict` 记录草稿条的用户审核。它验证条目录、阶段和审核文件，保留状态变更记录。

草稿放每镜 `drafts/{条}/`（follow-up 266），生成记录与审片串联把 `drafts/` 与 `renders/` 合在一起按时间排。Prompt 编译模块的场次页有「镜头 / 草稿」两个 tab（`tab=drafts`，follow-up 267）：草稿 tab 每镜一格显示最新一条草稿的静音缩略视频、状态与条数，没有草稿的镜头也占一格；点开是放大预览（有声、通过 / 不通过、打开镜头页、← / → 切镜、Esc 关闭）。

## 剪辑模块：草稿剪辑与正片剪辑（follow-up 269）

数据（制作工具 `tools/scene_cut.py` 写，魔兽世界 follow-up 061）：每场 `{集}/scenes/{分集_场}/edit/{draft|final}/cut_v{N}.json`，草稿剪辑只用各镜 `drafts/` 的条、正片剪辑只用 `renders/` 的条；决定里 `stage` 须与目录一致，`phase`、`version`、`base_version`、`status`、`approved_by`、`events`（条、入出点、可选 `audio_in/audio_out`、理由、notes；`placeholder` 为缺镜占位，带 `duration` 与 `text`）、`intentional_violations`、`output.files.{clean,label}.path`（同目录文件名）。

管理应用：`GET /api/scene-cuts?episode_path=` 按分镜顺序列出每场的 `draft` 与 `final` 版本（新的在前）：每版的阶段、状态、成片与标注版路径（文件不在或文件名带路径分隔符就给空）、时长、段数与缺镜占位数、时间线（每段在成片里的起点；只有声音区间与画面不同时才给 `audio_in/audio_out`）、备注与有意违例；读不出的 JSON、`stage` 与目录不一致的版本照列并带 `error`。导航「5_剪辑 → EP」在有剪辑时展开为场次，每场下面是「草稿剪辑 · vN」「正片剪辑 · vN」，链接 `module=edit&scene=&cut=draft|final`；声音与音乐、成片交付仍是占位。页面：「草稿剪辑 / 正片剪辑」两个 tab（`cut=final`，缺省草稿）；不选场次时列出全部场次与该阶段最新一版；选了场次显示版本切换（`v=`）、成片播放器（干净版 / 标注版）、时间线表（点起点跳到那一段）、备注与有意违例；正片剪辑为空时写明要等草稿「通过」、出了正式条再剪。只读。 后期试做（follow-up 290）：同一接口另给 `posts[]`——`{集}/post/trial/post_v{N}.json` 全部版本（新的在前），每版的状态、来源剪辑、成片与 .srt（`output.path` / `output.srt`，文件不在为空）、时长、整片响度与真峰值、字幕条数与语言、地名字卡、每场的声音层（环境声 `beds` 的文件名或合成种类、配乐 `music[]`，各带 dB）与声音说明；导航在剪辑 EP 下列「后期试做（声音、字幕、字卡） · vN」，链接 `module=edit&scene=post`；页面列在场次表最前，选中后显示版本切换、成片播放器与声音层表。只读。


## FR-112 · 公共资产库

跨剧原型统一从 `/public-assets` 进入，读取公共资产目录。系列树列出实际剧目，不把历史库的分组、预览或目录投影为资产入口。历史设定、原图、引用及审查记录保留在原处。公共原型在具体剧中使用时按 FR-111 登记。

「公共资产库」是左栏 AI Videos 下与剧目同级的入口，可按场地、实例、区域、机位逐层展开。具备室内外连续空间、可编辑 Blender 工程和多角度原图的场地单独展示，未齐的线索归入研究备选。从左栏「图册与指南.md」或 `/public-assets?book=1` 查看同一份手册，图文、校核图和工程均指向同一版本。下载支持带本机链接的 MD 和可离线解压的整包。技术检查、独立审查、剧集发布应区分显示。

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

剧的 `2_世界观人设/props/shop_items.json` 存在时，地图资产页抬头显示「🛒 商店货单」入口，路由 `/shop-items?drama=...&seller=...&item=...`。左栏列出售方（键、中文名、类型、位置、件数），右侧为该出售方物品格（缩略图、中英文名、价格、合成路线），点物品显示「哪些出售方卖它」并可跳转。后端 `GET /api/shop-items?drama=...` 只读该 JSON，路径限制在剧目录内；无文件返回空 `source`，坏 JSON 在 `error` 中说明。地图区域中属于出售方的资产附「🛒 货单」深链接。


## Follow-up 388 — 独立发布后端

发布代码、平台流程与任务账本唯一归属 `C:/workspace/media_publisher_service`，提供 HTTP API、MCP、CLI 和 Python SDK。管理 UI 新增 `/publisher`；同源 API 只转发到 PUBLISHER_URL，不 import 发布服务或读取其数据目录。视频和封面经 HTTP 上传。制作侧保留素材、章节、署名、AI 事实、QC 和交付适配；发布状态只认独立 SQLite 账本，旧 uploads.json 只读历史并可幂等导入。生成后端 media_generation_service 与发布后端分离。

prepare 不调用平台；execute 才执行。默认私享、浏览器人工发布、未知结果不自动重提。同平台并发受原子锁约束；文件哈希与 QC 绑定。验收覆盖独立安装、HTTP 文件上传、幂等、认证、指纹漂移、执行状态、未知结果、历史导入与 UI 集成，平台调用均 mock。


## 独立教学主题（follow-up 424）

教学系列可通过无分季的 `课程表.md` 表格首列 `[主题标题](topic_slug.md)` 登记独立内容。左侧在系列下直接显示标题，打开同目录的 Markdown，不添加季、课次、前置关系或制作状态；对应入口称「主题列表」。仅接受存在且不是符号链接的同目录 Markdown，外链、跨目录及缺失目标不生成导航项。其他系列原有分季与知识点目录导航继续适用。当前使用者为 `edu_videos/data_history` 的 SCD1 与 SCD2。


### 无编号教学主题与制作目录（follow-up 425）

无分季主题表的同目录 Markdown 可与同名 `tNN_` 制作目录配对。左导航仅显示主题标题一次，展开现有故事板与真实材料；内部编号不出现在主题显示名。目录有成片预览时优先使用其预览地址，否则回到原主题文档。仅接受存在的本地非符号链接文件与目录，分季课程解析保持现有规则。


### 首屏与预览加载（follow-up 439、513）

按 FR-107 加载当前分支，按需加载预览页面、媒体和 3D 查看器。预览深链接直接定位对应剧、集或教学期。教学根为 `ai_videos/edu_videos/`。界面刷新不能重置正在播放的位置。


## 471 · 剧内连续性卡片

已启用游戏取材的剧在 `2_世界观人设/_internal/continuity.json` 提供分组卡片时，AI Video 左侧剧目树增加关卡分组、逐镜故事板和试剪入口。剧首页沿用 `/drama`，用 `deck` 和 `id` 定位。原游戏链接和带 `screen=1` 的试剪深链保留完整应用导航。镜头定位使用场号和镜号组合，离开试剪可从人物、场地、道具反查使用它的镜头。

卡片只读，图片、原作对照、试音、对戏、规划图和镜头代理需位于本剧目录。分组里用唯一卡号定位，鸟瞰图使用比例坐标关联场地。切换试音时暂停上一条，不自动替换整集台词或提交审批。卡片缺失时只影响对应审看资料。

## 472 · 故事板和有声预览共用剧页

有连续性卡片的游戏取材剧进入剧名时默认打开「故事板与预览」。素材采集归入调研，故事板与预览归入影视改编。资产统一遵守 FR-111。

- `/drama?drama=…&deck=board` 同时显示播放器、分场镜头列表与选中镜头的资料。用场号加镜号定位。点击缩略图从该镜播放，播放时列表跟随，保留字幕、音轨和逐镜意见。
- `deck=game` 沿用同一左栏，按游戏场景、类别、适用时按人物、单件展开。右侧显示素材、回放与审阅功能。切到游戏时暂停试片，点回故事板保留位置。切换分支后只突出一个当前项。
- 原故事板、对应版本的试剪和游戏素材链接在剧内解析，保留选中的镜头、素材或原片时码。其他集、其他版本和独立对白排练不改。此次调整不改采集登记、角色定稿和审批状态。

## 473 · 恢复编号模块和剧内资产库

保留 0 至 7 一级模块，素材采集在调研下，故事板与有声试片合并在影视改编下。剧集工作流、导入、审核和资料维护入口仍可用。所有剧的资产入口遵守 FR-111。

审看资料按 `kind` 标注类别。人物卡的可选 `audition` 引用剧内 MP4，`lines` 按场和镜索引署名对白。播放一个声样或试镜时暂停其他声音。人物试镜、试剪配音和正式视频审批各自保留状态。游戏系统提示不计作演员台词。

「4_Prompt编译与出片」按逐镜登记展示正式输入。首帧及画面提示词在对应故事板镜头中查看，不作为正式输入凭证。

## 474、475 · 试音比较与统一资产卡

《仙剑奇侠传》的两位人物使用 `voiceTest` 展示同词试音，编号试听默认隐藏音色名。点击连听依次播放五个新版本，单点编号跳出连听。可单独播放相同台词的 Seedance 试镜原声，或者接上该场稳定的李逍遥回应。新版本只用于比较，标签页内的首选不改变角色定稿和试剪。

剧内审看卡用 `origins` 关联本剧原始资料，多个角度可指向同一张卡，每个目录只能归入一张卡。原件查看、导入和三视图提取独立于资产登记。
