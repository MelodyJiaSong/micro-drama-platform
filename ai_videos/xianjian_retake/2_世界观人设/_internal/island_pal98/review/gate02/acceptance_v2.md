# 宫门与殿前路 · 常态 · 首访 · 环境资产分项验收 v2

**独立首审 7/8 项通过，分项进度 85%。尚未进入整体终审。** 建模覆盖 1/1，必备高清图 10/10，独立首审覆盖 1/1，八项全过 0/1，强 schema 通过 1/1，独立终审通过 0/1，正式发布 0/1。该分母只覆盖本表的一个空间实例。

审查人为独立 Codex gate02，线程 01a2c04b-0eef-7c52-a89c-9dc97e3abbea，适用于以下全部行。空间 shuiyue.stonegate，父级 shuiyue，实例 shuiyue，工程与布局版本 north02。常态沿用明细报告已证的结构、机位、材质、替身与网页事实。旧报告的整体退回只落在近景造型。本表不引用历史影片作为验收判据，不涉及镜头绑定或复杂表演。未重做已完成的实走或建模校核，未覆盖原收据。

## 判据与首轮结果

各行均绑定下方证据索引和版本。审查以锁定的实机基准为先，再比同机位正式原图与现有实渲；观感差异仅在直接违反分项判据时阻断。锁定项只在相应依赖发生变化时重开。

| 编号与权重 | 状态 | 判据、依赖与证据 | 实测与问题 | 复测结果或方法 |
|---|---|---|---|---|
| 1 原著还原度 20% | 通过 | R、V。实机地标、相对方位、进退路线、状态推断 | 两路 20、25 个落点。第一路 6→7 进、17→18 出；第二路 15→16 进、24→25 出。路线二帧 4–5、路线一帧 23–26 可见双像和桥头。桥、双像、碎石弯道、青灰墙、窄方口、小匾、红毯夹道均在。原版门前有绿衣旁人，环境净图未固定演员，合理。 | 锁定。两次往返一致，改地标方位才重核。 |
| 2 空间结构与尺度 20% | 通过 | R、B、T。真人尺度与图 20→21 邻接 | 门挺内缘 ±0.886 m，净宽 1.772 m，框底 Z 2.766 m，登记高度差 6.5 mm。图 20 (71,6) 接图 21 (111,79)，返回 (71,7)。两墙与门梁均为实体。 | 锁定。以框下缘为净高限制，建议统一登记基准。 |
| 3 家具和道具 10% | 通过 | R、B、V。数量、位置、朝向、占用及状态 | 临水双像向桥，莲座底中心 (1.830,-10.368) 和 (5.4534,-10.407) m，像外廓横向间隔 2.909 m。门额居中，红毯位于门内，未添木门与阻路家具。护像近景造型归第 5 项。 | 锁定。换像后只复核改动波及的朝向、基座、外廓及净路。 |
| 4 材质与光影 15% | 通过 | B、V。五向对照定装，石、铜、卵砾、瓦检查底色、粗糙度、法线和光照 | 以上四材质的相关 Principled 输入均连接。青灰石分格、黛瓦、铜匾与红毯有可辨材质差异。原图更偏林荫，工程日景较亮，但门内仍能读出红毯边和墙脚，室内外层级正确。晨门的斜光可加强，属建议。 | 未改版，锁定。改灯、世界或外墙路材后复查受影响视角。 |
| 5 电影美术质量 15% | 未通过 | B、V、H。前中后景、桥头双像与门口近景可信度 | 花石路、门、内毯的层次成立。晨门广角可见双像正脸，course_gate_copper 东像近景的眉唇像贴上去的圆条，鼻翼、眼睑和手指分离感强，袖口在腕部像管接件。当前造型在靠近主路径时呈玩具感，影响真人近拍。 | 首审退回。保留站位与净路，连贯塑出眶、鼻、唇、掌指、衣褶。以同焦距东像和西像近景、桥头中景及门内反打复验。 |
| 6 基础拍摄可用性 10% | 通过 | B、T、V。静态真人尺度、转身、通道、遮挡、广中近景与反打 | 1.76 m 捧盒、1.61 m 迈步，正、反向替身图。门内转身点 (0,0.93,0.0165) m 的 5° 扫描无命中。进出路径记录分别 459、431 点，石径跟拍 627 点。正门无活动扇、楼梯、机关或跨层落点。 | 锁定。只认静态姿态与技术采点。连续动作留给下游，护像近拍造型另审。 |
| 7 环境资产完整性 5% | 通过 | S、B、V。正式标识、状态、版本、图组、尺寸与交接 | Registry、SpatialCatalog 及 Measurement 实测校验通过。两张卡十个视角，六锚点、工程、布局及四档 LOD 指纹均核。图组对位误差低于 0.001°。 | 锁定。换工程须更新受影响的摘要、模型档位与图对。待签核状态未计缺项。 |
| 8 页面及工程可用性 5% | 通过 | N、B。主页、状态跳转、五图放大、实例下载、开模和依赖 | Chrome 操作[stonegate](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=stonegate&instance=shuiyue)、[morning](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=morning&instance=shuiyue)。缩略图 336 × 189 放大到 1330 × 665 容器，工程页带当前实例。实点下载工程、布局分别 206075303、36569 字节，SHA 均匹配。Blender 5.2.3 LTS 实开，32 张图打包，无外链库。 | 锁定。初载有超时，等待后实测成功。换包后重核下载、依赖和摘要。 |

## 证据索引与交接

- 项目工程 ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/north02/shuiyue.blend，SHA-256 `c6a6d857e2e3285cb75f3cd0a43101b7d9e7430fdbb1b970566b36a0334ffd05`。布局 ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/north02/shuiyue_map.json，SHA-256 `a79c1995f803c7c14926f8286216fa3d3a7bc0e2d4c485e635f09e2f496a5866`。
- R 正式路线和原版判据在 `C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/review/gate02` 下的 `route1/walk.json`、`route2/walk.json`、同目录 PNG、`observations.md` 与 `baseline.md`。基准 SHA-256 `edc36c0289ea4f066c0605ea6a61b5359cd34e99927427d63b0953070cdcf065`。
- B 本审查目录下 `inspection_live.json`、`measured_mesh.json`、`inspect_live.log`、`mesh_probe.log` 为两次只读实测。H 对照两份 `measured_mesh.json` 与 `C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/north02/renders_shuiyue_1152/course_gate_copper.jpg`、同处 `morning_wide.jpg`。西、东像指纹分别为 `6965694e2727b3049b796955e2f6f36e652688eeed3fc2a75c22945e4436a49e`、`46d00737f05e4ca484e7f432d8d03c57b3e1e760dfebb04b6dbd6b40ee4f2f96`。
- V 逐机位原图与实渲、T 结构及通行记录见 `C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/kits/shuiyue_stonegate.json` 的 cameras、details、technical、measurements。机位依正、反、侧、广、俯排列的原图 SHA 前缀为 stonegate e4d0c11aa45b,25c3c3b16ede,0a4bde00ef82,e6781686d9a1,6b48b1402b07, morning d6c93101578b,7ec8939ee161,57db9f0462f4,8bde3732f65b,b615ec5a2d60。细节 course_portal、course_gate_copper、forecourt_high、shrine_whole，替身 +stonegate_front、+stonegate_reverse。所有实际图及技术文件的完整路径与 SHA 见本目录 `audit.json`。
- S 正式来源 `ai_videos/xianjian_retake/_internal/asset_registry.json` 及 `environment_spaces.json` 的本实例条目，核验结果在本目录 `live_schema.json`。原报告 SHA-256 `2f1988cacf57488718000da3867fb0a459abfe0c6e47759ea5e1561afdc31a69`，本次沿用收据 SHA-256 `31e6cbcb764f15d6d7ed7d2b6b315f788c00fa9ae36f6c24968fd3bf02d07c54`。
- N 本目录 `stonegate_browser.json`、`stonegate_zoom.jpg`、`stonegate_project.jpg`、`stonegate_download.json`、`stream_download.json`、morning_browser.json、morning_zoom.jpg。页面入口为[对应实例工程](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=shuiyue&instance=shuiyue&camera=stonegate)。
- 交接使用工程米制，Z 向上。正门中线 (0,0)，+Y 沿红毯进入 shuiyue.hallway，−Y 向弯路、双像和桥。红毯转身处 Z≈0.0165 m，外侧草地 Z≈−0.0175 m。关键锚点与姿态以布局文件、实测记录为准。门口不预留开扇动作。本组未执行角色动作演出或发布。
