---
status: complete
stage: 3
level: environment
role: validator
work_unit_id: shuiyue.clearwell
worker_id: clearwell03
verdict: FAIL
blockers:
  - "第3项｜池北铜镜的背面距最近石棱 20.0 mm，四个组成件均未连接墙体或挂件。"
  - "第3项｜浮叶至浮叶.004 全部离开水面，未与花茎或水阶相接。"
---

# 清泉室 · 首访 · 宫内尚安｜第 3 阶段增量复审

从入口能认出方池、北侧水阶和铜镜。两种替身可以绕到池后，反打能交代两座门洞。第 3 项未通过，北墙铜镜缺少挂接，水中五片浮叶没有着力点。它们是摆位与连接问题。第 4–8 项各自的测量条件成立。

**环境分项验收 v2 · clearwell03 · 独立 Codex**　`01a2c3b1-4cb2-7890-81ad-5258c9499f49`  
空间 `shuiyue.clearwell`　实例 `shuiyue`　版本 `north05`　[实例主页](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=shuiyue&instance=shuiyue)　[清泉室主页](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=shuiyue.clearwell&instance=shuiyue)  
`acceptance_v2.json` SHA256 `78ab52e3d3a3e4147189a9a6e3d5a6dea166761f270a3adb45ed66307f4f8f7d`  
`evidence.txt` SHA256 `2dde06b4a0b793a1727c986832bbcd0c5890ab8b66ec743c54101aaf786e3aa1`  
`seen.json` SHA256 `00998a22e4f077c5b288d85fd15000eac5ed37fbc0fff1ed31a768015463a68d`

## 逐项证据与复测

只复测 3–8。1、2 的“待审”用于填满八项结构，不触碰主线保存的判定。本表所有行均由本页署名人独立记录，未调阅历史审查。列中的测量文件相对本目录，源图路径按 `input_checks.json` 和文末索引定位。依赖版本与完整摘要适用于下表每项。

|项与权重|本轮结论|实证和条件|问题及限制|复测方法|依赖|
|---|---|---|---|---|---|
|1 原著还原度 20%|待审|两条实机探索及开包前基线用于第 3–8 项的独立取证，见 baseline.md。|未重开，无本轮判定。|不复测，原判由主线保留。|委托范围。|
|2 空间结构与尺度 20%|待审|为第 6 项量测的门洞和人体净空只支持静态可用性，见 baseline.md。|未重开，无本轮判定。|不复测，原判由主线保留。|委托范围。|
|3 家具和道具 10%|未通过|route1/00000.png、00009.png、00062.png 与 route2/00039.png。查 clearwell_front、side、plan 和 poolside_side、course_pool_step。mesh_checks.json 的 props、contacts、surfaces，section_tests.json 的 mirror 与 support_checks.json 的 geometry。单池、四块踏面、三朵开花、两处红芽、五叶、北墙一镜可定位。|北镜背最近离石棱 20.0 mm，轴心离墙 96.5 mm，四件只互连。五片浮叶最低采样点均比当地水面高 3.344–7.270 mm，无茎或阶支撑。|保持镜心与朝向，补挂接或调整背件。按当地波面使叶片接水或补合理叶柄。复测 709 条背向射线、侧剖和连接网格，再查五片叶的水面落差、接触及池面低角度。|北镜、水光、花叶、池岸和水阶的实体与变换，清单中 clearwell 和 poolside 两套定装。|
|4 材质与光影 15%|通过|route1/00000.png、00013.png、00072.png。两套五向定装逐对检查，重点 clearwell_front、side 和 poolside_front、reverse。mesh_checks.json 的 materials、lighting，view_metrics.json、tone_crosscheck.json。正向池沿顶面和水面 Y′ 中位值为 124.4 和 65.4，侧向墙 52.4、地 86.2。|无阻塞。正面上墙偏亮、池前立面偏暗，水面亮纹较定装弱，低视角仍有波光与花影。|复用原相机、AgX 和区域框，核对池沿顶面与立面、侧窗与水阶，查看水纹、铜镜高光和暗部辨识。|水室墙、池水、白麻石、铜镜节点，场景灯和两套定装各五向。|
|5 电影美术质量 15%|通过|route2/00027.png、00039.png、00070.png。clearwell 与 poolside 正反侧广俯共十对，另看 course_pool、course_pool_step 和 +clearwell_wide。view_metrics.json、section_tests.json 的 leafProjection。门洞、池岸、阶与镜形成进深，反向能区分灰廊和红地。|无独立阻塞。近处叶下暗边与第 3 项相关，实际离水距离按网格实测，阴影本身不另扣。可收敛上墙亮带。|按广角、门内、贴水及回看四组核对焦点和层次，特别查 poolside_side、reverse、course_pool_step 的叶水交界。|两套同向照片、工程对照、通道和池阶细节及宽景替身，检查受摆位改变影响的画面。|
|6 基础拍摄可用性 10%|通过|route1/00015.png、00051.png、route2/00030.png、00058.png。mesh_checks.json 的 apertures、routes、actors、cameras，section_tests.json 的 actualContacts、walk，tread_checks.json、approach_checks.json。+clearwell_wide 及反向、池侧近景。1.62 m 和 1.74 m 替身各测七段、四处静态转身。|无阻塞。宽景橙色替身右足被池沿遮挡，双头部可读。低阶面北试位须避开高一级立面，实测 y=31.675 可站。游戏未走穿至下室，工程实测另列。|重走东廊、双门、东西绕池和后侧，复核两身高在台面、岸边、门内每 15° 转身及头足射线。|两名原工程替身、门与地面、踏面、池缘、镜位、clearwell 和 poolside 相机与两个细节机位。|
|7 环境资产完整性 5%|通过|registry_checks.json 的 schemas、ancestry、portals、checks、assetFiles，input_checks.json、scene_inventory.json。登记 17 份文件核验通过，六个锚点复位，两套各五向及三张补充图可追溯。|无素材缺项。两张机位卡处于待外观与空间验收状态，本次不代签。|按本实例核对双 schema、空间和门证、主图及五向来源、工程布局、勘景数据、四档 LOD 与锚点摘要。|正式登记与空间投影、调查表、评估、技术、门证、LOD 索引、clearwell 和 poolside 两卡。|
|8 页面及工程可用性 5%|通过|page_test1.json、sidebar_check.json、scene_inventory.json、mesh_checks.json 的 dependencies。8766 左树实访及刷新，30 次放大，24 个不同图像响应、两个下载均验 SHA。Blender 5.2.3 LTS 后台三线程实开，32 张文件贴图已内嵌。|无阻塞。首次短时等待未完成，放宽等待后可稳定进入并复测。|新浏览器逐层进入首访实例，复查房间与两卡刷新、放大和关闭，下载工程与布局比对 SHA，后台重开查外链。|首访实例首页、房间及两卡 URL、下载文件、当前 Blender 工程和打包资源。|

## 版本和实机基准

- [送审清单](../../kits/v2/shuiyue_clearwell_north05.json)　`394c2b5e2a28d9bc3a12770039e41df0776386108a3ded1976d974d885dd4e3e`。共 30 个不同依赖，均核对文件字节。
- 工程 `ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/north05/shuiyue.blend`　`063a2552b9e315f0eda06ad3b6107cdce190f41d6d64ba560dddfdb8b66f019d`。
- 布局 `ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/north05/shuiyue_map.json`　`0b17bb85ab8575ee42b754767b67cc07fadf2e1c58c36f9e09e1272a6b39404a`。
- 存档 `ch22/before283.rpg`　`349f35e140e3b08b4061aeb19fda348805d8d62bab1313c406446326fabb09ef`。两次从此存档独立启动 PAL98，地图 21。第二条按键路线在看过本表首轮原帧后确定。游戏临时副本重定向至本审查目录，原始试走文件未改。
- [观察记录](observations.md)及[开包前基准](baseline.md)锁定于 2026-12-30T05:33:15.248881+08:00。基准 SHA256 `66531c09df00402af4088d724acc15ff29a7ca55bc78d9c84daccf316b208918`。两种状态都锁定后才查送审材料。

从 (119,24) 出发，先试北壁与凹口，沿一侧走到前墙，再经 v30 绕到另一侧。看过原帧后，第二次反向经 u126、v31 找出口并折返。两趟分别记录 80、81 帧，去重位置各 46、41，合计去重 77 个，均可在清单调查表中定位。u116、117 抵达 v32 后受限。本表没有在游戏中穿到下一房，连续通路证据来自本版工程。墙后可见的器皿不算池室道具。参见 `observations.md`、`route1/00009.png`、`route1/00062.png`、`route2/00030.png` 及 `route2/00039.png`。

## 道具位置、接触与处理建议

采用工程米制坐标，门洞中心为本地原点，+X 东、+Y 北、+Z 上，内景换算 0.56 m/格，地面以 Z=0 作保守净高基准。空间登记使用父级相对坐标，不能直接与工程世界坐标相减。
Z=0.16 m 处池身外缘 X=2.496–6.072，Y=28.53418–31.61318，3.576 × 3.079 m。岸顶 Z≈0.2995，池底顶面 0.0335，水面 0.12178–0.13425 m。由北向水中四块踏面各宽约 1.502、深约 0.339 m，踏面标高 0.109、0.215、0.215、0.132 m。中间两块等高，合成约 0.677 m 深的平台。临水末块 1136 点中 34 点被波峰覆盖，最大 1.228 mm，按湿阶处理。

**铜镜**　池北 · 铜镜，背心 (4.284,32.251,1.491)，朝 −Y。朝 +Y 采样 709 条，命中石棱.212 共 182 条、池后石壁 498 条、回边.1904 共 29 条。最近 20.0 mm，轴心 96.5 mm。Z=1.49、Y=32.259 及 32.265 由 X=7.03 至 3.884 的横线穿过镜背间隙。 外径 0.672 m。暗铜面、铜扣边、窄边线、铜镜弧面彼此有连接，但周边无墙面接触、挂钩或背板。可从剖面通视背后。正对镜子的照片不能证明背部安装。保留朝向，优先从背板接到可承托的墙面或石棱，再核对通路和多角度阴影。

**花叶**　池内三朵开花、两处红芽、五片浮叶。按浮叶、.001、.002、.003、.004 的顺序，对每片 3008 个网格顶点向下投至同 XY 的水光网格，最小垂距分别为 4.300、3.965、3.344、6.189、7.270 mm。五片与水、茎、阶的三角面相交计数均为零，未见连接到池底的叶柄。采样最小值不代表连续曲面的全局最短距离。 处理时别把卷起的整片叶压成平面，可在叶心接入水中叶柄，或局部顺波调整接水面。复查水光、茎和水阶，与叶片关联的脉络和水珠一起检查。

正面看水阶凹口和一面镜同轴，背侧无借药临设。原帧红点只作花色的相对依据，未把品种或具体开花程度当成强制要求。

## 定装、工程对照和近景

逐张查看正向、反向、侧向、广角总览、俯视原图及工程对照。工程图为随包 1152 × 648 实渲，原图尺寸见 `view_metrics.json`。同方向构图存在裁切和镜高差别，分区按同类表面取样，无逐像素配准。俯视剖切外黑底不参与曝光判断。

- `clearwell_front / wide` 由前沿至水阶再到镜面，工程图近沿裁得更紧。`side` 见分段高窗、整铺石面和池后空间。`reverse` 交代灰廊与红地两处去路，`plan` 核对池岸、站面和绕行带。
- `poolside_front / side / reverse / wide / plan` 复核贴水视角、花茎、叶脉、石阶湿边和回看方向。`course_pool` 先见廊口暗框与远池，`course_pool_step` 能分清两块等高石面及湿阶。工程侧窗分段、墙框较宽，与定装的细格墙和高窗带有别。
- `poolside_side` 前景叶片下缘有暗边。首片叶可见的 46 组顶点与同列水点投影，纵差中位 14.376 px，最大 22.464 px。例为 (767.22,528.65) 到 (766.68,551.12)。这是空间点的屏幕投影差，含卷边高度，不能直接当成黑缝宽度。另查了 `poolside_reverse` 与 `course_pool_step`。

**材质与光向**　Cycles、AgX Medium High Contrast，曝光 −0.071。检查墙面实贴图及粗糙度、石材多尺度噪声与法线、约 1.355 × 1.227 m 的地板块。池沿两段凹凸距离约 3.97 和 1.24 mm。水材 IOR 1.333、粗糙度 0.106、透射权重 0.84。打磨铜镜金属度 0.962，粗糙度经映射。局部取样含 8 盏区域灯和透林阳光，后者方向 (−0.552,0.592,−0.587)，东西两侧借光相向下照。池畔斜光 184.56，水面天光约 74.37。镜面会随观察方向改变高光和明暗。

**明暗关系**　原始 8 位 RGB 按 0.2126、0.7152、0.0722 加权求 Y′ 中位值。以下为定装 → 工程，分区框见 `view_metrics.json` 和 `tone_crosscheck.json`。

|角度与区域|定装 Y′|工程 Y′|
|---|---:|---:|
|正面上墙|50.2|129.8|
|正面池内|76.8|65.4|
|近沿顶面|159.9|124.4|
|近沿立面|97.3|25.9|
|侧向远墙|60.4|52.4|
|侧向地面|93.5|86.2|

近沿立面暗，亮度最高的墙区上移。沿顶仍比水亮，侧向浅暖地面与冷墙分开，波纹、镜面和淡莲能分读。建议减弱局部上墙亮斑、补池面跳光和湿沿细纹。定装中的水面亮纹更明显，前景水区 Y′ 标准差从 23.7 变为 2.9。这是可复核的差异，不设像素一致或亮度阈值。连接缺陷归第 3 项，近景构图与细节未另见独立阻塞。

## 真人尺度和机位

原工程隐藏替身集合 clearwell · 跨水阶、池侧转身。按原变换取两套各 22 个身体网格，蓝色 1.62 m，左右足分别在水阶.002 和 .001，橙色 1.74 m，双足在整铺砂岩.242。原位与周围非地面实体无穿插。
西、东、南、北侧近地四处实测通宽约 2.0345、3.5465、2.03268、0.68532 m。北侧数据取两段窄处，不能代表肩部余量。

|剖面中心 (X,Y)|净宽 m|净高 m|
|---|---:|---:|
|东廊外口 [5.6,21.28]|2.390，脚部 2.369|测点 3.2265，按 Z=0 为 3.220|
|东廊内 [5.6,24]|2.579，脚部 2.481|测点 4.5759，按 Z=0 为 4.572|
|清泉室入口 [5.6,26.32]|2.354，脚部 2.354|测点 3.0385，按 Z=0 为 3.032|
|通榻室侧门 [1.68,26.32]|1.363，脚部 1.363|测点 2.7805，按 Z=0 为 2.774|

横断高度为 0.12、0.85、1.46、1.90 m。`mesh_checks.json` 的 routes 共 825 个落地采样，无失支撑，踏面相邻最大高差 0.109 m。入口 X=5.60，入室后在 Y=27.48 横移，从 X=1.68 或 6.65 绕至池后。`section_tests.json` 的 walk 对两种体形各测七段非地面障碍，另在平台、池东、主门内和侧门内各转一周，每 15° 测一次，合计 192 个静态姿态，无实体穿插，足底采样最大高差 3.5 mm。

补测时将同属地面组的高一级水阶单列为障碍物。section_tests.json 的周围实体结果不覆盖上下阶相碰。面北 X=4.65、Z=0.109，Y=31.650 时两名替身的低足点均有支撑，但右足碰水阶.001，不采用。改到 Y=31.675，蓝、橙各 66 个低点落在水阶，足端 Y 方向离高阶边界约 18.3、5.3 mm。此处为试位更正，未改工程。 详见 `tread_checks.json` 中的 poses。初测记录予以保留，以此补测为准。

池后 Y=31.86。西、东分别在 X=3.22、5.35 接近。粗测把抬步与斜移合并时，包围盒覆盖入水口边角，不能据此判为可直接斜穿。`approach_checks.json` 从静态净空分段核查。先在净空测试中预留向上 0.109 m 空间，横向至 X=3.85 或 4.72，再向南至 Y=31.675，经 X=4.284 接入高平台。沿两侧各七个分段，两种身高分体包围盒均未命中侧障或更高立面。仅检查落点支撑和抬步体积，段间没有模拟行走。

原机位无临时药架或接戏瓶。北镜下台面可进入，两侧可绕。圆镜未列为可摘物，未假设取药或采莲需求。

没有指定可取药瓶。铜镜是墙饰，镜下水阶可近身站转。池水和花不作为通行面或取物目标。清泉室内没有要求坐卧的床椅，榻室仅核对侧门。没有可动机关、跨层梯及跨层落点。未核验其他房间的使用功能。 不评价连续动作、表演、正式拍摄或剪辑。

**机位与遮挡**　方池正、反、侧、广按序 18.93、17.62、24.1、15.754 mm，俯视正交跨度 11.37 m。反向主门与侧门中心都在画内且视线畅通。池面正、反、侧、广为 23.8、24.3、26.7、26.9 mm，俯看跨度 5.82 m。廊口和阶前分别为 26、27 mm。广角替身图中两人头部都可见，橙色右足视线先碰石沿线.002，故不靠画面推断落脚。 相机位置、光轴和裁剪范围见 `evidence.txt`，投影及首碰记录见 `mesh_checks.json` 的 cameras。

## 登记、交接和管理页

校验正式 `drama-assets.schema.json`、`environment-spaces.schema.json` 同当前导出及模型约束。核对本室节点、门证和 `05 · 清泉室与东甬道`，主殿东北侧经东廊入室，侧门通榻室。门证版本 `north05_dress06_dress07`，实际摘要 `42eb86747e80870222afaf21862793e71da64951e2ed17955829479a3aa1fe27`。`registry_checks.json` 中 29/29 项成立，17/17 份登记文件核对引用与字节，无空间必填缺口。工程含 6 个本卡布局锚点，位置误差不超过 0.0000002 m。LOD0–3 四档均验索引和文件，实际打开 LOD0，其余未作外观验收。

方池正、侧、广、俯取 hd02，低机位四向取 hd01，两卡反向取 hd08。按各角度的登记版本和字节核对，未把有意采用的版本差异判成串版。 本室 2 张卡均为 pending，缺口为当前外观与空间验收。等待独立验收和外部签核不作素材缺失，未改登记。可变登记读时摘要和仅本室的取证结果在 `registry_checks.json`。

从新浏览器进入[场景背景](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background)。实测左栏为 AI Videos → 仙剑奇侠传 → 1_资产库 → 场景背景 → 仙剑世界 → 仙灵岛 → 水月宫 → 首访 · 宫内尚安 · 实例 → 内殿 → 内殿地面层 → 清泉室 → 方池 / 池面低机位。

Playwright 无头 Chrome 159.0.8154.113。入口访问以及实例、房间和末张机位卡刷新均返回 HTTP 200。初次短等待未完成，重新进入后完成全链路。完整测试的首屏等待记录为 74.937 秒。逐图打开大窗并关闭，累计 30 次，含重复入口。五向原图、工程对照、补充图和实机图合计 24 个不同响应，逐份比对字节。实例层两项下载均匹配本清单，其他实测层级及机位无该下载入口。

|实测机位主页|定装数 / 对照数|放大次数|机位登记指纹|
|---|---|---:|---|
|[清泉室 · 方池](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=clearwell&instance=shuiyue)|5 / 5|15|`6b51268ea63c546b71adedcfaaadc881103763f44698589ab455df99273bce65`|
|[清泉室 · 池面低机位](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=poolside&instance=shuiyue)|5 / 5|15|`768c71c940f1da24afd9c45d5dcde22e20fdf0020c2ecc02069bdae89b515c92`|

下载 `shuiyue.json`，36,503 字节，SHA256 `0b17bb85ab8575ee42b754767b67cc07fadf2e1c58c36f9e09e1272a6b39404a`。

下载 `shuiyue.blend`，225,709,642 字节，SHA256 `063a2552b9e315f0eda06ad3b6107cdce190f41d6d64ba560dddfdb8b66f019d`。

实开原工程 `shuiyue`，Blender 5.2.3 LTS，FIXED 3。三十二张文件纹理均内嵌，无缺图、外链库或未打包路径。浏览器临时下载件以字节核对。以下命令从仓库根只读查看工程的打开结果。

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe' -b --factory-startup --disable-autoexec --offline-mode -t 3 (Resolve-Path -LiteralPath 'ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/north05/shuiyue.blend').Path --python-expr "import bpy; print(bpy.context.scene.name, bpy.context.scene.render.threads)"
```

## 证据索引和进度

受审图像与工程均列在 [实际查阅路径](seen.json)，单件字节与 SHA256 见 [证据清单](evidence.txt)。五向按正、反、侧、广、俯对应 `front / reverse / side / wide / plan`。文件以仓库为根。

- `clearwell` 定装目录 `ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/photos/hd02/clearwell`、`ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/photos/hd08/clearwell`。工程对照如 `ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/north05/renders_shuiyue_1152/clearwell_front.jpg`。
- `poolside` 定装目录 `ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/photos/hd01/poolside`、`ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/photos/hd08/poolside`。工程对照如 `ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/north05/renders_shuiyue_1152/poolside_front.jpg`。
- 细节 `ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/north05/renders_shuiyue_1152/course_pool.jpg`。
- 细节 `ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/north05/renders_shuiyue_1152/course_pool_step.jpg`。
- 替身 `ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/north05/practice_shuiyue_1152/clearwell_wide.jpg`。

本表第 3 阶段，实机 2/2，建模实开 1/1，定装 10/10，工程对照 10/10，其中广角和俯视各 2/2 对，补充细节 2/2、替身图 1/1，合计 23/23。schema 校验 2/2，管理路径与下载 1/1。独立增量复测覆盖 6/6，通过 5/6，重开权重通过 50/60。未合并未重开项，不能据此给出全表权重或全组比例。

本表整表通过 0/1，独立整体终审通过 0/1，正式发布 0/1，均指本次范围，未发起后两者。无送审清单缺件。原工程未修订，既往修复不在本次取证范围。请先修第 3 项，按变更范围复查受影响的画面、机位、锚点及依赖，保留未受影响项。
