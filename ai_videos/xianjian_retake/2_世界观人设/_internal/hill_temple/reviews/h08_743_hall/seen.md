# h08_743_hall 收件记录

我在封存四次复玩后打开 m08 工单。看过五张对照大图 sheets/views-01、views-02、details-01、details-02、joins-01，对照了正殿五张写实原图与共用门口外坪 front01、plan02 原图，复看原分辨率 shrine_hall_plan、altar_detail 和 ceramics。完整五向工程、屋架、案、侧墙、炉、过门、静态双人标尺、方位、全景、三更、门外对比均按对照图核过。已看 registry、bundle、scope 和交接说明，核查布局、接缝、门窗、格点、净距、锚点、相机、光色、状态、分级与依赖量测。检查按正殿及与外坪共用接口取值。

我用后台 Blender 5.2.3 分两批打开同一份 m08 母工程。probe01 进程 76056 在 16 个自选格和 14 条射线上重测，逐张看了本机正向、门外望入 field_1、案前 field_2、匾前 field_3、殿内望出 field_4。probe02 进程 57544 补 7 格与 33 条射线。两批逐读 measured.json，均重测 382 格。本人另在专用进程 77992 和 13628 运行 local_sections.py、west_inventory.py，核门框、格窗、矮物与断栅。首次门柱参考 y=0.126 在柱面外 0.5 mm，已取 y=0 框内截面。最初案前 y=10.22 探针落在桌沿外，已向内移至 10.231 与 10.35 双点复测。

page/checks.json 和全部 15 张留图已逐张看过。实点常驻树、正殿机位、五张大图、实机及广角校核入口，再由本卡定位实例，下载布局和工程，重进直链。核了下载件进程 15200 的 opened.json。最初同步截图部分缩略图尚未加载，进入大图和定位回跳后已见图。未提交发布。未测试多人连续表演、机关动画、通窗动作或其他场所的内容，不把静态包络当连续通过。未检查历史镜头或成片。

补充证据的 SHA-256 由本人读回，随签收绑定。

- local_sections.py　b89445ba3fe136c7b074cb94d424da64bad7c3dae2f63db5ed6c397d1646cc40
- local_sections.json　a1e53240742fcb78ed4d86f6eb015daf8f70d204f6b5c6eca9f7c473b11ad454
- west_inventory.py　51aa5a71d8168b361d91b5a01e18c322fa2a5ffa3642cfd5fbeb6947971b0615
- west_inventory.json　ba53b977ddc90347cdb3a316f06af9fd8cfcd1abd47c6a50880590fb05b5c2c8
- scoped_checks.json　6c222fe98387f5ce4ebb61b9a848a8d3eae6e14bf71790d71109c6adf986ecb2
