---
status: complete
stage: 3
level: environment
role: validator
work_unit_id: shuiyue.clearwell
worker_id: clearwell02
verdict: FAIL
confidence: high
blockers:
  - "第 4 项，反射与铺地在定装和同机位对照中不一致"
  - "第 5 项，低机位莲组与门后景物在换向后不连续"
---

# 清泉室｜首访 · 宫内尚安｜环境分项验收 v2 首审

**本实例通过 6/8 项，加权进度 70%。** 第 4、5 项未通过。独立整体终审 0/1，发布 0/1。此表只覆盖 shuiyue，不代表水月宫其他区域。

审查人 Codex 01a2c12b-4db2-7f51-9519-abdf9fe7e753，独立工作单 clearwell02。原著与工程核验均由本人执行。
分项文件 acceptance_v2.json 的 SHA-256 为 `c686eda4b894ebe99a2bda58368a2560bfed12371c649ff33b91ab661459fb12`。

## 基准与交接

观众应从方池和墙上地标辨认房间，换向后仍明白两处出口。工程满足这段空间识别，写实图还不能稳定接续。剧 README 的客栈情绪仅属 G001 假设，本室不以客栈陈设为依据。

游戏 PAL98 第 22 章 before283，地图 21。两次独立启动各返回 27、83 帧，分别覆盖 6、56 处。route1 由临水平台试探水体阻挡，仅 6 个落点。route2 从墙边绕室一周，经 U115 门口进入红地侧室到 V36 后转回，核到 56 个落点。先锁定 baseline.md 和 observations.md，再开清单。

清单文件 `C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\2_世界观人设\_internal\island_pal98\kits\v2\shuiyue_clearwell.json`。正文中短文件名在本目录或该清单中定位。全路径和摘要见 evidence.txt、schema.json。
[首访 · 宫内尚安 工程](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=shuiyue&instance=shuiyue) · [清泉室](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=shuiyue.clearwell&instance=shuiyue) · [clearwell](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=clearwell&instance=shuiyue)。[poolside](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=poolside&instance=shuiyue)

工程 shuiyue/north02 的 SHA-256 为 `c6a6d857e2e3285cb75f3cd0a43101b7d9e7430fdbb1b970566b36a0334ffd05`，布局为 `a79c1995f803c7c14926f8286216fa3d3a7bc0e2d4c485e635f09e2f496a5866`。照片版本按当前登记逐个选择，clearwell 反向 hd01、其余 hd02，poolside 反向 hd02、其余 hd01。

## 分项结论

| 项目 | 结果 | 判据与实证 | 依赖 | 问题 | 复测条件与方法 |
|---|---|---|---|---|---|
| 原著还原度 20% | 通过 | route1/00000、00021，route2/00012、00031、00040、00073 等实机 PNG 及 observations.md，孔口和池位据 clearwell、poolside 的正反与俯图并查工程。可达侧室和外廊，池心禁直穿。实机池后背墙有圆物，工程设一面磨铜镜。镜材、池深、高窗与米制换算按推断处理。 | shuiyue/north02 工程 c6a6d857e2e3285c、布局 a79c1995f803c7c1，详见 qa.json 与 schema.json。地图 21，22 章 before283 349f35e140e3b08b，盲基线 cd107824eda32014 | 无 | 路线或地标更动时从同档分别进两门、绕池、上台后转回，核实机与工程相对方向。 |
| 空间结构与尺度 20% | 通过 | cast.json 的 gates、qa.json 的 walks、passage.json 的 traverse 与俯图。东廊 2.390 × 3.2265，侧室门 1.363 × 2.7805 米。四段 267 个站点，北沿另在 Y=31.86 取 122 个点。 | shuiyue/north02 工程 c6a6d857e2e3285c、布局 a79c1995f803c7c1，详见 qa.json 与 schema.json。实走网格 5a1c129386a91521，工程对照 db07a5a9bf700ef2 | 无 | 改门、地面、池沿或墙体时核对两立挺内侧、实测地面至梁底，复测四段与池北窄道。 |
| 家具和道具 10% | 通过 | blender.json 的 anchors、objectsLocal，qa.json 的 anchors、cast，正反与俯视对照。北墙一镜 (4.284,32.251,1.491)，朝向池面。墙前踏面不放架。六枝花茎、左右莲组和低沿可核，实机隔壁瓶架与榻室家具均在室外。 | shuiyue/north02 工程 c6a6d857e2e3285c、布局 a79c1995f803c7c1，详见 qa.json 与 schema.json。course_pool、course_pool_step 和实机 00000 | 无。此项核实体数量、方位和可达性，写实定装外形与图组连续性见第 4、5 项。 | 若动实体，重数并量取镜、池、踏面、花茎及当前状态可用道具，核净空及邻室界线。 |
| 材质与光影 15% | 未通过 | clearwell、poolside 五向原件与同名工程对照，blender.json 的 materials 和 lights。水材质 IOR 1.333、透射 0.84，铜叶金属度 0.66、粗糙度 0.395。有材质节点与灯，仍须按实际画面核表面。 | shuiyue/north02 工程 c6a6d857e2e3285c、布局 a79c1995f803c7c1，clearwell 反向 hd01、其余 hd02，poolside 反向 hd02、其余 hd01。各文件完整 SHA-256 见本目录 schema.json 的 inventory 和 photos。用 36 毫米传感器的登记相机，光源与着色参数见 blender.json | clearwell_front、side 中磨面铜镜反出亮窗，工程同角度成暗褐片，poolside_wide 中只见颗粒金光。poolside_side 原图池沿湿痕、石缝和叶脉没有在同机位对照中读出。两侧高窗照出的湿灰细砖与石沿，在工程为大块浅砂面，正向看不到对应的投光与石缝比例，影响同一处定装的明暗关系。 | 明确以实机浅砂地和所选定装的哪种分缝、镜材、表面为准，统一材质与定装。相同曝光、相同机位比正、侧、反打和近景，核镜面反射、石材纹理尺度及高窗明暗。 |
| 电影美术质量 15% | 未通过 | clearwell、poolside 的正反、侧、广角和俯图逐对检查，附 course_pool, course_pool_step, +clearwell_wide。原图单幅水光、深浅层次可读，问题在变化机位后的陈设与近景。 | shuiyue/north02 工程 c6a6d857e2e3285c、布局 a79c1995f803c7c1，clearwell 反向 hd01、其余 hd02，poolside 反向 hd02、其余 hd01。各文件完整 SHA-256 见本目录 schema.json 的 inventory 和 photos。以五向成组和细节图为准，原图、对照逐文件见 evidence.txt | poolside_front 与 reverse 的三朵莲与叶群前后关系几乎原样保留，反向观察时应成对换侧。工程低机位正向裁去铜镜，反打可见红莲，原图两张均为三朵浅莲。poolside_side 的工程花瓣与叶缘呈明显折角。方池反打原图窄门内是浅席、宽门远端有台阶，俯图及实机、工程对应窄门落地处是红毯，工程宽门为平廊。多视图无法作为同一布景连续使用。 | 固定门后地面、深处走廊、莲花色位、台阶轮廓和镜框，沿俯图换向核验。按两端机位验同一簇莲的远近关系及近景边缘。 |
| 基础拍摄可用性 10% | 通过 | cast.json、qa.json、north.json、passage.json，及 +clearwell_wide。1.62 与 1.74 米替身脚底均落地。clearwell_wide 可见两人，眉心归一化横坐标 0.463、0.800，无遮挡。蓝替身遮住部分圆镜，poolside 低位拍莲和水阶，反打不保证双人全身。 | shuiyue/north02 工程 c6a6d857e2e3285c、布局 a79c1995f803c7c1，详见 qa.json 与 schema.json。真人尺度静态检查，技术资料 a337c1873d2dd46b，手部动作和连续表演不计 | 无阻断。限单人通过池北，禁止把窄道当作双人转身区。 | 几何或相机变化后重跑门、通道、踏面、替身视线、转身与虚拟反打，适用时复查接戏物件触及。 |
| 环境资产完整性 5% | 通过 | schema.json、qa.json、seen.json。登记、空间强模型及父子引用有效。10/10 张原图逐份校验 Codex 请求与原件，30 份清单材料均匹配。LOD0–3 摘要一致，机位、状态与现场实测分列。 | shuiyue/north02 工程 c6a6d857e2e3285c、布局 a79c1995f803c7c1，clearwell 反向 hd01、其余 hd02，poolside 反向 hd02、其余 hd01。各文件完整 SHA-256 见本目录 schema.json 的 inventory 和 photos。清单 865e9160ab276a07，LOD 校验 4e9d23cb0e1c403f | 无。当前签核另列。首访的旧勘景条目摘要 94441142… 不对应现工程，页面没有挂出。 | 更换任一指针、图像、工程或共同依赖后跑 navigation_registry、verify_file，核版本、主图、状态、坐标与四级摘要。 |
| 页面及工程可用性 5% | 通过 | web.json、links.json、zoom.json、pool_zoom.json、local_media.json。8766 逐层进入，10/10 张大窗与源地址一致。实例下载 206075303 字节及布局 36569 字节，两份 SHA 与实测一致。Blender 5.2.3 LTS 只读打开，无丢失外链。 | shuiyue/north02 工程 c6a6d857e2e3285c、布局 a79c1995f803c7c1，clearwell 反向 hd01、其余 hd02，poolside 反向 hd02、其余 hd01。各文件完整 SHA-256 见本目录 schema.json 的 inventory 和 photos。127.0.0.1:8766，Chrome 无头 1440 × 900，Blender -b -t 3 | 无。页面测试图按钮受复核状态控制，未将该按钮记作已测。 | 复核挂接后在正式机位卡实点模型与替身图大窗。工程变化时再下载核摘要，重查链接库、贴图、机位归属。 |

## 实测边界

Blender 5.2.3 LTS 后台三线程只读打开。当前实例 shuiyue，场景 22378 个对象，单位米。空间登记局部原点 (5,6.1,-1.45) 相对父层，实测使用工程世界坐标，+X 东、+Y 北、+Z 上，室内地面 Z≈0。东廊中心 (5.6,21.28)，侧室门 (1.68,26.32)。门心实测标高 −0.0065。池外框 X=2.496–6.072、Y=28.534–31.613，水阶宽 1.502 米。两级高差约 0.109、0.106 米。

按局部实网格复测。主体四段按不大于 0.083 米的间隔检查地面与分层水平净空，另在池北 Y=31.860 沿 X 从 1.680 到 6.641，按半径 0.237 米、10 层和 32 个方向抽 122 点。部分更靠池的路径会撞矮沿。两替身站点、门和池侧另查半径 0.32 米转身。数据以 qa.json、cast.json、north.json 和 passage.json 为准。原始 blender.json 的 gates 排序误取过梁，cast 漏掉隐藏集合，已在独立重开工程后按立柱与梁的明确名称、无父级替身的实际局部变换复测。

水蓝替身从 Z=0.215 至 1.835，赭黄替身从 Z=0 至 1.740，脚掌有支承。蓝替身正后是圆镜，若要完整露出圆镜，可让人站偏或先拍空景。池边与水阶不是座具，室内属于固定布景，无指定手持取物。站定点至水面有低沿，不把水面当成过道。本室无床椅、跨层楼梯或活动门扇。侧室坐卧与复杂动作不计。本次只认静态采样。

clearwell 的正向、反打、侧向、广角分别为 19.392、18.100、24.100、17.041 毫米，传感器宽 36 毫米，俯视为正交，池面补充近景 32.661、反打 29.373、侧机 36.561 毫米。反打时赭黄替身眉心投到画外左侧，归一化 X≈−0.008，双人改用侧机。

## 页面、可选建议与未测范围

从 8766 场景背景搜索水月宫，经实例、内殿、内殿地面层、清泉室进入机位。地点、房间与机位均未发现重复工程下载。实例主页实取工程和布局，大窗点击和加载见 links.json、zoom.json、pool_zoom.json。初次用通用图卡选择器等待超时，改用环境卡 er-zoom 重新测通。池面低位首次加载超时，另起同址复测 5/5。

未签核前 ProductionCards.tsx 的 field?.passed 条件会隐藏工程对照按钮。未测该按钮。已单独用 Chrome 解码 8766 媒体接口 13/13 张对照、细节与替身图，均返回 200，尺寸 1152 × 648，摘要一致。直接导航媒体地址会触发下载，以图片解码结果为准。首访的旧勘景条目摘要 94441142… 不对应现工程，页面没有挂出。常规发布还缺外观与空间验收、共享工程布局签核、定装签核，本轮不代签。

LOD0 实际打开，LOD1–3 核文件摘要与登记，未另行开模。建议在交接中列明低位遮挡和贴墙限制，镜面高光强弱可由美术选择。复测只重开第 4、5 项及被实际改动影响的依赖。没有核对旧镜头、影片、连续表演或签署整体终审。

打开本实例可在 PowerShell 运行

```powershell
& "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" "C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/north02/shuiyue.blend"
```
