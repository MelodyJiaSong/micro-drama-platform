# changelog · xianjian_yi

## 立项（重启） — 2026-09-19 15:36:21
Source: user_input/raw_prompt.md + follow_ups/202609.md - section 001
Summary: 删除旧的 xianjian_yi_mv（MV 单片），改立为按游戏进度逐场景推进的 81 集长篇电影，体裁定为 ARPG 式一镜到底。

删除（不可恢复）:
- ai_videos/xianjian_yi_mv/ — 整个旧项目（421 文件 / 370MB：52 镜分镜、11 张人物卡、11 处场景、6 件物件、全部 png/mp4/mp3）
- ai_videos/_deleted/xianjian_yi_mv* — 8 个历史归档（161MB）
- specs/ai_video/xianjian_yi_mv/ — 旧 spec（raw/revised prompt、三个月 follow-up、changelog）
- ai_videos/assets.json — 移除 198 条 xianjian 资产条目（R2 对象未 prune，仅脱离索引）

保留并迁入新结构:
- ai_videos/xianjian_yi/_series/0_原作资料/ — 98 柔情版全剧本 + 95 官方攻略本 + 场景志 + 剧版对照 + 图证
- ai_videos/xianjian_yi/_series/characters/c1_李逍遥/ — 人物卡 + 立绘 + turntable（旧项目唯一保留资产）

新建:
- ai_videos/xianjian_yi/series.json — 系列标记（episode_prefix=xj）
- ai_videos/xianjian_yi/proposal.md — 立项总纲 + 一镜到底 divergence note
- ai_videos/xianjian_yi/README.md — 中文说明
- ai_videos/xianjian_yi/_series/series_bible.md — 跨集不变量
- ai_videos/xianjian_yi/_series/episode_map.md — 81 集分集表 + 几何复用表
- ai_videos/xianjian_yi/_series/0_原作资料/refs_game98/ — 逐场景参考帧库（派生缓存）
- tools/fetch_xianjian_refs.py — 参考帧库抽取工具

harness 侧改动:
- tools/assets/scanner.py — refs_game98/ 加入派生缓存跳过名单，不进 R2
- .gitignore — 新增 ai_videos/**/refs_game98/；_raw/ 规则由 ai_videos/*/ 放宽为 ai_videos/**/ 以适配系列嵌套

## Follow-up 002 — 2026-12-18 21:59:42
Source: user_input/follow_ups/202612.md - section 002
Summary: 重拍准备期只建游戏资料库与首个游戏场景试采计划，逐场交接

Auto-updated:
- ai_videos/xianjian_retake/README.md、workflow.json 与 0_research/game_capture — 单独的现役重拍目录，建立逐场、分批、人物多向、实机证据和补采规范。
- 0_research/game_capture/采集提示词.md — 可交接给下一游戏会话，按本场要求核查原声、人物、互动与停点。

验证: 启用剧能从 Web 进入，核对规范、复制交接单、按真实资料刷新与回看均可用。旧剧保持归档。

No conflicts found in: （未单独核查）


## Follow-up 003 — 2026-12-18 22:34:47
Source: user_input/follow_ups/202612.md - section 003
Summary: 接手实玩仙剑 98 首个卧房场景，完整取材入库后停在房门内等用户反馈

Auto-updated:
- 0_research/game_capture/_internal/G001/r01 — 实玩 98 柔情版余杭客栈卧房，采集室内全景、人物实际斜向、主线与复查对白、拾取、配乐和音效，保留原始记录及独立停点。
- G001/plan.json、register.json 和剧内规范 — 登记 74 件。未进门外，无战斗和技能，固定视角的缺向如实保留。

验证: 63 张图、8 段视频和 3 段声音核对通过。隔离档读回 S002 地图 12，红门内坐标 1184、368。真实库 0 条用户审阅，未提通过，未开 G002。

No conflicts found in: （未单独核查）


## Follow-up 004 — 2026-12-18 22:56:41
Source: user_input/follow_ups/202612.md - section 004
Summary: G001 用实机素材做 Codex 剧照及有声分镜试片，反查并修订采集规范，限定本场，不提交 Seedance

Auto-updated:
- episodes/ep01 与 2_世界观人设 — 《木头剑》改编、双人定妆和三视图、4 张空景、22 镜与 30 张试片画面。媒体服务临时对白和器乐，另备游戏音乐版。静帧随音轨播放，双版本下载及 44 张 PNG 原图。
- 0_research/game_capture 的试拍复盘、采集规范、提示词与帧对照 — 7 段动作补 26 个时刻，56 件实机素材与试片镜头双向定位。区分画外喊话、道具状态、离场空位和美术补设。

验证: 21 个接点、场板、表演及文稿机检通过。两版混音均为 82.654 秒，双声线做了远程转写核对。下载包经 HTTP 校验、断网试播和逐帧意见导出。未提交 Seedance 或渲染动态视频。试片未锁定，不代用户听审。正式视频提示词尚未编译，shot_pack sync/check 均缺 prompts.json。
费用: 临时配音、音乐、转写和 Codex 图片的请求记录在本机各归属 request_log.md。总费用未确认。

No conflicts found in: （未单独核查）


## Follow-up 005 — 2026-12-19 08:45:51
Source: user_input/follow_ups/202612.md - section 005
Summary: 为余杭客栈试片两名角色各出五个独立候选人，供用户看图选择。

Auto-updated:
- ai_videos/xianjian_retake/2_世界观人设/characters/_internal/casting/G001 — 李逍遥 X1–X5 与李大婶 S1–S5 各五位新试镜候选，独立的 PNG、提示词、编号总图、离线选图包与试镜清单。
- AI Video 第一关 · 余杭镇 / 余杭客栈 / G001 人物试镜 — 可查看候选、原试片定妆和实机人物。尚待用户选人。

验证: 10 张原图均 1122 × 1402 且逐张查看。HTTP 下载、压缩包校验与手机断网打开成功。媒体服务查询和十次图片生成均有对应回执。首场实录、7 条动作和 3 个声音已重播核对。用户审阅与原有 82 项试片文件指纹均未改变。
费用: Codex 内置出图，实际费用未确认。

No conflicts found in: （未单独核查）


## Follow-up 006 — 2026-12-19 09:12:08
Source: user_input/follow_ups/202612.md - section 006
Summary: 第二轮重选李逍遥，兼顾俊朗与痞气。李大娘以第一场故事板为参照。按各自十张制作。

Auto-updated:
- ai_videos/xianjian_retake/2_世界观人设/characters/_internal/casting/G001/v2 — 新增 X6 至 X15、S6 至 S15 各十张，参考原故事板面部和表演，含单角色总览、四组配戏、故事板对照、离线网页与原图包，保留 v1 清单。

验证: 20 张均为独立 1122 × 1402 PNG，已逐张查看，媒体服务目录与出图合计 21 次请求都有结果。在线下载、原图逐一校验、离线打开及窄屏验证通过。游戏 74 件资料与原试片 82 项输入未改。
费用: Codex 内置出图，实际费用未确认。

No conflicts found in: 原试片、上一轮及游戏素材未覆盖。


## Follow-up 007 — 2026-12-19 09:27:35
Source: user_input/follow_ups/202612.md - section 007
Summary: 李逍遥以上轮 X6 和 X12 为底，李大娘下巴参照 S7，各生成 10 张第三轮试镜照。

Auto-updated:
- ai_videos/xianjian_retake/2_世界观人设/characters/_internal/casting/G001/v3 — X16 至 X25 全部引用 X6、X12，上下排各以一张为主，S16 至 S25 均以 S7 的下巴和下颌为参照。新建角色总览、底图对照、婶侄对戏和可切换底图的离线原图包。
- G001 人物试镜页已指向第三轮，保留两轮原件。等待用户选人，未换试片。

验证: 20 张 1122 × 1402 原图均已逐张检查，21 次请求有回执，实参底图摘要与用户指定的三张逐一匹配。20 张在浏览器内正常显示，角色筛选各 10 张。对照、刷新、复制、下载和离线底图切换均通过。游戏场景及试片 82 项输入保持原状。
费用: Codex 内置出图，实际费用未确认。

No conflicts found in: 上一轮原图与角色定妆、试片、游戏素材入库和审阅结果均已保留。


## Follow-up 008 — 2026-12-19 09:40:30
Source: user_input/follow_ups/202612.md - section 008
Summary: 第四轮各十张。李逍遥沿用 X6 与 X12，轻微柔化两侧下颌角。李大婶以 S17 为参考，提供十种不同的选角变化。

Auto-updated:
- ai_videos/xianjian_retake/2_世界观人设/characters/_internal/casting/G001/v4 — X26 至 X35 轻微减弱两侧下颌角，以 X26、X31 分别与 X16、X21 做同机位对照。S26 至 S35 均以 S17 为参考，变化眉眼、笑容、角度和表演。
- G001 人物试镜切换到第 4 轮，新增下颌对照、分角色总图、婶侄表演配对与含五张参考底图的原图包，可离线拖动 X26 和 X31 对照。前三轮和正式试片保留，尚未定人。

验证: 20 张独立 1122 × 1402 原图逐一查看并核对下载、压缩包及参考图摘要。21 次媒体请求都有结果。浏览器 360 至 1440 宽的选片、恢复与并排查看正常，离线弹窗、切换底图、键盘和拖动对照通过。首场 74 件素材的审阅版本与 82 项试片输入未变。
费用: Codex 内置出图，实际费用未确认。

No conflicts found in: 前三轮 50 张试镜原图、试片及源游戏资产。


## Follow-up 009 — 2026-12-19 09:53:12
Source: user_input/follow_ups/202612.md - section 009
Summary: 确认第四轮 X28、S33。为两位选定的原创试镜演员制作独立 Seedance 9:16 人物建立视频。

Auto-updated:
- ai_videos/xianjian_retake/2_世界观人设/characters — 保留 X28、S33 确认原图和定妆。依 010 后续指示以两条 9∶16 原声试镜替代无声计划，各自保存原片、声样、时码、抽帧和正侧背。
- characters/_internal/casting/G001/selected/X28-S33 — 保留等待答复时的状态及原声两条独立授权范围。初始无声上传失败，任务已停。X28 原声上传确认失败后重试成功。

验证: 两条成功片均为 720×1280 H.264/AAC，X28 6.080 秒，S33 7.072 秒。逐条解码、网页播放和远程原声转写一致。六个方向中 S33 的正背因原片只转到斜后，依据该造型补画，其他五个方向直接截取。无正片任务。
费用: X28 2d703e71-7be1-4740-91e7-6cad780a3369 120 积分，S33 59624b1b-4f2d-476a-85aa-a726210b2ac7 140 积分，按两条成功视频回执去重。

No conflicts found in: X28 和 S33 为第四轮用户选择。演员方案审查、人物原片、剧集正式放行各自独立。旧版留档。


## Follow-up 010 — 2026-12-19 10:04:41
Source: user_input/follow_ups/202612.md - section 010
Summary: 先出两位已选演员的短原声试镜，取三视图及音色，更新首场并实玩下一场，增加不改变剧情的建筑和环境观察。

Auto-updated:
- ai_videos/xianjian_retake/episodes/ep01 — 更新两场文本、影视分镜、正式位置的 44 张镜首图及 16 张切图、三音轨有声静帧试剪、对白排练和离线审片包。前版封存 125 项。
- 0_research/game_capture — G002 主线和两条独立探路分支共入库 101 项。新增余杭井巷、码头、店面、内室、楼梯与后厨，调整交接词和取材说明。
- previews/g001_g002_v2/_internal/qa — 记录对白出处、局部转写缺口、浏览器播放、压缩包验证和待审边界。清单重新绑定 209 件材料，九项均未代审。

验证: 175 件实机登记指纹吻合。整片实速 143.62 秒，播放 44 镜、61 次画面、63 条字幕。两章、三声轨、移动端、反馈导出、26 个下载与媒体链接和旧版均复测。两场 scene_board 当前有效。没有编译正片 prompts.json，shot_pack sync/check 均未完成。独立观众因会话记录容量限制未审，57.87–85 秒成混未取得转写，仅核同源干声。人工听审待用户。
费用: 沿用 009 两条视频。32 次确认成功的语音回执共 384 积分，其中 30 句采用、2 句替换，详见 qa/reported.json。未知请求、图片与转写未计入。

No conflicts found in: 没有推进 G003 或改动玩家存档及两场用户反馈。拍摄正片、定剪、发行均未批准。


## Follow-up 011 — 2026-12-19 12:10:32
Source: user_input/follow_ups/202612.md - section 011
Summary: 李大娘双声样、两场全部角色卡与声样、建筑和余杭总图，按引用重建故事板

Auto-updated:
- 2_世界观人设 — 第一关当前范围收录 23 张带正侧背与声样的人物卡、镇图、客栈与室内 9 卡、街巷与河市 9 卡及 7 件道具。李大娘保留 S33 作比较，A、B 可分别听独白和接 X28 同一句原声的对戏。
- episodes/ep01 — 依据新版定妆、场地和机位图更新两场 44 镜、60 幅静帧、3 轨试剪及镜头对应表。旧版 204 个文件内容封存并校验。保留整集原有配音。
- 剧 README、实机取材规范与交接词 — 补充读档复核、行走图和肖像的证据区分，记录小物件持有、左右与室内外相接。

验证: 完整浏览器实速播放 143.62 秒，61 次画面、63 条字幕、44 镜与时间表一致。49 卡遍历，25 条声样与 3 条对戏可播放，远程转写复核，B 的叹词未转出。表演机检和两场 scene_board 通过，599 件材料绑定后九项均待审。未编译正片 prompts.json，shot_pack sync/check 未通过。没有独立复审、用户听审、锁片或新视频任务。
费用: 即梦语音经媒体服务 26 条成功回执，按 job_id 去重共 312 积分，含替换试音。图片、转写未计入此数字。详见 yuhang_v3/_internal/qa/charges.json。

No conflicts found in: 保留 X28、S33 试镜和第二版试剪，候选仅供比较，未更改用户审核结果。


## Follow-up 012 — 2026-12-19 12:11:44
Source: user_input/follow_ups/202612.md - section 012
Summary: 以实机立绘与角色动作补正角色身份与造型，补玩查证

Auto-updated:
- 2_世界观人设/_internal/yuhang_v3/scout — 用 G002 主线停点副本重走门口，补取醉道士第 157 帧立绘。保留副本来源、输入、事件与图像指纹。
- 2_世界观人设/characters 和 episodes/ep01 — 四张对话头像分别核对发带、下巴、头巾、胡须，单列蓝巾和青衣。放大走访帧复核鱼贩、船工与三个孩子的衣帽，更新相应镜头，标识五官推定。

验证: 主线和勘景共 175 个已登记文件指纹吻合，补拍起始存档与主线快照一致。23 组定妆、69 幅分图逐像素重组无差异。95 份图像参考副本核对原件，重做前后纳入资料记录。调用时 3 个组合镜头超过参考张数上限，改用拼接定妆后成图。
费用: 声音已计入 011，不重复计费。图片与转写无可核实积分合计。

No conflicts found in: G003 未推进。未改玩家原档，未把补拍对白写入正片。角色年龄和小幅行走图的面貌细节仍由用户审定。


## Follow-up 013 — 2026-12-21 14:15:36
Source: user_input/follow_ups/202612.md - section 013
Summary: 仙剑实机音乐双版乐团改编与场景选用

Auto-updated:
- ai_videos/xianjian_retake/README.md、_internal/music/{collect.py,catalog.json,original,levels.py,levels.json,check.py} — 核对 219 个实机场景与 224 个批次记录、7 集 47 场。取 38 曲，32 首有循环标记。分镜绑定实际批次与曲号，未分集不猜。

验证: 38 个原声、76 个采样演奏 WAV 全部由 Chrome 解码，原声和演奏文件 SHA256 见 catalog.json 和逐曲回执。原始 014、040、045 达满幅，保留源文件。001 未对应登记场次。未逐首听审、未锁片。
费用: 实机分轨无生成费，乐团版见 014

No conflicts found in: （未单独核查）


## Follow-up 014 — 2026-12-21 14:21:57
Source: user_input/follow_ups/202612.md - section 014
Summary: 明确乐团双版音乐取舍

Auto-updated:
- ai_videos/xianjian_retake/_internal/music/{trace.py,performance,arrange.py,produce.py,arrangements} — 仅按实录曲号读取 SDLPAL 播放事件。A 保留起止拍点，B 调整配器、层次与力度。每曲两版的请求 ID、谱面及输出 SHA256 见各自 request.json、score.json、receipt.json。
- 独立媒体服务 C:/workspace/media_generation_service 的 tools/orchestra_score.py、install_orchestra.py、orchestra_samples.json、libs 的 model__query、generation__writer、generation__command、apps/api/app_factory.py、pyproject.toml、README.md、tests/test_orchestra_score.py。制作端 tools/production_checklist.py 与对应测试确认演奏谱是音乐任务。

验证: 38 对乐谱每版共 3660 个指定旋律音符音高与起止一致，A 与读取的有声事件逐项一致。VSCO 2 CE 209 个采样验指纹。独立服务 125 项、清单 18 项通过。024 B 纠正类型后原 ID 提交，087 A 原任务恢复。未独立听审。未做发行授权确认。
费用: 76 个服务任务逐版留痕，使用乐器录音采样，无付费生成调用

No conflicts found in: （未单独核查）


## Follow-up 015 — 2026-12-21 14:51:47
Source: user_input/follow_ups/202612.md - section 015
Summary: 对照用户参考检查并重制两版管弦乐，保留原始素材和剪辑绑定。

Auto-updated:
- 参照用户 Track31 工程重编 38 首共 76 版，031 B 沿用参考问答与渐强，A 保留全部实机事件并加同度或低八度叠奏。新版由独立媒体服务分奏法渲染，旧版保留，未替用户选用。

验证: 两版每首均抽听片段，未逐首全长或独立听审。38 原声与 76 新版在浏览器解码通过，47 场重采核对一致，每版 3660 个主旋律事件与 A 全声部校验通过。媒体服务 127 测试及曲库选版测试通过。
费用: 媒体服务采样演奏，无收费生成调用。

No conflicts found in: （未单独核查）


## Follow-up 016 — 2026-12-21 15:55:51
Source: user_input/follow_ups/202612.md - section 016
Summary: 保持 A 原样，以主旋律为锚重写 B 版的伴奏、段落和主奏。

Auto-updated:
- 保留 A，38 首 B 重写主奏、节奏伴奏与分段，031 专谱，旧 B 归档。

验证: 抽听 38 首新版开头与 031 全部乐段，未做独立全长听审。全部 76 版谱面可复现，两版 3660 个主旋律音符时值音高匹配，实机原声与 47 场绑定不变，未选版。
费用: 媒体服务按乐谱演奏，未调用付费模型。

No conflicts found in: （未单独核查）


## Follow-up 017 — 2026-12-21 16:20:21
Source: user_input/follow_ups/202612.md - section 017
Summary: 按和声与实际乐器演奏约束修订改编版，保留 A、实机及场次绑定。

Auto-updated:
- 重录 38 首 B 版采样演奏，校准定音鼓，按乐句安排音区、和声明确处与留白、分人换气及竖琴固定踏板。保留原声与 A、归档前一轮 B，未选版。

验证: 主旋律 3660 事件、分部实音范围、换气间隔与分谱重叠、竖琴音集和鼓组固定音高检查通过。完整听 031，另 37 首抽听。无独立全曲听审或真人试奏。47 场不变，浏览器解码 114 音频、开头连续对比通过，媒体服务 128 测试通过。
费用: 服务采样演奏，无付费模型调用。9 项短暂 unknown 均按原任务号收取成品。

No conflicts found in: （未单独核查）


## Follow-up 018 — 2026-12-22 09:30:46
Source: user_input/follow_ups/202612.md - section 018
Summary: 仙剑重拍前十集分集复核与剪辑预览。

Auto-updated:
- ai_videos/xianjian_retake/README.md、episodes/ep01/README.md 与 decisions/story.md 记录分集候选和切点。episodes/ep01/previews/ep01_arc_v1 至 ep10_arc_v1 保存十页预览。EP03–05、08–10 重剪，EP01–02、06–07 复用原整集。episodes/ep01/_internal/arc10/assemble.py、verify.py 与逐集 epNN.json、checked.json 留存剪辑决定、版本、输入输出 SHA256 和验播结果。

验证: 原有素材剪辑前清单 gate 通过。三份说明与分集决策更新后旧清单失效，未转移授权。故事自检齐全。Chrome 十页音视频解码、媒体范围、集号、前后集导航、132 个时点及分段点击通过，连续覆盖 S1–47 与 G048–066。第3集四句缺人声。第8–10集为实机剪辑。未做新 ASR、独立审片或锁片。
费用: 只剪现有素材，无新生成、无积分消耗。

No conflicts found in: （未单独核查）


## Follow-up 019 — 2026-12-22 09:49:08
Source: user_input/follow_ups/202612.md - section 019
Summary: 前十集按剧情重排，保留原版对照。

Auto-updated:
- ai_videos/xianjian_retake/README.md、episodes/ep01/{README.md,decisions/story.md} 更新 v2。episodes/ep01/previews/ep01_arc_v2 至 ep10_arc_v2、ep02_board_v2 至 ep06_board_v2 和 S17–47 单场有声分镜章节标签。EP02 及 EP10 复用既有压缩流重封装，SHA256 分别以 dfb6efded756、bf17108918df 开头。episodes/ep01/_internal/arc10_v2/ 保存脚本、剪辑清单、逐集及标签 SHA、检查记录。2_世界观人设/_internal/review_navigation.json、_internal/music/catalog.json 调整集场索引，collect 重核原录音，38 首原曲和 76 版配器指纹不变。

验证: 十集实测音视频解码、683 个定位段、146 个时间点、上下集导航及两处连续播放，EP02 至 06 故事板分场与 47 场曲库核对通过。仅实机未编场的 001 无绑定。旧出片清单因三份剧集说明变更仍失效，未迁移审批。沿用四句暂缺人声，未作新 ASR、独立审片、锁片。
费用: 仅重排和重封装现有声画，未发起生成。

No conflicts found in: （未单独核查）


## Follow-up 020 — 2026-12-22 10:33:32
Source: user_input/follow_ups/202612.md - section 020
Summary: 重排六集并延伸到十集，回到实机补采，自验审看资料。

Auto-updated:
- 在 xianjian_retake 保留旧版，新建十集故事板 v3。前 47 场按新版分组，新绘 G048–119 共 261 个画面与 27 张资产，补走五段 PAL98，附原始对白页、逐集导航与下载。仅做静态预览，使用已有声音。

验证: 核对 10 个页面 119 场 660 镜的清单、时间与图片，Chrome 逐场定位、末字幕和 8 份压缩包通过。212 个原资料包同步正常，故事自检通过，曲库 38 首，原有未绑定 001。未独立审片或做 ASR，EP02 仍缺四处人声。

No conflicts found in: 保留旧分集、源存档、原故事板与生成批准状态。只改本剧审看层和分集关联。


## Follow-up 021 — 2026-12-22 10:52:12
Source: user_input/follow_ups/202612.md - section 021
Summary: 为仙剑重拍创作片头片尾，按实机材料写词，通过媒体服务提交 Suno 并整理试听。

Auto-updated:
- 仙剑主题与片尾试听。独立器乐《回首是余杭》引用 024、031、077 并写八小节新主题，交付 24 位 WAV 和可编辑 MIDI。Suno 以 087 实机原曲作 Cover 得到《灯还亮着》两版，保留第一轮 4 首 8 版人声供对照。网页提供对谱填词、选择、下载和清单。

验证: 回听完整独立器乐与各人声片段，核对实录 087 上传摘要与实际 Cover 引用。031、024、077 的实录及本地乐团改编均被识别为已有录音，未生成这三组音频改编。第一轮《门没闩》咬字有误。浏览器验证 11 版和 8 段参考实播、文件摘要、切换与刷新。未发布或替换剪辑。
费用: Suno 成功 5 个任务共 10 份 MP3，积分未返回。乐谱服务演奏 1 份 WAV。

No conflicts found in: （未单独核查）


## Follow-up 022 — 2026-12-22 11:16:03
Source: user_input/follow_ups/202612.md - section 022
Summary: 逐镜核对前十集配音和图片，补齐说话者三视图及 Seedance 角色视频。

Auto-updated:
- 十集故事板预览 v4，补齐 307 句并修正仙灵洞天读音，273 个重绘或新增画面、340 张高分辨率原稿导出。68 位有对白角色全身视图与 Seedance 试镜齐备，新增 36 段人物视频，更新审看页及导航。

验证: 604 句对白逐句对照远程转写并抽听，10 页 119 场 808 个画面位置实测，68 人浏览器图像与视频核验，下载包 CRC 通过。shot_pack sync/check 212 ok，故事交稿前自检齐全。听审混用不同音色，未锁片。

No conflicts found in: v3 预览保留；仅更新该剧审看入口与资产，未出正片。


## Follow-up 023 — 2026-12-22 12:45:05
Source: user_input/follow_ups/202612.md - section 023
Summary: 本剧后续对白和预览补音优先 SeedAudio，v4 的 ElevenLabs 临时授权不沿用。

Auto-updated:
- 剧 README 增加配音选择，今后优先即梦 SeedAudio。

验证: 已核对剧级说明与用户偏好和媒体服务约定一致。

No conflicts found in: 保留 v4 和其他项目的设置，未触发生成。


## Follow-up 024 — 2026-12-22 12:46:01
Source: user_input/follow_ups/202612.md - section 024
Summary: 按美丽、可爱、机灵的优先顺序为赵灵儿制作十款多表情选角对照，保留原定妆。

Auto-updated:
- 赵灵儿 ZL11–ZL20 共十张四宫格对照，静听、开怀笑、识破玩笑、想到办法。按美丽、可爱、机灵排序，增加单表情横比、两款对比与原照入口。

验证: 逐张看过十张 1254×1254 原图，桌面和手机尺寸下核对页面、切换和放大，逐张对照 HTTP 文件摘要及压缩包。人物原定妆及 EP 预览未替换。

No conflicts found in: 单独存放选角候选，未修改定妆及正片引用。


## Follow-up 025 — 2026-12-22 13:24:55
Source: user_input/follow_ups/202612.md - section 025
Summary: 赵灵儿再选十款收窄下颌、清晰骨相的多表情候选，分别融合明艳和古典清透两种气质。

Auto-updated:
- 赵灵儿 ZL21–ZL30 十组四格新面孔，收窄下颌，探索明艳与清透古典的不同组合。增加侧转比较、双选直达、四十格总览与下载。

验证: 逐张目检十图四十格，浏览器核验正脸与侧脸横比、电脑和手机布局、两款并排、十张 HTTP 原图及压缩包校验，原图均 1254 方图。

No conflicts found in: 仅更新新候选目录，历史候选保留，未更改正式定妆或镜头资产。


## Follow-up 026 — 2026-12-22 13:38:12
Source: user_input/follow_ups/202612.md - section 026
Summary: 赵灵儿第三轮，放下明星参照，按独立长相、服装和剧情动作制作十组原创多表情选角图。

Auto-updated:
- 赵灵儿第三轮 ZL31–ZL40。十组风格与小戏各异的四格真人试镜照、正脸总览、四十格总览、对比页面与原图下载。

验证: 10 张 1254×1254 原图全部目检，桌面与手机页面的五种视图和两组选角并排比较已实测，逐张核对 HTTP 文件摘要、总览与 ZIP 校验。

No conflicts found in: 旧版和现有定妆保留，场景表演仅用于试镜，无正片更新。


## Follow-up 027 — 2026-12-22 13:49:54
Source: user_input/follow_ups/202612.md - section 027
Summary: 赵灵儿第四轮，以桃花笺、雪中梅为两路面孔，使用正式蓝白服装和双髻珠花，制作十组多表情对照。

Auto-updated:
- 以 ZL37、ZL39 及本剧灵儿正面戏服图为参考，各生成五组四格表情照，合计 ZL41 至 ZL50，附同场双人选比较页、正脸、四十格及原图包。

验证: 逐张查看十组四十格，核对蓝白装束与发饰。桌面和手机视口验证十组、五种视图、五对切换及放大。原图及压缩包 HTTP 内容与落盘校验一致。

No conflicts found in: 仅增加演员候选与独立对照页，原角色、镜头和整集预览保持原样。


## Follow-up 028 — 2026-12-22 14:04:53
Source: user_input/follow_ups/202612.md - section 028
Summary: 基于 ZL43、45、48 出十张同光四格变体并对照原图

Auto-updated:
- 生成 ZL51 到 ZL60 十张四格定妆选角图。ZL43、ZL45、ZL48 各延展三张，末张为三图融合。第五轮页面支持与底图对照、两款同步放大、总览与原图下载。

验证: 核对十次生成审计、底图 SHA256 及成功回执，逐图查看四十格。桌面及手机宽度验证五种视图、各组底图、并排放大与下载内容。侧脸朝向有差异，保留原构图。

No conflicts found in: 仅新增候选及独立对照页，未更改正式选角、剧集或上一轮资料。


## Follow-up 029 — 2026-12-22 14:18:15
Source: user_input/follow_ups/202612.md - section 029
Summary: 赵灵儿正式定版 ZL60，更新人物卡、故事板与十集预览，重点验证 EP03、EP04

Auto-updated:
- 赵灵儿正式选定 ZL60，换人物卡、原照、全身正侧背、选角入口、关联剧照、图库与离线包，原 ZL10 试镜留作历史资料。更新当前故事板、分场与合辑，EP01–10 新增 v5，EP03–10 重绘 92 张用于 101 处。重点入口 EP03 与 EP04。

验证: 核对 26 次出图请求和原图摘要，检查重绘四联图、人物卡及图库。十集 119 场 660 镜 808 个画面逐项浏览器定位解码，播放、跳转与分镜包检查通过，604 句沿用 v4 音轨，十集音频逐字节一致，EP03、04 出场对白实测有播放信号，未重新逐句听审。全剧资料包 check 与 sync 均 234 正常，已编译范围不含 S40 之后。

No conflicts found in: 保留 v4 和旧选角、旧视频，未新生成声音或视频，未改时间轴。已同步七个单场入口和 47 场合辑。


## Follow-up 030 — 2026-12-22 14:49:37
Source: user_input/follow_ups/202612.md - section 030
Summary: 以现定版 ZL60 为基础生成十款明亮幸福的赵灵儿试妆照

Auto-updated:
- 以 ZL60 定版正脸和四格原图为参考生成 ZL61 至 ZL70 十张竖幅近照。第六轮对比页可按浅笑、欢喜筛选，可比原版、任选两张并排放大，附十张总览和原图包。

验证: 逐张查看十张 1122×1402 竖幅，核对参考图摘要与十条出图回执。桌面及手机宽度验证筛选、原版对照、任选两张、原图及下载包，核对落盘内容。

No conflicts found in: 本次独立试妆，保留现有 ZL60 定妆、人物卡及 v5 预览。


## Follow-up 031 — 2026-12-22 14:59:31
Source: user_input/follow_ups/202612.md - section 031
Summary: 以 ZL60 为基础制作 10 张鼻形嘴型变化的正面定妆对比图

Auto-updated:
- 以 ZL60 原定版正脸为参考生成 ZL71 至 ZL80 十张鼻形和唇形对比照，五种鼻形设计各搭配两种嘴型。第七轮对照页可切换全脸和局部、对原版、同组和任选两张，附两种总览与原图压缩包。

验证: 核对十张成图及所用 ZL60 正面参考摘要和服务成功回执。ZL75、80 首次连接失败，确认任务结束且无图后补齐。逐张查看成图，实测桌面和手机宽度的全脸与特写切换、原图、同组对比和下载，检查压缩包完整性。

No conflicts found in: 候选图独立保存，未改已定版 ZL60、人物卡或剧集预览。


## Follow-up 032 — 2026-12-22 16:35:23
Source: user_input/follow_ups/202612.md - section 032
Summary: 使用 ZL75 原图制作多角度与表情试妆照

Auto-updated:
- 以 ZL75 正面原照为唯一参考，制作 6 张不同角度与 6 张不同表情的试妆近照，含角度横排、表情对照、全套总览及原图包。

验证: 核对 12 张照片的参考图 SHA 与生成回执。A04、E02 初次限流后查明无图，再逐张补齐。逐图核对方向、神态和服装，验证桌面与手机宽度下的原图对照、双选、放大、下载包与落盘一致性。

No conflicts found in: 第八轮为独立试妆，未修改 ZL60 正式人物卡、声音和故事板。


## Follow-up 033 — 2026-12-22 16:47:50
Source: user_input/follow_ups/202612.md - section 033
Summary: 仅以 ZL75 为参考，更新赵灵儿人物卡与转身试镜视频

Auto-updated:
- 赵灵儿以第七轮 ZL75 单图完成 Seedance 竖幅有声试镜，取正侧背三视图。已更新人物卡、选角册、全剧试镜包、32 个资料包、23 张首帧及十集故事板 v6。整集和分场原声保持不变。已保留旧版并修复三处导航编号。

验证: 视频 720×1280，远程转写与原句一致。浏览器实测人物卡、选角页、116 张新图和十集 808 个定位点，129 处画面更新，130 镜参考栏，音轨逐集与 v5 哈希一致。九个分场和总览入口实测。405 包同步与检查通过，场故事板最新。试镜不含旧图和旧声样。
费用: 生成服务未返回统一费用。已按授权由 ElevenLabs GPT 图片服务补齐限流的分镜。

No conflicts found in: 核对历史版、当前分镜审看与拍摄参考用途、既有台词音轨和选角历史。


## Follow-up 034 — 2026-12-22 17:41:45
Source: user_input/follow_ups/202612.md - section 034
Summary: 仅用 Downloads 白衣原照重拍十张角度和表情，保留原有发型服装与面部比例，对照页独立审看。

Auto-updated:
- Downloads 白衣玉簪原照单图试妆。第九轮为蓝衣造型。第十轮 LY11–20 保留原衣发，逐张独立生成、正侧与回眸对照，支持按住看原照及 ZIP 下载。LY17 衣领方向有差异，仅作角度测试。已注明与当前角色定版分开。

验证: 逐图验看十张独立 1024×1536 原图。核对每个请求只有白衣原照一个输入，十图哈希互异。浏览器检查逐图切换、按住原图、全幅、放大键盘操作、手机布局及所有下载哈希。
费用: Codex 限流后按本轮授权用 ElevenLabs GPT 图片服务补缺。第十轮四张补图，其中两张经角度复核后换成 Codex 新拍。未获得费用汇总。

No conflicts found in: 白衣试妆保留为独立审看组，未替换 ZL75 正式人物卡、试镜与十集故事板。

