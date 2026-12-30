---
worker_id: h08_743_hall
stage: 2
role: validator
level: environment
work_unit_id: temple.hall
status: complete
verdict: FAIL
blockers:
  - "1 原著还原度。反向图两翼均多一扇窗，侧向图增门上透格，神像与原著、母工程形象错位。"
  - "3 家具和道具。西墙缺矮方木件。烛与碗、两盏灯、断栅、匾文及炉足在五向定装和实体间不连续。"
  - "4 材质与光影。门窗格投影与打光依据冲突，主炉由青绿氧化面变为大面积金饰褐面。"
  - "5 电影美术质量。特写可读区域出现三团伪字，近景炉与陶像缺少对应定装的细节。"
confidence: high
---

# 山神庙正殿 m08 独立首审

本单只签 temple.hall。独立审查人 Codex h08_743_hall。四次进场、78 帧，实走 S12 M19 与 S8 M5 的正门往返。母工程 4c1cfce125d70dd68d4c4427fe406969ea4441c6e39d4362043ffe95b04bbbc4，布局 8e73c05a26aa6e55fb165681f8d2249e53ca0880535b2fc31f92f3eea26185b8。下列工单证据在本目录，定装及工程原件按 bundle.json 中路径定位。

四项通过，按 v2 权重为 40%。正殿尚未通过整体验收。门、炉、后龛和外坪能从同一实体往返拍摄。当前写实参考会在反打中改变建筑开口和殿内陈设，不能用作同一时段同一实景的连续定装。

| 范围 | 编号 | 状态 | 证据 | 核对结果或问题 | 复测方法或结果 |
|---|---|---|---|---|---|
| temple.hall | 1 | 未通过 | run01/006.png、run02/012.png、run03/018.png、probe01/field_2.png、temple/front01.png、reverse02.png、side03.png、plan06.png | 三格门口通往同一外坪，实机正面与外坪图为左右各三扇，反向写实每侧两对共四扇，侧向另多一排门楣透格。实机红帽长须坐像在工程保留，正向及侧向写实变成无须盘髻坐像。 | 用 S8 正面、S12 近坛和外坪图锁定两翼六扇、实楣、红帽须像，重对内外正反和侧面。 |
| temple.hall | 2 | 通过 | registry.json 的 passages、local_sections.json 的 door、threshold.json、probe01/measured.json、run02/frames02.png | 实体单层，正殿包围尺寸 11.38 × 11.54 × 5.82 米，门位按房间中心偏移还原至外坪原点。y=0 时两柱内沿 x=±0.940，额枋 z=2.320，坎顶 0.004，净高 2.316 米。六固定窗另有采光孔，非步行口。 | y=0.025 交叉复测一致。东窗 z=1.67、x=3.227 贯通，x=3.185 命中直棂。实机由外坪 (76,11) 返殿 (46,17)，无跨层落差。写实图开口错位在第 1 项处理。 |
| temple.hall | 3 | 未通过 | run03/003.png、run04/018.png、west_inventory.json、probe01/field_2.png、probe01/field_3.png、shrine_hall_plan.png、plan06.png、front04.png、side03.png | 西墙倒灯与栅之间少独立矮方木件。工程一碗在案、一烛在龛，正侧广角烛移上案，俯视桌面变两个圆器。两灯在工程沿墙相隔约 3.31 米，正侧反广角并在匾前。俯视栅只伸到约四分之一殿宽，实机与工程伸近中线。炉足变兽首，四字匾变三团异形字。 | 依实机恢复低木件，核对 (39,6) 周边静态净空。按同版工程原位逐件比对案、龛、两灯、折栏、炉与匾，重测变更所及站位、落点和遮挡。 |
| temple.hall | 4 | 未通过 | sheets/views-01.jpg、views-02.jpg、probe01/shrine_hall_front.png、ceramics.png、front04.png、wide03.png、color/shrine_hall.json、probe02/measured.json | 同正向工程是青绿铜锈、局部金属边和素钉，照片主要为金褐密纹，炉腹与脚部高光纹样换材。工程破晓主亮带在炉左，正向写实主窗格亮斑在炉右，反向写实八扇方格与外坪六扇直棂不能产生同组投影。砖、旧木暖调及室内外曝光本身尚可。 | 固定六扇窗及同版炉纹，以第 1 帧 22.35 毫米正向和反向核主亮区、阴影和锈色，近看炉腹和足部。对照第 49 帧，保留光色状态差异。 |
| temple.hall | 5 | 未通过 | side03.png 中左匾、front04.png 左下、wide03.png 近左、probe01/field_3.png、probe01/field_2.png、altar_detail.png、ceramics.png | 工程匾可读“有求必應”，侧图三团伪字无遮挡位于主视区，正向和广角近景同样暴露，破坏年代感。近看陶像眉须为硬条、牌面为方块，炉耳呈多折直段，缺少定装近景的实体细节。门框、炉、后龛前中后景仍可辨。 | 校正全套可读匾文和陶像、炉的近景造型，复拍 25 毫米匾前与 38 毫米龛前，原尺寸比对匾文、边缘和材质。 |
| temple.hall | 6 | 通过 | probe01/measured.json、probe02/measured.json、local_sections.json 的 fence、temple_walk.json、clearance/shrine_hall.json、temple_lenses.json、probe01/field_1.png 至 field_4.png | 两次各测 382 格、2674 处体表，未见失承或硬穿。1.78 米包络、0.46 米肩宽，八站位和九处现有物件触达有据。门外可见后龛、炉与折栏，反打能看见外坪。两侧通路、近景和反打成立。 | (44,11) 向东 0.872 米、(47,12) 向西 0.763 米命中炉。折栏 u=43 和 45 在 z=0.10 的实物挡住直行。现有 699 条邻边最窄余量 44.3 毫米。仅静态通过，补矮木件后重测受影响区。 |
| temple.hall | 7 | 通过 | scoped_checks.json、registry.json、bundle.json、temple_layout.json、temple_cues.json、levels/temple/checked.json、说明/shrine_hall.md、panorama/shrine_hall.json | 正式模型核对正殿、父链、两项接口和基准实例。17 个本单相关资产及来源验文件，九张登记实机图摘要一致。五向独立原件、主图、全景 4096 × 2048、俯视、标尺、四级工程、25 个地标、光色和场地交接均可定位。 | 两批同版工程和下载件同摘要，破晓与夜访为帧 1 和 49，无网格动画。范围限本单的 schema 和交接完整性，发布签章另计。 |
| temple.hall | 8 | 通过 | page/01a_tree.jpg、page/05_card.jpg、page/06_zoom_00.jpg 至 04、page/08_instance.jpg、page/checks.json、page/opened.json | 常驻资产库经十里坡、十里坡山神庙、基准实例、山神庙正殿至机位，原件 7/7。五图、九张实机和广角大窗可读，回跳选中正殿，仅实例层可下载。 | 直链重进正常。工程 253096766 字节、布局 11223 字节均同摘要，Blender 5.2.3 进程 15200 开档 8360 对象、48 张打包贴图，外链和库均空。页面仍为待验收。 |

## 实测范围和待辨事项

西墙的低矮木件有独立台面和脚，run03/002 至 004 及 run04/016 至 020 可辨。本次未查明是否可互动，不指定为箱或机关。本人在 west_inventory.py 对 x=−5.41 至 −3.17、y=4.45 至 7.65 以 0.08 米间隔俯射 1189 次，结合本体两组中筛出的 119 件网格包围盒，未找到该件。折栏减向受阻与低矮横撑一致。缸口在实机似有盖，工程实测中心至 z=0.064，确认工程敞口，原作像素不足以定盖的结构，此点未单独阻塞。

同机位定装核的是能影响辨识和连续性的差异。正向写实与工程亮度中位码值分别为 41.31 和 33.13，工程三更为 30.83，未以码值差本身判败。可选优化是略提反打檐下暗木层次，并把主页“经窗前往”标为观景连接以免误解。连续表演、多人动作、历史镜头、其他空间签收和正式发布不在本单。
