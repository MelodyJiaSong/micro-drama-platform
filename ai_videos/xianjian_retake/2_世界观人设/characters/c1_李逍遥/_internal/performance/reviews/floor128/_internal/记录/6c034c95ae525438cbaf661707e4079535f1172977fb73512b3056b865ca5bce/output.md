---
worker_id: floor128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k2006_support09_r4
status: complete
blockers:
  - 右小腿与靴子前掌相交，U54 到 U55 右膝突移
confidence: high
---

# 李逍遥 · 退走未成 · support09 独立复验

结论 k2006 support09 动作=退回 美术=未审

**右脚贴地横移已修，右小腿却穿进了鞋面。** 先看[右腿穿插核验](k2006_support09/右腿穿插核验.png)左下角的 U55，再看[彩色](k2006_support09/foot_Composite.jpg)与[白模](k2006_support09/foot_White.jpg)的同帧。右膝贴近地面，小腿向前压在朝前平放的靴子上，鞋筒上口空着。这个姿势会误导全身动作参考，退回本次 main 分支。原作还原及无额外特效通过，工程开包、编辑与双版一致性通过，替身动作可用性退回。电影图尚未送审，未选 G 图。正式 Web、用户确认均未审。保留前轮签名与其余动作原状。

## 需要修订的右腿

1. **阻塞 · 右小腿穿入前掌。** 私包 Body 的 Side 视角与两条全景视频均能看见这一问题。读本次 k2006.anim 的转向曲线和实测膝踝表，按 Limbs.cs、Consequence.cs 与 Workshop.cs 重建黑靴和小腿绑腿的表面。逐一检查绑腿纵向、环向网格边与靴面三角形在有限范围内的交点。鞋筒和绑腿正常在踝周相接。为排除接口重合，另计靴局部前向 Z 大于 105 mm 的交点。这一分界仅用于区分鞋筒与前掌。
2. U40–59 连续 20 帧右靴前部有交点，同法左靴全段无前部交点。U0 右侧检测到的最远交点位于踝前 66.90 mm，U45、51、54 分别到 175.32、164.98、186.79 mm。U55 有 21 处边面交点在前部，其中一处靴局部坐标约为 (−1.35, −64.72, 204.15) mm，几乎到鞋头。这里的前伸距离是相对踝的坐标，不表示穿透深度。用踝指向膝的向量与朝鞋尖的局部前向求三维夹角，U42 约 1.00°，U54–57 依次为 20.87°、0.69°、7.12°、14.25°。U55 右膝高 97.14 mm，右踝高 92 mm，整条小腿几乎与鞋面同向。
3. **右膝突移。** U54→55 右膝世界位置由 (0.38655,0.09700,−0.08387) 到 (0.28717,0.09714,−0.21255) m，20 ms 改变 162.59 mm，前后相邻段分别为 58.57、49.01 mm。SupportKnee 只在膝高低于 97 mm 时修正。按脚朝向重建的修正前膝高，U54 约 56.44 mm，U55 约 97.13 mm，突移恰逢修正退出。地面最低点合格不能消除同侧腿脚相交。
4. **建议。** 后腿屈下时让足跟抬起，以前掌或鞋尖作支点，随小腿方向调整靴子，避免硬锁整块平底。若需平底着地，改后脚落点和膝向，给膝踝留出合理夹角。让膝盖离开支撑时平顺过渡。复看 U40–59，重点对照 U42、U54–57 的正侧与斜侧、前掌支点轨迹和右膝连续性。维持左臂和膝的净空。

## 已通过和保留的观察

- **主动撤步与支撑。** 全 82 帧至少有一只脚最低网格点在地面。右脚离地段为 U19–30、39–44 和 58–68，左脚为 U32–37 和 51–56。先交替撤三步，低身后左脚先收，U57 两脚落地，再收右脚。左脚连续接地 67 对相邻帧，右脚 49 对，踝水平位移均为 0。U54–57 右踝从上次的 151.57 mm 平移降为 0，Wide 投影保持 (1292.96,930.46) px。U58 右鞋已离地 8.815 mm，右踝开始回收 19.09 mm，U63 抬至 119 mm，U69 着地。原横移问题解除。考虑鞋底转向，U54–57 靴底前端约 201 mm 处的标记仍绕踝转动约 9.11 mm。图中橙色为 U54 右踝，青色为当前右踝。
- **手、左臂与左膝。** U45–51 左手分组最低点高 0.678 mm，左腕中心在该段最大移动 31.21 mm。手下探、短撑和放开可读，不能把近地等同掌面完全固定或真实受力。右手最低点高 405.024 mm，后伸平衡。左臂对左腿按有限线段复算的全段最短轴距为 U54 的 200.414 mm，直接取关节表得到 200.418 mm。重建关节最大位置差 0.0197 mm。左肘到左膝最短 211.367 mm，左腕到左膝最短 246.038 mm。轴距不代表表面间隙，已对照四个机位确认未见前轮的左臂穿膝。衣摆最低高 129.118 mm，U38 附近大腿和衣角局部交叠，属非阻塞注记。右腿最低点高 0.476 mm，发生在 U55。
- **原作还原。** 沿用本人首次盲审字节。核对新复玩 flee128_d 的完整 frames.dat、事件、输入、存档与前三次相同，单独解码 F108–137 全幅和 2 秒摘片。新采集为提交方的 PID 75708，记录返回码 23，本人未另启动游戏。5630 ms 发出退走指令。F123–125 仍朝左上，向右下退约 (+12,+6) 像素。F126–127 于 5790、5950 ms 显示失败低势，F128 即 6070 ms 回位。前有同伴受袭，后有同伴出手，未见李被新命中或逃离。左手撑地、后腿姿态及起身过渡属于替身补演，游戏像素不能确认手别或膝盖触地。工程主时钟取 flee128_a，未将 d 冒作驱动源。U23 至 U49 骨盆投影从 (999.78,557.97) 到 (1210.85,812.69) px，包含撤步与俯身。U45、51 对应 F126、127，U58 起身，U66 收势，U81 回到 U0。按拍点对应，排练用时另计。没有添加法术、兵器飞行、受方或拦阻者。

## 隔离重开与两版实播

- 仅重开本轮新解压工程。Unity 6000.7.1f1，NVIDIA RTX 5000 Ada Generation Laptop GPU。check 再 test 顺序执行，返回均为 0。场景 Assets/C1/LibraryC1/k2006/k2006.unity，12 条曲线，无缺失，U0–81 手臂限位、腿部伸长均为 0。关闭核心层成功，U51 步长加 0.015 m 实测变化 0.01473863 m，复位误差 0。转向 42° 目标漂移 0，接触点变化 0.04075279 m，姿态响应 0.07542942 m。
- 重开日志记录 184 次衔接采样。另表 Run、Sidestep、Guard、Clinch 各 65 帧，手臂限位、腿部伸长均为 0，最低足尖偏差约 7.45×10⁻⁹ m。六张重开数据表与发布包逐字节相同，15 个机位，Wide 俯仰 7.18188°，垂直视野 23.82243°。U51 重开 Hand、Hero、Side、Top 和 Wide 的 Body、Composite、White 共七图与发布图逐字节相同。另查看发布角度和场地全图。私包 Body 的 Contact、Side、Hand、ThreeQuarter 分别在 U38、42、45、49、51、54、55、56、57、58、60 补看，计 44 张 1280 宽图。
- 两版均为无音轨 H.264、1920×1080、50 fps，82 帧，1.64 秒。从 0 至 1620 ms 间隔均为 20 ms，逐帧轨迹与相机表一致。分别用独立 ffmpeg -re 进程完整解码，缩放到 960×540 的灰白版最大 RGB 通道差为 0。目看双版对照、U38–61 连续逐帧和 U51–62 足部特写。两版同现右腿问题。离屏双版缓冲按 1 倍和 0.25 倍调度，实耗 1.643056 和 6.562448 秒，最大调度偏差 23.22 和 29.77 ms，未验证用户桌面播放器。

- flee128_d.mp4，进程 772，返回 0，实耗 5.1859 s，SHA-256 10eb3816a7e69d80046b98e02851fef771754d167887384d92af13d93408cf30
- k2006_Wide_Composite.mp4，进程 27144，返回 0，实耗 4.3757 s，SHA-256 bf5e1135cdffa54cad8b657ce3bb35e20c50e8d68bda6953fc8a9036955f3219
- k2006_Wide_White.mp4，进程 68084，返回 0，实耗 6.5376 s，SHA-256 721920ca124080644e69324d5bd430d1e728ed585eac8caa456b6b717b6c6357

## 版本及证据 SHA-256

C 为 ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥。W 为 C/_internal/performance，R 为 W/reviews/floor128。下列包内路径相对 C/actions/k2006_退走未成/Unity/support09，发布清单 79 项全部核对。私包根目录为 W/runtime/blind_floor128_2006_support09，工程为其中的 C1Motion。重开及补帧路径相对私包的 _internal/performance/renders。

- k2006_support09_Unity.zip SHA-256 718ab95818b7a7194626ca4cc564a6581a4446d268f1192590c1b5a8a0e33a3e
- SHA256SUMS SHA-256 1164bcbbd2407234a1ee962a586916d7f146ceea1779ec763ee69280f0cf43ff
- k2006_support09/冻结.md SHA-256 1c746a308e1e48f366c4193c2d351790132f944e2d04b28ebcdc4d79950abde8
- 前审 output.md SHA-256 620de903fb315d38cdac6949c4e48704ac5da31791f465c075c6a3f828e03adc
- 前审 support05.md SHA-256 ccb21c69801c6b8cd11506f48290c3773e316252eaa164c142264d7e212cee58
- 前审 support07.md SHA-256 2e9fdccb95ffee2e97ff8c12a800cf7cd18a84f2e9b057f414a11a1139c9989d
- W/takes/flee128_a/frames.dat，原采集 PID 61380 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_a/capture.json SHA-256 a4bd49a46907219800a3acc0c20df6dfd11ca1a222f3364221ecdc0bcc540e10
- W/takes/flee128_b/frames.dat，原采集 PID 58612 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_b/capture.json SHA-256 e63746073aa1f2f2ad0e40dc329828110b049ef559e9c30b6883829e111d8603
- W/takes/flee128_c/frames.dat，原采集 PID 38320 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_c/capture.json SHA-256 5cd8eef3e26d8fbf25cc8065d600189ab3d183ba86318e29617a3db59980385e
- W/takes/flee128_d/frames.dat，原采集 PID 75708 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_d/capture.json SHA-256 2799377d9700f52136d06ea708946a6d0e79d5b0ac4f5468c08e68b1b3a057b9
- 四次采集共用摘要 1.rpg SHA-256 084cbb6c664b32da1217e3a9e54f1fc716fca4f16b2067e816c278a6e9b8a5a4
- 四次采集共用摘要 inputs.txt SHA-256 fec8f85862b669bcdcdfbaa93276d780434e1ff213d9bad6d5e5359a8905d9ea
- 四次采集共用摘要 events.tsv SHA-256 d484492e937ac138eba70a957b44b3637fb2a00a061e8c3bc6bad28ca346be0c
- C/actions/k2006_退走未成/ref/flee128_d.mp4 SHA-256 10eb3816a7e69d80046b98e02851fef771754d167887384d92af13d93408cf30
- C/actions/k2006_退走未成/ref/原作观察.md SHA-256 10139c15b76eae7a6c2f1783f3e5c1fd13dc4bc8c19d48bba9d1d08f8bccf782
- C/actions/k2006_退走未成/ref/修订后复玩.md SHA-256 8b5d68d2469f2dfa3fd8043e039106fb889d1cf636ccd3afd65005a2679a2279
- C/actions/k2006_退走未成/k2006_退走未成.md SHA-256 13ff0bd36f3be30e79bfdd44f12f86f54b7ffc5c03c743d9f979c466c5961455
- C/actions/k2006_退走未成/版本记录.md SHA-256 e8ad2654364a6d80ba25addaed318dfe8403bb7e29d1092171f3c713a0f2d4c3
- C/actions/k2006_退走未成/支撑核查.md SHA-256 d8def6128545046fafc8b8628c1c4866186339c1612415d7f42bbe25dfa8425c
- C/skills/造型依据.md SHA-256 33206f28f6f3fd243c164990d83a188000b4febae93e93b7ab36917e37b70909
- C/_internal/performance/reviews/floor128/k2006_support07/feet.tsv SHA-256 a9217019358b2f9c8f46d1a99f26011661533f8c953e5920f91e27f91890db5b

### 本人复算、实播及图表

- R/k2006_support09/angles.jpg SHA-256 facfc5ec2182b1de2eb4247d8f41a3ce1266a6d89d54865aca04c151d62e9c81
- R/k2006_support09/baseline.json SHA-256 6deac83c84063cb7f0a4985412673868e76e24dba1edd7b43d81e91040961c71
- R/k2006_support09/check_run.json SHA-256 a0e51d4e449ce60eb93044088a7fe36ede0923922caa690e9d325b5a2e0dc73a
- R/k2006_support09/clock.jpg SHA-256 3c6500f6432be67ef8fc2c225901ee04f3faf9411553d4f99e3f4bb3912f23f5
- R/k2006_support09/color.jpg SHA-256 8a7a9b17a5eae4191b67158dc9f2b0855cedee257c841e0319fa71e57937e0af
- R/k2006_support09/feet.tsv SHA-256 a14f41fac235d7f9c2fb0c7ce0888582525893c6027f7cc129cecb45ccd3b8d5
- R/k2006_support09/foot_Composite.jpg SHA-256 e317e21141563bd7d674a61243f3ba30da582767b5e1be48b0b00308d4f94ac3
- R/k2006_support09/foot_White.jpg SHA-256 611135db148288d3b0179a932818d242240f34d24118de99f089cbfa002b4594
- R/k2006_support09/joint_check.tsv SHA-256 62f59f5d6ec2dd940afcd529958b4b5291189d2e87c34c754174fdf5954f25a5
- R/k2006_support09/measured.tsv SHA-256 bb783a9c14c1ffda1d1301cbd2e5abc7b53a1608827fc99d9208ca604874ac93
- R/k2006_support09/playback.json SHA-256 479b82963528869f5916d3c6bbddcb13209c6b6f561449f3053a573891e51c60
- R/k2006_support09/proof.jpg SHA-256 79d0a6add6ec3d7bd58c7ca3d79f19eff9121d024d35ad505b188b6ec7e15d77
- R/k2006_support09/published_check.tsv SHA-256 62f59f5d6ec2dd940afcd529958b4b5291189d2e87c34c754174fdf5954f25a5
- R/k2006_support09/replay.jpg SHA-256 b78f38309dd71f38b04c4b3b46e6fd2da07d51014c7cc07e4e250eb4119f5e6b
- R/k2006_support09/scrub1.jpg SHA-256 1a0673fcbf29b89afeb3e72dc37302b77b772e031f3146f7567d8c818f7ece08
- R/k2006_support09/scrub2.jpg SHA-256 dd3abd78a8bb494990742ffb54b69cef00811ff6febc375f3f48c0e4df066f6e
- R/k2006_support09/scrub3.jpg SHA-256 a346c719ddb9b68376990a8dd56fcf10ed027ae2ed3270e08e191eda7ef9125a
- R/k2006_support09/scrub_run.json SHA-256 5155636ad6c7983fa1929062eaecf96582511322e38abcc273440c73a5216443
- R/k2006_support09/space.jpg SHA-256 67f205127b5b7505a9abb2fcb0e4e2568d85f5237f63550033087e43edea4481
- R/k2006_support09/verified-unity.json SHA-256 49a5f7a87407129323578c7a0b80571fc40ef60ffc91e3d28390173997c62ffa
- R/k2006_support09/white.jpg SHA-256 55ee8bf8732fdfdc24dea7513642f7bbf94c5e67445d318b33a26a79f44a1e70
- R/k2006_support09/交点定位.py SHA-256 d69ff40e9dbcd3df646499d3fc4dc66a39fdf522fe0ea8bae7db3c253da01efd
- R/k2006_support09/原片全幅.png SHA-256 44d52617baff9d3d5eb60d547127ea678028a08fc5c6bf98a06585132eb049d2
- R/k2006_support09/双靴和小腿.tsv SHA-256 d18099c9d03013e4f019f5bb9c4376c943ed3b25f1637fb9e93f34675d8055ac
- R/k2006_support09/右腿穿插核验.png SHA-256 87344e34dd42bb1af3e17d1fda65cca2a133b5c36cfbc763f8754f2b080b642c
- R/k2006_support09/右膝与足背.png SHA-256 3e9227aa0e8a1470903b37dfdab1c7a705e46414941e176083f678c20d71e334
- R/k2006_support09/复核双足.py SHA-256 948f97872d9a3ccb2e55283b481bcb886ec12a96ae9c025b432b5f03a68f8c74
- R/k2006_support09/复核右膝.py SHA-256 43f75febb4ef98dfb6b38c937cfc91fd9715ebbb3ce789093ad71495737c3917
- R/k2006_support09/复算左膝与左臂.py SHA-256 8cda2a9f376d873ae29bd6da1d820a84bf704e19e3eb754ee10603fb776353c3
- R/support09_实播.py SHA-256 b2872e4a2ca7b5656b915f5149830d2137356852a246a09bc89453181e7f895e
- R/support09_重开检验.py SHA-256 b67c156df08fdd33d69f316255fc234b89272938f96348386e9ac906bd806925
- W/runtime/blind_floor128_2006_support09.log SHA-256 90a8025c2eadfa489f560929ac0fb45e3ca84aee21c605c1d12d37897d6cf26e
- W/runtime/blind_floor128_2006_support09_scrub.log SHA-256 9d0db1b3b2aaca2bbd3d81e919d72c4b843cc4aa219b71e6e51a153827e8bb34
- C1Motion/Assets/C1/Consequence.cs SHA-256 610f6b440ce4f47875449b9905a461515cb11161d1f3e37c340e24c97d18b5af
- C1Motion/Assets/C1/Limbs.cs SHA-256 e83964dd6477cb6753b92c1fe8bb0dac686fcd5327d4dc50125f6c3b546f84ff
- C1Motion/Assets/C1/Workshop.cs SHA-256 b5e1e8df43533127fdc0ce26ebecf43302665e7d85b30298bfba95863df17696
- C1Motion/Assets/C1/LibraryC1/k2006/k2006.anim SHA-256 e4fc3fe7f4fb0e99796e98895d7a5428abf2797f3702d99b59bfe2d8cc6e4897

### 发布包图表及文件

- angles/Back_Composite_0051.png SHA-256 e8b05cb7a979906e1ae3cdf386d7f2f61de5e11f39c2affddbb6de217aa92a5e
- angles/Contact_Composite_0051.png SHA-256 a99eba59f78f46c92f6b4be81256ef1a77fb8f36085e9de74f41b30d92a9c458
- angles/Face_Composite_0051.png SHA-256 1516e76232871694022d8a5e1a49680a3c563ee53d8168ad0c9a5338ced1fd12
- angles/Hand_Composite_0051.png SHA-256 dc221ad14ac1faf40f7b6c37708cada5024e038f7d0f9b608d6ab9bf923fa99c
- angles/Hero_Body_0051.png SHA-256 fe895d16ba3c0927a6012ed6204ad4d58fe11e1add9553f8aae9a2c97cb50943
- angles/Hero_Composite_0051.png SHA-256 fe895d16ba3c0927a6012ed6204ad4d58fe11e1add9553f8aae9a2c97cb50943
- angles/Hero_Core_0051.png SHA-256 fe895d16ba3c0927a6012ed6204ad4d58fe11e1add9553f8aae9a2c97cb50943
- angles/High_Composite_0051.png SHA-256 fa445a6fd0d98d313204b3e6376637d534d5ce04c9176465d18f059671fe5886
- angles/Side_Composite_0051.png SHA-256 7cd3e8622b4d4007990970dbdd447c97ffe30877a76f333b3dc1535b554ee8ab
- angles/ThreeQuarter_Composite_0051.png SHA-256 1ded217be31f44505efe57254e7efcc39ad97f9d2fa7cdb723096c5d7782f6ad
- angles/Top_Composite_0051.png SHA-256 9fe5ee967296620a119c6ff85d6d31f9578c79af33a302bd550ecf0b16e30426
- cameras.tsv SHA-256 914176e9c1823f3c73203326d1ac9ebafbd66ee648a77a9b4e60182d2372317a
- Composite.tsv SHA-256 7369ed4d8332dd4864d0a58c82bd5f0981f36ed8e1a0dd64f98e8cfc174afdf7
- contacts.tsv SHA-256 ec1bd751626756c179c37eb1443406c4d07b0657cc2fef2ebed75d8709525659
- geometry/High_Composite_0051.png SHA-256 fa445a6fd0d98d313204b3e6376637d534d5ce04c9176465d18f059671fe5886
- ground.tsv SHA-256 2506e00e2fc1f6f422678eb7ef9767d6e35686fb7644dd0e92f57c32513afb99
- k2006_Wide_Composite.mp4 SHA-256 bf5e1135cdffa54cad8b657ce3bb35e20c50e8d68bda6953fc8a9036955f3219
- k2006_Wide_White.mp4 SHA-256 721920ca124080644e69324d5bd430d1e728ed585eac8caa456b6b717b6c6357
- limbs.tsv SHA-256 3addee35d1f27e86dcb2196cb67ce9065e9511c56c79aba94ad7679ec0413c33
- motion.tsv SHA-256 71f9986893238dfe83eaf6610165eade21322fab239d8dd991abf7ce5ae5d074
- reopen.txt SHA-256 1e71101265067fd86c625bc662621d7c5ef19afddcba11216dc787dfb1dfb93e
- sequence/Wide_Body_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Body_0013.png SHA-256 92977f170d213560370d5c6261c3c5741dda7044363ae8f254e5ddef58251f34
- sequence/Wide_Body_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Body_0032.png SHA-256 47d7474b45fa76e7582df5f0f48aba66505b4a7d81fd59476dbd1d01602fb158
- sequence/Wide_Body_0039.png SHA-256 d3c07e3d4443ed6cb8904da488e3f6c1108f2ab698971f57a18ca3d5cc3e413b
- sequence/Wide_Body_0045.png SHA-256 a6a5ea4c3f7673907f7e856f7f6c606ec6a5b71a05d92edb037c2f53483fbce8
- sequence/Wide_Body_0051.png SHA-256 3dfdf9033308e62f915f45aa708f3ae8a4e25f73dd55d435e6554fe570bd9b18
- sequence/Wide_Body_0058.png SHA-256 8d3bc3d904823abc463d6400edccf1e1f99eb49041223c80bae199dfe493c9f7
- sequence/Wide_Body_0066.png SHA-256 fc3fb3aa579d9785d48e5fe5b0e78d3d7466c09788e7f1ddcf3ca72ea894b21c
- sequence/Wide_Body_0074.png SHA-256 933994658e0d4669251756634b4770971c1dd421fa4a5463750d7f92e82e532a
- sequence/Wide_Composite_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Composite_0013.png SHA-256 92977f170d213560370d5c6261c3c5741dda7044363ae8f254e5ddef58251f34
- sequence/Wide_Composite_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Composite_0032.png SHA-256 47d7474b45fa76e7582df5f0f48aba66505b4a7d81fd59476dbd1d01602fb158
- sequence/Wide_Composite_0039.png SHA-256 d3c07e3d4443ed6cb8904da488e3f6c1108f2ab698971f57a18ca3d5cc3e413b
- sequence/Wide_Composite_0045.png SHA-256 a6a5ea4c3f7673907f7e856f7f6c606ec6a5b71a05d92edb037c2f53483fbce8
- sequence/Wide_Composite_0051.png SHA-256 3dfdf9033308e62f915f45aa708f3ae8a4e25f73dd55d435e6554fe570bd9b18
- sequence/Wide_Composite_0058.png SHA-256 8d3bc3d904823abc463d6400edccf1e1f99eb49041223c80bae199dfe493c9f7
- sequence/Wide_Composite_0066.png SHA-256 fc3fb3aa579d9785d48e5fe5b0e78d3d7466c09788e7f1ddcf3ca72ea894b21c
- sequence/Wide_Composite_0074.png SHA-256 933994658e0d4669251756634b4770971c1dd421fa4a5463750d7f92e82e532a
- sequence/Wide_Core_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Core_0013.png SHA-256 92977f170d213560370d5c6261c3c5741dda7044363ae8f254e5ddef58251f34
- sequence/Wide_Core_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Core_0032.png SHA-256 47d7474b45fa76e7582df5f0f48aba66505b4a7d81fd59476dbd1d01602fb158
- sequence/Wide_Core_0039.png SHA-256 d3c07e3d4443ed6cb8904da488e3f6c1108f2ab698971f57a18ca3d5cc3e413b
- sequence/Wide_Core_0045.png SHA-256 a6a5ea4c3f7673907f7e856f7f6c606ec6a5b71a05d92edb037c2f53483fbce8
- sequence/Wide_Core_0051.png SHA-256 3dfdf9033308e62f915f45aa708f3ae8a4e25f73dd55d435e6554fe570bd9b18
- sequence/Wide_Core_0058.png SHA-256 8d3bc3d904823abc463d6400edccf1e1f99eb49041223c80bae199dfe493c9f7
- sequence/Wide_Core_0066.png SHA-256 fc3fb3aa579d9785d48e5fe5b0e78d3d7466c09788e7f1ddcf3ca72ea894b21c
- sequence/Wide_Core_0074.png SHA-256 933994658e0d4669251756634b4770971c1dd421fa4a5463750d7f92e82e532a
- sequence/Wide_White_0002.png SHA-256 8a69e3d83c278f5220891012bdd968bea9d9d7ab4c26e3396cf9956bc4c42980
- sequence/Wide_White_0013.png SHA-256 e4e626f8165a55bd588f29c10027af7ffbf83005b2f1d5221938e087a2e63539
- sequence/Wide_White_0023.png SHA-256 8e4f42ea71a8917c4ba89ecfe817d1f22a7b34d9a1d76249dde1ee13077a7882
- sequence/Wide_White_0032.png SHA-256 c95688f859b540185413f658f9a1f5cf3586a391819a70bb45b5c7694a2f97e2
- sequence/Wide_White_0039.png SHA-256 79855dd287e14768220ca260f671c51257c28f68cd1098a7172f9a739ca76447
- sequence/Wide_White_0045.png SHA-256 24226ea865d615720b58a772b06e4a3e8a05fecfb93843fd5bf5091af1ba1491
- sequence/Wide_White_0051.png SHA-256 487ec0215a56628fd4c5aa5ee00917c2507d78cf700563889c647c60eb48fe92
- sequence/Wide_White_0058.png SHA-256 89bf0e289251ec57b77df50f69d1225b48d7d31cc415a4a93a0301a2850ea195
- sequence/Wide_White_0066.png SHA-256 92947feb97f00e00676a1e139ddf3aac788984f05c052b1741a79edd933f7bb1
- sequence/Wide_White_0074.png SHA-256 8893a8fb52b416ca6db428bbc22e1a066e1245b5ddd708cb0ae17de975d6a253
- space/FieldBack_Composite_0051.png SHA-256 a9acfd730606dbc11153475ff9ee4dc5ea5097af1f6d4d69a225bc537c41f3f0
- space/FieldBack_White_0051.png SHA-256 47a5cce9d73a9e589e2a505540ff205bf9102cc20d7c3bc22a6674c4048eef1c
- space/FieldFront_Composite_0051.png SHA-256 20a4dfae3622c210e4b8d92251ff7372a94be9a5c6f436d0d999b11155f539c4
- space/FieldFront_White_0051.png SHA-256 37fd3536982f03fe5ca0386bf80cbdc06bfed397dbf5ee72d25235512ac2f2e3
- space/FieldSide_Composite_0051.png SHA-256 93fa9af58a49adce9f3d1a1c3d316d6ce37bc7942df8636e7c1870942ca7552d
- space/FieldSide_White_0051.png SHA-256 64e0bec89c6b7e149ade27f81e8b6b5cc53a9ca37fa1f86205b065b865810745
- space/FieldThree_Composite_0051.png SHA-256 b40900072a30130389105955dc8a76537c683487d541401d47df346d848ebb76
- space/FieldThree_White_0051.png SHA-256 483882e138e70a5a79a0d220cb8bce50e5264db9fc0852ceb452a3fc8597570d
- space/FieldTop_Composite_0051.png SHA-256 583d486c4a837c02c6b2fbe04f758245398d07c15629bb12d3cda78e7d9458c4
- space/FieldTop_White_0051.png SHA-256 cae229ff5fd79c016472ecada6387826a3f515c6786e1f22e032734cf279af2b
- transition.tsv SHA-256 d9816bf64bf3242637c32855df4d89ba8ef5b5dc6e8eecabad8eae6dc4c4d1cc
- White.tsv SHA-256 7369ed4d8332dd4864d0a58c82bd5f0981f36ed8e1a0dd64f98e8cfc174afdf7
- 一致性.tsv SHA-256 1414ee5f568543b8f9168de0a1b74ad39b5181011e0f25f4a22adbc068edea4c
- 双版复验.tsv SHA-256 cb946b161302391789a5775cfb5c549e4e72e01e64b7fbe38a99ecd5834229f2
- 播放检查.tsv SHA-256 87778ec9c01ef807abfff2e77911d0b047219531d66d0a31b33c6f50c991959b
- 逐帧对照.tsv SHA-256 60bf12d969cacb0281d53849e710ef5b68eb2f9e1b212c70bd99ce52436ed626
- 重开实测.txt SHA-256 1e71101265067fd86c625bc662621d7c5ef19afddcba11216dc787dfb1dfb93e

### 私包实测表与逐张复审图

- proof/k2006/cameras.tsv SHA-256 914176e9c1823f3c73203326d1ac9ebafbd66ee648a77a9b4e60182d2372317a
- proof/k2006/contacts.tsv SHA-256 ec1bd751626756c179c37eb1443406c4d07b0657cc2fef2ebed75d8709525659
- proof/k2006/ground.tsv SHA-256 2506e00e2fc1f6f422678eb7ef9767d6e35686fb7644dd0e92f57c32513afb99
- proof/k2006/limbs.tsv SHA-256 3addee35d1f27e86dcb2196cb67ce9065e9511c56c79aba94ad7679ec0413c33
- proof/k2006/motion.tsv SHA-256 71f9986893238dfe83eaf6610165eade21322fab239d8dd991abf7ce5ae5d074
- proof/k2006/reopen/Hand_Composite_0051.png SHA-256 dc221ad14ac1faf40f7b6c37708cada5024e038f7d0f9b608d6ab9bf923fa99c
- proof/k2006/reopen/Hero_Composite_0051.png SHA-256 fe895d16ba3c0927a6012ed6204ad4d58fe11e1add9553f8aae9a2c97cb50943
- proof/k2006/reopen/Side_Composite_0051.png SHA-256 7cd3e8622b4d4007990970dbdd447c97ffe30877a76f333b3dc1535b554ee8ab
- proof/k2006/reopen/Top_Composite_0051.png SHA-256 9fe5ee967296620a119c6ff85d6d31f9578c79af33a302bd550ecf0b16e30426
- proof/k2006/reopen/Wide_Body_0051.png SHA-256 3dfdf9033308e62f915f45aa708f3ae8a4e25f73dd55d435e6554fe570bd9b18
- proof/k2006/reopen/Wide_Composite_0051.png SHA-256 3dfdf9033308e62f915f45aa708f3ae8a4e25f73dd55d435e6554fe570bd9b18
- proof/k2006/reopen/Wide_White_0051.png SHA-256 487ec0215a56628fd4c5aa5ee00917c2507d78cf700563889c647c60eb48fe92
- proof/k2006/reopen.txt SHA-256 1e71101265067fd86c625bc662621d7c5ef19afddcba11216dc787dfb1dfb93e
- proof/k2006/transition.tsv SHA-256 d9816bf64bf3242637c32855df4d89ba8ef5b5dc6e8eecabad8eae6dc4c4d1cc
- scrub/k2006/Contact_38.png SHA-256 059622b2a2d7e1ffd69e7e1c03064cdca734c4ca0c302ceab0d68502b800759f
- scrub/k2006/Contact_42.png SHA-256 38cea7038cf03eace27d91fabe3b6e8c8c1e6060d32369f046fd3de4c3f1bbae
- scrub/k2006/Contact_45.png SHA-256 bf2b122336e3b5294464961b7de521d8733a0945cc7ec67cfd0fbb8b4e47671e
- scrub/k2006/Contact_49.png SHA-256 beb721f20e62eba5a42487069a5c997d3c3f532f7b051256659ee10586306370
- scrub/k2006/Contact_51.png SHA-256 d200f24df936c96afd0952e25b8816c443f831746cb50352de6eb5543129df7c
- scrub/k2006/Contact_54.png SHA-256 e830adee517e8b2c2f6fd3e05a56bb1ceaf5799e9abf9c967b80370159de033c
- scrub/k2006/Contact_55.png SHA-256 56ce22439b62b765df3ae0ebad1a627256f5d1dc20a5adf8d635b206af5f4c33
- scrub/k2006/Contact_56.png SHA-256 48eff08b84b701ad35f2bc0c46c5cd82dcd5205d1e868feefc1b004b7b06ebd5
- scrub/k2006/Contact_57.png SHA-256 7df3b10f04d533357e5c7345299ddf8052cfa0ff029e96518fa7a56fd5e5833b
- scrub/k2006/Contact_58.png SHA-256 09d73e385106c928afbf64fba5f725afd139be27545bd8829006240936805a24
- scrub/k2006/Contact_60.png SHA-256 a8279d7e4f2f0a9dcce1d46024f65fad80407b2f612297bf4f033bbb54962d29
- scrub/k2006/Hand_38.png SHA-256 be49d1c1dc85aca01e5b34c90735aec5d6e56e8d6da8170b8b0cef881be0b65a
- scrub/k2006/Hand_42.png SHA-256 01cea46a46081bd69bb39da1eb70e6ef72a0c50a6311643a885b4edfae3c7ecb
- scrub/k2006/Hand_45.png SHA-256 29411499b899c2b9da2682cf832dd76e712a67e6c149156109cdce53dd00f6d2
- scrub/k2006/Hand_49.png SHA-256 2bb5d37b09c28e81d87ad68a04475334f239d84c5ce772df9b0e6c756aa1cb3e
- scrub/k2006/Hand_51.png SHA-256 1b470d3be5d957c07dc86e204b65aac6dedf1daad4e2c3c40f6d80d7cff06faf
- scrub/k2006/Hand_54.png SHA-256 0aec4fbbc0ab0476c6ab160d91325e7a0a67ee370ae25645f1ee2c7daf53ec49
- scrub/k2006/Hand_55.png SHA-256 e6e3da17ddc411fa23374f19bbbd8ab84f19c43bef9a7e6e46e7fce793ad2720
- scrub/k2006/Hand_56.png SHA-256 e836c6a99656c2694e5d6e237a470f7b5b5a227d8f2ce93270af12d5b2b320fc
- scrub/k2006/Hand_57.png SHA-256 948340d0954f947f58588c0536f13f4ec17f862da603ad00c7567389c106034c
- scrub/k2006/Hand_58.png SHA-256 bdd63e882343b5244a7e97f328be94e78f9b21ef022258b1471f36b832832364
- scrub/k2006/Hand_60.png SHA-256 d90d10687e3ea723f2bcdf0b4ee13ec8c8ba4400bf9229be0e96b38336859784
- scrub/k2006/Side_38.png SHA-256 6a3203ba22058fd0cff4b7e811277626d1bf90039f2972ff9de9d5d604d072bd
- scrub/k2006/Side_42.png SHA-256 7401dded8ff4c155f21854326fb3c26af4dbfea1dd06903c4a3955df7c1b08a0
- scrub/k2006/Side_45.png SHA-256 f88de12e03bee4d8de0dc1148fa85f855c6b0552b84db84bddf9e89730516474
- scrub/k2006/Side_49.png SHA-256 0472737145ec94fb3764e50bf3d31de9cc03320ed773daa7e54bf5eec22b0582
- scrub/k2006/Side_51.png SHA-256 1101e2dc0e375ada29eb4ebe5cbcb267495ddcaedc6ea0b79b125da33794b81a
- scrub/k2006/Side_54.png SHA-256 9f7975b6b89e828ff60841fe99bc3c2c522f884a297152dfa5ff7c42e36ec38a
- scrub/k2006/Side_55.png SHA-256 33c222eb687983814eafe7a564400617140fc11efaa523b5b48873aee88b47c4
- scrub/k2006/Side_56.png SHA-256 55cf45402d698629faa3afe579f3c142c94274924be4b8abb9f83a4465673217
- scrub/k2006/Side_57.png SHA-256 001dc58c9d95af01c8fbee3d6d6fab79c611b6878128d20a6b24c4b4128c46c8
- scrub/k2006/Side_58.png SHA-256 8c0f9a2a8ba2972a339a5e56797b2327c842b3a1b48bf9fbab38936f1bb2e37f
- scrub/k2006/Side_60.png SHA-256 dd9bfe9ea27d18df1a46e65d1baa6a3f6c70e39b5a1582e5d30cbb86ca7560e7
- scrub/k2006/ThreeQuarter_38.png SHA-256 0c5a351bb01308696292a15bd34f8173aceb5246f35e07d830b493ceadca07c4
- scrub/k2006/ThreeQuarter_42.png SHA-256 a7575fee77c14777a9a3b15d224a4147a828c0461e255171e08829f74f47ddf1
- scrub/k2006/ThreeQuarter_45.png SHA-256 c64ff544bec4252ecd1313c95b46f3ca2c176d262ddd83a5de42b38060c07b1d
- scrub/k2006/ThreeQuarter_49.png SHA-256 42e354e0b7df146232c7a81335615bbafccaef1c1f5b541d054f4a63de858f24
- scrub/k2006/ThreeQuarter_51.png SHA-256 37a73b9d111ab3fb7fcdd22af6d9ecf7b25839a304123dfacf142d535d72006c
- scrub/k2006/ThreeQuarter_54.png SHA-256 4caf533184cf5a19e965ac13678da471bdcc097f358a21ddeb9d39089ee97597
- scrub/k2006/ThreeQuarter_55.png SHA-256 6af91dc124baa95e294f0952f002a283070316fb457a20619a0ea10621517342
- scrub/k2006/ThreeQuarter_56.png SHA-256 0f226973f1c65c312e873f232368adb4968bca96dd80ba6a84c79b286bd94da6
- scrub/k2006/ThreeQuarter_57.png SHA-256 225eb480e5133713165f7a679834b8820757e3dbf226f2c05f65a7f0c7f7870d
- scrub/k2006/ThreeQuarter_58.png SHA-256 dba77dfdb42c64dee5fd2877f74f8a821546c95eb4788a4c42f8e45b12a55f0d
- scrub/k2006/ThreeQuarter_60.png SHA-256 73519872ec0518d2c575ed34539e0ad8cb7454599256a16091c7fa3e94cbc679
