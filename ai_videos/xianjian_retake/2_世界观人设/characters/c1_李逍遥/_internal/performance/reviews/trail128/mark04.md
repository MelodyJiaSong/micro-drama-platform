---
worker_id: trail128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k1007_mark04_r2
status: complete
blockers: []
confidence: high
---

# 李逍遥 · mark04 复验

仅签天师符法、金蝉脱壳两个 mark04 版本的 Unity 替身动作、核心效果、双版和工程。两项上轮退回问题都已修复。电影美术本轮未审，未选定任何 G 版图组，Web 未审，用户未确认。没有为其他技能、演员身份或出片签字。

沿用本人 trail04 阶段一独立冻结记录。复核六份 frames.dat 及对应输入和事件的 SHA-256，将两份冻结笔记原样复制到本次目录。没有新开游戏。原轮两份 output.md 仍为 `6c6689cb358dcf35d32d13612ec05a4f500cb725926e6e6cc1383d1261af937f`。F 为原片刷新序号，@ 后为采集毫秒，U 从零起算，每帧 20 毫秒。重复时刻保留原次序，用同刻最后一次刷新核对映射。

角色根目录为 `ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥`。下文 W 为 `_internal/performance`，R 为 `W/reviews/trail128`。每项单独从 ZIP 解压到 W/runtime 私有目录，用 Unity 6000.7.1f1、NVIDIA RTX 5000 Ada Generation Laptop GPU 运行 check，输出 1920 宽重绘。按包内图逐个查看所有 angles、space 两层与 geometry 高位。由私有工程重绘的角度为 Hand、Hero、Side、Top 及 Wide 的 Body、Composite、White 三层，其余机位以原包成图和重开相机表核对。

每支 1920×1080、50 fps、无声的 MP4 均由 FFmpeg 按原速和四分之一速独立从头解码到末帧并提取画面。各自两次完整 RGB 数据摘要相同，逐帧时间戳连续，相邻 20 毫秒。目检覆盖原速关键拍和慢速问题窗口逐帧，未使用其他窗口或交互播放器。主机负载影响用时，不以墙钟判断片长。

## k1007 天师符法 · mark04

work_unit_id: c1_k1007_mark04_r2

结论 k1007 mark04 动作=通过 美术=未审

- 交付包 `skills/k1007_天师符法/Unity/mark04/k1007_mark04_Unity.zip`，ZIP SHA-256 `e5c3c07a2ad0930c3865699fcde105a072d52a820fc77364a8ba841cd0477f2c`
- SHA256SUMS SHA-256 `f289e38106b99d83d385fb3f77cec5af87a121ef51a49af6c7cd989a2828cf92`。实核 96 个清单项，全部匹配。
- 冻结文件 `R/k1007_mark04/冻结.md`，SHA-256 `3bbfdce5c4ecb43d0d431ddf1fa9f42b7eca79784832f99ccad4c7dae0254800`
- 原作技能 349。U0 对应 fu_base 的 4030 毫秒。全部 141 帧与冻结时钟映射一致。双版动作表逐字节一致。正式 Web 未审，用户未确认。

### 退回项复验

- **符纸穿肘已修。** 对照同一 U97，原版手肘穿出纸面中段。新版 Contact 近景两道边线及下半部朱笔完整，肘袖在右侧纸边之后，前臂沿外侧露出。FieldTop 与俯视角可读出纸和近位手臂之间的空隙。FieldThree 可辨竖纸、外环、两臂所处的不同纵深。灰白版有浅灰投影，但纸边、笔画没有被肘袖截断，彩色版同拍也看不到袖子穿出。
- **交叉核验。** 动作表 U60、97、99 的施术者根节点、受方参照点与上一版相同。符的源点由 (−0.970, 1.270, −0.440) 到 (−0.970, 1.270, −0.833) 米，沿 Z 负向挪了 0.393 米。Wide 相机未移动。可排除只靠换机位避开穿插。U97 改过的 Face 和 Contact 另看原分辨率，Face 能看清面向、平指和回收手，断环缺口未压脸。Contact 能同时看清纸面和近位前臂。
- **原作时序与对象通过。** fu_base、fu_win、probe128_ink 本段都是单体。原片 F110@4590、F115@4790、F126/127@5230 对 U28、38、60，依次上步、提手、伸臂并在近位显符。逐格对照两版 U59–103，U60–99 竖纸由黄转亮，断环扩开，末段出现错开的多层缺口。F142@5980 的末幅在 U97 与 U98 之间。U100 符环消失，U102–103 仅近位闪白，U118 收手，远位未被击中。原片近位 540→378、后位 540，fu_win 后续战胜属于另招。伤害数字按游戏界面处理，指节及字形不作原作逐笔认定。
- **双版和工程通过。** 首次私有开包时 Unity 的 MovedFromExtractor 在编译期抛出 System.OutOfMemoryException，退出码 6。未把这次当作通过。比过 ZIP 内全部 Assets 与私有目录，字节无差，随后在同一目录用独立日志重启。第二次完成 check，七张校准图全部与交付包逐字节一致，自动 checkproof 通过。无遗留动作阻断。

### 实播与私有工程

- `k1007_Wide_Composite.mp4`，SHA-256 `9753decf8f42bb093ff685ba34a15d4728b3894a7f140ea81e77248417249fd8`，原速和四分之一速各 141 帧，时长 2.82 秒，动作参考通过。

- `k1007_Wide_White.mp4`，SHA-256 `d7857ea1324be1e8342c21a4f00046c87ff526e25135b9141dbc60e54d04e4d4`，原速和四分之一速各 141 帧，时长 2.82 秒，动作参考通过。

- 私有目录 `W/runtime/blind_trail128_1007_mark04/C1Motion`，场景 `Assets/C1/LibraryC1/k1007/k1007.unity`，GUID `a549df3efbabed08116911a2807ba49a`。检查进程退出 0，实际用时 254.235 秒。重开记录 `runtime/blind_trail128_1007_mark04/_internal/performance/renders/proof/k1007/reopen.txt`，SHA-256 `a306f6f74a8bd6886d49ee51a250ae0926cf348de5df51e4557f4dfdfd00af3d`。
- 17 条曲线，U0..140，缺失 0，施受双方与衔接的手臂限幅、腿伸长均为 0。U97 编辑后变化 0.01500006 米，复位差 0。核心层关闭结果 True，衔接 184 样本。转向 42 度漂移 8.42937E-08 米，改作用点 0.2672867 米，姿态响应 0.1138416 米。运动、相机和衔接三表与交付包一致。

### 实机原片

| 原片 | 实机 PID | 全幅帧数 | F0 时间 → 首幅@时间 | 原片 SHA-256 |
| --- | --- | --- | --- | --- |
| fu_base/frames.dat | 69052 | 959 | 4550 → F110@4590 | 1757799f60a35efcffa90a28fa29ba2c5e2ddae7e02be25376884f7a3722184d |
| fu_win/frames.dat | 65056 | 580 | 4550 → F110@4590 | 351469c71a8f52743972f853691c01a00191d5a32d247ee03d827726e2ac2811 |
| probe128_ink/frames.dat | 27284 | 959 | 4550 → F110@4590 | 1757799f60a35efcffa90a28fa29ba2c5e2ddae7e02be25376884f7a3722184d |

<details>
<summary>本项图表、原始记录与检查证据 SHA-256</summary>

交付包内的角度、分层图及全部表。完整清单和 6 份游戏采集记录中属于本项的 3 份输入及事件摘要另见 binding.json。

| 包内路径 | SHA-256 |
| --- | --- |
| `Composite.tsv` | `fc814b5d6574eed2bc99aac85e9a43a1f4a9f77cbcc6db42b4f30f421f87a619` |
| `White.tsv` | `fc814b5d6574eed2bc99aac85e9a43a1f4a9f77cbcc6db42b4f30f421f87a619` |
| `angles/Back_Composite_0097.png` | `0ec2f32bb4d269d3bd75f2d46ba2f8532476515764fff1213877fb5e2ca145ad` |
| `angles/Contact_Composite_0097.png` | `db65fc9fbade396ade3de522c00c15edef8763a8ea7de64e586b55e90c98324a` |
| `angles/Face_Composite_0097.png` | `a82f633087f339381e09f46074485e428aa0afdd00c674f86785451935a14958` |
| `angles/Hand_Composite_0097.png` | `18a16ec3672c8451642744c8c74aa1adf8d6f4bebc48e63a4d411b3c5dc61739` |
| `angles/Hero_Body_0097.png` | `6441be4fbe0f21e773411edadebd7c3825694912a1b77b94c9a27cc2048d994a` |
| `angles/Hero_Composite_0097.png` | `c6fa996cb8e25aca9047cb7a9d9b1264bf3f06b5588bcf104f23cbaa4a72009d` |
| `angles/Hero_Core_0097.png` | `1d264bc859f35dc60ebe7e9edadeef6aed23554a926dd74742b070b4fe6caadf` |
| `angles/High_Composite_0097.png` | `4e862b2d3dcdca6b77e72a61ad47f5f78389d536172ee0f99c38c4b7e0cc6158` |
| `angles/Side_Composite_0097.png` | `6e85216e759b4f349852093f242528188ab4331c2a3c08140a60af78715a596a` |
| `angles/ThreeQuarter_Composite_0097.png` | `2c6bd86598ca2b1d25e8f806b0f04df38f8de9cdb30a2fc940a733de83abc1c5` |
| `angles/Top_Composite_0097.png` | `e78f802b499149b68aeb032ca8cac8083be31fdb0e67214852fc09b0dc18bd76` |
| `cameras.tsv` | `7dd7dc29f60142e140461e3285f2c5f98e7176ef464944369f4c430c0c9a7a7f` |
| `geometry/High_Composite_0097.png` | `4e862b2d3dcdca6b77e72a61ad47f5f78389d536172ee0f99c38c4b7e0cc6158` |
| `motion.tsv` | `f172b617e96c98b9155ab00a322c226c1da55f1fb7af4e3423d215afff89c6dc` |
| `reopen.txt` | `a306f6f74a8bd6886d49ee51a250ae0926cf348de5df51e4557f4dfdfd00af3d` |
| `sequence/Wide_Body_0007.png` | `c2808b73b2ea62a6d99abfd840a21e9d13db642347db90698cf0a81e7b215b22` |
| `sequence/Wide_Body_0043.png` | `48c8407cd2c7fc2d0234b14878de65056b21b590011e1efe08d334acb66eb657` |
| `sequence/Wide_Body_0059.png` | `ccd27f72e19a2526a35c93cae58e65fb9dc1c60b58ef05606f860b2aa7d0b84f` |
| `sequence/Wide_Body_0060.png` | `77c9b6420b67ab4958dfa1fc4cfe6510886b608d6a860a7f5c29b12ab6b2e6ac` |
| `sequence/Wide_Body_0065.png` | `ae46b180c43318c993fbbf905671998e6a997085cb10af5acf634365659b32a9` |
| `sequence/Wide_Body_0071.png` | `e96123100ea683f262d39fc9599a5b0ebe873c11a717c669eacbe924ba7c8d69` |
| `sequence/Wide_Body_0080.png` | `8924b793e4972b082e6f6aebe741af77cf1cbc89041549fe54bee830eb3e9bf6` |
| `sequence/Wide_Body_0087.png` | `533ceb74700e6de6d7c6cd32bcc1a35c1888ee348c6a043bee9c562154f45124` |
| `sequence/Wide_Body_0093.png` | `59ed69492f25e9dde1b56b9b01c11a849fa8806e3e03282f2cb215777947c970` |
| `sequence/Wide_Body_0097.png` | `3cb6dd89df317835dd78ab5695b6528a2f6a442acfc06de11f9d53df56a09e13` |
| `sequence/Wide_Body_0100.png` | `25fd4022a7fe50600dfa1a9a662b59357549d2ae270a82d4d6d2402aeb2fa478` |
| `sequence/Wide_Body_0102.png` | `4519e502c58ff750926d679ac904461a22159bc10924ef8c2478529a81609392` |
| `sequence/Wide_Body_0110.png` | `c9b9ded515f7bf6d79f9d7d45742fe3a693aeae6aea25a9aee11c2889a0c3bdb` |
| `sequence/Wide_Body_0118.png` | `6ee3be7f1f2871b1073636d2323d006525ba5d330be3eda81324a598eb021502` |
| `sequence/Wide_Body_0138.png` | `34b9bccbe85efc9a609b715c6d494359dcba355484235014e3b39501d9b65b24` |
| `sequence/Wide_Composite_0007.png` | `c2808b73b2ea62a6d99abfd840a21e9d13db642347db90698cf0a81e7b215b22` |
| `sequence/Wide_Composite_0043.png` | `48c8407cd2c7fc2d0234b14878de65056b21b590011e1efe08d334acb66eb657` |
| `sequence/Wide_Composite_0059.png` | `ccd27f72e19a2526a35c93cae58e65fb9dc1c60b58ef05606f860b2aa7d0b84f` |
| `sequence/Wide_Composite_0060.png` | `f013c2abedae5ed77e5db6b279758cc639f11a8aa907ed67b5bfaf86d67d902e` |
| `sequence/Wide_Composite_0065.png` | `2904d0798e1497109f9419eab9c6431bbae76ee5752d5f5ea93496c7494c1f20` |
| `sequence/Wide_Composite_0071.png` | `6b52475a86e3708055f86cd4070a516e66c07b4a5c255e21bfef5b4228364082` |
| `sequence/Wide_Composite_0080.png` | `f56bd0dba9773836d425fe4f2387b981411b85deca658b607d612dd3e91ddf42` |
| `sequence/Wide_Composite_0087.png` | `df1f0d3361e0bf0440959052c1f268a420c90a86c348d6a590414bc8520272b4` |
| `sequence/Wide_Composite_0093.png` | `e6bc596eb39799ae6f0f44515f22e20af6b64f1eabc208f41c8df93e75e233eb` |
| `sequence/Wide_Composite_0097.png` | `68054299fe8e68edd7be4f9ce4af184f639f4d4a438b2ce420e5fa77ce5c8727` |
| `sequence/Wide_Composite_0100.png` | `25fd4022a7fe50600dfa1a9a662b59357549d2ae270a82d4d6d2402aeb2fa478` |
| `sequence/Wide_Composite_0102.png` | `4519e502c58ff750926d679ac904461a22159bc10924ef8c2478529a81609392` |
| `sequence/Wide_Composite_0110.png` | `c9b9ded515f7bf6d79f9d7d45742fe3a693aeae6aea25a9aee11c2889a0c3bdb` |
| `sequence/Wide_Composite_0118.png` | `6ee3be7f1f2871b1073636d2323d006525ba5d330be3eda81324a598eb021502` |
| `sequence/Wide_Composite_0138.png` | `34b9bccbe85efc9a609b715c6d494359dcba355484235014e3b39501d9b65b24` |
| `sequence/Wide_Core_0007.png` | `c2808b73b2ea62a6d99abfd840a21e9d13db642347db90698cf0a81e7b215b22` |
| `sequence/Wide_Core_0043.png` | `48c8407cd2c7fc2d0234b14878de65056b21b590011e1efe08d334acb66eb657` |
| `sequence/Wide_Core_0059.png` | `ccd27f72e19a2526a35c93cae58e65fb9dc1c60b58ef05606f860b2aa7d0b84f` |
| `sequence/Wide_Core_0060.png` | `b2d7a478e7857044e70db840bc1ea06151aa75c5bce5c6e79e71292b42e0b4ed` |
| `sequence/Wide_Core_0065.png` | `a775145a3610bbe95c118b2adaea84c08072c6b08d40a2aca08f7af129c1148f` |
| `sequence/Wide_Core_0071.png` | `5a078948bb10b848659b6b93eb217508502ff305c59a1b6ad4c2ec514aded480` |
| `sequence/Wide_Core_0080.png` | `e2f420e26af290f1fd0ded2f5d2d16ca03caa434a18244de60d086d914eec26e` |
| `sequence/Wide_Core_0087.png` | `50df3eb67106330f114b983b01b0d082d8c6a0e792c23cf95846dfc491569e85` |
| `sequence/Wide_Core_0093.png` | `bb2b7880cf7b3c9e229c49cdd05da6c2d7d4b6a09980e4311488ca738c71f914` |
| `sequence/Wide_Core_0097.png` | `a6ce8c0aa8369d4fa0478fa9517864192ff5bd6ecfe13ccf75cfeb3f92e85084` |
| `sequence/Wide_Core_0100.png` | `25fd4022a7fe50600dfa1a9a662b59357549d2ae270a82d4d6d2402aeb2fa478` |
| `sequence/Wide_Core_0102.png` | `4519e502c58ff750926d679ac904461a22159bc10924ef8c2478529a81609392` |
| `sequence/Wide_Core_0110.png` | `c9b9ded515f7bf6d79f9d7d45742fe3a693aeae6aea25a9aee11c2889a0c3bdb` |
| `sequence/Wide_Core_0118.png` | `6ee3be7f1f2871b1073636d2323d006525ba5d330be3eda81324a598eb021502` |
| `sequence/Wide_Core_0138.png` | `34b9bccbe85efc9a609b715c6d494359dcba355484235014e3b39501d9b65b24` |
| `sequence/Wide_White_0007.png` | `ebd27d4436da34826d6c596e18b689cd65f24266b56c127989b7712ff8e4a081` |
| `sequence/Wide_White_0043.png` | `feb17144ff1448fd0c2e934fe65df0308ed548781d81db0a8e59c08ac025a832` |
| `sequence/Wide_White_0059.png` | `321983f8cca36793d5f88e8a4fbae3764e07a364918dffa8e3b959ca9bb42413` |
| `sequence/Wide_White_0060.png` | `c4c5c28af48e8d95172e009375870791a15a4dbda46c358e86d03ebc0af7d2a8` |
| `sequence/Wide_White_0065.png` | `c6366af61fa978ecfbad7a2f4f2a4d080b54633742116e571de9c44a68e94a13` |
| `sequence/Wide_White_0071.png` | `9b5a3532cf9b5578183d4cc7bc109e0d3a50a40cdf5108941a33e52503b90847` |
| `sequence/Wide_White_0080.png` | `94c7fa5026202abc8d90b8d9e924d5a9cdc481c9bd9de2608f83055d4e8a6cae` |
| `sequence/Wide_White_0087.png` | `efbfb057b6e6f12c1dc6625279cdc8570362c92dd5d6b3eb87a89bfde8eb1075` |
| `sequence/Wide_White_0093.png` | `2e6cc9f4e433ec88a423ff435de80d2af489d32d2184220b58a55ed0bb333df5` |
| `sequence/Wide_White_0097.png` | `ceaf0a4947f6fe160011b38f9f5a90cd305fdb76001ba031c8849c05a3f2eeb6` |
| `sequence/Wide_White_0100.png` | `940d624a6504fe583fbcbc9d6f9e2069129978250c2103c64c3a3ca7a4fd833d` |
| `sequence/Wide_White_0102.png` | `337f6be9abc3f511bfbd0df194f3322067163ef101a090a39a74a255a84fd2a0` |
| `sequence/Wide_White_0110.png` | `49be2b25d3c57c545ba02c813bf6a4b868dfb798960b4d42509ec9fd2d233f46` |
| `sequence/Wide_White_0118.png` | `d5ba679a55bd55046556ec168cc4be2279244ca2e404fe4a503c878bddbbaccc` |
| `sequence/Wide_White_0138.png` | `35c7db6ea4da262f74a66c72bdc37c3e17bbc31943c28c083cedf324f0e11b34` |
| `space/FieldBack_Composite_0097.png` | `24b04683c76d4119d22f15a48d85273c4aaa92072fc3f37bdaaadd0adfd239b5` |
| `space/FieldBack_White_0097.png` | `fe5f9a3a14e811440a9d9294b740face55440e733a7081e526bd6d5d96ad639f` |
| `space/FieldFront_Composite_0097.png` | `1de8deca5af9dac91e078808bdb1b6a83435195eb947c3142652678584acfdc3` |
| `space/FieldFront_White_0097.png` | `e6ac081dcf0a1fbc12848136f88b0fc918aafd6d8094da12b29616902b7d8386` |
| `space/FieldSide_Composite_0097.png` | `99657f117ba9a3107ba6d81bf6a5cf1f0e15a499dbd1150d72f12a4509d78beb` |
| `space/FieldSide_White_0097.png` | `0846898b147251b4af3f0398e7e7a348d52ba5c92f6c352dc500ddc8d48292ed` |
| `space/FieldThree_Composite_0097.png` | `b037072bffb41f87bb24f53ee68c5961a257c87bfcecde83cefec0dc58d4b7ef` |
| `space/FieldThree_White_0097.png` | `92a24c7a5e92bbdf63bb94eb9043dd33b4e9d29a4f52701a1776df0fae2f3a05` |
| `space/FieldTop_Composite_0097.png` | `f9528a840f2b6e3d5bd36b71afe0c2294b105989ad02b43ae3ec8a030b8dc80b` |
| `space/FieldTop_White_0097.png` | `60ee448252ee522fe9903c7c141dd48a04f6845725de16165bc096c62073acaf` |
| `transition.tsv` | `2e5d678c7fb2762396ae56e422f171033adeca262fa8300ee67d1b9770067849` |
| `一致性.tsv` | `0d74d270f951ae745834dbd3aba0853c6eaac32bfa26aabde75a464d782bd1db` |
| `双版复验.tsv` | `e415ddec9e254ce79c3ffe6dc108bfefedd966265f8dde2aa0ad90a5496a6b92` |
| `播放检查.tsv` | `c53060dbcbd5738c6b1740bedef2dd4198ee9d46d67e5797b1c6651a2b6dc66c` |
| `逐帧对照.tsv` | `f39b5221e63a1c86202a4ea1e86825bf51c942f4cedfb339cb1a83ce24600726` |
| `重开实测.txt` | `a306f6f74a8bd6886d49ee51a250ae0926cf348de5df51e4557f4dfdfd00af3d` |

本次私有重绘。完整像素坐标记录在 same.json。

| 文件 | 重绘 SHA-256 | 不同像素数 | 最大通道差 |
| --- | --- | --- | --- |
| `Hand_Composite_0097.png` | `18a16ec3672c8451642744c8c74aa1adf8d6f4bebc48e63a4d411b3c5dc61739` | 0 | 0 |
| `Hero_Composite_0097.png` | `c6fa996cb8e25aca9047cb7a9d9b1264bf3f06b5588bcf104f23cbaa4a72009d` | 0 | 0 |
| `Side_Composite_0097.png` | `6e85216e759b4f349852093f242528188ab4331c2a3c08140a60af78715a596a` | 0 | 0 |
| `Top_Composite_0097.png` | `e78f802b499149b68aeb032ca8cac8083be31fdb0e67214852fc09b0dc18bd76` | 0 | 0 |
| `Wide_Body_0097.png` | `3cb6dd89df317835dd78ab5695b6528a2f6a442acfc06de11f9d53df56a09e13` | 0 | 0 |
| `Wide_Composite_0097.png` | `68054299fe8e68edd7be4f9ce4af184f639f4d4a438b2ce420e5fa77ce5c8727` | 0 | 0 |
| `Wide_White_0097.png` | `ceaf0a4947f6fe160011b38f9f5a90cd305fdb76001ba031c8849c05a3f2eeb6` | 0 | 0 |

本轮证据根为 `R/k1007_mark04`，另列原表与运行日志。

| 文件 | SHA-256 |
| --- | --- |
| `angles.jpg` | `eaefeec625ddbd74119c2c59164e9507cfdc9f090084130785aa9fbd59c263f9` |
| `binding.json` | `26282ba7370e29f2fd6d218542d737b769db6333bf020898d773e578e996292e` |
| `Composite_100.png` | `965bc2b245b01db0e1825463a0fbf84d2fd65b230c7b7ff8412887be0b220e28` |
| `Composite_102.png` | `3aa26aab754233e6987e72d5e3b325bfcb4bd47f1187fe53c266dc072b3a54b4` |
| `Composite_60.png` | `fb1767d408ea7b4390999374fc4c64713d71b65cfc1476015e61b07d213a9884` |
| `Composite_97.png` | `3fd30c259b4d8ebe5256740362680384bca184dd574fa9074c152b6c176023e6` |
| `Composite_99.png` | `71a916135964985b45f8fccc0ded945a3cc2f52e94b4a619c3aa9551bd7b0865` |
| `Composite_quarter1.jpg` | `2c18115ed3867ccaa3272ed090ad6c8088b817e64c374808d073f1427f3d3206` |
| `Composite_quarter2.jpg` | `9354e060621ddd78b3957da4b25c487f9f738753bc573ab256271b70cb8fa994` |
| `Composite_real.jpg` | `648f9dc92e171bcf6a9619e6fbb573fb143906be19f34ed35bdce50cd961872f` |
| `launch.json` | `a5a03740c613c4cdd7d704325a7d5f6f32e7b2c4960bce4ba708da3cd6d74061` |
| `launch_b.json` | `0ca0ece39ef8119e677ea0cdac8b91db1e7856ef31ab6e208b16ce545c8eef57` |
| `media.json` | `2f34225d881f384ac129b7e2ebd402df60d698bd160471c5bffe8de4095f3492` |
| `reopen.jpg` | `a50a7965ebf29160778221db3b91fa795d1e636fe33f2374f6ad53aa2c507650` |
| `same.json` | `cf0863ec1f2ec66cd51577033924da8374ceeab3168d1d23b8ef681e125156e8` |
| `score.json` | `f5848a3b1c5a66646eff22f7e8b068c04331e9dde1f7fcfb475b64b4dc2210af` |
| `space.jpg` | `a207e001b12635ba096d9908507cbddb230aa4ef7c63178a1afac4782c537f36` |
| `timing.json` | `0fc1dede5020d77bbdda2cec3432d4120388ae600ad31477168fe5a160d38a99` |
| `trajectory.json` | `66c23e744a42500321b8e402c9dcf8b20db965e88a5b1c8bfa06664442dbcf8a` |
| `White_100.png` | `945fa145982a315f5ba082c2304b64e50fc46ef7a1c67eb960d9a34a05f0b97a` |
| `White_102.png` | `0fedd460983bfc84c27663988d1ad93f634425d293e9e1c05b87e89dd7f0d4f8` |
| `White_60.png` | `51123bb9bcf6766e95b657aa90b8a0ebb26a619da7af27c782019aef8b16df27` |
| `White_97.png` | `be52dc57ec334275699c4253f222b76d572369d8e66f314c126d740fb995ab86` |
| `White_99.png` | `5f5438127d07fbb5196e878fef47c4e3a8da1133e3694e892a4d7b14bc5b1ba5` |
| `White_quarter1.jpg` | `6d70c0b7664ae55370bb7c4c62e87312197d60d02ee46001481ebf8ba98f7ac5` |
| `White_quarter2.jpg` | `a87367ff0e3465b3fc3b02529a5f154f39417a7fc2f0a73a7101401e25546c5c` |
| `White_real.jpg` | `7868f71e7df12541a1762ab6d2638a051dbcbb5ad15b83398bcb9b41cd21d0df` |
| `冻结.md` | `3bbfdce5c4ecb43d0d431ddf1fa9f42b7eca79784832f99ccad4c7dae0254800` |
| `W/runtime/blind_trail128_1007_mark04.log` | `b5b74fbff7667eccf59a8c07cbfd63cada480f7f28bec14ee3054d9de1f26737` |
| `W/runtime/blind_trail128_1007_mark04_b.log` | `8cf1f45c53702ea51947f324a640df69d14df73afc456a77c45c0698ccd9f98e` |
| `../trail04/motion.tsv` | `a35ade0d0f8835c368bb103cb54be5d6cb524cd1ddc1b255c3716793ad285db4` |
| `../trail04/cameras.tsv` | `fa82dd3710b5735638dea98290b7ffd1dc3d7e2a166250f6778be8c03cb80861` |

</details>

## k1017 金蝉脱壳 · mark04

work_unit_id: c1_k1017_mark04_r2

结论 k1017 mark04 动作=通过 美术=未审

- 交付包 `skills/k1017_金蝉脱壳/Unity/mark04/k1017_mark04_Unity.zip`，ZIP SHA-256 `06064fad359ac80606212141533eb3c506e607bb6e6e4dc5cb237ec03115bc13`
- SHA256SUMS SHA-256 `9b47395bbfc92496edfe31f7887ccea763cc1c27c4aecd3fec7499c07aac3ef0`。实核 142 个清单项，全部匹配。
- 冻结文件 `R/k1017_mark04/冻结.md`，SHA-256 `e4ab20d4de6adca9062fefd28059ad7e83f4b8671e79626d22f55e1881550532`
- 原作技能 392。U0 对应 escape_base 的 2170 毫秒。全部 115 帧与冻结时钟映射一致。双版动作表逐字节一致。正式 Web 未审，用户未确认。

### 退回项复验

- **出画先后与方向已修。** escape_base、escape_replay、probe128_leave 三组均为李先从下缘退出，同伴后从右边离开。U28 上步、U38 举手，U57 短促送手为表演补全。U60 两人重心转向右下，U73 仍向着三敌，不转身、不发射攻击、不加受击特效。对手列阵保持到 U110 原片回地图的时间点。原片敌方 600、900、650 未掉血。
- **按轮廓核对。** 双版慢速逐格看 U80–95，另将原始无损 Body、Composite、White 的 U85–93 与同层 U99 空场对照。底边截取 x1370–1799、y995–1079，右缘 x1740–1919、y460–1009。比较 RGB 任一通道差至少 12 的像素，阴影和实体再用目检区分。对照图上排是底边，下排是右手和鞋尖所在区域。U86 对应原片 F123@3890，李底边只剩头顶。同伴在右侧可见。U88 对应 F124@3930，原片已无李，替身仍有发丝占底边最多 15 像素高，彩色 711 像素、灰白 763 像素，U89 归零。U90 对应 F125@3970，右边仍可见同伴指端与鞋。U91 剩鞋尖，U92 对应 F126@4010，仅有右沿极窄的残影，没有可辨认的身体，U93 差分归零。底边发丝多留 20 毫秒，不改变谁先走、从哪边走，列轻微差异。
- **交叉核验。** 新版主角根节点 U60 至 U88 从 (x=0.366, z=−0.528) 移至 (1.204, −3.571) 米，旧版 U88 为 (1.979, −2.189)。Wide 未换机位，方向变化来自表演路径。U73 改过的 Face、Hand、Contact 均按原尺寸核查。Face 不再被敌方腰背挡住，能读出两人朝向。Hand 看得到李的抬手和另一手的位置，背景同伴的拳与指端略有投影重叠，可配合 Face 判断。低位 Contact 可区分抬脚、落脚与同伴位置。FieldTop 与 FieldThree 可确认三敌和两名退场者的分组。替身同伴与敌方服装仍相近，朝向、位置及动作能区分，未作为正式造型放行。
- **双版和工程通过，保留机检例外。** 首次灰白视频核验遇 Python MemoryError，改用单线程解码后重新从头完整核过两速。Unity 本轮进程正常退出。自动 checkproof 首次报 Hand U73 三个像素不同，最大通道差 59。另将全部七张逐像素比对，共 28 个孤立差异像素，Top 字节一致。放大比对见 pixels.png，左侧为包内图，右侧为独立重绘，涉及发边、护腕、袖口、腰带、裤腿和鞋沿。未发现姿态、时序、取景或人物相对位置偏移。人工判断不阻断替身参考，自动图像比对仍记未通过。

### 实播与私有工程

- `k1017_Wide_Composite.mp4`，SHA-256 `5277bcacad4efa1a2b3dceda9730387f54592aeef3962d0619309bc3c004100f`，原速和四分之一速各 115 帧，时长 2.30 秒，动作参考通过。

- `k1017_Wide_White.mp4`，SHA-256 `a8061dc3ca20cff77daa15dd8cc0322ff271bbd8f39b8699823cb47782dab14f`，原速和四分之一速各 115 帧，时长 2.30 秒，动作参考通过。

- 私有目录 `W/runtime/blind_trail128_1017_mark04/C1Motion`，场景 `Assets/C1/LibraryC1/k1017/k1017.unity`，GUID `aa83d06216dedc716f24ea91c82ded20`。检查进程退出 0，实际用时 502.688 秒。重开记录 `runtime/blind_trail128_1017_mark04/_internal/performance/renders/proof/k1017/reopen.txt`，SHA-256 `86c82788ebde1433c93b72c3ba9a8b2ae358191517b324e7e4238a40588259f2`。
- 16 条曲线，U0..114，缺失 0，施受双方与衔接的手臂限幅、腿伸长均为 0。U43 编辑后变化 0.01416586 米，复位差 0。核心层关闭结果 True，衔接 184 样本。转向 42 度漂移 1.192093E-07 米，改作用点 0.2831961 米，姿态响应 0.1329635 米。运动、相机和衔接三表与交付包一致。

### 实机原片

| 原片 | 实机 PID | 全幅帧数 | F0 时间 → 首幅@时间 | 原片 SHA-256 |
| --- | --- | --- | --- | --- |
| escape_base/frames.dat | 63456 | 965 | 2690 → F95@2730 | e8f9eb7c83fbbd2fc8085b3f7aadc76d5e3d983bda037afe096cbc998d8de2bc |
| escape_replay/frames.dat | 56900 | 965 | 2690 → F95@2730 | e8f9eb7c83fbbd2fc8085b3f7aadc76d5e3d983bda037afe096cbc998d8de2bc |
| probe128_leave/frames.dat | 1808 | 965 | 2690 → F95@2730 | e8f9eb7c83fbbd2fc8085b3f7aadc76d5e3d983bda037afe096cbc998d8de2bc |

<details>
<summary>本项图表、原始记录与检查证据 SHA-256</summary>

交付包内的角度、分层图及全部表。完整清单和 6 份游戏采集记录中属于本项的 3 份输入及事件摘要另见 binding.json。

| 包内路径 | SHA-256 |
| --- | --- |
| `Composite.tsv` | `c77af1e7c75d2c475a3b76d30300a940bf10a9ba8e5416d043a2758b2686db25` |
| `White.tsv` | `c77af1e7c75d2c475a3b76d30300a940bf10a9ba8e5416d043a2758b2686db25` |
| `angles/Back_Composite_0073.png` | `396546e783959529d9c131c87fb4e8d1df8472b82f0b8f1726a78a89074ec0fa` |
| `angles/Contact_Composite_0073.png` | `1a3f723255c39b5e9d8fa1714ca5c1034e8eb816729b0a2abcde1e856a73ac1e` |
| `angles/Face_Composite_0073.png` | `7d39313effc1d4b920e5eb4c87e1ef2ffdafa1c6ad3210c581230b6dc0c17fd8` |
| `angles/Hand_Composite_0073.png` | `379659f410c885ccbc71bafaeaf151d823d9692afe0520d768ddef6250672091` |
| `angles/Hero_Body_0073.png` | `205554fd17ffc17409b92fda416ee201f01c5cadf9927aff69687295c0e7278c` |
| `angles/Hero_Composite_0073.png` | `205554fd17ffc17409b92fda416ee201f01c5cadf9927aff69687295c0e7278c` |
| `angles/Hero_Core_0073.png` | `205554fd17ffc17409b92fda416ee201f01c5cadf9927aff69687295c0e7278c` |
| `angles/High_Composite_0073.png` | `fb9275c84acefd0dca1114d558480f8aa3f402a977bd23a7e80368fae57e401b` |
| `angles/Side_Composite_0073.png` | `2b741ca522f9a2ddfdee89b472473105c19bd933fe1cd07e86ce0b1df39a3265` |
| `angles/ThreeQuarter_Composite_0073.png` | `5f125449a8ef77ef9888e88b78da77c90249277dfec6683994419bbbc5e1faf6` |
| `angles/Top_Composite_0073.png` | `91cfdea93ff56631cb570f1d9957a819c827d417d7173b2269bc86a1e6bb6770` |
| `cameras.tsv` | `588d06eef12ac947df13fd4b021482e4aed2c05b2a09f1de82b8ec48966f2908` |
| `geometry/High_Composite_0073.png` | `962e2c48683d82cbdaed23f4d657f3d1f99639b7b37c3f3da3e82662478e4939` |
| `motion.tsv` | `c173e267b2133a44fb92a8c02e92eb36a755dbf43128b1c954d9c4af521e4a4d` |
| `recheck/Hand_Composite_0073.png` | `5c53136cd1d49942d45c741802d39dc82ed24ec0d5f3a3fbfe59665573cdd4fc` |
| `recheck/Hero_Composite_0073.png` | `35087b9a95ba01c891b89f3aec9a11a810e8c1c35bdbaea5fa8bb4f9237a0e2b` |
| `recheck/Side_Composite_0073.png` | `c1fadd0b26f5c87eb851fa5216ac2055c2325aa0203d3720c3d600ee871cdbd5` |
| `recheck/Wide_Body_0073.png` | `c476ec5180ab105f400791976f7645b792590146a9d3ef8a508e5f2960bc361c` |
| `recheck/Wide_Composite_0073.png` | `c476ec5180ab105f400791976f7645b792590146a9d3ef8a508e5f2960bc361c` |
| `recheck/Wide_White_0073.png` | `976cb9e0403430ef58f3a8323a11dcb9df2a11c1f092de682c394a4c5d9d31dd` |
| `reopen.txt` | `86c82788ebde1433c93b72c3ba9a8b2ae358191517b324e7e4238a40588259f2` |
| `sequence/Wide_Body_0008.png` | `e28092c3f391f84500385f0b141898da24110ebe8c26984201f8c4c3e4cdd260` |
| `sequence/Wide_Body_0028.png` | `d34c68424a1a2762ac625bd5c45b06006231901dfc66b89f03b33d2e32823cea` |
| `sequence/Wide_Body_0043.png` | `916db28de6920c43b75c0d138cb25ea624b546d64a4a2be529a3c294dd8855b1` |
| `sequence/Wide_Body_0057.png` | `f7368d3487b4506dfd1a9311c608ecd7df9da57f4d472a36ce567147a040c879` |
| `sequence/Wide_Body_0060.png` | `f177a945df2ce27b86a735bc8fbb8c2b2e4d37a263cf59d90148e340d931ca32` |
| `sequence/Wide_Body_0065.png` | `6890e92015dec06f874d30f197b53b9d898c4f4ca9d16582066d0f71ca6f0303` |
| `sequence/Wide_Body_0069.png` | `6e222fa5520240974e0f26e9d8746af050b70916f6c495095c23a76ed63546a1` |
| `sequence/Wide_Body_0073.png` | `1856946c54a97801ff9b61e4bd92be8ffc1fb32d466a315f05a5487ba39c785b` |
| `sequence/Wide_Body_0080.png` | `24fe5ca913b029e7132d47dbabd061d233ff1e5db26c98659e1ae0bc75ef437d` |
| `sequence/Wide_Body_0081.png` | `e07c0a0fdaad33b38b628c7b914c6c904e286f6f3fa7f883a35630a868515f73` |
| `sequence/Wide_Body_0082.png` | `20dfb7a0fcf624486fe9e1b0aecc36d553a29c6a6cae3311585584f4d631c057` |
| `sequence/Wide_Body_0083.png` | `11ac446ab6f5bf57bac36dafacfa842878f1fa7a470e59713163da8115d388c2` |
| `sequence/Wide_Body_0084.png` | `77c4545d163d00906979598ef1a62ff1ab8811cc78cb65fe5ad6da4130525f92` |
| `sequence/Wide_Body_0085.png` | `f7c2e6e8fc4e313b115cdc1bac2a194a7fd2d70bce5eb6ab2286a2779530da97` |
| `sequence/Wide_Body_0086.png` | `739e57b474c61ed452a92a29e0ca7c66a7aa59a87e9ddf9662d42c86c4a26b4e` |
| `sequence/Wide_Body_0087.png` | `770f665bfbd5cc6fad862e2c3d98283fd41423113361e4d4362f247eac6f2819` |
| `sequence/Wide_Body_0088.png` | `b08de3150667c872dfdd08d20dbee96b912d83d6dfcf48d68af76c23331aa581` |
| `sequence/Wide_Body_0089.png` | `33fdba0b0e718e8b3366907e147d3e00ea2bcea2c1f679143e0b3975802ebb44` |
| `sequence/Wide_Body_0090.png` | `e822cedf8edd7bbb238ce23a356ed2b028891ae1128c84583dadcc2c5171a342` |
| `sequence/Wide_Body_0091.png` | `2b5d9246b51fc375b5f190e3629c0732e3b5e459695c21e2a27f50fd25728743` |
| `sequence/Wide_Body_0092.png` | `d31abfd84099a86bc1d9064b567f01c945712d99d3fb62269816211c07893bae` |
| `sequence/Wide_Body_0093.png` | `9fe5161f2fc4ffec5978425bf252635e08dadb007d0474a1e79fcf7dd369428b` |
| `sequence/Wide_Body_0094.png` | `5ab03aa3c3c2e832241c88955e97b20a82cb233005befe7ca58f86a1a6b3565f` |
| `sequence/Wide_Body_0099.png` | `6602fc8188c8e0a00a9f85f354d8a6cdac7821ad0ecb25b7048fcce96e2e3fb5` |
| `sequence/Wide_Body_0110.png` | `174a9c4ab38524c49bdad3baa7f7857eeee176969d5b3c893f9426786400c086` |
| `sequence/Wide_Composite_0008.png` | `e28092c3f391f84500385f0b141898da24110ebe8c26984201f8c4c3e4cdd260` |
| `sequence/Wide_Composite_0028.png` | `d34c68424a1a2762ac625bd5c45b06006231901dfc66b89f03b33d2e32823cea` |
| `sequence/Wide_Composite_0043.png` | `916db28de6920c43b75c0d138cb25ea624b546d64a4a2be529a3c294dd8855b1` |
| `sequence/Wide_Composite_0057.png` | `f7368d3487b4506dfd1a9311c608ecd7df9da57f4d472a36ce567147a040c879` |
| `sequence/Wide_Composite_0060.png` | `f177a945df2ce27b86a735bc8fbb8c2b2e4d37a263cf59d90148e340d931ca32` |
| `sequence/Wide_Composite_0065.png` | `6890e92015dec06f874d30f197b53b9d898c4f4ca9d16582066d0f71ca6f0303` |
| `sequence/Wide_Composite_0069.png` | `6e222fa5520240974e0f26e9d8746af050b70916f6c495095c23a76ed63546a1` |
| `sequence/Wide_Composite_0073.png` | `1856946c54a97801ff9b61e4bd92be8ffc1fb32d466a315f05a5487ba39c785b` |
| `sequence/Wide_Composite_0080.png` | `24fe5ca913b029e7132d47dbabd061d233ff1e5db26c98659e1ae0bc75ef437d` |
| `sequence/Wide_Composite_0081.png` | `e07c0a0fdaad33b38b628c7b914c6c904e286f6f3fa7f883a35630a868515f73` |
| `sequence/Wide_Composite_0082.png` | `20dfb7a0fcf624486fe9e1b0aecc36d553a29c6a6cae3311585584f4d631c057` |
| `sequence/Wide_Composite_0083.png` | `11ac446ab6f5bf57bac36dafacfa842878f1fa7a470e59713163da8115d388c2` |
| `sequence/Wide_Composite_0084.png` | `77c4545d163d00906979598ef1a62ff1ab8811cc78cb65fe5ad6da4130525f92` |
| `sequence/Wide_Composite_0085.png` | `f7c2e6e8fc4e313b115cdc1bac2a194a7fd2d70bce5eb6ab2286a2779530da97` |
| `sequence/Wide_Composite_0086.png` | `739e57b474c61ed452a92a29e0ca7c66a7aa59a87e9ddf9662d42c86c4a26b4e` |
| `sequence/Wide_Composite_0087.png` | `770f665bfbd5cc6fad862e2c3d98283fd41423113361e4d4362f247eac6f2819` |
| `sequence/Wide_Composite_0088.png` | `b08de3150667c872dfdd08d20dbee96b912d83d6dfcf48d68af76c23331aa581` |
| `sequence/Wide_Composite_0089.png` | `33fdba0b0e718e8b3366907e147d3e00ea2bcea2c1f679143e0b3975802ebb44` |
| `sequence/Wide_Composite_0090.png` | `e822cedf8edd7bbb238ce23a356ed2b028891ae1128c84583dadcc2c5171a342` |
| `sequence/Wide_Composite_0091.png` | `2b5d9246b51fc375b5f190e3629c0732e3b5e459695c21e2a27f50fd25728743` |
| `sequence/Wide_Composite_0092.png` | `d31abfd84099a86bc1d9064b567f01c945712d99d3fb62269816211c07893bae` |
| `sequence/Wide_Composite_0093.png` | `9fe5161f2fc4ffec5978425bf252635e08dadb007d0474a1e79fcf7dd369428b` |
| `sequence/Wide_Composite_0094.png` | `5ab03aa3c3c2e832241c88955e97b20a82cb233005befe7ca58f86a1a6b3565f` |
| `sequence/Wide_Composite_0099.png` | `6602fc8188c8e0a00a9f85f354d8a6cdac7821ad0ecb25b7048fcce96e2e3fb5` |
| `sequence/Wide_Composite_0110.png` | `174a9c4ab38524c49bdad3baa7f7857eeee176969d5b3c893f9426786400c086` |
| `sequence/Wide_Core_0008.png` | `e28092c3f391f84500385f0b141898da24110ebe8c26984201f8c4c3e4cdd260` |
| `sequence/Wide_Core_0028.png` | `d34c68424a1a2762ac625bd5c45b06006231901dfc66b89f03b33d2e32823cea` |
| `sequence/Wide_Core_0043.png` | `916db28de6920c43b75c0d138cb25ea624b546d64a4a2be529a3c294dd8855b1` |
| `sequence/Wide_Core_0057.png` | `f7368d3487b4506dfd1a9311c608ecd7df9da57f4d472a36ce567147a040c879` |
| `sequence/Wide_Core_0060.png` | `f177a945df2ce27b86a735bc8fbb8c2b2e4d37a263cf59d90148e340d931ca32` |
| `sequence/Wide_Core_0065.png` | `6890e92015dec06f874d30f197b53b9d898c4f4ca9d16582066d0f71ca6f0303` |
| `sequence/Wide_Core_0069.png` | `6e222fa5520240974e0f26e9d8746af050b70916f6c495095c23a76ed63546a1` |
| `sequence/Wide_Core_0073.png` | `1856946c54a97801ff9b61e4bd92be8ffc1fb32d466a315f05a5487ba39c785b` |
| `sequence/Wide_Core_0080.png` | `24fe5ca913b029e7132d47dbabd061d233ff1e5db26c98659e1ae0bc75ef437d` |
| `sequence/Wide_Core_0081.png` | `e07c0a0fdaad33b38b628c7b914c6c904e286f6f3fa7f883a35630a868515f73` |
| `sequence/Wide_Core_0082.png` | `20dfb7a0fcf624486fe9e1b0aecc36d553a29c6a6cae3311585584f4d631c057` |
| `sequence/Wide_Core_0083.png` | `11ac446ab6f5bf57bac36dafacfa842878f1fa7a470e59713163da8115d388c2` |
| `sequence/Wide_Core_0084.png` | `77c4545d163d00906979598ef1a62ff1ab8811cc78cb65fe5ad6da4130525f92` |
| `sequence/Wide_Core_0085.png` | `f7c2e6e8fc4e313b115cdc1bac2a194a7fd2d70bce5eb6ab2286a2779530da97` |
| `sequence/Wide_Core_0086.png` | `739e57b474c61ed452a92a29e0ca7c66a7aa59a87e9ddf9662d42c86c4a26b4e` |
| `sequence/Wide_Core_0087.png` | `770f665bfbd5cc6fad862e2c3d98283fd41423113361e4d4362f247eac6f2819` |
| `sequence/Wide_Core_0088.png` | `b08de3150667c872dfdd08d20dbee96b912d83d6dfcf48d68af76c23331aa581` |
| `sequence/Wide_Core_0089.png` | `33fdba0b0e718e8b3366907e147d3e00ea2bcea2c1f679143e0b3975802ebb44` |
| `sequence/Wide_Core_0090.png` | `e822cedf8edd7bbb238ce23a356ed2b028891ae1128c84583dadcc2c5171a342` |
| `sequence/Wide_Core_0091.png` | `2b5d9246b51fc375b5f190e3629c0732e3b5e459695c21e2a27f50fd25728743` |
| `sequence/Wide_Core_0092.png` | `d31abfd84099a86bc1d9064b567f01c945712d99d3fb62269816211c07893bae` |
| `sequence/Wide_Core_0093.png` | `9fe5161f2fc4ffec5978425bf252635e08dadb007d0474a1e79fcf7dd369428b` |
| `sequence/Wide_Core_0094.png` | `5ab03aa3c3c2e832241c88955e97b20a82cb233005befe7ca58f86a1a6b3565f` |
| `sequence/Wide_Core_0099.png` | `6602fc8188c8e0a00a9f85f354d8a6cdac7821ad0ecb25b7048fcce96e2e3fb5` |
| `sequence/Wide_Core_0110.png` | `174a9c4ab38524c49bdad3baa7f7857eeee176969d5b3c893f9426786400c086` |
| `sequence/Wide_White_0008.png` | `0af3f8246b358b0b27f9f5b058513ba05b442618bfd2c9c28d5c70696bea7373` |
| `sequence/Wide_White_0028.png` | `dccdc8744ebad694b9eee612346db706f70d7cec0a7cebb357f5b0910f464bb0` |
| `sequence/Wide_White_0043.png` | `46f85e816a32eb8330fce7b5188dcad20e1dfbb9cb1ca981b4f774087697adb8` |
| `sequence/Wide_White_0057.png` | `6afe9eef0f93846bd855b5cc27a5020e73a8a348f83806dfe19eab6ed5edad5f` |
| `sequence/Wide_White_0060.png` | `2be0ea9f2764e3cc75405084c4fccc61a3c029ec9489750a89db042fd941017c` |
| `sequence/Wide_White_0065.png` | `b3e2f200373a9306fb68c34ce205b11f01a87badcd7e7286ea38a345c64f0589` |
| `sequence/Wide_White_0069.png` | `69462d3608abcaeb2500d31be14272c13991341b90e2cfa5ca63b8312ba73c13` |
| `sequence/Wide_White_0073.png` | `6829150f31fada29cd270ab92d1f8a7815df7e97086bb1ff16f2dca0a9166e83` |
| `sequence/Wide_White_0080.png` | `662369c1afcb3f5832755a3f299cc26b7f5c9bb1558de40f83cfbf891ac0a799` |
| `sequence/Wide_White_0081.png` | `d9ea0e0b7095069ec6436fe28889b82f7ea5c3b6312df8823c62d2d31535f9f8` |
| `sequence/Wide_White_0082.png` | `47b34671a88968432810c94e7c6e4e7741af982e698efcd871333ea54cc4bb7d` |
| `sequence/Wide_White_0083.png` | `078e3daa3294b978302eb9eb43932e12c510b239998f9bfcd66b673d5c09e5b4` |
| `sequence/Wide_White_0084.png` | `f3ca1778f51e1f15a30079d22b87607daab091bd330dc9a7a4d48fd5d6e99b4c` |
| `sequence/Wide_White_0085.png` | `228202a35decebb7c1169011846c4a101e6d8e9b4a7a784a53962876dfe31865` |
| `sequence/Wide_White_0086.png` | `f58e445843100ed1729deeb5b7a13fe4c08970eeec55f8fd33d39588c661903b` |
| `sequence/Wide_White_0087.png` | `951b554533968f55de681a135be656537d3cfd56091f7e3d315b7af89e2a0cd1` |
| `sequence/Wide_White_0088.png` | `7868db336f813cdc9c2ab6cc588dfe728612caa8f48afe0d5d1f5590d40ee020` |
| `sequence/Wide_White_0089.png` | `13c7b117f4a5c0ac75a1ea480a8130c057908505cbe8739e667e08b73ced44b3` |
| `sequence/Wide_White_0090.png` | `cc2c8fe079f83f51f5d34ccd58f799ad9d390bae4fc9eea72705f11d29b1b258` |
| `sequence/Wide_White_0091.png` | `a94610d99cc3dc97155856875eb9d6c9485c26dadc8801b06b78058fc8b43b42` |
| `sequence/Wide_White_0092.png` | `221df53decb644bcd964bd8f053c169cc48479825dbadfcddc23a1fd932d4e77` |
| `sequence/Wide_White_0093.png` | `5985e5d3dc7bd270df833f72f5f553b6906fe8f704a040312c6064043c62c008` |
| `sequence/Wide_White_0094.png` | `5da6fbad6748e56dc8d92696c97ae2953e8d4e6effccbb50b60cae08369df1e9` |
| `sequence/Wide_White_0099.png` | `4a1a91ce3b2f2f6c076b8142b3b184ba169c7fb0350b3bcc7aa8535c6261e5fe` |
| `sequence/Wide_White_0110.png` | `ef1650ff1d0ba6ce305d20a2021b4879d9e1e2649282af9408465ff502bf4ce8` |
| `space/FieldBack_Composite_0073.png` | `69399d0b45f1137e71028b71d91583f258a018307776a6a4d223ae7720815382` |
| `space/FieldBack_White_0073.png` | `03c57a5bd1a83e9eb96d1806d3606b01dc75646ce1d02e3649e3474dc950649b` |
| `space/FieldFront_Composite_0073.png` | `00fc07fb5dfd2b96ddc5c14738184a869e23d863f89a628a59f82c8a6b69aeb4` |
| `space/FieldFront_White_0073.png` | `6117ef9f4aebd783cf5fb42a3c58d1779c72fab9482b5fcf41a511e37686245c` |
| `space/FieldSide_Composite_0073.png` | `a7f935e8f674b96ede7bae07372f185b659ec5c26d0e6591f283a8ad57e99d55` |
| `space/FieldSide_White_0073.png` | `43ba425e51df20203f178e78e2195bac6ff03305519ae0c67350d8b39f1c6932` |
| `space/FieldThree_Composite_0073.png` | `b41091412cff1a3b03156330b6b055620a92908193679115e0a211a2a7e343b0` |
| `space/FieldThree_White_0073.png` | `cf573570fe3a9ef4692c7d0f94d679582d306d9ea81937dbf335afa475ef224e` |
| `space/FieldTop_Composite_0073.png` | `8c52cd7ad21d6313cf3c76b2cef7c1ab32c0b9cd37751d96ee4ccbdc223756b7` |
| `space/FieldTop_White_0073.png` | `f8eacb2bc5eb06d0c8cba08e99f8d3c6458b496513e61db70e63664fc5087405` |
| `transition.tsv` | `5d3936c4694135024ddd87d13cba8e5068e434ba2557a3a4f6f6397c1cb19ac7` |
| `一致性.tsv` | `47a3330fa91cfbed7d2f994475c7c04465ad056868dea85de326c37fa10a3823` |
| `双版复验.tsv` | `f7436f9fd570f7048adbdee1286c1b689dcf978230720fa2aa5a70027fc2ca6f` |
| `播放检查.tsv` | `eb2ac2529167f7d0ad2cdbb095955f754a5043ec4bc1d762de1a744d860151a0` |
| `逐帧对照.tsv` | `736b151250c25c8643a437d541e179f7a14643cc129c579780ad3669dec0b1b2` |
| `重开实测.txt` | `86c82788ebde1433c93b72c3ba9a8b2ae358191517b324e7e4238a40588259f2` |

本次私有重绘。完整像素坐标记录在 same.json。

| 文件 | 重绘 SHA-256 | 不同像素数 | 最大通道差 |
| --- | --- | --- | --- |
| `Hand_Composite_0073.png` | `5c53136cd1d49942d45c741802d39dc82ed24ec0d5f3a3fbfe59665573cdd4fc` | 3 | 59 |
| `Hero_Composite_0073.png` | `35087b9a95ba01c891b89f3aec9a11a810e8c1c35bdbaea5fa8bb4f9237a0e2b` | 1 | 3 |
| `Side_Composite_0073.png` | `c1fadd0b26f5c87eb851fa5216ac2055c2325aa0203d3720c3d600ee871cdbd5` | 3 | 16 |
| `Top_Composite_0073.png` | `91cfdea93ff56631cb570f1d9957a819c827d417d7173b2269bc86a1e6bb6770` | 0 | 0 |
| `Wide_Body_0073.png` | `c476ec5180ab105f400791976f7645b792590146a9d3ef8a508e5f2960bc361c` | 7 | 34 |
| `Wide_Composite_0073.png` | `c476ec5180ab105f400791976f7645b792590146a9d3ef8a508e5f2960bc361c` | 7 | 34 |
| `Wide_White_0073.png` | `976cb9e0403430ef58f3a8323a11dcb9df2a11c1f092de682c394a4c5d9d31dd` | 7 | 14 |

本轮证据根为 `R/k1017_mark04`，另列原表与运行日志。

| 文件 | SHA-256 |
| --- | --- |
| `angles.jpg` | `db37d7c40b1c43c501e7d99cae8139b1fac45ab2d742eae5d7822a50291540f0` |
| `binding.json` | `e01b372a58c3abd6c2d84094e8fd84efe8db6912368b456d09f5e4079e3dd3b2` |
| `Composite_quarter.jpg` | `b2e0c92d270300b2818b3309de6a3e6abea1ce44ef2d380e4af2924dc9c666a5` |
| `Composite_real.jpg` | `344aea031e97052a6b3a34fec613def3e35c9c5af43e1bf03c42ec424120215a` |
| `edge.json` | `713608ecb8f29dfdb74471fdec92feba02288b46c9551fd876b4301b29e26a96` |
| `edge_Body.png` | `98efed78b037dacafec420ec905903f5f3c145b2d50c86217545ffcbd393e7df` |
| `edge_Composite.png` | `e17ddba5d60b8420ccc84bb0473e470c64388a8de83bd23d7d71cf526006a528` |
| `edge_White.png` | `4f761bf7fea316d6ba6f8a7bb14de1bdb0537945554f6dce29e92004f00e4bed` |
| `launch.json` | `9d5b3d473ab667218eacb7c70895db494a92cac22059c7703bd55e1cab7bf4d1` |
| `media.json` | `6e51f3f2a8933494a32b6931e8800e83da9e5db532be5c502c8c19e219f59758` |
| `pixels.png` | `242e9c6ae39958c8c5d679fc9bd8fc3b58ee943504d85289ee638ab4b765d9d6` |
| `reopen.jpg` | `9f6260711544540bb3aab31934225edcf22be08e0ec0d5e9fe2e4ff8904d0020` |
| `same.json` | `5898a6e97b8c6fdbce7a2a1d0015898ac68c0bc7c37d922970b74d809d33675c` |
| `score.json` | `8e0b896efa6e5b3932c1d029591cc2523e79a61cf1a416eead96404613aefe0c` |
| `space.jpg` | `912e65143a32689447f4f8dd765497eafd7010a6bfaf566bc05967d52c10e687` |
| `timing.json` | `cd66a8cd1cb9de44ab8f1ca9accc5201239f0585739172cc2e23174916f113a7` |
| `trajectory.json` | `49054c82ce68164b3b2a3179ca7b44f43991ce35b6e04bb20ed36990b5e08f95` |
| `White_quarter.jpg` | `4d3e431db6dbcca1b42f17150b2ce39167429290ba725a0845f8c6a0ebd54350` |
| `White_real.jpg` | `92ef76cbb5dfdcf9a89e0eff6175425bdc4fb04de97ed0c965647e5dc2328e5d` |
| `冻结.md` | `e4ab20d4de6adca9062fefd28059ad7e83f4b8671e79626d22f55e1881550532` |
| `W/runtime/blind_trail128_1017_mark04.log` | `fab6538114d02c4bf4650995697d429890069ed7ce2e5a9f3a6d2fcef4f42b5c` |
| `../trail04/motion.tsv` | `d635d7bb4f254b6803171343e0f14e144e72f581a3be9e6b69bcae49eb020e7f` |
| `../trail04/cameras.tsv` | `b8560fe62e9c7a30e90f6315ddfd97bb32e86c9b47a81c8b5d5110c0d23abd8b` |

</details>
