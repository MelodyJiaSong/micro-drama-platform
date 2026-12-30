---
worker_id: trail128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k1005_hand05_r1
status: complete
blockers:
  - "k1007 trail04 黄纸穿臂"
  - "k1017 trail04 双人出画先后及出口不符"
  - "四项电影图组均缺阶段及角度"
confidence: high
---

# 李逍遥四招独立复审

本次审查结束。动作通过两项，退回两项。四招各有同版 g01 一张，无完整电影图组，整组均未审。审查只覆盖以下 SHA-256 绑定的交付。未操作共享工程、浏览器和其他会话窗口。未确认演员身份、合击、正式出片或人工批准。

以角色目录 ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥 为根。证据根为 _internal/performance/reviews/trail128，原片根为 _internal/performance/takes。先读 22 包既有实机原片与按键，顺序解码至底，按独立时间窗核原画、复现包及异型分支，四份记录全部冻结后才开作者资料和工程。本轮沿用指定基线，未另启游戏，不把原 PID 算作新复玩。F 为原片绝对刷新序号，F0 为本次技能事件基准，U 为 50 fps 工程序号。每个 U 的原片毫秒数等于本项起点加 20 乘以 U。多次同毫秒刷新保留原序。

四个 ZIP 分开解压，以 Unity 6000.7.1f1、NVIDIA RTX 5000 Ada Generation Laptop GPU 顺序实际载入各自场景做 check，1920 宽重绘。看了 Hand、Hero、Side、Top、Wide 的 Body、Composite、White 对照，另核包内近景、背面、斜面、俯视和场地机位。每包用自己的 motion、cameras、transition 和所含变体表与原包比字节。相同表只能证明重开一致，不能替代原作对照。每份视频用 FFmpeg 独立按原速和四分之一速从头到尾解码到像素，按关键拍和慢放逐帧窗口目检。无交互播放器人工逐帧通看声明。各项目录下 media.json 保存播放记录，same.json 保存校准像素与表格摘要，score.json 为工程拍点，reopen.jpg、angles.jpg、两层 real 和 quarter 排图为本轮观察依据。

以旁观者能否从动作辨认对象、结果和先后为准。替身可用只指表演参考。电影单图另对造型依据和 X48B 选定造型核对，缺少起势、释放、结果、收势及同拍多角度的部分不签通过。

## k1005 飞龙探云手 · hand05

work_unit_id: c1_k1005_hand05_r1

结论 k1005 hand05 动作=通过 美术=未审

本项证据目录 `k1005_hand05/`。正式 Web 未审，用户未确认。电影整组未齐，单张核查意见仅绑定下列图。

- 被审 ZIP `skills/k1005_飞龙探云手/Unity/hand05/k1005_hand05_Unity.zip`，SHA-256 `b74dd154cd40538a3a39e4ed51a3f2df360a358e9e43fe2fd8a66e6946ce3abf`
- SHA256SUMS SHA-256 `146ee5139e31fa1fb9a9f35a11b14c4ce9ba1acc8a409653228d554175d3d3d0`，实核 134 项，坏项 0。
- 冻结文件 `k1005_hand05/冻结.md`，SHA-256 `3ed07e84d2b18378e491b73b720648859b9bbd5e2b2bb2db3ebeffc607d0f75a`
- 电影 `skills/k1005_飞龙探云手/cinema/g01/Wide_0068.png`，SHA-256 `7f1da65485842e0143b2780d30ccee1aaf99cb00dbad6490730899b24cc5327d`
- U0 对应 long_base 的 4030 毫秒。每帧映射核对无错，彩色与灰白的动作表相同。

### 分支与画面判断

- 原作还原通过。long_base、long_measure、probe128_close 对应同一近位。U28 小步、U38 提手、U60 抢入、U68 贴腰，U70–71 仅近位闪白，U72 退亮。无伤害、回飞物或远程手形。原片 F133 已回位，替身 U78 起退、U93 足跟稳住，填补跳帧后仍赶在下一次对手动作前。具体手指、腰袋与退步均为表演补全。
- 分支通过。long_four 四次无框、酒、酒、无框，long_cliff 中次为钱，long_back 和 probe128_back 第二次金刚符，long_middle 第二次还神丹，duel_base 单人取龙泉剑。item、coin、far 各 110 帧均保持单体探手和闪白。道具名称、奖框停留、单挑人数及第三敌外形没有逐一另拍，这些样本用于验证共同行为，不能据此声称每个站位都有独立场景。
- 额外反证。若只换亮点，far 仍会碰近位。实测 U68 主轨指端 (−0.851,0.929,−0.192) 对腰点 (−0.855,0.960,−0.164)，far 指端变为 (−1.119,0.929,0.582)，新腰点 (−1.115,0.960,0.610)。各自间距约 42 毫米，far 指端离旧腰点约 0.79 米。主轨根节点 x 从 1.375 到 −0.012 再到 1.367。Hand、Side、Top 可辨绕过对方肘下接近袋口。腰点是空间参考，不能据此认定皮肤或手指精确接触。
- Unity 替身动作及核心效果通过。两版 U56–93 的前俯、近位闪白、撤回均清楚，灰白版也无需颜色提示。轻微衣摆偏硬不挡手，保留即可。工程可复用通过。
- 电影单图可用。石院中三人分层，束发、麻色短衫与护腕可辨，右手在近位肘下抵向袋口，左手收腰，后位未受影响。此时尚未亮，不能据单图推断闪白范围与撤回。

### 双版和开包实测

- k1005_Wide_Composite.mp4，SHA-256 `f6db0f66f080b5f5f5eaaaf17bf4fa96f4f3a54c6345ca303f0b1f6d41f2dcbf`。1920×1080，50 fps，无声，原速及四分之一速各 110 帧，播放完整通过，画面动作通过。

- k1005_Wide_White.mp4，SHA-256 `36c9afa107d6396175cccfccf45b6283f97c1c420e65edb83dbb0c40b4082121`。1920×1080，50 fps，无声，原速及四分之一速各 110 帧，播放完整通过，画面动作通过。

- 私有工程 `_internal/performance/runtime/blind_trail128_1005_hand05/C1Motion`。日志 `_internal/performance/runtime/blind_trail128_1005.log` 正常退出。本轮重开实测 `_internal/performance/runtime/blind_trail128_1005_hand05/_internal/performance/renders/proof/k1005/reopen.txt`，SHA-256 `c33c7f0eba72b685390bb7c820ca10565ff1cc9d1a3c7212c77d555b0550a5e7`。
- 场景 Assets/C1/LibraryC1/k1005/k1005.unity，GUID `37e9c09fc4df1f90997631873629da13`，18 条曲线，逐采 U0..109，缺失 0。U43 改步长后量得 0.01416589 米，复位误差 0，核心关闭 True。衔接 184 样本，施受双方和衔接的臂限、腿伸长记录均为 0。转向 42 度漂移 8.42937E-08 米，改接触点 0.2599886 米，姿态响应 0.2579219 米。

- 本轮 15 份表与原包逐字节一致。七幅校准重绘有 7 幅字节相同。

- checkproof 通过，七图和三份主表均一致。

### 阶段一实际原片绑定

| 原片 | 实机 PID | 全幅帧数 | F0 时间 → 首幅@时间 | 原片 SHA-256 |
| --- | --- | --- | --- | --- |
| long_base/frames.dat | 65796 | 768 | 4550 → F110@4590 | a65bf17ef83f261ac1a9f009a77e6985856a42d7a279a51cc82647b987ccb454 |
| long_measure/frames.dat | 12252 | 768 | 4550 → F110@4590 | a65bf17ef83f261ac1a9f009a77e6985856a42d7a279a51cc82647b987ccb454 |
| long_four/frames.dat | 21692 | 773 | 4550 → F110@4590，8190 → F178@8230，14650 → F276@14690，18830 → F332@18870 | cdaf6f561827b6bec938c3e9a386d3883d5c5c1b9f93d6e980457ae7baf53f5b |
| long_cliff/frames.dat | 15148 | 1100 | 2690 → F95@2730，7370 → F177@7410，13350 → F260@13390 | fbfb30ebd298200e1d44f25476e96c7752dd1dfe5cff60668f34ca9a2148d593 |
| long_back/frames.dat | 47788 | 1009 | 2730 → F96@2770，7450 → F177@7490 | 0c6b24c5ee3077e8a474e966f3e9c7ea2ab0610f51d88f13550ac90c6e741344 |
| long_middle/frames.dat | 14628 | 1012 | 2770 → F97@2810，7530 → F180@7570 | 62680d70b51fed2aecb78d11ae3bc27e048553d6e50baed08b7c771e2270ec8b |
| duel_base/frames.dat | 32644 | 4147 | 92846 → F2125@92886 | f89f6d8cb9b28e939cbbd84004763ff3b7cb339ab4523c92021b7a45dd12e2da |
| probe128_close/frames.dat | 55752 | 768 | 4550 → F110@4590 | a65bf17ef83f261ac1a9f009a77e6985856a42d7a279a51cc82647b987ccb454 |
| probe128_back/frames.dat | 40344 | 1009 | 2730 → F96@2770，7450 → F177@7490 | 0c6b24c5ee3077e8a474e966f3e9c7ea2ab0610f51d88f13550ac90c6e741344 |

## k1007 天师符法 · trail04

work_unit_id: c1_k1007_trail04_r1

结论 k1007 trail04 动作=退回 美术=未审

本项证据目录 `k1007_trail04/`。正式 Web 未审，用户未确认。电影整组未齐，单张核查意见仅绑定下列图。

- 被审 ZIP `skills/k1007_天师符法/Unity/trail04/k1007_trail04_Unity.zip`，SHA-256 `5a7e04cbd3370e8fd255124fe9cc06e7e2c2af9ba0db25b9519e5254a62b38d5`
- SHA256SUMS SHA-256 `4d3a22d24b7fd7fe57a3cf872060dcbb68840ed8288e186b0c908488087a9c3e`，实核 96 项，坏项 0。
- 冻结文件 `k1007_trail04/冻结.md`，SHA-256 `3bbfdce5c4ecb43d0d431ddf1fa9f42b7eca79784832f99ccad4c7dae0254800`
- 电影 `skills/k1007_天师符法/cinema/g01/Wide_0097.png`，SHA-256 `36c97f4a62d676f59dbf3e21fadf72eaa9f0dc2c9eb5a2ce3724d6e5498bb9b8`
- U0 对应 fu_base 的 4030 毫秒。每帧映射核对无错，彩色与灰白的动作表相同。

### 分支与画面判断

- 原作时序与范围通过。fu_base、fu_win、probe128_ink 均为近位一人中符。F126/127 同在 5230 毫秒，对应 U60 手指送出并当场显竖纸。U97 断环有三重边、缺口错动，U100 符环退尽，U102–103 近位亮，远位不亮，U118 收手。原片近位 540 降到 378，另一人 540，fu_win 后续战胜与本次无关。符字笔画和指法不作逐字逐指认定。
- **主要问题，动作及核心效果退回。** 双版 U60–99 显符期间近位灰袖与肘穿出黄纸中段，盖住下方笔画。请直接看包内 angles/Contact_Composite_0097.png，辅以 Hero、Top、Wide 及两版 U86–113 慢放。看得到袖子从纸面内部截断，未沿纸边绕过。符应处于受术者身前且纸面完整，持续穿插会误导摆位及后续特效遮挡。自动肢体长度检查没有覆盖这个问题。
- 工程功能可复用通过，当前默认符纸摆位退回。建议在 SealAndSpirit.cs 的 SealAct 里将纸面沿法线向外退到前臂运动范围以外，或让防守肘略收。修后从正、侧、顶和接触机位核 U60、97、99 的纸边与前臂，保留原显隐拍点及单人断环归属。
- 电影单图可读。雪山三人，李平指、黄纸居近敌胸前，铜金断环层级清楚，纸面没有同样穿袖。近敌已张臂后仰，重做连续图时应避免在 U102 闪白前给出明确的第二次受击。单张不能证明工程遮挡已修正。

### 双版和开包实测

- k1007_Wide_Composite.mp4，SHA-256 `601fdaed886731403a8dafd8d189e71fb69e671297a4681b2d08aa2bc7e4038c`。1920×1080，50 fps，无声，原速及四分之一速各 141 帧，播放完整通过，画面动作退回。

- k1007_Wide_White.mp4，SHA-256 `47e0b038117b873c423f2f395bd16716daf5a529f152a23c52d917e06160ea5b`。1920×1080，50 fps，无声，原速及四分之一速各 141 帧，播放完整通过，画面动作退回。

- 私有工程 `_internal/performance/runtime/blind_trail128_1007_trail04/C1Motion`。日志 `_internal/performance/runtime/blind_trail128_1007.log` 正常退出。本轮重开实测 `_internal/performance/runtime/blind_trail128_1007_trail04/_internal/performance/renders/proof/k1007/reopen.txt`，SHA-256 `8eb9ad814a3cbbff1d9c4f8f8f6e39e725792a4d4ebc91487e1a996e1f9f6314`。
- 场景 Assets/C1/LibraryC1/k1007/k1007.unity，GUID `eea95bc5c2402a52fcfe9064723ab200`，17 条曲线，逐采 U0..140，缺失 0。U97 改步长后量得 0.01500006 米，复位误差 0，核心关闭 True。衔接 184 样本，施受双方和衔接的臂限、腿伸长记录均为 0。转向 42 度漂移 8.42937E-08 米，改接触点 0.2672867 米，姿态响应 0.1138416 米。

- 本轮 3 份表与原包逐字节一致。七幅校准重绘有 7 幅字节相同。

- checkproof 通过，七图和三份主表均一致。

### 阶段一实际原片绑定

| 原片 | 实机 PID | 全幅帧数 | F0 时间 → 首幅@时间 | 原片 SHA-256 |
| --- | --- | --- | --- | --- |
| fu_base/frames.dat | 69052 | 959 | 4550 → F110@4590 | 1757799f60a35efcffa90a28fa29ba2c5e2ddae7e02be25376884f7a3722184d |
| fu_win/frames.dat | 65056 | 580 | 4550 → F110@4590 | 351469c71a8f52743972f853691c01a00191d5a32d247ee03d827726e2ac2811 |
| probe128_ink/frames.dat | 27284 | 959 | 4550 → F110@4590 | 1757799f60a35efcffa90a28fa29ba2c5e2ddae7e02be25376884f7a3722184d |

## k1011 灵葫咒 · trail04

work_unit_id: c1_k1011_trail04_r1

结论 k1011 trail04 动作=通过 美术=未审

本项证据目录 `k1011_trail04/`。正式 Web 未审，用户未确认。电影整组未齐，单张核查意见仅绑定下列图。

- 被审 ZIP `skills/k1011_灵葫咒/Unity/trail04/k1011_trail04_Unity.zip`，SHA-256 `53dc19bd0a9d57150db96c1ba49e6d85beea77a77aafbda45161100fdfb2b334`
- SHA256SUMS SHA-256 `415300b40c0cc5337e6cea0d95cacdccab80bf8869375e248d553d3caeb9ad4f`，实核 192 项，坏项 0。
- 冻结文件 `k1011_trail04/冻结.md`，SHA-256 `cab7bb86da891bb1cd016e8821fb888c7985a6874c8846ab1d731811ebcaa4a3`
- 电影 `skills/k1011_灵葫咒/cinema/g01/Wide_0117.png`，SHA-256 `d9da3e18b06eaf309c0f39dfe59033e790da7825cadc72650b7fe0bee991028e`
- U0 对应 hu_forest 的 19800 毫秒。每帧映射核对无错，彩色与灰白的动作表相同。

### 分支与画面判断

- 原作还原通过。hu_forest、hu_forest_recheck、probe128_vessel 中第一次 17 归零，第二次 15 归零。主轨 U60 指出，U70–93 桃色短影聚在近位身上，U104–117 先右上拔长再向左上弯，三股间能见两道空隙。U123–138 断尾收圆，U157 退尽。U160 是源片数字拍，U162 才闪白，U175–212 单体渐隐，U233–249 收回。未加飞向施术者的横束，地上的旧剑也未变成本术。
- 分支通过。second 252 帧只剩后位，尾迹从后位升起，独自闪白退出。failure 250 帧仍走上升与散尾，两人不闪不退。hu_fail、hu_checked_fail、probe128_failed 两人仍各 540。hu_success 虽名 success，实为 26 和 162 留场的失败，不能把低血或看见光尾当成成功。失败文字框停留属游戏界面。
- Unity 替身动作及核心效果通过。两版 U107–138 可见头部转向、根部离开目标及尾部缩短，成功与失败在尾迹之后分开。初段光团略圆，读向清楚，非阻断。工程可复用通过，像素复现例外见下。
- 电影单图可用。林中三人，前位肩胸生出浅杏色三股带尾与亮头，逆向内弯，未连到李的手，后位保持防守。李的高束发、粗布层次、腰带及平指清楚。此帧二敌仍完整，未提前消失。

### 双版和开包实测

- k1011_Wide_Composite.mp4，SHA-256 `c574cfb84efb3e744b460cd9001ebd9dd367a33fb9cd690d7b455443e623b491`。1920×1080，50 fps，无声，原速及四分之一速各 252 帧，播放完整通过，画面动作通过。

- k1011_Wide_White.mp4，SHA-256 `bf717ee881f7f754c588f2ffccf4f632585cfd7ed7106130fde18fd62f75e34e`。1920×1080，50 fps，无声，原速及四分之一速各 252 帧，播放完整通过，画面动作通过。

- 私有工程 `_internal/performance/runtime/blind_trail128_1011_trail04/C1Motion`。日志 `_internal/performance/runtime/blind_trail128_1011.log` 正常退出。本轮重开实测 `_internal/performance/runtime/blind_trail128_1011_trail04/_internal/performance/renders/proof/k1011/reopen.txt`，SHA-256 `fd4cc38c3e8853d66c3d5e7af4476654a3477b505cc8a8b4dee55e9dd256c908`。
- 场景 Assets/C1/LibraryC1/k1011/k1011.unity，GUID `aa58aa1432adc60b6fbd784d93e18b8d`，17 条曲线，逐采 U0..251，缺失 0。U117 改步长后量得 0.01500003 米，复位误差 0，核心关闭 True。衔接 184 样本，施受双方和衔接的臂限、腿伸长记录均为 0。转向 42 度漂移 8.42937E-08 米，改接触点 0.2760549 米，姿态响应 0.0752678 米。

- 本轮 11 份表与原包逐字节一致。七幅校准重绘有 1 幅字节相同。

- 自动 checkproof 未过，首先报 Hero U117。另行核满七张，共 17 个不同像素。差异图名、不同像素数及通道最大差为 Hand_Composite_0117.png 2/4、Hero_Composite_0117.png 2/53、Side_Composite_0117.png 1/5、Wide_Body_0117.png 4/45、Wide_Composite_0117.png 4/45、Wide_White_0117.png 4/17。放大见 pixels.png，差异零散分布于发肤衣物边缘，没有姿态或轨迹变动。人工判作非阻断，自动项保留失败。

### 阶段一实际原片绑定

| 原片 | 实机 PID | 全幅帧数 | F0 时间 → 首幅@时间 | 原片 SHA-256 |
| --- | --- | --- | --- | --- |
| hu_forest/frames.dat | 4676 | 876 | 20320 → F409@20360，28166 → F614@28206 | 6d92316703cbdfffee5e6059f7fa5b0398dd937e7a3715b7bb8a209ee60b7e2c |
| hu_forest_recheck/frames.dat | 44252 | 876 | 20320 → F409@20360，28166 → F614@28206 | 6d92316703cbdfffee5e6059f7fa5b0398dd937e7a3715b7bb8a209ee60b7e2c |
| hu_fail/frames.dat | 38720 | 780 | 4590 → F111@4630 | 9481c299270ce2b24e120a8899e94e8c15ef724b62e5af245a960eb33109338c |
| hu_checked_fail/frames.dat | 46388 | 780 | 4590 → F111@4630 | 9481c299270ce2b24e120a8899e94e8c15ef724b62e5af245a960eb33109338c |
| hu_success/frames.dat | 40600 | 822 | 16910 → F352@16950 | 1a4cc4bb2dd0e636bfb1ac0fcb9c884dfb0560f33074e1e71b5a796ccf5fb2e0 |
| probe128_vessel/frames.dat | 59652 | 876 | 20320 → F409@20360，28166 → F614@28206 | 6d92316703cbdfffee5e6059f7fa5b0398dd937e7a3715b7bb8a209ee60b7e2c |
| probe128_failed/frames.dat | 10936 | 780 | 4590 → F111@4630 | 9481c299270ce2b24e120a8899e94e8c15ef724b62e5af245a960eb33109338c |

## k1017 金蝉脱壳 · trail04

work_unit_id: c1_k1017_trail04_r1

结论 k1017 trail04 动作=退回 美术=未审

本项证据目录 `k1017_trail04/`。正式 Web 未审，用户未确认。电影整组未齐，单张核查意见仅绑定下列图。

- 被审 ZIP `skills/k1017_金蝉脱壳/Unity/trail04/k1017_trail04_Unity.zip`，SHA-256 `975bc28e696178dfc92b5fbd75dc90cc4ecefd2ef1d711a1f1a18bb22d98648b`
- SHA256SUMS SHA-256 `95ad31616c01dc695a9f20a1ea0b569bd7fdcd8b0d1e67be3b3fbee601f2c506`，实核 91 项，坏项 0。
- 冻结文件 `k1017_trail04/冻结.md`，SHA-256 `e4ab20d4de6adca9062fefd28059ad7e83f4b8671e79626d22f55e1881550532`
- 电影 `skills/k1017_金蝉脱壳/cinema/g01/Wide_0073.png`，SHA-256 `cc203d1fec4ea57c492d61b2a8dbb7f50c48abd9d8f017997e57472c4c1ae19a`
- U0 对应 escape_base 的 2170 毫秒。每帧映射核对无错，彩色与灰白的动作表相同。

### 分支与画面判断

- 原作起势、撤退方向、敌阵保留通过。escape_base、escape_replay、probe128_leave 三包同轨。U28 上步，U38 提手，U57 有短促送手，U60 换向。U73 两人仍朝左侧三敌并行退向右下。没有新增攻击、受击或开门光效。F127 返回地图属于游戏换场。
- **主要问题，原作离场次序和 Unity 替身动作退回。** 原片 F123@3890 对 U86 底边只余李头顶，F124@3930 对 U88 李已全退，F125@3970 对 U90 同伴仍在，F126@4010 对 U92 同伴才从右边消失。实测两版 U88 仍可见李上半身，U92 两人均有手臂，U94 同伴还露拳，U95 同伴消失，U95–96 李的手仍留在右下角并从右缘离开，U97 才空。先后颠倒，李的出口偏右。看本节证据目录 edge_Composite.jpg 及 edge_White.jpg，按 U84–99 排列，左为右缘全高取样，旁列放大上方同伴。与 U105 空场比对，U96 彩色版差分仍有 507 像素，均在 x1904–1919、y1030–1070。
- 工程功能可复用通过，默认路径需修订。建议保留两人朝向，单调李朝画面下方的位移量和退出速度，随后缩短同伴留边，核 U86、88、90、92 全轮廓而非根节点。Face 在 U73 被前景遮挡，参考 FieldFront、FieldThree 和 Hand 可辨，建议同步移开面部机位。三敌保留与无命中特效通过。
- 电影单图可读。雪山三敌防守，浅衣李与蓝衣同伴屈膝后撤，仍向敌方，脚边碎雪不构成命中特效。有别于同伴与敌方外形相近的替身，真人造型可分辨阵营。U73 只能证中途姿势，不能证明修正后的出口及先后。

### 双版和开包实测

- k1017_Wide_Composite.mp4，SHA-256 `97272e692564cd31198ae805a286a821d29fe9afe40a39aaa299215535b5d658`。1920×1080，50 fps，无声，原速及四分之一速各 115 帧，播放完整通过，画面动作退回。

- k1017_Wide_White.mp4，SHA-256 `d2e9c920b43a53018f125d1967d1aae227fd51649ac45e876f25454e3d10caa5`。1920×1080，50 fps，无声，原速及四分之一速各 115 帧，播放完整通过，画面动作退回。

- 私有工程 `_internal/performance/runtime/blind_trail128_1017_trail04/C1Motion`。日志 `_internal/performance/runtime/blind_trail128_1017.log` 正常退出。本轮重开实测 `_internal/performance/runtime/blind_trail128_1017_trail04/_internal/performance/renders/proof/k1017/reopen.txt`，SHA-256 `e729c1e6d98296c8a8c4d0dc5895373b97df238062ca370674e9f41200452162`。
- 场景 Assets/C1/LibraryC1/k1017/k1017.unity，GUID `1ce42b80face859d46849aa9df02cba7`，16 条曲线，逐采 U0..114，缺失 0。U43 改步长后量得 0.01416586 米，复位误差 0，核心关闭 True。衔接 184 样本，施受双方和衔接的臂限、腿伸长记录均为 0。转向 42 度漂移 1.192093E-07 米，改接触点 0.2831961 米，姿态响应 0.0446058 米。

- 本轮 3 份表与原包逐字节一致。七幅校准重绘有 0 幅字节相同。

- 自动 checkproof 未过，首先报 Side U73。另行核满七张，共 13 个不同像素。差异图名、不同像素数及通道最大差为 Hand_Composite_0073.png 1/2、Hero_Composite_0073.png 1/6、Side_Composite_0073.png 2/16、Top_Composite_0073.png 1/4、Wide_Body_0073.png 3/12、Wide_Composite_0073.png 3/12、Wide_White_0073.png 2/10。放大见 pixels.png，差异零散分布于发肤衣物边缘，没有姿态或轨迹变动。人工判作非阻断，自动项保留失败。

### 阶段一实际原片绑定

| 原片 | 实机 PID | 全幅帧数 | F0 时间 → 首幅@时间 | 原片 SHA-256 |
| --- | --- | --- | --- | --- |
| escape_base/frames.dat | 63456 | 965 | 2690 → F95@2730 | e8f9eb7c83fbbd2fc8085b3f7aadc76d5e3d983bda037afe096cbc998d8de2bc |
| escape_replay/frames.dat | 56900 | 965 | 2690 → F95@2730 | e8f9eb7c83fbbd2fc8085b3f7aadc76d5e3d983bda037afe096cbc998d8de2bc |
| probe128_leave/frames.dat | 1808 | 965 | 2690 → F95@2730 | e8f9eb7c83fbbd2fc8085b3f7aadc76d5e3d983bda037afe096cbc998d8de2bc |
