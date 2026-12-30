---
worker_id: floor128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k2006_toe12_r7
status: complete
blockers:
  - U41 至 U42 和 U54 至 U55 右掌突然换向，指尖与手腕反向跳动
confidence: high
---

# 李逍遥 · 退走未成 · toe12 独立复验

结论 k2006 toe12 动作=退回 美术=未审

**右袖与支撑腿已分开，旧版 43 组相交均消除。需局部重做右手掌的转向。** 下探和撑回时，演员的右肘和腕沿既定方向移动，手指却在一个采样间隔内向反方向甩动，下一帧又折回。这个现象在旧版也存在，此次换到背面和高机位并追踪指尖才确认。建议保留当前支点、双腿和右肩肘腕轨迹。

|分项|本轮判断|依据|
|---|---|---|
|原作及改编边界|通过|原地撤退失败，低身后返回，未转场、未加入攻击|
|主分支 main 的替身动作|退回|右掌两次突转影响连续排练和降速复用|
|支撑、四肢净空及收步|通过|重开实测、三角面复算与换机位一致|
|特效|通过|原作本拍无个人法术，裸动作与效果状态相符|
|工程开包、改参和衔接功能|通过|单项可独立重开，参数可改可复位，四种衔接采样正常|
|两片播放与同步|通过|彩色、灰白两片均完整播完，时间戳和逐帧采样相符|
|电影美术、真人身份、正式 Web、用户确认|未审|本轮工程动作复验，无新电影图签署|

## 右掌如何影响使用

**阻塞项仅在右掌的时间连续性。** 右臂应在低身时向后找平衡，再随身体回收。看[下探时的右手](k2006_toe12/右手复验2.png)和[起身时的右手](k2006_toe12/右手复验3.png)，每行同帧从左到右是 Back、FieldBack、High 和已交彩色 Wide 的原尺寸局部。U41 时指尖垂在腰封一侧，U42 一下扬到腰封上方。U54 手指仍向外，U55 即垂回。右手在前侧视图有时被身体遮住，高机位与全景能看到这两次反向折动。

|相邻帧|右掌轴转角|右腕高度变化|食指尖高度变化|
|---|---:|---:|---:|
|U40 → 41|12.52°|−35.68 mm|−18.95 mm|
|U41 → 42|54.81°|−32.57 mm|+94.81 mm|
|U42 → 43|11.29°|−27.56 mm|−55.97 mm|
|U53 → 54|5.95°|+34.54 mm|+59.70 mm|
|U54 → 55|49.22°|+41.49 mm|−74.91 mm|
|U55 → 56|12.64°|+44.84 mm|+25.46 mm|

相邻帧相隔 20 毫秒。两次主要跳变时，腕中心的三维步长约 52.47 与 59.84 毫米，食指尖步长约 121.70 与 106.59 毫米。这里量的是手掌长轴方向和食指末端，不是整个肘突然移位。U33 → 34 还转过 40.21°，大部分被身体挡住，见[前段](k2006_toe12/右手复验1.png)。腕带与掌根本有接缝，未以这处缝合交点定性手腕脱开。低身后背近景可见腰封内侧空隙、衣襟局部穿过裤料，作为替身服饰注记，不单独阻塞。

- **实测。** 高度取本人重开所得 motion.tsv 的 rightWristY 和 fingertipY。按 Limbs.cs 的掌面和指节重建，指向从腕侧掌根取到四指掌骨端，指尖按引擎的 0 号指末节 39 毫米标记计算。还原的指尖位置与 82 帧引擎表最大误差 0.0123 毫米。对照 toe11、toe12 的指尖相对手腕向量，最大差 0.0142 毫米，说明这段转向随旧版保留。见[右腕轨迹](k2006_toe12/右腕轨迹.tsv)及[右掌方向和指尖复核](k2006_toe12/右掌方向复核.tsv)。
- **成因。** Consequence.cs 第 225 行在前方加随 send 变化的竖向量，再向带微小上仰的后方做球面插值。0.72 × send + 0.05 过零时，两端方向穿过正反相对的位置，短弧换边。掌向又直接传给 Limbs.cs 的手掌旋转。由 k2006.anim 复算，主要换边在 U41.2506 与 U54.8603 附近。用 0.2 帧步幅计算，掌向仍会跨过约 61.65° 和 60.05°。见[换向复算](k2006_toe12/右掌换向.tsv)。小数帧为计算值，Unity 补拍和视频实测均为整数帧，播放器的 0.25 倍实播也不补帧。
- **建议。** 给右手从前、斜下到后方的一条连续转动路径，回收时平顺返回。可以在角色局部空间用连续角度控制掌向，避免两个接近反向的向量直接选择短弧。只改掌向与必要的手指跟随，复查 U32–37、40–43、53–56、64–65 的指尖轨迹和手与腰带的距离。切勿把修订扩成再次移动右膝或支撑脚。

## 袖腿与支点复验

1. **原交点逐组通过。** toe11 在 U48–53 的外袖、袖口和内袖与同侧大腿、膝布、小腿、绑带共 43 组相交。先以旧签摘要锁定旧表，再逐组复查。新表见[旧交点复核](k2006_toe12/旧交点复核.tsv)。U51 右大腿到外袖、内袖的最小表面距离约 29.17、45.16 毫米。右臂对右腿全段最近是 U50 外袖对大腿 13.54 毫米，U48–53 依次为 40.88、21.18、13.54、29.17、62.32、110.19 毫米。见[实测截面图](k2006_toe12/右袖与右腿最近点.png)和[82 帧最近点](k2006_toe12/右臂右腿净空.tsv)。
2. **复算边界。** 取私包 k2006.anim、Consequence.cs、Limbs.cs 和 Workshop.cs 的运动与网格定义，以实测关节重建双侧内外袖、腕带、手掌指节、裤管、膝布、绑带、靴面和鞋底。两臂及手对双腿、左右腿互比、同腿裤管及绑带对靴，共 59,368 组逐帧检查。先按包围盒排除，候选用边对三角形内部双向求交。另对右臂与右腿的非相交面比较点与面、边与边的距离。近轴点已到肩端，未沿用旧版轴间截面推断净空。重建的前臂、手组及腿组最低点对引擎 ground.tsv 最大差 0.0056 毫米。按原口径保留踝周缝合，未检出其余交点。见[逐帧结果](k2006_toe12/表面交叉.tsv)和[交点表](k2006_toe12/表面交点.tsv)。这些值只覆盖交付的 82 个采样时刻与所列部位。
3. **肩肘腕及左侧。** 与 toe11 同帧 limbs.tsv 比，只有右肘和右腕的坐标改变。右臂反算最大偏差 0.0131 毫米，右臂对右腿轴距最小 188.16 毫米，发生在 U50。左臂对左腿轴距最小 198.96 毫米，左肘对膝最小 206.75 毫米，均在 U54。左手组最低点 U45–51 距地 0.678 毫米，腕心这七帧的最大位移 31.21 毫米。右手组最低 480.02 毫米。按短撑判读，未推断整掌固定或实际受力。详见[左臂与膝](k2006_toe12/joint_check.tsv)、[右臂](k2006_toe12/右臂复算.tsv)和[投影与地面](k2006_toe12/measured.tsv)。
4. **双腿与鞋靴。** 每帧两腿先做 25 组配对，再扩到含绑带的 36 组。左踝与右膝在 U55 相隔 277.14 毫米，最近是 U58 的 217.39 毫米。收左脚时俯视投影靠近，三维表面仍分开。左右绑腿与同侧靴面交点最远在踝前 79.04 与 82.20 毫米，未到鞋头侧 105 毫米以外，未穿鞋底。U55 右膝方向与鞋头夹角 71.68°，U53→54 至 U56→57 的右膝位移依次 22.98、16.64、23.54、34.82 毫米。双腿交叉、交点及双靴表与上版逐字节一致。见[双腿净空图](k2006_toe12/双腿净空.png)、[双腿表](k2006_toe12/双腿交叉.tsv)、[鞋尖近景](k2006_toe12/右膝与靴尖.png)和[双靴表](k2006_toe12/双靴和小腿.tsv)。
5. **收步通过。** 右靴 U19–30、39–44、58–68 抬起，左靴 U32–37、51–56 抬起。82 帧至少一足在地。U37→38 提跟时右踝三维移 29.83 毫米，鞋尖只移 0.44 毫米。U45–57 右靴提跟角 66°，后跟高约 246.85 毫米，前端不移。U57 左靴先落，U58 右靴离地 8.815 毫米，U63 达 119 毫米，U69 再落。足部对照见[彩色版](k2006_toe12/foot_Composite.jpg)和[灰白版](k2006_toe12/foot_White.jpg)，橙线标 U45 的右靴前端，青线标当帧位置。

## 实机及工程使用

原冻结与六份旧签审计副本核对相符。两份既有实机采集 flee128_a 与 flee128_b 的 PID 为 61380、58612，采集记录结束码均为 23，原片、输入、事件和存档摘要分别与本人冻结一致。重解两份 F108–137 各 30 帧，原始数据相同，全幅表字节一致，另实播首遍摘片。原冻结中的 detail.png 位于 k2006_floor03。未新增游戏复玩。

F0 取 5630 毫秒的 player 0/5/0 指令。F123–125，5670、5710、5750 毫秒，李面朝左上向右下共退约 (+12,+6) 像素。F126 与 F127 在 5790 和 5950 毫秒，逃跑失败提示和李垂头低身同屏，F128 即 6070 毫秒已返原位。继续出手的是同伴，李未挨新打击，也未退出战场。原片分不清手别、膝的支撑深度与身后小直段。李的左掌短撑、右臂平衡与收步归位属于演员补演。工程以 flee128_a 定位，U23 到 U49 的宽景骨盆从 (999.78,557.97) 移到 (1210.85,812.69) 像素，U45、51 对应 F126、127，U58 回升，U66 已近站直，U74 横向复位，U81 与 U0 投影相同。原作与工程按节点对应，时长可伸缩。见[首遍全幅](k2006_toe12/flee128_a_全幅.png)及[实播摘片](k2006_toe12/replay.jpg)。

- **私有重开。** 逐项核对 79 项清单和 ZIP 后解压至新目录。仅用该副本依序启动一次 check 与两次 test，均返回 0。Unity 6000.7.1f1，NVIDIA RTX 5000 Ada Generation Laptop GPU。场景 Assets/C1/LibraryC1/k2006/k2006.unity，12 条曲线，缺失 0，U0–81 臂限位和腿伸长均为 0。关核心成功，Hero 的 Body、Core、Composite 相同，符合无个人法术的原作。U51 步长加 0.015 米，实测改变 0.01473872 米，复位差 0。转向 42°，目标漂移 0，接触点和姿态分别响应 0.04075279、0.06403651 米。无实际受方，不能据此认可攻击命中。
- **衔接和机位。** 日志记录 184 次衔接采样。Run、Sidestep、Guard、Clinch 四项各记 65 帧，臂限位和腿伸长均为 0，Sidestep 离地最小值仅有 −7.45×10⁻⁹ 米浮点尾差。这些是工程衔接功能，无独立剧情分支。六张重开表、U51 七张校准图与发布包逐字节相同。见[重开](k2006_toe12/proof.jpg)、[角度与效果层](k2006_toe12/angles.jpg)及[五向双版](k2006_toe12/space.jpg)。Contact、Side、Hand、ThreeQuarter 各补 24 帧 1280 宽 Body 图，见[下探](k2006_toe12/scrub1.jpg)、[短撑前](k2006_toe12/scrub2.jpg)、[最低位](k2006_toe12/scrub3.jpg)、[收脚](k2006_toe12/scrub4.jpg)、[落脚](k2006_toe12/scrub5.jpg)及[起身](k2006_toe12/scrub6.jpg)。为看清右掌另补 Back、FieldBack、High 各 14 帧 1920 宽 Body 图。
- **双版播放。** 独立 ffmpeg -re 进程离屏完整实播。两片均为 H.264、1920×1080、50 fps、82 帧、1.64 秒、无音轨。时间戳均自 0 到 1620 毫秒，每 20 毫秒一帧，两版采样表相同。灰白版在 960×540 解码中 RGB 最大通道差 0。双片并排缓冲 1 倍和 0.25 倍实耗 1.640947、6.566933 秒，最大调度误差 8.68、31.72 毫秒。目看[同期关键拍](k2006_toe12/clock.jpg)及 U38–65 的[彩色](k2006_toe12/color.jpg)与[灰白](k2006_toe12/white.jpg)各帧。未使用共享工程、其他窗口或外部服务。

## 凭据与 SHA-256

C 为 ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥，W 为 C/_internal/performance，R 为 W/reviews/floor128。发布件相对 C/actions/k2006_退走未成/Unity/toe12。私有副本位于 W/runtime/blind_floor128_2006_toe12，重开和补拍文件相对副本中的 _internal/performance/renders。

- flee128_a.mp4，PID 71944，返回 0，实播 2.5678 秒，SHA-256 10eb3816a7e69d80046b98e02851fef771754d167887384d92af13d93408cf30

- k2006_Wide_Composite.mp4，PID 50496，返回 0，实播 2.4361 秒，SHA-256 807ba9b39c90c31e172203d23f77e92465757327ac80c455bfb74a047dcd2aec

- k2006_Wide_White.mp4，PID 4600，返回 0，实播 2.3817 秒，SHA-256 aeaaeb1ae461acfd06606c44adff9d0322594dadb8fe91a557272396eb6c4c71

### 版本与实机

- k2006_toe12_Unity.zip SHA-256 9232e1e5fd9f59aabac694db5af671aa26758c1916a2b685debef316c65b614b
- SHA256SUMS SHA-256 cfe4513222c9d03b9b7dc1c6ca11a9f3e972c353387fc8790f25895405b05005
- R/k2006_toe12/冻结.md SHA-256 1c746a308e1e48f366c4193c2d351790132f944e2d04b28ebcdc4d79950abde8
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
- R/k2006_toe11/冻结.md SHA-256 1c746a308e1e48f366c4193c2d351790132f944e2d04b28ebcdc4d79950abde8
- R/k2006_toe11/表面交点.tsv SHA-256 1218fa636daaafc060921ba157dc2f14a4d3a6b325780fc119ac200c3b3b5ca3
- R/k2006_toe11/双靴和小腿.tsv SHA-256 c613cb4dbfd02426b9cda5c8127803c808af39a18251c9114c40f904185ccaba
- R/k2006_toe11/双腿交叉.tsv SHA-256 d95f0ffd45c9924dc1b99490e86e4695a03e3ec684cc723418cd6fe92867dc6e
- R/k2006_toe11/双腿交点.tsv SHA-256 40b2941f559383a7bcc7c6f7f271c0934147dc6692c62e43964d05aadc1e2034
- R/k2006_toe11/joint_check.tsv SHA-256 50f636408c6ed4ce497e22c9a1ff5bbd75fb9db64857c1b64de7fabaa40b92f3
- Unity/toe11/motion.tsv SHA-256 6b27f3a06b89e693ac0f626cb204e073e8208b61add7a43e1668e5ca777734f7
- Unity/toe11/limbs.tsv SHA-256 0c7dac98d8ed92ee9d90340127fdd86fda20ede0022e54041ec20ca5dbc33b8a
- C/actions/k2006_退走未成/k2006_退走未成.md SHA-256 394ac7c87cbf109b42cbc376908d0cbc61a1bb673a2f3dae6734232080f9022c
- C/actions/k2006_退走未成/ref/原作观察.md SHA-256 10139c15b76eae7a6c2f1783f3e5c1fd13dc4bc8c19d48bba9d1d08f8bccf782
- C/actions/k2006_退走未成/支撑核查.md SHA-256 d2e4c22aa4e43696b129bd010b7cba769aac3283c426eb81a0a7f147edfea1e5
- C/actions/k2006_退走未成/版本记录.md SHA-256 ce3c44f810d0eff4150cdf82e022e02f425886f794a170b52884e40f603170f1
- C/actions/k2006_退走未成/Unity/toe12/说明.md SHA-256 92db5147e6aff27c838ba197ecfa409687e1c6b1206666011e2868d99bad12b9

### 本版发布件

- angles/Back_Composite_0051.png SHA-256 a2492714424dd58965d809236b749d5e521c3a0cbc7f6b66789632a3f6977652
- angles/Contact_Composite_0051.png SHA-256 ac65019e49ec19d69fae5272d24265b2f1742d91226d1b0050c038e11140d4f5
- angles/Face_Composite_0051.png SHA-256 1fae55bc15babb336ad871db00b7f0188c85f5e73458e9ea98d7960d26e5750a
- angles/Hand_Composite_0051.png SHA-256 cedaf9a1918dd57fabb65c96a45261ac9cae086c2b796c61288f89f2380b6647
- angles/Hero_Body_0051.png SHA-256 9870b7c1b7def58c386cde9a2eb1a34ec98008e865ed87f3bb2957d9256d2d7f
- angles/Hero_Composite_0051.png SHA-256 9870b7c1b7def58c386cde9a2eb1a34ec98008e865ed87f3bb2957d9256d2d7f
- angles/Hero_Core_0051.png SHA-256 9870b7c1b7def58c386cde9a2eb1a34ec98008e865ed87f3bb2957d9256d2d7f
- angles/High_Composite_0051.png SHA-256 9283575327bd97e01b0f8a0d6a6fe03d1098c7f15f7de32e4e1eb1f7c7f9c8df
- angles/Side_Composite_0051.png SHA-256 40daeb593abfd5cb70779383108663817392e8c36f5080d5fbce35a553e76b75
- angles/ThreeQuarter_Composite_0051.png SHA-256 293debb5566d0aef3ef55b9df3c97c58fb70a9da5908c5d9a913e57bbbcddd01
- angles/Top_Composite_0051.png SHA-256 6d4aa4a4e79eaade0127e42c6685358e6a6151b26e3b72c63d24d47076322ca7
- cameras.tsv SHA-256 914176e9c1823f3c73203326d1ac9ebafbd66ee648a77a9b4e60182d2372317a
- Composite.tsv SHA-256 39ad393c032b4dace3b017cefc2dce80468c4dbbbee8261ed1d331d02a04459b
- contacts.tsv SHA-256 f756b784fd03f93b887ab034133fcbbb64af888cc055aa5455670f2e056be3ad
- geometry/High_Composite_0051.png SHA-256 9283575327bd97e01b0f8a0d6a6fe03d1098c7f15f7de32e4e1eb1f7c7f9c8df
- ground.tsv SHA-256 d4c3a972b87d8b7e6e35eaa0d681247bbab713f54d6020718b27b88252ed6884
- k2006_toe12_Unity.zip SHA-256 9232e1e5fd9f59aabac694db5af671aa26758c1916a2b685debef316c65b614b
- k2006_Wide_Composite.mp4 SHA-256 807ba9b39c90c31e172203d23f77e92465757327ac80c455bfb74a047dcd2aec
- k2006_Wide_White.mp4 SHA-256 aeaaeb1ae461acfd06606c44adff9d0322594dadb8fe91a557272396eb6c4c71
- limbs.tsv SHA-256 44709ce66cb7e3c76abd0cbacbe6a3a377460fc3c80d7387e658d245583a06e1
- motion.tsv SHA-256 b2a22b9b6a1392c1a98e3d60033584dc49faac7a48cc2b7c83de6d00c1c826e5
- reopen.txt SHA-256 632ee9b64f20379d9fcd3b60cd9ec26075d8f629f40dc4388f5fe8081a5f089b
- sequence/Wide_Body_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Body_0013.png SHA-256 7e800f9715740191fc2752efdbfe2b44973b3882840485d7f8c5d222aa97fbfa
- sequence/Wide_Body_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Body_0032.png SHA-256 0023888e9fed28cbd26bb7ad37c9ff3125bd16d1ee04207062cda8ab1e7bfe44
- sequence/Wide_Body_0039.png SHA-256 f8a8d8e2d6c40d8292afba25a244983861c60d335e4a7ddb587064078f97ff40
- sequence/Wide_Body_0045.png SHA-256 c8e7b71e6a432f86016a6e12db2ec19d3386ad1adc12ef3262098807fb11e75c
- sequence/Wide_Body_0051.png SHA-256 2db2bbadb997732668a7044a9eb295ca09cab56872608303a1d7fe87a5ae02b0
- sequence/Wide_Body_0058.png SHA-256 09b6b1620fe8a8b5342bc40c0fc8321af02c0d8f818ba0256150f3397cc645a0
- sequence/Wide_Body_0066.png SHA-256 e81d9fd91767c8e48c94fe393a4a2e5ab5babfe1650791a5ce4038b9638d6644
- sequence/Wide_Body_0074.png SHA-256 c65923cb1732ce698636e2965a56246e2428a1627fc57631c848329c0d0d841f
- sequence/Wide_Composite_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Composite_0013.png SHA-256 7e800f9715740191fc2752efdbfe2b44973b3882840485d7f8c5d222aa97fbfa
- sequence/Wide_Composite_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Composite_0032.png SHA-256 0023888e9fed28cbd26bb7ad37c9ff3125bd16d1ee04207062cda8ab1e7bfe44
- sequence/Wide_Composite_0039.png SHA-256 f8a8d8e2d6c40d8292afba25a244983861c60d335e4a7ddb587064078f97ff40
- sequence/Wide_Composite_0045.png SHA-256 c8e7b71e6a432f86016a6e12db2ec19d3386ad1adc12ef3262098807fb11e75c
- sequence/Wide_Composite_0051.png SHA-256 2db2bbadb997732668a7044a9eb295ca09cab56872608303a1d7fe87a5ae02b0
- sequence/Wide_Composite_0058.png SHA-256 09b6b1620fe8a8b5342bc40c0fc8321af02c0d8f818ba0256150f3397cc645a0
- sequence/Wide_Composite_0066.png SHA-256 e81d9fd91767c8e48c94fe393a4a2e5ab5babfe1650791a5ce4038b9638d6644
- sequence/Wide_Composite_0074.png SHA-256 c65923cb1732ce698636e2965a56246e2428a1627fc57631c848329c0d0d841f
- sequence/Wide_Core_0002.png SHA-256 a9f506e5cf5e513babaddf19aa39251adbc135b9a6cfa970427cd6c4ad333aa7
- sequence/Wide_Core_0013.png SHA-256 7e800f9715740191fc2752efdbfe2b44973b3882840485d7f8c5d222aa97fbfa
- sequence/Wide_Core_0023.png SHA-256 07a9351d84ac0f29d6b6551baf6c7e6f1068210c24af6c32624239fc07ec4338
- sequence/Wide_Core_0032.png SHA-256 0023888e9fed28cbd26bb7ad37c9ff3125bd16d1ee04207062cda8ab1e7bfe44
- sequence/Wide_Core_0039.png SHA-256 f8a8d8e2d6c40d8292afba25a244983861c60d335e4a7ddb587064078f97ff40
- sequence/Wide_Core_0045.png SHA-256 c8e7b71e6a432f86016a6e12db2ec19d3386ad1adc12ef3262098807fb11e75c
- sequence/Wide_Core_0051.png SHA-256 2db2bbadb997732668a7044a9eb295ca09cab56872608303a1d7fe87a5ae02b0
- sequence/Wide_Core_0058.png SHA-256 09b6b1620fe8a8b5342bc40c0fc8321af02c0d8f818ba0256150f3397cc645a0
- sequence/Wide_Core_0066.png SHA-256 e81d9fd91767c8e48c94fe393a4a2e5ab5babfe1650791a5ce4038b9638d6644
- sequence/Wide_Core_0074.png SHA-256 c65923cb1732ce698636e2965a56246e2428a1627fc57631c848329c0d0d841f
- sequence/Wide_White_0002.png SHA-256 0088bd94b92766f18fc7321e16117b16c71641442e6a2b34f05a1fa445f1ed2a
- sequence/Wide_White_0013.png SHA-256 e4e626f8165a55bd588f29c10027af7ffbf83005b2f1d5221938e087a2e63539
- sequence/Wide_White_0023.png SHA-256 8e4f42ea71a8917c4ba89ecfe817d1f22a7b34d9a1d76249dde1ee13077a7882
- sequence/Wide_White_0032.png SHA-256 0f45b5938e770ba3e38e437d60786bfcc015e828731fcfac9fa4f16024f5fcea
- sequence/Wide_White_0039.png SHA-256 0f80bf269f8803fedfff456f27a3366ebf19ba46ea14157407a827f434d123af
- sequence/Wide_White_0045.png SHA-256 0e99cfd02771be6e0a87a4369a4ba0a606c9dd70181960a26bac5f207411bd89
- sequence/Wide_White_0051.png SHA-256 fe8c8ee9e202ec0a3baeac9d9527d9492ad538c73172f971e2b790ed962b2f00
- sequence/Wide_White_0058.png SHA-256 b78b9d6cdb5a38fcd08d775f99812a0bed409017e4db220ee135b3053726c9e6
- sequence/Wide_White_0066.png SHA-256 10daedbfb8199ed80ed55a08860973edc9ea8f0c5948bedac51bd66bcf61f0b5
- sequence/Wide_White_0074.png SHA-256 8893a8fb52b416ca6db428bbc22e1a066e1245b5ddd708cb0ae17de975d6a253
- space/FieldBack_Composite_0051.png SHA-256 639688eac84b7b0c4051396ebcb3f44719e96c1d67fd48cc0bcdfaa6a8cfe7eb
- space/FieldBack_White_0051.png SHA-256 9795706cc29408ab2f8785cca3c30f49a1ff1ec16b4351928f56c4e17666ce9b
- space/FieldFront_Composite_0051.png SHA-256 f0fb8925842e7db66b5ffda64afd194efbb6bc8c6cd88c2935ef4add89be7e0a
- space/FieldFront_White_0051.png SHA-256 a2e675d8a79b94e9de6c0470bd229233cfca58c3ff0e2b107423c2b83d91f98c
- space/FieldSide_Composite_0051.png SHA-256 63a1c47b0ebd11da1ffe7e2e4f8eb1634b998646b1f419390a4905c37891b8d4
- space/FieldSide_White_0051.png SHA-256 eb6009d568ade0114633ca347bd1006904884b062d3f8e3f45776a66d52ba28a
- space/FieldThree_Composite_0051.png SHA-256 e52fdab6d9083306f875416fda9fb713793eb9c70d87f1370be7e79f08119f50
- space/FieldThree_White_0051.png SHA-256 3e69b726197ab2e8486556690a9b973bd379512d7f5399864e4cf4a93aa20856
- space/FieldTop_Composite_0051.png SHA-256 47f93f944121e00fade782436adb5aaf9378f923c53e6170bfed58486aa9e569
- space/FieldTop_White_0051.png SHA-256 a91d484681f96eda1d7defd875cc1c05d438140bb5451bb1e3237b16dabffad5
- transition.tsv SHA-256 d9816bf64bf3242637c32855df4d89ba8ef5b5dc6e8eecabad8eae6dc4c4d1cc
- White.tsv SHA-256 39ad393c032b4dace3b017cefc2dce80468c4dbbbee8261ed1d331d02a04459b
- 一致性.tsv SHA-256 9b59eb9079fb55fdbe222acd286da095363cc479fbd4a6e1b7a790f7b7ff0422
- 双版复验.tsv SHA-256 c7fa85b1eda9aa9fd01265f4470c55e0ae661eb81d3d8ff98cf270f3fe1ee63b
- 播放检查.tsv SHA-256 94f1187300ff5f9c33b367bc439c9734ebf7951135457a4dcf965e812d3f01dc
- 逐帧对照.tsv SHA-256 60bf12d969cacb0281d53849e710ef5b68eb2f9e1b212c70bd99ce52436ed626
- 重开实测.txt SHA-256 632ee9b64f20379d9fcd3b60cd9ec26075d8f629f40dc4388f5fe8081a5f089b

### 独立重开与运行

- W/runtime/blind_floor128_2006_toe12.log SHA-256 ee0419289c8a207014f43e27391aed2f963a1b3e79c9fcfb9dc1a0c859da839e
- W/runtime/blind_floor128_2006_toe12_scrub.log SHA-256 facc05af1ec27feeede1fd1c8f8d1bcf3117d00ebe89e2358341380c53fbaa2a
- W/runtime/blind_floor128_2006_toe12_wrist.log SHA-256 643c8d867c571d814f2f1255bc8daa90b39f871d95f6b00849435daa5e5c1c04
- Assets/C1/Consequence.cs SHA-256 adcf19ca77c8e533a0da3ab258adc2e745b3304b80c7605203059b9dc112059e
- Assets/C1/Limbs.cs SHA-256 9f396ff7e6f6ea4dc79e8f70cbf284da5f289b7c0364054ec3f0bf00efd72138
- Assets/C1/Workshop.cs SHA-256 b5e1e8df43533127fdc0ce26ebecf43302665e7d85b30298bfba95863df17696
- Assets/C1/Transition.cs SHA-256 4a3a075f8ac1989e5773c571eedf3aba6cad92f6c90697a9bfe60c08bbf5cbf5
- Assets/C1/LibraryC1/k2006/k2006.anim SHA-256 e4fc3fe7f4fb0e99796e98895d7a5428abf2797f3702d99b59bfe2d8cc6e4897
- Assets/C1/LibraryC1/k2006/k2006.asset SHA-256 fcad2c9cc7407516ec48227b5f7c3247d2bd7db9c8765025eb23c632824e6a44
- Assets/C1/LibraryC1/k2006/k2006.unity SHA-256 219a57adb4a841b3b644c9008ab601402286046b7eeaaa44a97c4038775e8b7d
- proof/k2006/reopen.txt SHA-256 632ee9b64f20379d9fcd3b60cd9ec26075d8f629f40dc4388f5fe8081a5f089b
- proof/k2006/motion.tsv SHA-256 b2a22b9b6a1392c1a98e3d60033584dc49faac7a48cc2b7c83de6d00c1c826e5
- proof/k2006/ground.tsv SHA-256 d4c3a972b87d8b7e6e35eaa0d681247bbab713f54d6020718b27b88252ed6884
- proof/k2006/contacts.tsv SHA-256 f756b784fd03f93b887ab034133fcbbb64af888cc055aa5455670f2e056be3ad
- proof/k2006/cameras.tsv SHA-256 914176e9c1823f3c73203326d1ac9ebafbd66ee648a77a9b4e60182d2372317a
- proof/k2006/transition.tsv SHA-256 d9816bf64bf3242637c32855df4d89ba8ef5b5dc6e8eecabad8eae6dc4c4d1cc
- proof/k2006/limbs.tsv SHA-256 44709ce66cb7e3c76abd0cbacbe6a3a377460fc3c80d7387e658d245583a06e1
- proof/k2006/reopen/Hand_Composite_0051.png SHA-256 cedaf9a1918dd57fabb65c96a45261ac9cae086c2b796c61288f89f2380b6647
- proof/k2006/reopen/Hero_Composite_0051.png SHA-256 9870b7c1b7def58c386cde9a2eb1a34ec98008e865ed87f3bb2957d9256d2d7f
- proof/k2006/reopen/Side_Composite_0051.png SHA-256 40daeb593abfd5cb70779383108663817392e8c36f5080d5fbce35a553e76b75
- proof/k2006/reopen/Top_Composite_0051.png SHA-256 6d4aa4a4e79eaade0127e42c6685358e6a6151b26e3b72c63d24d47076322ca7
- proof/k2006/reopen/Wide_Body_0051.png SHA-256 2db2bbadb997732668a7044a9eb295ca09cab56872608303a1d7fe87a5ae02b0
- proof/k2006/reopen/Wide_Composite_0051.png SHA-256 2db2bbadb997732668a7044a9eb295ca09cab56872608303a1d7fe87a5ae02b0
- proof/k2006/reopen/Wide_White_0051.png SHA-256 fe8c8ee9e202ec0a3baeac9d9527d9492ad538c73172f971e2b790ed962b2f00
- scrub/k2006/Contact_38.png SHA-256 da75e4fb31d78fab12da81adf42a58f681d97d5b428351dae27f4222d68aae66
- scrub/k2006/Contact_40.png SHA-256 de5019bddf2e829781d705959e2dead4edc836b3a536ca08486fbd0dc04d3210
- scrub/k2006/Contact_41.png SHA-256 bd2037232350dc99212e3cdd9b290b4064ac91cd85fffce2ead213fea22a1124
- scrub/k2006/Contact_42.png SHA-256 840047649eb1521a6ad30b0e56dfe5100874295fc423466b5fb9b0b17ebef344
- scrub/k2006/Contact_43.png SHA-256 54506ab572dc822af2ea485c1ff63fffe97bd89d2cb9aa4b488cd732212c5818
- scrub/k2006/Contact_45.png SHA-256 99a06ee8b9185cabeca5c6997e2a1e27fbcd0a7ffd9092715271372318c45954
- scrub/k2006/Contact_46.png SHA-256 ebb8d61039ab6121dbfeef054cfdf220150e791c54cd44280158a678897d5186
- scrub/k2006/Contact_47.png SHA-256 a9f74ae374734ae6411aa93719f3050203f0e733cdb4dd8bff2d5642ed7dad32
- scrub/k2006/Contact_48.png SHA-256 ef285cc6b56bf9c580f306068532ae35d69e08c10d25059ddc141b549e105b37
- scrub/k2006/Contact_49.png SHA-256 89e1ef0a809bf2bd19fa0c7604320cddef6a6a4185268ffd5eac49c56fc191c3
- scrub/k2006/Contact_50.png SHA-256 255328b4f104cdc010ebaf9f6451e4592b3cc5c67d97900354ed3555383ee9cb
- scrub/k2006/Contact_51.png SHA-256 4fe2cb1120a8a358c53e0a16a2878404c3fd9371491acf6d6130a60ec09976a3
- scrub/k2006/Contact_52.png SHA-256 3fee10db0998554a7729ac3b1bd6ea572aa787ab56561009e4f0905b43890042
- scrub/k2006/Contact_53.png SHA-256 a3e47777e3dd94a10d2dd3943f0cef7ee0d86b5ced35c7a31348bbdc4b134538
- scrub/k2006/Contact_54.png SHA-256 5643aa345418d00a7f300ecef40ee2c4342d9a3e38bcfd7850f0ced404531b91
- scrub/k2006/Contact_55.png SHA-256 21141fa234557f77565a58c9f9debed3a89de1fd2ad4e374af30f4714ad21da7
- scrub/k2006/Contact_56.png SHA-256 41b641d9d9041049e4e25d5603be29a018873a1bbd9daaa21c04f2d622362785
- scrub/k2006/Contact_57.png SHA-256 70c1fe207abe4bfb8fa5ba0979d15ed209ff54e048e9aef112970868f42f575a
- scrub/k2006/Contact_58.png SHA-256 85a4c17f85183d478a2d40d6b90729d72efb12ab6cdd89ece8e4973c4f1962d4
- scrub/k2006/Contact_59.png SHA-256 c2083a02931e8f0d8924b2ed0e634c7f75fba15bcc1ae83c55a31022abeba9e2
- scrub/k2006/Contact_60.png SHA-256 aed3a3c7b1fede9abb95b8c7b855b721289d148c014a0ae2b9378ff84978278c
- scrub/k2006/Contact_61.png SHA-256 45dab8370c12f34d13374dea6a91ff46dffcf7c319f70aa2d3a6e62f641249c0
- scrub/k2006/Contact_62.png SHA-256 992786efc8de738870a49a643dc2e23989999a5690a0897d34f58e854408356a
- scrub/k2006/Contact_63.png SHA-256 f4923321fef3c9796651c8faf273b258147e9198682b3b9bd4773a249bc83aa1
- scrub/k2006/Hand_38.png SHA-256 a9d0ae013e7be637112d201e67bd58071458dddb698859f557ed83a0810662b9
- scrub/k2006/Hand_40.png SHA-256 51e90ecba4f653531582b02c7b36bb741a627c845c1f7498aeca3318914b992a
- scrub/k2006/Hand_41.png SHA-256 4b95c4f902c2f83b09c961929ce68ca2f6a7c63b685b8600afc43442689771c4
- scrub/k2006/Hand_42.png SHA-256 e428ded64c3ee51590692705f8d2f5249cd8a8c737cd0f5230f10da1ef8c8aba
- scrub/k2006/Hand_43.png SHA-256 df9b847c2ece1426a6f1716a93413bcb4379940414440dccd28e3fd979b75803
- scrub/k2006/Hand_45.png SHA-256 53157b42704b604a7867da553ef360ee9b53280b000cc389089bf985ca59e755
- scrub/k2006/Hand_46.png SHA-256 6806315f93b02934a38255490e2c27e43d04225db52cb2ca6c72ee17a5a39bef
- scrub/k2006/Hand_47.png SHA-256 f0e4fe47be39314ea0c50a4d800440a1969bc2a13159897a055b9e701dbe9a6d
- scrub/k2006/Hand_48.png SHA-256 2bf32af07a33e2b0d1aeb08d4bd044df4677505bac1883bad9fc800feee91c2a
- scrub/k2006/Hand_49.png SHA-256 ab1793bd228d098eaadc76de075c5dc8e93aeeaf504a948074fa0e629401d7f2
- scrub/k2006/Hand_50.png SHA-256 26026787b640ee9ae8d5e79bcc8cdf25ed40261fb20051709e23bb3145b14fb8
- scrub/k2006/Hand_51.png SHA-256 bc934f13b24b2100cd44bfa46e47b1d97fcd228d5e0b9e7b1345a83a0f71dfa6
- scrub/k2006/Hand_52.png SHA-256 80d064abd0c57885cdd34c1ce16df36f3549c4d39aef72e1e224e49a9410fa50
- scrub/k2006/Hand_53.png SHA-256 667323a585e3b2bea5b4c9794a02252089a26fcdacde090e0518fa06e42a600d
- scrub/k2006/Hand_54.png SHA-256 993d9948a7b0594b20bf4609508edd1bb2f041f61131dae60134b0ce8edf332f
- scrub/k2006/Hand_55.png SHA-256 fc42093fc0fc8fa70973dda4f69ef3e1b341fe4d429e674c1eaeff82e989596a
- scrub/k2006/Hand_56.png SHA-256 9102a75a40bb74e20adc82e16c2658f0fa1fad7b5eb98a61d02b1dca7b40c6e0
- scrub/k2006/Hand_57.png SHA-256 a60ae44461baace2e4ccb02343d32eeeda86dd46fc25f38b94994da7e273078c
- scrub/k2006/Hand_58.png SHA-256 0a1f178452f0a8445c477edcbb2bbfb83d2562a77ebd50b796fda5b2c2075b37
- scrub/k2006/Hand_59.png SHA-256 d74c11f7aa3f3effa2daa2d5bc014d99d8ee2cf33f48c3fcd509729057c7299c
- scrub/k2006/Hand_60.png SHA-256 2eca8ed02d91626f1c478748aa0cad80c6a43c547ae705e2e168e06302b8af65
- scrub/k2006/Hand_61.png SHA-256 236e40a8f244c07ea8cb38fa992e44d5420d3ab7bc0721c23d2f979d3c7d1361
- scrub/k2006/Hand_62.png SHA-256 738bb198f64983caf08d4d5f5c715732d57278796ddfeb219c82314b15b24c7c
- scrub/k2006/Hand_63.png SHA-256 73ef37fd95f73ddc3905c51c2c40ba65c9ecaa10d56ba6b105e12ac8166b5478
- scrub/k2006/Side_38.png SHA-256 80802ec9d393bb3d1e945e1af9517a10c27a67bf781be0209aa108ae1ddd060c
- scrub/k2006/Side_40.png SHA-256 624082c7c41a9524dcc32405b515a89fdfac7cd8f0cadcd33f132209cd93cbcc
- scrub/k2006/Side_41.png SHA-256 b5d5e5183728bfc57f3e1934ef55571778d712e7c9cdda5748a0c6bb6dba610c
- scrub/k2006/Side_42.png SHA-256 5e883cb8844951019bcab6e56ff82653678055340be0a98bd1c2e00ab9aaaf2d
- scrub/k2006/Side_43.png SHA-256 7e1be63b2323a1b77bd5d86a7ee26c6fae69cb6f3f6d7de96799d5a2efae5561
- scrub/k2006/Side_45.png SHA-256 fcea1b26c2f6d444bbe921d7c69008ba9dd63e6f06663d061316f1c217ce4552
- scrub/k2006/Side_46.png SHA-256 ffa01c2b9b5f230d105f45f87e8029b7f2e6114c1b7d60bed007d454f2f2e271
- scrub/k2006/Side_47.png SHA-256 376f6580b3c35059b44d08cad6f0a802adf1fa11dcbb2485da34e64ae03e2cce
- scrub/k2006/Side_48.png SHA-256 2208b927a119cf3d00cb6f5786ccb95ec4a41e06d00b8ee1b883603682478b61
- scrub/k2006/Side_49.png SHA-256 91dc484f1ca390b10687caa7eb65750c715c4aebd86f627c6c46804139a13fac
- scrub/k2006/Side_50.png SHA-256 394961a3044f6db57d3a8f6c5dba9cd7020f2cbe9bfc0b3e691dd6a003171727
- scrub/k2006/Side_51.png SHA-256 b0bccb01cad2db63ccde041ecb16120b98fc29be79fbd43fcfe459a0cb9b09d5
- scrub/k2006/Side_52.png SHA-256 443425408d6db4e9d7028909a8543e273912397297b1d1afd4c5fa52dbee58bb
- scrub/k2006/Side_53.png SHA-256 ea2289c2d897a237cdac5a28c2aa035921942cab9a0c40255cd12fac4b8886a8
- scrub/k2006/Side_54.png SHA-256 6682c2714d0dbec78913c3f346da09e685040f0e884611a188ed2b5167306a44
- scrub/k2006/Side_55.png SHA-256 04adf87eab4d1c527ba5969f428890344d396a31dcfcddad6c42513e07f3b23e
- scrub/k2006/Side_56.png SHA-256 a49fa195e191ad757fade91ae45f263f944f4d1c19df363f6a3f792ca6ee5994
- scrub/k2006/Side_57.png SHA-256 dde8ff2e0777ab108032ab872d15dfc17c897c9e03186c8c623410baa8b95156
- scrub/k2006/Side_58.png SHA-256 cf6ea5893dbdd4e9411b092952bb2ea9e91f51c19a88d216ccb90f4c74fd3554
- scrub/k2006/Side_59.png SHA-256 61279e7a14f8a63fe6bb4e8e85c6b7c93d65993c5089e417a5c6cd9237656b7c
- scrub/k2006/Side_60.png SHA-256 356d38b8394c0625bc8bba20d0c004dad8b7297f80a4c3e0de79c108adf1a4d0
- scrub/k2006/Side_61.png SHA-256 b11b3f7357b4a05ed4d9a3bd3e62462a9d610429f40142b90c8c5bb52b9ef260
- scrub/k2006/Side_62.png SHA-256 ce28650be998d0e6423d7c7bf9331507feb9e35b0a22ebd449aeaed8d3aad407
- scrub/k2006/Side_63.png SHA-256 1ba974062d297524bfb8d5cc595f4b54e34ecbffd237b57cb19148c225adb576
- scrub/k2006/ThreeQuarter_38.png SHA-256 690b86b3d8252ef7099abedbd8dae0ade723aed59827436961ab3194f51fef6c
- scrub/k2006/ThreeQuarter_40.png SHA-256 650db54a3c7178c7194a893c04af2eb776008106d51e17a3ecd61279ac14da75
- scrub/k2006/ThreeQuarter_41.png SHA-256 a43809cc37a7fe358975491bca18fbeb6e998241659c903f5550bc9c18c94a00
- scrub/k2006/ThreeQuarter_42.png SHA-256 9d0a5e28b013e1154a10d0bd68806bb65cfd0df10c60999dde0fefa935e2a640
- scrub/k2006/ThreeQuarter_43.png SHA-256 d5b4a4952054f5c765a66d3fdc4f12460918f5f87094b1f359429b47dca5badb
- scrub/k2006/ThreeQuarter_45.png SHA-256 abe75bf3a58ed9e26f9908ef1a08b7affdfb227e4b2a6a99913e2153ececc293
- scrub/k2006/ThreeQuarter_46.png SHA-256 e9262c36fd0f037797cfaf5a4c6f40b71d4990ec7cb5ed3bb18081684d52815f
- scrub/k2006/ThreeQuarter_47.png SHA-256 2946516d73be6bfa86a98dbc6587a99c2359f01948890061e2bcb95e202cf1f1
- scrub/k2006/ThreeQuarter_48.png SHA-256 5caf82e535ff185fd7ec4e8b46240aa9944ddcac728b6d182a55cbc6ccc4d449
- scrub/k2006/ThreeQuarter_49.png SHA-256 586e65ae1db6972e82d3fccfcf57e229e63fa75fe6d666bc89e96b6ec8aabd0a
- scrub/k2006/ThreeQuarter_50.png SHA-256 f89fa00638979f80f7ce5e345d188e57a9b89017c836ac2885e69422886a72fa
- scrub/k2006/ThreeQuarter_51.png SHA-256 0876db6f27aef3330377c4e47e26243b7b5ce151d99f63425171b70777c8ed68
- scrub/k2006/ThreeQuarter_52.png SHA-256 11535771ce352ab65ea04ffe20e1d557d1950b0fc8582f89070f58a8c02a9034
- scrub/k2006/ThreeQuarter_53.png SHA-256 3de39b04a2595733e9148af36d025df49144b3bf98c1745a90de83936e5c3575
- scrub/k2006/ThreeQuarter_54.png SHA-256 13a529b50c7da76d71d780d6489a53436586302cb5dd13929de3945385004005
- scrub/k2006/ThreeQuarter_55.png SHA-256 df8277d65d963505152a4478d26b5ba8a7eab71cc760233abb6440a2bca7ab07
- scrub/k2006/ThreeQuarter_56.png SHA-256 cd197786a8a41bc84c997e6c0d34e1e27e752f374b0348ca5bb51753abe8e17b
- scrub/k2006/ThreeQuarter_57.png SHA-256 0c36ad05774610817f3da6666e033f70e5ab923c9ce6acd8b9497254228b17f7
- scrub/k2006/ThreeQuarter_58.png SHA-256 54442e03a5a19a10de58b5c40e1b5079ec0f3bbeef6e515b75c5e8c3a75d751d
- scrub/k2006/ThreeQuarter_59.png SHA-256 cad043e2d93186b2567c4b7f21bd9f040846c1849e7e2038d9b02a64b11da041
- scrub/k2006/ThreeQuarter_60.png SHA-256 616b9bb325892996e2bc57cd15ca748ffa7401040465ada1da3a9858341417ba
- scrub/k2006/ThreeQuarter_61.png SHA-256 c36dce0ae754a828398cd00e53e071597c43020f830ed673de47fcd34ede78d7
- scrub/k2006/ThreeQuarter_62.png SHA-256 3198c0c41accd9eb50e54dd1710a71399c15c11467894533e712db4f01783c76
- scrub/k2006/ThreeQuarter_63.png SHA-256 9962cf90a728686574d85191e4b31166e97290e549c0a620f6881f9632de5555
- wrist/k2006/Back_32.png SHA-256 493a4e951f9f84c75d09b35e580665d6856112d5e65e0c0293e17897864254b2
- wrist/k2006/Back_33.png SHA-256 3c9efb3742ed0ecfe04d27043f8c675a7d4283342826b08e9cb8a6674df6e4af
- wrist/k2006/Back_34.png SHA-256 c49903b856d5e8f5b13080bcd7b8772d32f11c0e8744a324b8388c38378b3368
- wrist/k2006/Back_35.png SHA-256 34e88ff3c5711b5f46af7845ebfe150bd53f1a37a72be186054c9d86bc1f4712
- wrist/k2006/Back_36.png SHA-256 530bbaea2da844332c6dc8a552023fa08b80effd498062234226d95df144d29c
- wrist/k2006/Back_37.png SHA-256 e7c967b3d19de0ee02230f567f511ffac65cbe05ae3daf211740ef8f7cf668a6
- wrist/k2006/Back_40.png SHA-256 1f138e646633f0aa8cfc1bb6f2b68f25fb55fae45961958c0e5f334711eaeacf
- wrist/k2006/Back_41.png SHA-256 c00407872b8d86bc9f8197c2a91085108c90ad2d3579906befbd3e79b6947d86
- wrist/k2006/Back_42.png SHA-256 c5f963dabd97da89536da9180bc81db78b728fa02227cabe2fa303aeea964f2c
- wrist/k2006/Back_43.png SHA-256 3d8e1d8133ffa08da21043685a63f3a2a5128a453c2e967cd71b501dfc6ec77d
- wrist/k2006/Back_53.png SHA-256 b16f6855d148b9d6dd3890657170989610d375ec3a07349fb841d1ba3e0dc8fb
- wrist/k2006/Back_54.png SHA-256 dcef37c31b99d6a633b2723490fec404c757cbfd1a5c3fac23519985f9f12820
- wrist/k2006/Back_55.png SHA-256 e418d5b40c9cf1044f93fad43b0a36ca6e9a7b8a441a79c16fd12704aec6ce80
- wrist/k2006/Back_56.png SHA-256 a97b9a7f328f622f3e22a5165d5550c30c01a8f24e02518e28457e6aaf72ed6d
- wrist/k2006/FieldBack_32.png SHA-256 798fac58689139e4d2573b1d81f06c427a9fb227466abcc019cef1ded70b780d
- wrist/k2006/FieldBack_33.png SHA-256 4809a3c6742d60e5db858356a457d60b9894967333b007980d72a72ca5bf9cd2
- wrist/k2006/FieldBack_34.png SHA-256 1a064eeb1ddf407741976071979caceb14e612d52d793ad5b55db4db1ac0ba65
- wrist/k2006/FieldBack_35.png SHA-256 80ca42b6e920203d56432333ba0a903c57176633598cf2ed0a9e4125af8ee3fb
- wrist/k2006/FieldBack_36.png SHA-256 d88a4bc975c4dc6e050da6a3c1e43aa3fd8723b3304dd1bb1bc15e2507c43f36
- wrist/k2006/FieldBack_37.png SHA-256 46e9eea68973be68a23874805f3b4abb24abcc9677d001a07674fb6f4861a21b
- wrist/k2006/FieldBack_40.png SHA-256 1bb12d3fe6efd1963267340359d534a7bd8d3a234f7ca4d285208ce902e8cfc9
- wrist/k2006/FieldBack_41.png SHA-256 1ca5ce1ece060e09f4d17abf66d4ab4766b1581b3cfc22bb1d99e9fa46aabcef
- wrist/k2006/FieldBack_42.png SHA-256 68e584e583989451d7c4bbf3e4b48f34c8f228a738ae4bef6c1e6247b3ffd5b3
- wrist/k2006/FieldBack_43.png SHA-256 63bfa813340889708129812cef24427e9e9b4bf3ca12b8676d749f41884149fc
- wrist/k2006/FieldBack_53.png SHA-256 272f7f51903b9f4ce4dc89457c54ad36df86409812464aa6af0469207adfd690
- wrist/k2006/FieldBack_54.png SHA-256 12211253c780e8cab1f660f31fdbe75fea3b17d90ba35147a2a77b499ee1109b
- wrist/k2006/FieldBack_55.png SHA-256 3bcd6785f4f57317811ddc24f317420eb44dd8a76ea1d74b826b7f8acb266108
- wrist/k2006/FieldBack_56.png SHA-256 c7e8e6cb08bfaa9b1e701c8c72312fe0fb5c5b05235e56076c4b4109124d0ef8
- wrist/k2006/High_32.png SHA-256 f1bc06a10daf43bf742a501163b8183b77335bba128528bab6fc59afa23c5fba
- wrist/k2006/High_33.png SHA-256 da22fa50ff3019ffc57d440e09b0f87244f162e0730961bbe9ef963b4200e03d
- wrist/k2006/High_34.png SHA-256 f54115bceb6e2605e81eb7b55d1a5576d75ce47370725869039f069ff16b0de9
- wrist/k2006/High_35.png SHA-256 2af0273aadade95e5ac62a75810fd51662dc283f3aaa962f6eb989cfcb3255f0
- wrist/k2006/High_36.png SHA-256 68a144f4eff265c659d58e29f11653a77ed7650230f3a38cef9fbb6b61966e97
- wrist/k2006/High_37.png SHA-256 7e1a9290fc79f5b845f1986189ff896877bcda2b1177e7547f170d75330055b4
- wrist/k2006/High_40.png SHA-256 0b275df4060bb7e9d09735275c2f41c9b0b7aa14eaf8dfe7f96cf5c5ea1d5407
- wrist/k2006/High_41.png SHA-256 b0f55d6adb3754409dee6c73b6eb4cfd8a39bd046eb91156fb6f29ddad259c7b
- wrist/k2006/High_42.png SHA-256 8d0edf602f8cc567e60815bc33e7472159f647af51eee2d12aa811adfef9f265
- wrist/k2006/High_43.png SHA-256 a366b03c2d65e23b8ce96b8ac9ac05808323757ff146f5d6a9ede836bf7d3426
- wrist/k2006/High_53.png SHA-256 a4223a4690dd93409a38350e0916bd06b987452f4b2c5fe2a111a80eb75b9c53
- wrist/k2006/High_54.png SHA-256 5eb9071f0a6384c2a4a1bb9512788cbf48cb7aeb41cbe2debbaa77a6ba7583c9
- wrist/k2006/High_55.png SHA-256 f1a46a7d9ad733c961ae2b6b9d5291b26696eee154369c0667ae498880d776c4
- wrist/k2006/High_56.png SHA-256 a6335cdbcd02e13bf8abf7675dc334a948f0343320cd5e6584a6ecfdf855f59b

### 独立复算与逐帧视图

- R/toe12_实播.py SHA-256 3888d8fda60d9b9ef1925145ea7b00bc56dc37621656050461e9e22fa735ffa1
- R/toe12_重开检验.py SHA-256 4989124ee8005c126cf233222c6bdc536addb2c11773de9224f8681462a01c54
- R/k2006_toe12/angles.jpg SHA-256 1cfd64813aa0d12859a832d0d23c90b31838fbc7dbbf9a22e4ce47148ad2e19b
- R/k2006_toe12/baseline.json SHA-256 ee890d1027da27b130c36ca3a373a50fa73d784dd97e9567a5f9e298ce247654
- R/k2006_toe12/check_run.json SHA-256 928baab233d5b0233fc198f4bdd71e6f21a326cd2703b6ec93963a853f624ec1
- R/k2006_toe12/clock.jpg SHA-256 3bc8edcb1a259efe1440b1b8d9ba48832bee458862e8beda9eec2dedf898c400
- R/k2006_toe12/color.jpg SHA-256 654d73a2cadad203589d90a9b2581ecc73aafd65eed7cf27bf8d768caa2353d4
- R/k2006_toe12/flee128_a_全幅.png SHA-256 44d52617baff9d3d5eb60d547127ea678028a08fc5c6bf98a06585132eb049d2
- R/k2006_toe12/flee128_b_全幅.png SHA-256 44d52617baff9d3d5eb60d547127ea678028a08fc5c6bf98a06585132eb049d2
- R/k2006_toe12/foot_Composite.jpg SHA-256 cbea585be2e3ae0ceca463555793bc278071aabb66a84fd58fc6a2ee75516824
- R/k2006_toe12/foot_White.jpg SHA-256 c119d1a4eb35f5471af6ccf709c5390330f8c665401f81e8a5a77f9e6e7d5c42
- R/k2006_toe12/joint_check.tsv SHA-256 50f636408c6ed4ce497e22c9a1ff5bbd75fb9db64857c1b64de7fabaa40b92f3
- R/k2006_toe12/measured.tsv SHA-256 db409aedff710b4d4c1b317623db018672d5a7478d93e649309045fae5b612df
- R/k2006_toe12/playback.json SHA-256 d9e75d65048beae1595b02c92e40a27cf764493102111bd2210f0fb44e87d3f3
- R/k2006_toe12/proof.jpg SHA-256 d4cf61ce04589f1ce174a6c6b10c2b16c1a92faad71681338a0cf612846a0591
- R/k2006_toe12/published_check.tsv SHA-256 50f636408c6ed4ce497e22c9a1ff5bbd75fb9db64857c1b64de7fabaa40b92f3
- R/k2006_toe12/replay.jpg SHA-256 b78f38309dd71f38b04c4b3b46e6fd2da07d51014c7cc07e4e250eb4119f5e6b
- R/k2006_toe12/scrub1.jpg SHA-256 e4ebaca695c60c046b7a190fe0dc6ca33f4a2dd95706e314527fdade0ae72883
- R/k2006_toe12/scrub2.jpg SHA-256 6d480ef42f353b56f79293c97ea06a1df46e66f74a994648afc2018750c83fd5
- R/k2006_toe12/scrub3.jpg SHA-256 935c1775ec8af8df0e0e859c8fed1ecdc81d948232dcfcf162307af11e512021
- R/k2006_toe12/scrub4.jpg SHA-256 bf19f8a9fceb90ac0919c655e286216167079ea08acccc3e4d02d1c22ec608b3
- R/k2006_toe12/scrub5.jpg SHA-256 4c47e8406bf83fcd56c72f57d6d814e273d64a9663c21e76c37ef46cb929bdb7
- R/k2006_toe12/scrub6.jpg SHA-256 cd8a593e2a8f6d534925ceae2065a24e02921d5c5073870f4145a1b271061653
- R/k2006_toe12/scrub_run.json SHA-256 a2a2769bd6ce02919550190a40536cb34f9d257adca6dee603dba8d2b335ff8c
- R/k2006_toe12/space.jpg SHA-256 7498c97faa4b7d61fcacce427e6599c23b10f2eec4ca78490e5efaab440f9d92
- R/k2006_toe12/toe12_重开检验.log SHA-256 d22c1a38264e09ad9057defb20237a750c31d64150ed7f85c5e289807036a5ae
- R/k2006_toe12/verified-unity.json SHA-256 067baf35da432b3cfa9c5791b417b3fc22fc44f4c8909a02a07f2e02898f8701
- R/k2006_toe12/white.jpg SHA-256 735e8a6f549af8c29bfaaaf7a1a1449211f86c82d4bf577b35af701a8e190bab
- R/k2006_toe12/wrist_run.json SHA-256 ae3cba03e1d93f3328c4b53b48923236754dfd42b4f6263b8b7483eae0739fa7
- R/k2006_toe12/双腿交叉.tsv SHA-256 d95f0ffd45c9924dc1b99490e86e4695a03e3ec684cc723418cd6fe92867dc6e
- R/k2006_toe12/双腿交点.tsv SHA-256 40b2941f559383a7bcc7c6f7f271c0934147dc6692c62e43964d05aadc1e2034
- R/k2006_toe12/双腿净空.png SHA-256 3863604c36057e50465638df4608f49fb45ab4cfb533f6680873276d14281118
- R/k2006_toe12/双靴和小腿.tsv SHA-256 c613cb4dbfd02426b9cda5c8127803c808af39a18251c9114c40f904185ccaba
- R/k2006_toe12/右手复验.log SHA-256 10f236a94f15f417004c1783c549e64d74598a0238adccc2ded3ec0efdd23362
- R/k2006_toe12/右手复验.py SHA-256 5984ce6715c285cc0d34a6130bf9e169815d0e6b3501758da0edda390ed9c140
- R/k2006_toe12/右手复验1.png SHA-256 2b9911dde6706fde9941dbe6f5a093eea9c6b9c2c7ca0b629434dec8da91f57c
- R/k2006_toe12/右手复验2.png SHA-256 fa85c782c42cec8949b3d06428482ee1486db364871aac60e6d38fe2170fa251
- R/k2006_toe12/右手复验3.png SHA-256 ac2dfd1a77fcfb647ad735aae4d2d938fce0646532d1dde9ad8aed406fbd1aed
- R/k2006_toe12/右掌换向.tsv SHA-256 a5de14d665f619c9d3e9d2df37ae0a2a15fe2bdb097a946f88bdf6f1099d84fa
- R/k2006_toe12/右掌方向复核.tsv SHA-256 222803d843ecff172e217a3d4057f753d2fbb2d8eb940b06062e0f328cc2b3b5
- R/k2006_toe12/右腕轨迹.log SHA-256 6d067e31cd4d9ac3e4631c4e90544795900176f5639e18304e06a0dac1638f53
- R/k2006_toe12/右腕轨迹.py SHA-256 f2ff43b5148a00a1658ab74df6a22dc9bd838c84d5dc39e8e8260c3a758b2d11
- R/k2006_toe12/右腕轨迹.tsv SHA-256 e43d8f822fd1d8e8c06013750b190c12e2d15c355be4131a829b50bf342449d6
- R/k2006_toe12/右膝与靴尖.png SHA-256 52a0dcb9e92bc51093c3e0fc49cf4513365d740925c94e8769cc745516f9d56d
- R/k2006_toe12/右臂右腿净空.tsv SHA-256 cffc1ac8ce039689773dfa20cb125072d2456330f4c0b1903cc29e27205d166e
- R/k2006_toe12/右臂复算.log SHA-256 b1cb7d9936011e3b1f949dcf1c332026d9aaf9e85cbdd529711f6070f9d3de78
- R/k2006_toe12/右臂复算.py SHA-256 f5e83ef8baaa65f8199cd04e7ed4d13754709eefc7500343e7d4ada4b1e99f75
- R/k2006_toe12/右臂复算.tsv SHA-256 d03e1ae26ae6c68800504c7f6606093abccf6b3a5b9b4f7fe98528828fd129d7
- R/k2006_toe12/右袖与右腿最近点.log SHA-256 10f236a94f15f417004c1783c549e64d74598a0238adccc2ded3ec0efdd23362
- R/k2006_toe12/右袖与右腿最近点.png SHA-256 f45b532cb803a8f090a0406d5047f9e14faaada5a21f19ec566a63b7d6a58080
- R/k2006_toe12/右袖与右腿最近点.py SHA-256 63d4c0901157e8f6b7b68df1245a80cc7b61e1bf154557f5562ea9188f9d7f8d
- R/k2006_toe12/复核双腿.log SHA-256 7880ff47174904647009e92775df042cf21e26da877118e17c7f681df58441a6
- R/k2006_toe12/复核双腿.py SHA-256 6c3aa650ff08048cf37b9c9b5d9b93981d65567669aa01b610d8aa4c261d045f
- R/k2006_toe12/复核右膝.log SHA-256 9a61ae801aa225d636fe7ae300cf5e98c386ed57c5b04793bf54cbf762fc8ab9
- R/k2006_toe12/复核右膝.py SHA-256 ff01f6dcf6acf4d661d28a2bedd3fb6dadc8d3fc51bb21f19e382a02ecea6ff2
- R/k2006_toe12/复核表面.log SHA-256 c20c4a96777b88160d6a902ad684e864cb1f423246b3f76fd3f376e879bc0018
- R/k2006_toe12/复核表面.py SHA-256 ea5afde12c0267678d7b58582b5ecabe2d215669da450a20bf4760a1f781ceb5
- R/k2006_toe12/复算左膝与左臂.log SHA-256 b109ca60f9ded132b5f97c6159226a4ee29ff14fba23f61538c0b9ba46adc23d
- R/k2006_toe12/复算左膝与左臂.py SHA-256 ed26763af98455367e003dd6031dd348d4ae60807ffccea51e1f07777cf90847
- R/k2006_toe12/指尖与掌向.log SHA-256 f76ca0b6917befa421ddb59129de390591582428d54e6310df612cdf86308352
- R/k2006_toe12/指尖与掌向.py SHA-256 30bd2da4ed1cfd86f3c088116abd8a1d3b8822583eb1505ec5f61b5515e81652
- R/k2006_toe12/支点图.log SHA-256 bbdcd2e2ea5b2b8cf975a5168490f132e4ea57b1e968c5700a5eddbb0a3e7e44
- R/k2006_toe12/支点图.py SHA-256 d478cbed08975dfb89c53d185f9e66bf869898f5c7df5d5867bbc78bf51c960b
- R/k2006_toe12/旧交点复核.tsv SHA-256 f183a14e1d751af8971700a08a7927921ed7ae717b0ac13f87d97c0e0d3489e4
- R/k2006_toe12/核对既有交点.log SHA-256 8a22acc070783c8876beadafe78e972c022fa72ea63cd9a2fab3376a5181f157
- R/k2006_toe12/核对既有交点.py SHA-256 ab5742f5fbfae11a571d438a778839b7aab2c43b1ad9c5d8fe5424a6c765010f
- R/k2006_toe12/表面交叉.tsv SHA-256 9bc487de1cd8827b365ae759c2e7083b263d2c0cec02885905446694e876d674
- R/k2006_toe12/表面交点.tsv SHA-256 200a39e8e9d9b3e51176f23914908b9970633f98b25dc0e296f52783d6d9be1b

独立签署 floor128，2026-12-29T22:56:02.585462+00:00。
