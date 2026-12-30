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

