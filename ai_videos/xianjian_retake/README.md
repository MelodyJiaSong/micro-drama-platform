# 《仙剑奇侠传》重拍

**资产制作清单与新会话模板**　[环境资产 · Blender](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/环境资产并行制作_场景清单与会话模板.md)　[人物动作资产 · Unity](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/人物资产并行制作_人物清单与会话模板.md)

## [全剧场次核对](http://127.0.0.1:8766/seedance-inputs?scene=xianjian_retake%2Fep01%2Fep01_s1)

左侧按集选场。每集从 S1 开始，每场按主版顺序从 ST1 连续编号，独立预演单列。固定地址使用分集和场号，例如 [EP03 S1 登岛入林](http://127.0.0.1:8766/seedance-inputs?scene=xianjian_retake%2Fep01%2Fep03_s1)。路径中的第一个 ep01 是存储目录，实际分集由末段决定。

- **镜头列表**保留本场全部镜头，逐镜核对状态、原片、剪入记录、Prompt 和上传原件。重出只更新对应镜头，不能用当批清单覆盖整场。手动重出标记保存在当前浏览器，不会提交生成。
- **场景信息**汇总本场输入验证、原片使用、背景和连续性。切换历史版本时保留原始记录，当前输入只挂在主版上。
- **更新**以 \`_internal/scene_assets.json\` 的主版镜序为准，同步场次目录、各版本分镜、正式输入和导航。每次更新运行 \`python tools/shot_pack.py sync ai_videos/xianjian_retake/episodes/ep01 --scene-inputs\`。不能跳号、缺镜或混用其他集的同号镜头。原始提交、剪辑时间线和下方历史预览保留来源编号，通过映射回查。

## 资产包验收标准 v2

[环境与建筑工程](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background) · [人物造型与声样](http://127.0.0.1:8766/asset-library?drama=xianjian_retake&category=%E8%A7%92%E8%89%B2)

「在用」表示当前所选版本。「验收完成」要求本类必备原件、来源与版本全部有效，且复核记录与该包指纹一致。任一必验项缺失即待验收；更换原件或包版本后重新复核。资产结构通过不等于美术或声音已通过。剧级清单在 \`_internal/asset_acceptance.json\`。

**资产主页**　[环境总览](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background)按地点、实例、区域进入机位主页，每处核对所属实例的 Blender 工程、米制布局和五张独立的 Codex 高清原图（正向、反向、侧向、广角空间总览、俯视布局）。横幅原图最低 1280×720，保留实际像素，不放大补足。图片须追溯到请求和文件摘要，禁止 Blender 截图、渲染或其衍生图。缺图留空，未齐备不可验收。下方关联镜头按实例隔离，来源待对照的历史图不得直接复拍。 [角色包](http://127.0.0.1:8766/asset-library?drama=xianjian_retake&category=%E8%A7%92%E8%89%B2)按角色和版本核对定妆、三视图、开心悲伤愤怒三表情、整卡和声样。单份原件以登记编号定位，提供版本、文件摘要及预览。原件齐备后仍须逐项验收。

**环境是拍摄前置条件**　[环境库](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background)按空间递归导航，例如余杭镇 → [余杭客栈](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=yuhang) → [基准实例](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=yuhang&instance=yuhang) → 主楼 → 二楼 → [逍遥卧房](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=yuhang.bed&instance=yuhang)。每个地点都展开实例，LOD 单独登记。归属、局部米制坐标、门窗通道与模块引用见 `_internal/environment_spaces.json`。没有独立模型的聚合节点仅供导航。每个实例独占一份完整地点 Blender 文件。只有实例主页展示工程下载、布局文件和工程指纹。地点、区域与机位卡均链接到所属实例，停用工程不得出现在在用列表。余杭客栈同一时态的大堂、二楼回廊、后厨与客房共用该实例文件。打斗、火灾或陈设变化影响空间时另建独立实例和文件，分别登记米制布局、固定锚点、材质、机位与五张高清图。坐标和朝向仅作文字约束与检查，不将几何画面送入 Codex。门、楼梯、通道、道具尺寸和遮挡逐一复核。高精度建模优先还原可见结构和表面。缺测量、推定几何或未独立验收的粗模只准勘景。普通环境不需要 Unity 工程。

**场次选择**　逐场选包表的 stage 绑定实例和 Blender 编号、版本、摘要。分镜跨地点或插入回忆时保留原场号，在 cuts 指定新拍摄单元的第一镜，每个连续拍摄单元只用一个实例，禁止跨单元合拍。每镜的 home 必须是该实例中登记的房间或区域。重拍沿用原实例，换版使旧凭证失效。

**逐镜写实**　从同一 Blender 设置米制机位、朝向、焦距和传感器，输出内部投影。用投影和写实照片单独生成该镜的无人背景。留存来源、镜号、机位、请求号、结果摘要与外观复核。写实背景上叠加有明确颜色、形状、朝向和位置的人物及重要物件标识，俯视图来自同一布局。送 Seedance 时说明几何仅约束位置，不继承颜色、形态或渲染风格。首帧使用本镜写实背景。禁止原始三维图、单图裁切、换名母图直传。

**动作分级**　每镜登记普通、复杂动作或武打。武打和复杂动作先从已选 Blender 导入 Unity，核验米制尺度、发力、碰撞、遮挡、路线和运镜。导出本镜 MP4 和同版工程、相机、时长及视频摘要记录，作为动作参考，缺失拦截。普通文戏无需动作视频。历史素材只供回看，未过校验不得送拍。视频提交仍按本批清单审批。

**验收证据**　人物必须逐造型复核本人、正侧背、三种表情、整卡及声样。两类验收均要求复核人、对应包的内容指纹和登记的证据文件。角色研究原页不能直接当成角色包使用。


[资产结构](../../tools/schemas/drama-assets.schema.json) · [逐镜绑定](../../tools/schemas/scene-assets.schema.json) · [水月宫前殿主页](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=palace&instance=shuiyue)

一个角色造型或一个地点都有固定主页。剧级登记表 \`_internal/asset_registry.json\` 记录原件及直接来源，每条引用包含编号、版本、SHA-256。选包表按本集、本场、本镜保存引用。可以预览候选包；出片清单还要通过当次完整核验。

| 对象 | 最低交付内容 | 验收方法 |
|---|---|---|
| 人物造型 | 角色、年龄阶段、服装、版本、定妆照、正侧背三视图、开心悲伤愤怒表情板、一张整卡、声样 | 整卡来源与造型包逐项一致。角色成长或换装另立版本，沿用的声样显式引用。人工比对正面、侧面、身材比例、发型、服饰与音色。 |
| 环境 | 母图、正向、反向、侧向、广角空间总览、俯视布局、材质与固定陈设清单 | 五张高清定装图须保留独立原图回执。广角交代纵深与各面相接处，俯视图用于核对布局。Blender 机位对照另列，不能替代写实图。 |
| 空间仿真 | 记录待建、粗模、已校准或受限，写明限制 | 交付 .blend、实际单位、相机和投影核对。粗模或受限状态保留原因和进度，不能标为完成。禁止把二维裁切当成三维反拍。 |
| 道具与声音 | 对应原件、归属、版本与摘要 | 道具以图像登记，声样与环境声以音频登记。关键道具另核对尺寸、材质、持有者与连续性。 |
| 镜头背景 | 资产主页、母图版本、实际机位图、衍生来源和方式 | 仅独立写实生成可送拍。逐项核对材质、建筑、陈设和光线。来源不符或缺失时停止放行。 |

### 环境逐项复核

**余杭客栈作为独立布景验收。** 本地点按实机复走、五向写实定装、整栋 Blender 工程、楼层剖面与分区实测逐项核对。每个空间和变景均由独立会话先实操游戏，再看完整定装与工程对照，自选区段在同一工程上重新测量。连续两轮都通过且无阻断，才能签核。楼下西端与梯后两间属于补景，单独检查实际模型，实机仅能验证相邻区域。资产页只连接同楼空间和实例工程。下文涉及已拍影片、镜头引用的环节不适用于客栈资产验收。无需加载剧集或识别已有镜头。

定装改稿逐代保留原图和回执。每张图的直接参考按实际提交顺序写入 `sources`，多图改稿用 `photo.basis` 指向本空间同一实例的初始正向原图。五个角度共用这张来源图。仅在反打拍到门外时可额外引用同一实例相邻房间的正向原图，须有实测相通的门。初始正向图和用于补充的邻室正向图都从文字独立生成。中间任一代混入渲染图、缺少回执或换版，全部下游资料退回复查。

每完成一个空间的一个实例，先由制作者实机复走，再开启独立会话。每轮由一位独立复核者从存档自行选择不同路线，先根据游戏原帧记录判断，再查看本版的五张定装图、Blender 多机位和已有影片参照。逐项检查空间大小与朝向、固定陈设及用途、门窗和相邻空间、人物与相机通路、照明色调与材质、不同视角及已拍画面的连续性。无法证实的用途须保留为未知，改编与实机事实分开记。

记录每次退回的依据和处置。修订后重新测量，让新的独立会话复走并尝试找出反例。**最近两轮均须核对同一版工程、五张定装、全部取景对照和影片参考，结论都须为通过，阻断项为零。** 旧版通过记录只保留为修订历史。资产主页可以展开两轮复走，按路线逐帧查看实际输入的方向和返回的画面。

复核记录、存档、按键、帧、工程、勘景图或机检数据缺失或过期时，环境页与逐镜验证均须提示并阻止送拍。各空间独立验收。整栋建筑、相邻房间与另一剧情状态分别签核。两房连接可在同一建筑坐标系内实测，城镇层的定位仍须单独核验。详见 `tools/schemas/environment-review.schema.json`。

余杭客栈的卧房和柴房用同一组通行条件复测。以半径 18 厘米的走位代理体核对所有实机落点和相邻路径，外侧另留 2.5 厘米余量。卧房测两架端点、通道、桌椅间距和四扇窗的开合。柴房测踏面前沿、地面方物及通往卧房的开口。上述尺寸用于本套布景和机位预演，角色动作仍需逐镜核验。

逍遥卧房与一楼柴房每轮至少复走四条路线，须有一条从屋内走出并探索门外。将门内外两个方向的取景都交给复核者。整楼测量须和当前实例、工程、布局绑定。用路线穿过的平面核对门框位置、净宽、净高与门槛，逐级检查木梯落脚点。记录采样密度、碰撞、悬空和顶梁净空，逐项排除假通路。李大娘卧房与柴房同在一楼，大堂北墙从西向东依次为梯脚、李大娘卧房门、柴房门。二楼回廊从西向东依次为西客房、中客房和逍遥卧房。

主页展示的是该地点的环境标准。镜头页展示实际传给生成模型的文件，点击「环境资产主页」可核对母图及关联镜头。更换母图后，旧镜头保留原件，所有引用旧版本的机位重新核验。以宫殿为例，允许反打只拍到入口；石柱截面、墙板分缝、毯边与铜炉位置、侧廊方向必须能和正向画面及平面图对应。

结构校验能发现缺文件、跨版本、角度重复和引用漂移。美术验收仍应查看实图与声样，同一份文件摘要不能证明人物长相、表演或空间正确。环境包处于待审时保留历史材料，审核结果单列于「环境包与镜头一致性」。

## 历史预览

**第 3 集 · 登岛与林战 · 迎风反击**　[有声预览 109 · 1 分 39 秒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_guard109&v=0eec83ba5c3c) · [S32 st6 两只小妖的位置](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_guard109&v=0eec83ba5c3c&scene=s32&shot=st6) · [S33 提示词与拟用参考](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_guard109&v=0eec83ba5c3c&view=seedance&scene=s33&shot=st4) · [两次实机暴击与慢放](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_guard_game109&v=0e52b346a63e)

从船上看到林战结束。G07 用全景交代小妖越过肩头的路线。G10、G11 是新白模，风柱提速，逍遥横刀接住，喊完「拼了！」才起跳重劈。试听沿用上一版同期声。这两组等本版审看后再拍。

**西厢惊变至锁妖塔 · 未分集粗剪 · 6 分 13 秒**　[有声合剪](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/river_to_tower&v=9facd230455e) · [逐镜故事板](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/river_to_tower&v=9facd230455e&audio=1) · [11 段白模与 Blender 工程](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/river_to_tower&v=9facd230455e&audio=1&view=motion)

后续预览按事件串联，包含故事板、白模动作视频、角色配音和背景音。实机采集单独留作取材与核对。

**全剧逐场核对**　左侧「仙剑奇侠传」下可进入 EP01 至 EP10 和未分集预演。每镜按实际扣费列出完整生成秒数，箭头后是本版剪入总秒数。点数字从头看原片、提示词和参考输入，红色下划线标出实际采用来源。「本版未用」包含旧版用过、后来被替换的整条原片。分镜和正片在「预览与正片对照」里。

[EP01 S1 ST1 · 三次扣费](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&view=shots&scene=s1&shot=st1) · [EP02 S7 · 灶间托付](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&view=shots&scene=s7&part=ep02) · [EP03 S34 ST17 · 五条等长原片](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&view=shots&scene=s34&part=ep03&shot=st17) · [EP10 S119 · 分镜预演](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&view=shots&scene=s119&part=ep10) · [未分集 S556 · 锁妖塔](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&view=shots&scene=s556&part=extra)

[S1 木头剑](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&view=shots&scene=s1) · [S2 客栈来客](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&view=shots&scene=s2) · [S3 门槛上的醉汉](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&view=shots&scene=s3) · [S4 余杭桂花酒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&view=shots&scene=s4) · [S5 只喝一口](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&view=shots&scene=s5) · [S6 十里坡之约](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&view=shots&scene=s6)

**第 1 集 · 三更之约**　[098 正片试剪](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_hall098_cut&v=da78a8d6b57f) · [从东廊交钱看起](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_hall098_cut&v=da78a8d6b57f&scene=s2&shot=st12) · [有声分镜](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_hall098_cut&v=da78a8d6b57f&audio=1)

交钱与道谢保留连续中景。首领转身后切逍遥目送、木门合拢，再回到钱袋。进房留在画外，待审。

上一版　[082 正片试剪](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_hall082_cut&v=c7192064a751) · [有声分镜](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_hall082_cut&audio=1&v=943f616909a1) · [两次进门对照](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&view=shots&scene=s2&check=st4-st5_st16-st17) · [整集复盘](http://127.0.0.1:8766/video-review/episodes/xianjian_retake/ep01)。保留 082 试剪。随从和首领进了不同的门，交钱时也有跳切。[084 修复试段](http://127.0.0.1:8766/video-review/scenes/xianjian_retake/ep01/s2#XJ-EP01-S2-10)有跳动和清晰度损失，未替换试剪。[085 补拍原片](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&view=shots&scene=s2&shot=st16&take=HallReturn01)一次拍了 18 秒，实扣 360 积分。递钱连续，末尾近门也被带动，袋口接不上原近景，暂未剪入。

**正片剪辑审看**　[第 1 集《三更之约》5 分 47 秒](http://localhost:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_threshold_cut) · [第 2 集《为婶求药》7 分 08 秒](http://localhost:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep02_crossing) · [第 3 集《仙灵岛》9 分 44 秒](http://localhost:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_landfall)

第二集收在风浪中出海（S31 st1），第三集从靠岸（S31 st2）开始。原场镜号保留，以下故事板沿用各自版本的分集。

**第 3 集 · 登岛与林战 · 轮廓白模**　[完整预览 · 2 分 27 秒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_action108&v=0c9716a298db) · [从林战开始看](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_action108&v=0c9716a298db&scene=s32&shot=st1) · [镜头与参考](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_action108&v=0c9716a298db&view=seedance&scene=s32&shot=st1) · [Blender 工程和距离检查](http://127.0.0.1:8794/grove-action108.zip)

**上一版 · 从雾海到莲池 · 详细白模**　[完整预览 · 2 分 27 秒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_action107&v=8dc4e7dda4fe) · [镜头与参考](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_action107&v=8dc4e7dda4fe&view=seedance) · [从林战开始看](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_action107&v=8dc4e7dda4fe&scene=s32&shot=st1) · [林战 Blender 工程](http://127.0.0.1:8794/grove-action107.zip)

**原机位对照 · 仅林战**　[有声白模 · 60.5 秒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_action106&v=ef6e74340f5d) · [Blender 工程及镜头表](http://127.0.0.1:8794/grove-action105.zip)

第 15 镜大怪跃出树丛时说「不是吧？」，第 20 镜风柱擦过、重新举剑时说「拼了！」。两句均从本剧同一角色的录音剪出，开场及小怪夹击段没有心声。28 镜的动作与上一版一致。

**第 3 集林战 · 上一版两处心声**　[有声白模 · 60.5 秒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_action105&v=138fc4bc4053) · [Blender 工程及镜头表](http://127.0.0.1:8794/grove-action105.zip)

按[实机画面](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_playback)给两只小叶妖统一草绿色。第 1 镜看落叶，第 6 镜回头看另一只。开场「怎么总觉得……有东西盯着我？」暂用字幕。回头时的「拼了！」沿用角色已有录音。保留游戏配乐和音效。

**第 3 集林战 · 上一版攻防提速**　[有声白模 · 60.5 秒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_action104&v=6a2ca799e512) · [Blender 工程及镜头表](http://127.0.0.1:8794/grove-action104.zip)

机位略拉远，扑击前拉开距离。第 5–7 镜沿着格挡的余势转身，第 18–20 镜让开风柱后直接压身躲鞭。全段提速约 15%，沿用五句临时心声，风柱只示意路径。此版供动作审看，未替换正片。

**第 3 集林战 · 上一版树后入场**　[有声白模 · 69.6 秒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_action103&v=3d74671eae91) · [Blender 工程及镜头表](http://127.0.0.1:8794/grove-action103.zip)

从第 14 镜看起。两只小怪都倒下以后，大怪从树后跃进林道，逼近、抽鞭、退向侧面。沿用五句临时心声，风柱为走位示意。此版供动作审看，未替换正片。

**第 3 集林战 · 上一版攻防与机位**　[有声白模 · 69.6 秒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_action102&v=6b2b05869793) · [Blender 工程及镜头表](http://127.0.0.1:8794/grove-action102.zip)

28 镜，保留三只怪物和原来的结尾。重点看举剑落空、侧让回身、风柱经过和最后一扑。五句心声为已有试配，风柱为走位示意。此版供动作审看，未替换正片。

**第 3 集林战 · 上一版远景**　[有声白模远景版 · 69.6 秒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_voiced101&v=ffcfc387b3bd)

从林口遇袭到三只敌人倒下、确认安全再离开，共 24 镜。拉远机位、延长扑击前的距离，保留横剑格挡。五句心声复用已有角色试配，原定长独白尚未取回。风柱用线条示意。此版仅供审看，不替换整集。

**第 3 集林战 · 基础动作试镜**　[八段试镜与三机位](http://127.0.0.1:8794/study.html) · [固定正侧全身](http://127.0.0.1:8794/study.html?view=side) · [实机对照](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_playback) · [两个 Blender 工程](http://127.0.0.1:8794/study.zip)

本轮只审走停、对峙、看错方向受撞、横剑格挡、换目标、侧让、挥空和连续交锋。两小一大、少年没有正式剑法、中全景为主等沿用导演意见。单手入场、先顾赤芽被青芽撞、双手横挡是武指暂拟。大怪在远处，完整胜负和战后离场留在整场。实机开头至 3.92 秒提供伏低、跳扑、护身与普通挥砍的依据。重心与反应的先后参考 [Animation Mentor 身体动作分析](https://www.animationmentor.com/blog/animation-tips-tricks-what-makes-or-breaks-a-good-body-mechanics-shot/)，攻防同框参考 [Every Frame a Painting 动作摄影分析](https://www.youtube.com/watch?v=Z1PCtIaM_GQ)。换脚和卸力为白模试镜另排。

**第 3 集林战 · 三妖夹击 · 上一轮对照**　[主剪辑 67.4 秒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_trio_cut&v=4fc87734331c) · [全身连续版](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_trio_wide&v=b534f035710b) · [Blender 工程和排练记录](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_trio_cut/_internal/4fc87734331c/forest.zip)

本场导演已定。两只小怪先从两侧夹击，大怪在远处先露面，随后参战。少年剑术生疏，吃亏后才认出敌人起手的前兆。必须打败三只并确认安全后再走。只做完整林战，约 60–90 秒，以中全景保留交锋，关键反应切近景。赶路求药是动机，走到出口不能代替本场结局。主剪辑的风口线框只供审看，连续版不含风效。武术实验室早期一人一怪的穿林试验只留作技术对照，未替换整集正片。

**第 3 集林战 · 横剑格挡版 · 待审**　[完整有声预演 2 分 51 秒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_guard&v=6b2303c9d74d) · [从双妖现身开始 1 分 39 秒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_strike&v=176699584fd6) · [四段白模与俯视机位](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_guard&audio=1&view=motion&v=6b2303c9d74d) · [实机格挡与风咒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_playback)

**第 3 集林战 · 早期故事板 · 2 分 38 秒**　[故事板](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_boards&audio=1) · [拟提交的参考图](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_boards&audio=1&view=references) · [实机战斗](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_playback) · [荷池与迷宫](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_03)

**[十集故事板 · EP03、04 更新至 v8](http://127.0.0.1:8779/linger15/episodes.html)**　[赵灵儿 · LY45 人物卡](http://127.0.0.1:8779/linger15/) · [从 EP01 开始](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_arc_v7&audio=1) · [68 位说话人物](http://127.0.0.1:8779/)　十集共 51 分 35 秒，沿用原配音与场镜时间。

**旧版 v6**

**[从 EP01 开始审看](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_arc_v6&audio=1) · [十集目录与校验范围](episodes/ep01/README.md#当前分集审看) · [68 位人物试镜](http://127.0.0.1:8779/)**　故事板 v6 · 51 分 35 秒。[赵灵儿 ZL75 试镜与出镜分镜](http://127.0.0.1:8779/linger8/card/)。十集沿用原有声轨和场镜定位。

**旧版 v5**

**[从 EP01 开始审看](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_arc_v5&audio=1) · [十集目录与校验范围](episodes/ep01/README.md#当前分集审看) · [68 位人物试镜](http://127.0.0.1:8779/)**　故事板 v5 · 51 分 35 秒。赵灵儿定版 ZL60。十集沿用 v4 原声轨与场镜定位。

**旧版 v4**

**[从 EP01 开始审看](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_arc_v4&audio=1) · [十集目录与校验范围](episodes/ep01/README.md#当前分集审看) · [68 位人物试镜](http://127.0.0.1:8779/)**　故事板 v4 · 51 分 35 秒。604 句对白已配音，保留原游戏场次与逐镜定位。

**旧版 v3**

**[从 EP01 开始审看](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_arc_v3&audio=1) · [新 EP07《回家》](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep07_arc_v3&audio=1) · [十集分集表与实机细节](episodes/ep01/README.md#当前分集审看)**　故事板 v3 · 51 分 35 秒。仙灵岛求药、破阵和初遇已合并。十集从余杭客栈走到苏州林家后园，保留逐场和逐镜导航。

**旧版 v2**

**[从 EP01 开始审看](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_arc_v2) · [新版 EP02](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep02_arc_v2) · [十集分集表](episodes/ep01/README.md#当前分集审看)**　v2 共 41 分 28 秒。每页可切换相邻集。EP01 为动态试剪，EP02 后半至 EP06 为有声分镜，EP07–10 为实机剧情剪辑。待导演审看。

第 2 集从买虾连到香兰报急，原第 4–10 集顺延为第 3–9 集。第 10 集收在姥姥托付后，逍遥请灵儿到客栈住。剧版制作资料按前六集分组，场镜号不变。

**旧剪辑对照**

[第一集 · 三更之约 · 720p 导演审看](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_threshold_cut)

[第二集 · 我也会去 · 720p 导演审看](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep02_market_cut)

## Vision（观众体验）

> 第一场想先让人笑这小子拔不出剑，等他拿起白巾时，又舍不得他离开这间客栈。

核心：这只是 G001 的试片假设。婶婶怕他重走父母的路，逍遥把喜欢这个家藏在玩笑里。全剧体验、造型和声音留待用户看过后决定。

## 连续动作的拍摄与剪辑

全剧沿用这条选镜原则。同场、同景别、同一段连续动作，优先用一条 Seedance 原片从起势拍到落定。分镜编号和台词分句只标表演节拍。先定观众需要看清的变化，再决定是否切远景、中景、近景或特写。按自然表演加接戏余量计时，Seedance 2.5 最长 30 秒，不为凑满时长拖戏。超过上限或确需拆拍时，先选能交代新信息的景别和切点，写清两边的动作状态。

送拍前把同一机位的连续节拍合成一段，逐段核对实际输入、保留原片的入出点和同一固定物。选片时检查原片本身有没有意外切镜。同景别保留连续源帧。换景别也要接住视线、手位、道具、人物大小和背景。不要用抽帧、局部变速、缩放抠像人物或裁小再放大来接戏。原尺寸、原速带声连看前后镜头。换条仍有明显跳动、穿帮或清晰度损失，就保留两端可用的原片，提出最小完整动作段的补拍建议。经本批清单授权后才提交。

## 配音选择

后续新录对白、补录和预览配音优先使用即梦 SeedAudio，沿用角色已选定的声音参考。用户认为 v4 中 ElevenLabs 的配音效果不佳。该次补音的临时授权仅限 v4，后续遇到超时或技术故障不自动切换到 ElevenLabs。

## 复杂动作戏的白模审看

开场追逐、酒剑仙教御剑术，以及需要连续走位、避障、交锋或兵器配合的动作戏，先做可修改的白模视频。每版放进「3_影视改编」的预览页，保留上版对照。普通对白、起床和密道开合沿用故事板与道具卡。

1. 先静音看全段。观众能看见威胁从哪里来、人物为什么转向、兵器何时受力，以及动作留下什么后果。看不懂就调整动作或机位，不能靠讲解补因果。
2. 在落脚、发力、让路、接触和收势处逐帧核对。检查站位、视线、握持、遮挡、惯性和空间连续。带声连看一遍，再根据导演反馈修改白模。没有固定轮数。
3. 导演明确认可当版动作后，记录文件版本和确认范围，再准备 Seedance 正式生成。修改轨迹、时长或相机后重新审。旧成片授权不转作新白模认可，白模认可也不替代正式出片确认。
4. 交给模型的动作视频保持干净无声。表演、人物与实拍光线由定妆、实物道具和真实场景参考控制。真人故事板、连播配乐、标注和审看截图留在审片页。
   - 仙灵岛林战的动作参考只定站位、大姿态、刀向、接触节拍和机位。送拍白模去掉飘叶和风咒示意。手脚表演和风柱效果交给 Seedance。小妖起扑时能低身让开，大妖放风时必须正面硬挡。「不是吧？」和「拼了！」均要现场开口。交付前回听实际导出文件。
5. 白模里的双手各用一个球标位置，前臂保持定长。落地和抓握只给接触时机与位置，手腕、手指和表情留给模型。跑步先检查落脚是否打滑、摆臂和腿是否协调、起跳前有没有下沉。步频和摆臂幅度允许自然变化。

### 每次交审前先看剪完的版本

1. 在实际导出的预览和正片上各做一次。先关声从头看，不靠镜头说明猜剧情。逐个跟住同类角色，例如「树根那只」和「路中那只」。每次换位都要看得出从哪来、经过哪里、落在哪里。允许出画和有意藏人，但重现的位置要有时间和可走的路线。
2. 对本剧定帧率、有 `preview.json` 的版本运行 `python ai_videos/xianjian_retake/_internal/check_cuts.py <预览目录>`。在该版 `_internal/cuts/` 逐行看切点前后各两帧，另查生成片段内部的突然变化。脚本只找复看位置。遇到跳位或换轴疑点，从上一动作开始连看到下一动作结束，结合地标、视线、持刀手、道具和身体朝向判断。连贯的反打、浪花和闪光可以保留。
3. 慢放确认先发力再接触，先接触再受力，落地点能接上下一个动作。回到原速听对白、撞击、音乐和余音，检查近景切回全身时人物仍面对同一个目标。核对审看版与待上传文件的差别，尤其是示意特效、旧动作和临时声音。
4. 发现问题先自己修。能无损恢复完整动作就回剪，缺动作或站位矛盾就回到白模或安排补拍，不靠裁掉关键过程掩盖。重导后重看前后镜和全片，在本版内部记录问题、修法、复看证据和仍未解决的部分。旧版检查结论不能直接沿用。需要付费补拍时先交修订预演，遵守当次授权范围。

**酒剑仙教御剑术（S58）**　等导演逐步指导。整次演示限一条连续 30.00 秒长镜头。按 24 fps 制作时为第 1 至 720 帧。一台连续相机，一次连续演示，出剑、行剑、回剑与逍遥的反应都在同一时空内完成。不得用切反打、遮挡拼接、闪白或重复补帧凑时长。旧版 35.75 秒白模已退回，不能裁短冒充新版，也不作为生成参考。

## 第一场 · 水帘追影

[当前开场白模](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/abyss_review_s1&audio=1&view=motion)　[逐段看起跑与手臂](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/block_stride_v4)　[本轮修订说明](episodes/ep01/previews/block_stride_v4/开场动作与实拍.md)

第四版白模已确认，开场两条已重拍。起跑重做了落脚、摆臂和压步蹬地，落地时手臂随身体下落。每只手用一个球标位置。两条半速对照左旧右新。「5_剪辑」可看新版，旧版仍可对照。卧房保留床尾内藏暗扣、齐平木板和一根竖杆。


[同步预览](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/abyss_review_s1&audio=1)在「3_影视改编」内切换故事板、模型参考和开场白模。[动态剪辑](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/s1_threshold_cut)在「5_剪辑」。

本剧后续交审保留同轴双版。故事板只给人看，模型参考按主镜、补镜分别展示实际上传副本。沿用旧条时保留原图版本和来源。缺资料包的镜头明确留空。

## 主题曲与片尾曲

[打开试听页](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=music&songs=1) · 片头、片尾各选一版。选项保存在当前浏览器，导出清单后可交给剪辑核对。以下歌曲均为审听候选，尚未放入正片。

- 《回首是余杭》是 Codex 独立写谱的器乐主题。水月宫 024 和余杭客栈 031 移调后都有“上方主音、下方二度、主音”的起句，前者拖长，后者跳开。接入莲池 077 后，长笛在约 42 秒引入新主题，约 68 秒由乐团再现。使用乐器录音采样演奏。
- 《灯还亮着》两版由 Suno 引用 087 实机原曲作 Cover。把婶婶床边到逍遥离港的焦急，转成客栈等人的夜话。
- 第一轮四首八版使用文字和歌词生成。031、024、077 的实机原曲和乐团改编版均被 Suno 判为已有录音，对应人声没有使用这些音频。页面上的纯乐器对照可跟着新填的词听旋律，唱词提示来自游戏音符时间，不是人声转写。《门没闩》两版的“闩”字发音待修。

## 实机配乐 · 试听与选版

经典场面优先保留游戏原曲，缺少合适原曲的段落再用原创配乐补足。第一集梦中追逐不铺配乐，保留脚步、御剑破风、追兵、落石、水声和撞击。剑卡住后，先听见婶婶的喊声。**李大娘第一次露脸必须从第一拍响起客栈原曲 031**，重剪时跟着画面切点走。等两人说到逍遥爹娘的往事，再淡入《床脚那片木楔》。

[从客栈 031 开始听](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=music&track=031) · [街市 049](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=music&track=049) · [莲池 077](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=music&track=077)

左栏「6_声音与音乐」可按集、场、地点或曲号查找。按实机曲号去重，G001–G219 和同批录制共 38 首。原声取自游戏独立音乐声道，32 首有回环依据。001、002、003、047、061、070 保留连续实录片段，可能有尾部静音，或短于乐谱。001 只见于未编入场次的录制，暂不配场。

建议先点 031 的「对比开头 8 秒」。A 用长笛和单簧管领奏。新版 B 先用拨弦、钟琴和竖琴，再让单簧管与大管接手，后半段转入小号、圆号和定音鼓。结尾保留游戏循环入口。A 依照实机音符和起止拍点配器，乐器可同度或低八度叠奏。B 保留主旋律，按乐句重排伴奏和力度。木管、铜管分人接句，长音由弓弦或长奏管乐支撑。每首竖琴使用一套固定踏板位置，临时变化音交给其他声部。定音鼓每曲最多四个固定音高。曲谱已检查分部音域与换气间隔，尚待独立听审和真人试奏。两版用 [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE) 乐器采样，保留两秒余响，均待试听。音量对齐只作用于网页。

「选用此版」按曲号保存到本剧，所有对应场次共享。剪辑时以网页「下载本场剪辑清单」为准，核对集号、场号、实录批次、换曲和停乐顺序以及文件指纹。时码属于实机，需按剪辑动作对点。第一集第 2 场街景另取 r03，岛上 S32、S33 取 r02。未选、资料失效或集场不符时不自动替换。旧剪辑保持原样。选版仅供制作审听，发行授权另核。

## EP01 · 第一场单独审看

[第一场 · 木头剑 · 断崖追击，02:17](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/s1_summit_cut) · [有声分镜](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/summit_review_s1&audio=1) · [梦境的四处取景](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=dreamland&id=drealm&instance=dream)

在「5_剪辑」下看这版 720p 试剪，尚未锁片。40 个时间轴定位点可逐段回看。约 00:02 踏剑，00:11 老妖追来，00:22 风刃击崖，00:28 穿瀑，00:32 飞剑撞壁，00:38 梦醒。李逍遥用 X48 B，李大娘用 S33 和 L4。此次只重拍第一场。「3_影视改编」下的有声分镜已同步，表演静帧只供审看。

前版对比可看 [X48 重拍精剪](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/s1_x48_cut) 和 [追逐版 v4，02:04](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/s1_chase_v4)。

## EP01 · 三更之约 · 调度版 v3

[整集有声预览 · 05:44](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/abyss_review_s1_s6&audio=1) · [逐镜故事板与生成参考](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=board) · [有声翻页版](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_blocking_v3&audio=1)

S1–S6 共 93 镜、183 幅调度图。先看追剑到梦醒，再看道士借酒和还壶。蓝色是逍遥，金色是婶婶，灰色是道士。客人中紫色是首领，青绿是两位随从。

- **仅供审看**包括播放器中的调度图、每镜插图和镜组板。颜色用于认人，动作和构图用于讨论剪辑。这些图不进入拍摄资料包。
- **生成参考**按主表演和补拍备选分别标号。展开可看每个资料包实际准备的图片。前者连续演完一段戏，后者供剪辑补近景或反应。25 段主表演覆盖全部 93 镜，每镜另备单镜方案。
- 这一版沿用原有对白与音乐，尚未重拍或锁片。[先前调度稿](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_blocking_v2&audio=1)和[原版粗剪](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep01_seedance_720_v1)供回看。

[调度设计](episodes/ep01/_internal/blocking_v3/stage.py) · [机位与拍摄方案](episodes/ep01/_internal/blocking_v3/plan.py) · [冻结用例](http://127.0.0.1:8766/evals/dataset)

## 图片自审

首帧和切镜插图交付前逐图执行[本剧图片自审](_internal/image_review.json)。世界物理审查逐图写证据，待复核的图先补证。出片后还要核对实际接触和受力关键帧。回归案例可查看 [ST2 贴床侧右臂](http://127.0.0.1:8766/evals/dataset/st2) 和 [ST13](http://127.0.0.1:8766/evals/dataset/st13)。盲审只给图片和审查要求。

## 从余杭客栈到仙灵岛

[打开故事板和分集预览](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=board) · [游戏实录与动作拆解](0_research/game_capture/README.md) · [实机交接词](0_research/game_capture/采集提示词.md)

[滩头与林径](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=island&instance=island) · [莲池长桥](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=lotus&instance=lotus) · [荷叶迷宫](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=maze&instance=maze) · [水月宫](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=shuiyue&instance=shuiyue) · [重走仙灵岛 · 实机原声](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_80)

仙灵岛新分镜以这三组主图和实机路线为准。荷叶迷宫在进宫前，六座阵台与水中观音分开。小睡莲贴水，绿色大叶接成步道，赭金厚叶载人穿水。[逍遥踏叶](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=lotus&id=leafride&instance=maze)时先踩实叶心，双膝微屈，衣带和尾波向后。点击「从此处回看实机」核对滑行转向。出阵走过水畔花径，再从水月宫长桥上岸。双像夹道，宫墙青瓦压顶，主供殿一坐二立。清晨水雾、逆光、叶片厚度与受力水痕为电影设计。

[林月如 YR17](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=locals&id=c37) · [赵灵儿 ZL75](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=locals&id=c34) · [姥姥 L57](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=locals&id=c35)。人物卡可对照定妆和实机。灵儿采用 ZL75 原照，正侧背全身图取自同一条七秒试镜。月如以 YR17 的含笑正脸为准，按[实机取证](2_世界观人设/characters/c37_林月如/_internal/pal98_wardrobe/实机取证.md)保留紫色交领短袍、窄金带、白裤和紫色短靴。剧版肩背舒展有力，白色长袖从肩头覆盖到腕口，抬臂时也不露肩臂。灵儿的宝蓝外衣盖过腰胯，姥姥保留额带和凌厉的眼神。

[早期静帧版 · 留档](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/dream_story_v2)依照 3.AVI 的 517 帧重排，17 幅画面共 34.47 秒，梦醒直接切卧房，沿河早市放在第 14 场。第 32、33 场使用曾伯铺的单刃佩刀。在「3_影视改编」的「跨场连看」可以看林中两战与踏叶破阵两段白模。[查看动作和装备时点](episodes/ep01/_internal/motion_v1/镜头与装备.md) · [下载 Blender 工程与参考包](episodes/ep01/_internal/motion_v1/island_motion.zip)

S31 登岛至 S47 晨门送别已换景，共 123 幅。第 4 集看厚叶试重与转弯，第 5 集看桥头双像、方池和丹房，第 6 集看前殿三尊造像与偏殿灯影。每镜取景对应同一组场景卡，镜头参考清单第一项是所用的取景原图。剧情、台词与原声时间线不变。

「4_Prompt编译与出片」按「3_影视改编」的六集分组，从[第一集](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=frames&part=ep01)到[第六集](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=frames&part=ep06)均可查看画面提示词。只有已编译的场次有视频编译入口。各集共用制作目录，镜头编号沿用原编号。

真人造型静帧预演现有 47 场、399 镜。在左栏「影视改编」下逐集看故事板和临时声画。第五集从隔树相问剪到互通姓名，第六集从姥姥拦路到晨门告别。后四集在「游戏素材与调研」的「实机连看与复战」内审看。

[一百文 · 影视关键帧试排](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_59) · [林家堡到将军冢 · 剧情剪辑](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_58) · [月如救人 · 半速](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_50) · [黑水镇 · 两次交锋](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_57)

游戏原件收至 G219。G120–G219 按 20 章剪成取材预览，每章另有[分章剪辑和完整录屏对照表](0_research/game_capture/README.md)。原片、剧情剪辑和试排与剧版 S 场号分开。酒剑仙[定妆 J43](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c6)，十句对白沿用声线 A。旧试镜及第一集已拍镜头保留 J39。李大娘用 L4，苗人头领用 H5。进入剧版对白的角色均有人物卡、三视图和竖屏试镜。新场景的游戏署名人物先存原页，未定妆的角色没有借用其他演员声音。下一场 S48 从仙灵岛归途接起。

## 历史记录 · 客栈四场审看

[第一场 · 木头剑 · 正式剪辑 v6](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/s1_cut_v6) · [第二至四场 · 有声连看](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/s2_s4_review_v1) · [第二场 · 五百文 · 预览](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/s2_review_v1) · [第三场 · 一小口 · 预览](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/s3_review_v1) · [第四场 · 桂花酒 · 预览](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/s4_review_v1)

[四场逐镜故事板](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=board)共 71 镜。第一场 99.25 秒，第 5 镜从逍遥独自扶床开始。第 7 镜换用床边中景和新拍的 L4 同期声。第一场待审，尚未锁片。

第二至四场连看 2 分 24 秒，共 49 镜、51 幅静帧。实机里第二次找醉道士说话，才听见他要讨「一小口」。上楼问过两位住客，一个想睡觉，另一个急着吃饭。逍遥忙着把桂花酒说得天花乱坠，最后这壶酒却进了他自己的衣襟。

- 选左栏「0_游戏素材与调研」，逐页核对实机对白。两名随从原本都署名「苗人喽啰」。送餐前的两句按主动交谈时的位置区分，送餐后的分配是改编判断。
- 「1_资产库」可看蓝巾和青衣随从的竖屏试镜。两句催饭和看房取各自试镜原声，其他新增对白由媒体服务沿用对应声样。大娘沿用 L4，头领沿用 H5。
- 「3_影视改编」中逐场审片或三场连看。审片视频可按镜跳转。第二至四场仅做有声分镜，未提交正式拍摄。新四场试听仍待人工确认。

## 前两场制作记录

### 从游戏到镜头

[李大娘 L4 · 已选原声](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c2) · [三位住客](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c3) · [醉道士](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c6) · [余杭鸟瞰](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=street&id=town&instance=port) · [客栈楼层](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=sets&id=inn&instance=yuhang) · [道具接戏](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=props&id=towel)

首轮覆盖 G001、G002 和两场周边走访。左栏「0_游戏素材与调研」可按关卡查实录。「1_资产库」按正式登记查看[人物与造型](http://127.0.0.1:8766/asset-library?drama=xianjian_retake&category=%E8%A7%92%E8%89%B2)、[道具](http://127.0.0.1:8766/asset-library?drama=xianjian_retake&category=%E9%81%93%E5%85%B7)和[场景背景](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background)。其中木鞋、止血草、皮帽与五百文的外形是剧版补充设计，实机截图只确认物品、金额及拾取位置。点「3_影视改编」下的[故事板与预览](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=board)可连看四场。

前两场有台词的三人和补采时开口的醉道士都有 9:16 Seedance 真人原声试镜。[李逍遥](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c1) 和 [李大娘](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c2) 当前选角分别为 X48 和 S33，三视图按实机校正。[苗人头领](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c3) 在第二场的 3 句已采用 H5。人物试镜保留 Seedance 原声。选卡内「逐句对白」可回到对应镜头。后续每采一场，制片会话核对实机署名、补采截图、分镜和对白时间表。新增有对白的角色自动补一条几秒的 9:16 Seedance 原声试镜，复用已有合格视频。无署名系统提示和只为选角拟的试音句不计入对白。补采说话人写入对应 scout/record.json 的 speaker，入卡后在仓库根目录运行 `python ai_videos/xianjian_retake/2_世界观人设/characters/_internal/check_speakers.py` 核对。

- 逍遥、大娘、头领和醉道士有对话头像。两位随从及街坊的面部含推定，摊位称呼按剧版工作名管理。醉道士的讨酒试镜仅在人物卡展示。李大娘新拍的 L3、L4 均未上传声音参考，可在卡内看表演或只听声音。李大娘选用 L4。第一场第 17 镜在排练版中暂用旧声。头领在试剪里使用已选定的 H5。
- 井台、店门与楼梯由实机定位。鸟瞰按两块游戏地图的相邻关系衔接，方向用于拍摄调度。客房分间、背墙和遮挡处是美术设定。
- 看图优先核对白色发带、掌柜低髻、三客衣帽与道士的胡须。接戏看右肩白巾、床脚暗板、红绳钱袋、门口的坐姿。反馈请带场号、镜号与卡名。

## 看两场试剪《木头剑与五百文》

[从河埠开始](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/yuhang_v3&audio=1) · [只看第二场](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/yuhang_v3&audio=1&scene=s2&shot=st1) · [两场故事板](http://127.0.0.1:8766/storyboard-preview?path=ai_videos/xianjian_retake/episodes/ep01) · [整集听对白](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&audio=1) · [看正侧背与空景](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/yuhang_v3&audio=1&focus=design)

第一关「余杭镇」。早晨，婶婶问逍遥会不会也一去不回。他拿一顿饭当承诺。出了卧房，又有人拿五百文换走他一句保证。等到看清门槛上的那个人，刚才的好心情已经不在了。

第一集客栈戏的接戏要点

- 逍遥迎客、上菜和提酒下楼时，薄薄的米白店巾平搭在右肩，两头自然垂下。换角度时检查肩头、背后和腋下，不能多出绳结、背带或鼓起的布包。
- 从客栈堂内望向院子，酒剑仙坐在门槛右端，背靠右门柱，一条腿向门槛中间伸。讨酒和等酒时可以抬头、伸手，臀部始终贴地。逍遥提壶走回来，得蹲下才能同他平视。切反打时用门柱、门槛和鞋跟确认位置。

- [李逍遥 X48 · 7 秒](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/recast_X48/c1_X48_turntable.mp4)　[正侧背](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/views/c1_李逍遥_views.png)　[人物卡](2_世界观人设/characters/c1_李逍遥/c1_李逍遥.md)
- [李大娘 S33 · 7 秒](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/2_世界观人设/characters/c2_李大娘/c2-1_S33/c2-1_S33_turntable.mp4)　[正侧背](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/2_世界观人设/characters/c2_李大娘/views/c2_李大娘_views.png)　[人物卡](2_世界观人设/characters/c2_李大娘/c2_李大娘.md)

[本集说明](episodes/ep01/README.md) · [读故事](episodes/ep01/木头剑.md) · [第二版离线试片包](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/episodes/ep01/previews/g001_g002_v2/G001-G002-review.zip) · [第二版高清镜头册与三视图](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/episodes/ep01/previews/g001_g002_v2/G001-G002-stills.zip)

两场共 2 分 28.39 秒。44 镜剪入 60 张不同的静帧，声音带动切换。先看第 13、14 镜的原声对答，再判断其他对白像不像同一对婶侄。这一版供选角和剪辑审阅，正片动态镜头还没开拍。

## 实机取材

[第一场卧房 · 74 件](http://127.0.0.1:8766/game-capture?drama=ai_videos/xianjian_retake&scene=G001) · [第二场回廊与柜台 · 101 件](http://127.0.0.1:8766/game-capture?drama=ai_videos/xianjian_retake&scene=G002) · [井巷和码头](http://127.0.0.1:8766/game-capture?drama=ai_videos/xianjian_retake&scene=G002&view=items&category=streets) · [采集与审阅规范](0_research/game_capture/README.md) · [采集交接词](0_research/game_capture/采集提示词.md)

应本轮要求多取一场，G001 和 G002 分开待审。主线停在柜台收到差事、没有与醉汉交谈的位置。客房、厨房、街巷、市集与水岸另用副本走访。续拍从 G002 主线的 2 号存档副本开始。先处理本轮反馈，后续场次按用户指示逐场推进。

## 前一版与范围

[旧版卧房试剪](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/g001_v1&audio=1&screen=1) · [首次试拍复盘](0_research/game_capture/试拍复盘.md) · [出片检查清单](production_checklist.md)

本次沿用仙剑项目的需求记录，使用独立重拍目录。旧剧保持归档。原作资料只在本机供研究，选入制作与对外使用另行判断。
