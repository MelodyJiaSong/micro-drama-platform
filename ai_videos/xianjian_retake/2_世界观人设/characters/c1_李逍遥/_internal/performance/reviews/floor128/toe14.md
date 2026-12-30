---
worker_id: floor128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k2006_toe14_r9
status: complete
blockers: []
confidence: high
---

# 李逍遥 · 退走未成 · toe14 独立复验

结论 k2006 toe14 动作=通过 美术=未审

**右手能绕过腰封，掌向连续，左掌短撑和两脚交替仍成立。** 本版可作为同一动作的 Unity 替身排练参考。原作还原、main 动作、支撑、特效与工程可复用均通过。电影图留待另审，本次未选片。正式 Web、独立真人身份和用户确认未审。

## 手指与腰封

[抬肘转掌](k2006_toe14/右手复验2.png)及[掠过腰侧](k2006_toe14/右手复验3.png)从左至右为私有工程 Back、FieldBack、High 裸动作与主片 Wide 彩色局部。U35–36 从背面看手指邻近腰封边缘，U37 起能看见两者分开。侧面躯干会遮住右掌，因此又以同拍网格交叉和距离复算。前签 toe13 在 U37 中指末节沿主腰封径向约有 24.48 毫米的擦入。新版 U35–41 五指末节同口径均为零擦入。

|表演帧|U35|U36|U37|U38|U39|U40|U41|
|---|---:|---:|---:|---:|---:|---:|---:|
|手到腰封最近间隙，毫米|22.662|19.655|26.940|38.285|39.516|37.282|36.367|
|最近手指|中指|中指|食指|食指|拇指|拇指|拇指|

- 按重开所得骨架、根位置和包内曲线重建腕、掌、五指各关节与近末节。针对腰封主体、五圈缠布和结头逐帧核对双向三角面相交、点到面和边到边距离。82 帧均未发现交点，整条最小净空出现在 U60，无名指末节到 wound4 约 7.554 毫米。右袖与缠臂对上述腰封部件也未发现交点。此数值仅属被测网格，未测软带尾的形变或人体接触力。见[逐帧间隙](k2006_toe14/右手与腰封.tsv)、[主腰封径向](k2006_toe14/指尖与腰封径向.tsv)和[交点表](k2006_toe14/腰封交点.tsv)。
- 依实际 Consequence.cs 计算 sweep = Gate(28,39,52,69,t)，俯仰在 −atan(0.72 × stretch) 和 2.315 弧度之间插值。内收量为 0.96 × Gate(27,34,39,45,t) + 0.98 × Gate(55,62,64,70,t) − 0.82 × Gate(30,36,39,46,t)。入段结束由 U38 延至 U39。以 k2006.anim 的曲线和指节布局独立复算食指尖，82 帧与重开表最大偏差 0.0107 毫米。
- [全段转向](k2006_toe14/逐帧右掌与食指.tsv)中掌长轴单帧峰值 21.70°，完整空间旋转峰值 23.35°，分别在 U33、U32。腕至食指尖方向峰值 18.71° 在 U34，高于上版 13.94°。食指单帧最大位移 132.48 毫米在 U35，前后各为 131.55、111.78 毫米。此时腕和指尖持续向下，没有孤立反挑。U41 → 42 食指下降 37.25 毫米，U54 → 55 上升 38.21 毫米，回收未反折。[细分复算](k2006_toe14/小数帧转向复算.tsv)每 0.2 帧的完整转角最大 4.720°，每 0.02 帧最大 0.473° 以内，参考向量投影长度大于 0.758。细分数据来自几何复算，仅整数帧为 Unity 实测。

## 全段与支撑

- [六表比较](k2006_toe14/六表逐列对照.tsv)表明与 toe13 相比，仅 motion 的 fingertip、weaponTip，contacts 的 tip 和 ground 的 Rhand 在 U29–45 变化。limbs、cameras、transition 逐字节不变。两包的文件内容仅 Consequence.cs 和 k2006.unity 改动。左臂独立复算与旧签一致，旧双腿、两靴和右袖至右腿距离记录按未变网格、关节数据沿用。变动的右手已纳入新版[全身检查](k2006_toe14/表面交叉.tsv)。排除同侧踝周原缝合区后，82 帧共检 59,368 组，未见额外交点。手、前臂和腿组最低点与 Unity 最大差 0.0056 毫米。
- [短撑](k2006_toe14/scrub3.jpg)和[退步收回](k2006_toe14/收步核验.jpg)可读出俯身时左手下探，右手留在腰侧平衡。U45–51 左手组最低点离地 0.678 毫米，右手全段最低 U51 为 401.983 毫米。右靴 U45–57 提跟 66°，U57 左脚回地，U58 右脚离地 8.815 毫米，U63 升至 119 毫米，U69 回地。每帧至少一足着地。无额外攻击、命中、兵刃或法术效果。

## 实机依据和使用限制

沿用本人[冻结原件](k2006_toe14/冻结.md)并重新校验 flee128_a、flee128_b 原流、事件、存档和按键。主会话追加的独立采集 flee128_f 上述四件摘要也逐一相同，本人此次未重新玩游戏。[实机播放](k2006_toe14/replay.jpg)和两次冻结的全幅观察一致。F0 指令 5630 毫秒，F123–125 连退三小格，F126–127 出现失败字样并压低，F128 回位。此前同伴的受击和后续同伴的出手均未并入。原作只能确定退、低、回的顺序，手别、绕腰、靴尖和撑地深度来自影视补演。

## 私有重开和播放

全新解压至 W/runtime/blind_floor128_2006_toe14/C1Motion。Unity 6000.7.1f1 的 check、wrist、scrub 串行启动均返回 0。U0–81，12 条曲线，缺失数 0。15 机位，主效果开关通过。U51 改参后位移 14.739 毫米，复位残差 0。184 个衔接样本和 42° 朝向测试无臂限、腿长超限或目标漂移。六表和[七张重开校准图](k2006_toe14/proof.jpg)与本版发布文件逐字节一致。额外实拍裸动作 35 帧 × 三机位和 24 帧 × 四机位。首次预检因未取旧双靴依赖中止，保留原日志，核对旧签摘要并在新重开表上重算后完成。

彩色导演版与灰白版分别用 ffmpeg -re 完整解码两次，均为 1920 × 1080、50 fps、82 帧、1.64 秒，时间戳逐帧递增 20 毫秒，无缺帧。白模三通道差为零。另按 1 倍和 0.25 倍做双版同步缓冲播放，目看[全段配对](k2006_toe14/clock.jpg)、[五向](k2006_toe14/space.jpg)、局部和慢放帧。主机负载造成计时迟滞，首轮原速缓冲最大迟到 685.48 毫秒，复验中一次原速总长 1.6404 秒但帧内仍有最高 143.14 毫秒偏差。时序判定依影片时间戳、帧序和工程表。未据此签署主机实时播放性能。

## 原件和证据 SHA-256

C 为 ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥，W 为 C/_internal/performance，R 为 W/reviews/floor128。旧签和原件保留。下列审查凭据均对应本轮实际使用的文件。

- R/toe13.md SHA-256 cfb4c7be7abda1481035cf2ccf8968636820b9dcc2640890f9f01e4ab30ff4a6
- R/toe14_实播.py SHA-256 cc941840c2c3ed1990bfc17cc969831f790d462e9c7591712d76d4eb4dee7785
- R/toe14_重开检验.py SHA-256 f4f8cdabac8a45dad8d9a07893c7537b28d8b0437bfd1bc4b82f470ababcb7d0
- R/k2006_toe14/angles.jpg SHA-256 7c0fe08fc76f0665750a278edcbc535194c6856ce776d98fa94e66a2bc4467b0
- R/k2006_toe14/baseline.json SHA-256 dc68cf9e2f15838f00c97929b83dfcfaf455a589792ce4db490916b2d87611b5
- R/k2006_toe14/check_run.json SHA-256 b334b9cca11f1ea12d778fb313231a4c1f97c86cd1f905320256ba8de593f73b
- R/k2006_toe14/clock.jpg SHA-256 fba592c89223a24469534bdb0c914f854b9c4c68ef011e61d6b833c89323820b
- R/k2006_toe14/color.jpg SHA-256 1b8a6d0809fda669f4dbdb982a0985af58e4e089618f09d04c1408dbebd88efb
- R/k2006_toe14/flee128_a_全幅.png SHA-256 44d52617baff9d3d5eb60d547127ea678028a08fc5c6bf98a06585132eb049d2
- R/k2006_toe14/flee128_b_全幅.png SHA-256 44d52617baff9d3d5eb60d547127ea678028a08fc5c6bf98a06585132eb049d2
- R/k2006_toe14/foot_Composite.jpg SHA-256 e25d52051bffd6e7447631066c0612b122d6ea07216b05b995caacf5e53e2805
- R/k2006_toe14/foot_White.jpg SHA-256 3275f65ff0b4b4566c83e267ced9e6ca0945c7a5c3bd80c59949dbf0620a69df
- R/k2006_toe14/joint_check.tsv SHA-256 50f636408c6ed4ce497e22c9a1ff5bbd75fb9db64857c1b64de7fabaa40b92f3
- R/k2006_toe14/measured.tsv SHA-256 e5adce39239b5079ed3b3a0d33bb0f343b76bb5241da3f96cd4974c3b97b7165
- R/k2006_toe14/playback.json SHA-256 07c807a40c82abb26bbd35b26b1f8dc0952f4a2df1dc2b98a9d0f4f95b49dcba
- R/k2006_toe14/proof.jpg SHA-256 060805da344613d46ad6afff7cd11b9395e18953629bf109a52ab8c573cc5256
- R/k2006_toe14/published_check.tsv SHA-256 50f636408c6ed4ce497e22c9a1ff5bbd75fb9db64857c1b64de7fabaa40b92f3
- R/k2006_toe14/replay.jpg SHA-256 b78f38309dd71f38b04c4b3b46e6fd2da07d51014c7cc07e4e250eb4119f5e6b
- R/k2006_toe14/scrub-SHA256SUMS SHA-256 033ac172fddb44250153ecd99fadb761453c85c68121fd5c7e6276b59be53a38
- R/k2006_toe14/scrub1.jpg SHA-256 52e0299b57be7f154af79bd35118beb8ccde500aa7792cf4b509e5bf34765cc2
- R/k2006_toe14/scrub2.jpg SHA-256 d92e7b70a1310fb6e619e017ded61fe4066722019b48d734f4d1f80912163323
- R/k2006_toe14/scrub3.jpg SHA-256 759c1f73a8df3b73a7c824878ad444d8b86063f64fb5616eff9a7f58f9477726
- R/k2006_toe14/scrub4.jpg SHA-256 6a0a5d55f186cb3f44c18ffa42435096549b829bd0b49610cb5a0cd915021da7
- R/k2006_toe14/scrub5.jpg SHA-256 2789e575637411086cce5a659992170f4f1d543da56e564f7480fd5c2350a735
- R/k2006_toe14/scrub6.jpg SHA-256 4d95c1057610b812d6b48bc0c194b8555c7a4ebc23bcb34fbec7973297573c7b
- R/k2006_toe14/scrub_run.json SHA-256 1db403f9f8b3bd9ca91ba5f8627bd79a77ba55212f996b30166c5c0303a58639
- R/k2006_toe14/space.jpg SHA-256 4b29f05393e978a2d6a45c44938f8a04fc79bf306dac70efb3e6c6bdf0f224bc
- R/k2006_toe14/toe14_重开检验.log SHA-256 3caf4ecd966db38082b054ccec9863860274e84113bf128ef983450f412552c3
- R/k2006_toe14/verified-unity.json SHA-256 da3f04e0295c0f749b41c54de3c6e474b0ede691601c3dbb9fd9306201abf5ac
- R/k2006_toe14/white.jpg SHA-256 a84fc3ada765889c8bdbdf5ac515e8f636aba2d4b0b115bb544fe67eb7435695
- R/k2006_toe14/wrist-SHA256SUMS SHA-256 c85aa4b51b18a8ed5e3c7958fbd3a78d3b14c2d71d395775d31f2ca7462efc7e
- R/k2006_toe14/wrist_run.json SHA-256 04ce9270cb4d9376633e3434656a55c3385158cd5a120192d5601811c14cd250
- R/k2006_toe14/六表逐列对照.tsv SHA-256 953c09372db64024692cec49b1115a0f499f951776668b202b158e98beaa20ef
- R/k2006_toe14/冻结.md SHA-256 1c746a308e1e48f366c4193c2d351790132f944e2d04b28ebcdc4d79950abde8
- R/k2006_toe14/双腿交叉.tsv SHA-256 d95f0ffd45c9924dc1b99490e86e4695a03e3ec684cc723418cd6fe92867dc6e
- R/k2006_toe14/双腿交点.tsv SHA-256 40b2941f559383a7bcc7c6f7f271c0934147dc6692c62e43964d05aadc1e2034
- R/k2006_toe14/双靴和小腿.tsv SHA-256 c613cb4dbfd02426b9cda5c8127803c808af39a18251c9114c40f904185ccaba
- R/k2006_toe14/右手与腰封-private.log SHA-256 6b943ff12829fbeed2fb168d5e293f2818447281ca6bd93614df852528415718
- R/k2006_toe14/右手与腰封.py SHA-256 b3bfaa0eedbbf5e7def30511452b57e00d9db797ecd0ea067901f2043b56ddef
- R/k2006_toe14/右手与腰封.tsv SHA-256 c922c880fb0cb94edba1a6e00889c9533473dc3ad3e2e2d7fcedaadb46a6ee1c
- R/k2006_toe14/右手复验.log SHA-256 10f236a94f15f417004c1783c549e64d74598a0238adccc2ded3ec0efdd23362
- R/k2006_toe14/右手复验.py SHA-256 cdc02f0e225a52e469914f27ae46b1bd23a0311b7b77cc266f71d0bfa427ae1a
- R/k2006_toe14/右手复验1.png SHA-256 1052321e4588cdd5aa4583f69c12a301f6d1720d81600cd2e11bdb3727dab075
- R/k2006_toe14/右手复验2.png SHA-256 6e88eb82af4400cbfeea2bfe4c8d92d6992ad00bc4a42cd3789ca5ea930a4e65
- R/k2006_toe14/右手复验3.png SHA-256 068039b4195238b0479dfbe8e2eff9d17ca042d3bd443be0fef87a2995a820ad
- R/k2006_toe14/右手复验4.png SHA-256 42de30013a8371d545cecba1e925933826e7e2d1be28eff5b769838f9dc702b6
- R/k2006_toe14/右手复验5.png SHA-256 bc6b1c08857bd479f2eda1181a526963b7d241259cf36ef336cc58f447a1dc33
- R/k2006_toe14/右手复验6.png SHA-256 b1aa13950a76be05934e09f82b0b23690d7fff22fd161aa17bc5e455f88f4faf
- R/k2006_toe14/右手复验7.png SHA-256 a33863534a84d8738622d9a20fc675bfef1324e1afd223666781e59d3af16ebb
- R/k2006_toe14/右手复验8.png SHA-256 3a6df81c73aa1122c06c371fb27455b2c06fb7da9c87c5ea3a1e5229517765c8
- R/k2006_toe14/右腕轨迹-private.log SHA-256 305533f47a626fa3a4475f6d31cf3c45f98b5c51fabdeed68a9feef24d82c659
- R/k2006_toe14/右腕轨迹.py SHA-256 f2ff43b5148a00a1658ab74df6a22dc9bd838c84d5dc39e8e8260c3a758b2d11
- R/k2006_toe14/右腕轨迹.tsv SHA-256 68d7c55ca5eabf74c391612fd3ba881abf0536cd96e76272edb4342f07f805d0
- R/k2006_toe14/右膝与靴尖.png SHA-256 1682a1003a5c7af96be446a1a225fb222cdace81ea1b8f254dbef51ee5423d93
- R/k2006_toe14/右臂右腿净空.tsv SHA-256 cffc1ac8ce039689773dfa20cb125072d2456330f4c0b1903cc29e27205d166e
- R/k2006_toe14/右臂复算.tsv SHA-256 d03e1ae26ae6c68800504c7f6606093abccf6b3a5b9b4f7fe98528828fd129d7
- R/k2006_toe14/复核双腿.py SHA-256 0b6fb47813ba0f157eea24b5a2be11e13cc7801408878702ee4cec7c11e38774
- R/k2006_toe14/复核右膝.py SHA-256 31aacf2455d4601117130e268de0ee38762c66cb83a70a43767c68c73f6ce04a
- R/k2006_toe14/复核表面-private.log SHA-256 00ad121f56abb4512dd5bcbcb79a912f8f0cf628953f61970531ec725ea10cbe
- R/k2006_toe14/复核表面.py SHA-256 02c1ddd91e98ea36b23dfc305b0bcb60f27d9a69987d62f9d6eabf477b5ef0cb
- R/k2006_toe14/复算左膝与左臂.log SHA-256 8bcead7dc534d03e2cd306d54405ff773d24a34075c1ddd24528136ef7501d09
- R/k2006_toe14/复算左膝与左臂.py SHA-256 91a7bb4c845a3f579d20600370d6245dae99d74621120bb9432029c94ced4675
- R/k2006_toe14/小数帧转向复算.tsv SHA-256 5a77f162ebcd1397174aa90330d09d7a91208579505adea2f830c3e07c14ac2a
- R/k2006_toe14/手部余帧.jpg SHA-256 7e60662f3ac91ecdbca2d7b8c7311b869a04d377d233e5ff40c023428598fbef
- R/k2006_toe14/指尖与腰封径向-private.log SHA-256 c39dd73d0bb7d52e1d8502541130215c83d50406aa72dc60e1245c7c57770d27
- R/k2006_toe14/指尖与腰封径向.py SHA-256 59f312d2570d9ec5844ddfd8eef7b1e1ab2acdf884a052915c4e083c46390ac1
- R/k2006_toe14/指尖与腰封径向.tsv SHA-256 244d8a2ec7ae676cc66cf2985d40f0760eb00b15731f6fb88d28e934fec58fe6
- R/k2006_toe14/支点图.log SHA-256 0e5948b2509ad6993e767056d914ce07789c809bf0df58d1704804437f79f333
- R/k2006_toe14/支点图.py SHA-256 44e050d02778a11c451d123156db484b2dc61b8b119d529f1d2e334458adabbb
- R/k2006_toe14/收步核验.jpg SHA-256 295baf2bd6e8d36c8bb45077d4c6049816c974ea0f27583fc0c7ad48828fa2f4
- R/k2006_toe14/旧交点复核.tsv SHA-256 f183a14e1d751af8971700a08a7927921ed7ae717b0ac13f87d97c0e0d3489e4
- R/k2006_toe14/核对左臂-private.log SHA-256 8bcead7dc534d03e2cd306d54405ff773d24a34075c1ddd24528136ef7501d09
- R/k2006_toe14/腰封交点.tsv SHA-256 62d2ab4efda1c1b12c76a863896e6e9da17efe4e43ad1bc119eecff33de6115e
- R/k2006_toe14/表面交叉.tsv SHA-256 cafc3faebf13bc7a279139437ee36d1902b439dd606c1d832b8c5871c2c2d548
- R/k2006_toe14/表面交点.tsv SHA-256 200a39e8e9d9b3e51176f23914908b9970633f98b25dc0e296f52783d6d9be1b
- R/k2006_toe14/逐帧右掌与食指-private.log SHA-256 784959e70b02866234cd6ce8400484afa4f7ed3a0e0d4d0c5ecbc6c74016efe5
- R/k2006_toe14/逐帧右掌与食指.log SHA-256 dc506ba14e556dac3bfbaa8dd36cb7fab6af64ea6539223dc42f01e33b9972ca
- R/k2006_toe14/逐帧右掌与食指.py SHA-256 c9be87ebf3df7841da248fb840c536e3e4780ae54c181b9c227ca1c0d3566b33
- R/k2006_toe14/逐帧右掌与食指.tsv SHA-256 2c79502aeecd3b740864df1759ad61f8dadff663e889209a4f1c3acb1f69f077
- R/k2006_toe14/重复实播.json SHA-256 c8fceb20d497e6c8d46859e8e3e7e1d4529e0abe82aaf856d3dda8cce6c57e39
- C/actions/k2006_退走未成/Unity/toe14/k2006_toe14_Unity.zip SHA-256 8c0231da5346e08294de9e2bd095f83e85633cebb5807ee6fbf1a00518a3f633
- C/actions/k2006_退走未成/Unity/toe14/SHA256SUMS SHA-256 fa3af2bfb6c3c34040ca168f270395b5215257745c9f86ceaecfb09fd8e0f0cf
- C/actions/k2006_退走未成/Unity/toe14/k2006_Wide_Composite.mp4 SHA-256 b74e1daad72f359153348a709aa4d204c23a5da614152a1c83389823ad87f362
- C/actions/k2006_退走未成/Unity/toe14/k2006_Wide_White.mp4 SHA-256 023da5b2cbdd6bf432d2072f172d522180f875d6b7f3b1c0ffbd0aa3ae82f694
- C/actions/k2006_退走未成/ref/flee128_a.mp4 SHA-256 10eb3816a7e69d80046b98e02851fef771754d167887384d92af13d93408cf30
- C/actions/k2006_退走未成/ref/右手复玩记录.md SHA-256 aaae68826c23e592e2c0f6360413c2c86472a2df58b0bad0383cf8575ac9c19f
- W/takes/flee128_a/frames.dat SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_a/inputs.txt SHA-256 fec8f85862b669bcdcdfbaa93276d780434e1ff213d9bad6d5e5359a8905d9ea
- W/takes/flee128_a/events.tsv SHA-256 d484492e937ac138eba70a957b44b3637fb2a00a061e8c3bc6bad28ca346be0c
- W/takes/flee128_a/1.rpg SHA-256 084cbb6c664b32da1217e3a9e54f1fc716fca4f16b2067e816c278a6e9b8a5a4
- W/takes/flee128_b/frames.dat SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_b/inputs.txt SHA-256 fec8f85862b669bcdcdfbaa93276d780434e1ff213d9bad6d5e5359a8905d9ea
- W/takes/flee128_b/events.tsv SHA-256 d484492e937ac138eba70a957b44b3637fb2a00a061e8c3bc6bad28ca346be0c
- W/takes/flee128_b/1.rpg SHA-256 084cbb6c664b32da1217e3a9e54f1fc716fca4f16b2067e816c278a6e9b8a5a4
- W/takes/flee128_f/frames.dat SHA-256 dfcb7d570b0d6a20a8db89a9601be27a8d35d3584cad4e3d6a9fcb560417adcf
- W/takes/flee128_f/inputs.txt SHA-256 fec8f85862b669bcdcdfbaa93276d780434e1ff213d9bad6d5e5359a8905d9ea
- W/takes/flee128_f/events.tsv SHA-256 d484492e937ac138eba70a957b44b3637fb2a00a061e8c3bc6bad28ca346be0c
- W/takes/flee128_f/1.rpg SHA-256 084cbb6c664b32da1217e3a9e54f1fc716fca4f16b2067e816c278a6e9b8a5a4
- W/runtime/blind_floor128_2006_toe14.log SHA-256 7c5a1d12b8d7c5cb39552531624354f75b07777e0296aa4e0f28a9c903edfb78
- W/runtime/blind_floor128_2006_toe14_scrub.log SHA-256 825e9b22cd5693e9c92004d4df1e97fc3e5050c4070021f85380f0f0a39354e6
- W/runtime/blind_floor128_2006_toe14_wrist.log SHA-256 c6e2bb04012a11ae374df34a9e6ecb5a42ba055b3c9f9535abb81fa5ef8552fa
- W/runtime/blind_floor128_2006_toe14/_internal/performance/renders/proof/k2006/cameras.tsv SHA-256 914176e9c1823f3c73203326d1ac9ebafbd66ee648a77a9b4e60182d2372317a
- W/runtime/blind_floor128_2006_toe14/_internal/performance/renders/proof/k2006/contacts.tsv SHA-256 cb7012c065fe63bef4e63887b564b7a1be184b47cec949b8aca288171985a5ad
- W/runtime/blind_floor128_2006_toe14/_internal/performance/renders/proof/k2006/ground.tsv SHA-256 2b13f63a6d96f1024ac147c2b23e7984c75845414f70eb77e4484fd0896b6aef
- W/runtime/blind_floor128_2006_toe14/_internal/performance/renders/proof/k2006/limbs.tsv SHA-256 44709ce66cb7e3c76abd0cbacbe6a3a377460fc3c80d7387e658d245583a06e1
- W/runtime/blind_floor128_2006_toe14/_internal/performance/renders/proof/k2006/motion.tsv SHA-256 5437c32d9bb1c7f439df1b2459be4ba8238405418177d16f829e3fdaa4284857
- W/runtime/blind_floor128_2006_toe14/_internal/performance/renders/proof/k2006/transition.tsv SHA-256 d9816bf64bf3242637c32855df4d89ba8ef5b5dc6e8eecabad8eae6dc4c4d1cc
- W/runtime/blind_floor128_2006_toe14/_internal/performance/renders/proof/k2006/reopen.txt SHA-256 903885d01b5dc2f7e0c8aee2ca2df1ca1ba1bc1b4912f7b1b49406e772710580
- W/runtime/blind_floor128_2006_toe14/C1Motion/Assets/C1/Consequence.cs SHA-256 3d9ce620d8ba545af818f041fe367dde7ef8082653d3ac9a28d034556e505b70
- W/runtime/blind_floor128_2006_toe14/C1Motion/Assets/C1/LibraryC1/k2006/k2006.anim SHA-256 e4fc3fe7f4fb0e99796e98895d7a5428abf2797f3702d99b59bfe2d8cc6e4897

独立复核人 floor128 · Codex · toe14。
