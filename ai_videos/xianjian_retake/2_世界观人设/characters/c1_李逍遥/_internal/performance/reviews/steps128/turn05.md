---
worker_id: steps128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k2017_turn05_r3
status: complete
blockers: []
confidence: high
---

# 李逍遥 · turn05 独立复验

steps128 于 2026-12-29T20:58:18.275655+00:00 签署。两项动作与工程通过。电影图未送，电影美术未审。只签本次指定的 main，原轮次未改签。R 指李逍遥目录下 _internal/performance/reviews/steps128，W 指 _internal/performance。每项有独立证据目录 R/k编号_turn05。

## 原件、方法和边界

- 本人初审在接触作者资料前完成盲审冻结。此次先核实两轮正副本，output.md 为 1af0de17c59dc4c0429795893405abe49bc99f3d9db230b931457b2bdcc9a951，lesson04.md 为 1a7c5e02fc71c691f3bd615c7cce373b361eca5c7622dc27f2bf97a7406ffd71。逐项核过首轮和上轮冻结、原流、按键、事件、原时间表及存档。原冻结按字节复制，里面的相对 TSV 引用仍以旧目录 k编号_counter03 为基准。
- sip128_d、inn128_d 是本次指定复玩。本人逐一解码两份新采集的 frames.dat，在指定区间对照本人的冻结帧号、毫秒和整幅 320×200 BGR 像素摘要。复玩进程来自采集记录，未重复声称是本人此次启动。takes.tsv 区分 _a、_b、_c、本人上轮独立实机复玩及 _d。F 从录制起点计，同毫秒刷新保留顺序。
- 两个 Unity 6000.7.1f1 工程分别从送审 ZIP 解到 W/runtime/blind_steps128_r3_编号_turn05，依次从 Scene 开始实算、改动、复位并关闭。两项均检查 15 个机位的相机表，查看各自 Hand、Hero、Side、Top 和 Wide 的 Body、Composite、White 重开图，另核对近背、正侧、俯视、空间图和关效果图。运动、肢体、地面、接触、机位、衔接六表全部通过本次重算后的字节对照。两项均只有李的独立反应，无武器、施术、命中、合击或受方分支。关核心与无额外特效均符合场面。
- 四个 MP4 由 ffprobe 逐帧检查，各一条视频轨，1920×1080，50 fps，无音轨，PTS 从零每次前进 20 ms。各自经 ffmpeg -re 全程按原速时钟解码到内存，有主机和进程启动耗时。目检全景拍点、连续帧慢读、关键动作放大图。双版采样表每项逐字节一致，帧号连续、固定单一机位，灰白版缩采 RGB 通道最大差为 0。逐帧对照.tsv 的每行实机时标都与本次 _d 实测相符。U 是演员排练时钟，过渡帧为排演补足。
- 为排除左右反转和只转头的情况，独立用左右肩、髋坐标计算水平角 atan2(−ΔZ, ΔX)，连续展开，归一化向量 (−ΔZ, ΔX) 表示胸前或髋前方向。Wide 机位在 −Z，水平偏航 0°，+X 指画右，+Z 指离开镜头。另看衣襟、后脑、手、脚及全身轮廓。双肘、右腕、双踝在 limbs.tsv 与 motion.tsv 中每帧相同。两包的左右上臂、前臂、大腿、小腿分别约 318、283、431、430 mm，逐帧偏差约 0.01 mm。所有角度与肢体尺寸都是排演测量，未给游戏像素加上虚构的关节精度。

## k2017 追问学剑 · turn05

work_unit_id c1_k2017_turn05_r3

结论 k2017 turn05 动作=通过 美术=未审

原作还原通过。替身动作与效果通过。main 工程可复用通过。未送同版电影图，美术未审。正式 Web、用户确认和真人身份均未审。

**实机**　sip128_a、b、c 进程 19348、54912、70868，另有本人上轮复玩 58424。本轮核对 sip128_d 进程 59760，从 sip128_a 的 1.rpg 进入。五份原流 SHA-256 均为 0491b9fabed48966bbffd45b96dbd860a67fdcbc6c917340a911e6de73b4ff7e，存档均为 6354001244c52bdb5fa68dab1494169c91f444dc0a6f68880521e834fdf0909d。F1148–1399 共 252/252 次刷新与冻结一致。

**起问和第一次回身**　道士在白衣人画面左下。F1169（74.078 秒）反问教剑时仍见后脑和背面，F1186（75.526 秒）撤字后仍背着，F1187（76.226 秒）才朝向道士。U13、20 仍背向，肩线 18.29°、18.59°，U20 胸前 Z 为 +0.948。U20–42 转步，U42 肩线 −127.32°、髋线 −128.22°，胸前 X、Z 为 −0.795、−0.606，朝画左前。U44 才迎来下一句。首问先于转身的关系恢复。

**催走和第二次转身**　F1188 出像，F1189 出人物名，F1190 出首字，三次刷新同为 76.286 秒。F1210、1224、1229 能读到催道士快走，理由是怕婶婶知道给酒一事。U44、55、63 右腕高度分别约 0.924、1.198、0.843 m，掌心朝外摆开再撤，左手留在腰侧。无挽留或抓人。F1240（78.526 秒）仍朝向道士，F1241（78.626 秒）转背。U63–85 肩线 −134.64° 转至 +18.08°，髋线 −128.22° 至 −2.22°。U85 胸前 Z 为 +0.951，已恢复背影。

**约见、停拍和第三次回身**　F1253 已说清明晚三更，F1280 仍可见十里坡山神庙的约定，F1281 起对方消退。F1341 身旁已空，F1351、1369 李仍背着。U89、95、100、105、112、121 肩线都在 18.05°–18.19°，没有抢先回看。F1370（83.148 秒）转向原先站人的空位，U121–143 同方向转步，肩线 +18.19° 到 −127.07°，胸前 X、Z 为 −0.798、−0.603。末段露出空手，不追人。双版三次换向的起止、眼前对象和动机相符。

**非阻塞说明**　首读的外层文字把 F1390 当作刚开始问人。words.png 显示 F1371 出像，F1372 见“咦”，F1376（83.304 秒）问句完整，F1390（84.628 秒）仍留在画面。已通知主会话更正。包内 U159 标“不解”，只表示疑惑持续，未把回头推迟到这一帧。F1189 和 F1253 同理按话轮理解，不当成首次出现字形的证据。

**支撑与节奏**　三次转身各占 22 个采样间隔（0.44 秒），在游戏换向的前后两幅之间分配脚步。实机三个时间差依次为 700、100、1324 ms，均未被用作电影动作的固定速度。第一、三次以左脚先抬，第二次以右脚先抬，左右交替，各四次短促离地。最大脚底离地 56.226 mm，每帧至少一脚接地，连续贴地的同一脚踝水平漂移 0，最小踝距 267.05 mm。根位三轴范围 70.52、21.04、55.53 mm，肩线每帧最大变化 8.24°。U61 撤掌较快，右腕和食指单帧最大位移约 90.80、172.93 mm。慢读 U42–65 确认出掌和收回走向连续。若用于手部特写，可单独放缓最后几帧收势，不影响本次全景参考。

**私有重开**　清单 107 项。双版各 160 帧、3.20 秒。实测 U0–159，11 条曲线，缺失 0。U57 试改响应 3.609 mm，复位差 0。衣摆余量最小 16.971 mm，臂限和腿长超出均 0，42° 转向测试目标漂移 0。Run、Sidestep、Guard、Clinch 各 133 帧衔接通过，脚趾最小值 −7.45×10⁻⁹ m 在浮点余量内。U57 的七张重绘 PNG 全部逐字节一致。

### 本项送审包与实测证据 SHA-256

审查文件在 R/k2017_turn05。evidence.tsv 逐个列出清单内全部图表、独立重绘原图、复算记录、游戏流及本节所用证据的完整 SHA-256。

| 文件 | SHA-256 |
|---|---|
| k2017_turn05_Unity.zip | 67d64db0b5e6b84c85b2521e23074d932cc4fc0c8accf29410853ce6f48d3f97 |
| SHA256SUMS | 9398876a7e9383a7fe722ba8c52cbcfdfac311a4509e9cc7a7c4c7ed463e91d3 |
| 冻结.md | 8a7ae6130dce49c80c14bad2877b38c45fbe9c6ef4b7d3d9463e09b3d1d4bc53 |
| k2017_Wide_Composite.mp4 | 32c85b38daf8675d133f8672ddf63167cd73a8303d7d3d57ef49a3f4a851ad68 |
| k2017_Wide_White.mp4 | bdd6a3f82015422e45a786cd33f77ebb576f01741cda4e6c160f0704223b1d19 |
| Composite.tsv | 8fa0033bf99bea19d868c11f1e94af9234f49f5d9341d2fa72949f2500cdffbf |
| White.tsv | 8fa0033bf99bea19d868c11f1e94af9234f49f5d9341d2fa72949f2500cdffbf |
| 逐帧对照.tsv | 033148170aa00ca15f3faba53c3377b1e3783217f89d8d21cf6eaa2ddd06d7a5 |
| limbs.tsv | 5874a27f54cc348ec37b9048ed0dfd41625049e6fd0bf4892b4ca7cf7b20b387 |
| ground.tsv | e3f630b8afbcdc0619d4aa33a392392397fa37ac2dd81d9d970ff583c39c6987 |
| motion.tsv | 0d9ca6873190057bdc62f8485b87e045700598b98440bec3c05d94a1cc63f08a |
| cameras.tsv | 029358925f1dac0f9a4f4de5fb4495494b86d5c9359dd833afbee0b2de8b387c |
| contacts.tsv | 04132a527b7484aa98161c97b0fe481e791859a0a0fef06bac29eb23322a9faf |
| transition.tsv | e1f165d8060860ba97f9560dff43da705fea823a70c3c184a87026f92905ceff |
| angles.jpg | fc4d23c7507055b4645072fdcdb6e2d4215924397704d0724746d0ec6bea8efd |
| Composite.jpg | 89d44a18e2c31f9c8911d650ba059cf71784789013a41cb8616d485ef7ee1d37 |
| decoder.json | bbf0625b1647c6c6d3ac78a28898175d5c9fd42829dadb1f45f413bc4de74965 |
| detail.png | b9928399e425749fcc666210cd23e29c56293e02b0b37960615042ae2f989f8f |
| evidence.tsv | 194455cfde2886b3e3401776d944bff3fdc811fe9fda92ec27ef4f4c1ae93c42 |
| feet.jpg | 306cc3f73340c452f5baadd47a415a51c9519094d80d429dfdb9e661477954ae |
| feet.tsv | ed445fe24ce1690278369ad42d07e71c3eceafdd6a36487f190fa64711870d9f |
| full.jpg | 388127a4c81364a25d93d85e5602dd4fc5844040e3bb823f94439fa15b22dd52 |
| inputs.json | 565d12b297607964ef7be1a41883f740c012426232da38ef34dcaf770ad2a5da |
| joints.tsv | 7b655a7a0ae203b1475b3f9dd6243598f5696bec37782ce6facd52078713696c |
| orientation.tsv | 2e570edf2a088109edbc5dd87ad88a1befa5bcce873b898c57ca7cc62988c26d |
| palm.jpg | 64828fcb5c482f1a681523103641d78423bd72b73ce22941fe0ccbba5f7062e9 |
| pixel.tsv | 855f7feeec6af33e456b80bd72517b19098bae93b482aa453b172b5ae1cca41d |
| proof.tsv | 67f7dafdfd41712bb700e34910e1a384afb5c42dd5a8757a18cdc4c55d0ba741 |
| receipt.txt | f2c32436ce65f1a8e4318cb0ffb059f2c7bf58a4324ae7ac1698dd664d031700 |
| reopen.jpg | b811e83448b8d7951a110024123ee965db33ed5c5223aea4f52c506a82f8d106 |
| replay.png | ce6903f0dbd8af5bb45a252fe9f4ec68a39ae69d60a37cc5c744d0c6c5f9114d |
| sip128_d.tsv | a51ffe2e933194a8f44b71717db1a62723c462894b87c72d657d2328c22036a8 |
| takes.tsv | 2c241f326cbcd125bf9a2d363b82814220400e0a9e8b504ecbdfbb06df52fe18 |
| White.jpg | f8a1fb573fb2ac05a8a1ab3cd972ef1572c5214ad75284fff2b4e967f1f0c52f |
| words.png | 443a2a6aa58847f6b858877c9e7a0a22d488df34666ffcd997119aa882a33e9e |

steps128 独立签署，限 c1_k2017_turn05_r3 及本节列出的版本。

## k2018 听婶婶说父母 · turn05

work_unit_id c1_k2018_turn05_r3

结论 k2018 turn05 动作=通过 美术=未审

原作还原通过。替身动作与效果通过。main 工程可复用通过。未送同版电影图，美术未审。正式 Web、用户确认和真人身份均未审。

**实机**　inn128_a、b、c 进程 57896、56668、41696，另有本人上轮复玩 68184。本轮核对 inn128_d 进程 83364，从新游戏进入，无起始存档。五份原流 SHA-256 均为 180f2a56efeb80058e3989b8bdddfe04e7f666a0f0e6c51dbb1274017cd91824。F580–730 共 151/151 次刷新与冻结一致。

**换向和开口**　床前李居左上，婶婶在画面右下。F580–584 面偏左，F585 变为向右下正对婶婶，F586 才出李的头像。F584、585 同为 24.888 秒，无法从游戏测定转速。U3 对 F584，U12 对 F585，演员把转身排成 0.18 秒。肩线从 −149.15° 经 U7 的 −180.09° 连续到 −223.30°（等价 +136.70°）。胸前 X 从 −0.513 经 +0.002 至 +0.686，髋线由 +172.07° 到 +136.32°。起始时双脚和髋部已经略朝右，肩、颈朝左，接着腰和胸一起转动。U12 脸、胸口都朝画右，U14 才接 F586 的说话准备，U18 对 F600 为父母辩说。U102 胸前 X 仍 +0.699。彩色、白模和关效果定帧支持相同结论，旧版镜反已纠正。

**话轮与动作**　U30 对 F624，仍是李的江湖侠侣一说。U34 对 F628 李的头像撤去，U36 对 F629 婶婶出像，U43 对 F639 她在说话。右腕自 U30 的 0.864 m 经 U43 的 0.984 m，回到 U63 的 0.870 m、U84 的 0.802 m。左腕 U43 约 0.846 m。小幅欲言又止，婶婶说起开客栈养大他时垂头，未提前抱臂、退步或出现冲撞。抬手和低头是为表演补足。全景能读出低头，不能据此单判吞咽等细小表情。

**支撑与节奏**　双脚始终贴地，双踝位移 0，踝距 290.96 mm。根位三轴范围 71.47、23.33、75.56 mm，肩线每帧最大变化 12.30°，髋线最大 5.95°。U8 左右腕最大单帧位移 58.08、66.99 mm。连续检查 U2–13 及 U34–45，未见换向时跳帧或移脚。

**私有重开**　清单 92 项。双版各 103 帧、2.06 秒。实测 U0–102，10 条曲线，缺失 0。U63 试改响应 3.300 mm，复位差 0。衣摆余量最小 17.176 mm，臂限和腿长超出均 0，42° 转向测试目标漂移 0。Run、Sidestep、Guard、Clinch 各 83 帧衔接通过，侧移脚趾最小值 −7.45×10⁻⁹ m 在浮点余量内。

**非阻塞重绘差异**　U63 的 Hand、Hero 逐字节相同。Side 在 (918,241)、(919,263)、(904,426) 三点有差，通道最大 5/255。Top 在 (960,633) 一点最大 9/255。Wide 的 Body、Composite、White 各在 (1025,495) 一点有差，最大分别为 10、10、9/255。七处均作左送审、右重开的 8 倍最近邻裁片并逐一查看，差异局限于头部、衣料和腰间的个别像素。未见轮廓位置、关节、手势和地面关系变化。保留原始差异及两边摘要，未将这五张列为相同。

### 本项送审包与实测证据 SHA-256

审查文件在 R/k2018_turn05。evidence.tsv 逐个列出清单内全部图表、独立重绘原图、复算记录、游戏流及本节所用证据的完整 SHA-256。

| 文件 | SHA-256 |
|---|---|
| k2018_turn05_Unity.zip | a783b01d92bf2e3646e1dec29d450eed52d5693badeb82cb838e25662df1fa35 |
| SHA256SUMS | 9cb2ec8ea311317f16612c9ee2d6e76ca6b48b55946dc0a9bd44a7d5113d5d7f |
| 冻结.md | 286bab54b904bd6ad8f3b5ca16d4000177fad57f9d3641bc7e8fcd8af665905f |
| k2018_Wide_Composite.mp4 | 31c14c3ee38d9682b7c93f3bbf151505df16bc40d940206e783b116c282f8b78 |
| k2018_Wide_White.mp4 | d892430a6eb697c2bbf87e775793e6169c2f772d88abf59f7ddfd70144f344cd |
| Composite.tsv | f683a17efec60fc3cab2ee337420dee9ec79c1c2b06b141aa97a0baaa35552c9 |
| White.tsv | f683a17efec60fc3cab2ee337420dee9ec79c1c2b06b141aa97a0baaa35552c9 |
| 逐帧对照.tsv | 96a0e235f834b69a2332c3ee24f4ee887172fa90f509c3783e1707ca48aeaeab |
| limbs.tsv | 8c78922d17fc890c0a946218ebbd54efbf9f767bd2b123aad15747f990b4c81e |
| ground.tsv | 945cbdab5cb1e5d204e6ce32224bff850bdd31bacc55c7c8f32d32b19a2cbe56 |
| motion.tsv | c42bba9cf361d7752fd2fb2f4cfb931ab68a1d6f96cda457009271291428e238 |
| cameras.tsv | 12555c687939925f1a7912c94d08448b789a7e67ffc798b829984430ca0e0f30 |
| contacts.tsv | 96a3a6ebf7cae609f13df3fa4f99adeef900a517f5af738eb35e89564b476e4c |
| transition.tsv | d4e64d4f5d3638b0d5f5c9507c4f15a505f66881ce8c07d64114d2314e4ccd99 |
| angles.jpg | 1e0083ded664fff13865c14f137fc6494244d1e7555a223d477d4398d4e6743b |
| Composite.jpg | e89d911baec13f60dbc11417d7095d117204a0e73b86c28978927d8f0a1aed3b |
| decoder.json | 58ef979d310a53df35d9ba67b2ecef539b043e579861a788bf2371f4d4f1b2fd |
| detail.png | 31f01826c0cc6a36f8c7ba24888c58f055306cd66168f1d6407f1921da2af3ce |
| diff_Side_Composite_0063_0.png | 268bd9b4a50ad4c2611334a49b16113ccc67d6b39b873230684abcbbd8d65e08 |
| diff_Side_Composite_0063_1.png | 09242df5e122a89ad1dfebdcc85ce36cf1f0e8e54c2c4b7a526e77a83503f9e5 |
| diff_Side_Composite_0063_2.png | 48e7d46f5d4356a0066006c1cb0c8290c3ced5fb4a95af0371861274ebdfa6d6 |
| diff_Top_Composite_0063_0.png | 3d5ed60116fc79814b294f57929c7bbed3b953874c5180ab94fdb69e5907aff9 |
| diff_Wide_Body_0063_0.png | 09654f2779ecb7e2478a9ac1186f6e1fd6081b68939de16edd55ba1343d19709 |
| diff_Wide_Composite_0063_0.png | 09654f2779ecb7e2478a9ac1186f6e1fd6081b68939de16edd55ba1343d19709 |
| diff_Wide_White_0063_0.png | 812381fabaef670d204ee52953ad008d66bc546a9c68203aed3c06fc8d6a6472 |
| evidence.tsv | 3e9bb37003b577fa9ce82ebe7ea975017d0c868999f4d1a9a44458d3a36b06d4 |
| feet.tsv | 1396f133b1b115dc895de179e1818b171953ba06a6dcf8b2b80a07fc28bbd0c3 |
| full.jpg | 18108e73e51a045d28990fd3ab33312923e3e68c3e5b50d0790304226a95e3af |
| inn128_d.tsv | 25fbca4c052f9174e04a28e6681ba92dd59ff0157f9221927f2694ce0391f282 |
| inputs.json | 8924812b624af9fe67e636e8c689d4b44cd9d489133f63e9da1b5441ad59b248 |
| joints.tsv | 890afb560f6cd4c92d65414c407bbe227c14bd61e42b5c7b637c0b40f15a3180 |
| orientation.tsv | f4829fe2207c47a6fc9f2311b1a79dd77d6b48c39b3cffb6fa9abe188c36c1d9 |
| pixel.tsv | 7efb113d2e94397a5bf038b79c1a352a5a9e6ed9c85398ef34abe5182e5a20b4 |
| proof.tsv | 1617a137631c25841a1524b5db887816161baa71d7751d09b50304a35ec7b3f9 |
| receipt.txt | 1970cc10ed9426548ddc31e3b2d1e87fe0be0f5924902c93fc94d8ab8a7b5724 |
| reopen.jpg | 4ff5dc578135ebd525fadfbbdc1d53a35f37c5fbc52b2101c64c097a04fb5e6b |
| replay.png | 068fd5f80c88ed7cc819c0bdee41ab7354d96f0cede9820340c1a6e0fe0118bb |
| response.jpg | 19136d4ac3dea88b7d6d3fdaf04679e68ce467c55499347d7e41009209953684 |
| takes.tsv | d8ebc811cc74ef3d543d598036ca03c5f6a29d6b1deabe4f91d844d7e698db5f |
| White.jpg | 3382dfded0539b3fb06d2330531fe7f68973747a5a9075ce2dd881e8e7b8b294 |

steps128 独立签署，限 c1_k2018_turn05_r3 及本节列出的版本。

本次没有电影图片入选结论。委托目录保存同字节 turn05.md。
