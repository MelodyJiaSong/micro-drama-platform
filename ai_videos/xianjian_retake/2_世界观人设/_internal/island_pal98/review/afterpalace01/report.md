---
status: complete
level: environment
role: validator
work_unit_id: shuiyue.palace
worker_id: afterpalace01
verdict: FAIL
blockers:
  - "原著还原度，遇袭后角匣实机已打开，工程与定装沿用闭合。"
  - "家具和道具，木匣与盖分别穿墙约 142 和 144 mm。匣未开，供案蜡数从 6 变 8，火焰位置不守同一世界坐标。"
  - "材质与光影，工程与定装石材纹理尺度、炉铜反光、毯纹与光区不合。遇袭后五向实渲均较亮，地面缺定装的踩痕湿反光。"
  - "电影美术质量，定装与工程主像手势冠形、衣袖造型和胁侍面部层次不连续，炉的兽首、爪足和浮雕细节不足以支撑近观。"
  - "基础拍摄可用性，两人足部悬垫 17 mm，膝离垫 59.2、62.5 mm，匣盖无完整开合空间。1 号伏卧与炉相交 493 对面，墙边两人仅占位，未提供坐姿支撑。"
  - "页面及工程可用性，五向和下载均有效，主卡的另一个可放大区域却在两种状态均列同一旧版“写实修订 04 · 待审”，无历史资料用途提示。"
---

# 水月宫主供殿 · 遇袭后 · 安葬前 · 独立首审

2026-12-29 · 独立审查人 afterpalace01 · Codex 线程 01a2c050-10ce-7c90-a7ae-7b7bb0837e9e。本报告每项均由本人实查，未作整体终审。

**未通过。** 八项中 2 项通过，权重 25%。仅用于展示进度，未签收、未发布。

分项记录 acceptance_v2.json · SHA256 `dba0e4e138663faea2cdec2db7d8a6a52d3d7c7054324775b9611aab86fb035e`。

shuiyue.palace / shuiyue_after / north02，工程 28d0395daebb6a1d6f35b9028993e0af63705b0484f801d3ef885b157ae9ec25，布局 fade470731338ab8e18458d26e741460c0bd735758c497d5e31bb799289ab21c，五向 after_palace hd02/02/02/02/01，详见 ../../kits/v2/shuiyue_after_palace.json SHA256 b69937129d5702d45169f35b7bedeb42b8bd53567363ad0653f5ea9f4df3e731。

实机基准 SHA256 `c6f98e81f65d414a3fb93c8a3c860d5a0ee4815d2ea0401f721c4cf14935d491`。先独立实玩、记录并锁定两个状态，后查送审材料。v2 清单逐项等于已查的旧清单去除影片项后内容，故沿用本次本人已取得的证据。未沿用他人结论。旧材料留存，不判影片、Shot 或复杂动作。

## 分项结果与复测范围

同一行的审查人、材料版本与机位均继承上文。各项依赖的完整摘要在分项记录中。路径先查本目录，图组按下文目录定位。未修复项均未复测。

| 项目 | 判据 | 判定 | 实证 | 问题 | 复测 |
|---|---|---|---|---|---|
| 原著还原度 20% | 实机路线、地标关系和状态，标出推断 | 未通过 | baseline.md、observations.md、route1/walk.json、route2/walk.json、registry.txt。lateral/00012.png、altar/00015.png、altar/00016.png 与 standins_world.txt 的匣盖、../../photos/hd02/after_palace/side.png 对读。 | 遇袭后角匣实机已打开，工程与定装沿用闭合。 | 对照已锁定的侧门与祭坛实机帧，核对开盖轮廓及两个状态分离。 |
| 空间结构与尺度 20% | 工程净尺度、邻接、三洞和人体比例 | 通过 | measurement.txt 的洞、界、实走、转身，contacts.txt 的替身 3–6，navigation.txt 的空间连接。三洞与 1315 个空景采样点，四名站姿替身 1.61–1.75 m。 | 无 | 锁定本次厅体净跨、邻接、门洞和通行结果。只有墙线、楼面、门框或路径上的几何变化时重测相关段。 |
| 家具和道具 10% | 陈设数量与位置、朝向与状态，实体不互穿 | 未通过 | objects.tsv、standins_world.txt、corner.txt、measurement.txt。原图 hd02/after_palace 四向和 hd01 俯视，实渲 after_palace 五向。 | 木匣与盖分别穿墙约 142 和 144 mm。匣未开，供案蜡数从 6 变 8，火焰位置不守同一世界坐标。 | 以台、匣、供案和炉的世界坐标为准。移出墙面并验匣盖余量，逐向复核六烛与火焰序号、三足双耳、双垫、毯边比例和可见状态。 |
| 材质与光影 15% | 同方向材质、反光、曝光和受光位置 | 未通过 | standins_world.txt 的材质，../../north02/renders_shuiyue_after_1152/course_hall.jpg，各卡五对原图与工程实渲见下表和 audit.json。 | 工程与定装石材纹理尺度、炉铜反光、毯纹与光区不合。遇袭后五向实渲均较亮，地面缺定装的踩痕湿反光。 | 在同一相机位、同曝光和同色彩管理下，对正窗区、受光石面、侧光铜器和毯面。复核改动过的方向和共享材质在另一状态的表现。 |
| 电影美术质量 15% | 远中近层次、造型连续和近观细节 | 未通过 | 各卡 front、side、wide 及反向原图与工程实渲。../../north02/renders_shuiyue_after_1152/after_palace_side.jpg、after_palace_front.jpg。 | 定装与工程主像手势冠形、衣袖造型和胁侍面部层次不连续，炉的兽首、爪足和浮雕细节不足以支撑近观。 | 固定雕像和炉具外形，在人物高度的斜向、中近景和反面逐一检查面部、衣袖连接、兽足轮廓与金属起伏。 |
| 基础拍摄可用性 10% | 真人尺度站转、承重、触达、通行及视域 | 未通过 | contacts.txt、corner.txt、reach.txt、measurement.txt、standins_world.txt。restage_shuiyue_after_1152/fallen_top.jpg、fallen_north.jpg。 | 两人足部悬垫 17 mm，膝离垫 59.2、62.5 mm，匣盖无完整开合空间。1 号伏卧与炉相交 493 对面，墙边两人仅占位，未提供坐姿支撑。 | 重摆膝、小腿、踝与髋后测垫面接触，测试移位后匣盖两端和中间角，复算广中近与反打遮挡。重测 1 号离炉与地毯的间隙及两名伤者的承重。 |
| 环境资产完整性 5% | schema、状态、版本、视图、空间交接 | 通过 | registry.txt、navigation.txt、seen.json、audit.json、交接实测。1 卡 5 对图、4 张细节，17 个登记来源节点。 | 无 | 本版本锁定。登记、源图、工程或布局变更后仅重验受影响引用及哈希。 |
| 页面及工程可用性 5% | 主页与导航、版本隔离、大图、实例下载及打开 | 未通过 | navigation.txt 末行、gallery_labels.txt、ui_retry.txt、measurement.txt 首行。两状态主卡均有同一 environment_v4/master.png。ProductionCards.tsx 的 SpaceReview 与下方 active 图片区可交叉定位。 | 五向和下载均有效，主卡的另一个可放大区域却在两种状态均列同一旧版“写实修订 04 · 待审”，无历史资料用途提示。 | 对两个 Instance 交替进入 palace，核实各卡旧图已移至明确标注的历史区或改为状态对应版本。若路由未变，保留已核实的下载与开工程结果。 |

## 逐机位范围

每卡均实际查看五向原图及五向工程对照，另取本实例细节图、替身与工程测量。表中通过范围只覆盖已测内容。卡片共享的墙、匣、替身按同一工程实测归属，不重复计分。

| 机位 | 原著 | 结构尺度 | 家具道具 | 材质光影 | 电影美术 | 拍摄可用 | 资产完整 | 页面工程 |
|---|---|---|---|---|---|---|---|---|
| [palace → after_palace](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=palace&instance=shuiyue_after) | 未通过 | 通过 | 未通过 | 未通过 | 未通过 | 未通过 | 通过 | 未通过 |

### 基准图和依赖索引

| 机位 | 方向 | 定装 PNG | 工程 JPG |
|---|---|---|---|
| palace | 正向 | [photos/hd02/after_palace/front.png](../../photos/hd02/after_palace/front.png) · e8cf11548987 | [north02/renders_shuiyue_after_1152/after_palace_front.jpg](../../north02/renders_shuiyue_after_1152/after_palace_front.jpg) · 9b92e3ae4432 |
| palace | 反向 | [photos/hd02/after_palace/reverse.png](../../photos/hd02/after_palace/reverse.png) · fbbd94df3813 | [north02/renders_shuiyue_after_1152/after_palace_reverse.jpg](../../north02/renders_shuiyue_after_1152/after_palace_reverse.jpg) · a769057d9441 |
| palace | 侧向 | [photos/hd02/after_palace/side.png](../../photos/hd02/after_palace/side.png) · 8c9bf3751d88 | [north02/renders_shuiyue_after_1152/after_palace_side.jpg](../../north02/renders_shuiyue_after_1152/after_palace_side.jpg) · 6148d74c1b84 |
| palace | 广角空间总览 | [photos/hd02/after_palace/wide.png](../../photos/hd02/after_palace/wide.png) · 02bc29f2fa7f | [north02/renders_shuiyue_after_1152/after_palace_wide.jpg](../../north02/renders_shuiyue_after_1152/after_palace_wide.jpg) · e043748805cc |
| palace | 俯视布局 | [photos/hd01/after_palace/plan.png](../../photos/hd01/after_palace/plan.png) · f7527f1283fc | [north02/renders_shuiyue_after_1152/after_palace_plan.jpg](../../north02/renders_shuiyue_after_1152/after_palace_plan.jpg) · 0eab5a43bf4c |

细节与摆位图由本人逐张查看。

- [north02/restage_shuiyue_after_1152/fallen_top.jpg](../../north02/restage_shuiyue_after_1152/fallen_top.jpg) · cba98e9d91ff
- [north02/restage_shuiyue_after_1152/fallen_north.jpg](../../north02/restage_shuiyue_after_1152/fallen_north.jpg) · 7115b3e5292d
- [north02/renders_shuiyue_after_1152/course_hall.jpg](../../north02/renders_shuiyue_after_1152/course_hall.jpg) · 42a95e3a13f0
- [north02/practice_shuiyue_after_1152/after_palace_side.jpg](../../north02/practice_shuiyue_after_1152/after_palace_side.jpg) · 4b5bb8934a3c

## 原作与状态

第 23 章 before385，地图 21。首次路线 15 个不同落点、16 种画面，第二次改向共 31 个落点、31 种画面，其中有剧情切换。两次请求、顺序、返回帧、实机版本和笔记摘要在 journal.json。为避开切换，从同一存档另走 lateral、altar、edge，原输入和轨迹见各自 play.json。对两种状态分别锁定原作基准后才查看制作材料。

- route1/00000.png 至 00010.png 从 (118,44) 靠近侧门，再经 (123,40) 到 (119,40)。门侧有绿衣人倒伏，墙边一老一少靠坐，前有金褐弯物。原图不能证明物品名称及使用方法。route2/00001.png 附近转墓地属于剧情切换，不能据此把墓地认作门后相邻空间。
- lateral/00001.png 至 00011.png 横穿空厅到炉边。至少六处倒伏分布于门侧、空厅和炉旁，局部有红痕。00012.png 至 00019.png 在 u102 近另一侧门。altar/00005.png 至 00017.png 可见浅色侧像、深色主像、案上及台前两排红烛、双垫、毯、双耳炉均在。edge/00007.png 至 00010.png 到达远端厚墙。空景可以不含人物，梁墙没有大面积毁损。伤情和动线采用单独摆位层核对。
- **石座上棕匣已开**。altar/00015.png、00016.png 与 lateral/00012.png 可见竖立的箱盖。工程 standins_world.txt 的匣盖仍在 z1.117–1.187 m 水平闭合，定装 front、side 也闭合。造型用途并无实机依据，不能省略已可辨的开闭状态。registry.txt 已将低照度、残烛与踩踏痕列作美术推断，允许推断，但各方向须采用同一套状态。

## palace · 遇袭后主供殿五向对照

登记卡为 palace，当前实例调用 after_palace。正向、反向、侧向、广角原图在 ../../photos/hd02/after_palace，俯视在 ../../photos/hd01/after_palace。工程为 ../../north02/renders_shuiyue_after_1152/after_palace_ 加 front、reverse、side、wide、plan 后缀的 JPG。原图与对照完整路径和 SHA256 见 audit.json，投影和镜头参数在 measurement.txt。

- 正向和反向均见 6 支案烛。正向画面左 1、2 有火，反向左 1 至 3 有火，不能由左右反转对应。侧向和广角变为 8 支，左 2 支带火。俯视偏上 2 支带火。工程案上仍是 6 支，沿世界 Y 递增第 2、5 支保留火焰，分别在 14.536 和 16.264。须分清案烛和背龛细烛，不能把同一组火焰随画面方向重新排到左边。
- 正向 22.982 mm、广角 15.364 mm。保留供台层次与可读的侧门，反向 14.78 mm 眼点 (-9.685,15.4,2.746) 近裁切 0.737 m。正交俯视相机 z15、近裁切 12.682 m，z2.318 以上躯干切去，作剖面索引使用。俯视空景与 fallen_top.jpg 伤者参照须分开交接。
- 定装地面在香炉两侧及通道可见深色踩痕和湿反光，入口实渲 course_hall.jpg 与同向渲染主要为散叶和干燥浅地坪。按正、反、侧、广、俯顺序，原图全图 8 位灰度均值为 61.4 / 60.5 / 58.2 / 59.4 / 63.8，实渲 78.9 / 78.3 / 81.3 / 71.4 / 78.9。侧向绝对差 23.1，五向都偏亮。均值受视野影响，仅为线索，判据结合地面高光、残烛与侧光分布。

## 工程与交接实测

- 主供殿为水月宫内殿地面层内的 shuiyue.palace，site 为 shuiyue，area 为 palace。登记局部位置 (0,-5.68,0.25)，外包尺寸 25.4 × 13.68 × 11.8 m，偏航 0。Blender 米制，单位比例 1，世界 +X 东、+Y 北、+Z 上。厅地坪 z0。按门中心向北 6.16 m 换算的厅参考点 (0,15.12,0)，仅用于此布景的平面对齐。不要用登记局部坐标直接替换工程世界坐标。
- measurement.txt 的“界”用 z1.52 m 水平射线。两墙内面 y9.0925–21.1475，净跨 12.055 m。沿 y15.4 自台灯芯 x−9.2949 至东墙 x11.3475 的净段约 20.6424 m。长短约 1.71，供台、墙厚和灯芯占位与登记外包尺寸分开记录。
- 南侧甬道门中心 (0,8.96)，净开 2.490 × 3.3565 m。北侧通丹房与清泉室中心分别为 (−4.48,21.28)、(5.60,21.28)，均为 2.390 × 3.2265 m。门中心衬层 z−0.0065，过梁底 z3.35、3.22。三处是固定洞口，本房间没有活动门扇、楼梯与跨层落点。相邻房间只核对接口。
- 空景采用最终求值网格，以不超过 0.04 m 间距按地坪向上 0.25–1.65 m 取九层样点，半径 0.218 m 估算人身。南入绕炉到西侧门 474 点，东西横穿 511 点，近供案绕炉 330 点，合计 1315 点无缺地面或侵入，地坪 z−0.0065 至 +0.0179 m，最小采样距离 0.2322 m。故意直穿炉体的 64 点负对照触发阻挡。转身位 (−2.72,15.49)、支门 (5.6,21.28)、北侧 (1.73,20) 六层每 5° 射线最小横空分别 1.1273、1.195、1.1305 m。结论限三条空景路径和这些转身点。
- 供台 2.177 × 6.460 × 1.284 m，长案板 4.492 × 0.758 m，上缘 z0.963。案烛中心 x−8.4084，y 为 13.960、14.536、15.112、15.688、16.264、16.840。主毯 6.173 × 2.808 m。两垫 0.698 × 0.781 m，中心 y14.27 和 16.53，顶 z0.141。炉腹中心 (−4.20,15.1984)，直径 0.772 m，毯边净距 0.170 m，双耳沿 Y。石座木匣中心 (−9.0776,20.781,1.026)，匣身 0.344 × 0.507 × 0.188 m，扣在向东一面。
- reach.txt 用 objects.tsv 世界包围盒测静态取物。长案第三支烛、炉东沿的候选站位至目标水平距分别 0.5784、0.4140 m，中心与最近实体分别 0.2619、0.4140 m，有站立余量。直接从匣南侧沿中心线靠近会碰墙脚，应从东面朝西靠近。下面单列匣扣试验。这里未做抓握、连续表演或动态追踪。

## 材质和美术的判据

供台、案、毯、垫、炉和空厅构成可读的远中近层次，空厅留白本身符合原作。standins_world.txt 记录石、旧铜与炉铜有三路贴图和多级凹凸，绒毯有两组噪声和凹凸，红蜡仅基础着色。贴图存在不保证相机画面一致。墙面在定装呈细块暖石与密集石纹，工程以大块青灰拼板和扶壁为主。地面纹理重复尺度、侧窗明暗及反射区不相合。照片暗纹毯与工程鲜红素面双金线差异明显。

斜向和近处能辨定装的冠饰、手姿、衣褶及香炉兽面与爪足。工程主像头面过度简化，手势和冠形改变，衣袖可读出独立拼块，胁侍面部缺少起伏，炉身以竖向卷纹代替方折与兽面起伏，足部近似光滑短柱。近处物件辨识和造型连续性不足。偏好哪种铜色、雕纹繁简及是否加强烟雾只是建议，不增设审美门槛。

## 静态承重、可达与碰撞

corner.txt 采用最终求值的 50 个附近墙件。石座及沿分别与墙交叠 593、276 对面，单独的匣身、匣盖各与西侧北壁相交 16 对面。三个 y 断面实测箱体高度处墙面 x−9.1075，箱体与盖最靠西 x−9.2496、−9.2511，分别进入墙内 142.1 和 143.6 mm。即使石座允许嵌墙，独立匣子仍被切掉后部。站在 (−8.455,20.78) 朝西可触及匣扣附近，足下 z0、人体中心线最低抽样距离 0.25 m、扣距 0.4321 m。

按匣扣朝东推断后缘轴线 x−9.2511、z1.117，沿 Y 轴每 15° 向上试算。0–60° 各有 16 对面相交，75° 和 90° 虽然表面相交数归零，整盖最大 X 已退至 −9.1641、−9.2511，均在墙后。此为试算，未假定工程已有铰链动画。应先将石座与匣整体向东移离墙体和凸脚，重新核验匣身、转轴、开启终点和石座边缘。只把盖掀起来仍会埋墙。

contacts.txt 在显式载入替身集合后，以最终求值顶点对垫面求最近距离，并对网格求交。四名站姿身高 1.68、1.75、1.61、1.68 m，鞋底 z0。两名跪姿最低均为足部 z0.158，垫顶 z0.141，足底悬 17 mm，双膝最近距离分别 0.05916、0.06252 m，小腿离垫至少 0.06485、0.06866 m。替身与垫完全无接触，不能证明跪姿可承重。调整髋、膝、小腿和踝，保持脚不穿垫，勿整体向下平移 6 cm。未载入时的 standins.txt 不用作接触证据。

practice_shuiyue_after_1152/after_palace_side.jpg 是共用拜礼摆位，仅用于核对双垫。伤者另看 restage_shuiyue_after_1152/fallen_top.jpg、fallen_north.jpg。六处伏卧及北墙两处占位保留了剧情空间，但存在以下问题。

1. 1 号伏卧范围 x−5.2977 至 −3.8276、y14.2444 至 15.1670，最终网格与炉相交 493 对面。standins_world.txt 可定位到松青替身 1 及其 .001 躯干部位与敞口炉身、兽足.001。其他五处与炉的相交数为零，只证明对炉的避让。六处最低 z0.004，未据此签收贴地承重。
2. 仅试算将 1 号整体向 −Y 移 0.15 m 仍交 390 对面。移 0.25 m 无交，顶点采样最小距约 0.0225 m。移 0.35 m 无交，约 0.092 m。可从后者起调，再测地面、毯缘、其他替身与炉的距离。未写回工程，试算不计修复。
3. 北墙两名坐姿标记躯干底 z0.161，踝最低 z0.0173，背缘 y20.66 离墙面 y21.1475 尚有约 0.4875 m。只可作占地参照。缺可靠髋部或背部支撑，需补静态承重与前方断杖净空证据，不要求制作搀扶动作。

## 资产、页面与工程

本实例工程 ../../north02/shuiyue_after.blend 在 Blender 5.2.3 LTS 后台只读打开，禁自动脚本，两个线程。对象 22486 个，链接库 0，未发现未打包的外部 FILE 贴图。原件大小 205893299 字节，下载件 SHA256 与工程一致。LOD0–3 各文件哈希相符，实际开工程范围为 LOD0。

通过 Registry.model_validate_json、SpatialCatalog.model_validate_json 及 validate_assets 核对正式登记和空间引用。正式 schema 和模型生成的结构相符，顶层声明字段 $schema 单列。登记图片递归核对来源、版本和磁盘摘要。详情见 registry.txt、../palace01/verify.py。完整性通过只覆盖登记、可用图组、交接与来源，不替代造型质量。

[背景库](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background) → [主供殿本状态](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=shuiyue.palace&instance=shuiyue_after) → [实例工程](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=shuiyue&instance=shuiyue_after&camera=palace)。只在 Instance 层下载。navigation.txt 记录背景库、左导航、状态及机位。冷启动超时后延长加载等待，ui_retry.txt 记录逐幅点击、解码、弹窗和 SHA 查询参数，5 张原图均匹配。原图宽 1670–1672、高 941，缩略显示约 283 像素，弹窗约 1179 像素。初次超时不作缺陷。

五向图库外，palace 机位在两个状态都引用 background/yuhang/bg66_水月宫前殿/_internal/environment_v4/master.png，标题“主供殿 · 写实修订 04 · 待审”。现场读该文件 SHA256 为 1e962f1f1521995bdbad596484ce2b90a6d0e10a215407fb8d6e90af7421f3f7，与两个状态所登记的正向摘要均不同。它与状态五向图库分属不同区域，但页面未将该图标为历史参考。核实位置见 navigation.txt 末行和 projects/ai_video_management/apps/ui/src/components/ProductionCards.tsx 的 SpaceReview 及 active 图片区。旧图不算五向原图。问题在版本并列且用途不清，不能把页面等待本轮签名、待审字样本身当缺陷。

## 范围与后续

本表只计一个空间与一个 Instance。原著研究 1/1，建模 1/1，图组 5/5，工程对照 5/5，全景与俯视各 1/1，替身实测 1/1、通过 0/1，schema 1/1，首轮独立复审覆盖 1/1、通过 0/1，独立整体终审 0/1，正式发布 0/1。本状态未验收完成。未改资产，本次已修复 0 项。

同版本通过项保留。修复时标出共享材质、灯光、供区、墙角、邻门及另一状态的实际影响，按上表复测。已确认的几何与版本问题和缺证项目分开关闭。八项齐全通过后另作独立整体终审。无楼梯、跨层机关，未测试动态表演或拍摄任务，均不计缺件。

系统发布核查单列。此次未尝试发布。实读 tools/environment_review.py 第 1857–1864 行将最后两轮传为 last，第 488–496 行要求这两轮均 PASS 并纳入已列出的 study.footage，第 1874 行另行校验所列影片。若直接沿用该入口，旧整轮和有影片时的绑定要求与 v2 分项复核冲突，需由共享工具维护方处理。未改校验器或伪造发布结果。

## 复查入口

以下命令从仓库根打开送审原件。

```powershell
& "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" --disable-autoexec "ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/north02/shuiyue_after.blend"
```

本人实测脚本在 ../palace01/ 下。gallery_probe.py 补核图库外图片的可见性、关联路径与文字。probe.py 为工程、相机、通道和门洞，world_probe.py 为隐藏组的世界变换，contacts_probe.py 为接触和穿插，corner_probe.py 为匣、墙与开盖试算，pack_v2.py 为输入摘要与取物距离。ui_retry.py、navigation_probe.py 为本机页面记录。当前目录各自保存实测输出、卡片摘要和真实回执。
