---
worker_id: inn128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k2009_sleeve07_r3
status: complete
blockers: []
confidence: high
---

# 李逍遥 · 袖口修订独立复验

## k2009 抱臂比剑 · sleeve07

结论 k2009 sleeve07 动作=通过 美术=未审

本次只签 `c1_k2009_sleeve07_r3`。抱臂和撤臂时看得清上下两只手，右手从左肘下方抽出，再跨开亮相。前两轮指出的穿袖和翻肘都未再出现。结论限于李逍遥的 Unity 替身预演。电影图未送，未选入任何 G 图。正式 Web 由主会话核验，本人未审。用户未确认，未批准真人造型或正片。

|复核项目|结论|主要依据|
|---|---|---|
|原作时序和动作关系|通过|窄站抱臂，忽然岔步，一臂指向画左下，一臂举到耳边，架势留给下一句。|
|替身动作和特效|通过|双臂各有去路，右脚单次跨开，无剑、飞光、受击或对婶婶的攻击。|
|彩色导演版|通过|深色护腕与白袖分层稳定，右手一直在下，停住后解开。|
|中性白模版|通过|去掉色差仍能看出交叠次序、手指撤出、重心转移和落脚。|
|独立工程复用|通过|本人隔离重开与四角度补测均成功，改动可复位，跨句姿势对齐。|

### 原片与旧证据

先核验本人初审冻结、两轮签字及原始实机采集，再读本项作者资料和新版工程。`k2009_sleeve07/冻结.md` 沿用首轮原字节，故内部仍保留首轮编号。原全幅页和放大图仍在同级 `k2009_inn05`。上轮 `k2009_reply06/证据摘要.tsv` 列出的 163 件文件复核无差。旧签未改，仍适用于各自版本。

- 初审与上轮签字分别为 `579d925ea2271dc04fe8931d952bc383f28dc7e17e64236db182f4671f650d66` 和 `8eb2a990391625a0c4ac00eb7f41eccf7af5418c48125075ee9a50b0e1d4bf71`。两轮档案副本均与各自原签相同。上轮证据摘要为 `9d6e2a35be00696ea0712eaefdf864cf8b379de17e30650eed0194f9e712ddec`。
- 98 柔情版同一段新游戏路线，原盲审 A、B 的进程号为 57896、56668，上轮 C 为 41696，本人上轮独立复玩 `blind_inn128_2008_return02` 为 66648。本轮另核送审方实机 `inn128_d`，进程号 83364，`capture.json` 摘要 `e5f285261c6f03f3402d1fcf9b9a71c5641985fff27b999e7a8044e1961619ed`。本轮没有另开游戏进程。
- 五份 `frames.dat` 共用 SHA-256 `180f2a56efeb80058e3989b8bdddfe04e7f666a0f0e6c51dbb1274017cd91824`，`inputs.txt` 共用 `9d40e9c54961681357f59a21129d9489fad7e5cb4f64e2ea40ae9dac633b4d48`，`events.tsv` 共用 `9763a7078f4922ec2f34f8b81e0cb8e5ddcbd090679442e75bd912fe76399660`。D 与原冻结 F707–810 的全幅摘要及时间戳 104/104 一致。D 单独对照表和复玩图列在文末。

本人以 F733（31.212 秒）为 F0。F707–732 仍在听婶婶说话，F734（31.372 秒）白袖横在胸前、脚未分。F759 和 F760 同为 32.964 秒，一幅仍收臂，下一幅已岔步。F761（33.024 秒）起继续自夸，F809（35.092 秒）仍亮着架势。F810（35.192 秒）婶婶先扬器具，李逍遥尚未护头。原作读不出哪只手在上、手指数量与真实移动步数。新版以 U15、U27、U53–66、U103 分别接清对白、抱臂、解开跨步与末姿。片长压缩，U53–66 还原的是同一毫秒两幅姿势间的表演过程。手序、右脚跨出、右手并指和眼先走是表演补充。

### 双臂、落脚与反证

以左右各自的肘到腕为有限线段，从本人解包复算所得 `limbs.tsv` 逐帧求两段最近距离，同时看右腕到右指尖与对侧上臂、前臂的邻近处。轴线间距不等于袖料间距。解包模型 `Limbs.cs` 有约 74 毫米的软袖半径和近腕约 34 毫米的护腕半径，故再查近景的袖缘和指尖。

- U16–23 手从腰前向上收。右腕至指尖连线与左上臂、左前臂轴线在 U21 最接近，分别为 82.252、83.997 毫米。正面和侧面都能顺着右手看到指尖，手部近景有正常的前景遮挡，白袖外没有指头冒出。
- U27–47 松抱臂。U27 最近点为左肘端与右腕端，距离 133.942 毫米。上轮同帧只有 9.741 毫米。U27–50 的最低值由上轮 U49 的 2.773 提到 133.942 毫米。U48–51 本轮依次为 136.196、152.722、191.144、245.883 毫米，右腕先向下移，四指由袖底撤出。手部、正面、侧面和俯视互证，未见护腕进入白袖。**轻微表演备注**　停姿左手较张，正面读作松抱臂，侧面右指在肘下，不宜据此要求演员抓牢对侧上臂。此处符合逞强摆样子的表演，未阻断动作参考。
- U52–64 右脚离地，U57 最高 107 毫米，U65 落地。左跟位置整段不变，左脚全程着地。U61→62 左肘位移 11.293 毫米，未重现初版一帧翻到肩后的错误。整段单帧位移峰值左肘 63.347 毫米、右肘 41.796 毫米、左腕 72.047 毫米、右腕 78.973 毫米。U66–103 左手留在耳侧，右手朝画面左下，支撑不回收。

### 双版实播和跨句

两条送审 MP4 各经 ffprobe 检查，并以 FFmpeg 时钟原速和半速各完整解码一次。均为固定 Wide、1920×1080、50 帧每秒、104 帧、2.080 秒，无音轨。显示时间戳从 0 到 2060 毫秒、步长 20 毫秒。各自两种速度的 640×360 RGB 序列摘要相同。本人核看原速关键全景、半速逐帧上身、原分辨率交叉处裁片和双版交接。两版同段轨迹表逐字节相同。原速彩色首轮解码用时 5.233 秒，白模为 2.627 秒，受本机处理速度影响，不用墙钟耗时推断动作时长。

k2009 U103 接 k2010 `reply06` U0。核验下一段原包和本人上轮复算四表后，排除帧号和各段时钟，运动、关节、接触和地面表共 99 个值在导出精度内逐列相同。两版都看不到手、脚、肘或头部跳位。相机摘要一致，跨段 `actor_digits_cloth`、`point_contact` 的二进制浮点摘要有差别。解包的 `Pair.cs` 直接记录矩阵、顶点和坐标浮点数。两段解码画面逐通道平均绝对差彩色 0.276、白模 0.131（满量程 255），峰值分别为 60、44。保留差异，结论限于可见接姿和已测数值，不宣称两帧完全相同。不重签下一项。

### 独立开包和复用

核验 `Unity/sleeve07/SHA256SUMS` 列出的 79 项全部相符，另复核旧版清单 79 项及下句清单 86 项。实际解压到 `_internal/performance/runtime/blind_inn128_2009_r3/C1Motion`。Unity 6000.7.1f1 串行执行 `check` 和 `test`，退出码均为 0。打开了 `Assets/C1/LibraryC1/k2009/k2009.unity`。10 条曲线，没有缺失，完整复算 U0–103，6 张表、7 张 U66 校准图和 `reopen.txt` 均与同版交付件逐字节一致。核看手部、主视、侧面、俯视和 Wide 的 Body、Composite、White，另对照多机位、空间图和分层图。15 个机位记录齐全，关闭核心层后本动作仍成立。

U66 试改产生 0.0149999 米响应，恢复误差为 0。全程和转场采样的臂长限制、腿部超伸都是 0，最小衣摆余量 0.01126434 米。Run、Sidestep、Guard、Clinch 四种接法的首尾测试共 184 次采样。转向 42 度目标漂移 0。二次补测用同一隔离工程，在 U16、18–23、27、40、47–53、55、59、61、62、66、103 共 22 个时点，逐点检查 Hand、Face、Side、Top 的 Body 层，1536×864 共 88 张。个人运行记录和所有单图路径均已留档。

### 同版证据 · SHA-256

本人资料位于 `_internal/performance/reviews/inn128/k2009_sleeve07`。`证据摘要.tsv` 收录 283 份文件的仓库相对路径和完整 SHA-256，含实机输入与缓存原件、两轮旧签、作者包、独立重开和补测单图。以下单列签署文件及涉及图表。

|文件|SHA-256|
|---|---|
|`送审 k2009_sleeve07_Unity.zip`|`dc02411be7701d917e4f7ac7d4375d11363a99754f59d7f9e2522df805fffe42`|
|`送审 SHA256SUMS`|`b013b6b4848e097ac31bb5b3a457ba0c8e4ed04db98060db84463ad4afc5da83`|
|`本人 冻结.md`|`c6f240dbf9fdf1caed067aecd721035774d8266a4575080e2a79c6e346d3bff8`|
|`本人 原片AB.tsv`|`586104baaad658ed464b57f6d5125775a60d9910d8905dff8e0645dbd7ab90a2`|
|`本人 复玩对照.tsv`|`fbe7317d443340ab805d5b6bde17635dec605d6656f26822666508ecf79e47d6`|
|`本人 复玩.png`|`93167b7a2811314ea08d6f4174eb20a033cdc02cb48825c574ca8c7d05c03c38`|
|`送审 k2009_Wide_Composite.mp4`|`1d3732fe139eab99d6d62e86491da9f78b77e5fa48ce0d70d915948fa3d2cb70`|
|`送审 k2009_Wide_White.mp4`|`84633b99f6f46d977ddc57d40f449cbe0ff5f29211216b8946a17bea72d2862f`|
|`送审 Composite.tsv`|`742b0ab641343305ff89f899f972ce49b0fb8482ddb1a828e597c8c201ca9dd3`|
|`送审 White.tsv`|`742b0ab641343305ff89f899f972ce49b0fb8482ddb1a828e597c8c201ca9dd3`|
|`送审 逐帧对照.tsv`|`f3e6e45cb0fd1c14d2a089c8558308eb0e58d3af3d7f6152783d007e2295662b`|
|`复算 reopen.txt`|`304adc4e6c92105f3ca93fb4c00dce32548a1213be8024b5105e42664da57605`|
|`复算 cameras.tsv`|`e8628c8d096c972f93620f563f92ffec6914de9f102fd3a5edac139621621ce2`|
|`复算 contacts.tsv`|`325c2e42e7ddb98f0271e55aff8744112a5b4f669815052e6114e383005e0d6d`|
|`复算 ground.tsv`|`b26e21654a78600391a580a883782d8e5eec3d2dcc38c4b944c05a764253475a`|
|`复算 limbs.tsv`|`d2d51dc32952b18f44722fb8619a2657af68eddfbee0909123461dfdfbad4552`|
|`复算 motion.tsv`|`644b47b1ca1325dfe42e45b7e67204490815530877ae728f8e5ab14b39aca00c`|
|`复算 transition.tsv`|`ed2261325b5ca03b54c7ec8713d042527966f7d4458945a32e2a3081b8ab06db`|
|`运行 blind_inn128_2009_r3.log`|`63c7dd50b87e1c51e9352911cbcef049fbd8533714313c820096fb870cb1fe4a`|
|`运行 blind_inn128_2009_r3_sleeve.log`|`472a8c92ef274f4a0864ea706d9423e0f7ad822024784ca2dfc8a21acff347ab`|
|`本人 angles.png`|`63b1944ee66cd9b9d3e95641a41a2a4d5f46d618f57a36ab4510a1b931fb9f65`|
|`本人 Composite交叉.png`|`2e37f9690f76749e4061244becf419cb1eed68cae0e66a7aa10c00a4ef60c1c3`|
|`本人 Composite整段.png`|`0b266050b1aa21b185e8c352d82578de9ad802002b8fe06849de10982b7363ac`|
|`本人 Composite逐帧.png`|`b90e5739f2ae27e48eae0efc39f65f6512023bbd03c06eec3a66a76573fad275`|
|`本人 Face.png`|`7a119376f947fbe9482c9e7e61ce108371386a6b0a87acb508d9e617c488e995`|
|`本人 Face近景.png`|`50c94a699b94614ad0fdc73a1d3286a6dd895aba06bef51f215492089de0f6db`|
|`本人 geometry.png`|`0314786c2e4d0f2c9acdcfb6f66a5f4f834305e6e3c5e36ae416f212f782b6af`|
|`本人 Hand.png`|`9dbf758b349b97ef8f85b0b4aac1f9002ac0e6293acef4ead8a915c4d4247d41`|
|`本人 Hand近景.png`|`279d08eca1fcd8dc279419c8cc6c4fa31436cb324495ba1114bb25f55b200b8a`|
|`本人 reopen.png`|`6f855add6a03083c38bf025383edce8d8910888af9c02a4e2477f7e499bd6f53`|
|`本人 Side.png`|`825ecba29264040914008dfde8393049cc558a9ca549f5ac493a0bf528f92aec`|
|`本人 Side近景.png`|`067293a496447f0f207fd03641988e62c1ceb2679875b2ab27e114ec9c241aa1`|
|`本人 space.png`|`5dbcf387928813fb6ce442f910db7359792c76d89eff1ddd58fecdb12b2a4535`|
|`本人 Top.png`|`615ce7545dc679becec741bbf6036ebe4108d12c949f1a3c6cb08e6b8fe2e065`|
|`本人 Top近景.png`|`bc32a883297a200dd4d7c48b4d9882870b24321dbb509721f63bf2780d60f14e`|
|`本人 White交叉.png`|`1b7f61d149cce08b54c3f0f7be45347fc26db01c0fc0ab4e29ec8b929fbfbfe7`|
|`本人 White整段.png`|`f4886d5afc95ca8e635b7bb0681be3d805adb0d8babf0df699887e1a3d3a56ef`|
|`本人 White逐帧.png`|`00393f4a978a8e7dd15118f6edfe8d0c8fda36f18a81adbb17a963305a636b56`|
|`本人 交接.png`|`3cc73eef8522837987727d8ddea395c62bd58b2fb43cb28c3be7fff6a6ecc173`|
|`本人 交接像素.json`|`0521e96826405201be5bb36a2cbcc6333a083719dfd694646a0a24d3b64b4018`|
|`本人 前臂前后.tsv`|`3aebd1ccb1b8ce470335d8bda92427b42053261940122f668a01280bda045552`|
|`本人 实播.json`|`0283d420ca6dcf441fb1e607dee9ec51c4779f29887e2b616c16a3761fde7ea9`|
|`本人 手肘轨迹.tsv`|`7dcded7cf986cb4eed813dc50130c0c3c5ebd3bbb9643e89d3f9f5786df9c644`|
|`本人 补测.json`|`26264fce00c023d791496a3411e77c8a716b962500e7097662f13cedd7381ad6`|
|`本人 被审.json`|`8570ea2c93869918de96294f65a50087b05c5f205eb5c3cf8cae5c972086b7e6`|
|`本人 证据摘要.tsv`|`66f884861878401dd090f08181fe5e6444e0ed3a4438e2ccef77926196dbd058`|
|`本人 跨句对位.tsv`|`2e2e396e015ce8199ffb47cbefd8154ff60ffad5a7bb92376dea597dd0840340`|
|`本人 近景定位.png`|`9f4645919a509b7ac0d15a9eadee83c1ce24ae2a48864878f18e332bc2ab3195`|
|`本人 重开.json`|`1047690760cd29efd84c445c6ab636b5f4c9e7d6c7b4d6bfcaf56df7baf5004e`|
|`解包 Assets/C1/Limbs.cs`|`9f396ff7e6f6ea4dc79e8f70cbf284da5f289b7c0364054ec3f0bf00efd72138`|
|`解包 Assets/C1/Editor/Pair.cs`|`2ec2ec4866f06866a8fc2791b0034cdc1d26d8c9b5145d7f5be8a80f858d10fe`|
|`动作 ref/修订后复玩.md`|`613a761d6cd6e01684c72e73dfc0bd5183c27fd888cd34e01be9d6c0df8715dc`|
|`动作 ref/inn128_d.mp4`|`d76ba0be0fec4880675202397ef10e289323ef88498c07b9a8e22013a547a9c3`|
|`动作 _internal/capture/inn128_d_复跑.tsv`|`a196526ffd341f6065d64bf1efc9638c8f291a11055a2eb191fd7563aacc768f`|
|`下句 SHA256SUMS`|`dddc65b6a2442e5fdded094da988a9a55c85c9547607182d2d6471fa70015432`|
|`下句 k2010_reply06_Unity.zip`|`5cfed11c040f73866563c89eba59fb8635eb80562c4703823e176ff46447a021`|
|`下句 k2010_Wide_Composite.mp4`|`229f985e57ac271379846a794ed821c6c59f90f80445050d0ca656464db43d0d`|
|`下句 k2010_Wide_White.mp4`|`be2b02cda50b7ef671e2fe408972119cb6226fce5a8c55e96834dc196513b34f`|
|`下句上轮复算 motion.tsv`|`05e725ccb44ce8c6ed091c16f4efc95e252feab134f58c44566c603a496c3267`|
|`下句上轮复算 limbs.tsv`|`f1bb49d6ce0769ef95f0b6f99a65b27927ca3dc222ab09f8380d856769417b0c`|
|`下句上轮复算 contacts.tsv`|`26bac412568c7ab8eeb87c5f93db6aaedcad2885f6a86e8f7a3be028746fa03d`|
|`下句上轮复算 ground.tsv`|`e1475cf4d98a69d4136a7a0fa1fd9ca6c8a35cd2380dce1abcd18125dc23904b`|
