---
worker_id: floor128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k2006_toe10_r5
status: complete
blockers:
  - U54–60 起身时左靴与左小腿穿入右膝及大腿
confidence: high
---

# 李逍遥 · 退走未成 · toe10 独立复验

结论 k2006 toe10 动作=退回 美术=未审

**上轮右脚已修好，但左脚收回时穿过了右膝。** 看[双腿净空图](k2006_toe10/双腿净空.png)上排 U54、U55 和下排 U56、U57。右鞋尖能够留在地上，右膝的运动也平滑了。左脚回收路线与右膝相撞，连左靴底都穿到右膝里面。这会误导演员换步，暂不接受本次 main 分支作为可用的替身动作。

原作还原、无额外特效、工程复用与两版同步通过。电影美术尚未送审，未选择 G 图。正式 Web 和用户确认均未审。保留前审及其他已签动作原状。

## 本次退回的依据

- **观察。** 两版全景里，人物在 U54 抬起了左手和左脚，U55 前后两腿轮廓挤成一片。正面和斜侧 Body 的 U55 更明显，左靴上口正对右膝，右膝轮廓在左靴后消失。另核[彩色](k2006_toe10/foot_Composite.jpg)和[白模](k2006_toe10/foot_White.jpg)的连续足部特写、[四向连续近景](k2006_toe10/scrub3.jpg)。
- **双腿交叉检测。** 从新私包 k2006.anim、Consequence.cs、Limbs.cs 与 Workshop.cs 读取角度曲线及生成方式，用重开的髋、膝、踝世界位置重建两侧裤管、膝部裤料、小腿绑腿、靴面、鞋底，逐帧检查两侧共 25 组配对。按原始环数和褶皱、三角形连接及关节朝向复算，双向检测网格边穿过对侧三角形内部的情况。重建左右腿最低点与 ground.tsv 的全段最大误差分别为 0.00249、0.00458 mm。交点数量受网格细分影响，只用来定位，不能换算穿透深度。
- **阻塞。** U54–57 左靴面与右膝、右大腿相交。U54、55 还各检出 16、21 个左靴底与右膝裤料的边面交点。U55 左踝世界位置约为 (85.92,161.63,−221.72) mm，右膝约为 (112.29,169.91,−204.24) mm，两处中心只隔 32.70 mm。此帧左鞋底与右膝的一个实测交点约为 (147.31,84.63,−196.56) mm。U55–60 左小腿绑腿又与右膝和大腿相交。其余帧本次配对未检出相交。图中青色为左靴，橙色为右膝，红点表示这两片网格的实际交点。另附[逐帧配对](k2006_toe10/双腿交叉.tsv)和[交点范围](k2006_toe10/双腿交点.tsv)。
- **建议。** 保持 U45–57 右脚尖支点，让右膝在左脚收回前先向外让，或把左脚离地段改成绕开右膝的弧线。U57 左脚落地后仍需留出左小腿与右膝的间隙。复验 U51–63 的正面和侧面，检查两侧膝盖、绑腿、靴底的相对路径，兼顾左臂、左膝和手掌短撑。

## 上轮问题与本轮其余检查

1. **右靴及右膝修复通过。** [右膝与靴尖](k2006_toe10/右膝与靴尖.png)的橙色数值指 support09。按本次靴子朝向和俯仰角重建左右鞋底与靴面，分别对本侧绑腿做双向边面检测。全段右侧交点最远只到踝前 82.20 mm，左侧 79.04 mm，未再进入上轮用来区分踝周接缝的前方 105 mm 外区域。两侧绑腿与本侧鞋底均无交点。U55 右小腿方向与鞋头方向的三维夹角从 0.69° 恢复到 58.48°，本侧靴面最远交点由 204.15 mm 收至 77.20 mm。U53→54、54→55、55→56、56→57 右膝位移依次为 37.79、37.68、36.59、36.55 mm，原先 162.59 mm 的单帧突移消失。
2. **后撤与支点通过。** U19–30、39–44、58–68 右足抬起，U32–37、51–56 左足抬起。全 82 帧均至少一足的最低网格点在地面。U37→38 右靴提跟时右踝三维移动 29.83 mm，而前掌最低点仅移动约 0.44 mm。U45–57 右靴抬跟角维持 66°，后跟高约 246.85 mm，右足前端落点及踝位均未横移。Wide 鞋尖投影约 (1219.04,956.81) px。图中橙线标 U45，青线标当前时刻。U57 左足落地，U58 右靴才抬起约 8.815 mm。U63 提至 119 mm，U69 归位。复算鞋底与实测地面表的最大差 0.005 mm。
3. **手掌、左臂左膝和右臂通过。** 左手最低点 U45–51 均为 0.678 mm，腕中心在这段最大移动 31.21 mm，体现短撑，不代表掌面力学固定。右手始终离地，最低 405.02 mm。衣摆最低为 U52 的 138.013 mm。有限线段重建左臂与左腿最小轴距 198.960 mm，发生在 U54，左肘到左膝最短 206.75 mm。右臂与右腿最小轴距 151.32 mm。腕肘和肩等位置复算误差左侧不超过 0.025 mm、右侧不超过 0.015 mm。轴距与表面净空分开判断。近景中左手臂与膝盖轮廓能分开，右臂向后平衡，未见同侧手脚穿插。下蹲时衣角和大腿边线局部交叠，作非阻塞注记。

## 实机与时钟

沿用本人首次盲审原字节。复核 flee128_a 至 d 的原件、本人的四份旧签和上轮私有图表摘要后，核查本次送来的 flee128_e。新采集 PID 47852、记录返回码 23，属送审方复玩，本人未另启游戏。五次原始帧、输入、事件和存档摘要分别相同。独立解码 e 的 F108–137 全幅 30 帧，画面和时标与冻结一致，另实播 2 秒静音摘片。

游戏指令发生在 5630 ms。F123–125 仍朝左上向右下退三小格，合计约 (+12,+6) px，F126、127 于 5790、5950 ms 出现失败低势。F128 即 6070 ms 已回原位。李没有被新攻击，未逃离，没有新增法术或命中。同伴先受袭、稍后围攻。工程主时钟仍取 flee128_a，U23 至 U49 骨盆投影由 (999.78,557.97) 至 (1210.85,812.69) px，包含撤步和低身。U45、51 对应 F126、127，U58 起身，U66 接近站定，U81 回原位。以动作节点对时，手别、鞋尖支撑及过渡均为改编，实机不能确定三维关节关系。

## 隔离开包与双版

- 仅开本轮私有副本。Unity 6000.7.1f1，NVIDIA RTX 5000 Ada Generation Laptop GPU，check 与 test 顺序运行且均返回 0。场景 Assets/C1/LibraryC1/k2006/k2006.unity，有效曲线 12 条，无缺失。U0–81 手臂限位与腿部伸长均为 0，核心效果关闭成功。U51 步长加 0.015 m 实测位移 0.01473863 m，复位误差 0。42° 转向时目标漂移为 0，接触点变化 0.04075279 m，姿态响应 0.07542942 m。日志另有 184 次衔接采样。Run、Sidestep、Guard、Clinch 表各 65 帧，限位和伸长均为 0，足尖有约 7.45×10⁻⁹ m 浮点尾差。
- 六张重开表及 U51 的 Hand、Hero、Side、Top、Wide Body、Wide Composite、Wide White 七张校准图与包内逐字节一致。另看多角度及空间图，在私包以 Contact、Side、Hand、ThreeQuarter 四机位补开 U38、40、41、42、43、45、49、51、53、54、55、56、57、58、59、60，共 64 张 1280 宽图。
- 两条 MP4 采用独立 ffmpeg -re 进程完整实播。均为 H.264 无音轨、1920×1080、50 fps、82 帧、1.64 秒。0 到 1620 ms 每 20 ms 一帧。逐帧运动和相机表相同，白模在 960×540 解码检查中 RGB 最大通道差为 0。另逐帧核对两版 U38–61 和足部 U51–62。双版离屏缓冲 1 倍和 0.25 倍实际调度分别为 1.696437 和 6.562276 秒，最大偏差 51.18 和 34.62 ms。机器负载影响解码耗时，未操作用户桌面。

- flee128_e.mp4，进程 58684，返回 0，实耗 4.6085 s，SHA-256 10eb3816a7e69d80046b98e02851fef771754d167887384d92af13d93408cf30
- k2006_Wide_Composite.mp4，进程 73512，返回 0，实耗 4.1574 s，SHA-256 986788658242bcca6cd4d5b47b7e614e8bbc00f6176c7aea0e94b3b378d95234
- k2006_Wide_White.mp4，进程 80484，返回 0，实耗 2.8607 s，SHA-256 1561185e09020e232657e5f0f0994cfbbe2666fac6b3022c5f6528cbfdc07c58

## 版本及证据 SHA-256

C 为 ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥。W 为 C/_internal/performance，R 为 W/reviews/floor128。包内路径相对 C/actions/k2006_退走未成/Unity/toe10，发布清单 79 项全部核对。私包根为 W/runtime/blind_floor128_2006_toe10，其下 C1Motion 为工程。重开及补帧路径相对私包内 _internal/performance/renders。

- k2006_toe10_Unity.zip SHA-256 df42df5a122d6f54e1741bda2f5d17f7f3d20bce7d39eba4e660fcee55749a31
- SHA256SUMS SHA-256 b187319ffc26a43310fedfdceb96c31a2ea04ac49068abae1975f1272aa2cc61
- k2006_toe10/冻结.md SHA-256 1c746a308e1e48f366c4193c2d351790132f944e2d04b28ebcdc4d79950abde8
- 前审 output.md SHA-256 620de903fb315d38cdac6949c4e48704ac5da31791f465c075c6a3f828e03adc
- 前审 support05.md SHA-256 ccb21c69801c6b8cd11506f48290c3773e316252eaa164c142264d7e212cee58
- 前审 support07.md SHA-256 2e9fdccb95ffee2e97ff8c12a800cf7cd18a84f2e9b057f414a11a1139c9989d
- 前审 support09.md SHA-256 6c034c95ae525438cbaf661707e4079535f1172977fb73512b3056b865ca5bce
- W/takes/flee128_a/frames.dat，原采集 PID 61380 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_a/capture.json SHA-256 a4bd49a46907219800a3acc0c20df6dfd11ca1a222f3364221ecdc0bcc540e10
- W/takes/flee128_b/frames.dat，原采集 PID 58612 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_b/capture.json SHA-256 e63746073aa1f2f2ad0e40dc329828110b049ef559e9c30b6883829e111d8603
- W/takes/flee128_c/frames.dat，原采集 PID 38320 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_c/capture.json SHA-256 5cd8eef3e26d8fbf25cc8065d600189ab3d183ba86318e29617a3db59980385e
- W/takes/flee128_d/frames.dat，原采集 PID 75708 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_d/capture.json SHA-256 2799377d9700f52136d06ea708946a6d0e79d5b0ac4f5468c08e68b1b3a057b9
- W/takes/flee128_e/frames.dat，原采集 PID 47852 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_e/capture.json SHA-256 558d360744a575cb2f7827002728e91fac358fad56a30efc2be1c0c3705b921e
- 五次采集共用摘要 1.rpg SHA-256 084cbb6c664b32da1217e3a9e54f1fc716fca4f16b2067e816c278a6e9b8a5a4
- 五次采集共用摘要 inputs.txt SHA-256 fec8f85862b669bcdcdfbaa93276d780434e1ff213d9bad6d5e5359a8905d9ea
- 五次采集共用摘要 events.tsv SHA-256 d484492e937ac138eba70a957b44b3637fb2a00a061e8c3bc6bad28ca346be0c
- C/actions/k2006_退走未成/ref/flee128_e.mp4 SHA-256 10eb3816a7e69d80046b98e02851fef771754d167887384d92af13d93408cf30
- C/actions/k2006_退走未成/ref/原作观察.md SHA-256 10139c15b76eae7a6c2f1783f3e5c1fd13dc4bc8c19d48bba9d1d08f8bccf782
- C/actions/k2006_退走未成/ref/修订后复玩.md SHA-256 dc759f2d94bc6ab45f9ab6b47d61ae5d7eab84f400018dfc6b3fd8d509af2a58
- C/actions/k2006_退走未成/k2006_退走未成.md SHA-256 9109f06c3d1a053b0894bdb061ad0dbe56f4a225784afdcbb36760b8f39adaf4
- C/actions/k2006_退走未成/版本记录.md SHA-256 fffa6b39dcea4d48e07fa408afcba7514ac7b8683bd7b7724f677271fc756a40
- C/actions/k2006_退走未成/支撑核查.md SHA-256 2481cff1f954bb6f989e76af27da7b051bf332df7bb1b04a8915dee01c00d986
- C/skills/造型依据.md SHA-256 33206f28f6f3fd243c164990d83a188000b4febae93e93b7ab36917e37b70909
- C/_internal/performance/reviews/floor128/k2006_support09/双靴和小腿.tsv SHA-256 d18099c9d03013e4f019f5bb9c4376c943ed3b25f1637fb9e93f34675d8055ac
- C/_internal/performance/reviews/floor128/k2006_support09/原片全幅.png SHA-256 44d52617baff9d3d5eb60d547127ea678028a08fc5c6bf98a06585132eb049d2

### 本人复算、实播及图表

- R/k2006_toe10/angles.jpg SHA-256 dcbab091b84926d7498749a9c70d4236b0fee5166bbd67cb30dbb209c33a3923
- R/k2006_toe10/baseline.json SHA-256 592d4827bbfe7405bcf7054058e43d655c546e689f103f45f85386d4ee7d9269
- R/k2006_toe10/check_run.json SHA-256 65906f8ee047136456e1d73a900bfb8466bb14bad54f1148961721879d79e6ef
- R/k2006_toe10/clock.jpg SHA-256 cac5770fb80c62c4f83a006480c068eef07a4d0d967075c9e14803d1d95316a1
- R/k2006_toe10/color.jpg SHA-256 a29cdc4b50ad8d5932490fafb0312411e5af4d13fb33ae8846f2883c9b6a5314
- R/k2006_toe10/foot_Composite.jpg SHA-256 44123ae61df66a6ca4973cf8388bf1865027639f3c730d6a6e73ea1878c4f7a9
- R/k2006_toe10/foot_White.jpg SHA-256 d8847cd5ef613000e6b5c6c7b4dd38f517c421a72e26d2ba7db5a39f1bce6302
- R/k2006_toe10/joint_check.tsv SHA-256 33ff400788be5a3c4ce0904d0a6a5ed5749f65f9022daf08a68b6e254de72330
- R/k2006_toe10/measured.tsv SHA-256 a78215b485ce6462be8d04abb225cd1c6ead001db52f55f0357bb2fa9fd58961
- R/k2006_toe10/playback.json SHA-256 e618e0c1fd1d7dc274efba8a3cddd4ffe3d82e3fcaa0d73f95eea761e3c38900
- R/k2006_toe10/proof.jpg SHA-256 2e2201de3b0c57aaf51e949bc89168621af3890c2d2869c13b13294f34aa97f9
- R/k2006_toe10/published_check.tsv SHA-256 33ff400788be5a3c4ce0904d0a6a5ed5749f65f9022daf08a68b6e254de72330
- R/k2006_toe10/replay.jpg SHA-256 b78f38309dd71f38b04c4b3b46e6fd2da07d51014c7cc07e4e250eb4119f5e6b
- R/k2006_toe10/scrub1.jpg SHA-256 d6386d4698ed9521a4d62299b5fda940ba442bbc673c4f4b14484f5a42ee1b51
- R/k2006_toe10/scrub2.jpg SHA-256 b34c9dbc72bb3becc4484c4790ebad2d0709b754e169f72fb97a78a5e8ee8c9f
- R/k2006_toe10/scrub3.jpg SHA-256 bc7e9527f8f2f7ae2448941555a6babfbcdd2b5a3edfed2289a2e716fe76d335
- R/k2006_toe10/scrub4.jpg SHA-256 a72c9b0e3a79b106ca42ba9ab665cfeba2774d524ae50fd2cf257073348b1e94
- R/k2006_toe10/scrub_run.json SHA-256 d37f83b4ac361a8b820cc8880c60807387a6274130ad79a9fe6e62f21394ce7f
- R/k2006_toe10/space.jpg SHA-256 f69cf69d053b91b22e780d5b2d4839c876fbd7e73e375cc461b4d6acdefeb321
- R/k2006_toe10/verified-unity.json SHA-256 693f200a739890d2d6675df1c7b7d378b63f815ff5b1eba56d887612cb4b2fc6
- R/k2006_toe10/white.jpg SHA-256 f55268625780f88535f0f50df9299da2405928dd38afa65e127118bd5aeacdac
- R/k2006_toe10/原片全幅.png SHA-256 44d52617baff9d3d5eb60d547127ea678028a08fc5c6bf98a06585132eb049d2
- R/k2006_toe10/双腿交叉.tsv SHA-256 e192548de60cfc58a4605c7ddde18cceacc96475b470546b6c4d64e52b227f19
- R/k2006_toe10/双腿交点.tsv SHA-256 537a8d157c71c8875d9ccb19418ac1c9943a9ec802a31c2aea281b5fc00766c2
- R/k2006_toe10/双腿净空.png SHA-256 308fd4182cc6ae9c23e9e1496b22e1af59be3fcbe893d0f9a49e7837669f539d
- R/k2006_toe10/双靴和小腿.tsv SHA-256 f5aee840ecf1af950ec03fe09e99118058ce61abdb56e5f4937448cabcf8eaf0
- R/k2006_toe10/右膝与靴尖.png SHA-256 8919220919ad36897b92a1de708ed1c46225dc24b8faa122eb9608180f70da7a
- R/k2006_toe10/右臂复算.py SHA-256 c023a4894c46c6d8be3e9acae211c049b8604717f43051e0e96b858914ea06fe
- R/k2006_toe10/右臂复算.tsv SHA-256 249d2ee5648f0ac359b42453b136a99db550ba83f6b1c49262344aff85842ca3
- R/k2006_toe10/复核双腿.py SHA-256 b97620b9bdf658602371f5b24b729d3c42d7aac589348aa3e3f332f3b4815431
- R/k2006_toe10/复核右膝.py SHA-256 d6a70de0119c24b93afecc47140cdd820714df57aa2fae53407a2cd5de958bb6
- R/k2006_toe10/复算左膝与左臂.py SHA-256 f4d7425c861854c04399be4013bf7eca38993fc1bd76b4d6951441c0f58d1b1d
- R/k2006_toe10/支点图.py SHA-256 e3b92aca4bec3b5c54c1308f96e7d8b4b048faed8734fbeab080d110426893e8
- R/toe10_实播.py SHA-256 9c2fe8e3c44356599a003806962308c2347409c31d54e5446c9506df6b9a6db5
- R/toe10_重开检验.py SHA-256 4b7db3790dd4380d89f37dde321b2964f7fb80ea54dcb6a3edbe6f49f72d31b3
- W/runtime/blind_floor128_2006_toe10.log SHA-256 cd80f0e42a865389985dc958fd5a111aa2cbce534f7545401a298247db7c42df
- W/runtime/blind_floor128_2006_toe10_scrub.log SHA-256 e039f99bce516f0378978b078bf75d08beccf9375cb29840352498cb9cf8e182
- C1Motion/Assets/C1/Consequence.cs SHA-256 8a50b4ad98c2d04f807686a5680f076c774bb8364dfdc4ef7599f292ce7a91df
- C1Motion/Assets/C1/Limbs.cs SHA-256 9f396ff7e6f6ea4dc79e8f70cbf284da5f289b7c0364054ec3f0bf00efd72138
- C1Motion/Assets/C1/Workshop.cs SHA-256 b5e1e8df43533127fdc0ce26ebecf43302665e7d85b30298bfba95863df17696
- C1Motion/Assets/C1/LibraryC1/k2006/k2006.anim SHA-256 e4fc3fe7f4fb0e99796e98895d7a5428abf2797f3702d99b59bfe2d8cc6e4897

### 发布包图表及文件

- angles/Back_Composite_0051.png SHA-256 ae5c72b751a41bc807d1dc5e41c035bd222beeae5507b13f02a4c048bed7c906
- angles/Contact_Composite_0051.png SHA-256 b01af871c42445c72bd74ecad6762d57fb9ac60ddbad0cfd4ffbfcb4e103c87f
- angles/Face_Composite_0051.png SHA-256 86b68482a4144e2f44b8ab46c8d795484c3e71be8aaea5d55dee4796c1c8fc1f
- angles/Hand_Composite_0051.png SHA-256 052f5fa26de7e860606709a475a24fcf30bc3aef801bb11376f8219dafd630a0
- angles/Hero_Body_0051.png SHA-256 e50bae68815074cdfb63c3aec59a97d8104a384a82ac1bc349d4ec92a948d718
- angles/Hero_Composite_0051.png SHA-256 e50bae68815074cdfb63c3aec59a97d8104a384a82ac1bc349d4ec92a948d718
- angles/Hero_Core_0051.png SHA-256 e50bae68815074cdfb63c3aec59a97d8104a384a82ac1bc349d4ec92a948d718
- angles/High_Composite_0051.png SHA-256 614cd1a0bd1f5600d8d2d4ed90398bf2bc3998dee3f8e5f93f0f569ee8afa94e
- angles/Side_Composite_0051.png SHA-256 e0444c6702bcdbdcdee0321ae3f089dea0274b7196a46733367824707895b908
- angles/ThreeQuarter_Composite_0051.png SHA-256 05d59b7abf0d13c76f6d7e70181bcda394095536afa58f433c4eba075f425394
- angles/Top_Composite_0051.png SHA-256 1efbba3cc69bc778284f2c09f46647a0d50903768da14127a9476bd27def1714
- cameras.tsv SHA-256 914176e9c1823f3c73203326d1ac9ebafbd66ee648a77a9b4e60182d2372317a
- Composite.tsv SHA-256 8d28d723f8c1ef70f089a9e562f7c31eea58d8c92943a2d88b7441d3738728ae
- contacts.tsv SHA-256 7da780698a393334a8d18252840f1002cb1dd5618ea738862f57c1f6b8004268
- geometry/High_Composite_0051.png SHA-256 614cd1a0bd1f5600d8d2d4ed90398bf2bc3998dee3f8e5f93f0f569ee8afa94e
- ground.tsv SHA-256 031456e8670f609a5f19047697cc717dfdddac3757ddbe7f683e7a7ef60764da
- k2006_Wide_Composite.mp4 SHA-256 986788658242bcca6cd4d5b47b7e614e8bbc00f6176c7aea0e94b3b378d95234
- k2006_Wide_White.mp4 SHA-256 1561185e09020e232657e5f0f0994cfbbe2666fac6b3022c5f6528cbfdc07c58
- limbs.tsv SHA-256 034db6f5ac499a3f467c7f0db5c992374e44f1b6331f1234bf39079eff497ffc
- motion.tsv SHA-256 5e5e11ee2461941aa1b42005ccc468e0d2657233cafbe2739983ba396a194bd4
- reopen.txt SHA-256 6063d65015ef256d1688514168e6df12ee9cb21a2a9ef59b883790f33994f7b4
- sequence/Wide_Body_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Body_0013.png SHA-256 824503ce8290ed2705fb2a9dc9770ff66cab077950fe98a97d99f6cf928488ab
- sequence/Wide_Body_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Body_0032.png SHA-256 0023888e9fed28cbd26bb7ad37c9ff3125bd16d1ee04207062cda8ab1e7bfe44
- sequence/Wide_Body_0039.png SHA-256 c9fcf70708240c934539a68ea7b9d107343bdb426c1d98bcbd43cd7e4139e487
- sequence/Wide_Body_0045.png SHA-256 c25cd6d82f945ae21440d8c835a1fe0ed287ffe03063373e7d271b221910d7db
- sequence/Wide_Body_0051.png SHA-256 43f941595d1bb7aecb018491491064ae1702fbd6e26c742629597f601783299a
- sequence/Wide_Body_0058.png SHA-256 14e71ee779b0a32c669afe432bae487103a3f53a41966daa9430ef89a346214e
- sequence/Wide_Body_0066.png SHA-256 0b691aad41e10a4f46ad455c432284a984e974f57b39903a274f39032d045395
- sequence/Wide_Body_0074.png SHA-256 5f5b3089772aea7497960dbde2725bc399893ec61ae3ef4891a1ffe11d59c213
- sequence/Wide_Composite_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Composite_0013.png SHA-256 824503ce8290ed2705fb2a9dc9770ff66cab077950fe98a97d99f6cf928488ab
- sequence/Wide_Composite_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Composite_0032.png SHA-256 0023888e9fed28cbd26bb7ad37c9ff3125bd16d1ee04207062cda8ab1e7bfe44
- sequence/Wide_Composite_0039.png SHA-256 c9fcf70708240c934539a68ea7b9d107343bdb426c1d98bcbd43cd7e4139e487
- sequence/Wide_Composite_0045.png SHA-256 c25cd6d82f945ae21440d8c835a1fe0ed287ffe03063373e7d271b221910d7db
- sequence/Wide_Composite_0051.png SHA-256 43f941595d1bb7aecb018491491064ae1702fbd6e26c742629597f601783299a
- sequence/Wide_Composite_0058.png SHA-256 14e71ee779b0a32c669afe432bae487103a3f53a41966daa9430ef89a346214e
- sequence/Wide_Composite_0066.png SHA-256 0b691aad41e10a4f46ad455c432284a984e974f57b39903a274f39032d045395
- sequence/Wide_Composite_0074.png SHA-256 5f5b3089772aea7497960dbde2725bc399893ec61ae3ef4891a1ffe11d59c213
- sequence/Wide_Core_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Core_0013.png SHA-256 824503ce8290ed2705fb2a9dc9770ff66cab077950fe98a97d99f6cf928488ab
- sequence/Wide_Core_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Core_0032.png SHA-256 0023888e9fed28cbd26bb7ad37c9ff3125bd16d1ee04207062cda8ab1e7bfe44
- sequence/Wide_Core_0039.png SHA-256 c9fcf70708240c934539a68ea7b9d107343bdb426c1d98bcbd43cd7e4139e487
- sequence/Wide_Core_0045.png SHA-256 c25cd6d82f945ae21440d8c835a1fe0ed287ffe03063373e7d271b221910d7db
- sequence/Wide_Core_0051.png SHA-256 43f941595d1bb7aecb018491491064ae1702fbd6e26c742629597f601783299a
- sequence/Wide_Core_0058.png SHA-256 14e71ee779b0a32c669afe432bae487103a3f53a41966daa9430ef89a346214e
- sequence/Wide_Core_0066.png SHA-256 0b691aad41e10a4f46ad455c432284a984e974f57b39903a274f39032d045395
- sequence/Wide_Core_0074.png SHA-256 5f5b3089772aea7497960dbde2725bc399893ec61ae3ef4891a1ffe11d59c213
- sequence/Wide_White_0002.png SHA-256 0088bd94b92766f18fc7321e16117b16c71641442e6a2b34f05a1fa445f1ed2a
- sequence/Wide_White_0013.png SHA-256 e4e626f8165a55bd588f29c10027af7ffbf83005b2f1d5221938e087a2e63539
- sequence/Wide_White_0023.png SHA-256 8e4f42ea71a8917c4ba89ecfe817d1f22a7b34d9a1d76249dde1ee13077a7882
- sequence/Wide_White_0032.png SHA-256 0f45b5938e770ba3e38e437d60786bfcc015e828731fcfac9fa4f16024f5fcea
- sequence/Wide_White_0039.png SHA-256 364a912c06a0cda434b016cecf397ee1e787ac1db8e264fa8c98ef051fa2937e
- sequence/Wide_White_0045.png SHA-256 f0f323975f99661f65d54249a1e9f7d6a35581a2729d72010c2aab476310828c
- sequence/Wide_White_0051.png SHA-256 4aa209abac7d04c094b64fe3d94f511b561a64da43fb628b38d2f2e2ec1c00d1
- sequence/Wide_White_0058.png SHA-256 3b81bd7a8b0e01e11d412f3d5334b7cf4de7409fb8c0ffcc24c2a2953d819a27
- sequence/Wide_White_0066.png SHA-256 e489acd7265a2ad934381d99098ccfdb54ad9ee18cc4a3ed8c189c7b8e63f86c
- sequence/Wide_White_0074.png SHA-256 8893a8fb52b416ca6db428bbc22e1a066e1245b5ddd708cb0ae17de975d6a253
- space/FieldBack_Composite_0051.png SHA-256 fe5e43b843c91485235c06cc8d7bf29d83a064d2ae8dddf24b36752a45748a22
- space/FieldBack_White_0051.png SHA-256 025edd8b202e04be12fcb5a9f6763a4663d67dc72af9e39ceb512986928a3576
- space/FieldFront_Composite_0051.png SHA-256 907b400ef1e1f0acfa385f3cfe927b5b24536f85b34a41da2fe9c6d9d4b4b9da
- space/FieldFront_White_0051.png SHA-256 c25489f1592f42c82ea3a09683b6123ff6060325ddc797a3fe8d8a03a7a0fcfd
- space/FieldSide_Composite_0051.png SHA-256 d11a189eef23ad4d8360b9646d72eee024c9ca08cfa3028a5dd65694993422ac
- space/FieldSide_White_0051.png SHA-256 379b81a1872cf59951c58b9db7d563ad1acfe1318a0aff5df0567160eb76ad77
- space/FieldThree_Composite_0051.png SHA-256 60bd15f147d9f5506f349a22eadefb56fdebb0e50839201c39c09302b8d1e9e9
- space/FieldThree_White_0051.png SHA-256 20282f1fc84eb5ce6ec5419e2a49d035d36763839356c816729ca256054f946b
- space/FieldTop_Composite_0051.png SHA-256 d9bb0e6c32cb753df8ee515f9b668d8d49784a562527f5355fee7d33aa12e95e
- space/FieldTop_White_0051.png SHA-256 0a2b92db2dd27d8ea9204bb35ea40b850583e9e6ca6878e09d3af307555225ea
- transition.tsv SHA-256 d9816bf64bf3242637c32855df4d89ba8ef5b5dc6e8eecabad8eae6dc4c4d1cc
- White.tsv SHA-256 8d28d723f8c1ef70f089a9e562f7c31eea58d8c92943a2d88b7441d3738728ae
- 一致性.tsv SHA-256 d8b33607855ff53ce626cc75611122bc5b290798e463128bb3629380a82d83e3
- 双版复验.tsv SHA-256 a230acf076879b0223954c7b9649226e8d391b4de64a73b3b9b4cfe2b6dd99df
- 播放检查.tsv SHA-256 41c5616d8148809a7a2ed77e40018f2947b10cd630b2e477b9b081f93a8927fc
- 逐帧对照.tsv SHA-256 60bf12d969cacb0281d53849e710ef5b68eb2f9e1b212c70bd99ce52436ed626
- 重开实测.txt SHA-256 6063d65015ef256d1688514168e6df12ee9cb21a2a9ef59b883790f33994f7b4

### 私包实测表与逐张复审图

- proof/k2006/cameras.tsv SHA-256 914176e9c1823f3c73203326d1ac9ebafbd66ee648a77a9b4e60182d2372317a
- proof/k2006/contacts.tsv SHA-256 7da780698a393334a8d18252840f1002cb1dd5618ea738862f57c1f6b8004268
- proof/k2006/ground.tsv SHA-256 031456e8670f609a5f19047697cc717dfdddac3757ddbe7f683e7a7ef60764da
- proof/k2006/limbs.tsv SHA-256 034db6f5ac499a3f467c7f0db5c992374e44f1b6331f1234bf39079eff497ffc
- proof/k2006/motion.tsv SHA-256 5e5e11ee2461941aa1b42005ccc468e0d2657233cafbe2739983ba396a194bd4
- proof/k2006/reopen/Hand_Composite_0051.png SHA-256 052f5fa26de7e860606709a475a24fcf30bc3aef801bb11376f8219dafd630a0
- proof/k2006/reopen/Hero_Composite_0051.png SHA-256 e50bae68815074cdfb63c3aec59a97d8104a384a82ac1bc349d4ec92a948d718
- proof/k2006/reopen/Side_Composite_0051.png SHA-256 e0444c6702bcdbdcdee0321ae3f089dea0274b7196a46733367824707895b908
- proof/k2006/reopen/Top_Composite_0051.png SHA-256 1efbba3cc69bc778284f2c09f46647a0d50903768da14127a9476bd27def1714
- proof/k2006/reopen/Wide_Body_0051.png SHA-256 43f941595d1bb7aecb018491491064ae1702fbd6e26c742629597f601783299a
- proof/k2006/reopen/Wide_Composite_0051.png SHA-256 43f941595d1bb7aecb018491491064ae1702fbd6e26c742629597f601783299a
- proof/k2006/reopen/Wide_White_0051.png SHA-256 4aa209abac7d04c094b64fe3d94f511b561a64da43fb628b38d2f2e2ec1c00d1
- proof/k2006/reopen.txt SHA-256 6063d65015ef256d1688514168e6df12ee9cb21a2a9ef59b883790f33994f7b4
- proof/k2006/transition.tsv SHA-256 d9816bf64bf3242637c32855df4d89ba8ef5b5dc6e8eecabad8eae6dc4c4d1cc
- scrub/k2006/Contact_38.png SHA-256 457f0a8eb00939eafcb2b5abdc70b4a062230d806fa1f4e758767021f4f88353
- scrub/k2006/Contact_40.png SHA-256 9ea2d6aef37854378fd6c80464c4c5edc9ade2dfbf3c5c17aea47a0d740bb87a
- scrub/k2006/Contact_41.png SHA-256 e892e5807157c2a8cecbbc9398dac330c047d73973b484ee53ecd8139a20bd75
- scrub/k2006/Contact_42.png SHA-256 f9d8f97fd3d1ef563c49570c4c39ffdcdf3721e98fc3c86a06bc261398110655
- scrub/k2006/Contact_43.png SHA-256 0bfc8a875b85fa6dbc34b526a5d392c0b06a403642cc0d421cdf1ca64d75507b
- scrub/k2006/Contact_45.png SHA-256 439c7e0f83a8b937229289a7c44cee5db9ccd73ed68e7437b8e97cd3c58b2539
- scrub/k2006/Contact_49.png SHA-256 e5f2e4d300cd0b858b7f0d238689959352e5265aa5582a2df7a3b282a0a2948f
- scrub/k2006/Contact_51.png SHA-256 52f4418b825d6c63820c9e3c10a18a5502f63aad1ea523198b7a1d5eefbb5041
- scrub/k2006/Contact_53.png SHA-256 61cb1c2db1434415f3262e20efc1dd2a84443e45242fc5e6600d61b730a956cd
- scrub/k2006/Contact_54.png SHA-256 6ce6aa9fe3bf5092a51ebe112ac744912c552bb18bc850dfc7e15f9ad5e413d1
- scrub/k2006/Contact_55.png SHA-256 94abdc6e8edd16568ae296adcb5fca58a62f1080d244855fe73001ffaa46c867
- scrub/k2006/Contact_56.png SHA-256 7431e4a8dfc997b623ec13fc4b750f1ae23258e9eb881dc21b46a9cc2fc8be8b
- scrub/k2006/Contact_57.png SHA-256 0c450036eb58e4bd561c3270d3411ae18c50bb379e9fdbb5d6ab5b946e5c06ba
- scrub/k2006/Contact_58.png SHA-256 85a94ffd4e2b9eec805bf3f49432eb1160806078cd524c6f7644b687eb4d18be
- scrub/k2006/Contact_59.png SHA-256 b9253326e602eb990189ceeb0a6239f82b7659e59efd656c0c1ce0b8c5199072
- scrub/k2006/Contact_60.png SHA-256 874ed0cdf6378ff932122ac111fb15cffcdf162967f5e1442a82b22dd67a14cb
- scrub/k2006/Hand_38.png SHA-256 793def083ac7c5824ebc8733d25cb5e7becc85f907c6d5d658ceb61fb57fc4b4
- scrub/k2006/Hand_40.png SHA-256 2ab01f7201333ac49553e6c531f86636954c414e00f0cc67a3e5b08b776a6d3f
- scrub/k2006/Hand_41.png SHA-256 ce5b4b9e17119ca5862f7a09b1387418ddf09862e830ee9506f73148452cf37e
- scrub/k2006/Hand_42.png SHA-256 6c43bd144e4ced73789f04a53fe6eac819d074b078fe1ae9cf53beb09488ab57
- scrub/k2006/Hand_43.png SHA-256 2f445f6e98feb59cf9fc5306d96446d02e273fcf208dd78ece13eb9e43b0da96
- scrub/k2006/Hand_45.png SHA-256 c78b757a0672e85f2badec278cde0abccb0d05c48f6a8dfbaa66b468107c35f3
- scrub/k2006/Hand_49.png SHA-256 f176160ac404c8fe063d289ea0090a72a6ce7899ef15ab5babf453261d90cfbc
- scrub/k2006/Hand_51.png SHA-256 32da1f6843f97d01432204c51993ee9031e6bdc343685fadf3cda6b176cb90fd
- scrub/k2006/Hand_53.png SHA-256 08bdd00b293d01ff333382c467c82612c1887654fe3eaa659ba3c227ef5c10ce
- scrub/k2006/Hand_54.png SHA-256 4cae00e082600fc28a4c80010b63487d466403790bbb74b887fa839da18f7606
- scrub/k2006/Hand_55.png SHA-256 14eca645232ec5658933279942fb20478d93a2b3e052536b0a34b79b0422ecfd
- scrub/k2006/Hand_56.png SHA-256 05b2faaed978672540aaaa87b3104813c70a3ba170194b3bce984e950c2a1ba3
- scrub/k2006/Hand_57.png SHA-256 237c938673b14b85f21031543ce4d42754ab32f0d69e0a7b0131fa7b230f3992
- scrub/k2006/Hand_58.png SHA-256 74b49dd4b27d3efed061c9027fae37e72361eac487de334aefbab1091b82a7d6
- scrub/k2006/Hand_59.png SHA-256 b257e442975c440656d4650345297031f2998be3c7c1e12ee32ce57bf444d0dd
- scrub/k2006/Hand_60.png SHA-256 3672efbd963905eeb707866484217dc1fba1fe1a2ee30d86a6fef24945c7d560
- scrub/k2006/Side_38.png SHA-256 8691eac49ea440c10d43439ae11232f27d30b9788836412ee210ac5d52f1d4cd
- scrub/k2006/Side_40.png SHA-256 aeeb89a2fafd48974ca426f3be925ee70eac60bacaf8133d7b92fc6dd2c61c7f
- scrub/k2006/Side_41.png SHA-256 469d10ee0cb73c0c58ee930dcf106104a9301460c6f30ee500c5133ffe11461c
- scrub/k2006/Side_42.png SHA-256 1b5b519fa78e2e20c2084b4dd519b9ab91a021776e5505f4fb075dedc6502f20
- scrub/k2006/Side_43.png SHA-256 a976681c011ee6ca31ff4530c74a18d73d86fa103e0334280edcb114e5b059e5
- scrub/k2006/Side_45.png SHA-256 eb14609d709b2c8253c14ba306242270ca6b861f04ae2b28da2a1d6033044a7c
- scrub/k2006/Side_49.png SHA-256 10814fc82f81029596a2a087e1b79cd5b2565f80ea19988b1e792eeadacdf3b4
- scrub/k2006/Side_51.png SHA-256 847180b935df0fab2947a9377468ead560585e8291475dec2af9f3357cfb9558
- scrub/k2006/Side_53.png SHA-256 ea6010dfb3e3c2e2c5846eb5d3e763b3de7b406daf130e8c4c66a4d23a3cda7a
- scrub/k2006/Side_54.png SHA-256 9461cb0610d06e8f701cc9ec647ebab85f37eee389f35e947b06a08d20c45c8b
- scrub/k2006/Side_55.png SHA-256 7139968cb6f840beeb2c74fd1a054a968cfcde9584de519bc8e69d5bc4e092a7
- scrub/k2006/Side_56.png SHA-256 df3b7cb3ad711d66fac0c95aeb6e138fe86fca40f175853719a8928712385684
- scrub/k2006/Side_57.png SHA-256 92828d2a2c1c0399f2f4c254499a6fd6eadb975ce6182aac3e812a95f6de83aa
- scrub/k2006/Side_58.png SHA-256 9320307a4f54ae3168cdcde0e0a53e2e1db0a3f07fc3c56638cc3275ec8469e3
- scrub/k2006/Side_59.png SHA-256 fefb3f65263e558e56c6e5375bf5bb6c81414d1d9752c571082bf77e0737ccc5
- scrub/k2006/Side_60.png SHA-256 e8cc0a26a36a30b39286b08dc773cf65499cfcea50197e61ae268c9172372b2f
- scrub/k2006/ThreeQuarter_38.png SHA-256 731432975d91a836b78755e4d0c26a185452c6e4dc748265915f4e093bdfd71f
- scrub/k2006/ThreeQuarter_40.png SHA-256 51f9051dd1684e5d7a3b99e74a4dca86fc7ca7bbbb740408c7af9422cb77ba43
- scrub/k2006/ThreeQuarter_41.png SHA-256 bdc41832b676410ba122a8a6eb469122bfe712195c0776a531a673e3e6dc7518
- scrub/k2006/ThreeQuarter_42.png SHA-256 4f5e9523ddfa7336062d96027b23639d512243a9e0908f6e154b64200bf396a0
- scrub/k2006/ThreeQuarter_43.png SHA-256 4c8f91a3efdca4981aa181147cda84242f6900546145479b2d23512de1a69633
- scrub/k2006/ThreeQuarter_45.png SHA-256 f0fd97132b6be04842ab00d95000061c39415ae6821d2fe36f26beb0b65a0c73
- scrub/k2006/ThreeQuarter_49.png SHA-256 e7bf9fbb6f8e37d030c4b43c2f475373bccf389f2477d9842685d0af03a2e2cf
- scrub/k2006/ThreeQuarter_51.png SHA-256 19c05ad6dee220ed094870cd012682157ffd91ffbad8e8e11669055937bebdea
- scrub/k2006/ThreeQuarter_53.png SHA-256 b1f6453bc3469429fb41eb991590bdd85c9e5854ea482451ee9bf49f9ee3d44a
- scrub/k2006/ThreeQuarter_54.png SHA-256 9fa027d55ec1ecd8d95eda46623d496ab5fcbb125b5a59ad1168c0a31baf7418
- scrub/k2006/ThreeQuarter_55.png SHA-256 8f15f60775fb91188531f11e87881b622b89a4775704c4f6ddf062bc0d89e186
- scrub/k2006/ThreeQuarter_56.png SHA-256 71ef5e6a76a9823cf873d80eed59874a3eb3a9e272af194d38012276f8bc05e1
- scrub/k2006/ThreeQuarter_57.png SHA-256 53ab0f07765d2bd4c72b8edbc78e2eb72c323b8c66849777d1d58ab0f3b508e0
- scrub/k2006/ThreeQuarter_58.png SHA-256 1113139a5d4cff04bd4b0f4051a2d41ac4c970e1a624e65724fec62a8299cda0
- scrub/k2006/ThreeQuarter_59.png SHA-256 5978cf09b11e561b298a627911accadbbd6d9c56328e5edd3bb55f743136643d
- scrub/k2006/ThreeQuarter_60.png SHA-256 7468a00b8b368fe7ce63bdd54e85e5f0d3a091ffb86c04a522b2bfd69fd4efa7
