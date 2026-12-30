---
worker_id: floor128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k2004_support05_r2
status: complete
blockers:
  - k2006 support05 失败低势中左臂和左腿相交，衣片截断支撑臂
confidence: high
---

# 李逍遥 · support05 修订补验

本轮三项动作补验完成。力竭倒地、战后收势通过，退走未成仍需修订。状态 complete 仅表示本次委托范围已审完。电影美术按委托单列未审，未作正式 Web 或用户确认。原版 floor03 的审查结论和文件保持原样。k2005 未重审。

## 取证与读法
- 先验原报告和六份既有原片、存档、输入及事件，逐字节保留三份原冻结。随后核对制作方修订后另行采集的三份原始流，分别与本人的两份原冻结基线一致，包括完整 frames.dat、inputs.txt、events.tsv、1.rpg。已完整播放三条新实录和六条 Unity 双版。没有把提供的采集记作本人的新复玩。
- C 为 ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥。W 为 C/_internal/performance，R 为 W/reviews/floor128。每节补验证据位于 R/k编号_support05。原片位于 W/takes/采集名，工作片和原作观察位于 C/actions/对应动作/ref。游戏原始刷新记 F，50 fps 预演记 U。主分支 main，目标数 0。原作和预演分开计时，逐帧对照用于查拍点。
- 依次只开本轮独立 ZIP 解压工程 W/runtime/blind_floor128_编号_support05/C1Motion，运行 check -rev proof -ids 编号 -proofWidth 1920。Unity 6000.7.1f1，NVIDIA RTX 5000 Ada Generation Laptop GPU，单进程顺序实测。每项有 15 个机位，实开 Hand、Hero、Side、Top、Wide Body、Wide Composite、Wide White 七张图，并核对发布多角度、空间图及双版关键帧。五份重开表均按字节复核。ground.tsv 按分组网格顶点的世界高度取最小值，衣摆单列，不作为刚体支点。
- 逐条使用独立 ffmpeg -re 进程，禁用用户桌面窗口。双版原始流为 1920×1080、H.264、50 fps、无音轨。逐帧复核原始 PTS，检查两版动作表和预演首尾，缩至 960×540 解码留图。另在内存按标称 1 倍和 0.25 倍完整调度两版，目查原速取样和慢放分解。机器繁忙，实际播放存在调度偏差，未据此声称物理屏幕播放无抖动。
- 每项按原片还原、替身动作与特效、重开工程分别判断。自动图像比较出现差异时保留异常，逐像素比对并目看出错位置。表格与图像的完整摘要列在各节，清单覆盖全部包内核验对象。

原审 output.md SHA-256 620de903fb315d38cdac6949c4e48704ac5da31791f465c075c6a3f828e03adc

## k2004 力竭倒地 · support05

work_unit_id: c1_k2004_support05_r2

结论 k2004 support05 动作=通过 美术=未审

**原作与受方特效通过。** 逐帧复玩区段 F286–340。敌方行动事件 15430 ms，首张相符刷新 F309 为 15470 ms。F313 短白点逼近，F314 的 15790 ms 只闪一次并显示 99，F319 仍在后仰，F320 的 16030 ms 切倒卧，F330 同伴反应。倒地后未再起身。全队战败红染仍留在后段，不移到李受击拍。U26 白闪、U31 卸力、U47 折膝，双版都能认出先后。原作在 F319–320 之间没有可辨的逐关节着地顺序。以下只验本次影视补间。

**前轮阻塞已解除，替身动作通过。** 观察身体而非裙边与地面的接触。前版 U55 标注落膝、U63 标注小臂着地。新版 U55 改为向前扑倒，实测右脚在地、右腿下侧仍高 49.272 mm。U57 右腿最低点到地，U60 左手接地。U63 标记为手掌撑住，左右手最低点分别为 0、0.026 mm，右腿 0.003 mm。U70 两手仍贴地，U75 右前臂降到 0.005 mm，U80 右前臂接住，U96 左手和右前臂为 0、左脚 0.007 mm。全段 97 帧都至少有一个肢体分组最低点为 0，衣摆最低 2.5 mm。画面内可见由受击后仰到向前扑、支手、伏地不再起身，未再把腾空的手臂当成已着地。衣角小面积透出暗点，留注，不影响全身预演。

**判定范围。** 指定原作形状与受击关系、替身动作、核心特效、工程复用均通过。接地值是组内最低顶点，不能推出整掌受力或真实地面反力。

**私包实测。** Assets/C1/LibraryC1/k2004/k2004.unity，返回码 0，U0–96，曲线 10 条，缺失 0。关闭核心效果成功。U55 增加步长 0.015 m 后实测位移 0.003949385 m，复位误差 0。全段手臂限位峰值 0 m，腿部伸长 0 m。Run、Sidestep、Guard、Clinch 衔接共 184 次采样，衔接手臂限位与腿部伸长均为 0。转向 42°，目标漂移 0，接触位移 0.03834405 m，姿态响应 0.0731997 m。五张实测表与发布表逐字节一致。

**校准通过。** 七张实测校准图与本版对应原图逐字节一致。

**实录及两版均播放完毕。** 制作方新增采集 strike128_c，采集 PID 42700，退出码 23。战败重置发生在目标片段之后。新工作片完整解码 232 帧，ffmpeg 进程 66692，返回码 0。
- 彩色 k2004_Wide_Composite.mp4，97 帧，片长 1.94 s，ffmpeg 进程 56912，返回码 0，实耗 6.960 s，缩放后最大 RGB 通道差 128。SHA-256 cd9bf6f2614fefc973f5250ac5df9c5098dc43cd2dc5827f358983ee46e518b6
- 灰白 k2004_Wide_White.mp4，97 帧，片长 1.94 s，ffmpeg 进程 22072，返回码 0，实耗 4.377 s，缩放后最大 RGB 通道差 0。SHA-256 fc07429c41a4a9708b3c915a1d7a4f2ee29ec40f894e878dae5233cceb2b876f

双版调度实测 1 倍 97 帧，目标 1.94 s、实耗 2.0232 s、最大偏差 91.90 ms，0.25 倍 97 帧，目标 7.76 s、实耗 7.7856 s、最大偏差 90.47 ms。

**电影美术未审。** 本次只补验工程动作，未选定任何 G 版图片。**正式 Web 未审，用户确认未审。** 替身签字不涉及真人造型批准。

### k2004 的 SHA-256 绑定

包目录 C/actions/k2004_力竭倒地/Unity/support05。固定清单 82 项逐一复核。
- k2004_support05_Unity.zip SHA-256 09048bc25f1aae33f9038ee3a5ec35a60f7a79bc054b51a01dc7e99717b23889
- SHA256SUMS SHA-256 81847725ff240fb7e60cfab7a746b84fb96201c5c72ec7261ae8534b3f2aeccd
- R/k2004_support05/冻结.md SHA-256 21a9fcb554c5c4fda8a4eef0cee20310a573c81d3037ea1e79308821a142b500
- strike128_a/frames.dat，既有 PID 51700 SHA-256 63e6007fb59adef401429a3acfc5ff6ed692112d848bbef56da92be13ec8aba6
- strike128_b/frames.dat，既有 PID 15900 SHA-256 63e6007fb59adef401429a3acfc5ff6ed692112d848bbef56da92be13ec8aba6
- strike128_c/frames.dat SHA-256 63e6007fb59adef401429a3acfc5ff6ed692112d848bbef56da92be13ec8aba6
- strike128_c/events.tsv SHA-256 e0c7a100da546def7128102c9954f24b8adbab54cb3e9966da10eb2b5bca5e46
- strike128_c/inputs.txt SHA-256 5a902dc80e9d225968d839b4ea73aed6e211a5c42b27300d77c4c76a942e4d78
- strike128_c/1.rpg SHA-256 084cbb6c664b32da1217e3a9e54f1fc716fca4f16b2067e816c278a6e9b8a5a4
- ref/strike128_c.mp4 SHA-256 3e83aa9d081bb4fe4437f94ef555a70129f1a0157015f9bbcf81aaa6eb828a4d
- ref/原作观察.md SHA-256 33c22ac43802f82e62d3f6b2f88e0d890205c97414d59b2460961a101b1cd106
- ref/修订后复玩.md SHA-256 99fde728b4384c123b20130f7d4bdaa7903d85a468cc2b852e03bc5c22697b67
- 本次 Unity 进程日志 SHA-256 60755feb658cca67410165a1c9a4e218b132fc5a24ed509c5501b2e6bc9fcda7
- 重开结果 reopen.txt SHA-256 7cab041aa5dac615bf57b81733cab9821ab9d5476a52c9387b97342aa0e48bdf
- 重开与发布 motion.tsv SHA-256 7b26642c0cb9680d68957058ab121f513785d112285e9346877ff0d8fca0af3a
- 重开与发布 ground.tsv SHA-256 13e67201f23883085681a81674b38ea8402483029af6abe7c412bc78815d3577
- 重开与发布 contacts.tsv SHA-256 85130dd14547b90e054cb3bf524b8c06c0781438ad87e19d47d805ce63cf5362
- 重开与发布 cameras.tsv SHA-256 788dae78765005ced8a54e11c795bf98687e3b46636be208dfd462285db1b82b
- 重开与发布 transition.tsv SHA-256 6bd29709f4589b35a3263fcab00f9b60b6a1a25110f7678d90d9147655b0600c
- Composite.tsv 与 White.tsv SHA-256 9c8c99e07ecbf0e514bb38f1c6588ed413ec3382d7c9e7d70b36ecf210de1bd2
- 逐帧对照.tsv SHA-256 4f26a3a7c1fa0e4915ef898e69565b7b70f0f8c824af8a78c5e1d100973308f3
- 重开与发布 Hand_Composite_0055.png SHA-256 262316a4248f9fdce9612fb74fe8cb854a2cc60320caa50e1e8ceacff03a73f6
- 重开与发布 Hero_Composite_0055.png SHA-256 affd9148d67ddc39f360a8f54e6fba221de5fb34b6f28f2ddce1b8e409630032
- 重开与发布 Side_Composite_0055.png SHA-256 bba28a9f31726549844abfd5cc734e875787ecc1d69fdc42af53ef9a19816499
- 重开与发布 Top_Composite_0055.png SHA-256 1a1946f74e8d14404c15d752bb407fbf51f6f8c8426ff89cabb0d74991107430
- 重开与发布 Wide_Body_0055.png SHA-256 a59e5dc7b643bee3b752f3186c21ff40c285e23bc5f4bc914da805b39cfe65d8
- 重开与发布 Wide_Composite_0055.png SHA-256 a59e5dc7b643bee3b752f3186c21ff40c285e23bc5f4bc914da805b39cfe65d8
- 重开与发布 Wide_White_0055.png SHA-256 2f610ba8f7d6c5b66b059a4a2d2fb267b4492a9654aa6bd0f678f76303fedde2
- angles/Back_Composite_0055.png SHA-256 aeeb2d8abf9ed0b3224e0d4e3d4cfc215dd814ce1a247529285c18d3203f682e
- angles/Contact_Composite_0055.png SHA-256 c5ba685e3dc88f22de6991c8f9bbdffd62e16ff90fb68256bf000504cbcc1f15
- angles/Face_Composite_0055.png SHA-256 617d08ddc3704f2519d385a223a158c59de2fc14078892f7043ba86840d954d8
- angles/Hero_Body_0055.png SHA-256 affd9148d67ddc39f360a8f54e6fba221de5fb34b6f28f2ddce1b8e409630032
- angles/Hero_Core_0055.png SHA-256 affd9148d67ddc39f360a8f54e6fba221de5fb34b6f28f2ddce1b8e409630032
- angles/High_Composite_0055.png SHA-256 13083bd04a0f5ce6750b75da1a6bdc94024ed3ad08a5ab9fc26affa32fc9a2be
- angles/ThreeQuarter_Composite_0055.png SHA-256 5bfc071a609a36f041a0d9ca4701ec916efbedb3a78b8bbc4dfb0b294fc5766b
- sequence/Wide_Composite_0002.png SHA-256 e754116d9a835b98727b1e664a2d27518d974ec266bd2bda79534a06fac18fd0
- sequence/Wide_Composite_0016.png SHA-256 eab0359dfee22ae49660d086bc79ffc68a2cd96fa0e3054dd51655e11614d7d9
- sequence/Wide_Composite_0023.png SHA-256 0d953a660a7139f506631bf87b62391c1b15ed88c29e2e5bf6573acf2e690c97
- sequence/Wide_Composite_0026.png SHA-256 555281f764abc66d49c302e3aa8980d562b3efd2cd0a7a7f992ab8ac95745d7e
- sequence/Wide_Composite_0031.png SHA-256 1811f60aa7f96be6f891a2ac7f54b68a81c0f16cb9a7253ed2748f7b1508d99b
- sequence/Wide_Composite_0039.png SHA-256 d30b9c37daad08bad2a4141de132a10045ad8718fdac03593db8eabcd2aabb91
- sequence/Wide_Composite_0047.png SHA-256 67ff6e8857c24f87f05d713f0cb333bd430abf52929b89959a040a69cbd16641
- sequence/Wide_Composite_0063.png SHA-256 30d525b42ffbefa151e6ddb1cd6bd046da30fca15114e16f78bafe88df02005c
- sequence/Wide_Composite_0070.png SHA-256 e791cf98f784eb99882bd31d9e83e0ac0f2a4aba3d10b436ad3cf55765b3d3d4
- sequence/Wide_Composite_0088.png SHA-256 c2ded03a66d2ba5f6b045e626d142026a32cc4fc99df5ea54482edc5113db3fd
- sequence/Wide_White_0002.png SHA-256 2a7fe21f7e116678872896492faf41bbc07338842b58a3878adae0028abf0289
- sequence/Wide_White_0016.png SHA-256 72a42035556d05a02da500ff3b2dafdd8639a9f118bf48954f1ef3dea7ae931e
- sequence/Wide_White_0023.png SHA-256 bd8c3a71ae903653ca49f3e7f9512b724dcec72d4f8e932f47ac5f27387d2a95
- sequence/Wide_White_0026.png SHA-256 9f3a9a2b50e38e7209dd2eaf1febd9825f9f8b505d3632701911ba604dc6fb47
- sequence/Wide_White_0031.png SHA-256 5e1c8141bf729babe86aae2e52a0db338e732cf5a892246f81d285af346497ec
- sequence/Wide_White_0039.png SHA-256 ebf8a6d0ef955092b51339877c888d72b58db3d9cd51afc79dd7812c3bdf5471
- sequence/Wide_White_0047.png SHA-256 f0b3b9c850a79c6f9b61924ad3b1cef09ba7cf26ca5ed08404fb3f78f9df92ab
- sequence/Wide_White_0063.png SHA-256 1888919bf36c0e465d6a10d2c991ecf69ff89bdc372da1331dfc3487104b14d3
- sequence/Wide_White_0070.png SHA-256 53f0db8a25d76a3abaf2f3d2e5a9ce8f1e09576879a221fed3c74885317f2ecb
- sequence/Wide_White_0088.png SHA-256 4dcf12b2d9bf3cf609800681f0fcc5b80d218d87fd6455faa448e1c102693d9f
- space/FieldBack_Composite_0055.png SHA-256 7382bfb8e096874eb871b90f609b500344ef462dde977952198ad09f7e660d97
- space/FieldBack_White_0055.png SHA-256 c5d159fcf5a29679c23c2c8b39e97f6f935c74e86c228bc4431f7815e02883d5
- space/FieldFront_Composite_0055.png SHA-256 15015f933423067ce7a5c986c316387bfcc6ddbe6cdac7e09c7db71a1157e24f
- space/FieldFront_White_0055.png SHA-256 22e529780d71df4eda8b5e8b4affdda89d18467d7fe16208b09c58660638a7ac
- space/FieldSide_Composite_0055.png SHA-256 47d62ec698ed7c5971c241701166511570eaa5374ad9bc2a8c5fc45ff67675a1
- space/FieldSide_White_0055.png SHA-256 480e68700564d53a8597ecd216b077ad3234fea58a7800933581b2cff1abc193
- space/FieldThree_Composite_0055.png SHA-256 f12f85ee9df344a22e750e7ec911f880050a3c6ca3ca06e7bc8686ff64935de8
- space/FieldThree_White_0055.png SHA-256 21f576245c19ea1449d6f082a1d349ad2c55644bca17ca47b14890e43c654544
- space/FieldTop_Composite_0055.png SHA-256 676db7331c523b2c5fc05cd1899dc5d86e174e34e1de79e44106f50bee7eebad
- space/FieldTop_White_0055.png SHA-256 2d526da740e3f6aed9ee6dd7765a7f417ff83128a76889acae15d417d0621d31
- 本次取证 angles.jpg SHA-256 76cec5f52e81b47313e6cdd60b61d47ff77801a22726d93a9cf11c543a9723e0
- 本次取证 baseline.json SHA-256 4ce93c73adc25946bfb99df5c0da66fd2bb2a37e9fbe0dbce596b2bc41834e95
- 本次取证 clock.jpg SHA-256 6e9dbca758a5717184df7bb8965742481ee857d4877cc0b02ab0a1019d75994a
- 本次取证 color.jpg SHA-256 4c51d3f700efc2818570f2d1ebde5be9851663f188d97ca546719ccb56bb80e8
- 本次取证 measured.tsv SHA-256 218e34902248eab91b1da79d55b5c5759bfd05b028d38533071edaa5d158ff16
- 本次取证 playback.json SHA-256 0e2f51bdb6ec2efce39fae1e16246b4d319f12a28fcdda524586e197262e0c93
- 本次取证 proof.jpg SHA-256 87930a517b4f0198789ac021639c929ebca8296aa02a6d1639b2fc3b9083e4ca
- 本次取证 replay.jpg SHA-256 148f2f6595c8a08454102cc0e25ee68f535ba335549684f6659993e4b14e02b8
- 本次取证 space.jpg SHA-256 d057e9d646b709bdf32a6db25bb09b287ce2e30849d1b29f60e953245f3ac40d
- 本次取证 verified-unity.json SHA-256 aeb3aa10d666b2c5c167b03f743f84c33553b5f9ca02898434bdb35cd14861ec
- 本次取证 white.jpg SHA-256 bc90eec8c38b9cd233c09c70cefe7fca995b55fea6e7323ee135d2111bd594c3

## k2006 退走未成 · support05

work_unit_id: c1_k2006_support05_r2

结论 k2006 support05 动作=退回 美术=未审

**前轮方向与失败姿问题已解除，原作和特效通过。** 逐帧复玩区段 F108–137。同伴先遇袭，李在 5630 ms 作出逃跑指令。F123–125 的 5670、5710、5750 ms 面朝左上，向右下连退约 (+12,+6) 像素。F126 的 5790 ms 至 F128 的 6070 ms 前，低头近膝、一手近地、后腿伸开，随后归位。并未受到新的击打。U23 到 U49 以原 Wide 的 1920×1080 画幅投影，骨盆由 (999.78,557.97) 移到 (1210.91,807.58)，即 (+211.13,+249.61) 像素。横向错误已纠正，纵向还包括折身下降。U45 与 U51 左手最低点相对地面分别为 1.051、0.678 mm。U51 骨盆高 0.37087 m，U58 起身，U66 接近原位，U81 回到 U0。原片约 280 ms 的低势，以 U43–53 约 220 ms 的俯身段表现，其中手最靠近地面的时段更短。没有额外光效、遮挡者或成功逃脱。原作观察中残留的向下冲旧文字已反馈，复读时已同步为面朝敌方后退。

**本轮主要问题，替身退回。** U38 开始出现深色裤腿穿出上衣，U42–54 失败姿期间能看到左肘与前腿在同一位置互相穿过。U51 的正面 Contact 见左前臂从衣面中间穿出，手腕与上臂被衣片截断。Hand、Side、Hero、Wide 可见膝前露出白袖，衣摆外出现横向大腿。两版和本轮重开图复现。落手与前腿的关系正是本动作的识别点，已超出衣摆小瑕疵。

**排除机位遮挡的独立反证。** 用本轮私包 k2006.anim 的曲线、Consequence.cs、Limbs.cs、Workshop.cs 中的关节长度和弯曲方向，结合实测骨盆、左踝、左肘、左腕重建左肩与左膝。求上、下臂与大腿、小腿有限线段间的最短距离。复算骨盆平面、左踝平面和左肘与实测的最大差约 0.037 mm。U51 左上臂从肩向肘 83.63% 处，与左小腿从膝向踝 31.55% 处，轴线仅相距 12.847 mm。U54 最近距离降到 8.663 mm。两处袖管、腿部横截面半径各约 70–80 mm。轴距不等于网格穿入深度，但结合多角度可确认几何冲突。见 joint_check.tsv 和复算左膝与左臂.py。

**修订建议。** 保持已恢复的右下后退和近地停留。先重新安排前膝、左肩、左肘与手腕的外侧通道，给膝与上臂留出独立空间，再按新轨迹调整衣摆。重点复验 U38–57 的 Contact、Side、Hand 与两版 Wide。U40–45 手臂到达限制最大约 22.38 mm。U30、55、56 观察到短暂离地，八个肢体分组的最低点分别是 3.434、1.600、24.370 mm。后撤换步和起身可有短暂腾空，这些数据作修订提示，不单独构成另一项退回。工程可复用通过。

**私包实测。** Assets/C1/LibraryC1/k2006/k2006.unity，返回码 0，U0–81，曲线 12 条，缺失 0。关闭核心效果成功。U51 增加步长 0.015 m 后实测位移 0.01440934 m，复位误差 0。全段手臂限位峰值 0.02237952 m，腿部伸长 0 m。Run、Sidestep、Guard、Clinch 衔接共 184 次采样，衔接手臂限位与腿部伸长均为 0。转向 42°，目标漂移 0，接触位移 0.03637581 m，姿态响应 0.07417399 m。五张实测表与发布表逐字节一致。

**校准例外。** 七图中五图逐字节一致。checkproof 在 Hero 的 (1008,804) 因通道差 27/255 报错，另逐图检查确认 Side 的 (1072,730) 差 7/255。两张各 1 个像素，已目看差异裁图。实际冲突在两版成片及其他逐字节匹配图中均可复现，与这两处像素差无关。

**实录及两版均播放完毕。** 制作方新增采集 flee128_c，采集 PID 38320，退出码 23。战败重置发生在目标片段之后。新工作片完整解码 100 帧，ffmpeg 进程 41712，返回码 0。
- 彩色 k2006_Wide_Composite.mp4，82 帧，片长 1.64 s，ffmpeg 进程 73688，返回码 0，实耗 6.816 s，缩放后最大 RGB 通道差 118。SHA-256 f4f2db536c7c6c088bcebbeec9b406bbcc7376a60a0a7fdcdca763bca79814df
- 灰白 k2006_Wide_White.mp4，82 帧，片长 1.64 s，ffmpeg 进程 69528，返回码 0，实耗 6.202 s，缩放后最大 RGB 通道差 0。SHA-256 02d54a894841fb679345c94a8757b471f3ecf967f17d9b8e895720d44a53c61f

双版调度实测 1 倍 82 帧，目标 1.64 s、实耗 1.6617 s、最大偏差 116.34 ms，0.25 倍 82 帧，目标 6.56 s、实耗 6.5605 s、最大偏差 193.25 ms。

**电影美术未审。** 本次只补验工程动作，未选定任何 G 版图片。**正式 Web 未审，用户确认未审。** 替身签字不涉及真人造型批准。

### k2006 的 SHA-256 绑定

包目录 C/actions/k2006_退走未成/Unity/support05。固定清单 80 项逐一复核。
- k2006_support05_Unity.zip SHA-256 df01d396324c017be24ceded2b15c433fd3bb19c35348d037d2ee4473119c7fb
- SHA256SUMS SHA-256 b23f93bdac9a274dfd4fd21f9e99dd736161c3e55461dda107ce2bf038e05033
- R/k2006_support05/冻结.md SHA-256 1c746a308e1e48f366c4193c2d351790132f944e2d04b28ebcdc4d79950abde8
- flee128_a/frames.dat，既有 PID 61380 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- flee128_b/frames.dat，既有 PID 58612 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- flee128_c/frames.dat SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- flee128_c/events.tsv SHA-256 d484492e937ac138eba70a957b44b3637fb2a00a061e8c3bc6bad28ca346be0c
- flee128_c/inputs.txt SHA-256 fec8f85862b669bcdcdfbaa93276d780434e1ff213d9bad6d5e5359a8905d9ea
- flee128_c/1.rpg SHA-256 084cbb6c664b32da1217e3a9e54f1fc716fca4f16b2067e816c278a6e9b8a5a4
- ref/flee128_c.mp4 SHA-256 10eb3816a7e69d80046b98e02851fef771754d167887384d92af13d93408cf30
- ref/原作观察.md SHA-256 10139c15b76eae7a6c2f1783f3e5c1fd13dc4bc8c19d48bba9d1d08f8bccf782
- ref/修订后复玩.md SHA-256 9cba1ee382445d35ea674d5861155a726304afa9ade69d795eafe4a8ab5bd51f
- 本次 Unity 进程日志 SHA-256 8a999164e1db7d144115a25477a3c4b9b2ae3d866741497565265daa78c7f49d
- 重开结果 reopen.txt SHA-256 3acf5ad914161c8c0cd851fa1df898c01c1f256ae61a350a3d1d41c1d4bd5d7e
- 重开与发布 motion.tsv SHA-256 77d1a89a03b57be403822c0882fbf33e605ea898d03dedf5a8f4f05f40b6dec7
- 重开与发布 ground.tsv SHA-256 7cff255c878184e62de47a9c1237c75a6a8437bdcccbda30cadb587facf37f0e
- 重开与发布 contacts.tsv SHA-256 bc967ffd661cc482c9618fba9905f0cd0e8c57b1a8b9cb1743922b78f031286c
- 重开与发布 cameras.tsv SHA-256 6956b03531bd843342407308dc98055a3ff890acfdd406614099182109e6fef9
- 重开与发布 transition.tsv SHA-256 d9816bf64bf3242637c32855df4d89ba8ef5b5dc6e8eecabad8eae6dc4c4d1cc
- Composite.tsv 与 White.tsv SHA-256 2a3789892b934bdc0a16816b74d447e502bb44a95656335acf0d377468604a2d
- 逐帧对照.tsv SHA-256 60bf12d969cacb0281d53849e710ef5b68eb2f9e1b212c70bd99ce52436ed626
- 重开与发布 Hand_Composite_0051.png SHA-256 f3883e0af3bbf6c8503b0c66ac226e1126fab7f2134a74483e861ff19a579659
- 重开 Hero_Composite_0051.png SHA-256 bb6bac31fcd2021273a17fe280a46f53fe23a58f82b2a123968d1badf9f732dd
- 发布 Hero_Composite_0051.png SHA-256 01c4426ec92c7e8d71128f0c12e9edde5d9db9b7cf1fba83fd1d674b4279b169
- 重开 Side_Composite_0051.png SHA-256 9f2ba05c80349d41320ef59b1401485cac5b17a8f86bcb89d50384eb27c06f3a
- 发布 Side_Composite_0051.png SHA-256 10f3d0d7e1844905a311dbfebe7294d6062718e34f9c2e5993b35ca638521b89
- 重开与发布 Top_Composite_0051.png SHA-256 a4dea64dd10ce84c98230fc9698dbf869148027eede2328dde77455c7dc46fd4
- 重开与发布 Wide_Body_0051.png SHA-256 afb348ca0d595952400679dfa6b2e22b08b9b2170420fe4b90d3948027340776
- 重开与发布 Wide_Composite_0051.png SHA-256 afb348ca0d595952400679dfa6b2e22b08b9b2170420fe4b90d3948027340776
- 重开与发布 Wide_White_0051.png SHA-256 cd5c0b5b9bf607296cf8e4bf3b585efce726a3c802faf39a323af27e6f2df4f7
- angles/Back_Composite_0051.png SHA-256 40d1e399536d7db81be2d79bb75f15c35e3e88a20d910c29165a918aded03eb6
- angles/Contact_Composite_0051.png SHA-256 f8865f762687e353c499c08e8681ff284cf29115b2699cb273fe12bec0bf697d
- angles/Face_Composite_0051.png SHA-256 b41cb6881c48689900f03d3143a0669ad387db92b01cf5d2b881fdc537a58e47
- angles/Hero_Body_0051.png SHA-256 01c4426ec92c7e8d71128f0c12e9edde5d9db9b7cf1fba83fd1d674b4279b169
- angles/Hero_Core_0051.png SHA-256 01c4426ec92c7e8d71128f0c12e9edde5d9db9b7cf1fba83fd1d674b4279b169
- angles/High_Composite_0051.png SHA-256 2ffeae34fc496ccf69337bd00856c35617fb09473941af0a83bb3b263dc2df63
- angles/ThreeQuarter_Composite_0051.png SHA-256 e4e8471ac8cc8455fe74c81ca97a22a14e26d7c475db1dc88b42414d38e31270
- sequence/Wide_Composite_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Composite_0013.png SHA-256 6e54b2c56f70b220bedacae6c48438c4b7d09c7dbf77e4bb8a5694a37d1e67bd
- sequence/Wide_Composite_0023.png SHA-256 daeda88bc86528fa12d2c2220137100bb70ac61756c1cd0a24f231c9e7f5048a
- sequence/Wide_Composite_0032.png SHA-256 2c11ac7f94cdaffa0acf52b0e46d75568ab5437d4a0424487481b36d3aa4339c
- sequence/Wide_Composite_0039.png SHA-256 76d89446a795e37f996552be910f63224930197dfe4060b7dbf3c3b7402ea239
- sequence/Wide_Composite_0045.png SHA-256 fbc5329e08a023e7c9635979eaf3021b310dc8e21e764181b31b5e9947522f40
- sequence/Wide_Composite_0058.png SHA-256 5c51f1ece0c17fd69427c25a153063d62679799127dc430c3707d1415231337f
- sequence/Wide_Composite_0066.png SHA-256 394be2fba317da8c8647b0cdc13cffdc41768cd070e993b0a041d2c93ff4c189
- sequence/Wide_Composite_0074.png SHA-256 edede7b0b1fb7045ef2e52091a6e2a2ae08ec37c55d72e64a997c0df47a9f746
- sequence/Wide_White_0002.png SHA-256 8a69e3d83c278f5220891012bdd968bea9d9d7ab4c26e3396cf9956bc4c42980
- sequence/Wide_White_0013.png SHA-256 3ff4462491ac400b66fee9920b5576fbe95fb019a14179287bfe74044c2a4efe
- sequence/Wide_White_0023.png SHA-256 50b5049353b5ca5cca89e4fb435c1e1f7ce2aff87d341295d8ac090728341b45
- sequence/Wide_White_0032.png SHA-256 d40a4496eab00d5545969745665a679478d9339feca73d2a0f10999d71d38682
- sequence/Wide_White_0039.png SHA-256 2052c9d44a40d81b4c2de4be2d63918e4abdeda2e30216a5d2777d7556b7a2f9
- sequence/Wide_White_0045.png SHA-256 c854acef770ba2d2565e165444ab8302975a6b9b6d278cc81ff9a24359b89c89
- sequence/Wide_White_0058.png SHA-256 ae7041daa6bdc2869eebd110be10a7abf7d00225c5dd72c7638bdd86b578dfe7
- sequence/Wide_White_0066.png SHA-256 765f3e37330319da431422873c9d078cb5cb6c683c7eff7cce6a1301c81961db
- sequence/Wide_White_0074.png SHA-256 a40c5128ce4461a4d499634286b9543924aab141ca2b601a378bc62d2646a726
- space/FieldBack_Composite_0051.png SHA-256 f51e803d52a6445494d0f2eda2c294cd188e5076e403a3964aa12be6908b18ce
- space/FieldBack_White_0051.png SHA-256 7f6539aa4210032ea463f83ee1bc651a0ecc95e5df2a4e346062fd7b97875088
- space/FieldFront_Composite_0051.png SHA-256 161a406f3972d429db5141aee34de91586054984780ac14bbf4b9939d942c9cc
- space/FieldFront_White_0051.png SHA-256 0077bd0aa92c8b2c75afcc5f4be99f376bdb1c1589ef5ee09c6a9c5014af0d0f
- space/FieldSide_Composite_0051.png SHA-256 e3b8f929ee9c02cad599627b20f96d8f2aaafeb92b469cc75db1c63bf1257387
- space/FieldSide_White_0051.png SHA-256 a55a711e6372c9074d3a1f3080286af19f919ebddad86c78c15283170a220b71
- space/FieldThree_Composite_0051.png SHA-256 764fda87e182886101c4e93d0138cde148007a2c4bdeeef50727349ae4a9062d
- space/FieldThree_White_0051.png SHA-256 abea765b4b3a9268173101b4f43017a25ebb9d08a7f65d19dc104453725fe5f2
- space/FieldTop_Composite_0051.png SHA-256 e157110639abe581ef42351904c6be4dbbcbe80d1075b2c627ec3d7b66c9b560
- space/FieldTop_White_0051.png SHA-256 73502c4e39ab6a9849015f3abe57255f70fad35ecdf53eaf66e1268fd4488a08
- 本次取证 angles.jpg SHA-256 30df1a330c4cd6eee03d1badf2f1f386ec7c1ab5f30c4eadddaed260a91b526b
- 本次取证 Back.jpg SHA-256 727990f806a09ad690e7aa97d0da439476db556a31e744c0f3749db75f0f6dc3
- 本次取证 baseline.json SHA-256 91e0f618a80f0cbdd7362ba64ce6c23be655c19ba2897a21bf87db0520e98977
- 本次取证 check_run.json SHA-256 9e546c64eabd345cf988fd249b04a46b1f3f4246c9d6aeda320a0326b6e8e900
- 本次取证 clock.jpg SHA-256 b2bc0ca148d8f5b069e237b66b5a821fc88bc57f07b9f9a3eadce8d8e6b06772
- 本次取证 color.jpg SHA-256 cabada37b6dd5de3294515297883a122edbe8b754ee180e2a55eb041338673a3
- 本次取证 Contact.jpg SHA-256 7aeed7febee005b6788306fa37be1634c04d1e0f81141b229076c03fa04d5438
- 本次取证 differences.jpg SHA-256 8aba6772a23110b732f4bc773663270e1b2b6fb8cabd892ed7197c661ceec645
- 本次取证 Hand.jpg SHA-256 b98bad9110a5e2638225c6ef91eecaa408f312c5f3c363c7d282a66c2222b291
- 本次取证 Hero.jpg SHA-256 8b917628b19c52e7e1046a5550dd55cfd5ead7eb2bb41b4deefd6ca6cb051427
- 本次取证 joint_check.tsv SHA-256 7e04f79807476c8f9e7308a33f31f6c7d9dea94ef3d5e9d83e3873754529e537
- 本次取证 measured.tsv SHA-256 c88d4f9d2cc43be5cb398c66d4f390191969b7cb9d0a6735d8409e6fca536dd5
- 本次取证 playback.json SHA-256 22b073f688fc4f666db477433e0122fc918a1c7fc29dff33b2d412e60ebf05e1
- 本次取证 proof.jpg SHA-256 db73019ddb84cec45469186104a0584203027cec4c83b41fc12cab94a9998fe4
- 本次取证 replay.jpg SHA-256 ca728e14406d10e7ed9222e00e020b484e318536b99a94b038bd070237646316
- 本次取证 Side.jpg SHA-256 783de77b1cd300ad209286aee48032ad7abb528dbddb93a2519676aba9876086
- 本次取证 space.jpg SHA-256 4f04151e10c6f149ccb320f8b8cbc0ee66d930127f45b023a7228e3d6393f03b
- 本次取证 ThreeQuarter.jpg SHA-256 6aaad135908ca40c7826a9ce986ed46bf4d81d458257cafc18691aec103413ec
- 本次取证 Top.jpg SHA-256 7a0e26eed4848f61bbc8e1334ff680dea19b4da2ebf9c56f546ce76b0f1ec475
- 本次取证 verified-unity.json SHA-256 e44768699b2b7b1abb5d069c60e633af26a575ce0a1f83d501a668e3f561d116
- 本次取证 white.jpg SHA-256 9381a6a9c4c2bea012a58d00add3244b07ab8b46464dd4022c64d75456f8594f
- 本次取证 Wide.jpg SHA-256 9f7f06868dbe8e2f2e1eede94c88ddf674abc975f23829bc0507a23ac778e1de
- 本次取证 复算左膝与左臂.py SHA-256 2e60d27d56406b6ed67e97657f8695a38b08921647999984cc402c491f9fdc05

## k2007 战后收势 · support05

work_unit_id: c1_k2007_support05_r2

结论 k2007 support05 动作=通过 美术=未审

**原作与特效通过。** 逐帧复玩区段 F410–468。F452、453、454 同为 13988 ms，残影褪去后短暂露出站姿，随即被经验 126、钱 200 的结算窗遮住。F455 的 15088 ms 转到林月如防御提升 2，F456 的 16188 ms 开始离场。原片不支持新增庆祝挥剑、起跳或第二次攻击。U28 站稳、U43 出气、U54 侧视、U62 松肩至 U81 的低调收束可用。侧视和呼吸是影视补间，未将遮挡后的手势当作可见原作事实。


**前轮阻塞已解除，替身动作与工程复用通过。** 额外在同一私包实开 Body，宽度 1440。U43、54、62、71、80、81 分别检查 Face、Side、ThreeQuarter、Back，24 张。U43 双手在腰前，U54 双掌下落时仍看得见手指，U62 开始正面可见手与短衣外缘间隙。到 U71、80、81 近侧左手指节完整，前后机位能看清两手落在裙身两侧。侧面远手部分被衣身正常遮挡，多角度未重现只剩掌根的旧问题。彩版、灰白版动作一致，双脚最低点 82 帧均为 0。U43、62、81 左手最低点依次为 0.780671、0.660989、0.641860 m，右手依次为 0.825367、0.682746、0.656546 m。手指可读性的依据是逐帧图与多机位，离地高度只用来复核下降时机。

**私包实测。** Assets/C1/LibraryC1/k2007/k2007.unity，返回码 0，U0–81，曲线 7 条，缺失 0。关闭核心效果成功。U43 增加步长 0.015 m 后实测位移 0.007805364 m，复位误差 0。全段手臂限位峰值 0 m，腿部伸长 0 m。Run、Sidestep、Guard、Clinch 衔接共 184 次采样，衔接手臂限位与腿部伸长均为 0。转向 42°，目标漂移 0，接触位移 0.01029172 m，姿态响应 0.02035388 m。五张实测表与发布表逐字节一致。

**校准通过。** 七张实测校准图与本版对应原图逐字节一致。

**实录及两版均播放完毕。** 制作方新增采集 victory128_c，采集 PID 62004，退出码 0。新工作片完整解码 151 帧，ffmpeg 进程 42452，返回码 0。
- 彩色 k2007_Wide_Composite.mp4，82 帧，片长 1.64 s，ffmpeg 进程 46876，返回码 0，实耗 4.670 s，缩放后最大 RGB 通道差 115。SHA-256 612cbc8b9168315ba1707ba9c82d5c0b3d900a97b8168dfe1c3de07b102902af
- 灰白 k2007_Wide_White.mp4，82 帧，片长 1.64 s，ffmpeg 进程 26288，返回码 0，实耗 4.028 s，缩放后最大 RGB 通道差 0。SHA-256 2fd5a7b372a43441d33c786aa7cd29581a3c5ea739140fb4984bcbcdeb7e3b1e

双版调度实测 1 倍 82 帧，目标 1.64 s、实耗 1.6817 s、最大偏差 67.63 ms，0.25 倍 82 帧，目标 6.56 s、实耗 6.5676 s、最大偏差 121.47 ms。

**电影美术未审。** 本次只补验工程动作，未选定任何 G 版图片。**正式 Web 未审，用户确认未审。** 替身签字不涉及真人造型批准。

### k2007 的 SHA-256 绑定

包目录 C/actions/k2007_战后收势/Unity/support05。固定清单 74 项逐一复核。
- k2007_support05_Unity.zip SHA-256 d618191b847f66a1ee9431d4ebd7e231f5de1e1bc0210a56b2901c9b471988c2
- SHA256SUMS SHA-256 4d9ee85e7ef1001c8a9c1103c07b07b9e371acb3bb1900bc32d427af6b121a7a
- R/k2007_support05/冻结.md SHA-256 e987e5a70f22d1d7360794f2381fb6c8bc98eea3cc94cb631cdb7998e4e56dd1
- fu_win/frames.dat，既有 PID 65056 SHA-256 351469c71a8f52743972f853691c01a00191d5a32d247ee03d827726e2ac2811
- victory128_b/frames.dat，既有 PID 68384 SHA-256 351469c71a8f52743972f853691c01a00191d5a32d247ee03d827726e2ac2811
- victory128_c/frames.dat SHA-256 351469c71a8f52743972f853691c01a00191d5a32d247ee03d827726e2ac2811
- victory128_c/events.tsv SHA-256 3f692627bc6509a4037f46cbbaff35e44deb713f173d55dc498f7686023b0f3d
- victory128_c/inputs.txt SHA-256 14c8e5712e92d5ba54bcf3fce3e8069405e53ba80346123470e1715bde6fa478
- victory128_c/1.rpg SHA-256 084cbb6c664b32da1217e3a9e54f1fc716fca4f16b2067e816c278a6e9b8a5a4
- ref/victory128_c.mp4 SHA-256 a61e324f1a3483bc8643b6622f563551c3f35fd0109ff7c7a6cfd5c7bf4768dc
- ref/原作观察.md SHA-256 912ff9deab3257d5f61651e03c7880f8dde766e815a1591874d10cc1d0daaa41
- ref/修订后复玩.md SHA-256 3bb8b01b9bddf3a431a9e7e80a7784eb223462f40244f33df75936e56ed7a0a2
- 本次 Unity 进程日志 SHA-256 5dcdc31cb237031d9b916eb5edd443af7be62608f30cea1c058d67c5182be55c
- 重开结果 reopen.txt SHA-256 3b9ef23b7dd981c7a8b5c3d9b072840b5b6d6a3b4f72db1e192827fe43a65ab3
- 重开与发布 motion.tsv SHA-256 4ca74a2d3181ebdfbf01c4deb11127a8119416b85c1895559c271d2c27c434f3
- 重开与发布 ground.tsv SHA-256 ed7a5675cb684fbb1b2a332cb32ca68c4d7c829d81b20a8d5ae1b4e611e6b7f7
- 重开与发布 contacts.tsv SHA-256 2f629ef74f51109a9ffb9fd2796cd6544b03094061776796f5b4c16de76cbfa0
- 重开与发布 cameras.tsv SHA-256 8f73d904b3039d95b95cdb1a8e7f9247602898160d0b7c8accf283b39676a603
- 重开与发布 transition.tsv SHA-256 11b84355c39ed7f08dcea2a8c9916590c9ae7ee41075403254dbe19e1e534c2e
- Composite.tsv 与 White.tsv SHA-256 ef64ba401494828127bab1dc6ec2adf8bd4a00085d7f50be5e15bf906296f916
- 逐帧对照.tsv SHA-256 ea8f6586341cfd48932417b8700a67ec7a6ac309f396c067c1b721d7020a3799
- 重开与发布 Hand_Composite_0043.png SHA-256 faa0a12a21f80e052e2e6796d8f4b4df72c77624f8ece1d26ec70487e34e205b
- 重开与发布 Hero_Composite_0043.png SHA-256 1599a6ffa31be6368f818bc1a52b3e828f5d42279aaa092b13743b314a637a91
- 重开与发布 Side_Composite_0043.png SHA-256 32b994e391ac85c851d8b8a4a77db58ee4fc0e93692b3048a76c4afe8f5ca1be
- 重开与发布 Top_Composite_0043.png SHA-256 c8d8e665e59d1c8e97a8b1b0382d782c21c7243465ee75825de3804d21f1354a
- 重开与发布 Wide_Body_0043.png SHA-256 975c8528819ac82581aa6ed743487669b619689dcebedb060a6d3a9e9c082504
- 重开与发布 Wide_Composite_0043.png SHA-256 975c8528819ac82581aa6ed743487669b619689dcebedb060a6d3a9e9c082504
- 重开与发布 Wide_White_0043.png SHA-256 8e252b3592e79244a81965c7fd432a73819216c9e29ecf8a3b24d62e29ccc2aa
- angles/Back_Composite_0043.png SHA-256 bb9e43a723905e916abcaf45cfd02771d15cd286c31cdf36ce80a55c2b9a4792
- angles/Contact_Composite_0043.png SHA-256 022af4c4c1c30c4e55b520efa5c6fe8a90c2729ec28f131d7410d04e904341c5
- angles/Face_Composite_0043.png SHA-256 de6210deeab2e0f1fa9322fd64b2969c4cb2c9e33453a7026023fb8c4d9709ad
- angles/Hero_Body_0043.png SHA-256 1599a6ffa31be6368f818bc1a52b3e828f5d42279aaa092b13743b314a637a91
- angles/Hero_Core_0043.png SHA-256 1599a6ffa31be6368f818bc1a52b3e828f5d42279aaa092b13743b314a637a91
- angles/High_Composite_0043.png SHA-256 e8528e38bc8039c599c8b986232fc874d794a4aaa2f5b16a1b66d69468a77487
- angles/ThreeQuarter_Composite_0043.png SHA-256 4c63474042325fff1a53b3a92bf77379e0aa036e37488ef640e08b672124333c
- sequence/Wide_Composite_0001.png SHA-256 a447309d3de427a14e498e13d3759a5b64c20471be17cbb3cb010d4c5ace5705
- sequence/Wide_Composite_0010.png SHA-256 409015057baed18ff6b4eb1aa3bebb6751ebe72606f7c80d8090ead3feb9a66b
- sequence/Wide_Composite_0020.png SHA-256 e189c48be638710da7714da47c9c72ebb7fa00f3bdcee90b81321f93b216d1b2
- sequence/Wide_Composite_0028.png SHA-256 3a058df3ce842dcde42de506a35a869d5a458814f56a39c34338bf6b241c41a1
- sequence/Wide_Composite_0034.png SHA-256 4a4ff910701f1bb4819b61615706ff19fa6e5870f25c3120eadcbe2709a85ab1
- sequence/Wide_Composite_0054.png SHA-256 5bad2c255039be1ead5a4c36ed68c2853c9243c92f198b927113e27aedd83cb8
- sequence/Wide_Composite_0062.png SHA-256 abd6b8d11bca079400d896a5b509d5d4fd3ee125ccd48b9afde37532df9a15d7
- sequence/Wide_Composite_0080.png SHA-256 105a314cc15542cafdc33c37e883934bf03333ac0677de186da0a0db6496a2fa
- sequence/Wide_White_0001.png SHA-256 0361104d3a7100af1f0ca498321c5a2aa0f6906ece887a61bfe7503d3516963a
- sequence/Wide_White_0010.png SHA-256 30e603bd33ef69eb4c49600dc98f251225317027be10febfd18ae99c59a40a79
- sequence/Wide_White_0020.png SHA-256 148bb57ba6d350bf14ab3c01929bcf3ab599ea2564206d49022beca25d8b0ee6
- sequence/Wide_White_0028.png SHA-256 fa0c4921913832950d5f2de3b49e09378f6fddac85f4b5bd6e25fa90eeaa0335
- sequence/Wide_White_0034.png SHA-256 89013a062e3e92b5d12a24fcdbe69e3cc50cf2379de4177653e18bea21440a47
- sequence/Wide_White_0054.png SHA-256 7048b518431ea274f3edaa65ab88daf5ec10724eb9d753329e68469b3f98c5f8
- sequence/Wide_White_0062.png SHA-256 342dbc7fa179822783373b11d1571c30ea95547fedc5af00d466abf3a2f728b0
- sequence/Wide_White_0080.png SHA-256 718dc2a36ec4037f85650a111439ebf34a8bb9cb0e5a47dc3f582b58c2b678ae
- space/FieldBack_Composite_0043.png SHA-256 24daf0dc447d510aece7df99ac55e58a818cd9400b9c3fd16da064d5648748c9
- space/FieldBack_White_0043.png SHA-256 f9cdaa6c27356e03931c8bdcba99d7da431e9b06e0f2dc4b73db37020fcf6b4d
- space/FieldFront_Composite_0043.png SHA-256 1ccbd89a39198f3cef3e4c0e151231f80c1bf7f7626733159137aec1e00de688
- space/FieldFront_White_0043.png SHA-256 da1fea0fb46047d59bacf3189c7c9006d0ecc57ab08f96e3859ffdfd611bf153
- space/FieldSide_Composite_0043.png SHA-256 8fbdc5d87cdd0f879425fabd46e5d3dccc658f9924d5fcb35f85a46bacab94db
- space/FieldSide_White_0043.png SHA-256 dd9e79aeff5aab110ae77ea42c074d32557266f1613e5fa70ee6913118aa4f87
- space/FieldThree_Composite_0043.png SHA-256 dab519760874ebf7fcf2a159b85bc2007099ea03c93d35b758d3d06f715c2a8f
- space/FieldThree_White_0043.png SHA-256 ff904247032446d5b2b5956e5a05630e111b96c649930e22293e683a66bbeaf7
- space/FieldTop_Composite_0043.png SHA-256 4dc4e044406b652a7c4d5f652ace4e8f7626927b89cdcd8303aeb4d3c30c3cd9
- space/FieldTop_White_0043.png SHA-256 15c12434c2433ddac8906944250fae94ea6a10297f0dd67ee13efb76fd6a8b69
- 补开进程日志 SHA-256 ce9e79e2128628d97c959652e881617b8f09b6d2b56dfb082fff833ccc939243
- 补开 Back_43.png SHA-256 c0cd8c23b032ad6565b2d464133866df7380ee64645b379312bf0a5de5577857
- 补开 Back_54.png SHA-256 45e44ddb7d2cbe72ae6ba3045f75e7037474fd65155f779a7442e49c9f417f5a
- 补开 Back_62.png SHA-256 be2538d0a9e37d0787ba14d6d19b9a5e2245f3a33c0f404ec3b49b95d66a7fd4
- 补开 Back_71.png SHA-256 77e3c230720edf3695d68905f0b7c171964372add3937ddb597a1a8ee86c5c0b
- 补开 Back_80.png SHA-256 12cd885eb54684201757652e07119a1523d43ad5a209a6b0994bb38150291ffa
- 补开 Back_81.png SHA-256 1a58441a1f8213d5bd3a4e41bcfe85dd6996918080942288f5ff13c61b7a98cd
- 补开 Face_43.png SHA-256 e24a2333a9cafc50f0a5421d54d6ccb3c465e7ffc68d93661804386e90f66778
- 补开 Face_54.png SHA-256 3bb08bc9a57479bae3d7d7c9b2b17b8102de4e2ab8a60567b2ce7278b9da9242
- 补开 Face_62.png SHA-256 b38ec9e3be834bb89b3a2a803c18a0b6c2cd798e3960b8b2be6dc60a2cecb62d
- 补开 Face_71.png SHA-256 1f0eb1f4df9323a2983b513de382de2bfb579c3f31481ea90b846289fbbd7a1e
- 补开 Face_80.png SHA-256 c2e5ec9c4ae838625d51fa0a848f6b0665cc6e45206b8b449df0ff6a6ad213e8
- 补开 Face_81.png SHA-256 dfc0b92b5da604ac96e117e4a65fe04deb757593f58bc838799970c66b1896a2
- 补开 Side_43.png SHA-256 4afa5498e8ec3595e509e3d0476c16a418e471ee1446990f6f4bebb62066e3ce
- 补开 Side_54.png SHA-256 368dafce4d758d48c70cd24d872dd2ecba4c68830453bcec686e62edbb7e97fd
- 补开 Side_62.png SHA-256 02393b93829c7fdd67887a78d4414de710568ce941619261e3ed885e18347bb3
- 补开 Side_71.png SHA-256 1a21a613ee12df484f2dae0e59d929163c5d14daae5232c235352278d8ce0892
- 补开 Side_80.png SHA-256 0443d7ada7dcf02707e931c18ac2dd6e6f4e352ff3c3b1621aef24ac2d5616d9
- 补开 Side_81.png SHA-256 47e03dacbd214035e00fb20a655272f58230e9cd54394ed1d0f90b96db383552
- 补开 ThreeQuarter_43.png SHA-256 0ffd95fcfa4eade6a48e943063aa2ac372b6bb3a91e632a8022e1fd4ab0257a7
- 补开 ThreeQuarter_54.png SHA-256 31da9b2d44cf53aaf1f98b603518d92f67fce5b07e500dd114aa7f5b8d6c8859
- 补开 ThreeQuarter_62.png SHA-256 e0b8c0fb0ce68d930ce89f6656c6dcc00366769fc90ecab400eb0f0f4521d625
- 补开 ThreeQuarter_71.png SHA-256 2b0a7f9a98990b6d01e84d52d020809165698be7c42046cd3aa7f995b57c5147
- 补开 ThreeQuarter_80.png SHA-256 00b34de3c5f9e84a4217e29d335ccd2ce6ce1951073d0dc983ff0635c70202ae
- 补开 ThreeQuarter_81.png SHA-256 87d97a4422f24615adf5a4fa4071f245f170952b082cfcc2be92a9e33dd2ae42
- 本次取证 angles.jpg SHA-256 a7f289efdf2a2935585040d18a3eeb944c58a43c4ee6e242c7c46d14aaf52727
- 本次取证 baseline.json SHA-256 ae88cc17a2b82b37001fe1a205bf1f2ad8a0995f806153754afb67d867e59dd1
- 本次取证 check_run.json SHA-256 0aaa6e74434a99bd827ad85da028a1b0d886cfaf2d2187ec311f538e0f97d4f3
- 本次取证 clock.jpg SHA-256 32ad270df2787cbc2a3b8b890e5a192c4bef81cd49557a2fe0afc56678659085
- 本次取证 color.jpg SHA-256 dd185d5b9880cd71c0af59965e58e3c16da43a06c46cc8e6c1c6938e075c13ec
- 本次取证 measured.tsv SHA-256 8a066932103043e9a5b1214a902430eba31a2edddc322b42ea7a53ea41e0f413
- 本次取证 playback.json SHA-256 5f8c2d51826d8847114b966bfbff78ba240f254ee62ac64f506e929bee0530a8
- 本次取证 proof.jpg SHA-256 efdeb72e214c73e169046c954083644ac85187f86645013838f62d00392fed7d
- 本次取证 replay.jpg SHA-256 31b2ece68951714ad9005603f2869d3d7bffc83c82ed8fa45a70d76ae77ba18c
- 本次取证 scrub.jpg SHA-256 a8c1dd82fb48f15e957ee5733ecb93a886f353505de9edc2f459c4be1b3a5ebd
- 本次取证 scrub_run.json SHA-256 b7cd1046c3325ffdfa5df82a40962e47bd054870e249785a060af737a522efa4
- 本次取证 space.jpg SHA-256 b07012052dcc74edfdd853050db73852997bb08f0fa44b7b3ad42e624337d2cd
- 本次取证 verified-unity.json SHA-256 0e825892805b94deb109da082dcafa24107a1683a936e96bb7890cb7bac889cc
- 本次取证 white.jpg SHA-256 8126d75085054ed673258c649d191c5f3f356713eeaeec6dc182f95e12fecc02

独立审查人 floor128，签署于 2026-12-29T16:43:14.172978+00:00。本次签字只绑定列出的 support05 私包。
