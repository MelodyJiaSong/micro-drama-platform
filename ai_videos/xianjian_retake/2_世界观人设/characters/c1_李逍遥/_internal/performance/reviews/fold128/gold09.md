---
worker_id: fold128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k1013_ward03_r5
work_unit_ids:
  - c1_k1013_ward03_r5
  - c1_k1015_ward03_r5
status: complete
blockers:
  - "仙风云体术 g04/FieldTop_0078.png 顶视跨距过大，前后脚缺少斜向错位。"
confidence: high
---

# 李逍遥 · gold09 电影图独立复审

仙风云体术只需再补 U78 顶视。真元护体全部位置齐备。两招共 26 个位置，25 个已入选。新看 5 张 g04 原图，入选 4 张，退回 1 张。已签 47 张旧图中 21 张入选、26 张退回，原判与原始摘要逐行保留。两表共 52 行，入选 25 张、退回 27 张。两项均已审完。范围只含单人自施的电影美术，未验收正式网页，亦无用户批准结论。

## 判读范围

剧 README 将开场的观众体验限定为 G001 试片假设。本组是技能资料。观众要能认出同一个年轻伙计，看清他立指、向前送手、环回自身及退光撤步。两招的实机轮廓本就近似，不凭空增添风刃、盾牌或攻击。技能类别按实机对象和原签区分。

fold128 为本轮唯一独立 Codex 美术复审人。原作、动作、工程复用、同伴分支、彩色与白模回放，均沿用 ward128 首次独立审查的签署范围。本人核对原签、同版冻结、十组 frames.dat 与 inputs.txt、两份重开日志与 audit.json、两份 ZIP 和 SHA256SUMS 所列共 236 项、前签表与对应图片、定妆两图的摘要，未复玩或启动 Unity，未重签旧项。原签重开逐像素存在局部差异，由原审人工核准替身用途，沿用该限定。

实机画面读取原审同帧取样 shell05_game.png，按逐帧对照.tsv 核对 F 与毫秒。工程读取同拍 sequence 或 space 的 Composite 原图、cameras.tsv 与 motion.tsv。实机确定朝向、发力、受术者和效果时序，三维遮挡和指形以同版工程对照。造型对照 X48B 正脸、正侧背及人物卡。本人在两张 gold09-sequence.png 上对读整组，金色图名为本轮新图，末尾红字为上轮退回对照。另查真元护体两帧手指及腰结局部。历史选片只认原签，未签的中断批次不作依据。

## 共同原件

路径以下以人物目录为基准。W 为 _internal/performance，O 为 W/reviews/ward128，R 为 W/reviews/fold128。D 为仓库下的 .audit/adhoc_agents/2026-12-29/c1-motion-review-20261229-103621/spawns/fold128。每项电影图路径相对所属技能的 cinema。全部摘要均为 SHA-256。

- D/委托.md SHA-256 baebd5f986978cc00601e3b5a7e284fb4868132b279dd12c7f62ca960a2c6d2d
- D/gold09委托.md SHA-256 10e481e053118f8d6983a081b8b4ceda2cbb9c2cd15553a10dd6f610c19bf347
- O/output.md 与 D/../ward128/output.md 原动作签署 SHA-256 5ddd857a59e74b3fa0b2e75a1b61fe8216875bb8b1344f22af740f904941c0fb
- O/spells07.md 与 O/_internal/记录/007d1849d3502413f267c6b681d75915c65f66f9ef3253da6ddbe069eca29201/output.md 上轮逐图签署 SHA-256 007d1849d3502413f267c6b681d75915c65f66f9ef3253da6ddbe069eca29201
- _internal/recast_X48/B_selected/identity.png SHA-256 143c3c8099e9b44f9e3474c9f22e58aeb1d84db2de9abb5fdb31ccc2552337f5
- _internal/recast_X48/B_selected/X48B_views.png SHA-256 c72112de0985184a7fd0030e1f3a898f45ea5b8190fe83275ee050dbffbabf6f

## k1013 仙风云体术 · ward03

work_unit_id c1_k1013_ward03_r5

结论 k1013 ward03 动作=通过 美术=退回

动作复用 ward128 原单 c1_k1013_ward03_r1。前轮美术取舍沿用 c1_k1013_ward03_r3。393 号自施。前签 11 张入选，新增背面 1 张入选，顶视 1 张退回。全表 25 张，12 入选、13 退回。

### 本轮原图和处置

| 电影图 | 工程帧 / 实机帧 / 实机毫秒 | 本次处置 | 对读结果 |
|---|---|---|---|
| g04/FieldBack_0078.png | U78 / F136 / 5630 | 入选通过 | 右肩遮去前臂，左肘屈至腰侧。右膝屈进，右靴远且高，左靴近且低，旧图的并排站姿消失。两条米白发带与平裹后腰清晰，无多余黑尾。金粒贴画左肩侧向下延至近脚，能和正面画右窄边对读。后腿开得比工程深，可取背向关系，脚距依工程。 |
| g04/FieldTop_0078.png | U78 / F136 / 5630 | 退回 | 正顶、右手向画左并指、左拳、米白双发带、腰下长短两尾与横向金边可保留。下盘从并立改成大幅横跨，两靴几乎同高，右靴前缘已到指尖正下方，左腿几乎拉成一条直线。双脚横跨约 1050 像素，约为肩至指尖水平距离两倍。侧视、实机均未出现如此低的跨步。应把前后靴收回、斜向错开，见下方坐标。 |

U78 正顶机位俯角 90°。motion.tsv 中右跟 X/Z 为 −0.30154、+0.21002 m，左跟为 +0.30939、−0.21623 m。两跟相差 0.611 m 与 0.426 m，俯拍应明显斜分。g04 两靴都在画面 y 约 590 一带，右膝与前靴几乎全露，后靴远离衣摆，像另做了一次大跨步。只补这一个视点。右脚置于画左上，膝盖让前臂和衣摆遮住一部分，左脚收至画右下，收短跨度。保留肩、发髻对脸胸的遮挡及近密远疏的两层窄金边。

### 整组核对

| 动作位置 | 本轮唯一入选 | 依据 |
|---|---|---|
| 0043 脸前立指 | g02/Wide_0043.png | 前签沿用 |
| 0060 送手初环 | g03/Wide_0060.png | 前签沿用 |
| 0072 首环收紧 | g03/Wide_0072.png | 前签沿用 |
| 0078 内密外疏 | g01/Wide_0078.png | 前签沿用 |
| 0078 同拍裸动作 | g03/Wide_Body_0078.png | 前签沿用 |
| 0094 单层余粒 | g03/Wide_0094.png | 前签沿用 |
| 0118 环退亮身 | g01/Wide_0118.png | 前签沿用 |
| 0146 松手撤步 | g03/Wide_0146.png | 前签沿用 |
| 0078 正面 | g03/FieldFront_0078.png | 前签沿用 |
| 0078 横侧 | g03/FieldSide_0078.png | 前签沿用 |
| 0078 正背 | g04/FieldBack_0078.png | 本轮新审 |
| 0078 前斜 | g03/FieldThree_0078.png | 前签沿用 |
| 0078 正顶 | 缺合格图 | 本轮退回 |

七个宽景节点和峰值去光对照均齐。五向只通过四向。雪林与夕照山巅的光线和风向不同，U78 有光宽景与裸图只比动作及光效增减，腰带风向看同拍 g03 侧视与裸图。 各图供表演和造型参考，连续场景拍摄仍须统一布景与光向。

### 同版摘要与签表

工程清单逐项比对 119 项均相符。原件备份保留历史处置及路径，原表逐字节构成新表前段。

- Unity/ward03/SHA256SUMS SHA-256 0e08e4cea39605c6951c6bb3da992e25d1f4f1d28b7432a6d5471a4f48c7f000
- Unity/ward03/k1013_ward03_Unity.zip SHA-256 7ecd0f59daaf6cfbc29cddd3ae65ffd6f7086d4da8ef86074abe53dc29bb1cef
- Unity/ward03/cameras.tsv SHA-256 f301398980a54aff4c03a6b1e75fac140558b4a67a8be199473b1a70217c8086
- Unity/ward03/motion.tsv SHA-256 9f13b8eab135c8247f897a6c7eec1a7c9638309c92fb4fae7cb793ae18c6bee7
- Unity/ward03/逐帧对照.tsv SHA-256 9606f4df953b7601fde6093be4ab07551f2776fc697fe76bd22b8177c56afbf9
- Unity/ward03/双版复验.tsv SHA-256 5f256f08fd2e5fed1173f66df65a0508109f7b24f09e66aebbfa37a8ca8e2eff
- Unity/ward03/k1013_Wide_Composite.mp4 SHA-256 1e2891b3ac26146d795e19ae59c0e0c7483f306a7764c3e638de6e7afe8f4509
- Unity/ward03/k1013_Wide_White.mp4 SHA-256 37c5e83f19386d51a35c9ca09e42ce1cd59491661b1ca226c1537ca796893bf5
- O、R 同版 k1013_ward03/冻结.md SHA-256 ccf1c831966916fc106e5c0d8e9d3077c836296e6967109bd4c4c816a9bc6745
- W/runtime/blind_ward128_1013.log SHA-256 8dc47b996cac4ebeb95e3ea7625d95d82740e321e862a8e2aff4b6a836174c86
- O/k1013_ward03/_cache/audit.json SHA-256 88e707d5474a0792681e298f0dacb0b9f6a57fee270de797750e369d4cad4d3b
- O/k1013_ward03/_cache/shell05_game.png SHA-256 c73ec7885dac1a34d2c676f8aea2ff56909378f01b3f8973459d63185e361c21
- W/takes/feng_base/frames.dat SHA-256 6d57b10d8a68bff590c5812c3d1043b4418689c8ce60759da53a3db8bcdbcfb9
- W/takes/feng_base/inputs.txt SHA-256 b80389628ee8bfa5f2f194ede2c1b37f6a34eb95fad6367e9d2038552974b84e
- W/takes/feng_ward01/frames.dat SHA-256 6d57b10d8a68bff590c5812c3d1043b4418689c8ce60759da53a3db8bcdbcfb9
- W/takes/feng_ward01/inputs.txt SHA-256 b80389628ee8bfa5f2f194ede2c1b37f6a34eb95fad6367e9d2038552974b84e
- W/takes/feng_rear/frames.dat SHA-256 f1eeaf65dd28416b32393bf13613570f0c6c00c49bfc682d12fe8e30862549e1
- W/takes/feng_rear/inputs.txt SHA-256 d5b38311f6c175bfd49edbc8b0b43d0d52fb1fed265c7afb21cd51fb2c1802b9
- W/takes/fenga_ward01/frames.dat SHA-256 f1eeaf65dd28416b32393bf13613570f0c6c00c49bfc682d12fe8e30862549e1
- W/takes/fenga_ward01/inputs.txt SHA-256 d5b38311f6c175bfd49edbc8b0b43d0d52fb1fed265c7afb21cd51fb2c1802b9
- W/takes/feng_probe/frames.dat SHA-256 0eda7c5e0f559d55d8d13250268b81ae5ba667bf68ef1200c5c30de1ac474f4d
- W/takes/feng_probe/inputs.txt SHA-256 7e9457ef0f74ddcf7dfef0ee5029e1dde567b99aff3e34b8d8d635d5008afe00
- g04/FieldBack_0078.png SHA-256 ce59f4e1fbde97ec8072806f22a4249dac4eab5e9fcdf4306d2b07c8607956dc
- Unity/ward03/space/FieldBack_Composite_0078.png SHA-256 bd2ece1ab3c3ee05866fe36d5ccbeea7b92fad05ee3fb81cd9ab2f1de3dec1ad
- g04/FieldTop_0078.png SHA-256 0d038f517507705f75986549f4ec4bc81fc6c594515c1a48aab8187d917a9c26
- Unity/ward03/space/FieldTop_Composite_0078.png SHA-256 0b5f11d2c7211c13bd5ebc5843f3b58f60bf102747f38ee27ec9dd16af8bd400
- k1013_cinema.tsv 原签及 R/k1013_ward03/_internal/cinema-checked.spells07.tsv SHA-256 25228f670de8b1e39519e71fc970e00cda6893faefc52a5ce77c1f42c8f756c0
- R/k1013_ward03/_internal/cinema-checked.tsv SHA-256 557a8e0b8557a25b7fc1f9e15b523cebe182ab332e8c5abebb18e4101dbfd000
- R/k1013_ward03/_internal/gold09-sequence.png SHA-256 e0535a5aea8a27ae5c59f3cec084b0c91f7ac654600c0092f2fc0e843315a651

独立美术复审签署人 fold128 · c1_k1013_ward03_r5 · gold09

## k1015 真元护体 · ward03

work_unit_id c1_k1015_ward03_r5

结论 k1015 ward03 动作=通过 美术=通过

动作复用 ward128 原单 c1_k1015_ward03_r1。前轮美术取舍沿用 c1_k1015_ward03_r3。310 号自施。前签 10 张入选，新增 3 张均入选。全表 27 张，13 入选、14 退回。

### 本轮原图和处置

| 电影图 | 工程帧 / 实机帧 / 实机毫秒 | 本次处置 | 对读结果 |
|---|---|---|---|
| g04/FieldBack_0078.png | U78 / F117 / 3650 | 入选通过 | 背对镜头，右肩前送挡住指臂，左肘在侧。右膝屈、右靴远，左腿后撑、近靴贴地，双跟不再齐平。两根发带与后腰平裹层次清楚。金粒沿画左肩胛、后腿外侧成窄亮边，底部有落光。后腿开合偏大，背向和支撑关系能读，精确脚距依工程。 |
| g04/Wide_0094.png | U94 / F125 / 3970 | 入选通过 | 前送食中二指并齐、余指收好，左拳近腹，右膝屈、左脚撑住。腰结下只见长短两尾，旧图横飘的第三尾已消失。头侧至小腿仍有单层断续金粒，稀于工程，保持一圈，未提前退光或亮身。 |
| g04/Wide_0146.png | U146 / F144 / 4730 | 入选通过 | 右肘已回，手从肩前降至胸前，两指略分，指尖较工程略平。左拳仍贴腰前，右膝仍屈、后跟已提，未提前站定。金光全退。腰结下只余一斜短、一垂长，前腿布边无额外黑尾。原片 F144 尚持指，按同版工程 U146 取松手过渡。 |

### 整组核对

| 动作位置 | 本轮唯一入选 | 依据 |
|---|---|---|
| 0043 脸前立指 | g02/Wide_0043.png | 前签沿用 |
| 0060 送手初环 | g01/Wide_0060.png | 前签沿用 |
| 0072 首环收紧 | g03/Wide_0072.png | 前签沿用 |
| 0078 内密外疏 | g01/Wide_0078.png | 前签沿用 |
| 0078 同拍裸动作 | g03/Wide_Body_0078.png | 前签沿用 |
| 0094 单层余粒 | g04/Wide_0094.png | 本轮新审 |
| 0118 环退亮身 | g03/Wide_0118.png | 前签沿用 |
| 0146 松手撤步 | g04/Wide_0146.png | 本轮新审 |
| 0078 正面 | g03/FieldFront_0078.png | 前签沿用 |
| 0078 横侧 | g01/FieldSide_0078.png | 前签沿用 |
| 0078 正背 | g04/FieldBack_0078.png | 本轮新审 |
| 0078 前斜 | g03/FieldThree_0078.png | 前签沿用 |
| 0078 正顶 | g03/FieldTop_0078.png | 前签沿用 |

七个宽景节点和峰值去光对照均齐。五向齐备。雪岭与夜林的植被和天光有差异，U78 有光与裸图可对照出手、收拳、脚位及光效增减。U146 对应工程时钟 5010 ms，原片取样为 4730 ms，不能将插入的松手姿态归为原作新帧。 各图供表演和造型参考，连续场景拍摄仍须统一布景与光向。

### 同版摘要与签表

工程清单逐项比对 117 项均相符。原件备份保留历史处置及路径，原表逐字节构成新表前段。

- Unity/ward03/SHA256SUMS SHA-256 b65cae03f3585e3fc3bdc6bbc1bf50d676f02c0d76b48fe2a81c220d5a7e0e3a
- Unity/ward03/k1015_ward03_Unity.zip SHA-256 d7f0c59d04835d8b9fff1d3e0cae338af675c6afb6333554242c67eae3c22278
- Unity/ward03/cameras.tsv SHA-256 f301398980a54aff4c03a6b1e75fac140558b4a67a8be199473b1a70217c8086
- Unity/ward03/motion.tsv SHA-256 a28246dd719958a0541a370892261febdcc4717ca36c466c5e030eb690efed23
- Unity/ward03/逐帧对照.tsv SHA-256 4303c34d0cecaf503d43066d62079e179e69d947686fea3ebd4f1d5284feaecd
- Unity/ward03/双版复验.tsv SHA-256 b686a91ca70e76c934d3f52652f203cf65870762dc7a022a05876d9e8496b946
- Unity/ward03/k1015_Wide_Composite.mp4 SHA-256 18ba5f51cacc19e41c46a9ec5b751eb0ec485d288657ad5760f617d4f77a4ba7
- Unity/ward03/k1015_Wide_White.mp4 SHA-256 07d5bb59595403195d2a05a9d82dc85633b6942e381f62aaa4a35fb2c24337b8
- O、R 同版 k1015_ward03/冻结.md SHA-256 a190151f58205c1ed306374a465b9f6336f701d84ccd2528d34687fb15165319
- W/runtime/blind_ward128_1015.log SHA-256 d6cb4ea971b66b3b88452abb88afa50b52c26dc3bd152980fe7be9d55dbff0ad
- O/k1015_ward03/_cache/audit.json SHA-256 cb413443372c8c2f071cd88e72950138bfab4d180b54b14b481c3587be88baa5
- O/k1015_ward03/_cache/shell05_game.png SHA-256 c5cbfde59970c1b14fc6f831fba56a07055c5fe300d27d41ce9e218b54910759
- W/takes/protect_base/frames.dat SHA-256 b7c23a33dcad33427bd14731cf18970560670f335e59a7dcf710de65374920e4
- W/takes/protect_base/inputs.txt SHA-256 6145256568a3d086da831aaa26026c627a2113f0712fb815196ec0e18d19187a
- W/takes/protect_ward01/frames.dat SHA-256 b7c23a33dcad33427bd14731cf18970560670f335e59a7dcf710de65374920e4
- W/takes/protect_ward01/inputs.txt SHA-256 6145256568a3d086da831aaa26026c627a2113f0712fb815196ec0e18d19187a
- W/takes/protect_rear/frames.dat SHA-256 8803cc6559382e73f4bf2f97dc64e12cf5cd92d71747cc2a66c452294b91feb1
- W/takes/protect_rear/inputs.txt SHA-256 96556e0650cf6effa1b4f311f23a0fbd622257ba341f5adc4b31ab32f9f2111d
- W/takes/protecta_ward01/frames.dat SHA-256 8803cc6559382e73f4bf2f97dc64e12cf5cd92d71747cc2a66c452294b91feb1
- W/takes/protecta_ward01/inputs.txt SHA-256 96556e0650cf6effa1b4f311f23a0fbd622257ba341f5adc4b31ab32f9f2111d
- W/takes/protect_probe/frames.dat SHA-256 529f73ffc78e27b9ad0b2bb770dc0a563d45a5c52270a3c2cc44ce6c21bf2b36
- W/takes/protect_probe/inputs.txt SHA-256 a4ffd564b86da37fd0c6534f82eccbbf148ff9c10b83adbfec6d946faba65ae5
- g04/FieldBack_0078.png SHA-256 27b482a07a2a8decc14dff0aa6052a8a23a03e5e12ff415b4dd487d9f3c54809
- Unity/ward03/space/FieldBack_Composite_0078.png SHA-256 1109d9243d24d5b48c8404f65d2713fa60b8f9a137b0f0be82e1c1dd76b11085
- g04/Wide_0094.png SHA-256 887831e1068dae10a8f7bd934339f301e218b50ff0e3e01f1426cf66852dae9e
- Unity/ward03/sequence/Wide_Composite_0094.png SHA-256 0c4f61f1189faba282c48645c6be855886bebe4344c16c3286bbecb99be4bc9a
- g04/Wide_0146.png SHA-256 aa84b46e8897df164c5ced891b3f1c894bd7d575c16a237d97f27e0595d8d185
- Unity/ward03/sequence/Wide_Composite_0146.png SHA-256 adc2d0923f56903164f1f98881f32818fe63b2da602a2ae42b08af34479047b2
- k1015_cinema.tsv 原签及 R/k1015_ward03/_internal/cinema-checked.spells07.tsv SHA-256 b1e1f949b68da62615aab518d73d20f8ae7b8209a391ebb6d0bbf0ae6b886998
- R/k1015_ward03/_internal/cinema-checked.tsv SHA-256 2e5f539da4c16b357db1b0e1e4610ad1d346f7d06d4beb7a5c1d8cfeac96b66d
- R/k1015_ward03/_internal/gold09-details.png SHA-256 950c676cfc31dab3d42f1073ef5722637775ba5f557f523d29bbfc4296f19e76
- R/k1015_ward03/_internal/gold09-sequence.png SHA-256 bdab9d59720daa349c398ac57703469edd18c9a5cf75bbacf7e5e27fb5089f39

独立美术复审签署人 fold128 · c1_k1015_ward03_r5 · gold09
