---
worker_id: floor128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k2006_toe11_r6
status: complete
blockers:
  - U48–53 右上臂与右腿穿插，U51 右大腿中轴进入外袖
confidence: high
---

# 李逍遥 · 退走未成 · toe11 独立复验

结论 k2006 toe11 动作=退回 美术=未审

**上轮双腿交叉已修好。右膝这次向外让得较早，低身时右大腿与右上臂穿插。** 见[逐帧截面](k2006_toe11/右上臂与大腿截面.png)下排左图 U51。右臂本应向后找平衡，外袖却已越过右大腿中轴。内袖沿两轴公垂线与裤管重叠约 41 毫米。这个幅度会让换机位排练时右臂的位置难以复现，main 分支暂不能作为可用的替身动作。

原作还原、无额外特效、双版一致和工程改参复用通过。电影美术按委托另审，未选择 G 图。真人身份、正式 Web 与用户确认均未审。其他动作和历次签字保留原状。

## 右臂问题的定位

- **画面。** [彩色版](k2006_toe11/color.jpg)和[灰白版](k2006_toe11/white.jpg)的 U48–53，近侧左臂下撑，右手在腰后，右上臂大半被躯干挡住。换看[正面与侧面等四机位](k2006_toe11/scrub2.jpg)，U49、51 右袖下缘与抬高的右腿挤到一起。仅凭 Wide 轮廓不能判断重叠有多深。
- **实测与复算。** 从本人解压、重开的工程读取实际关节世界坐标，按 k2006.anim、Consequence.cs、Limbs.cs 和 Workshop.cs 的朝向、环数、褶皱和三角面重建四肢。手臂和手掌指节分别对两腿，两侧腿互比，每侧裤管及绑带再与同侧靴面、靴底比对。82 帧共 59,368 对，先排除包围盒分离的组合，再逐对双向检查边与三角形内部相交。前臂、手组及腿组最低点对 ground.tsv 的最大误差为 0.0056 毫米。踝周缝合沿用前审的同侧口径，另列原始交点。前后帧分开计算，未插值。
- **范围。** [逐帧表面交叉](k2006_toe11/表面交叉.tsv)与[交点样本](k2006_toe11/表面交点.tsv)显示，除踝周接缝外有 43 个“帧与网格对”组合相交，集中在 U48–53 的右臂与右腿。外袖及袖口与大腿相交，U50–52 还碰到膝部裤料。内袖在 U49–53 与大腿相交，U51–52 也穿到小腿和绑带。U51 内袖与大腿的一个交点约为 (237.86,403.20,−104.69) 毫米。交点数受网格密度影响，另取截面量重叠宽度。
- **截面反证。** 以右肩到右肘、右髋到右膝为两条有限轴段。在最近点作垂直于上臂轴的平面，沿两轴公垂线量各个实测网格截面。U51 最近点分别位于肩肘段的 56.7% 和髋膝段的 62.0%，两轴仅隔 103.08 毫米。从臂轴朝腿轴量，大腿近面在 32.23 毫米，内袖到 72.87 毫米，外袖到 108.21 毫米。与大腿重叠分别为 40.65、75.99 毫米，外袖越过腿轴 5.13 毫米。U49–53 内袖与大腿依次重叠 11.23、31.52、40.65、31.22、6.25 毫米。U52–53 最近截面已越过外袖口，袖口别处仍与大腿相交。见[截面数值](k2006_toe11/右上臂与大腿截面.tsv)。数值指这条测线上衣物包络的重叠，不能当作裸臂的穿透量。
- **建议。** 保留 U45–57 的鞋尖支点、左手短撑和 U54–60 的双腿净空。优先让右肘在 U47–53 随撤步向外让，或调整右膝外开的开始时间和抬高量。重验时同时看右上臂内外袖、右膝与小腿、收回的左靴，重点看 U51 两轴之间的实际表面。

## 上轮修复与其他肢体

1. **双腿通过。** [俯视与 Contact 近景](k2006_toe11/双腿净空.png)中左靴回收时已让开右膝。每侧靴面、鞋底、绑腿、膝部裤料、大腿组成 25 组左右配对，[82 帧全表](k2006_toe11/双腿交叉.tsv)未检出交点。加入绑带后 36 组双腿配对也通过。U55 左踝到右膝中心距从 toe10 的 32.70 增至 277.14 毫米，全段最近在 U58，仍有 217.39 毫米。俯视投影局部靠近，三维表面分开。
2. **同侧靴与小腿通过。** [逐帧鞋靴](k2006_toe11/双靴和小腿.tsv)及[膝与鞋尖](k2006_toe11/右膝与靴尖.png)中，绑腿与同侧靴面交点最远到踝前左 79.04、右 82.20 毫米，均在踝周，未到前方 105 毫米以外。绑带也未进入鞋头，两侧均未碰到本侧鞋底。U55 右小腿与鞋头的夹角 71.68°。U53→54、54→55、55→56、56→57 的右膝位移依次为 22.98、16.64、23.54、34.82 毫米，原先的单帧突移未重现。
3. **支点通过。** 右脚在 U19–30、39–44、58–68 抬起，左脚在 U32–37、51–56 抬起，82 帧均至少一足在地面。U37→38 提跟带动右踝移动约 29.83 毫米，前端只移动约 0.44 毫米。U45–57 右靴提跟角为 66°，后跟高约 246.85 毫米，鞋尖与踝均无横移。[彩色](k2006_toe11/foot_Composite.jpg)及[白模](k2006_toe11/foot_White.jpg)足部近景用橙线标出 U45 的投影，青线表示当帧。U57 左脚先落地，U58 右靴才抬起约 8.815 毫米，U63 达 119 毫米，U69 归位。
4. **左臂、左膝和手掌通过。** 左臂与左腿全段最小轴距 198.96 毫米，发生在 U54，左肘与左膝最短 206.75 毫米，两侧手组均未与腿相交。左手组最低点 U45–51 保持在地上方 0.678 毫米，腕中心在这段最大移动 31.21 毫米，符合手掌短撑的演法。右手组最低 405.02 毫米，衣摆最低 146.96 毫米。未把手组最低点解释为整掌受力固定。低身时衣襟与裤料局部重叠，作非阻塞注记。

## 实机与改编边界

先校验两份历史游戏采集、本人五份旧签和上一轮取证文件，再为本版单独冻结相同的原审观察。flee128_a、flee128_b 采集 PID 61380、58612，记录结束码均为 23。逐一核对输入、事件、存档和帧数据摘要，并独立解码两份 F108–137 全幅各 30 帧。两份原始帧及全幅图分别逐字节一致。另实播首遍 2 秒摘片。没有新增游戏复玩。冻结文件中的 detail.png 在原冻结目录 k2006_floor03 下。

动作 F0 取 player 0/5/0 指令 5630 毫秒。F123–125 在 5670、5710、5750 毫秒，李面朝左上向右下退三小格，合计约 (+12,+6) 像素。F126、127 在 5790、5950 毫秒，画面提示逃跑失败，李垂头低身，一手抵近地面。F128 在 6070 毫秒回到原位，后续出手归同伴。未见李遭新攻击、离场或额外法术。工程以 flee128_a 对照，U23 至 U49 骨盆投影从 (999.78,557.97) 移到 (1210.85,812.69) 像素，体现后撤与低身。U45、51 对照 F126、127，U58 回升，U66 站定，U81 回原位。主稿和原作观察将支撑手的左右、鞋尖制动、起身过渡留给改编，节点对照允许时间伸缩。原作无法确定支撑手左右、膝盖接地深度和身后短段的身份。

## 工程、开关与双版

- 仅使用 toe11 ZIP 的新解压工程。Unity 6000.7.1f1 和 NVIDIA RTX 5000 Ada Generation Laptop GPU。check、test 顺序运行，均返回 0。场景 Assets/C1/LibraryC1/k2006/k2006.unity，12 条曲线，缺失项 0。U0–81 的臂限位和腿伸长均为 0。核心效果关闭成功，U51 步长加 0.015 米实测位移 0.01473863 米，复位误差 0。转向 42° 时目标漂移为 0，接触点变化 0.04075279 米，姿态响应 0.07542942 米。
- 日志记录 184 次衔接采样。另查 Run、Sidestep、Guard、Clinch 表各 65 帧，限位和伸长均为 0，Sidestep 足尖仅有约 −7.45×10⁻⁹ 米浮点尾差。六张重开表和 U51 的 Hand、Hero、Side、Top、Wide Body、Wide Composite、Wide White 七张图均与发布包逐字节一致。另看机位与空间校准图，在新私包以 Contact、Side、Hand、ThreeQuarter 四机位补取 U38、40、41、42、43、45、49、51、52–63 共 80 张 1280 宽 Body 图。
- 两个独立 ffmpeg -re 进程完整播放两条 H.264 无音轨 MP4，均为 1920×1080、50 fps、82 帧、1.64 秒，0 至 1620 毫秒每 20 毫秒一帧。两版采样表逐字节一致，白模在 960×540 解码检查中 RGB 最大通道差为 0。另逐帧看 U38–65 与足部 U51–62。两版离屏缓冲 1 倍和 0.25 倍实耗 1.653966 与 6.567774 秒，最大调度偏差 29.39 与 32.02 毫秒。未操作用户桌面。

- flee128_a.mp4，进程 39796，返回 0，实耗 3.2535 秒，SHA-256 10eb3816a7e69d80046b98e02851fef771754d167887384d92af13d93408cf30
- k2006_Wide_Composite.mp4，进程 31696，返回 0，实耗 2.4054 秒，SHA-256 959c3f932769c8eb2bf7eb29bae9c9e9b0b6387414a6bb326115026c5fbc2107
- k2006_Wide_White.mp4，进程 68464，返回 0，实耗 2.3535 秒，SHA-256 1aadddc10324f50ce47a9f0c53dbca485436de22bc9d8370382149094aeebe84

## 版本及证据 SHA-256

C 为 ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥，W 为 C/_internal/performance，R 为 W/reviews/floor128。发布包路径相对 C/actions/k2006_退走未成/Unity/toe11。独立私包根为 W/runtime/blind_floor128_2006_toe11，内含 C1Motion 工程。下列私包校准及补帧地址相对私包内 _internal/performance/renders。

- k2006_toe11_Unity.zip SHA-256 9a41b603de5b0302625addb2663e1eb0abfb26ab44d888dc28ea6a87a8c5d7e6
- SHA256SUMS SHA-256 f5230636dba3daa0bd5eb070b79f6015398ba5d5e903eb33ee26b0b30d36aae9
- k2006_toe11/冻结.md SHA-256 1c746a308e1e48f366c4193c2d351790132f944e2d04b28ebcdc4d79950abde8
- 前审 output.md SHA-256 620de903fb315d38cdac6949c4e48704ac5da31791f465c075c6a3f828e03adc
- 前审 support05.md SHA-256 ccb21c69801c6b8cd11506f48290c3773e316252eaa164c142264d7e212cee58
- 前审 support07.md SHA-256 2e9fdccb95ffee2e97ff8c12a800cf7cd18a84f2e9b057f414a11a1139c9989d
- 前审 support09.md SHA-256 6c034c95ae525438cbaf661707e4079535f1172977fb73512b3056b865ca5bce
- 前审 toe10.md SHA-256 9edad8d1e33e5590156be660489e4d16aa0f473060d67cee03f8b88a32a47ba7
- W/takes/flee128_a/frames.dat，原采集 PID 61380 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_a/capture.json SHA-256 a4bd49a46907219800a3acc0c20df6dfd11ca1a222f3364221ecdc0bcc540e10
- W/takes/flee128_a/inputs.txt SHA-256 fec8f85862b669bcdcdfbaa93276d780434e1ff213d9bad6d5e5359a8905d9ea
- W/takes/flee128_a/events.tsv SHA-256 d484492e937ac138eba70a957b44b3637fb2a00a061e8c3bc6bad28ca346be0c
- W/takes/flee128_a/1.rpg SHA-256 084cbb6c664b32da1217e3a9e54f1fc716fca4f16b2067e816c278a6e9b8a5a4
- W/takes/flee128_b/frames.dat，原采集 PID 58612 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_b/capture.json SHA-256 e63746073aa1f2f2ad0e40dc329828110b049ef559e9c30b6883829e111d8603
- W/takes/flee128_b/inputs.txt SHA-256 fec8f85862b669bcdcdfbaa93276d780434e1ff213d9bad6d5e5359a8905d9ea
- W/takes/flee128_b/events.tsv SHA-256 d484492e937ac138eba70a957b44b3637fb2a00a061e8c3bc6bad28ca346be0c
- W/takes/flee128_b/1.rpg SHA-256 084cbb6c664b32da1217e3a9e54f1fc716fca4f16b2067e816c278a6e9b8a5a4

### 独立取证及计算

- R/k2006_floor03/detail.png SHA-256 acf6851564e00fd077f8eb078558b824c7d695fd031c4d50963a2892156286b9
- R/k2006_toe10/双腿交叉.tsv SHA-256 e192548de60cfc58a4605c7ddde18cceacc96475b470546b6c4d64e52b227f19
- R/k2006_support09/双靴和小腿.tsv SHA-256 d18099c9d03013e4f019f5bb9c4376c943ed3b25f1637fb9e93f34675d8055ac
- R/toe11_实播.py SHA-256 e38830ea2a5377d8009e053d06c42702954229a80ba21a463499f7f220e43465
- R/toe11_重开检验.py SHA-256 0a3c7cacd73531adaa2d7e62eb19906a6a69ec2f472d7ad07fbf795aba128943
- R/k2006_toe11/angles.jpg SHA-256 ae46514afa1f37053f264ee4ceb074e4bc65f38365cf7f6a6a67b8b25ef33463
- R/k2006_toe11/baseline.json SHA-256 efefb5f7aa1b7535a5fb7ca0883d63a5d579078cf33ff394a381e51040ba5c9e
- R/k2006_toe11/check_run.json SHA-256 7bf503b89cc601d3e27d777b945b25465377d55ce3cbf5f53c2fe63fa9a7932d
- R/k2006_toe11/clock.jpg SHA-256 e34b7858ef3f3ab17cf221cbcfd25e504b198265bbd7d98c928f89a548335e27
- R/k2006_toe11/color.jpg SHA-256 47bb182dc5916de70b60a9fae0ece091527b1cd38910d30d29ca9175ac59483b
- R/k2006_toe11/flee128_a_全幅.png SHA-256 44d52617baff9d3d5eb60d547127ea678028a08fc5c6bf98a06585132eb049d2
- R/k2006_toe11/flee128_b_全幅.png SHA-256 44d52617baff9d3d5eb60d547127ea678028a08fc5c6bf98a06585132eb049d2
- R/k2006_toe11/foot_Composite.jpg SHA-256 5d41abe459ca36979ee02131ec3af5e1c2b22cf5f33f333d35dbe18c50901437
- R/k2006_toe11/foot_White.jpg SHA-256 823d8d33ef34b3d28e435e524bd456f0ccfce3dd8f9917ebc02e623221a0f27e
- R/k2006_toe11/joint_check.tsv SHA-256 50f636408c6ed4ce497e22c9a1ff5bbd75fb9db64857c1b64de7fabaa40b92f3
- R/k2006_toe11/measured.tsv SHA-256 bebbfe34ac35757210a55cb4ab6f9862a92b240afc7c1e729312e30e929153bd
- R/k2006_toe11/playback.json SHA-256 2f7962185a0e565783af3e4abe15d89ab2e2f52d306688ca81db13631ca7dac0
- R/k2006_toe11/proof.jpg SHA-256 73fe2c08e2e35f37cf0f1345655493e38dd7a239cdcc37d55798a4f626bd52d4
- R/k2006_toe11/published_check.tsv SHA-256 50f636408c6ed4ce497e22c9a1ff5bbd75fb9db64857c1b64de7fabaa40b92f3
- R/k2006_toe11/replay.jpg SHA-256 b78f38309dd71f38b04c4b3b46e6fd2da07d51014c7cc07e4e250eb4119f5e6b
- R/k2006_toe11/scrub1.jpg SHA-256 d6386d4698ed9521a4d62299b5fda940ba442bbc673c4f4b14484f5a42ee1b51
- R/k2006_toe11/scrub2.jpg SHA-256 a8595e437462ee59b9d15df61e9117ee942f404df3847446073df44ed2f4e1b9
- R/k2006_toe11/scrub3.jpg SHA-256 f15be5fe1609202fe9e6c9aed5cc62dee4550faaca8613500ad94ada08143f51
- R/k2006_toe11/scrub4.jpg SHA-256 a33846cec7b27cc2bdf0e79ab51a776907736bb95dc6da647af3b1f09391bf30
- R/k2006_toe11/scrub5.jpg SHA-256 fde14882461370351c8c7ed32c874d8b45977b7c21ac1a67ef3c3f6942811e3c
- R/k2006_toe11/scrub_run.json SHA-256 45ef25dfa8c6535700a6d93ea6e92647e316b02f34f405b290009a2beefcb5db
- R/k2006_toe11/space.jpg SHA-256 2940b98a50cfcc0b6d481209878ebaf96c49e97c7a309090abb7c15775a14a73
- R/k2006_toe11/verified-unity.json SHA-256 e4283a3db9650fb3acab86c54fc93b81747f9701beeb49b6392e6f44e474db58
- R/k2006_toe11/white.jpg SHA-256 fba8424c7d37fe87a82096252eb5da2dbaf476ca4ac57f1b55d329f255c9261f
- R/k2006_toe11/冻结.md SHA-256 1c746a308e1e48f366c4193c2d351790132f944e2d04b28ebcdc4d79950abde8
- R/k2006_toe11/双腿交叉.tsv SHA-256 d95f0ffd45c9924dc1b99490e86e4695a03e3ec684cc723418cd6fe92867dc6e
- R/k2006_toe11/双腿交点.tsv SHA-256 40b2941f559383a7bcc7c6f7f271c0934147dc6692c62e43964d05aadc1e2034
- R/k2006_toe11/双腿净空.png SHA-256 cebc11b282d226f1de7e8b208f4ae6658793f222f974db697e026eec85b4d5c7
- R/k2006_toe11/双靴和小腿.tsv SHA-256 c613cb4dbfd02426b9cda5c8127803c808af39a18251c9114c40f904185ccaba
- R/k2006_toe11/右上臂与大腿截面.png SHA-256 9f58d755cbef7dd409c04f7ed82c413165b73278dc45e10b0d028baa7a1afd59
- R/k2006_toe11/右上臂与大腿截面.py SHA-256 be1a483017e4918add4081a38c9745541e487a654e6a2a6487fbffe25557c650
- R/k2006_toe11/右上臂与大腿截面.tsv SHA-256 cb4f7c7c972f5bcbdf54b3299c76d853e9effba97f51287c14179b97cd3e6e93
- R/k2006_toe11/右膝与靴尖.png SHA-256 5d2e6c76635cb9a983e777f2f914e73409aa48953b8a126f3690902254236813
- R/k2006_toe11/右臂复算.py SHA-256 c023a4894c46c6d8be3e9acae211c049b8604717f43051e0e96b858914ea06fe
- R/k2006_toe11/右臂复算.tsv SHA-256 c002af6f498c54fafbde2041f1ff099b92204f3e8465eefa349a250f87490970
- R/k2006_toe11/复核双腿.py SHA-256 0b6fb47813ba0f157eea24b5a2be11e13cc7801408878702ee4cec7c11e38774
- R/k2006_toe11/复核右膝.py SHA-256 31aacf2455d4601117130e268de0ee38762c66cb83a70a43767c68c73f6ce04a
- R/k2006_toe11/复核表面.py SHA-256 9dca028d15718b6bca9f98cf46c64fd8c8510249655805fdefe101b3383c5e16
- R/k2006_toe11/复算左膝与左臂.py SHA-256 730ed14c11d956344e926980ce13579b26d24bebc3054ee880b0684bef74f113
- R/k2006_toe11/支点图.py SHA-256 0dc2592328a8c0f1991ba109147d6f80f9003d2b81c59aefcce097b132ae1b8e
- R/k2006_toe11/表面交叉.tsv SHA-256 d185f05aa8572832b15ce7eb42f27c915d7be8ddf62f05593dfcd288934d277f
- R/k2006_toe11/表面交点.tsv SHA-256 1218fa636daaafc060921ba157dc2f14a4d3a6b325780fc119ac200c3b3b5ca3
- W/runtime/blind_floor128_2006_toe11.log SHA-256 24341c924e720cac1815254fdd2d27641c80140e756fea10e57c3ea2b04aac3b
- W/runtime/blind_floor128_2006_toe11_scrub.log SHA-256 c38ce1c9527d8fa30266a3cb3b2a9a6a82f594ec621d5751e86dc31b17ef34b5
- 私包 C1Motion/Assets/C1/Consequence.cs SHA-256 6251f9ffa0102820ec6f12bf721bf54a56b46a9ff24ac32bde202ec9cc34cb8f
- 私包 C1Motion/Assets/C1/Limbs.cs SHA-256 9f396ff7e6f6ea4dc79e8f70cbf284da5f289b7c0364054ec3f0bf00efd72138
- 私包 C1Motion/Assets/C1/Workshop.cs SHA-256 b5e1e8df43533127fdc0ce26ebecf43302665e7d85b30298bfba95863df17696
- 私包 C1Motion/Assets/C1/Studio.cs SHA-256 579d94ca1164f85d7bb51d96ef2b1a904849e7f92caee27f93a5de3a7bef23d6
- 私包 C1Motion/Assets/C1/LibraryC1/k2006/k2006.anim SHA-256 e4fc3fe7f4fb0e99796e98895d7a5428abf2797f3702d99b59bfe2d8cc6e4897
- 私包 C1Motion/Assets/C1/LibraryC1/k2006/k2006.unity SHA-256 2dc1aea2469e8550dfdf794a8ebd2f933c17945c161e1eedd9e00b5964edbfc0
- 私包 C1Motion/Assets/C1/LibraryC1/k2006/k2006.asset SHA-256 fcad2c9cc7407516ec48227b5f7c3247d2bd7db9c8765025eb23c632824e6a44
- 核阅时 C/actions/k2006_退走未成/版本记录.md SHA-256 5749c4f121517466c26dfc8cb41bd87768e17e7d3afa5a01e7c06ec94ab06af7
- 核阅时 C/actions/k2006_退走未成/支撑核查.md SHA-256 77693a22bbb3c4aa93d534f1311f3742401944e5ecc0022a28006134b1ee23c6
- 核阅时 C/actions/k2006_退走未成/ref/原作观察.md SHA-256 10139c15b76eae7a6c2f1783f3e5c1fd13dc4bc8c19d48bba9d1d08f8bccf782
- 核阅时 C/actions/k2006_退走未成/k2006_退走未成.md SHA-256 1d2f2b54cea08a977e4ef2df45dab979101c03f6f25ee1168eb434b4175c7e24

### 发布清单全部 79 项

- angles/Back_Composite_0051.png SHA-256 37982dee94b8c48536bcb004113f8bdaabcc43d3430362e33fd7c74509214fe8
- angles/Contact_Composite_0051.png SHA-256 be4bc144f7f40aa790de3b86cb6acc18017bd67dc9466d5be51d833ac9bf3e54
- angles/Face_Composite_0051.png SHA-256 166d85c1b8d815c4bb4925c82b0f82ba62a59539f2822e9b881ee04515655c32
- angles/Hand_Composite_0051.png SHA-256 701f685dee136f251c79756d93f960562d98655f381468717dc7c7c6fb098b01
- angles/Hero_Body_0051.png SHA-256 4b69d8c64a3e470bbb3975f3bafa727caddd3c90a7b52ab3be2771ad822d1712
- angles/Hero_Composite_0051.png SHA-256 4b69d8c64a3e470bbb3975f3bafa727caddd3c90a7b52ab3be2771ad822d1712
- angles/Hero_Core_0051.png SHA-256 4b69d8c64a3e470bbb3975f3bafa727caddd3c90a7b52ab3be2771ad822d1712
- angles/High_Composite_0051.png SHA-256 e0fffa2710aa7d747d9007a6172647fca8c0e8ede0a2c744d8317315993ba7a9
- angles/Side_Composite_0051.png SHA-256 14891d1e2af91b5bb20a7f172e3f0bc338a6aa11faedfed38a26202cb93411a4
- angles/ThreeQuarter_Composite_0051.png SHA-256 a279d1b19e08da0879e294f970f8bc1910565fcd50ed5772d167900d00665daa
- angles/Top_Composite_0051.png SHA-256 a3c8dc0caa488afd7896104d161cd0d3b240610d0abba0b2c7798a9942976a9c
- cameras.tsv SHA-256 914176e9c1823f3c73203326d1ac9ebafbd66ee648a77a9b4e60182d2372317a
- Composite.tsv SHA-256 46a3685b5076fda10a86219304ece38fc67d18451e0a129ded7772fab3bceb6c
- contacts.tsv SHA-256 7da780698a393334a8d18252840f1002cb1dd5618ea738862f57c1f6b8004268
- geometry/High_Composite_0051.png SHA-256 e0fffa2710aa7d747d9007a6172647fca8c0e8ede0a2c744d8317315993ba7a9
- ground.tsv SHA-256 845d910f5cd55ed0d55a5331a6a8c47fcb67d60887beafed0cd77a63f278e7a7
- k2006_toe11_Unity.zip SHA-256 9a41b603de5b0302625addb2663e1eb0abfb26ab44d888dc28ea6a87a8c5d7e6
- k2006_Wide_Composite.mp4 SHA-256 959c3f932769c8eb2bf7eb29bae9c9e9b0b6387414a6bb326115026c5fbc2107
- k2006_Wide_White.mp4 SHA-256 1aadddc10324f50ce47a9f0c53dbca485436de22bc9d8370382149094aeebe84
- limbs.tsv SHA-256 0c7dac98d8ed92ee9d90340127fdd86fda20ede0022e54041ec20ca5dbc33b8a
- motion.tsv SHA-256 6b27f3a06b89e693ac0f626cb204e073e8208b61add7a43e1668e5ca777734f7
- reopen.txt SHA-256 b2af553ea3cf8dfc2ecc80d7ce3bcb3d9ac506883bad52ed3f37586b9de7db16
- sequence/Wide_Body_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Body_0013.png SHA-256 824503ce8290ed2705fb2a9dc9770ff66cab077950fe98a97d99f6cf928488ab
- sequence/Wide_Body_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Body_0032.png SHA-256 0023888e9fed28cbd26bb7ad37c9ff3125bd16d1ee04207062cda8ab1e7bfe44
- sequence/Wide_Body_0039.png SHA-256 c9fcf70708240c934539a68ea7b9d107343bdb426c1d98bcbd43cd7e4139e487
- sequence/Wide_Body_0045.png SHA-256 c25cd6d82f945ae21440d8c835a1fe0ed287ffe03063373e7d271b221910d7db
- sequence/Wide_Body_0051.png SHA-256 6c16c546f5086093bcd509042db678ba36cfb8f632c7c575325c30499f201d04
- sequence/Wide_Body_0058.png SHA-256 a8acf75a23b7227225d2b8d06f135d7ffe09e0ed35cb0da1faae5011f97919b1
- sequence/Wide_Body_0066.png SHA-256 0b691aad41e10a4f46ad455c432284a984e974f57b39903a274f39032d045395
- sequence/Wide_Body_0074.png SHA-256 5f5b3089772aea7497960dbde2725bc399893ec61ae3ef4891a1ffe11d59c213
- sequence/Wide_Composite_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Composite_0013.png SHA-256 824503ce8290ed2705fb2a9dc9770ff66cab077950fe98a97d99f6cf928488ab
- sequence/Wide_Composite_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Composite_0032.png SHA-256 0023888e9fed28cbd26bb7ad37c9ff3125bd16d1ee04207062cda8ab1e7bfe44
- sequence/Wide_Composite_0039.png SHA-256 c9fcf70708240c934539a68ea7b9d107343bdb426c1d98bcbd43cd7e4139e487
- sequence/Wide_Composite_0045.png SHA-256 c25cd6d82f945ae21440d8c835a1fe0ed287ffe03063373e7d271b221910d7db
- sequence/Wide_Composite_0051.png SHA-256 6c16c546f5086093bcd509042db678ba36cfb8f632c7c575325c30499f201d04
- sequence/Wide_Composite_0058.png SHA-256 a8acf75a23b7227225d2b8d06f135d7ffe09e0ed35cb0da1faae5011f97919b1
- sequence/Wide_Composite_0066.png SHA-256 0b691aad41e10a4f46ad455c432284a984e974f57b39903a274f39032d045395
- sequence/Wide_Composite_0074.png SHA-256 5f5b3089772aea7497960dbde2725bc399893ec61ae3ef4891a1ffe11d59c213
- sequence/Wide_Core_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Core_0013.png SHA-256 824503ce8290ed2705fb2a9dc9770ff66cab077950fe98a97d99f6cf928488ab
- sequence/Wide_Core_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Core_0032.png SHA-256 0023888e9fed28cbd26bb7ad37c9ff3125bd16d1ee04207062cda8ab1e7bfe44
- sequence/Wide_Core_0039.png SHA-256 c9fcf70708240c934539a68ea7b9d107343bdb426c1d98bcbd43cd7e4139e487
- sequence/Wide_Core_0045.png SHA-256 c25cd6d82f945ae21440d8c835a1fe0ed287ffe03063373e7d271b221910d7db
- sequence/Wide_Core_0051.png SHA-256 6c16c546f5086093bcd509042db678ba36cfb8f632c7c575325c30499f201d04
- sequence/Wide_Core_0058.png SHA-256 a8acf75a23b7227225d2b8d06f135d7ffe09e0ed35cb0da1faae5011f97919b1
- sequence/Wide_Core_0066.png SHA-256 0b691aad41e10a4f46ad455c432284a984e974f57b39903a274f39032d045395
- sequence/Wide_Core_0074.png SHA-256 5f5b3089772aea7497960dbde2725bc399893ec61ae3ef4891a1ffe11d59c213
- sequence/Wide_White_0002.png SHA-256 0088bd94b92766f18fc7321e16117b16c71641442e6a2b34f05a1fa445f1ed2a
- sequence/Wide_White_0013.png SHA-256 e4e626f8165a55bd588f29c10027af7ffbf83005b2f1d5221938e087a2e63539
- sequence/Wide_White_0023.png SHA-256 8e4f42ea71a8917c4ba89ecfe817d1f22a7b34d9a1d76249dde1ee13077a7882
- sequence/Wide_White_0032.png SHA-256 0f45b5938e770ba3e38e437d60786bfcc015e828731fcfac9fa4f16024f5fcea
- sequence/Wide_White_0039.png SHA-256 364a912c06a0cda434b016cecf397ee1e787ac1db8e264fa8c98ef051fa2937e
- sequence/Wide_White_0045.png SHA-256 f0f323975f99661f65d54249a1e9f7d6a35581a2729d72010c2aab476310828c
- sequence/Wide_White_0051.png SHA-256 4e7111697ee1fd940afd2b8643a18f4c094551f881c8109c3f0760a50cb55ccc
- sequence/Wide_White_0058.png SHA-256 3a2b6d5d8fc93167509311964854e63f3d82787f9f9a34b93ebbb87712a148df
- sequence/Wide_White_0066.png SHA-256 e489acd7265a2ad934381d99098ccfdb54ad9ee18cc4a3ed8c189c7b8e63f86c
- sequence/Wide_White_0074.png SHA-256 8893a8fb52b416ca6db428bbc22e1a066e1245b5ddd708cb0ae17de975d6a253
- space/FieldBack_Composite_0051.png SHA-256 7de403ee14f0f328b69708ada2c3610a37d2887fe86c3b3afa535a14cc34eb0f
- space/FieldBack_White_0051.png SHA-256 b55cef798de44d5ddc70b2e19e473a62e7a4ae4ccc192e3612d02e2ea8a852a7
- space/FieldFront_Composite_0051.png SHA-256 c8290c7eca761abe14ed6bc15cd7f75505d90de0c615529ecf2180f02f6d4051
- space/FieldFront_White_0051.png SHA-256 1f65b77acbe9bcd5a4c19fa7dd627df5b3c7e94e0df5df86dfdf1fc0a59beeb7
- space/FieldSide_Composite_0051.png SHA-256 4f2f699493ed6194f2daf0a97502dad4f8a0041c3cf242e124909ed48beb0776
- space/FieldSide_White_0051.png SHA-256 51027d21ada129530e66aa2919afa015f0ef6da057fa7860e302b2820950f414
- space/FieldThree_Composite_0051.png SHA-256 d0a80aaee74d3e7bde6ce0721c6cfcc5d4dabd6faee4d6f587757e362b4849f9
- space/FieldThree_White_0051.png SHA-256 94e4534f4d6d3530c93125c5c483a700f531269829e85638913e870956b540a9
- space/FieldTop_Composite_0051.png SHA-256 9e79d00d9063165c1b0074efd98b4484f643e27785ffcc7fa8cb7f4a1051a9f9
- space/FieldTop_White_0051.png SHA-256 fe0cf44ee66ab9902f8b4a6181ff19a1e61c2c3fe57d775e963d8158565aaadf
- transition.tsv SHA-256 d9816bf64bf3242637c32855df4d89ba8ef5b5dc6e8eecabad8eae6dc4c4d1cc
- White.tsv SHA-256 46a3685b5076fda10a86219304ece38fc67d18451e0a129ded7772fab3bceb6c
- 一致性.tsv SHA-256 ac2aa95e2d084757924c18bc4dab394fa2f1295fcfe96c7af574104251750e09
- 双版复验.tsv SHA-256 66efd6a9acff44bd9b720356ef5f05a7dccb304a4b2b5ad29a89688a8778ed7f
- 播放检查.tsv SHA-256 cd47f21b4f1f5f9e9a02db9199628b5e74e9ba9d0c42d3c800ba3bbadc1a5238
- 逐帧对照.tsv SHA-256 60bf12d969cacb0281d53849e710ef5b68eb2f9e1b212c70bd99ce52436ed626
- 重开实测.txt SHA-256 b2af553ea3cf8dfc2ecc80d7ce3bcb3d9ac506883bad52ed3f37586b9de7db16

### 私包重开和补帧

- proof/k2006/cameras.tsv SHA-256 914176e9c1823f3c73203326d1ac9ebafbd66ee648a77a9b4e60182d2372317a
- proof/k2006/contacts.tsv SHA-256 7da780698a393334a8d18252840f1002cb1dd5618ea738862f57c1f6b8004268
- proof/k2006/ground.tsv SHA-256 845d910f5cd55ed0d55a5331a6a8c47fcb67d60887beafed0cd77a63f278e7a7
- proof/k2006/limbs.tsv SHA-256 0c7dac98d8ed92ee9d90340127fdd86fda20ede0022e54041ec20ca5dbc33b8a
- proof/k2006/motion.tsv SHA-256 6b27f3a06b89e693ac0f626cb204e073e8208b61add7a43e1668e5ca777734f7
- proof/k2006/reopen/Hand_Composite_0051.png SHA-256 701f685dee136f251c79756d93f960562d98655f381468717dc7c7c6fb098b01
- proof/k2006/reopen/Hero_Composite_0051.png SHA-256 4b69d8c64a3e470bbb3975f3bafa727caddd3c90a7b52ab3be2771ad822d1712
- proof/k2006/reopen/Side_Composite_0051.png SHA-256 14891d1e2af91b5bb20a7f172e3f0bc338a6aa11faedfed38a26202cb93411a4
- proof/k2006/reopen/Top_Composite_0051.png SHA-256 a3c8dc0caa488afd7896104d161cd0d3b240610d0abba0b2c7798a9942976a9c
- proof/k2006/reopen/Wide_Body_0051.png SHA-256 6c16c546f5086093bcd509042db678ba36cfb8f632c7c575325c30499f201d04
- proof/k2006/reopen/Wide_Composite_0051.png SHA-256 6c16c546f5086093bcd509042db678ba36cfb8f632c7c575325c30499f201d04
- proof/k2006/reopen/Wide_White_0051.png SHA-256 4e7111697ee1fd940afd2b8643a18f4c094551f881c8109c3f0760a50cb55ccc
- proof/k2006/reopen.txt SHA-256 b2af553ea3cf8dfc2ecc80d7ce3bcb3d9ac506883bad52ed3f37586b9de7db16
- proof/k2006/transition.tsv SHA-256 d9816bf64bf3242637c32855df4d89ba8ef5b5dc6e8eecabad8eae6dc4c4d1cc
- scrub/k2006/Contact_38.png SHA-256 457f0a8eb00939eafcb2b5abdc70b4a062230d806fa1f4e758767021f4f88353
- scrub/k2006/Contact_40.png SHA-256 9ea2d6aef37854378fd6c80464c4c5edc9ade2dfbf3c5c17aea47a0d740bb87a
- scrub/k2006/Contact_41.png SHA-256 e892e5807157c2a8cecbbc9398dac330c047d73973b484ee53ecd8139a20bd75
- scrub/k2006/Contact_42.png SHA-256 f9d8f97fd3d1ef563c49570c4c39ffdcdf3721e98fc3c86a06bc261398110655
- scrub/k2006/Contact_43.png SHA-256 0bfc8a875b85fa6dbc34b526a5d392c0b06a403642cc0d421cdf1ca64d75507b
- scrub/k2006/Contact_45.png SHA-256 439c7e0f83a8b937229289a7c44cee5db9ccd73ed68e7437b8e97cd3c58b2539
- scrub/k2006/Contact_49.png SHA-256 4cc7e450b5c1e7f5cb9d1407b440f9e622322673b0ee5d6605ed5716a60edbbf
- scrub/k2006/Contact_51.png SHA-256 d125721689b57f78ce31ef481a8e8e72a22843a09a6671043bb405d96c476ccd
- scrub/k2006/Contact_52.png SHA-256 de4c42abd3a8711f95a66032ae21fd30ca980be99fc814acf0c10e912593b6b2
- scrub/k2006/Contact_53.png SHA-256 38afb2956bb62be3d8727823290d0dab35acdbae17acb34b395bbf38c356fbb0
- scrub/k2006/Contact_54.png SHA-256 6e7a9d424dde0bebfa572d4120e2e15f4e44432cd47ee908cf9d6a43826f0aea
- scrub/k2006/Contact_55.png SHA-256 9f88ba2e08c42dfba2e1e30907b8e61329a4510ae4a9654ddec12bbda3c423ae
- scrub/k2006/Contact_56.png SHA-256 c95e25b9c4a640da0231252c708f72780c5e45efbec812df5a314292f5c77dbd
- scrub/k2006/Contact_57.png SHA-256 4ff1a66a42d2073bac722330da79e36fc3f3c8c90f623ac7fe846fd5e624d64c
- scrub/k2006/Contact_58.png SHA-256 fe00d9144eda47b6bf13ec918a198df7143de25a901617bcdb0f149a5497844a
- scrub/k2006/Contact_59.png SHA-256 8ea980e6f1a356b63e28a639453af8e57b29d35f695b9e118559bed17570d506
- scrub/k2006/Contact_60.png SHA-256 a9cd2338ead5c297e97093e8453c679fead049a3382628a9cdac5b1a77040743
- scrub/k2006/Contact_61.png SHA-256 053afb9c4f3c0b65303598026a39e1479b29b711d40972961679b3f9af3540f4
- scrub/k2006/Contact_62.png SHA-256 0fa1215a45957666435d32189a12f705c94f31c2cd4888a98ac84e9a4ef8e17e
- scrub/k2006/Contact_63.png SHA-256 f4923321fef3c9796651c8faf273b258147e9198682b3b9bd4773a249bc83aa1
- scrub/k2006/Hand_38.png SHA-256 793def083ac7c5824ebc8733d25cb5e7becc85f907c6d5d658ceb61fb57fc4b4
- scrub/k2006/Hand_40.png SHA-256 2ab01f7201333ac49553e6c531f86636954c414e00f0cc67a3e5b08b776a6d3f
- scrub/k2006/Hand_41.png SHA-256 ce5b4b9e17119ca5862f7a09b1387418ddf09862e830ee9506f73148452cf37e
- scrub/k2006/Hand_42.png SHA-256 6c43bd144e4ced73789f04a53fe6eac819d074b078fe1ae9cf53beb09488ab57
- scrub/k2006/Hand_43.png SHA-256 2f445f6e98feb59cf9fc5306d96446d02e273fcf208dd78ece13eb9e43b0da96
- scrub/k2006/Hand_45.png SHA-256 c78b757a0672e85f2badec278cde0abccb0d05c48f6a8dfbaa66b468107c35f3
- scrub/k2006/Hand_49.png SHA-256 82bd77e6cba47a0c3668e8ba7f7e835f95ad5af416ac4d14b033c6eb551d17e6
- scrub/k2006/Hand_51.png SHA-256 d2473adc48bc673d8048bbe46aea1bdb2087fdb4da768754e3d2281dc097498c
- scrub/k2006/Hand_52.png SHA-256 db752ac20d09f9bd98a3d903a08f4d997b5f016e19e4b001c84cec3f60a03265
- scrub/k2006/Hand_53.png SHA-256 fb19d313a04e8ff56acc312b1e486f4ca8bc3c881579c4343b57a7d054a5ba18
- scrub/k2006/Hand_54.png SHA-256 b28581be8cbc8cc59305e4b2413f4aba5d0872b2e5f45b9ead064f331f725392
- scrub/k2006/Hand_55.png SHA-256 2a5a7e92faaee54b7fd0ed45b2111492b4e59235c572340ca371776e49eb2247
- scrub/k2006/Hand_56.png SHA-256 11944949347a38ff325df4a6fc0fde60e41a41d54ddf7080bcbc8eb0e613742e
- scrub/k2006/Hand_57.png SHA-256 746959b2b444f4f889e70612901b807a6738a406db2a478c9b2433ee130cc275
- scrub/k2006/Hand_58.png SHA-256 fe2c58afdb52cc66a13656f47523d381bbf95baf0d57c75d602b5a8c4d035302
- scrub/k2006/Hand_59.png SHA-256 8849518b2d5ae1d2ea888df3679a9011f9b30de3828bbf65aea52d90ca28d4c4
- scrub/k2006/Hand_60.png SHA-256 7bd50356e41c89f6bed399884dd90405ffb79216ba10f05d916aeb76025ec3a9
- scrub/k2006/Hand_61.png SHA-256 1ee49d09059cb5dce6f7f4a8ebcf4d9648d8c530a6c7a9e94c8250738b950762
- scrub/k2006/Hand_62.png SHA-256 3c3d37fcc7965c25deef62c838e58791afb80aa3c8fd8ce26ed1274587361c62
- scrub/k2006/Hand_63.png SHA-256 12590f827c23d62cbb7e5f61cf66bc6b87c289d440d35d22ceec44e1163c4a78
- scrub/k2006/Side_38.png SHA-256 8691eac49ea440c10d43439ae11232f27d30b9788836412ee210ac5d52f1d4cd
- scrub/k2006/Side_40.png SHA-256 aeeb89a2fafd48974ca426f3be925ee70eac60bacaf8133d7b92fc6dd2c61c7f
- scrub/k2006/Side_41.png SHA-256 469d10ee0cb73c0c58ee930dcf106104a9301460c6f30ee500c5133ffe11461c
- scrub/k2006/Side_42.png SHA-256 1b5b519fa78e2e20c2084b4dd519b9ab91a021776e5505f4fb075dedc6502f20
- scrub/k2006/Side_43.png SHA-256 a976681c011ee6ca31ff4530c74a18d73d86fa103e0334280edcb114e5b059e5
- scrub/k2006/Side_45.png SHA-256 eb14609d709b2c8253c14ba306242270ca6b861f04ae2b28da2a1d6033044a7c
- scrub/k2006/Side_49.png SHA-256 d993c27dc22f7316cfb427ba8d2826858a55b74181f4bfac6a4b3eba3c784126
- scrub/k2006/Side_51.png SHA-256 c89d67d64b9e899603d6771b770b1acba16a11af3cff47ac71db2885f5be46ad
- scrub/k2006/Side_52.png SHA-256 d76cdde5cf596396ae41f7c06ac4896c39bd283c211eb0fe93147fb74cc4a2cc
- scrub/k2006/Side_53.png SHA-256 d7affcb2faa80ba73a6b6a617f39b75a47aa5d5cf317fe6b5bbe7c90194e56f1
- scrub/k2006/Side_54.png SHA-256 774bdcd708342919ad325abf50201f81e320f67d70bee0ebf9166b852b0e64ca
- scrub/k2006/Side_55.png SHA-256 dc0723f1f16777a4b22a4322df4c49d29c8d54997914ea1cc9f098ccff98ae20
- scrub/k2006/Side_56.png SHA-256 5ebebabddef414adfd7a8348c28442e2fa536f67d35dd3ece4ae744b7519558d
- scrub/k2006/Side_57.png SHA-256 2b81e5ab824484f27f7e0aa6b82926287b4276454473e1139862a422ba584149
- scrub/k2006/Side_58.png SHA-256 a3f9eda9fce2974d3e01d32c5ed2515971cdff194df2ebb6f06b34412497cf08
- scrub/k2006/Side_59.png SHA-256 f35e5faf19520d8d6b41103405433206983634c20d276930c920aa442edddbff
- scrub/k2006/Side_60.png SHA-256 1f27b7bd83617c8394601ec0d85b128342808659b84b9a5a3c3196b85b148814
- scrub/k2006/Side_61.png SHA-256 d03d60c0795470e6ce682894219d1852fe1093f0d903684106b7057b556b8fb6
- scrub/k2006/Side_62.png SHA-256 e0cff49b84b16184f24e1abb4c83209ad93b95f3937955ef46aed9e21ccfb05e
- scrub/k2006/Side_63.png SHA-256 1daf1aa7bbcd34e01617f8d3ab16b416ea1571009d9615a92172552ecbb79845
- scrub/k2006/ThreeQuarter_38.png SHA-256 731432975d91a836b78755e4d0c26a185452c6e4dc748265915f4e093bdfd71f
- scrub/k2006/ThreeQuarter_40.png SHA-256 51f9051dd1684e5d7a3b99e74a4dca86fc7ca7bbbb740408c7af9422cb77ba43
- scrub/k2006/ThreeQuarter_41.png SHA-256 bdc41832b676410ba122a8a6eb469122bfe712195c0776a531a673e3e6dc7518
- scrub/k2006/ThreeQuarter_42.png SHA-256 4f5e9523ddfa7336062d96027b23639d512243a9e0908f6e154b64200bf396a0
- scrub/k2006/ThreeQuarter_43.png SHA-256 4c8f91a3efdca4981aa181147cda84242f6900546145479b2d23512de1a69633
- scrub/k2006/ThreeQuarter_45.png SHA-256 f0fd97132b6be04842ab00d95000061c39415ae6821d2fe36f26beb0b65a0c73
- scrub/k2006/ThreeQuarter_49.png SHA-256 1f437414e393b5437d2f6a3a2596df800a39611b888afb812ddeed89f6be49dd
- scrub/k2006/ThreeQuarter_51.png SHA-256 116b9a54891483add35dd24c8149a59199e55083be09cde3698e7ca812d9904b
- scrub/k2006/ThreeQuarter_52.png SHA-256 9247c96a6e7f1edc967abdf9485a33987f8b4c8c8645c42b96940f2d6352eca6
- scrub/k2006/ThreeQuarter_53.png SHA-256 62843cab536bffcbbeb6a872e202ac29a937596cbe17adac2a21067fade0998f
- scrub/k2006/ThreeQuarter_54.png SHA-256 52a1050079dbfd8cedcd10f7ad3b50af5d78d6d4fce7943703a72680dc83d73c
- scrub/k2006/ThreeQuarter_55.png SHA-256 fde435487f62c1e75b0e2b2633009dae7fddb56e5967a6db8cc50f2dab523956
- scrub/k2006/ThreeQuarter_56.png SHA-256 b87ec18324623fe205620ed924219a89b16825552e3a5355a4ddaa71900b5d2a
- scrub/k2006/ThreeQuarter_57.png SHA-256 ec127edbb593d47fc6a6a8527482b7949f0a8c3bb0357f4ef4e9bf639c97ccf5
- scrub/k2006/ThreeQuarter_58.png SHA-256 d168f5e0330a51bf245d2fc2ab4f6361110f596e24b0dba47e883ae672de6ed2
- scrub/k2006/ThreeQuarter_59.png SHA-256 68b7bc9e7644484573bab98ab491da289713603f1710d3e8b51f04f9562fe2f6
- scrub/k2006/ThreeQuarter_60.png SHA-256 92b6f83cf636c9d2393bc5a0276de5d603c3acc87b64ed532c59a83ffba86ee7
- scrub/k2006/ThreeQuarter_61.png SHA-256 ef58ef18b70c4a574c4d483c9626c7bba286bceb04a646f75335fc5369b8c6ba
- scrub/k2006/ThreeQuarter_62.png SHA-256 d8d46b7ca371265a061ea747dae448df5f2c6123d0e2a809fb5f7083a9dacaca
- scrub/k2006/ThreeQuarter_63.png SHA-256 d2e0dbbd6c71b3880ffa1d88dc04b34075cc1900838444c8b4c8a4e0a52b6171
