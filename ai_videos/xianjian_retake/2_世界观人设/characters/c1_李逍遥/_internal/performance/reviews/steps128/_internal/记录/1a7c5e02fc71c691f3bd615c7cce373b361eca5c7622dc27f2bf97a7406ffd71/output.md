---
worker_id: steps128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k2017_lesson04_r2
status: complete
blockers:
  - "k2017 lesson04 在 F1169 追问时已完成朝向道士的转身，原片 F1187 才转向"
  - "k2018 lesson04 固定全景中转向与原片中婶婶所在侧相反"
confidence: high
---

# 逍遥在客栈 · lesson04 独立复验

签署人 steps128，时间 2026-12-29T19:46:34.979613+00:00。本次仅审两项 main 的 lesson04，均作出具体结论。另核三条既有文字更正。上轮 R/output.md 与委托处 output.md 均为 1af0de17c59dc4c0429795893405abe49bc99f3d9db230b931457b2bdcc9a951，未改签。以下 R 指角色目录 _internal/performance/reviews/steps128，W 指 _internal/performance，单项证据在 R/k编号_lesson04。

## 核查范围

沿用本人看过原始 320×200 全幅后独立冻结的盲审。先核对冻结原文和双份原流、输入及事件，再从存档和新游戏分别启动独立的 98 柔情版进程。两份冻结.md 照原字节保存，内文所说的当时未复玩仍是首轮冻结时的记录。新增进程另见本轮 replay.json、takes.tsv。实机 F 从采集起点算。同毫秒的多次刷新按编号区分。U 是排演序号，表内 20 ms 一个采样，逐行核过 F 时标。时标对上不能证明肢体对上。

两套 ZIP 依次解到 W/runtime/blind_steps128_r2_编号_lesson04。独占 Unity 6000.7.1f1 批处理，分别从工程 Scene 读取曲线，打开、检查、重绘、改动、复位。工程内 15 个机位的相机表、全程运动表和衔接表均与送审表逐字节相同。检查重新渲染的 Hand、Hero、Side、Top 及 Wide 的 Body、Composite、White，各七张 1920×1080 图片逐字节相同，像素差为零。另看关效果、核心、近背、正侧、俯视与场地多角度图。两条都只演李的反应，单人、空手，无施术、受击、武器、命中或独立特效变体。Core 层未造出攻击。工程分层开关通过。

两项共四条影片，ffprobe 逐帧核时，均为单视频轨、1920×1080、50 fps、PTS 从 0 按 20 ms 递增。ffmpeg -re 按原速时钟独立全程播放解码到内存，逐条核完，目检来自该流的全景拍点和连续帧慢读图。主机负载及启动耗时计入 decoder.json 的墙钟，不用墙钟推算片长。两项各自的 Composite.tsv 与 White.tsv 字节相同。白模解码抽取 RGB 通道最大差为 0。白模与彩色的方向问题也相同。

方向反证以送审固定 Wide 为准。镜头在世界 -Z 侧，水平偏航 0°，屏幕右为 +X。将右肩减左肩的连线投到 XZ 平面，按 atan2(−ΔZ, ΔX) 连续展开，对髋线也同样计算。胸前方向以归一化 (−ΔZ, ΔX) 估计，再核对脸、衣襟和手势画面。axis.tsv 的 X 是镜头横向，Z 为正时朝远离镜头的一侧。原作没有可读的准确骨骼角度，此处只判方向、对手所在侧及先后。机位可换，单个角度的数值没有独立的通过门槛。

## k2017 追问学剑 · lesson04

work_unit_id c1_k2017_lesson04_r2

结论 k2017 lesson04 动作=退回 美术=未审

原作还原退回。动作与效果作为 Unity 替身预演退回。main 工程可复用通过。电影美术未审，未送同版图。正式 Web 未审，用户确认未审，真人身份未审。

**原始证据**　sip128_a、b、c 的进程号依次为 19348、54912、70868。我另从 sip128_b 的 1.rpg 复玩，blind_steps128_2017_lesson04 进程 58424。四批 frames.dat 全流均为 0491b9fabed48966bbffd45b96dbd860a67fdcbc6c917340a911e6de73b4ff7e。存档均为 6354001244c52bdb5fa68dab1494169c91f444dc0a6f68880521e834fdf0909d，按键、事件各自相同。窗口 F1148–1399，252 次刷新与先前逐帧记录一致。

**阻塞项**　道士在画面左下。F1169（74.078 秒）“你要教我剑法”的反问已可读，白衣人的后脑、背面和衣摆仍朝镜头，F1186（75.526 秒）撤字后姿势未换。F1187（76.226 秒）才转向道士，F1189 再出头像。lesson04 把 U18 配给 F1169，写为“回头追问”。U1→18 肩线已由 −174.56° 转到 −117.99°，髋线由 −147.69° 到 −118.69°。胸前 X 从 −0.095 到 −0.883，U18 已见侧脸和胸口朝画左。U22、23 对应仍背身的 F1186，U24 已对 F1189，表里跳过实际换向 F1187。问话后才回身的因果被压没。实机说明把两拍合成了同一拍。

**其他拍点**　F1210、1224（77.102 秒）到 F1229 都是在催人快走。U33 的右掌由腰边推开，腕高约 1.200 m，U40 降到 0.979 m，U53 回到 0.819 m。左腕 U33 为 0.904 m，两手没有抓人。此前挽留的反意已纠正。F1240 仍面对道士，F1241 才转开，F1280 是道士约定明晚三更在十里坡山神庙相见。F1281 起人影淡去，F1341 已空，F1351、1369 仍背着，F1370（83.148 秒）再回头，F1381 已见问人去向。U53、63、70、86 等待时右转避开，U97 肩线回到 −120.99°，回看空位的节拍可辨。U70 近正面，胸前 Z 为 −0.995，髋向仍偏左。只读得出避开，游戏中的背向缺少躯干支持。

**工程与修订**　两版各 111 帧、2.22 秒。重开 U0–110，11 条曲线，缺失 0。双踝不移，脚底高为 0，根位移三轴范围 84.54、21.64、46.26 mm。肩线每帧最大变化 6.56°，右腕最大单帧位移 64.43 mm，出现在 U40。U70 试改响应 0.964 mm，复位差 0。衣摆余量最小 18.171 mm，臂限、腿长超出均为 0。Run、Sidestep、Guard、Clinch 各 90 帧衔接通过，侧移脚趾最小值 −7.45×10⁻⁹ m 属浮点余量。42° 转向测试目标漂移 5.96×10⁻⁸ m。建议保留请走、停拍和末次回看，在 U 表单独锚定 F1187 与 F1241。先用声音意图或眼神表现反问，下一拍再让肩、腰跟着转。补出转开时的背侧轮廓，避免用镜头正面面对观众代替背向。剧情原作和表演新增分别标注。

### 本项证据 SHA-256

各图逐个 SHA-256 亦见本节绑定的 evidence.tsv，含送审 79 项、本次重开原图、相关记录。审查目录内图组来自本次复玩、解码与开包。冻结.md 引用的旧原流表保留在同编号 counter03 目录。

| 文件 | SHA-256 |
|---|---|
| k2017_lesson04_Unity.zip | 0adb8d9e0512c20800fe0306e309e91c69c676858617ac7cfe4c0d4fbdc8cca4 |
| SHA256SUMS | d0c9474fce1f56232df958f61afcfca4c86a6ebf1f0d13dbfbcac8afb43c200f |
| 冻结.md | 8a7ae6130dce49c80c14bad2877b38c45fbe9c6ef4b7d3d9463e09b3d1d4bc53 |
| k2017_Wide_Composite.mp4 | b998912339602fc1174b0dde7feee97d10e411d120de44b38cd51b1b4bd865ae |
| k2017_Wide_White.mp4 | 4ada2e0c1ee1cdaad75dab8a6cf356ee593517d026e295b922282b48618a506e |
| Composite.tsv | 3e8d483ac8eb35d698da7ab398a8e29cb9593fa5b24facd93d698cd8b80cf56e |
| White.tsv | 3e8d483ac8eb35d698da7ab398a8e29cb9593fa5b24facd93d698cd8b80cf56e |
| 逐帧对照.tsv | 12fc3d1845bcf00ab41eaaa43a351916ba75ebc4f17a03384510619a81c11b95 |
| limbs.tsv | c1135850362301ae2f88f35bf1b5a46984a9eb0dd1bbb64ce0a9a49f27a1274e |
| ground.tsv | 06062748150ce03356f9c6a9088ef2632062cc5d5ef321f715962a451c1bff8a |
| motion.tsv | 00d57bcb57a9a8a9a8934ed8eab88daf8d12e22129f25fed45ccb844ab145f28 |
| cameras.tsv | f1c40bf8394ef9161400257e0676f33fe5afa9e0dd770bd214594e38816bc477 |
| contacts.tsv | b39e005c27754defbcfba6276ee4a99c4b31ad3385b5bdf9ca264a5e9bc424c5 |
| transition.tsv | 2feacf5c25043cf3bd1583d650eff8fe926d36651be236e635145653742ed086 |
| takes.tsv | 0a52214d272031732d24e7b2ccb137339eb027da16f8da23e1fa274e286846dd |
| replay.json | 3c9b4680f12a3044c3b2a71343dda6663f074d45e4cb1ef8f85df7a706473bed |
| replay.png | ce6903f0dbd8af5bb45a252fe9f4ec68a39ae69d60a37cc5c744d0c6c5f9114d |
| detail.png | 406b20532f4ad6be8e459533a7e92ad320c23927a668abfa28f70a5d8237b6e3 |
| inputs.json | 860637f11122e70220999d509d83c7d20ae63bee162808f34bc1b9f8d513b62d |
| receipt.txt | e62ea182d891c47a4ae8d5bd38813f307b5e860e6bec53bb4f230f53793488a2 |
| proof.tsv | b4db927eb1d8f50a9b3362b1ed68de05b03ce3a57f300741586eb11aa6b89b0c |
| pixel.tsv | b3b923787942204de0bfb6c7622b62bd1aba24baf1d389611565d5d4d35f2027 |
| angles.jpg | 5a76f2237de22e163b0ef4c156c85b7ce4e8c7c585c69c69a98b6ec6b5287d28 |
| reopen.jpg | 3c31a01c3b66227ebfe411c41b7f59c2ee0d8e5bb393add53bae824e4e711e0d |
| orientation.tsv | a820c30fbe853eccee333320e8ac2ffdb6a222536aaf6f7bd7b71bab6495fd74 |
| axis.tsv | dca241c05b727ff7b107b288b6080021407acab4eb2ef4fc8abd2d750be78ef6 |
| decoder.json | ac5e81e1c60472b377d6fbe54832e13877ace7e72a457adf2b2877968dbc9469 |
| Composite.png | c7b4815898bba8af3340e6323cf37f146dcb93e10aff648d90f357a0ee3fdba4 |
| White.png | 0c3a7c1f32ff5bd551b3c4048c408bc04778101b5e03dbc5cf000a6961836679 |
| slow.png | edd735ec04b398d889dc8b89d0842d92f2868479647e2075a2b08ae8bbd9a07e |
| evidence.tsv | 97cb1e9feaaa65200ed1af89115d6e28d679512ff7b256df4b93c4c6081b2ddf |

本项由 steps128 独立签署，限 c1_k2017_lesson04_r2 及所列版本。

## k2018 听婶婶说父母 · lesson04

work_unit_id c1_k2018_lesson04_r2

结论 k2018 lesson04 动作=退回 美术=未审

原作还原退回。动作与效果作为 Unity 替身预演退回。main 工程可复用通过。电影美术未审，未送同版图。正式 Web 未审，用户确认未审，真人身份未审。

**原始证据**　inn128_a、b、c 进程号依次为 57896、56668、41696。我独立从新游戏复玩，blind_steps128_2018_lesson04 进程 68184。四批 frames.dat 全流均为 180f2a56efeb80058e3989b8bdddfe04e7f666a0f0e6c51dbb1274017cd91824。没有起始存档，按键、事件各自相同。窗口 F580–730，151 次刷新与先前逐帧记录一致。

**阻塞项**　婶婶在白衣人右下。F580–584 胸口、脸朝画左，F585 撤字并转向画右下的婶婶。F584 与 F585 都是 24.888 秒，不能推算真实转身速度。F586（24.948 秒）李的头像才出现。新包已经补出明显换向，但固定全景是从右转左。U1、7、9、14 的肩线连续角是 171.76°、211.21°、223.60°、229.25°，跨 180° 是坐标折返。胸前 X 分量依次为 +0.143、−0.518、−0.690、−0.758。U1→9 髋线由 −158.95° 到 −134.50°，髋前 X 由 −0.359 到 −0.713。U9 对 F585、U11 对 F586，脸、胸口和双版全景均朝向画左，至 U102 仍朝左。U63 关效果、Side 及 Top 复绘进一步验证所取侧向。动作主轴确实转动，但在交付机位继续会把对手置于原作相反一侧。实机中间角度未知，不以中间帧旋转路径为扣分依据。

**其他拍点**　U14 对 F600 李提起江湖，U30 对 F624 仍是他的对白。U34 对 F628 撤头像，U36 对 F629 婶婶出现。U43 对 F639，右腕从 U30 的 0.864 m 到 U43 的 0.983 m，U63 为 0.870 m，U84 为 0.802 m。左腕 U43 为 0.846 m。抬手欲言再收回的新增反应可读，至 U84 对 F709 垂眼，没有提前抱臂、迈步和撞击。话轮修正有效。

**工程与修订**　两版各 103 帧、2.06 秒。重开 U0–102，10 条曲线，缺失 0。双踝不移，脚底高为 0，根位移三轴范围 74.31、22.89、72.27 mm。肩线每帧最大变化 10.54°，两肘最大单帧移动分别 57.15、59.40 mm，均到 U6。U63 试改响应 3.300 mm，复位差 0。衣摆余量最小 17.176 mm，臂限、腿长超出均为 0。Run、Sidestep、Guard、Clinch 各 83 帧衔接通过，侧移脚趾最小值 −7.45×10⁻⁹ m 属浮点余量。42° 转向测试目标漂移 0。建议用同轴固定全景让李起始偏左，转身后面向右下方婶婶。同步检查肩线、髋与目线，维持先转后答、收住手再低头的节拍，两版都从同一修订工程重出。

### 本项证据 SHA-256

各图逐个 SHA-256 亦见本节绑定的 evidence.tsv，含送审 79 项、本次重开原图、相关记录。审查目录内图组来自本次复玩、解码与开包。冻结.md 引用的旧原流表保留在同编号 counter03 目录。

| 文件 | SHA-256 |
|---|---|
| k2018_lesson04_Unity.zip | 6e6af1eba50a1d1aa1d04fc06eac4c4fcce6c559688f1ff996ad67ff148733bd |
| SHA256SUMS | dcb27e8be873a220a7c65ae2a7f53df34c246a8ed18805227f4784986040f3fb |
| 冻结.md | 286bab54b904bd6ad8f3b5ca16d4000177fad57f9d3641bc7e8fcd8af665905f |
| k2018_Wide_Composite.mp4 | 3bcbc2c8ec3db514a55c399acfb07a83788ababc34197c281c25045d7b1799bd |
| k2018_Wide_White.mp4 | d4d7e1aea66d01c5cb9703ce012cbb89dfd2f6dd4c444a01714782ed645f8fbc |
| Composite.tsv | 30ce7d40735814c076de04847d65d4b67130ad7b1b9dbb984c9fc939ebf6914c |
| White.tsv | 30ce7d40735814c076de04847d65d4b67130ad7b1b9dbb984c9fc939ebf6914c |
| 逐帧对照.tsv | 285ec9d4f8072db4bf07e40cae03f07fb9c8cf0f90fe24f95ef3244aea19303f |
| limbs.tsv | 182a65c52b0369bf8c5e5ff860703b523bfd33dfba9a009243fbd8e46e7ca281 |
| ground.tsv | ba08914969838280062d6d8ed370311f7c4c02b86c643037a1cb86e8972b08e1 |
| motion.tsv | eb01e72210145715bc7863d0fade1d003ac02b574ac65dcfa3befbd4691243b4 |
| cameras.tsv | 3e0aade3217858777459c0eb9f7214ec9f02ba67c77f394a394d598ffddca0eb |
| contacts.tsv | 7d00468481875b234bd663ddd050e2e5256d6741b759c76ecf151c2e03d01722 |
| transition.tsv | 09baf14299f35c2b25441bd527448cf7f0c9ef1971e96fb773954b1c99e238d0 |
| takes.tsv | e1f84e38f635b92ce600bc2bf143690fcd37ceb6a48897f4beab3c3468d713a0 |
| replay.json | ea75eae4a3d13cfb2f9554751c0cc0784eabf1bd13e27486e91f2d20815370ae |
| replay.png | 068fd5f80c88ed7cc819c0bdee41ab7354d96f0cede9820340c1a6e0fe0118bb |
| detail.png | 9cebf017bf9f2d413fabe9adc3880bc964fc892251af46af4978cf30bfda956a |
| inputs.json | 34308ef88f9db730eb1060ac5e0aa8a8804f3e95a4a6df777ef873f12c93bd02 |
| receipt.txt | 386b3c2c1c04c30e4a5b918fb3a6cf56a4900fe97b96ddc6c7f6aedcb676b2a8 |
| proof.tsv | d468c45517921d743b2e25a3b0086b2d5c5d460cf2f389e5fc40629dcabe8b4b |
| pixel.tsv | b2b6b0160b164e7e76fc651b5d58426f38bfae0abcdcfac47985ef7e43a86bb5 |
| angles.jpg | 08e74b12f13c56edfc88329844bd158d339631733438a764b2bdde34dda7f306 |
| reopen.jpg | 7c0b91f3bdf3f9e9a8525d45b4bb1ef8dfdf67d31ff0d84a2c8d555b441c9a1a |
| orientation.tsv | b244f85e1f5f5b53761cedc01ee342556bb36fab60e51606d95afbbdd524aee9 |
| axis.tsv | 76497542d25733e3efb749ab34607c6136ec07c00fc9f6bacffc062d26490551 |
| decoder.json | 27ff6212b0ed92378a97856fb851eaac21dd831ffdaaea49291b0bab03f0d581 |
| Composite.png | 8a59b318a9fc64a3cf9c7a458c13f222b1f7e3cee51ea5cc3e567e91dcfd211c |
| White.png | fe65aba72da4052d567c146200dcbe9be3346ff6f35f645eed306c3f5bdb5678 |
| slow.png | 85336d3a1291f082f28e50fa60db2a2ee4c6cef97c6796824cbbb8ab4b63924a |
| evidence.tsv | c3cd38b2fc90a353a47c0964a870c0cf1428d6c3ca7aef7839d1ee870cb2c481 |

本项由 steps128 独立签署，限 c1_k2018_lesson04_r2 及所列版本。

## 既有文本更正附注

以下只核实更正文案，沿用首审工程及结论。三项 ZIP、SHA256SUMS、冻结.md 均与本人首签中的摘要相符。

- k2012 counter02 的原作观察已分开 F607（33.742 秒）对白撤去、F608（33.802 秒）空白框和同毫秒 F609 五百文提示。相符。
- k2013 counter02 已明确下端脚落定后排演只转头肩。F779 为游戏向左换向，游戏后续再改向的位置变化未算进替身。相符。
- k2015 counter02 已区分 F1725（110.450 秒）等候应答和 F1728（111.030 秒）苗人开口。相符。

| 条目 | 文件 | SHA-256 |
|---|---|---|
| k2012 | k2012_counter02_Unity.zip | dbede41bc472fc1d1794004a81e11e5e36c9a9686467839ae0bc6384d0f68fe2 |
| k2012 | SHA256SUMS | f5c5390f2475b335138c219aa201abeecb824cd39f3fe4c600b0434b47a0dc95 |
| k2012 | 冻结.md | 7db8a1397145cf18c68794a4e20010ed758c2b1b102266c7b418aa5d2c18d06b |
| k2012 | 原作观察.md | 916dd10f3768123ee0761c41de3792142322f87bca57512345f0fcbe77a858b8 |
| k2012 | k2012_送客后偷喜.md | 3599febd760f7944ae33e375e21ac1a86d96b760652abfd183e88bb81fef3858 |
| k2013 | k2013_counter02_Unity.zip | 2672a6c83becab9e09e45e35afe128f771d55e1581275fada8f4edde0efe7aa1 |
| k2013 | SHA256SUMS | d5b78f52a14412054c1ca0c5f104a4203cf509db62072fbacd52997b4accd77d |
| k2013 | 冻结.md | ccd5b61a047e45145370c87f896b627f568fa0f896585f87af14b0cc369a9603 |
| k2013 | 原作观察.md | 7b1d1e803e2181187cdc7c433e20fca50560dba4c113c0aa40fd69996a9491bd |
| k2013 | k2013_下楼收步.md | 9b13b1cb8975b9768ee72b4c748265bac59d8953fba89148452fab23d68e097f |
| k2015 | k2015_counter02_Unity.zip | 275835db1f73e705c92c1b238123fd977461346a8adfbf832b857a65ed097876 |
| k2015 | SHA256SUMS | 9695e9c95badff14694d760e67c9b91bac713ea76ab81a5781cdee535dcfa775 |
| k2015 | 冻结.md | 6dad94381ac0aa219cf4e533c60ee4ca27161f320e088a4861c302c8a4ca91c2 |
| k2015 | 原作观察.md | 2509e905ac948d48760a421cf219a1272405619ee825e60d3d2375d06127649d |
| k2015 | k2015_俯身落盘.md | a568951ef82c2ab9f2ce647bec42b2aa6569124944be6eb0090d96afd39b70d3 |

steps128 · 此份签署与委托处 lesson04.md 同字节。没有电影图片入选结论。
