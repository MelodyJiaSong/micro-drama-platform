---
worker_id: inn128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k2008_wake06_r2
status: complete
blockers:
  - "k2009 reply06 抱臂时两前臂相穿，撤臂时右手穿过左袖"
confidence: high
---

# 李逍遥 · 客栈三项动作复验 · return02

本轮只签下列版本的 Unity 替身动作。榻边惊醒和挨敲护头通过。抱臂比剑修好了亮相时翻肘的问题，抱臂期间仍有穿插，退回。三项均未送本版电影美术图，均未审。Web 由主会话另验，用户本人未确认。未对旧包重签，未审其他人物或合演，未对真人身份、正式成片作出认可。

## 原件与复玩

W 为 `ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/performance`，R 为 `W/reviews/inn128`。上轮两份 output.md 均为 `579d925ea2271dc04fe8931d952bc383f28dc7e17e64236db182f4671f650d66`。先核上轮三份冻结原件、逐帧表和各原片，再向新版本目录复制相同的原始冻结字节，保留原题、原进程和 r1 编号。新游戏复玩另记，未在冻结内增补内容。以下摘要一律为 SHA-256。

- 本人原盲审的 inn128_a（PID 57896）、inn128_b（PID 56668），与修订后送审的 inn128_c（PID 41696）均为 98 柔情版新游戏输入。此轮本人另开独立游戏进程 PID 66648，在 `W/takes/blind_inn128_2008_return02` 留下完整记录，使用相同按键路线，从新游戏进入，无起始存档。四次均按各自 capture.json 核对输出文件。A、B 的终点存档各有不同，起始均未用存档。C 与本人本轮终点存档相同。实际使用的图像流、时间和按键在四次之间完全相同。
- 四份 frames.dat 各为 `180f2a56efeb80058e3989b8bdddfe04e7f666a0f0e6c51dbb1274017cd91824`，inputs.txt 各为 `9d40e9c54961681357f59a21129d9489fad7e5cb4f64e2ea40ae9dac633b4d48`，events.tsv 各为 `9763a7078f4922ec2f34f8b81e0cb8e5ddcbd090679442e75bd912fe76399660`。C 和本人本轮的 capture.json 分别为 `19e7cec51b7832f605ecf4990d9e7b64e7a81887ae595e5202ba3ba821fd2e81`、`7853b48c5d95ded9192ee4f33f5dd9d471918a2da480df3c3cdc3d55c0a68841`。
- 在原盲审表的每个时刻逐帧复算 C 与新进程的全幅 BGR 摘要。277 个帧位全部一致，含两个区间共同的 F802–810。复看关键拍点图片。核完原件后才打开修订的正文、原作观察、版本和支撑记录、包说明和新素材。F 为游戏刷新序号，U 为 50 帧每秒的替身帧序号，不能当作原片时钟。

## 技术复验

独立逐项核验清单内全部文件。每个原始 ZIP 分别解至 `W/runtime/blind_inn128_编号_r2/C1Motion`，串行启动 Unity 6000.7.1f1 和 NVIDIA RTX 5000 Ada Generation Laptop GPU。用项目的 `check -rev proof -ids 编号 -proofWidth 1920` 在本次私有场景求值。均正常退出，缺失引用为零。均切 Hero、Hand、Side、Top 和 Wide 彩色、身体、白模共七种画面，实测关核心，修改步长再复原，复原误差为零。各做 184 个衔接样本，含 Run、Sidestep、Guard、Clinch。全段及转场无手臂限位或腿长超限，42° 转向时标定目标漂移为零。实际结果在各私有工程上级的 `_internal/performance/renders/proof/k编号`。三项的 motion、limbs、contacts、ground、cameras、transition 共 18 份表与正本逐字节一致。

每条彩色和中性白模全景 MP4 均以 ffmpeg 原速和半速独立完整实播，检查逐帧时间戳、总数和解码后的 RGB 帧序列，分版目看全帧图、关键拍点、包内多机位与重开图。均为 1920×1080，帧距 20 毫秒，无音轨。未测显示器刷新和声音。每项两速的同一条视频解码序列一致，彩白两份 TSV 逐字节一致，人物、核心运动和机位同拍。额外实测在本人的私有工程按 `test -rev scrub -layer Body` 逐帧切机，保留同项目的原尺寸图片和日志，未另作视频。

下列各节的证据归在 `R/k编号_版本/`，包为角色目录下的 `actions/k编号_动作名/Unity/版本/`。证据清单逐一列明原图、数值表、视频、运行日志和补测文件的完整摘要。

## k2008 榻边惊醒 · wake06

结论 k2008 wake06 动作=通过 美术=未审

- work_unit_id `c1_k2008_wake06_r2`。F252–317，66/66 帧与冻结一致。
- `SHA256SUMS` 共 79 项，文件 SHA-256 `18e34ab635142c191fc080fe50579638b9fed3d67c38e4a459469997cd067bfc`。
- `k2008_wake06_Unity.zip` SHA-256 `0ab79b55b61a6700560cb674902771fabdfcdda2f70a495e9216e6dfc1168232`。
- `冻结.md` SHA-256 `41db08d189f71d30581a955294fadc9e61613382c7b450fa3b1934371d8815d5`。
- `frames.dat` 四份原流各为 `180f2a56efeb80058e3989b8bdddfe04e7f666a0f0e6c51dbb1274017cd91824`。
- U0–90。彩色、白模各 91 帧、1.82 秒。重开 10 条曲线，U43 修改响应 11.144 毫米，复原误差为零。
- 同版电影美术未送，正式 Web 未审，用户未确认。

**原作、动作和工程通过。** F291（11.712 秒）头朝画左仰卧地上，F292（11.912 秒）上身已立，下盘低，F293（12.072 秒）并脚站定，之后顶嘴。预演 U23 离地、U33 收腿、U43 撑坐、U52 推髋、U66 起立，U78 后接反应。原片不能确认哪只手撑、脚掌顺序或精确眼神，制作者以脚端视点和侧身站起补足。无新增击打，关效果后动作完整。彩色、白模均通过。

**支撑交接复验。** 上次 U49 时撑手已离地 46.9 毫米，唯一着地鞋跟还在髋前 544 毫米，随后继续大幅滑动。现在 U27–47 左踝水平端点相差约 344 毫米，是仍有右手或身体后撑时的收腿。U43 右手最低点离地 0.011 毫米，U47–48 约 2.45 毫米。U47 两脚落定，此后至末帧 U90 两鞋底最低点保持地面高度，两踝水平累计位移均为零。U49 右手升至 11.8 毫米，U52 升至 102.6 毫米，腰髋 X 自 U43 的 73 毫米移至 U56 的 399 毫米，两踝 X 在 387–389 毫米。画面可见先前倾、再推髋，支撑脚未在起立时滑回。

左、右肘相邻帧最大位移为 55.585、64.501 毫米。右手 U53–55 较快，放大后沿腿外抬起，未见肘翻转。七图六表均逐字节相同。无本轮动作阻断项。

**证据摘要**　以下为本项完整 SHA-256。另见 `k2008_wake06/证据摘要.tsv` 所列的 120 个文件。

|文件|SHA-256|
|---|---|
|审查 `证据摘要.tsv`|`45befa2b85f12301cb5fe995f1174393db7ac0a78a01e74dd3315227e5397487`|
|审查 `原片AB.tsv`|`91ddb0042dfc3e817b060568053be4e10508c756ec964fd7a3b1869ec1ac3750`|
|审查 `复玩对照.tsv`|`325937149f88fea8a134c57048ef8757ff505287974c703b21da838dcf100a91`|
|审查 `复玩.png`|`f798f300eeee1c6133b609b26b5a9f34d3c81edffc8a6275ec2469743c814a16`|
|审查 `实播.json`|`5e6048e790ddd1255e7c2cb29a7ec273aae1fce16196280b7797fc1c2132afa8`|
|审查 `独立重开.tsv`|`edbb4a76b043cf54ab257efe0bf078f1356541e3a8e7079f695532670ae3b172`|
|审查 `重开.json`|`b877a512e8b6da375f3c32a1323bfcaad50105f9c39899ac7dcf5bc43347e9d7`|
|审查 `独立逐帧核对_毫米.tsv`|`32833487930ed3a3846c8a474b72883ce615dd6a360d8c70c695c19c92bab3c6`|
|审查 `双臂轴距_毫米.tsv`|`a51c778eb284a701c306185dc4adf2d6a656da4156927f16e62e789950ea73dc`|
|私有工程 `blind_inn128_2008_r2.log`|`5ead9535503f34b0f41ae1031b8686f8baa3315ae553bf80370fc234930ee0d5`|
|审查 `angles.png`|`4b2bea9b728ada08bc990df751fa5b34c2f89c770a7be48d0ddba4d3076fea73`|
|审查 `Composite.png`|`4815709b41560270461b7c73fced496e7812e41e2590b7e473ceb240ea789bb2`|
|审查 `Composite_0.png`|`5c5569cae668b5e85a0d88715082ab544ca0ca30217c956ee465b2acb916a18c`|
|审查 `Composite_40.png`|`e6d386f19c57623918e17df65b6a3c516ec3b2163a361e8c9a273c4a5b64b93c`|
|审查 `Composite_80.png`|`4b0624167a60206a7cd76a5d0ca426a200b6775a6f5afa3770689ba037fc0e2a`|
|审查 `proof.png`|`6525c92276ccc551c2712806018cef9b621d906b6dd953a7df825fa05323edba`|
|审查 `space.png`|`71d8679f4755374f5f5434a5bca8d804b3d61c1b8670e0e73305f9f139adb03a`|
|审查 `White.png`|`92977b7d09dcc7d7e8b1c66d374fabc87e2480ba261b2a0a0bb0a63efed09e87`|
|审查 `White_0.png`|`ccffd506a07ec75417f02aef69fbb159404f5de41c101a65f4c750ba319f8a45`|
|审查 `White_40.png`|`937377e1f940cd239ce567639bf5b419d22d704720532d5dcea565ff4ee956f9`|
|审查 `White_80.png`|`0678f2299de419e904a62aa095cfcfe89c9795dde2c0a65b032d191d8f0ac05f`|
|审查 `重点.png`|`69ea7caa861f38005ac70d5cd09483e229911da6c5b3c670d7c5842e09373bca`|
|包内 `limbs.tsv`|`7e301d470729eb7d47c1573ae72abc04106ef484692811d6104a37553cddc4c6`|
|包内 `motion.tsv`|`fb990ce3a29c85ec796b035705ae4fb76636abb49a23326b95565cdbe1fbb9b4`|
|包内 `ground.tsv`|`e9612482b2b10ce340661a7f02a100221f600deeb3948b089c8802033350443b`|
|包内 `contacts.tsv`|`daaf75d7171440ecca09801e56516c0a09befd58e3386b36213eeea21d42acf9`|
|包内 `cameras.tsv`|`fa69c73b15809ec36d2d7fa9370351120b9672a0060eaacb504839f62cb0db03`|
|包内 `transition.tsv`|`445c53bc30b28b566401f91cd2c76def3141966df75f8290a08319a1f41e7144`|
|包内 `逐帧对照.tsv`|`5dc5925ebc3642977041737798249696b1bfd3eb3a1a9bf0903b88a6b55c9c14`|
|包内 `Composite.tsv`|`5e632fe737f95c05432249a8095d5ac61d26f855f21075e6c735f875d7d438b2`|
|包内 `White.tsv`|`5e632fe737f95c05432249a8095d5ac61d26f855f21075e6c735f875d7d438b2`|
|包内 `k2008_Wide_Composite.mp4`|`4a959be670d08bae1159e556a4965a8933df4d064a6ccffd7e640087994cb456`|
|包内 `k2008_Wide_White.mp4`|`5049df08286588066e5a2fe73ef1454c3e6f092ee4b69739dd32c2ef11a662bb`|

## k2009 抱臂比剑 · reply06

结论 k2009 reply06 动作=退回 美术=未审

- work_unit_id `c1_k2009_reply06_r2`。F707–810，104/104 帧与冻结一致。
- `SHA256SUMS` 共 79 项，文件 SHA-256 `e0a94f1d096cce340e45dc493f075f279fab831880fac5f8597647621bf47d4a`。
- `k2009_reply06_Unity.zip` SHA-256 `543b1baa886a00f9de2c969151e6cc36ee8ae85cbf867ecbbcfa5ac62a2aa20e`。
- `冻结.md` SHA-256 `c6f240dbf9fdf1caed067aecd721035774d8266a4575080e2a79c6e346d3bff8`。
- `frames.dat` 四份原流各为 `180f2a56efeb80058e3989b8bdddfe04e7f666a0f0e6c51dbb1274017cd91824`。
- U0–103。彩色、白模各 104 帧、2.08 秒。重开 10 条曲线，U66 修改响应 15.000 毫米，复原误差为零。
- 同版电影美术未送，正式 Web 未审，用户未确认。

**原作意图和工程操作通过，抱臂段动作退回。** F734（31.372 秒）抱臂，F759 与 F760 同为 32.964 秒，瞬间从合臂变为空手亮相，向画左下伸一臂，另一臂曲举到耳边。F810 仍留架。U27 抱臂、U53 撤臂、U59 跨步、U66–103 停在架上。左脚全段定点，右脚 U52–64 离地，最高 107 毫米，落脚后固定。未添加武器、打击或剑光。七图六表均逐字节相同。

**已修复。** U61→62 左肘位移由 229.36 毫米降至 11.149 毫米，手从胸前外绕至耳旁，旧翻肘消失。全段左右肘相邻帧位移最大值分别为 48.173、53.271 毫米。U103 接 k2010 U0 时 motion、contacts、limbs、ground 去帧号和时钟后所有列均相同。

**主要问题。** 右前臂穿过左前臂，右手从左袖内撤出。正式彩色片 U22 右手出现在左肘白袖表面，U27–47 持续抱臂，右护腕在白袖中央露出。U49 手腕没入袖中，U50 仅有指尖露在白袖上，U51 消失，U52–53 才从下方出来。白模也有相同的轮廓问题。补测 Hand、Face、Side、Top 四个机位，各看 U19、22、27、48–53。Hand 近景直接复现，正面可见护腕交错，侧面与俯视用于确认方向。

**几何交叉验证。** 用私有工程导出的左右肘与腕构成两条有限线段，求空间最近点，端点须限制在线段内。U27 两段最近点分别在从肘到腕的 23.7% 和 71.7% 处，距离仅 9.741 毫米。私有 ZIP 的 Limbs.cs 在这两处的白袖、护腕截面标称半径约 68 和 40 毫米。U49 轴距进一步缩至 2.773 毫米。U50 右腕至指尖连线与左前臂轴仅距 1.574 毫米。这是两条手臂的路径交叉，影响停留和解开过程。指尖连线仅作定位，实际穿插另由手部图确认。

**修订。** 双臂交叉前先上下、前后错开，在 U20–51 给两只袖口和护腕留出实体厚度，右手沿左肘轮廓外侧搭放。分开时右腕先向下撤净，左肘再展开。复看 U16–55 的手部与正面，确认手指始终从外侧出现。保留 U59 后已成立的外弧及下一项衔接姿势。双版均退回，原作、无额外特效与工程可编辑性各自成立。

**证据摘要**　以下为本项完整 SHA-256。另见 `k2009_reply06/证据摘要.tsv` 所列的 163 个文件。

|文件|SHA-256|
|---|---|
|审查 `证据摘要.tsv`|`9d6e2a35be00696ea0712eaefdf864cf8b379de17e30650eed0194f9e712ddec`|
|审查 `原片AB.tsv`|`586104baaad658ed464b57f6d5125775a60d9910d8905dff8e0645dbd7ab90a2`|
|审查 `复玩对照.tsv`|`a0e3dd2759ebefbf025236c0bb8acd03b1e3ee5f33b95737b3b9c7eab1ce2b45`|
|审查 `复玩.png`|`5da5e1b3a744e4f6adc8c55143b232f12abb776d59e505992f246d6d9cdd1577`|
|审查 `实播.json`|`8edcf5ffb2dc97182251898849d8b775041b7851dd9c90b1582ddcc5fce466c6`|
|审查 `独立重开.tsv`|`45d185390949c625527ee9b6222e7fe383fab35478d46d548eb1d0431046562d`|
|审查 `重开.json`|`8b89109b20a5e456eaf351d1e814b811cc21525586fe495bf32ce6730da26329`|
|审查 `独立逐帧核对_毫米.tsv`|`6ef794189e017648b8f723559b13a8a2ad03cfe1a4ea0cd8d9a390bb2ba807f1`|
|审查 `双臂轴距_毫米.tsv`|`4efaa99eeecc320e80b2d279e0c1496381ac94d0b3a26b8e8746ca7d6ef125b3`|
|私有工程 `blind_inn128_2009_r2.log`|`8188561f46322749bc35637495c1adbc743ae47bd28db99637e14e6811156c9f`|
|审查 `angles.png`|`512400af49436905eb4c65a2d69eb6c5c11735b795ba005aa4ed7f982f218609`|
|审查 `Composite.png`|`d0be7284cc837674beeacdd1ec1f1377d9199af032a87880fdb113bc0be62a43`|
|审查 `Composite_0.png`|`0cb105cd7b8ce61b66e1b30f8ca0510f69282a085449e100e8ff30ecc1a293ff`|
|审查 `Composite_40.png`|`6e2d0c9f7a30bb3a2d8861a0ffd5673cd0a9d324f9b6dcc899bf15cad6e6249e`|
|审查 `Composite_80.png`|`c141d95e50513c0ec19e1e2d91610950841071a4a78e5dd5950e8a9e76c9e242`|
|审查 `proof.png`|`bfd058ce69dbfc299c370952cba030513cd0f3e651df87e386499ec2c9efddbe`|
|审查 `space.png`|`3ca8996c0bc8704896515cd558d853681f41b1672805702d80adc5ecd19adeb0`|
|审查 `White.png`|`017bfa03126cdecff2d014a2ab348f277ab40cb57a6ac03c7e2ed12e5e873056`|
|审查 `White_0.png`|`6167ca9c442830932891625669790757155351d0c384cbc4e47e9b535dd77420`|
|审查 `White_40.png`|`22024766f286f13a11d5d04fd733979a5d74fd31064dc3a21506c3e97bba7847`|
|审查 `White_80.png`|`4b97b0c268655aa044a692d587ae98e912fe5b52f24ca0a1e6473abf1bbc1b78`|
|审查 `交臂_Face.png`|`952ba06d1a04dac28a88d376828142ae50e90535a60246cbe2893b8236a4419b`|
|审查 `交臂_Hand.png`|`b98e54dc4aae66d303a29817a8e9ad86201bb44bb6892f9460b8090d85272f52`|
|审查 `交臂_Side.png`|`f398072cfbdf12ab5905e24ecc2401cfb94d64206454caa69eefcb8123e477db`|
|审查 `交臂_Top.png`|`8ebd2dc63bf31c07b128b9c87689eda7d168fb1e82b9115fa13374031c640af1`|
|审查 `分臂.png`|`ce7676b329bc549294a9a3b5b325e2a28750a9cd0325848d7b81604888d16fcf`|
|审查 `抱臂.png`|`4dd7301dfbb6bfaf23b895e6f214b535bb9c628654714669585532c928d0cfd3`|
|包内 `limbs.tsv`|`58452239ee597f060ce26458fe83e46120bd81b39d49d2eb027e4948ebf49568`|
|包内 `motion.tsv`|`078e1155c48f7a88777ff254a9d77c36a2029901bbeb28262f2cf22627d8eb53`|
|包内 `ground.tsv`|`47e67cc27abb879f128e1530db75b4affb01fe294504fc1e0606768088c905cd`|
|包内 `contacts.tsv`|`4920c4194d9d1235f4687cd9593ad3cb86515bad1bac36548f3e02f7ffb51996`|
|包内 `cameras.tsv`|`e8628c8d096c972f93620f563f92ffec6914de9f102fd3a5edac139621621ce2`|
|包内 `transition.tsv`|`ed2261325b5ca03b54c7ec8713d042527966f7d4458945a32e2a3081b8ab06db`|
|包内 `逐帧对照.tsv`|`f3e6e45cb0fd1c14d2a089c8558308eb0e58d3af3d7f6152783d007e2295662b`|
|包内 `Composite.tsv`|`b0f02ce451c7576a7fe1761ea89cb43cba67da232639013ba39b982218df6045`|
|包内 `White.tsv`|`b0f02ce451c7576a7fe1761ea89cb43cba67da232639013ba39b982218df6045`|
|包内 `k2009_Wide_Composite.mp4`|`a5d14d6657a7074408df736163ae040f9ae34f9d01d01fc237d3f2ead5610259`|
|包内 `k2009_Wide_White.mp4`|`3cd4f1f457f1d0e5574f104cbf93d849efd657dd7f04b4b66fdd75d23e14fc7e`|
|私有工程 `blind_inn128_2009_r2_arm.log`|`20691a58c492171aab84bce1d35715b82062460f11ca2d6a4e97fb9fb0910c97`|
|私有工程 `Limbs.cs`|`e83964dd6477cb6753b92c1fe8bb0dac686fcd5327d4dc50125f6c3b546f84ff`|

## k2010 挨敲护头 · reply06

结论 k2010 reply06 动作=通过 美术=未审

- work_unit_id `c1_k2010_reply06_r2`。F802–908，107/107 帧与冻结一致。
- `SHA256SUMS` 共 86 项，文件 SHA-256 `dddc65b6a2442e5fdded094da988a9a55c85c9547607182d2d6471fa70015432`。
- `k2010_reply06_Unity.zip` SHA-256 `5cfed11c040f73866563c89eba59fb8635eb80562c4703823e176ff46447a021`。
- `冻结.md` SHA-256 `c213238c938d2e1d926caf43af77ea504593509c98379e49a487c2219aa1832d`。
- `frames.dat` 四份原流各为 `180f2a56efeb80058e3989b8bdddfe04e7f666a0f0e6c51dbb1274017cd91824`。
- U0–101。彩色、白模各 102 帧、2.04 秒。重开 11 条曲线，U33 修改响应 7.515 毫米，复原误差为零。
- 同版电影美术未送，正式 Web 未审，用户未确认。

**原作标注、双版动作和工程通过。** 已核对动作页、原作观察、逐拍说明。F810（35.192 秒）举高，F811（35.492 秒）已落低并见首闪，F812 仍闪，F813 闪消仍伸臂，F814 双袖护头，F900 仍护，F901 已放手站回。本轮实机逐位相符。预演 U12、U18 标出原作举高和闪光的时间参照。替身只演受方，未加入器具、第二人、实击、扣血或施法，未将原作短闪当作双版实际生成的特效。

**动作复验。** U0 与 k2009 U103 的运动、关节、手部、地面数据逐列衔接。左手保持在耳侧，U23 缩肩后右前臂从外侧折回，U33 双掌护头，U76 仍低，U79–83 放手，U91 收步，U100 站回。左踝全程水平固定，右脚 U78–90 离地，前后各自定点。旧 U28→29 右肘由 200.53 毫米降至 62.566 毫米，旧 U80→81 左肘由 170.58 毫米降至 47.278 毫米。整段左肘最大 53.044 毫米，右肘最大 64.218 毫米，旧有肩袖穿出和瞬间翻肘未复现。

**校准单列。** 私有 Unity 正常退出，六表均相同。原比较工具 checkproof 在 Hand 报错，保留异常。独立逐图核算，Top 和三张 Wide 完全相同，Hand 两像素、Hero 两像素、Side 一像素不同，最大通道差分别为 35、14、5（满量程 255）。逐点放大为衣袖、护腕、腰带及发尾边缘，未改变手头位置、姿势或轮廓。保留五点坐标及双摘要，不将该自动比较项标作通过。

**反证。** 手掌在 Wide 的 U80–81 遮过前额和眼睛。我补开同版私有工程，Hand、Face、Side、ThreeQuarter 分别观察 U25、29、33、76、79–83。正面有手头间隔，侧面可见手向脸前方移开，未见头部实碰。前述三张差异图还分别与包内 recheck 目录保存的同名重开样本逐字节一致。

**证据摘要**　以下为本项完整 SHA-256。另见 `k2010_reply06/证据摘要.tsv` 所列的 170 个文件。

|文件|SHA-256|
|---|---|
|审查 `证据摘要.tsv`|`dbdc3d63383f1862aee27c6022f348b12db4c36557c3a643a47c28e5f1e0b4e1`|
|审查 `原片AB.tsv`|`3003ac2b7b2e1746097e8c9110975b95123f55210eb6ef6f5366e2ddc9f31a05`|
|审查 `复玩对照.tsv`|`be61edddf140f7d6de3b285b74b38d085b014836420fcf8965c15830e155fee3`|
|审查 `复玩.png`|`6a3ff10b1b6f6f2235735cfec0431921269f17684e2a5b5eef68a4117483e292`|
|审查 `实播.json`|`b0c30f36d812fc2c3f2b7bbd88c0d65b9cca3df0f6b461d5ca6bc2b66491b8d0`|
|审查 `独立重开.tsv`|`37673e1273c68656c84a208b205a7b416f03b8c7e1676ffa72c76d38199c9612`|
|审查 `重开.json`|`5ab620d60e2f73bacd647c387feddabd14dadb5d84978950b8704c5825bead06`|
|审查 `独立逐帧核对_毫米.tsv`|`48bba7e521ebcb20973eaf898014501da105087fc01fa03d3b1ff512ce1a485e`|
|审查 `双臂轴距_毫米.tsv`|`6bf6cc6e743db869258c7af88bac5febf09bd12f6b7ac1932d20e773b426d46f`|
|私有工程 `blind_inn128_2010_r2.log`|`1839a6f72486b7d9898a600c737c0e75850ea4625a513d8512d23d73cae56e3d`|
|审查 `angles.png`|`1bc10df17143cd4bc7d2edcee3b495b5268b0bcd5ef1240ed6555341c3670fe7`|
|审查 `Composite.png`|`1b52a293a2e99fbce608a38e9ce64f45aabf8653c91c8d3771073b9f36744a4f`|
|审查 `Composite_0.png`|`61beec037e92f8b653d70cfc8e40b0ca17a1d2d11361a42ebcf27225fca1e5ac`|
|审查 `Composite_40.png`|`a06c39d514ec596708b2d5148fe41aa5b86e8f53617b6efd071d8bcd5abae19b`|
|审查 `Composite_80.png`|`7f7c68b717866c1b92ce855998ce830a9c5a475ab6bae7212fb5b9f6a37af926`|
|审查 `proof.png`|`791e72e25b8692ae0181b2487ef04139057957f96286f4b09766f729f6943004`|
|审查 `space.png`|`5340a41904a93d2011eef3340eb02b94532452ecee9ef596ab49f018a7eec977`|
|审查 `White.png`|`1eb899e9ccaf7b6f05949db492c1883b3edf7e980404668613cb99a9b2796242`|
|审查 `White_0.png`|`edf1c720c3ca545946b5b39acb3b593664985445a01300142ff460d0eb97c86b`|
|审查 `White_40.png`|`14125218b7e1e5dd6aec66a67a18947375fa86fc530f24f38b904ef0f56b86dc`|
|审查 `White_80.png`|`f9af43f2ca14a64564378858cc5968ff7e7a08ba5f53269fa909f4364bbe2eb5`|
|审查 `回撤_Face.png`|`a52d833956d824a5754615f0fd34831dd34b5fe18797ce384ff275637fee01b0`|
|审查 `回撤_Hand.png`|`6dee29cd99f9b078c9d8bce8ce8f9ac7419a49edacaa4d4d2baf80946f651ce9`|
|审查 `回撤_Side.png`|`5c03e12feff0e506cf06af610da8ab9289dbe118dff9c436879321b64c78687f`|
|审查 `回撤_ThreeQuarter.png`|`d4f2d12b47653b8448244a75d7faa5981b160a51f45868353c82544a74bb9d32`|
|审查 `差异.png`|`db8d812fe8cc09fb0cfb766eadf28418caceaa55c2c439caa0651223aa92bfa2`|
|审查 `护头.png`|`df94744d218e3af87153674e744c60ef23b6b9647bb88068ab1ecc073bf411eb`|
|审查 `放手.png`|`470a0f4d456dd8f421bf9cf4f3663129be46f3b099942c8bf65ef9bdd7321e32`|
|包内 `limbs.tsv`|`f1bb49d6ce0769ef95f0b6f99a65b27927ca3dc222ab09f8380d856769417b0c`|
|包内 `motion.tsv`|`05e725ccb44ce8c6ed091c16f4efc95e252feab134f58c44566c603a496c3267`|
|包内 `ground.tsv`|`e1475cf4d98a69d4136a7a0fa1fd9ca6c8a35cd2380dce1abcd18125dc23904b`|
|包内 `contacts.tsv`|`26bac412568c7ab8eeb87c5f93db6aaedcad2885f6a86e8f7a3be028746fa03d`|
|包内 `cameras.tsv`|`e8628c8d096c972f93620f563f92ffec6914de9f102fd3a5edac139621621ce2`|
|包内 `transition.tsv`|`4d9a7e765ab1b9c72ee4256bad2cbbb3d09eae38a2e1761722a291ee547f0d20`|
|包内 `逐帧对照.tsv`|`06af08b32a8d38620cacd056edd6a604064c843dbfcab69f46115bf8dd6da567`|
|包内 `Composite.tsv`|`e0e7fdf4983a31c65273d3593e1a39ef5261af9119c9011ed6377506dd452f61`|
|包内 `White.tsv`|`e0e7fdf4983a31c65273d3593e1a39ef5261af9119c9011ed6377506dd452f61`|
|包内 `k2010_Wide_Composite.mp4`|`229f985e57ac271379846a794ed821c6c59f90f80445050d0ca656464db43d0d`|
|包内 `k2010_Wide_White.mp4`|`be2b02cda50b7ef671e2fe408972119cb6226fce5a8c55e96834dc196513b34f`|
|私有工程 `blind_inn128_2010_r2_head.log`|`706656264789339a9b22c601b6b2112ec5bb54c48e210f27c6e9d5e5c1c96994`|
