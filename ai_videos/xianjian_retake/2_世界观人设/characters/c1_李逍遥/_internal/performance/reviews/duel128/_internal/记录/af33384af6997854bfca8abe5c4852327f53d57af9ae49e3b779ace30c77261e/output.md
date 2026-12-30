---
worker_id: duel128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k2001_cuts05_r1
status: complete
blockers:
  - "k2003 cuts05 原作来势归因错误，软垫穿入左腕，首触时标不成立"
  - "三项同版电影美术均未齐，整组未审"
confidence: high
---

# 李逍遥普通武打独立审查 · cuts05

本轮三项动作结论已签。仅审 c1_X48B-01 的替身预演，未验真人身份、布料动力学、正式拍摄安全距离、正式 Web 或用户确认。电影图缺项单列。游戏时钟 F 从 0 计，表演帧 U 从 0 计，二者为分段改编对位。每条冻结文件内保留绝对毫秒及盲审自定的相对起点。

我先从五份 98 柔情版实机原片逐帧看全幅、核输入与事件，冻结三份观察后才打开作者资料和工程。旧采集按原 PID 记录。发现受击来势存在争议后只为 k2003 新开进程补玩。原始盲审文件保持不变。

每项由其独立 ZIP 解压，在私有副本用 Unity 6000.7.1f1、D3D11、1920 宽执行 check。检查 15 个相机条目、手部、侧面、俯视、Hero 和 Wide 三种状态的七张重开图，并看包内其余机位及场地五视角。每包分别验证场景、逐帧运动、接触、相机、过渡、关闭核心、变更后复位、42° 转向与靶点偏移。Run、Sidestep、Guard、Clinch 接入均实测，衔接及双方全程臂限位和腿拉伸均为零。每项 184 个衔接采样，转向目标漂移 1.3328×10⁻⁷ m。首次导入有 C1/Studio 着色器平台警告，未见实测 D3D11 图缺材质。未核其他图形后端。历史 cuts03 只比目录、说明及表指纹，三项 motion、contacts 与本版各自一致，transition 均变更。签字仅绑定 cuts05。

六条 MP4 分别用 FFmpeg -re 和 -readrate 0.33 从头至尾按时钟解码，两遍逐条计帧。目检来自实播的起止、全程关键拍和接触前后逐帧取样。未占用桌面，未把解码耗时当成影片时长。各自只有一条视频流，1920×1080、50 fps，首时标 0，帧间 20 ms，彩色与灰白表字节一致。灰白保留人物、兵器、对手与动作，省去材质和反馈亮色。没有另行生成影片。

## k2001 拔步平斩 · c1_k2001_cuts05_r1

结论 k2001 cuts05 动作=通过 美术=未审

- 正本 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/actions/k2001_拔步平斩/Unity/cuts05
- k2001_cuts05_Unity.zip SHA-256 66f596b7e15fe857dbf88d37070b69831e72bfda1d0185b1a2ae6c98276b07c2
- SHA256SUMS SHA-256 2ca294fcf24ae929715a4bda0da54b044794fca34e55f961e41f9d4e329fd466，81 项逐项核验相符。
- 冻结文件 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance/reviews/duel128/k2001_cuts05/冻结.md，SHA-256 83de3e5dd5c6706270e2dd0a49c3b31eb2c79e46906c600bd8025ef3afee775a
- strike128_a/frames.dat · PID 51700 · SHA-256 63e6007fb59adef401429a3acfc5ff6ed692112d848bbef56da92be13ec8aba6
- strike128_b/frames.dat · PID 15900 · SHA-256 63e6007fb59adef401429a3acfc5ff6ed692112d848bbef56da92be13ec8aba6
- k2001_Wide_Composite.mp4 SHA-256 0ca7477d611aa10df55a4c1050774ebf26a581ae176becf6ccde6b665d7a31c1
- k2001_Wide_White.mp4 SHA-256 1c7a312731b8e3727e7801a2e22d1d479b2a86ee979e739aebf96ec3784c8b24

Unity 重开 rc=0，12 条驱动曲线，missing=0，coreOff=True。U38 试改偏移 0.0148611 m，复位误差 0。改靶后作用点偏移 0.2643565 m。七图和四表全部字节相同。彩色和灰白各 93 帧，U0–92，1.86 秒，全段双速读完。逐帧测量、图表原件及播放记录分别见 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance/reviews/duel128/k2001_cuts05/接触反证.tsv、实测比对.tsv、视频实播.jsonl。重开输出在 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance/runtime/blind_duel128_2001_cuts05/_internal/performance/renders/proof/k2001，日志在 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance/runtime/blind_duel128_2001.log。

**原作还原通过。** strike128_a、strike128_b 各核 F81–120。F100 4230 ms 引剑，F102–103 离地前冲，F104 4510 ms 斜掠，F105–106 仅左前敌闪白并蓝 66。后方敌与同伴不跟闪。两次采集末尾均因剧情重置 rc=23，所审片段完整。排练缩为单靶，U15 蓄势、U26 拔步、U35 踏住、U38 掠衣、U39–42 近敌泛白、U45 锋落，U76–90 回架。没有复刻数值字或另投一柄剑。原片短斜痕由实体剑下扫表现，适用于这一击的动作参考。

**替身动作和效果通过，工程可复用。** U26 左右脚跟 Y 为 0.14597、0.23686 m，高于起始 0.092 m，U35 右跟回到起始高度。U35→38→45 剑尖 Y 为 1.52110→1.15593→0.74564 m。侧面一张易读成直刺，手部及俯视结合轨迹可辨为横向掠过后降锋。U38 靶距 0.022387 m，U40 已增至 0.274896 m。U40 骨盆平移最大 0.728 m，末帧回位。未把靶距当作人体表面距离。

**轻微文字误差。** 审读时原作观察标 F109 回跳、F111 回位。实机反证图显示 F109 4710 ms 仍低身留锋，F110 4750 ms 已返位，F111 保持。建议按此修订，U63 撤脚是排练设计。U45 可称受方后让，彩色闪白早于该帧。

**电影美术未审。** 已看 g01 Wide U2、26、38。雪地轴向及一敌一剑明确，U26 抬膝和后引剑比替身更大，U38 单图像直刺。补同版余势、回位和五视点后再判断轨迹及连续性。Web 未审，用户未确认。

- cinema/g01/Wide_0002.png SHA-256 00d8172880849a40a2427b5efa5f13f7357f7cbf63ee3f7636c7dc41560842da
- cinema/g01/Wide_0026.png SHA-256 877a49d054d28e21279d613c145d40d0d24b6299bffb53fdbf13ad31d6d4f2f8
- cinema/g01/Wide_0038.png SHA-256 d3dea3e9a62412898b1f504cbbe9aa654fc627f60efbc80215bc78fa58493c30

## k2002 后园接剑 · c1_k2002_cuts05_r1

结论 k2002 cuts05 动作=通过 美术=未审

- 正本 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/actions/k2002_后园接剑/Unity/cuts05
- k2002_cuts05_Unity.zip SHA-256 e4c8343ec6cc6d16685a21b61579c81c481407b673177e35b78db156b832bf99
- SHA256SUMS SHA-256 dae25ac42c6ed71977d10f4793eca5b0a4f771f602f380d87cf541fc66de7d7a，88 项逐项核验相符。
- 冻结文件 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance/reviews/duel128/k2002_cuts05/冻结.md，SHA-256 e981caecc15ee10f2b6f3a1943c9d34d692b37857976e48d1c064a8759fffc50
- duel128_guard/frames.dat · PID 53308 · SHA-256 0145c58bbe3b1c0829b2d4336a0e71ab90db4925156ef3c7b4c3d1e8234b44c9
- duel128_hold/frames.dat · PID 32488 · SHA-256 0145c58bbe3b1c0829b2d4336a0e71ab90db4925156ef3c7b4c3d1e8234b44c9
- duel128_open/frames.dat · PID 7288 · SHA-256 f89f6d8cb9b28e939cbbd84004763ff3b7cb339ab4523c92021b7a45dd12e2da
- k2002_Wide_Composite.mp4 SHA-256 572469033b51bec221179d123e225206cc0837aa467583b158e8a9ca2974c532
- k2002_Wide_White.mp4 SHA-256 8841764d9cd50a812b3988e0f70c83a7532d0436e933b1867a5ca7f47d15ad47

Unity 重开 rc=0，9 条驱动曲线，missing=0，coreOff=True。U42 试改偏移 0.01500007 m，复位误差 0。改靶后作用点偏移 0.08323108 m。四表字节相同，七图差异见下文。彩色和灰白各 89 帧，U0–88，1.78 秒，全段双速读完。逐帧测量、图表原件及播放记录分别见 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance/reviews/duel128/k2002_cuts05/接触反证.tsv、实测逐像素.tsv、视频实播.jsonl。重开输出在 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance/runtime/blind_duel128_2002_cuts05/_internal/performance/renders/proof/k2002，日志在 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance/runtime/blind_duel128_2002.log。

**原作还原通过。** duel128_guard、duel128_hold 各看 F2096–2151，二者相同输入同一分支。92406 ms 先防御，92446 ms 敌起，F2116 92486 ms 已抬架。F2120–2121 弧光归敌剑，F2122 92886 ms 李仍掉 3，F2127 敌撤，F2128 李再架。duel128_open 单看 F2096–2183，首令是飞龙探云手。换取物后敌在 F2151 起势，F2157 95986 ms 白闪掉 53，F2163 回常姿。对照仅排除开局必挡，未把它认作第二个交付动作或据此推导固定伤害。

**替身动作和效果通过，工程可复用。** U11 是防御选择标记，U20 来敌踏入，U33 已托剑，U39 初搭、U42 相压、U45 腕肘退让、U51 后腿承力，U58 后敌抽离，U71–85 重回中线。无反砍或无伤护罩。工程将敌弧和掉血闪白简化为实体双剑和李让身，未复刻游戏反馈特效。用独立线段投影排除侧面假交叉。U38、39、42、45 的李方靶到来剑轴线距离依次约 14.070、2.231、0.001、0.037 mm。U42 靶在李剑 33.499%、来剑 68.801% 位置，距来剑尖 0.257874 m。U45 是开始让，不等于两锋完全分离。手部与俯视相符。

**重绘差异单列。** 标准 checkproof 在 Hand 图报错，未通过其自动容差。独立遍历七张 1920×1080 图，差异像素数与最大单通道差分别为 Hand 4/14、Hero 1/22、Side 3/8、Top 1/12、Wide Body 4/60、Wide Composite 4/60、Wide White 4/13。逐图共 21 个像素样本有差，坐标及新旧 RGB 存实测逐像素.tsv。已放大核刃边、发束、衣袖和鞋缘等孤立点。未改变手型、交点或人物位置。四表逐字节相同，保留自动比对异常，不将图签为字节一致。

**电影美术未审。** 已看 g01 Wide U42，来剑与防剑交点可读，李的左手垂在身侧，与预演护胸动作有别。建议补画时收回中线。未齐同版全程和五视点。Web 未审，用户未确认。

- cinema/g01/Wide_0042.png SHA-256 adb474e5bd160d4a59cd0bd222bb62e7a40d317f09d3380842fea623e7300bc0

## k2003 受击退身 · c1_k2003_cuts05_r1

结论 k2003 cuts05 动作=退回 美术=未审

- 正本 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/actions/k2003_受击退身/Unity/cuts05
- k2003_cuts05_Unity.zip SHA-256 1ead6aae86a9ed3ec59c835f7745fd0283c2d410469c09f57be1a012ebd11963
- SHA256SUMS SHA-256 56b3115e90a07d776f78921a2291e6e23ac2079afd8a7f35ec945fefc3288fac，73 项逐项核验相符。
- 冻结文件 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance/reviews/duel128/k2003_cuts05/冻结.md，SHA-256 6e0d8506c8062d102df58a10973124a31bac30c23594b45803a2e83eec05c08c
- strike128_a/frames.dat · PID 51700 · SHA-256 63e6007fb59adef401429a3acfc5ff6ed692112d848bbef56da92be13ec8aba6
- strike128_b/frames.dat · PID 15900 · SHA-256 63e6007fb59adef401429a3acfc5ff6ed692112d848bbef56da92be13ec8aba6
- blind_duel128_2003_spray/frames.dat · PID 66848 · SHA-256 63e6007fb59adef401429a3acfc5ff6ed692112d848bbef56da92be13ec8aba6
- k2003_Wide_Composite.mp4 SHA-256 8cee8c594dad9dfb7a5299f21349166e5b9e8bd2fc5e918644e576187b1cf305
- k2003_Wide_White.mp4 SHA-256 0be164d45f9268ba05585edd385fdedbe0f9db11f5d0bda4b043ba4a686a7b74

Unity 重开 rc=0，9 条驱动曲线，missing=0，coreOff=True。U38 试改偏移 0.004410041 m，复位误差 0。改靶后作用点偏移 0.02735683 m。七图和四表全部字节相同。彩色和灰白各 87 帧，U0–86，1.74 秒，全段双速读完。逐帧测量、图表原件及播放记录分别见 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance/reviews/duel128/k2003_cuts05/接触反证.tsv、实测比对.tsv、视频实播.jsonl。重开输出在 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance/runtime/blind_duel128_2003_cuts05/_internal/performance/renders/proof/k2003，日志在 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance/runtime/blind_duel128_2003.log。

**原作还原退回，受击者自身的后仰段可保留。** strike128_a、strike128_b 各看 F125–163。第一次仅沿用两份采集。见到作者“红色重物”说法后，新开 PID 66848，用同一只读存档副本和按键独立复玩。F132–155 共 24/24 刷新与 strike128_a 的 RGB 及毫秒一致。末尾剧情重置 rc=23。F139 已提臂，F142 6870 ms 敌持红坛仰饮，F143 6950 ms 红坛落在敌人身后，敌口前出现朝李上身的白色喷流。F144 7030 ms 李闪白、蓝 31，F145–148 后仰，F149 7230 ms 敌已离而李还未恢复，F150 再架。F160 是另一击。原片不能确认喷流成分或精确受力点。U29“铁器迫近”和短柄实体垫从上向下压臂会让人理解为器械砸中，原片不支持。U60“对手已撤”对位 F148 也偏早。

**替身动作和效果退回。** 李退身、右手仍持剑、重心向画右让、U45 上身倾仰、U50 骨盆后退约 0.216392 m、U68–83 再架，这一段单独有参考价值。整段因施力方错误和明显穿模不可整包用作动作参考。工程技术重开和编辑通过，接触设计退回。

**阻断证据。** 在该 ZIP 私有副本额外执行 test，关效果选 Body，Hand、Side、Top 各看 U32、33、34、35、37、38、39、40 共 24 张。手部近景 U34–35 可见腕带切入未变形的垫头。Delivery.cs 的 leftHand 是左腕位置。Exchange.cs 第 120 行椭球半轴 0.108、0.121、0.108 m，第 140 行测量靶跟随躯干，并非左前臂。U33 腕点至球心仅 0.099769 m，U34 为 0.069606 m，U35 肘腕轴至垫心 0.063761 m，均小于最短半轴。实测不是单一机位的遮挡。即使只看躯干靶，U36、37、38、39 靶距分别为 0.144557、0.120532、0.112416、0.120265 m，沿长轴的理想椭球 U37 已包住该点，U38 是最近采样，不能标首触。已保存软垫反证.tsv 和 scrub 三机位图。

**修订建议。** 保留李提架、后仰、退步、复架，调整陪练为口前短喷流或明确的非实体来势标记，红坛留在敌侧。按实机改来势与退场拍，独立标出接近、首次作用、闪白与后仰峰值。核对手腕净空及两版逐帧一致后送新版复审。本轮不签新版。

**电影美术未审。** 已看 g01 Wide U38，图中实体垫头压在李臂前，沿用当前错误来力。重做来势后再补同版全程和五视点。Web 未审，用户未确认。

- cinema/g01/Wide_0038.png SHA-256 2f75a8f810012fe6d74055879595ab88a4b83b1386d87edd60db740b1e417b19
- 补玩回执 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance/reviews/duel128/k2003_cuts05/独立补玩.md SHA-256 49adc68bd353908eadd7085397391b66015e1bc07d266c4ee6ff37d4c6470bb3
- 额外角度原图 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance/runtime/blind_duel128_2003_cuts05/_internal/performance/renders/scrub/k2003

独立审查者 duel128 · 2026-12-29T13:53:36.960936+00:00
