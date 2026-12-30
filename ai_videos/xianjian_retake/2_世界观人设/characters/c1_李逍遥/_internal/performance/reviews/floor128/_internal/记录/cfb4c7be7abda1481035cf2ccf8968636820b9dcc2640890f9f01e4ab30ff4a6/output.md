---
worker_id: floor128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k2006_toe13_r8
status: complete
blockers: []
confidence: high
---

# 李逍遥 · 退走未成 · toe13 独立复验

结论 k2006 toe13 动作=通过 美术=未审

**右掌能随身下探、回收，原先两处反向跳动都已消除。** 肩肘腕、下肢和支点保持不变，可以作为退走失败的 Unity 替身排练参考。背面近景仍有指尖擦入布面的局部问题，详见下文。电影美术另审，未选用电影图，正式 Web、真人身份和用户确认均未审。

|核查内容|本轮判断|实测依据|
|---|---|---|
|原作与改编边界|通过|失败后回到原位，未引入额外受击或离场|
|main 主动作与支撑|通过|双脚交替，左手短撑，右臂平衡，起身收回|
|右手连续性|通过|逐帧、细分时刻和换机位均无原先的掌向突变|
|特效|通过|无额外法术、兵器、受方或命中效果|
|工程复用与双版|通过|私有重开、机位与开关、改参、复位及两次完整播放均完成|

## 右手复验

[下探 U40–43](k2006_toe13/右手复验2.png)和[收回 U53–56](k2006_toe13/右手复验3.png)每行对应同一帧。从左至右为私有工程 Back、FieldBack、High 裸动作与交付 Wide 彩色版的原尺寸局部。背面能看到手指连续掠过腰侧，原先 U42 的反挑和 U55 的折回已消失。[起手 U32–37](k2006_toe13/右手复验1.png)和[归位 U63–66](k2006_toe13/右手复验4.png)也能连起来。

|帧间隔|同版右腕高度变化|上版食指尖高度变化|本版食指尖高度变化|上版与本版掌长轴转角|
|---|---:|---:|---:|---:|
|U33 → 34|−51.22 mm|−138.05 mm|−63.11 mm|40.21° → 16.85°|
|U41 → 42|−32.57 mm|+94.81 mm|−51.21 mm|54.81° → 9.78°|
|U54 → 55|+41.49 mm|−74.91 mm|+38.21 mm|49.22° → 5.31°|
|U64 → 65|+26.52 mm|+62.16 mm|+38.46 mm|17.13° → 10.47°|

- **全段。** 按本人重开所得 motion.tsv 和 limbs.tsv 计算腕到食指尖的方向，以 k2006.anim、Consequence.cs、Limbs.cs 的掌向与指节复算手掌长轴和完整旋转。U0–81 腕到食指尖连线的相邻最大转角从 52.22° 降至 13.94°，峰值在 U57 → 58。掌长轴最大 22.88°，完整三维旋转最大 26.26°，均在 U31 → 32。三者口径不同。该段连续三次掌轴变化为 22.7°、22.9°、20.4°，是沿同一方向的快速下摆。食指尖单帧最大位移 113.71 毫米，出现在 U34。复算指尖与实表相差最多 0.0107 毫米。见[全段对比](k2006_toe13/逐帧右掌与食指.tsv)和[腕肘轨迹](k2006_toe13/右腕轨迹.tsv)。
- **降速复用。** 此次用连续俯仰和内收量控制掌向。按曲线每 0.2 帧复算一次，掌长轴最大步进 4.68° 以内，完整转角最大 5.30° 以内。缩到 0.02 帧时最大完整转角 0.530° 以内，掌面参考向量投影长度始终大于 0.606。原先两处没有再出现跨弧跳变。见[细分时刻复算](k2006_toe13/小数帧转向复算.tsv)。小数帧是独立几何复算，Unity 补拍和视频均取整数帧。
- **近景留注。** U35–41 右手四指的部分末节先后与腰封外层和缠布擦叠。主腰封以骨盆坐标的竖轴为中心，沿等高径向量取网格，最大内缩约 24.48 毫米，出现在 U37 的中指末节。它表示布面与指尖沿这条方向的差值，不能当作碰到人体的深度。腰封主体、五圈布带和结头没有与掌心、腕带或右袖相交。未对软带尾作同样的测深。正片若切右腰近景，让指尖稍向外掠过或让布料随手让位。全身排练时右手仍在腰侧找平衡，未充当支撑，故不阻塞本次动作参考。见[指尖和腰封](k2006_toe13/右手与腰封.tsv)、[交点记录](k2006_toe13/腰封交点.tsv)及[主腰封径向记录](k2006_toe13/指尖与腰封径向.tsv)。

## 未改部位与支撑

[六表逐列对照](k2006_toe13/六表逐列对照.tsv)按 toe12 发布、toe13 发布、toe13 私有重开三份核验。新包的六表和 U51 七张重开校准图分别与本版发布件逐字节一致。对比两版 ZIP，变动在 Consequence.cs 与本项场景，动作曲线、网格定义和关节求解文件未改。下列对照用旧签中已核实的原件。

- limbs.tsv、cameras.tsv、transition.tsv 整表不变。其他三表只有 U28–69 共 42 帧有差异。motion.tsv 仅改 fingertip 和 weaponTip 的 XYZ，contacts.tsv 仅改 tip 的 XYZ，ground.tsv 仅改 Rhand。三组端点在同一帧完全相同，空手没有兵器。每帧右手最低点仍高于地面，最低 U51 为 401.983 毫米。
- 逐帧重建两臂、左右手掌指节和双腿。与上轮同口径，82 帧 59,368 组四肢配对，排除同侧踝周缝合后无表面交点。前臂、手组与腿组最低点对实测表最大差 0.0056 毫米。见[表面结果](k2006_toe13/表面交叉.tsv)和[交点表](k2006_toe13/表面交点.tsv)。本项检查范围不含腰封，右手与腰封另列。
- 肩肘腕、髋膝踝与袖裤靴网格均未改，重新计算的左臂关节表与旧表相同。按此沿用本人 toe12 的[旧交点逐组复核](k2006_toe13/旧交点复核.tsv)、[右袖与右腿净空](k2006_toe13/右臂右腿净空.tsv)、[双腿配对](k2006_toe13/双腿交叉.tsv)和[双靴实测](k2006_toe13/双靴和小腿.tsv)。这些表为核验后复制的既有证据。旧 43 组交点未复现，右袖到右腿最近 U50 为 13.54 毫米，U51 为 29.17 毫米。左臂对左腿轴距最小 198.96 毫米，左踝与右膝最近 U58 为 217.39 毫米，双靴和异侧裤管均未穿插。
- 左掌组 U45–51 距地 0.678 毫米，腕心这七帧最大位移 31.21 毫米，符合短撑。U45–57 右脚保持 66° 提跟，靴前端未横移。U57 左靴落地，U58 右靴再离地 8.815 毫米，U63 最高 119 毫米，U69 落地。全程至少一足在地。见[投影与离地](k2006_toe13/measured.tsv)、[左臂和膝](k2006_toe13/joint_check.tsv)、[右膝与靴尖](k2006_toe13/右膝与靴尖.png)、[彩色足部](k2006_toe13/foot_Composite.jpg)与[灰白足部](k2006_toe13/foot_White.jpg)。仅由几何判断接近支点，不推断整掌锁死或受力数值。

## 原作、工程和播放

先核对七份本人历史动作报告和对应审计副本。两份原实机采集 flee128_a、flee128_b，PID 61380、58612，采集记录结束码均为 23。核对原片、事件、输入和存档的全部摘要，重解 F108–137 各 30 帧，原片与全幅表分别逐字节一致。沿用同一冻结并另存本版凭据，未新增游戏复玩。冻结中 detail.png 位于原 k2006_floor03 目录。见[全幅](k2006_toe13/flee128_a_全幅.png)和[首遍摘片](k2006_toe13/replay.jpg)。

F0 取 5630 毫秒 player 0/5/0。F123–125 在 5670、5710、5750 毫秒，李面朝左上向右下共退约 (+12,+6) 像素。F126、127 在 5790、5950 毫秒，失败提示与低身同屏。F128 即 6070 毫秒已回原位，随后同伴出手。未见李再次受击、离场或发功。U23 至 U49 骨盆在 Wide 中从 (999.78,557.97) 移到 (1210.85,812.69)，U45、51 对应原片短低势，U58 起身，U66 近直立，U74 水平回位，U81 骨盆投影同 U0。左右手别、鞋尖制动、如何撑回属于补演。原片不能辨认身后短段、膝盖支撑深度或右手指向。

- **重开和改参。** 清单 79 项全部验过，私有工程依次执行 check、test、test，均返回 0。Unity 6000.7.1f1，NVIDIA RTX 5000 Ada Generation Laptop GPU。Assets/C1/LibraryC1/k2006/k2006.unity 有 12 条曲线，缺失 0，臂限位及腿伸长均 0。U51 步长加 0.015 米，响应 0.01473872 米，复位误差 0。转向 42° 时目标漂移 0，接触点改变 0.04075279 米，姿态响应 0.05762948 米。核心开关可关，U51 的 Hero 裸动作、核心与完整效果图相同，符合本拍无额外特效。日志中有 C1/Studio 着色器不受支持的警告，本机实际校准图像与发布件相同，未见缺材质，不据此推断其他硬件兼容性。
- **衔接和切机。** 日志记录 184 次衔接采样。Run、Sidestep、Guard、Clinch 表各 65 帧，限位和伸长为 0，仅 Sidestep 见约 −7.45×10⁻⁹ 米的浮点尾差。这些是衔接测试，原作不另设成功离场分支。见[校准](k2006_toe13/proof.jpg)、[机位和效果](k2006_toe13/angles.jpg)、[五向](k2006_toe13/space.jpg)。Contact、Side、Hand、ThreeQuarter 各补 24 帧 1280 宽 Body 图，Back、FieldBack、High 各补 18 帧 1920 宽 Body 图。见[复查缩图](k2006_toe13/复查缩图.jpg)和上方右手局部。
- **双片实播。** 每条 H.264 无音频 MP4 均为 1920×1080、50 fps、82 帧、1.64 秒，时间戳从 0 至 1620 毫秒每 20 毫秒一帧。两版采样表逐字节相同，白模的 960×540 解码 RGB 最大通道差 0。逐图检查[同步拍点](k2006_toe13/clock.jpg)、[彩色 U38–65](k2006_toe13/color.jpg)及[灰白 U38–65](k2006_toe13/white.jpg)。首次并排离屏缓冲原速、四分之一速实耗 1.793311、6.560618 秒，最大调度偏差 141.64、121.09 毫秒。Unity 退出后两条均再用 ffmpeg -re 完整播放，第二轮并排原速和四分之一速实耗 1.698622、6.570648 秒，最大偏差降为 58.52、27.32 毫秒。主机时钟有抖动，两轮每条片的 82 个时间戳和解码画面摘要全部一致。运动测量以原帧时标为准。无外部服务或共享工程操作。

## 凭据与 SHA-256

C 为 ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥，W 为 C/_internal/performance，R 为 W/reviews/floor128。发布件相对 C/actions/k2006_退走未成/Unity/toe13。私有副本位于 W/runtime/blind_floor128_2006_toe13，重开和补拍文件相对副本中的 _internal/performance/renders。

- flee128_a.mp4，PID 25144，返回 0，实播 2.4674 秒，SHA-256 10eb3816a7e69d80046b98e02851fef771754d167887384d92af13d93408cf30

- k2006_Wide_Composite.mp4，PID 30500，返回 0，实播 3.6003 秒，SHA-256 1d48c8a941b32ed847a0dfa9b0e3048733ce5076afc5cb774f0322900d9fbb6d

- k2006_Wide_White.mp4，PID 34856，返回 0，实播 5.5416 秒，SHA-256 0251ae4419b17f0f64a4acbb42ac7c65b3fca9c5c0af9f3469c986ea5078fa87

- k2006_Wide_Composite.mp4，PID 70400，返回 0，实播 2.4305 秒，SHA-256 1d48c8a941b32ed847a0dfa9b0e3048733ce5076afc5cb774f0322900d9fbb6d

- k2006_Wide_White.mp4，PID 67268，返回 0，实播 3.4702 秒，SHA-256 0251ae4419b17f0f64a4acbb42ac7c65b3fca9c5c0af9f3469c986ea5078fa87

### 版本与实机

- k2006_toe13_Unity.zip SHA-256 1638da34faebbdfc177836eab7ca67849a0ad8a7d5b7a8520e98285233610367
- SHA256SUMS SHA-256 66e246a870d1e7c213cb24e7011c70b2ade0b4351a6085dcf733f05e431f3112
- R/k2006_toe13/冻结.md SHA-256 1c746a308e1e48f366c4193c2d351790132f944e2d04b28ebcdc4d79950abde8
- W/takes/flee128_a/frames.dat SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_a/events.tsv SHA-256 d484492e937ac138eba70a957b44b3637fb2a00a061e8c3bc6bad28ca346be0c
- W/takes/flee128_a/inputs.txt SHA-256 fec8f85862b669bcdcdfbaa93276d780434e1ff213d9bad6d5e5359a8905d9ea
- W/takes/flee128_a/1.rpg SHA-256 084cbb6c664b32da1217e3a9e54f1fc716fca4f16b2067e816c278a6e9b8a5a4
- W/takes/flee128_b/frames.dat SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_b/events.tsv SHA-256 d484492e937ac138eba70a957b44b3637fb2a00a061e8c3bc6bad28ca346be0c
- W/takes/flee128_b/inputs.txt SHA-256 fec8f85862b669bcdcdfbaa93276d780434e1ff213d9bad6d5e5359a8905d9ea
- W/takes/flee128_b/1.rpg SHA-256 084cbb6c664b32da1217e3a9e54f1fc716fca4f16b2067e816c278a6e9b8a5a4

### 历次实签和对照

- R/output.md 与审计副本 SHA-256 620de903fb315d38cdac6949c4e48704ac5da31791f465c075c6a3f828e03adc
- R/support05.md 与审计副本 SHA-256 ccb21c69801c6b8cd11506f48290c3773e316252eaa164c142264d7e212cee58
- R/support07.md 与审计副本 SHA-256 2e9fdccb95ffee2e97ff8c12a800cf7cd18a84f2e9b057f414a11a1139c9989d
- R/support09.md 与审计副本 SHA-256 6c034c95ae525438cbaf661707e4079535f1172977fb73512b3056b865ca5bce
- R/toe10.md 与审计副本 SHA-256 9edad8d1e33e5590156be660489e4d16aa0f473060d67cee03f8b88a32a47ba7
- R/toe11.md 与审计副本 SHA-256 b68cbb633326728f342f96ad23a560a8654e851007c6b6a6b4ae49a8eb23312b
- R/toe12.md 与审计副本 SHA-256 d127c8a3838c8037a24cdde50643a1387b70d293dfd8b05239c2d25153f2cfb2
- R/k2006_toe12/冻结.md SHA-256 1c746a308e1e48f366c4193c2d351790132f944e2d04b28ebcdc4d79950abde8
- R/k2006_toe12/表面交点.tsv SHA-256 200a39e8e9d9b3e51176f23914908b9970633f98b25dc0e296f52783d6d9be1b
- R/k2006_toe12/双靴和小腿.tsv SHA-256 c613cb4dbfd02426b9cda5c8127803c808af39a18251c9114c40f904185ccaba
- R/k2006_toe12/双腿交叉.tsv SHA-256 d95f0ffd45c9924dc1b99490e86e4695a03e3ec684cc723418cd6fe92867dc6e
- R/k2006_toe12/双腿交点.tsv SHA-256 40b2941f559383a7bcc7c6f7f271c0934147dc6692c62e43964d05aadc1e2034
- R/k2006_toe12/joint_check.tsv SHA-256 50f636408c6ed4ce497e22c9a1ff5bbd75fb9db64857c1b64de7fabaa40b92f3
- R/k2006_toe12/右臂右腿净空.tsv SHA-256 cffc1ac8ce039689773dfa20cb125072d2456330f4c0b1903cc29e27205d166e
- R/k2006_toe12/右臂复算.tsv SHA-256 d03e1ae26ae6c68800504c7f6606093abccf6b3a5b9b4f7fe98528828fd129d7
- R/k2006_toe12/旧交点复核.tsv SHA-256 f183a14e1d751af8971700a08a7927921ed7ae717b0ac13f87d97c0e0d3489e4
- R/k2006_toe12/右掌方向复核.tsv SHA-256 222803d843ecff172e217a3d4057f753d2fbb2d8eb940b06062e0f328cc2b3b5
- R/k2006_toe12/右腕轨迹.tsv SHA-256 e43d8f822fd1d8e8c06013750b190c12e2d15c355be4131a829b50bf342449d6
- R/k2006_toe12/右掌换向.tsv SHA-256 a5de14d665f619c9d3e9d2df37ae0a2a15fe2bdb097a946f88bdf6f1099d84fa
- Unity/toe12/motion.tsv SHA-256 b2a22b9b6a1392c1a98e3d60033584dc49faac7a48cc2b7c83de6d00c1c826e5
- Unity/toe12/limbs.tsv SHA-256 44709ce66cb7e3c76abd0cbacbe6a3a377460fc3c80d7387e658d245583a06e1
- Unity/toe12/contacts.tsv SHA-256 f756b784fd03f93b887ab034133fcbbb64af888cc055aa5455670f2e056be3ad
- Unity/toe12/ground.tsv SHA-256 d4c3a972b87d8b7e6e35eaa0d681247bbab713f54d6020718b27b88252ed6884
- Unity/toe12/cameras.tsv SHA-256 914176e9c1823f3c73203326d1ac9ebafbd66ee648a77a9b4e60182d2372317a
- Unity/toe12/transition.tsv SHA-256 d9816bf64bf3242637c32855df4d89ba8ef5b5dc6e8eecabad8eae6dc4c4d1cc
- C/actions/k2006_退走未成/k2006_退走未成.md SHA-256 541ca9da3814049fbf3108d02eb9f4a78a0762eaac0688cdeb3892cf070566f7
- C/actions/k2006_退走未成/ref/原作观察.md SHA-256 10139c15b76eae7a6c2f1783f3e5c1fd13dc4bc8c19d48bba9d1d08f8bccf782
- C/actions/k2006_退走未成/支撑核查.md SHA-256 008b0a78e06933cafb60a8e63f9c078ef6d223beb1a3dd57ac8a30dce948495f
- C/actions/k2006_退走未成/版本记录.md SHA-256 754cce0862fa3e533ac79fe703025e8568b98fa0eef2f6baa82fbe890df0fe15
- C/actions/k2006_退走未成/Unity/toe13/说明.md SHA-256 f2c6f139eac0d4f75b3fe0e6931a5055e54136b8f97f3232611a58656d70572c

### 本版发布件

- angles/Back_Composite_0051.png SHA-256 ef8f297862de17fbba1c967c2ebf01d05409a429ee2d388c15f7067dcb29e820
- angles/Contact_Composite_0051.png SHA-256 4eee5b9c9216c1155844189c16ce7c055ce81b538de399ff368b7d20210b3bac
- angles/Face_Composite_0051.png SHA-256 e319a2a760f1c6fed0b9d45b24d3875e44476a57cd04c425b5df1e7ec5ce7abc
- angles/Hand_Composite_0051.png SHA-256 cedaf9a1918dd57fabb65c96a45261ac9cae086c2b796c61288f89f2380b6647
- angles/Hero_Body_0051.png SHA-256 08f7c045ecf6380ab4af9cf279a309086c4282e75abde91891e20e78d2242f85
- angles/Hero_Composite_0051.png SHA-256 08f7c045ecf6380ab4af9cf279a309086c4282e75abde91891e20e78d2242f85
- angles/Hero_Core_0051.png SHA-256 08f7c045ecf6380ab4af9cf279a309086c4282e75abde91891e20e78d2242f85
- angles/High_Composite_0051.png SHA-256 2f8d75a5ced7f6b8e715c21fe82cdce9a06dbab16ecca8ac4b28109ae143eaba
- angles/Side_Composite_0051.png SHA-256 b346e8b7693c16ea07a6e40de52ac98407f9013f6e69442c65791fcf2b614885
- angles/ThreeQuarter_Composite_0051.png SHA-256 6913fd50c8a485730d5db9820bfa86accd6277e5d7810b6d3a109e31512f78b1
- angles/Top_Composite_0051.png SHA-256 a55d7ef8501f7987e1e8ca0133ec59ccc7b041cea28456cd566a645d54658699
- cameras.tsv SHA-256 914176e9c1823f3c73203326d1ac9ebafbd66ee648a77a9b4e60182d2372317a
- Composite.tsv SHA-256 049933f8aa067ceeb31b339f638131611cd3a991d4c83c5b946718ee2cc29008
- contacts.tsv SHA-256 b05385f0918eebd66f8b0943357efe50b0349e526daf6638a29a823823561c18
- geometry/High_Composite_0051.png SHA-256 2f8d75a5ced7f6b8e715c21fe82cdce9a06dbab16ecca8ac4b28109ae143eaba
- ground.tsv SHA-256 8c18af1ff560103f1e9a8b98c4d610c58586b1bc2bf712e9cd1d908be96f6317
- k2006_toe13_Unity.zip SHA-256 1638da34faebbdfc177836eab7ca67849a0ad8a7d5b7a8520e98285233610367
- k2006_Wide_Composite.mp4 SHA-256 1d48c8a941b32ed847a0dfa9b0e3048733ce5076afc5cb774f0322900d9fbb6d
- k2006_Wide_White.mp4 SHA-256 0251ae4419b17f0f64a4acbb42ac7c65b3fca9c5c0af9f3469c986ea5078fa87
- limbs.tsv SHA-256 44709ce66cb7e3c76abd0cbacbe6a3a377460fc3c80d7387e658d245583a06e1
- motion.tsv SHA-256 0bb00e6d30e7db4baa9355b980fadb1e5d11a3c5de64597727cb84edb8949bfe
- reopen.txt SHA-256 548478414528687103a6b83988c72883af0cd93a5ba2a689deee4f0d8ab44e30
- sequence/Wide_Body_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Body_0013.png SHA-256 7e800f9715740191fc2752efdbfe2b44973b3882840485d7f8c5d222aa97fbfa
- sequence/Wide_Body_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Body_0032.png SHA-256 30bf9a3c34d3811f529e54be3902b59ff7c0b6908e813053398f6c0bc38910f6
- sequence/Wide_Body_0039.png SHA-256 0cc4e53a1d31fb4efb97ef20afba0856369793e0a415325db3de6fa9b8e02bd0
- sequence/Wide_Body_0045.png SHA-256 a8fdebfd2d4b354aa8371f497a16aa62a7068ea88d9c7c6af781f702f1c3d5f5
- sequence/Wide_Body_0051.png SHA-256 e7c5c711fdce9382eee785066f45270d73a9d8f1c411d2d130212f45992fad25
- sequence/Wide_Body_0058.png SHA-256 09b6b1620fe8a8b5342bc40c0fc8321af02c0d8f818ba0256150f3397cc645a0
- sequence/Wide_Body_0066.png SHA-256 19b0fd76df90b1e44f553c55b702f5565d82f9f3107ef33246c4a2b417f91e45
- sequence/Wide_Body_0074.png SHA-256 c65923cb1732ce698636e2965a56246e2428a1627fc57631c848329c0d0d841f
- sequence/Wide_Composite_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Composite_0013.png SHA-256 7e800f9715740191fc2752efdbfe2b44973b3882840485d7f8c5d222aa97fbfa
- sequence/Wide_Composite_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Composite_0032.png SHA-256 30bf9a3c34d3811f529e54be3902b59ff7c0b6908e813053398f6c0bc38910f6
- sequence/Wide_Composite_0039.png SHA-256 0cc4e53a1d31fb4efb97ef20afba0856369793e0a415325db3de6fa9b8e02bd0
- sequence/Wide_Composite_0045.png SHA-256 a8fdebfd2d4b354aa8371f497a16aa62a7068ea88d9c7c6af781f702f1c3d5f5
- sequence/Wide_Composite_0051.png SHA-256 e7c5c711fdce9382eee785066f45270d73a9d8f1c411d2d130212f45992fad25
- sequence/Wide_Composite_0058.png SHA-256 09b6b1620fe8a8b5342bc40c0fc8321af02c0d8f818ba0256150f3397cc645a0
- sequence/Wide_Composite_0066.png SHA-256 19b0fd76df90b1e44f553c55b702f5565d82f9f3107ef33246c4a2b417f91e45
- sequence/Wide_Composite_0074.png SHA-256 c65923cb1732ce698636e2965a56246e2428a1627fc57631c848329c0d0d841f
- sequence/Wide_Core_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Core_0013.png SHA-256 7e800f9715740191fc2752efdbfe2b44973b3882840485d7f8c5d222aa97fbfa
- sequence/Wide_Core_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Core_0032.png SHA-256 30bf9a3c34d3811f529e54be3902b59ff7c0b6908e813053398f6c0bc38910f6
- sequence/Wide_Core_0039.png SHA-256 0cc4e53a1d31fb4efb97ef20afba0856369793e0a415325db3de6fa9b8e02bd0
- sequence/Wide_Core_0045.png SHA-256 a8fdebfd2d4b354aa8371f497a16aa62a7068ea88d9c7c6af781f702f1c3d5f5
- sequence/Wide_Core_0051.png SHA-256 e7c5c711fdce9382eee785066f45270d73a9d8f1c411d2d130212f45992fad25
- sequence/Wide_Core_0058.png SHA-256 09b6b1620fe8a8b5342bc40c0fc8321af02c0d8f818ba0256150f3397cc645a0
- sequence/Wide_Core_0066.png SHA-256 19b0fd76df90b1e44f553c55b702f5565d82f9f3107ef33246c4a2b417f91e45
- sequence/Wide_Core_0074.png SHA-256 c65923cb1732ce698636e2965a56246e2428a1627fc57631c848329c0d0d841f
- sequence/Wide_White_0002.png SHA-256 0088bd94b92766f18fc7321e16117b16c71641442e6a2b34f05a1fa445f1ed2a
- sequence/Wide_White_0013.png SHA-256 e4e626f8165a55bd588f29c10027af7ffbf83005b2f1d5221938e087a2e63539
- sequence/Wide_White_0023.png SHA-256 8e4f42ea71a8917c4ba89ecfe817d1f22a7b34d9a1d76249dde1ee13077a7882
- sequence/Wide_White_0032.png SHA-256 3a1fefb8c9643d93acea0b523b8e4468e8d65a6eb58476e98c061d0a5c0d2320
- sequence/Wide_White_0039.png SHA-256 ba9846713a0fec19eae50cedb8db0463d323c0adeb3b5bbb5e5b6ebd82d4c3f5
- sequence/Wide_White_0045.png SHA-256 270cb1ee429f5e62cf4eb15ebbaed6b8c2b7ae5c816c2bb26664a9d9dcf1355c
- sequence/Wide_White_0051.png SHA-256 8f50b72a039a5750614bdb74cf2d79018b1dfe9d7fee827c0ad78af659e7e64a
- sequence/Wide_White_0058.png SHA-256 b78b9d6cdb5a38fcd08d775f99812a0bed409017e4db220ee135b3053726c9e6
- sequence/Wide_White_0066.png SHA-256 1867346db29f4599fced5fd86a2d0474fa13befa98e692f4be79e6b045c9e478
- sequence/Wide_White_0074.png SHA-256 8893a8fb52b416ca6db428bbc22e1a066e1245b5ddd708cb0ae17de975d6a253
- space/FieldBack_Composite_0051.png SHA-256 76799efef78367bbf0de91682ec6337b84927c98a74db922ae9e9b8058e7a697
- space/FieldBack_White_0051.png SHA-256 6da8984d6b714c1012ca65f8f4ebb928b5527aa3fd12aa65de780f278d46cba1
- space/FieldFront_Composite_0051.png SHA-256 a21c95dd3cdc88bdbb03e3f7c5fdfc96d77dbe108b4a9b4814ce9d6fdb850b14
- space/FieldFront_White_0051.png SHA-256 c9a1cfb031a8ec9f4bfa01658a4c02b2da381af377831519eed1b4821a4592ce
- space/FieldSide_Composite_0051.png SHA-256 c929457c916871acea8e0f2cefdc53837afdabc941060bee644bc93de93ae883
- space/FieldSide_White_0051.png SHA-256 a5862cb6b7d9fce2262a866ef018d6e3b16b14e89a8641c6c3d98f73b8066b59
- space/FieldThree_Composite_0051.png SHA-256 51c0c4edf3e194985852ddbaa4c9253efc8906480f37cc86045adc28ee45db95
- space/FieldThree_White_0051.png SHA-256 41d9221a6bbc57c41016950dff0e44454c80625df2e9e43e54e7d8c2244c5c2f
- space/FieldTop_Composite_0051.png SHA-256 a8ed71766575382c05b3c92644bd028d700dcc2af324b03ac5106a60aee6e290
- space/FieldTop_White_0051.png SHA-256 bcc66f22af4f21708b748c904fa8abd18b6cb25937328dd202a3ddf596c46614
- transition.tsv SHA-256 d9816bf64bf3242637c32855df4d89ba8ef5b5dc6e8eecabad8eae6dc4c4d1cc
- White.tsv SHA-256 049933f8aa067ceeb31b339f638131611cd3a991d4c83c5b946718ee2cc29008
- 一致性.tsv SHA-256 eca0ff868f84af9cc8bc2c4ca0a2cc8897c934db88e9e4c39e3d9200c51b0202
- 双版复验.tsv SHA-256 79903d69a39a4e1c4195d0017c497911cb19bf9856a5bd1c9e53be76720765b1
- 播放检查.tsv SHA-256 be4ae394de039e5a50db565d4a12e696c87a9f43eeb22f84d0294f1b85a9e637
- 逐帧对照.tsv SHA-256 60bf12d969cacb0281d53849e710ef5b68eb2f9e1b212c70bd99ce52436ed626
- 重开实测.txt SHA-256 548478414528687103a6b83988c72883af0cd93a5ba2a689deee4f0d8ab44e30

### 独立重开与运行

- W/runtime/blind_floor128_2006_toe13.log SHA-256 56953d07bff9e34f0a134c4c5ae9613891c8a8f9d431bef2277d8876f5d74845
- W/runtime/blind_floor128_2006_toe13_scrub.log SHA-256 2a7e381554313dced75a5fe279f10170e050f470956d7f15bb74868cf0aad88a
- W/runtime/blind_floor128_2006_toe13_wrist.log SHA-256 b907719c7788a10537bacc5f1e8fbb42fa52e9bb3686f5050ffffac56bf66f30
- Assets/C1/Consequence.cs SHA-256 9221ca8a3f186ca3d34d35eadef1f8cf279989fc803728910d0a1ee64fa74c04
- Assets/C1/Limbs.cs SHA-256 9f396ff7e6f6ea4dc79e8f70cbf284da5f289b7c0364054ec3f0bf00efd72138
- Assets/C1/Workshop.cs SHA-256 b5e1e8df43533127fdc0ce26ebecf43302665e7d85b30298bfba95863df17696
- Assets/C1/Performer.cs SHA-256 a8e25bac5dda82a7935d59d0baf5797aeb30882aaacd39654cb62ac96c3755ba
- Assets/C1/Transition.cs SHA-256 4a3a075f8ac1989e5773c571eedf3aba6cad92f6c90697a9bfe60c08bbf5cbf5
- Assets/C1/LibraryC1/k2006/k2006.anim SHA-256 e4fc3fe7f4fb0e99796e98895d7a5428abf2797f3702d99b59bfe2d8cc6e4897
- Assets/C1/LibraryC1/k2006/k2006.asset SHA-256 fcad2c9cc7407516ec48227b5f7c3247d2bd7db9c8765025eb23c632824e6a44
- Assets/C1/LibraryC1/k2006/k2006.unity SHA-256 c61a7549a4745ed40579ac894f8d1458418b471ff33710e2c58f6c85b989ecb7
- proof/k2006/reopen.txt SHA-256 548478414528687103a6b83988c72883af0cd93a5ba2a689deee4f0d8ab44e30
- proof/k2006/motion.tsv SHA-256 0bb00e6d30e7db4baa9355b980fadb1e5d11a3c5de64597727cb84edb8949bfe
- proof/k2006/ground.tsv SHA-256 8c18af1ff560103f1e9a8b98c4d610c58586b1bc2bf712e9cd1d908be96f6317
- proof/k2006/contacts.tsv SHA-256 b05385f0918eebd66f8b0943357efe50b0349e526daf6638a29a823823561c18
- proof/k2006/cameras.tsv SHA-256 914176e9c1823f3c73203326d1ac9ebafbd66ee648a77a9b4e60182d2372317a
- proof/k2006/transition.tsv SHA-256 d9816bf64bf3242637c32855df4d89ba8ef5b5dc6e8eecabad8eae6dc4c4d1cc
- proof/k2006/limbs.tsv SHA-256 44709ce66cb7e3c76abd0cbacbe6a3a377460fc3c80d7387e658d245583a06e1
- proof/k2006/reopen/Hand_Composite_0051.png SHA-256 cedaf9a1918dd57fabb65c96a45261ac9cae086c2b796c61288f89f2380b6647
- proof/k2006/reopen/Hero_Composite_0051.png SHA-256 08f7c045ecf6380ab4af9cf279a309086c4282e75abde91891e20e78d2242f85
- proof/k2006/reopen/Side_Composite_0051.png SHA-256 b346e8b7693c16ea07a6e40de52ac98407f9013f6e69442c65791fcf2b614885
- proof/k2006/reopen/Top_Composite_0051.png SHA-256 a55d7ef8501f7987e1e8ca0133ec59ccc7b041cea28456cd566a645d54658699
- proof/k2006/reopen/Wide_Body_0051.png SHA-256 e7c5c711fdce9382eee785066f45270d73a9d8f1c411d2d130212f45992fad25
- proof/k2006/reopen/Wide_Composite_0051.png SHA-256 e7c5c711fdce9382eee785066f45270d73a9d8f1c411d2d130212f45992fad25
- proof/k2006/reopen/Wide_White_0051.png SHA-256 8f50b72a039a5750614bdb74cf2d79018b1dfe9d7fee827c0ad78af659e7e64a
- scrub/k2006/Contact_38.png SHA-256 6e47d9d122a12619eb7292f0ec6326dada095d469dddf7162e3ea3d1e647847e
- scrub/k2006/Contact_40.png SHA-256 c385a202f3820977d10cc4f852fe29f5cbdcd5b7c3d90e460c7580944d7b2cc2
- scrub/k2006/Contact_41.png SHA-256 b7740b99d9bab6705ffb33efe697b7e2c6f4afd5a29f74d66d97332b0683dd2d
- scrub/k2006/Contact_42.png SHA-256 e3a9999a49d13f52fb128e56c356544cba164248340e10ae8e4a810ccaabbb3a
- scrub/k2006/Contact_43.png SHA-256 7f2756a527b1849fd6560fba8ef4d501b355916b46c596543001961e1491cbde
- scrub/k2006/Contact_45.png SHA-256 bfb72f3ac423279821a55778d9e55a71cc9fe2df8db1fdf1d28bcff2bb07e223
- scrub/k2006/Contact_46.png SHA-256 2c3f30c3534e23a24d8dc15c72a872b7f7b91d8b83d022cad0a99216f75daca3
- scrub/k2006/Contact_47.png SHA-256 f4a3250b64d8b3bfbe183f1f5ecca6ba0423fdc099d3201b2cce6336031992ce
- scrub/k2006/Contact_48.png SHA-256 45ec15885f68eb0be4ee816896073cefe9bb3ff802f6e2355a161f259ef36f22
- scrub/k2006/Contact_49.png SHA-256 226643f81115b0dd6c70efad417f906615de0f8529bf52e9831b1222b315c26a
- scrub/k2006/Contact_50.png SHA-256 5436ccecec8609e82c3032ec4b9114921faccef2c482f6a158f8c9fd2f497886
- scrub/k2006/Contact_51.png SHA-256 26796463e96e9e8068677905906bc560a486fb7c3e96760d7ddc46bae8b3d45c
- scrub/k2006/Contact_52.png SHA-256 62b853da2a3f6022e70dc85175c985f410da9fb2303f40d7fffa66b0b932a7e3
- scrub/k2006/Contact_53.png SHA-256 a14557f7063d3364fdfc82efd299b7cf744f6b82419a787b804dcbc6384853ec
- scrub/k2006/Contact_54.png SHA-256 1dd5d65db91474b68fbdf7ba079796cbba852d0d24ed6d2d42eb301b262b3912
- scrub/k2006/Contact_55.png SHA-256 19759bb66a426a38a7fcde01c0a260247045f8c577e0b121eab4a104d4d37e91
- scrub/k2006/Contact_56.png SHA-256 d092c836d88c696193ca49a13795af61c78899e280633cb93f81d330b4b782d4
- scrub/k2006/Contact_57.png SHA-256 dcb42650cc17410228a9e2db61d48b4a56ba232eef54f38803bf53cc1d27f717
- scrub/k2006/Contact_58.png SHA-256 11b02cb04611fc782e70d6935a977feb4f70edf555855d51ef3aae5250d90778
- scrub/k2006/Contact_59.png SHA-256 c09045dd0b9879a02a0c03e34b4e61a561bbe14abe6faa3880bd7a3784cd2a05
- scrub/k2006/Contact_60.png SHA-256 5afa231c8ed61d433f1a38bd82512ed01f421a1f3455b4739d05aa0cb6a1fe8f
- scrub/k2006/Contact_61.png SHA-256 e30b40a4701657b6d13da186c0bd8f335b0b66d846c11bef709ef16315629941
- scrub/k2006/Contact_62.png SHA-256 bf6dcd7c673cd8a6f4ade3e2befea2c77dfd76fe356a3c7dc3242de8b1c3d405
- scrub/k2006/Contact_63.png SHA-256 f4923321fef3c9796651c8faf273b258147e9198682b3b9bd4773a249bc83aa1
- scrub/k2006/Hand_38.png SHA-256 c1ad34fb6373fa2d114d0dd44507e674e5edc34cb1c64eb568254fb0cd77a4ba
- scrub/k2006/Hand_40.png SHA-256 e3d58097540ccf35781c5dffb39b4a4b0d8f1533b3911b670f06f8207aef79e9
- scrub/k2006/Hand_41.png SHA-256 da466675abb7702ac854c4238461bc07f4b2844b86621a6689b2409debe7f195
- scrub/k2006/Hand_42.png SHA-256 66eaad9752e665730eb3cfc811d2020b91656af0b979acea1e7f7ba19de26fbf
- scrub/k2006/Hand_43.png SHA-256 cf1a0cbc6c8d3d26c3dc5873f76cfcf1cead5baac89d39f1532c287dd526608a
- scrub/k2006/Hand_45.png SHA-256 13a0531e4d00712de83bd8ea9985022423fde07eb493a76ed115e7ff262d60d3
- scrub/k2006/Hand_46.png SHA-256 889ae466a1076972a54bce93e915e943bbbba996b174fc42a4d8c479d1c623ce
- scrub/k2006/Hand_47.png SHA-256 6437f02aaf686d72fb6b45d734482328d1a9ab91f2622600ee2cb13c8fe5e4df
- scrub/k2006/Hand_48.png SHA-256 322e8f51aabda2d1877f348e8af874d11fb0265a64c54fd6d1c0283cd110db5f
- scrub/k2006/Hand_49.png SHA-256 245f4e0f1538a2c25ff1a62d94e9127b928693300823b8f1e8537b50b3924861
- scrub/k2006/Hand_50.png SHA-256 efc09a42472a0955bbd7966cd938a0286d581bbacbccb9b48a2a84593047a688
- scrub/k2006/Hand_51.png SHA-256 bc934f13b24b2100cd44bfa46e47b1d97fcd228d5e0b9e7b1345a83a0f71dfa6
- scrub/k2006/Hand_52.png SHA-256 d77c4e0513fdc861d1f0e0c98e9ebd037767d23013a9a0d2fc7e37bbea27bf1d
- scrub/k2006/Hand_53.png SHA-256 ff2abd7555dc92382960a3f6a427e9dae7208a5daa96736ab2b714e2054c879e
- scrub/k2006/Hand_54.png SHA-256 3e51089d10977d05ee1e35bac97e24d0ea108525001ae57829cba9ee70b95837
- scrub/k2006/Hand_55.png SHA-256 56a7348c502d21409e781a5200653fedbb9f1f659e25354b8eae535a0bb2a329
- scrub/k2006/Hand_56.png SHA-256 170c9d7884b066a6c7778f3de7ce2f81123a75a51c14b28797f236c1a4234be3
- scrub/k2006/Hand_57.png SHA-256 9dfc1574d587a5ba0d7590eba521d1bf16f97b9299cefe3d00fb9d0b2c1f9e5a
- scrub/k2006/Hand_58.png SHA-256 334fb9de3d36722aa55d5e4ad05875e7ffa5b62a9c691c777b9fa1391d53483e
- scrub/k2006/Hand_59.png SHA-256 0fe05a3ac9244fac978ce99735f9a81c8fa1cb7278371f650931f4721f341675
- scrub/k2006/Hand_60.png SHA-256 6c6b64f211662f7e2e92622a738fc75dcc2720a6b1c1dedfacdeae48053f9d31
- scrub/k2006/Hand_61.png SHA-256 b0572a4925988fb0e565fb0b4a39ca0e3e27a256390c2bc6a5c7a0cec6ff82aa
- scrub/k2006/Hand_62.png SHA-256 f6449746ad2d541673afa20a7c98945c9079ca5d8bd204e01374e43cef10297a
- scrub/k2006/Hand_63.png SHA-256 71ff16eeec85650aec5c20370ebe43cff7db44ad39135ee87557746a10118921
- scrub/k2006/Side_38.png SHA-256 e414e3a20b3a219ddc8a2269a5010a79e28fef4e69429136f393bbfc4859f3db
- scrub/k2006/Side_40.png SHA-256 48ada768b72152465763b1ce6c3ec174a741564444553d315828e42486dbec82
- scrub/k2006/Side_41.png SHA-256 e09dca4f4376e1780f799bf43606bd86934c850653e50a2633ac234f3e957c05
- scrub/k2006/Side_42.png SHA-256 6f544865fab4c3620d7c8e28af455b6ee50377f274a0c1be553387e60629b105
- scrub/k2006/Side_43.png SHA-256 ac80af720add619916ca3613cd9308f020d51a51ef4e82a449390825c6e1a4f2
- scrub/k2006/Side_45.png SHA-256 b2c2f080d3e9feac8ed99bd2aedaaa44cf5dcfa185b92ca7a330c903626dcc06
- scrub/k2006/Side_46.png SHA-256 fda1f3cbcab8e74f1db3bef5651065ca6444ca8dc6eecb697bbc20a51e67c8bd
- scrub/k2006/Side_47.png SHA-256 8f914ed81a5ecd01c531eab6b1a982c776ff41ecb7cdf57d6f7a8f745aa010ad
- scrub/k2006/Side_48.png SHA-256 f22ea80d5b807f89862d8f0cebe7c10df1eb316cd8f77c612677bb191663a6af
- scrub/k2006/Side_49.png SHA-256 2604563e0b4fe19ab534b34c9bd8757429dfcf68beb652c4cb5a9f0f98b589a2
- scrub/k2006/Side_50.png SHA-256 6e9a4dc6cd8972ab7464e3dc3fde304ab6d63ead1ab621f5081766e29ed9827a
- scrub/k2006/Side_51.png SHA-256 88f0d56fa7e5dd12ab896ba3c2b978355e095a3774dfc11ef962491f9655efd0
- scrub/k2006/Side_52.png SHA-256 79a0046eb1153b0ce317d07830a287ffd9758af8d75121b34328757fd7c984d7
- scrub/k2006/Side_53.png SHA-256 83b265ac2d8a245862dd1d33f77c6f3c33842d5deeff2264657ae8093a44c754
- scrub/k2006/Side_54.png SHA-256 95e50d93cf626ee2368c6e57250650d0499806ea2d440311385d2ccc296e71fc
- scrub/k2006/Side_55.png SHA-256 e274945995ff5c23b55f1430825ee707b127cd34e21ce1d44d216fd9ee4bbff4
- scrub/k2006/Side_56.png SHA-256 e446bd185e3ab4affc23b37948781bbda79d402d59f42672a954a91a08e3342c
- scrub/k2006/Side_57.png SHA-256 554df3b5cb1923db319c01daaac9c41a212cf5b1b66cb39e8721e28680eff064
- scrub/k2006/Side_58.png SHA-256 793924da26c96b64887abaecb8504e0640b1b289eaf5263fccb7481678af8324
- scrub/k2006/Side_59.png SHA-256 49d1d27bb065103aad4fa7ac3480b282fef8300de02f631db7eb570fd9b78373
- scrub/k2006/Side_60.png SHA-256 bb39d78dedf1d4ee2c83a572e15849766f3cc2436d784b8558a114f63c708697
- scrub/k2006/Side_61.png SHA-256 b11b3f7357b4a05ed4d9a3bd3e62462a9d610429f40142b90c8c5bb52b9ef260
- scrub/k2006/Side_62.png SHA-256 2aa96dd72574ddda84499304f015bb96172a4326ce4732c91ebe4bb01fb95e20
- scrub/k2006/Side_63.png SHA-256 adb6c3fad8f7d3cfe6eb2107a474865bde9dc7ba92e4db5b5706f73c7679b668
- scrub/k2006/ThreeQuarter_38.png SHA-256 feaa9a230578846938406a22225603465bc28649189673eb9b7f8e3d8f8fce6c
- scrub/k2006/ThreeQuarter_40.png SHA-256 9f9439303b333cb31b8d18a7311aee43330ee7aea564b580db5821d8f7d79fe0
- scrub/k2006/ThreeQuarter_41.png SHA-256 864eed7a90c1a138b261a3b0146781c9357a6dbcd837124df3f1b59d7e0d76f8
- scrub/k2006/ThreeQuarter_42.png SHA-256 cd0b456ec38b734435fcec161cbdc3b061c664aceff79ed8edbea6e51c86952b
- scrub/k2006/ThreeQuarter_43.png SHA-256 2fe1c9efc64f75c916e4b04a48439dfe43681505fc7a2f8a7dc9fd26a47fd916
- scrub/k2006/ThreeQuarter_45.png SHA-256 ad6b6049c6b8a4976fd53fb11f9a55161af3f963dd7503a1ba14e99bb03866e2
- scrub/k2006/ThreeQuarter_46.png SHA-256 a7bfe78c52f587506265ca169a6bedb9409113b418a45f624e7cd31b18e54031
- scrub/k2006/ThreeQuarter_47.png SHA-256 574717b52a515228be9e31552cb12bc21494936c0fa28ce47ce46efc0a1acb62
- scrub/k2006/ThreeQuarter_48.png SHA-256 e355f6dd57adc0cb29c1826abaad680f3bcb67521ebb37f7a47dca01fe88f0a2
- scrub/k2006/ThreeQuarter_49.png SHA-256 bba55908aac0ec3e34ebb736cf2275f468f3cb9d97c6d3a157f79b11f2281d3c
- scrub/k2006/ThreeQuarter_50.png SHA-256 b2da9fc9ae924d0e9a1a20196259cab9c5765954f6f654abf7b7d23725cc9187
- scrub/k2006/ThreeQuarter_51.png SHA-256 5b58e8f9ca588183f1a012b1eaf1f778ee09ecb40389906293840fa6105f3ee1
- scrub/k2006/ThreeQuarter_52.png SHA-256 a85ac01c841cf79d7e30d5d148dcf1e449d216d7b8aead9e0247cdca11b6df12
- scrub/k2006/ThreeQuarter_53.png SHA-256 500a3d4e28bc5db6ff310571d236b09ba44093b4a8c02c2c4a94c338e8d795a4
- scrub/k2006/ThreeQuarter_54.png SHA-256 c88a61afc3c44e9622703d9bc5181c21bfc9f7233b1af22d9bd4e8d537ec76c5
- scrub/k2006/ThreeQuarter_55.png SHA-256 57ad8e6f5c193bf9b203cf3c533a1970a269385afbc082e3d00360f7ea5a4ea1
- scrub/k2006/ThreeQuarter_56.png SHA-256 c43695dfe833c751b85129b885cadc7699cf2dd7f8a932c59e1d0ce9c7a3e64d
- scrub/k2006/ThreeQuarter_57.png SHA-256 9d3aef0e310d8719ea73db7b6e0fe7f3b7a997e5452b943cd0c5c87274fa19a0
- scrub/k2006/ThreeQuarter_58.png SHA-256 476abdffff910dfe47d4dbcdd1a73c5890e10484c4dd1acd1b8aa8efb442e861
- scrub/k2006/ThreeQuarter_59.png SHA-256 3fea21f556834e72230e084cf79d5a7f00ec3b6e7a7fde8d0c79bb09535cdddd
- scrub/k2006/ThreeQuarter_60.png SHA-256 4514297f37203bd93f25cdfc5e17890a4ff5b6bfeab949ba7e3a6ded93f4d5a4
- scrub/k2006/ThreeQuarter_61.png SHA-256 96f0225a70dfbe46f10d3b55b8be242e5fcfa52f08e0974d1649387de9947c0a
- scrub/k2006/ThreeQuarter_62.png SHA-256 a872f54f3e0e7c894991d271a92ccd7ae3941efd4810bec0d2b29be579d4a1d7
- scrub/k2006/ThreeQuarter_63.png SHA-256 b472f52957fe05d912c0ffc42343b9890177e911f753e03f19057f416543001f
- wrist/k2006/Back_32.png SHA-256 e6b2b8e3f32e36e0bb33169b52c03abfd483a536e6e6817902115c1cbc824c0d
- wrist/k2006/Back_33.png SHA-256 7b2f3314b484c976e505352522b844ced82eff99e5f13935cec9df560ffb0483
- wrist/k2006/Back_34.png SHA-256 ce563950a980835b90936a25d0fcd477947358c10eda87026e0c262db2abdc5a
- wrist/k2006/Back_35.png SHA-256 e8274bee3fef19a1af3e27ccc260e0a0b3dfad80b833d751bd86fdd8d52c7276
- wrist/k2006/Back_36.png SHA-256 90f270a2c3a421e8cc931e60be105f268a344cd34226941cd6549cff71cd31ba
- wrist/k2006/Back_37.png SHA-256 4b1ab6cd891039fb5f8d9877af79fb6135bfbe2d1d12da5ad6efe0769ca5909b
- wrist/k2006/Back_40.png SHA-256 adf97a6d1942b8ef10d14b444748cecb8999513306a0dd3eaa56cf711b775533
- wrist/k2006/Back_41.png SHA-256 b6c59bb63e5d7810bbba8362d3868a84afc1ba92e80dc841b331c0eb5a50c953
- wrist/k2006/Back_42.png SHA-256 920256a45d9d61fc05487e6ce501fe8b6282ba109bfc050e0e2a7ab42a134f7c
- wrist/k2006/Back_43.png SHA-256 49eb564a5bbde4ac4441957adc275aa5d6e7287fb6c7c16d517b7a8ecd148cf9
- wrist/k2006/Back_53.png SHA-256 4875d6ee8bad34e6bbbd7856cd24b43a04ec5d0b7c8d4d2a8fa25e2ac97f1764
- wrist/k2006/Back_54.png SHA-256 e8202af2760552944ffc1c8c3d452011668c1492d45b21de75bcc4fad56de65a
- wrist/k2006/Back_55.png SHA-256 a48bdeb8823356db04791c7d625dbbf38654fb1fca4bb23a6bdc4195f810ca82
- wrist/k2006/Back_56.png SHA-256 b661f01a645a4bf96b54fa50b12c87077451eb4a90552840cc6df5852b5525dd
- wrist/k2006/Back_63.png SHA-256 1e873f5c690005c43cb6da588c1fbd113c15aac80c953a3abf0c50e2c1abb556
- wrist/k2006/Back_64.png SHA-256 31abba92180b563d2ec8b3c8677f67ea0a405f800eccddd878cbb2ef69377f5f
- wrist/k2006/Back_65.png SHA-256 1f1e1f783e55599c964eaa9d3f621fcb2a214746f3d190794b37546f3f7c4c49
- wrist/k2006/Back_66.png SHA-256 631363e06df779c2ef46da835b5e0631e7328b67af71bfdc60fb90c739e374d2
- wrist/k2006/FieldBack_32.png SHA-256 587ebedf30d8b9ab1b5c7a67379e9071c8e27f8b54c017d667b5779b4bbb16de
- wrist/k2006/FieldBack_33.png SHA-256 1d2831c117d1a5ea45a7f9e54c05881321b4ba814f96a72a0a44cc674ccf88af
- wrist/k2006/FieldBack_34.png SHA-256 914849774aafed99169bec34081bb026db66c1b075e1f6a6379396937b7191ca
- wrist/k2006/FieldBack_35.png SHA-256 61024212ac8a897043e29329b4037b2630b6b2b9fde0f6611c69e97d268ceeff
- wrist/k2006/FieldBack_36.png SHA-256 375bd4d3c09fe808b1878c1ae621d605846ae8bd6ec826599856d2edf5dcad32
- wrist/k2006/FieldBack_37.png SHA-256 1b6499caa2ee7f8f7c379acb40fb2b2a26b8360fe9b27d20e1589c71af39ea3e
- wrist/k2006/FieldBack_40.png SHA-256 ba674277b0bd0e1a444f094dc3786adc9fac1d155cbed1ce3145290e4732f871
- wrist/k2006/FieldBack_41.png SHA-256 c36b37a984655605384c3c7a679d8b47ba642badafb42da5b3b088f89f2b01e7
- wrist/k2006/FieldBack_42.png SHA-256 4a21599c4e26b7ba36def4bc142b30cb9b6c33cb203fe524c447ee27cc670294
- wrist/k2006/FieldBack_43.png SHA-256 f529f518bd706e729f56550463158c0357160df6861eb3ebf349d0bc8a31f8ad
- wrist/k2006/FieldBack_53.png SHA-256 e0ea53e1f893f994b87ff4a389b6031a21863a464b267087cd0c7ae29ea1e0ba
- wrist/k2006/FieldBack_54.png SHA-256 e879339e3ac184fc0a373797826dcfacdac3b966b816c6ce4fa5d3f517895e48
- wrist/k2006/FieldBack_55.png SHA-256 8e9b04d6a1e19a89b2c598676b92361ae83bf7f4bb87420bb8d312f3a43805fa
- wrist/k2006/FieldBack_56.png SHA-256 69d829e6f3e2ef727365196da0552fa38f296c328a8fe519caf13d234da86ccd
- wrist/k2006/FieldBack_63.png SHA-256 682cd32c42015438ba337422d6e70806116edfa63b60c6493d703f9708b3d07d
- wrist/k2006/FieldBack_64.png SHA-256 96b30ba19b6ff97d0d80327f1eec0c03312f37c841d430b297cf812089dd3a5c
- wrist/k2006/FieldBack_65.png SHA-256 68c79ea0af5a20ee936c127de938a195d70f8767395ba91420af580be0aec17c
- wrist/k2006/FieldBack_66.png SHA-256 4e7c4880ead3c18e70cf28d112c83cfd2c1ec475bdc131514795ae4656ddc907
- wrist/k2006/High_32.png SHA-256 014a6a4e560f77b7c5b479b1ed41151a7cae6c8bc83f556d7c450c06af566437
- wrist/k2006/High_33.png SHA-256 c207bdc445bdd74b638626518f1ec5c3ffd6c55903d8d205878576b95d27caf8
- wrist/k2006/High_34.png SHA-256 89cddb26468c2f84f123f5ada399777127dca8114d93f7f177a998059c8280f9
- wrist/k2006/High_35.png SHA-256 2af0273aadade95e5ac62a75810fd51662dc283f3aaa962f6eb989cfcb3255f0
- wrist/k2006/High_36.png SHA-256 2b27b39bef9d4ae58c4edd2978834e4085f1278b26ec23000b8e30441aa2377a
- wrist/k2006/High_37.png SHA-256 030461437bb73e4918827fb9b7f372a00a8ccfdcdb9f9a1f9e5ab1026d78c57d
- wrist/k2006/High_40.png SHA-256 37ee09b6f365a9c3666b76e932ae138cd7155906aa18eb92d43b17de7e40a2f7
- wrist/k2006/High_41.png SHA-256 3aa1ee9618859ba70e33e37c8d6aab2fe9c6dabcb18ba3324bbabd325dbf036c
- wrist/k2006/High_42.png SHA-256 cf90c96fe1405954ee53e2ec948c00168aecdb6944d20b63f719413c50aac445
- wrist/k2006/High_43.png SHA-256 04b56fe582ac0b14d991b9274555cfa2f8dee0d43ed7e471b28b1c12fa93a8a6
- wrist/k2006/High_53.png SHA-256 26e973642d34e454d6df6f32e90d7ccc6f751f62dc80b89000a99b7b6474dad3
- wrist/k2006/High_54.png SHA-256 0c2b3397e422d456421c9fd106d80bdcd36af21baf29cebde5d7c2f90e38a324
- wrist/k2006/High_55.png SHA-256 ad27cd847d5491d11df5775e7a972078f85e0fe6867ff2ec5047647418c6a674
- wrist/k2006/High_56.png SHA-256 caa780d0e14b55120332c08f97c537e0121e93728f9a20c89f348c730fcc204d
- wrist/k2006/High_63.png SHA-256 64f939912b2011636e3e81093b12e2b449d3a95c3b6490ae9a2406ed70850490
- wrist/k2006/High_64.png SHA-256 38fead9629d5d7b46c5d28e4894bdc55a24106bb9b8173b637ec343193a5266c
- wrist/k2006/High_65.png SHA-256 557e53286f73fb0da96686452a4b6688079ad485cdfdb13a0823a94f96686252
- wrist/k2006/High_66.png SHA-256 ec8cd735c2404e569b70fc6bb4fbd0fedaa41a1c95f9a6b44413ecf424701079

### 独立复算与逐帧视图

- R/toe13_实播.py SHA-256 ae1f4483ef3de93f2f1476fa68de559f697a2a96e5b940c75db7ac8e97f932e7
- R/toe13_重开检验.py SHA-256 23bfb483afb6e20d4a351a8d0b7595b8c35ec5148ba4691eaacdde1ea8efedf2
- R/k2006_toe13/angles.jpg SHA-256 7c0fe08fc76f0665750a278edcbc535194c6856ce776d98fa94e66a2bc4467b0
- R/k2006_toe13/baseline.json SHA-256 dc68cf9e2f15838f00c97929b83dfcfaf455a589792ce4db490916b2d87611b5
- R/k2006_toe13/check_run.json SHA-256 c233bc100ed0ea69082a4c85d3303693715da964c2e438c7197d6b61107386bf
- R/k2006_toe13/clock.jpg SHA-256 71ad34fc16a9708747bce2311a9b9e32a2a1ee936c73efd1744bab90ba4191ef
- R/k2006_toe13/color.jpg SHA-256 0101df288d5d4cc8b111cc82fbf76d10d5ee168263f32c939a8bc7eef9733015
- R/k2006_toe13/flee128_a_全幅.png SHA-256 44d52617baff9d3d5eb60d547127ea678028a08fc5c6bf98a06585132eb049d2
- R/k2006_toe13/flee128_b_全幅.png SHA-256 44d52617baff9d3d5eb60d547127ea678028a08fc5c6bf98a06585132eb049d2
- R/k2006_toe13/foot_Composite.jpg SHA-256 776033b165138d2870ab80357050c63cabb8cb72ba3d79c16308b0685f7eef97
- R/k2006_toe13/foot_White.jpg SHA-256 2b524b20a59394c66310251ab5a6b36e0c831a44fb9c6b4192fb944fe0f3ecdf
- R/k2006_toe13/joint_check.tsv SHA-256 50f636408c6ed4ce497e22c9a1ff5bbd75fb9db64857c1b64de7fabaa40b92f3
- R/k2006_toe13/measured.tsv SHA-256 0a04adafbc6aa5f4b90400705abdf37de29063ff37707f3b79c3f8ecfe685358
- R/k2006_toe13/playback.json SHA-256 805c3272eb0ed8850c7af6526af1e99c06639c13c9e93f8c68091e6992f90511
- R/k2006_toe13/proof.jpg SHA-256 060805da344613d46ad6afff7cd11b9395e18953629bf109a52ab8c573cc5256
- R/k2006_toe13/replay.jpg SHA-256 b78f38309dd71f38b04c4b3b46e6fd2da07d51014c7cc07e4e250eb4119f5e6b
- R/k2006_toe13/scrub1.jpg SHA-256 f5e9cbf71c8328989132675afd6b015c08ed387aba20b8ee8fb3d080ba56b361
- R/k2006_toe13/scrub2.jpg SHA-256 bee3692c58f161ac60b71f3197ed16d436fd54de5fd7aa6a1394188e4b1f4b41
- R/k2006_toe13/scrub3.jpg SHA-256 759c1f73a8df3b73a7c824878ad444d8b86063f64fb5616eff9a7f58f9477726
- R/k2006_toe13/scrub4.jpg SHA-256 6a0a5d55f186cb3f44c18ffa42435096549b829bd0b49610cb5a0cd915021da7
- R/k2006_toe13/scrub5.jpg SHA-256 2789e575637411086cce5a659992170f4f1d543da56e564f7480fd5c2350a735
- R/k2006_toe13/scrub6.jpg SHA-256 4d95c1057610b812d6b48bc0c194b8555c7a4ebc23bcb34fbec7973297573c7b
- R/k2006_toe13/scrub_run.json SHA-256 3661cfa57957d9f79ce83752bdce1f7738a8663d2c1965d33251647248bd7830
- R/k2006_toe13/space.jpg SHA-256 4b29f05393e978a2d6a45c44938f8a04fc79bf306dac70efb3e6c6bdf0f224bc
- R/k2006_toe13/toe13_重开检验.log SHA-256 8838d94ff7868a56439beee9fdae983f6096f876f863566b8ac637055d6a068c
- R/k2006_toe13/verified-unity.json SHA-256 cf46dfa33e39cf6e3404dde1aac84a716d0e1ba249abf240d4a1586acfb5d850
- R/k2006_toe13/white.jpg SHA-256 72de68ed729e2594a8ed7e8229e6529ac0c5db41a29d589199114bfdd2c8ebc9
- R/k2006_toe13/wrist_run.json SHA-256 1acc52eb2dde7807ddc2868082dc1aa06ab9f15c9928442cd787db3b049f65f3
- R/k2006_toe13/六表逐列对照.tsv SHA-256 fc66f6b38c992e05fe8352e588a21e622cdf15a1a0a7da9cd1dd3d422dde7f51
- R/k2006_toe13/双腿交叉.tsv SHA-256 d95f0ffd45c9924dc1b99490e86e4695a03e3ec684cc723418cd6fe92867dc6e
- R/k2006_toe13/双腿交点.tsv SHA-256 40b2941f559383a7bcc7c6f7f271c0934147dc6692c62e43964d05aadc1e2034
- R/k2006_toe13/双靴和小腿.tsv SHA-256 c613cb4dbfd02426b9cda5c8127803c808af39a18251c9114c40f904185ccaba
- R/k2006_toe13/右手与腰封.log SHA-256 276f714938291b6f1f19d50a5d85c7052874732930693ecd05738743de92beb8
- R/k2006_toe13/右手与腰封.py SHA-256 b3bfaa0eedbbf5e7def30511452b57e00d9db797ecd0ea067901f2043b56ddef
- R/k2006_toe13/右手与腰封.tsv SHA-256 501fcd030fb24a6974b1a755a96b0d2dcb014865a161b6c775211dc26cba9020
- R/k2006_toe13/右手复验.log SHA-256 48f6e34c983ffdf63b9b81db4d4a68d641458a960268b04cfce1c00cbf089d68
- R/k2006_toe13/右手复验.py SHA-256 5ed8dde9766754852366a21eb4894592a6be759c65a3c111fc340ebfae4ceea4
- R/k2006_toe13/右手复验1.png SHA-256 78606c3c10de2eab7e1f0105da4cc2dcc4c752618612b7ca448c579bc0d61548
- R/k2006_toe13/右手复验2.png SHA-256 dc46b191e5701626991e9ea877dfd62a083688c42fbbcd42e3240f17ce5d182d
- R/k2006_toe13/右手复验3.png SHA-256 ea73f4a80c97db23d922031bde14dba523badbe2fd7341cd8c6baccc46fd2de9
- R/k2006_toe13/右手复验4.png SHA-256 bbfa04036a27450713b489e87638a241f1cea85af9f72f3a0c204a60236d678a
- R/k2006_toe13/右腕轨迹.log SHA-256 0c664db875f104f4949124b094cd996ba40a5bc488a7d8ff0cf710ba87f44ee2
- R/k2006_toe13/右腕轨迹.py SHA-256 3b111ed8644a4a687f0f13e572f812f33bc328a5bcbf5d68a40f65ea24735640
- R/k2006_toe13/右腕轨迹.tsv SHA-256 5edf65ab7e1ca970c8a9e89852788a553bed0a1b6a60b77425326c766e2dc9f7
- R/k2006_toe13/右膝与靴尖.png SHA-256 b2b87b87a20110568005adfd74f125faf2d69159707cabbb6582bfd69ca55203
- R/k2006_toe13/右臂右腿净空.tsv SHA-256 cffc1ac8ce039689773dfa20cb125072d2456330f4c0b1903cc29e27205d166e
- R/k2006_toe13/右臂复算.tsv SHA-256 d03e1ae26ae6c68800504c7f6606093abccf6b3a5b9b4f7fe98528828fd129d7
- R/k2006_toe13/复查缩图.jpg SHA-256 65cb22dc663ff2bb33fb6e6ae9a814c2f53b91fad1087d9f01bc90e6cbedc7b4
- R/k2006_toe13/复核双腿.py SHA-256 6c3aa650ff08048cf37b9c9b5d9b93981d65567669aa01b610d8aa4c261d045f
- R/k2006_toe13/复核右膝.py SHA-256 ff01f6dcf6acf4d661d28a2bedd3fb6dadc8d3fc51bb21f19e382a02ecea6ff2
- R/k2006_toe13/复核表面.log SHA-256 7b10373fe2e7e3569a481b52fbfac17089b31a5a23ba8b241880546324695fb0
- R/k2006_toe13/复核表面.py SHA-256 eb064215a462e649f39e33440ced79c244d1c72ea71ad87a6cddc055520183d9
- R/k2006_toe13/复算左膝与左臂.log SHA-256 b109ca60f9ded132b5f97c6159226a4ee29ff14fba23f61538c0b9ba46adc23d
- R/k2006_toe13/复算左膝与左臂.py SHA-256 f55e11be62d72e0791d7e7c6802d895f3cc097a00d62144c6e71d817e09fcdd5
- R/k2006_toe13/小数帧转向复算.tsv SHA-256 953304b7ae6a60a06bb31b0aaffb2299a8d8e9c7e37c4d3c93e6839590e715ac
- R/k2006_toe13/指尖与腰封径向.log SHA-256 e11e9c012349efbdc52816c8e4681dd1ef31ce87b880a33a97f33f11dbb9f928
- R/k2006_toe13/指尖与腰封径向.py SHA-256 59f312d2570d9ec5844ddfd8eef7b1e1ab2acdf884a052915c4e083c46390ac1
- R/k2006_toe13/指尖与腰封径向.tsv SHA-256 85a21fb47ad3b552c8e7dd9a24abf0361a351ca4184849dc342addc41689a79d
- R/k2006_toe13/支点图.log SHA-256 0e22de8011a5d8bebcfae28b01eeacfb55911fc927e4d60009f513d4a5bf902d
- R/k2006_toe13/支点图.py SHA-256 cd9b012b6266229d9e4a67ede71afec0174b633f8cc12faba704413fcb719077
- R/k2006_toe13/旧交点复核.tsv SHA-256 f183a14e1d751af8971700a08a7927921ed7ae717b0ac13f87d97c0e0d3489e4
- R/k2006_toe13/腰封交点.tsv SHA-256 20e9557ed690085a779eccfac1e52a2a280a85b476c1a23ef8abf7b18762cdbd
- R/k2006_toe13/表面交叉.tsv SHA-256 e737aa7de2534c170f1d1aaa1a6dae8582eccdf5bee467077912a49a78391afe
- R/k2006_toe13/表面交点.tsv SHA-256 200a39e8e9d9b3e51176f23914908b9970633f98b25dc0e296f52783d6d9be1b
- R/k2006_toe13/逐帧右掌与食指.log SHA-256 da911c03ca2f27affbbcf34557c7301e652574d5f682d205d2e56231b4e904e2
- R/k2006_toe13/逐帧右掌与食指.py SHA-256 1ede1bffca1aaed968c8d945dae9154d938767b5c5069afe6cc3513ec6e8a2db
- R/k2006_toe13/逐帧右掌与食指.tsv SHA-256 5929340b50bcef1311a77b968aad334057bff47158b9d99be09d5c0be496562c
- R/k2006_toe13/重复实播.json SHA-256 999d69fc1b804261b0857e67713e4944dd9ee391c45853ef34e43598c7c0c9bd

独立签署 floor128，2026-12-29T23:16:48.974282+00:00。
