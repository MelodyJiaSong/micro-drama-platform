---
worker_id: r05
stage: 2
role: validator
level: motion
work_unit_id: k6005
status: complete
blockers: []
confidence: high
---

# 酒神 k6005 · U136 主图 v7 局部复测

2026-12-30，独立复审 r05。**主图 v7、图注和当前电影组图通过。** 上轮两处退回均已修复。本次结论限雪地授法表演和下列版本，不代表正式 Web 归档或用户批准。

## 复测结果

实际查看 1672 × 941 的主图原件、独立重开工程的 U136 Master 和 U257 收势图。下列坐标为主图左上角起算的近似像素位置，用于定位画面，不换算成世界坐标。

| 原问题 | v7 实测 | 结论 |
|---|---|---|
| v2，U136，4.533 秒，高。弟子应左手托底、右手待接，旧图伸出近侧右臂。 | 左侧弟子面向右，近侧袖从肩到外张的肘再折回腰带，右手在 (502,422) 附近。远侧左袖从胸前向画面中间延伸，左掌在 (757,394) 附近托住第一壶。师父右指压在封口，左掌另托靠身的第二壶，左髋下方仍是一只系绳葫芦。掌根和壶底连续接触，受者没有提前伸第二只手。与 Master、U104 已托住及 U210 再交另一只的次序相符。 | 已改手别和承托姿势，复测通过。 |
| v2，U136→U257，4.533→8.567 秒，中。两人应同处平地，旧图多出一级台阶。 | v7 两人鞋底之间可连续看到积雪和石地纹理，阶梯只在人物身后。U257 同样平地，不再需要假设期间下阶。原工程两拍师父右、左踝 X 分别为 −0.151、0.160 m，Y 均为 0.079 m。 | 已统一前景地平，复测通过。 |

页首和 U136 段的两个原图链接与两个缩略图引用都指向 v7。图注说明近侧右手在腰边、远侧左手承托、师父压盖、另一壶和随身葫芦分开，与图像相符。v2 全景只保留为退出当前分解的试拍。图中左侧弟子上肢分离清楚，师父细髭、尖须、灰布髻与旧袍可辨。

## 分项与沿用范围

- 原作通过，沿用原轮。雪地文字授法赠酒、弟子战场选 370 和普通攻击对照均未变化。递壶手别为影视调度，原片没有对应手部特写。没有实机争议，未新复玩。
- 动作通过，沿用 v007。U104 先接、U136 共同承重、U210 接第二壶、U257 师父手空，动作和接触顺序不变。
- 彩色、白模分别通过。两片均与原轮实播文件和 takes/v007/k6005 导出逐字节摘要相同。保留原轮实播掉帧说明及完整解码结果，本次未重播。
- 工程通过，沿用 v007 独立重开与编辑复原实测。工程包与姿态表未变。本次复看原独立副本输出，未重开或重新导出。
- 电影主图 v7 及组图通过。四张过程图 SHA256 与上轮一致，保留原有使用范围，不改其他技能结论。

## 冻结范围与 SHA256

原轮和上次局部复测报告与各自审计副本一致。上次页面和 pack.json 已核对 history/v007/k6005/r05_retake。三段实机共 24 条原始记录与 19 条支持记录未变。逐文件清单见本目录 r05_fix_inputs.json。

| 文件 | SHA256 |
|---|---|
| 原轮 blind.md | db98af8b010cab6af36ba8dfb73123953dd760b723d99484e7a4bcaa469d5f8e |
| 原轮 report.md | f3a0cbfea5d8477c9e9839f0ceecb6f4289bf07491b286390095646cfc0270a3 |
| retake/report.md | 31006f65121032de031d29a6926adb5c0e79228ceda6b93db4dd5c11eae6235f |
| r05_fix_inputs.json | 17a7b2a9eddedf5d7c59bef2451be22df91f1b7d6f45d3cdd4b4acbe9065851f |
| k6005_酒神.md | 772ff71284b03ebf14f79654213067a8174d243066d72242c66f743492b9fecd |
| checks/v007/k6005/pack.json | b2faa1b31e03f48d8961ff0fea9102141260f9693704147062c17892d4bd13f5 |
| k6005_酒神_peak_v7.png | 98f5809a8b3399d43c57444ad4285965652bfe5354cee7a4fd8aba00a7f3cb48 |
| ref/film/v01/close.png | 206e0dd2c7decc21010f5d206da52cb50cbd00a050ee3d5dca49fbd60c0f6216 |
| ref/film/v01/reverse.png | 169916b35a4057d0c1e8069010bff2a369a7c9278702882671edad8d6b0420e1 |
| ref/film/v04/second.png | d741c84e9f431f9c6eb4ec5a4331f2f215d8f7d227ba49f3f6055842bb7f0885 |
| ref/film/v06/give.png | e2769c8a89916fb9f7863d514afd44b5c824be3d817c888c44294e893c97c0e4 |
| C6Motion_J43_v007.zip | 8d12aa72210660dc6b5dd9844314f80c1b4e026b10eb1fd755e8538a38b66c23 |
| ref/unity/v007/color.mp4 | edae87f8ee4057b6bb7abbf07276ff020e1ff963a16685cc14022bd66d10a6b4 |
| ref/unity/v007/white.mp4 | 026f993683bd1ddf1b8b11ec85e7ab11c239525dacccf96bc246763b51ab5fe3 |
| r05_open7/k6005/pose.csv | 2c5d2bb290ee15f77a6fbdd16174bbee7db208df33ce5b0034fa3ab9e04d582b |
| r05_open7/k6005/Master.png | 784589d90c9448512b459d5c2f24f671ae8b807686516e0e6595096ec5b04e37 |
| baseline/gift/play.mp4 | d00d6a0cf04f0a5108858270583a880bc10add2abd7467e3290930bada66f971 |
| baseline/trial/play.mp4 | 1abc9da44871b8fa541f9e8a567f17b37c2938523bf448040f9b65e2426735de |
| control/trial/play.mp4 | 65712a19570b118bdaa793bf7c83986df7d96152f74b3393c629c0df2bf30200 |
