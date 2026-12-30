---
worker_id: floor128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k2006_support07_r3
status: complete
blockers: []
confidence: high
---

# 李逍遥 · 退走未成 · support07 补验

结论 k2006 support07 动作=通过 美术=未审

**可用作全身替身预演。** 上轮失败低姿中左臂穿过左腿和衣片的问题已解除。保留一项换步擦滑注记。电影美术按本次委托未审，未选定 G 版图片。正式 Web、用户确认均未审。本次只签 k2006 support07 的 main 分支，不改动其他项目或前轮结论。

## 实机与拍点

核验原审两份报告副本及原片 flee128_a、flee128_b、flee128_c 的完整原始帧、输入、事件和存档。均与本人既有记录相符。k2006_support07/冻结.md 保存与两次前审相同的冻结字节。本次沿用既有盲审及实机比照，无新增游戏复玩。F 为游戏刷新，U 为 Unity 帧。

**原作还原和特效通过。** 本人在 5630 ms 的指令后仍面朝敌方，F123–125 向画面右下退，F126–127 俯低失衡，F128 归位，未出现新命中、转场或成功离场。实际 Wide 固定相机中，U23 骨盆投影 (999.78,557.97) 到 U49 的 (1210.85,812.69)，向右约 211.07 像素、向下约 254.72 像素，包含后退与俯身的高度变化。U45、51 在逐帧对照中分别对应 F126 的 5790 ms 和 F127 的 5950 ms。U58 起身，U66 接近站稳，U81 相对 U0 回位。两版都能看清面朝左前、后撤、手下探、后腿拖开和迅速起身。未将同伴先受袭与稍后的出手记作李本人的额外效果。

## 支撑、衣物及反证

1. **左臂与膝盖。** 彩版和灰白版 U38–55 共 18 个连续时点逐帧比照。另在本轮私包补开 Body，U38、40、42、45、48、51、54、55、56 分别查看 Contact、Side、Hand、ThreeQuarter，共 36 张 1280 宽图。U38 大腿和衣摆边缘短暂交叠，邻近几帧衣料有局部硬折。U40 正面看左手投影接近膝盖，侧面能分开。U45–51 近地时，短袖、白袖、护腕到手指轮廓完整。U54–55 抬手离地，未再从衣面断开。上述衣角细节不影响全身动作辨读。
2. **独立复算。** 从私包读取 k2006.anim，用实际曲线、身体朝向、肩髋位置、膝盖外展及肘弯方向，结合重开表的骨盆和踝腕重建左肩、左髋、左肘和左膝。按有限线段求上臂、前臂对大腿、小腿的最短轴距，与 limbs.tsv 的直接计算交叉核对。全段重建位置最大差约 0.0197 mm，轴距最大差约 0.009 mm。U38–55 重算最小轴距 217.538 mm，关节表直接计算 217.529 mm，均在 U55。U51、54 重算分别为 226.471、218.110 mm，前轮同拍仅 12.847、8.663 mm。左肘到左膝最小 228.341 mm，左腕到左膝最小 259.556 mm。轴距不代表网格净空，已结合多机位确认撑地时无肢体挤撞。
3. **左掌和支撑。** U45–51 左手分组最低顶点均离地 0.678 mm，左腕中心在这段最多移动约 31.2 mm，符合手近地短撑的动作。该值不表示整掌承受真实地面反力。U45–50 两脚都触地且踝位各自不变。U51 右足继续贴地，左足最低点已抬起 14.687 mm，左手仍在近地位。U38–55 衣摆最低为 129.938 mm，未代替手脚承重。全 82 帧至少一只脚的分组最低点是 0。前轮 U30、55、56 的双脚同时离地现象已消失。
4. **换步留注。** 双版放大 U51–62 后可见，U54 到 U57 右脚贴地回收，右踝平移 151.57 mm，Wide 约 62.4 像素，历时 60 ms。U55 和 U56 左脚还高 69.63 和 24.37 mm，固定右脚的条件未成立。U57 左脚落地，U58 右脚抬起。rightStep 始于 U54，rightLift 自 U57 后才开始。擦滑出现在关键低势后的快速换步，未破坏全景对失败与起身的辨认，保留为非阻塞项。脚部特写及精确锁足未通过本轮专门验证。需要脚部近景时，可将右踝水平回收推迟到左脚落稳后再与抬脚同步，复看 U54–59。足部裁图的橙线标示 U54 右踝位置，青线为当前帧。

## 隔离开包和两版实播

**工程复用通过。** 仅开本轮新解压副本。Unity 6000.7.1f1，NVIDIA RTX 5000 Ada Generation Laptop GPU。check 与补开 test 顺序运行，退出码均为 0。场景 Assets/C1/LibraryC1/k2006/k2006.unity，12 条可用曲线，缺失 0。U0–81 全段手臂限位、腿部伸长为 0，关核心效果成功。U51 步长加 0.015 m，实测位移 0.0144093 m，复位误差 0。42° 转向时目标漂移 0，接触位移 0.039404 m，姿态响应 0.07417262 m。重开结果记录 184 次衔接采样。
- 六张表逐字节相同。motion.tsv、contacts.tsv、ground.tsv、limbs.tsv 各 82 行。左右踝、肘和腕跨表相符。cameras.tsv 共 15 个机位，Wide 无偏航和滚转，垂直视野 23.82243°。transition.tsv 单列 Run、Sidestep、Guard、Clinch 四组，每组 65 帧，手臂限位和腿部伸长均为 0，足底最低高度仅有约 10⁻⁸ m 的浮点尾差。
- U51 重开 Hand、Hero、Side、Top、Wide Body、Wide Composite、Wide White 七图与发布图逐字节相同。另检查包内多角度和空间图。对照发布表和本次实测表分别算出的 joint_check.tsv 与 published_check.tsv 也逐字节一致。
- 两条 MP4 分别独立运行 ffmpeg -re 完整播放。原文件均为 1920×1080、50 fps、H.264、无音轨，82 帧 1.64 s，从 0 到 1620 ms 每 20 ms 一帧，逐帧运动表相同。960×540 解码检查中灰白版最大 RGB 通道差为 0。另将双版预解码后按 1 倍和 0.25 倍时钟完整调度。机器负载影响实耗，未使用用户桌面或声称物理显示无抖动。
- k2006_Wide_Composite.mp4，进程 27464，返回码 0，实耗 4.3559 s，SHA-256 342b5f05f46f8e32db918971cef63f98d7e25f79dbb0ae7a33be316a108c7f72
- k2006_Wide_White.mp4，进程 27920，返回码 0，实耗 6.8680 s，SHA-256 6694dac4c7758d3e3cc70f8b7c3c2cc18eaf01b072d5a2469d9b7aa7edfe61f6
- 1 倍，82 帧，目标 1.64 s，实测 1.759500 s，最大调度偏差 98.97 ms。
- 0.25 倍，82 帧，目标 6.56 s，实测 6.560414 s，最大调度偏差 150.84 ms。

## 凭据与 SHA-256

C 为 ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥，W 为 C/_internal/performance。审查目录为 W/reviews/floor128/k2006_support07，包目录为 C/actions/k2006_退走未成/Unity/support07，固定清单 79 项已逐项核验。私有工程在 W/runtime/blind_floor128_2006_support07/C1Motion，重开和补帧图在该工程同级 _internal/performance/renders 下的 proof/k2006 和 scrub/k2006。仅绑定以下版本。
- k2006_support07_Unity.zip SHA-256 a209a3ea815567451297edbb002b1ef3140bb526ab9aa40cdbb4f7c075cc15fa
- SHA256SUMS SHA-256 6f0149b366eeb69eee44cdc2a4da5c3786ab959838626cf54095e0d3829438df
- k2006_support07/冻结.md SHA-256 1c746a308e1e48f366c4193c2d351790132f944e2d04b28ebcdc4d79950abde8
- 前审 output.md SHA-256 620de903fb315d38cdac6949c4e48704ac5da31791f465c075c6a3f828e03adc
- 前审 support05.md SHA-256 ccb21c69801c6b8cd11506f48290c3773e316252eaa164c142264d7e212cee58
- W/takes/flee128_a/frames.dat，原采集 PID 61380 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_b/frames.dat，原采集 PID 58612 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_c/frames.dat，原采集 PID 38320 SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- 上述三次采集共用摘要 1.rpg SHA-256 084cbb6c664b32da1217e3a9e54f1fc716fca4f16b2067e816c278a6e9b8a5a4
- 上述三次采集共用摘要 inputs.txt SHA-256 fec8f85862b669bcdcdfbaa93276d780434e1ff213d9bad6d5e5359a8905d9ea
- 上述三次采集共用摘要 events.tsv SHA-256 d484492e937ac138eba70a957b44b3637fb2a00a061e8c3bc6bad28ca346be0c
- 实机工作片 ref/flee128_c.mp4 SHA-256 10eb3816a7e69d80046b98e02851fef771754d167887384d92af13d93408cf30
- ref/原作观察.md SHA-256 10139c15b76eae7a6c2f1783f3e5c1fd13dc4bc8c19d48bba9d1d08f8bccf782
- ref/修订后复玩.md SHA-256 9cba1ee382445d35ea674d5861155a726304afa9ade69d795eafe4a8ab5bd51f
- blind_floor128_2006_support07.log SHA-256 3b72b6a82dbd490effa3ba8e1210d35b886f66b419a1d5a6157232aefb78bf28
- blind_floor128_2006_support07_scrub.log SHA-256 2ccc5a28c69d2a59fbb2641a5094089a166528b6548daaac6d48aa8a49c329c4
- 重开结果 reopen.txt SHA-256 be501d9bf9e6a245d4155c50000e411dbd2175032a80eab10a8d7528c8f1ea7e
- 实测与发布 motion.tsv SHA-256 318906b9410a53a50809f38cae48ed016b6e6cdaa93b4e435f9803b2422a8082
- 实测与发布 ground.tsv SHA-256 142ce3be69c450796d2528bf568130dd56150f8fca2601d46d38165ab8088831
- 实测与发布 contacts.tsv SHA-256 707e0c89c7552a98f0da4a6fbd9dd784c5a1697610d820ef0345f7035b33e6d1
- 实测与发布 cameras.tsv SHA-256 914176e9c1823f3c73203326d1ac9ebafbd66ee648a77a9b4e60182d2372317a
- 实测与发布 transition.tsv SHA-256 d9816bf64bf3242637c32855df4d89ba8ef5b5dc6e8eecabad8eae6dc4c4d1cc
- 实测与发布 limbs.tsv SHA-256 a94b1e3515447fdfec1e3ec3c501ab6398d8321048ad0d21d292f0485cb59569
- Composite.tsv SHA-256 f32337337907e898edefb312bee13059474aa17db7cf7e48f0b39545101031f7
- White.tsv SHA-256 f32337337907e898edefb312bee13059474aa17db7cf7e48f0b39545101031f7
- 逐帧对照.tsv SHA-256 60bf12d969cacb0281d53849e710ef5b68eb2f9e1b212c70bd99ce52436ed626
- 重开和发布 Hand_Composite_0051.png SHA-256 ed7775e41f268053b8621d11b877ecbe22b02c764c1629510ef85fecbaae537e
- 重开和发布 Hero_Composite_0051.png SHA-256 46ca940aa8a88f158ea3974ff6a17ec67babff75a8c63adbc68dd90e0fb674b2
- 重开和发布 Side_Composite_0051.png SHA-256 97ec118aee1e787c4b2c25a8e735598557a3fd0d679c86c5abf9f492e1f85f0f
- 重开和发布 Top_Composite_0051.png SHA-256 33dd9bc76ea255284729249c37607781f55e737294f874976215009cb3a8deee
- 重开和发布 Wide_Body_0051.png SHA-256 82a4174cec2f09627e2222bf82d9eadbecfe61c947e5ab7ac6d4d2cef5a4027f
- 重开和发布 Wide_Composite_0051.png SHA-256 82a4174cec2f09627e2222bf82d9eadbecfe61c947e5ab7ac6d4d2cef5a4027f
- 重开和发布 Wide_White_0051.png SHA-256 b625aa2d13984ba7b181338d9a639f71fc8dd0c6f49e0768a1f28d100920abc3
- angles/Back_Composite_0051.png SHA-256 3016bc91e33b4563a0b0c64a7f6065eb8dc51f34e30e2aed9fab344b2b50eb97
- angles/Contact_Composite_0051.png SHA-256 62fa3e69d5125dc576c7b45d8e9485c527a21faedd870e9f38051a4b7e5db03f
- angles/Face_Composite_0051.png SHA-256 596018fdac3d9051bf62e82454ae62d4b228949a15ef4b8acc33167e0c31b80d
- angles/Hero_Body_0051.png SHA-256 46ca940aa8a88f158ea3974ff6a17ec67babff75a8c63adbc68dd90e0fb674b2
- angles/Hero_Core_0051.png SHA-256 46ca940aa8a88f158ea3974ff6a17ec67babff75a8c63adbc68dd90e0fb674b2
- angles/High_Composite_0051.png SHA-256 86535024da8996229653f765393084c0692b99fd95260257051ac0de87311fe6
- angles/ThreeQuarter_Composite_0051.png SHA-256 2619848469ccf1d7a881fa18b83c18e4733c515ab1919e0fcfd323f2db3681ff
- sequence/Wide_Composite_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Composite_0013.png SHA-256 92977f170d213560370d5c6261c3c5741dda7044363ae8f254e5ddef58251f34
- sequence/Wide_Composite_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Composite_0032.png SHA-256 8f1345f0ef190c852d110cfe05e0172e7bc73a40ed77744456686ac9a89852f9
- sequence/Wide_Composite_0039.png SHA-256 ddcef27bb0ae21f0382e43a4626b4d17d466c50e69d7b7d7f17af5f638d30abe
- sequence/Wide_Composite_0045.png SHA-256 a6a5ea4c3f7673907f7e856f7f6c606ec6a5b71a05d92edb037c2f53483fbce8
- sequence/Wide_Composite_0058.png SHA-256 4dc6c4e48784939293255bc0a1fe511df794cca58c7562137809d83b804a8201
- sequence/Wide_Composite_0066.png SHA-256 97c09368ee3bb3170174b6ffaaf394cf7ad4da2786fc8c0b00c58c06e2e3dcc5
- sequence/Wide_Composite_0074.png SHA-256 933994658e0d4669251756634b4770971c1dd421fa4a5463750d7f92e82e532a
- sequence/Wide_White_0002.png SHA-256 8a69e3d83c278f5220891012bdd968bea9d9d7ab4c26e3396cf9956bc4c42980
- sequence/Wide_White_0013.png SHA-256 e4e626f8165a55bd588f29c10027af7ffbf83005b2f1d5221938e087a2e63539
- sequence/Wide_White_0023.png SHA-256 8e4f42ea71a8917c4ba89ecfe817d1f22a7b34d9a1d76249dde1ee13077a7882
- sequence/Wide_White_0032.png SHA-256 8e0eddebd8f717df8204f76ccadb3f8496875c249740e1c2255121d73f9bfd6c
- sequence/Wide_White_0039.png SHA-256 b3050fd16f7dd702ea779e4082dee422f39bb2f7ad10bd4d8232e029d9b854ca
- sequence/Wide_White_0045.png SHA-256 24226ea865d615720b58a772b06e4a3e8a05fecfb93843fd5bf5091af1ba1491
- sequence/Wide_White_0058.png SHA-256 4660d66301b27651e4c903935b9349e46aaac01eaa07bbd87fad658290eb6931
- sequence/Wide_White_0066.png SHA-256 544a7669ea3663a1b75d6e7daea72c92f01f0caf58bd19f6837b13cf0347e71a
- sequence/Wide_White_0074.png SHA-256 8893a8fb52b416ca6db428bbc22e1a066e1245b5ddd708cb0ae17de975d6a253
- space/FieldBack_Composite_0051.png SHA-256 bf10b18df888cf556496175be127c94ebd38e5b9fad46532cada6a3c7ff4f027
- space/FieldBack_White_0051.png SHA-256 e9a1a3ebeb628191041196a5118b8674839d3d110a71a356104f1c2bd71bd095
- space/FieldFront_Composite_0051.png SHA-256 49726ecd91c4aafa61a0d5c119a26dda077b9f458d746583d2a7993748a1122a
- space/FieldFront_White_0051.png SHA-256 0b36db58b9aa9473286f14fe576445d7016aef2a7eeabd9a6d4ad4e660b816e9
- space/FieldSide_Composite_0051.png SHA-256 f6dfc7086de3f7a9a0faa5fa79152cfb01a4cc7f9c3a60c3e0840529007cb872
- space/FieldSide_White_0051.png SHA-256 ed1aaf658610ca17d25d62590570d190d985119b12e82e5253c29a7128a4b42a
- space/FieldThree_Composite_0051.png SHA-256 1947758814d55954686be8ed1b32a69533779b6f0110d10479a968f0ec787bbb
- space/FieldThree_White_0051.png SHA-256 9a435e2aa65f34c7fcdb23e489a9e626fdb5feee5517713f22568f3a383b4434
- space/FieldTop_Composite_0051.png SHA-256 bfdd67fdc34e77b8a9b85add1e01bf1561eb84a1e8bc1d6b4626cc6d2847b427
- space/FieldTop_White_0051.png SHA-256 358a7d18788ffdaad5d2a97411ef44efe57df1d9385164db67b3ebfddcc028a2
- 补开 Contact_38.png SHA-256 ba921c19b281244556f0ec2cf6ef84aa993348f121d4781fba891eae486891a7
- 补开 Contact_40.png SHA-256 b6ecefe7ab36c622a1ae476c09cf4c700290ac9cb83f12c54087a0a744d78a82
- 补开 Contact_42.png SHA-256 bb426b4b3b01b0e1d7ed31f4ff7f8abbe30a31ee1daec431df02b19153cb846f
- 补开 Contact_45.png SHA-256 bf2b122336e3b5294464961b7de521d8733a0945cc7ec67cfd0fbb8b4e47671e
- 补开 Contact_48.png SHA-256 c053289fb3232c9bc7e4dd1946e441bb9129bbafea6bb13f75f0a7ea7b3a59e3
- 补开 Contact_51.png SHA-256 6e3de4f1f2f361dd365f3b3ff03d7ec19c07744fce12491984567db25c03fcad
- 补开 Contact_54.png SHA-256 12be71ba31b1dced0c20bc677b842ed3f5e61b6b42c63b8389aa19c21a0a491a
- 补开 Contact_55.png SHA-256 d655599c2d476f60328b4c12b1d04a91abcee344de2ebe06506850d402b42c29
- 补开 Contact_56.png SHA-256 b3706e160f9ca949f372f68facbcda87c12abc70c541d5541afcd52319bc8067
- 补开 Hand_38.png SHA-256 ac3090a59515e0192aabd83d58001820f8ea578bea32ec5c85b4ef6382176836
- 补开 Hand_40.png SHA-256 fba961d32057ccf59a5fd775ffd37126e6655700e3abe550c55c3a7a7dc3c7f7
- 补开 Hand_42.png SHA-256 76af8a65e99cf10e17015457d3e02ba679cca45f121edb6c52637e134d9f1e27
- 补开 Hand_45.png SHA-256 29411499b899c2b9da2682cf832dd76e712a67e6c149156109cdce53dd00f6d2
- 补开 Hand_48.png SHA-256 8169fec5a304fd23062cd2b87da60e5999ce58c012e7f4ff102ac1d6d617932f
- 补开 Hand_51.png SHA-256 67cdb93a4dd9b80f25bd16e8b746707fb0a01cc5f27c31f94bafdd4eb59eb786
- 补开 Hand_54.png SHA-256 b4a9166116e4f920b5ed9eb87055a125ef64470cbd811991c5858a3a441691d8
- 补开 Hand_55.png SHA-256 0e4cf9ca345e89f8be937c628d2711eeec262aff69d6ae46b6bb1f51ef5d2d45
- 补开 Hand_56.png SHA-256 2bab61417bd52e439224f2b8e7024e7b302d63b26edec9eb417fae4b3537ff7b
- 补开 Side_38.png SHA-256 a98e43c34ea609e19acdac5f53ded93c6ae451ff2ddc8cbf509b42d8565ea255
- 补开 Side_40.png SHA-256 c615840309aee4eb27b02cc77f82b5bf058c3578a5d5c19d215995660653466c
- 补开 Side_42.png SHA-256 14ddd15415deb1c9996a4e17dd111310a4486fe67e3ca581efb9eaa2b2d3ea7e
- 补开 Side_45.png SHA-256 f88de12e03bee4d8de0dc1148fa85f855c6b0552b84db84bddf9e89730516474
- 补开 Side_48.png SHA-256 8b8ae16aa901569560bfe171bd368916bbbde2bb5168f7ce2a25dedab5fa2f7c
- 补开 Side_51.png SHA-256 ad5eabd70a3ed652595dabc6ca7c7b9557663698c6d12c0b08e2716445ce81c3
- 补开 Side_54.png SHA-256 27e5ea5e0acff1a3dca82120c115dd7da67b229ffd26e7bd15c18f09b172a846
- 补开 Side_55.png SHA-256 48e495c87f7232bdfcd7dce2261ad136ef6d197c1a6e50979279d10ad8bdac46
- 补开 Side_56.png SHA-256 970f992da6ba3fc8c53888a6aa2a4e75199c6604fa6ec3f7cf025529ed6d6ac6
- 补开 ThreeQuarter_38.png SHA-256 72c3c39a11b024983cc5cbc4c757be2d1884fef24093f157dc0506390e39d89d
- 补开 ThreeQuarter_40.png SHA-256 d0b0d83b70515f15b61864926dbccefbab33582308dce7e7fa32e0ce454fae18
- 补开 ThreeQuarter_42.png SHA-256 58355c4cb03c0b430b416a3bcea511c04919d4cdc4a02688e8fb191de4636f7e
- 补开 ThreeQuarter_45.png SHA-256 c64ff544bec4252ecd1313c95b46f3ca2c176d262ddd83a5de42b38060c07b1d
- 补开 ThreeQuarter_48.png SHA-256 8220496201726968c603727f6b58837e0c4a186825663a8e78b98eb2b6676ac0
- 补开 ThreeQuarter_51.png SHA-256 eafc097b9be8afbe116626226cd468438e7d7117296c329791d3e60f848aa10f
- 补开 ThreeQuarter_54.png SHA-256 6c91012fb6db2ff9ba13a3241dfd4c5d1fac593b4e151a0afd69d916aa8ec160
- 补开 ThreeQuarter_55.png SHA-256 2db9dc745860736d747c7988ad6795a7ae01cd6d812031f10034739249b8f865
- 补开 ThreeQuarter_56.png SHA-256 f30a9209d747ee5bfd34d8a25abfe9f010d05bcc81d3252e759b927ef95e4fe1
- 本次取证 angles.jpg SHA-256 ac0836ae64a534d2eef941da5b76b2d64993853ac527769575318a20a7dfc544
- 本次取证 baseline.json SHA-256 70d48efb635a672f1e26a40e43946e6bded94d197ff0beba4319162626324e4c
- 本次取证 check_run.json SHA-256 3b59aee2ff09a7398f69229a8f3da739b8156f8e34da90972c9f24c4ce2cc511
- 本次取证 clock.jpg SHA-256 235da4afd7bf0ed16508cd62398dfb698afe1e0d9d32142dc30374423b0421a8
- 本次取证 color.jpg SHA-256 3230caeabf636891c1b406fe8bbf1d4a455debcc7bb953311cf0246f8f40cb99
- 本次取证 feet.tsv SHA-256 a9217019358b2f9c8f46d1a99f26011661533f8c953e5920f91e27f91890db5b
- 本次取证 foot_Composite.jpg SHA-256 e638c9704a10566579af344c56a4b24beefc773d7724fd7da4663301cf991221
- 本次取证 foot_White.jpg SHA-256 fb62c7bcfc8738d7c4783ccfd0444686dfd6f35598ff7cfc7510558e953d3738
- 本次取证 joint_check.tsv SHA-256 8b03cb1d44041324e57c3c46606e9d01dc313614f068c0c4e91489ac7b724e20
- 本次取证 measured.tsv SHA-256 f2c4b024d163c8ea03040bc5fba10c5dc94f026f367169ff6041f2dd4e3642b1
- 本次取证 playback.json SHA-256 db951ba0f6ff4090ac63630d357bf615cb798ad57b7c65c3123317df7617b55d
- 本次取证 proof.jpg SHA-256 85b170685ddaa983a2d150bb1f2a36e2618045f95c951caeef53c38ff91c9daa
- 本次取证 published_check.tsv SHA-256 8b03cb1d44041324e57c3c46606e9d01dc313614f068c0c4e91489ac7b724e20
- 本次取证 scrub1.jpg SHA-256 47324de062c25b56bc98ca1a7d39f27f6d41927e78b09a5de86800c42d51cc7f
- 本次取证 scrub2.jpg SHA-256 876888917f05c2ee86957dd918071118beb86217f07fc4822e9f53f94c519bb0
- 本次取证 scrub3.jpg SHA-256 8f5969e00ee797be3132086b84dd700bf0cc9376ccb2edc72ce3e78a30024998
- 本次取证 scrub_run.json SHA-256 3d55378880b86a21207dd8a8d889f2ae39c3f61080fe30cb216ce1357a53a31c
- 本次取证 space.jpg SHA-256 d6169a2b71401ac99e606ad38f94de8f695a781dbbe551ba78be9c37d483fe6e
- 本次取证 verified-unity.json SHA-256 1edb27c0a3c5d48ddfa026ce42ce3dd2295131d5742e347ab78e51eeba571948
- 本次取证 white.jpg SHA-256 6c101b34c5848f48088649c6595edb78c097a32fc8b58d3c6e85297d8b5eda43
- 本次取证 复核双足.py SHA-256 130492ce744d3b8ef7f1f72304daba2cfa20a1ca5a40bb7a3f6023f50156d723
- 本次取证 复算左膝与左臂.py SHA-256 269ba93566dea851779d26f10d2f4ca64db5d3a84e9b379548665dc70ea02138
- support07_实播.py SHA-256 4d24291b87bb5904824fea2c5cc96b5314f22c82338df710953e09d6716aba70
- support07_重开检验.py SHA-256 180fca36abd761e36693ea7be6247159e737082c5b2c405cc88135185b39d3f8

独立审查人 floor128，签署于 2026-12-29T17:59:24.701713+00:00。
