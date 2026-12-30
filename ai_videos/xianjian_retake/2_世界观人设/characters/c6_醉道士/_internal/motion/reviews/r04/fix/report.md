---
worker_id: r04
stage: 2
role: validator
level: motion
work_unit_id: k6002
status: complete
blockers: []
confidence: high
---

# 酒剑仙第二次饮酒取证与导出预览恢复复测

2026-12-30，独立审查 r04。C 指 c6_醉道士，M 指 C/_internal/motion，R 指 M/reviews/r04，X 指 R/fix。本次只复核 k6002 的实机第二饮、案面说明和全角色共用的编辑器修订。未读其他审稿人的意见，未改工程母本、发行包或送审档案。

| 范围 | 原作 | 动作 | 彩色 / 白模 | 工程 | 电影主图与图组 |
|---|---|---|---|---|---|
| k6002 醉仙封魔大法 | 第二饮索引通过，其他沿用 | v008 通过，复对轨道 | v008 两版通过，沿用 | v008 沿用，另测 v009 共用项通过 | 主图 v5 与当前 9 张通过，沿用，另核案面说明 |
| k6003 空中落剑救场 | 沿用通过 | v008 沿用通过 | v008 两版沿用通过 | v008 沿用，另测 v009 共用项通过 | 主图 v4 与当前 9 张沿用通过 |
| k6004 飞仙术 | 沿用通过 | v008 沿用通过 | v008 两版沿用通过 | v008 沿用，另测 v009 共用项通过 | 主图 v1 与当前 6 张沿用通过 |

v008 是表内三条既有交付片的工程版，v009 是另行复测的工作工程版本。本次未制作新视频，没有把原 v008 交付改记为 v009 输出。另 18 项只核实共用编辑层，不替这些动作补写艺术或剧情判断。Web 导航、刷新与人工批准由统筹另行核验。

## 前轮证据

先核 R/blind.md、R/report.md、R/retake/report.md、前轮清单与实测摘要。M/history/v008/k6002/r04_retake 的正文和送审清单分别与上轮锁定版本相符。X/inputs.json 固定了本轮初次核对的 109 份材料，X/first-index 保留收到的图注修订前正文与 v04 记录。原片、双片、主视觉、其余现役电影图和 k6002 机位没有变化，按上轮结论沿用。未重写盲记，也未将旧片登记成新的亲自复玩。

## 实机索引和案面

**实机可见。** 直接读 baseline/altar 与 r129_balance/altar 的 frames.dat 和显示时钟。首轮 G06 v04 每格的 320×200 原始色值、帧号、毫秒与正文的 20 条说明均有对应，v04match_altar.json 的 32 组基线和复玩帧全部逐像素相同，后者时钟多 800 毫秒。曾有图注过早认定看见剑，核对相邻原帧后已反馈。原始证据一致，无须把同一索引再录一遍。下列毫秒使用基线时钟。

- F249（6.044 秒）壶已在嘴边，F250（8.044 秒）放下。F278（10.620 秒）壶仍在身侧，F279（11.020 秒）起再次仰饮。F281–285（11.420–12.220 秒）是第二次饮酒内部的有效取样。F282–285 交替使用两个画面，未把每次刷新当成不同次饮酒。
- F286（12.620 秒）壶降下，另一手伸出。仅据这一帧无法确认剑身。F287（13.120 秒）与其相差 12 个像素，在原画 x=220–227、y=101–105 出现白色短刃。F288（13.220 秒）斜剑清晰，F289（13.320 秒）角度再变。本人另看过整幅原帧放大图，见 X/drink.png、sword.png 和 286.png 等。
- **排演与推断。** U61 和 U214 是两次仰饮的表演参照，U223 起接举剑。帧号属于 30 帧制的 v008 表演，不能反推原作角色的握持细节或逐毫秒时值。两次饮酒的原片索引已分列，未再把第二次仰饮归到 10.120 秒以前。
- **电影说明。** 原轮已看到主图及过程图有两、三枝香和符纸摆位小差。当前说明提示差异，并让接戏以 U520 主图为准，符合使用边界。微差仍在图片里，此项仅确认文字提示与沿用依据。

### 现行页与图注结论

**v05 复核通过。** v04 的 F282“壶口朝上”和 F286“放下左手，见剑”超出了单帧能显示的细节。原图、旧文与原始记录保留。现行正文与 G06 v05 分别写明 F282 壶贴唇边、F286 壶放低且右手抬起、F287 白刃初显、F288 斜剑清晰。已实际看新版图，重新取原帧比对全部 20 格和每行图注，均与新页、v05.json 及原帧一致。v05match_altar.json 与 v04 对应文件的摘要相同，重验后仍为 32/32。当前 k6002 的 pack.json 绑定本次核准的页面、G06 v05、v008 压缩包、两版与电影图片。

## v009 共用编辑器

**修复通过。** v008 在编辑器预检结束后会把 0.25 倍循环预览改成 1 倍且不循环。此次单独考查导出返回后的设置和编辑值是否保留。

1. **包内源码。** 独立对比两个 ZIP 各 65 个成员，无增删。只有 C6Motion/README.md 与 C6Motion/Assets/Editor/Export.cs 内容发生变化。v009 中 RenderSelected 以 export 模式进入 RenderWithPreview。后者先保存速度、循环、播放状态、帧号、相机角度与原始层，再克隆层执行导出。finally 先暂停，再恢复原层、机位、速度和循环。如果原来正在播放，会先恢复播放、再回到原帧，防止末帧被 Play 自动归零。Stage、动作、相机与 C6Player 实现均未变。
2. **独立原样重开。** 从 v009 包解到 r04_copy9，独立 Unity 6000.7.1f1，Direct3D 11，Assets/Scenes/C6.unity，场景依赖标识 8fe16b62b001adae6328dd5dbc7dc392。本人执行 verify，k6002、k6003、a612 共 1614 帧重新求值，均有 DONE 与 FINISH。M/takes/r04_open9 下的三组默认表、带编辑值的表与参数记录和对应 v009_clean 相同。三条原样预检分别恢复为 U520 播放、U250 播放、U87 暂停，速度均为 0.25 倍、循环开。这里的 verify 内置预检使用 trace，真实入口另测如下。
3. **共用轨道。** 核验 M/checks/v009/reopen.json 及作者干净重开的 v009_clean 日志、逐项回执和比较表。21 项的 adjustments、pose、contact、screen、swords 与 probe 在 v008_clean 和 v009_clean 之间摘要一致，三项带修改值的追踪记录也一致。另读全体 6252 行调整表，零修改、窗口外、仅视线均通过，左右手偏移和半窗幅度未超界。以上覆盖共用求值和编辑修正，未把作者的全项自动重开写作本人原样重开的范围。
4. **本人直接运行 RenderSelected。** 另从相同包解到 r04_probe9。仅向此第二副本加入测试，确认 RenderSelected 和 RenderWithPreview 两个方法的源码未变。禁用诊断图片写盘，在调用编码器之前用实际层快照截停。异常分支在预检播放推进至第 2 帧、速度及循环已临时改动时抛出可辨认的测试异常。实际记录见 X/probe-used.txt、instrument.py、injected.json 及 X/check/各条目/states.tsv。未进入编码器，未产生新片，也未测试编码器本身的异常。
5. **实测结果。** k6001–k6007、a611–a624 共 21 项，每项在播放和暂停两态分别跑一次正常预检、一次中途异常。每次初始为 0.25 倍、循环开、侧机位、裸动作与白模，fx 和 response 关闭，另给右手局部 1 厘米、左手局部约 4.69 毫米及视线编辑。成功预检从该项峰值进入，异常从暂停首帧或播放末帧进入。42 例正常和 42 例异常均保留原有帧、角度、速度、循环、播放或暂停、层对象及数值、最终姿势。正常时编码前的设置与目标导出层逐字节一致，未强开 fx 或 response。每项由播放或暂停状态进入时的预检姿势轨道逐字节相同。异常只留下第一行姿势，没有走到编码入口。84/84 均通过，未出现上一版预览重置或先前手位被清零的问题。

| 左右手与视线试改项 | 成功进入帧 | 相对默认产生变化的范围 | 异常恢复暂停帧 / 播放帧 |
|---|---|---|---|
| k6002 | U520 | U508–532 | U0 / U1061 |
| k6003 | U250 | U238–262 | U0 / U353 |
| k6004 | U288 | U276–300 | U0 / U707 |
| a612 | U87 | U75–99 | U0 / U197 |

设置的影响半径为 0.42 秒，每项实测变化均局限在中心左右各 12 帧。k6003 U250 的右手测试量沿局部水平轴，实际位移约 0.010000 米，右掌高在预检前后同为 0.028688 米。此处没有把手部变化误作垂直离地。X/results.json 逐项列出比较数值与对应摘要。

## 未决边界

本轮两项授权复测无阻断。案面小物本身仍有差异，已经明确接戏锚点。上轮 k6003 露鞋时地面投影同时出现的轻微记录沿用，未列入此次修复。仅审查本次交付和预检状态，不作实际新编码、Web、人工批准或非本组三条的艺术判断。

## SHA-256 封存

以下路径相对 C。前两轮结论与本次旧索引按历史来源列出。三组 v008 的主图、现役电影图和实际双片均沿用之前的实播及审图判断，本次核对文件摘要。

| 文件 | SHA-256 |
|---|---|
| _internal/motion/reviews/r04/blind.md | ba56f34e2e0d7198ceef49e6d73bd02cdb31c5331b54c748d391e9bf04001fd0 |
| _internal/motion/reviews/r04/report.md | 2fa3a61bb0566fc6007acc584330ca54be21beaf1bb046aed82ed9d5b8699f4a |
| _internal/motion/reviews/r04/retake/report.md | b45b65351e5520d2f95c3e79079bb50e6b236e4d9c49560a4fa74ddf01b9123a |
| _internal/motion/reviews/r04/retake/inputs.json | 36eb806aa8ea0131fa1e5addf8cca77a2e00ffae47caef33357497edde1b67c9 |
| motion/v008/C6Motion_J43_v008.zip | 96595ad3caf0726d014f7cc1ae01f70402787a565ee6c22ef6bd39139e8eb88b |
| motion/v009/C6Motion_J43_v009.zip | 752d8de7ffd35da80018b0c08e1fd7bcb9dfe38299510efb5ca6965273152159 |
| _internal/motion/history/v008/k6002/r04_retake/k6002_醉仙封魔大法.md | 47859072cc4c776e56c67a286fe146579fbddeb519ce4a1cee3f568cb4075a2a |
| _internal/motion/reviews/r04/fix/first-index/k6002_醉仙封魔大法.md | d3e816cef5d4e5e1cf7c8b374ecc1eef4b3d3df448f1ff93530425c18b35289b |
| skills/k6002_醉仙封魔大法/ref/observed/v04/G06_altar.png | 266d9911b0e06129903e56ceb80c4fb38489d3941afb009f2decb9727dfdcbf1 |
| _internal/motion/checks/observed/v04.json | 451db6a9ceffa3936ebe700b07e82bb9c9ffca8ac8721b7cdb5850547c14b849 |
| _internal/motion/checks/observed/v04match_altar.json | 5f6e779bc2623e772a173c4ef81a1d12ee1c87b8b09a5fc918c7ab3d678207d4 |
| skills/k6002_醉仙封魔大法/k6002_醉仙封魔大法.md | 23044ee36265b2add408c233fb2ec9bf3d0284c505b51833cf38c51e0bc0f561 |
| skills/k6002_醉仙封魔大法/ref/observed/v05/G06_altar.png | 008841ebab599455daf256ddc7eb8cd55471efa33e39fc800732f8bc4407fa49 |
| _internal/motion/checks/observed/v05.json | e1c863cfcdbd55a5f93d5e400c740de37dc4041b6cd445f71d5e74ddf4c15179 |
| _internal/motion/checks/observed/v05match_altar.json | 5f6e779bc2623e772a173c4ef81a1d12ee1c87b8b09a5fc918c7ab3d678207d4 |
| _internal/motion/checks/v008/k6002/pack.json | d989a5179fec64ac9b338c6e837353432863921f656480f1108d4c173fb88011 |
| _internal/motion/replay/baseline/altar/frames.dat | ff67d8e5c96d6c3e9e5e9c1bddd9b0d39418891caed41168fc12c5f4c3d39444 |
| _internal/motion/replay/baseline/altar/scan.csv | 94123bae5a2cdb39e438668a0d3741b3e91ca27b9c88bed1acc7535908ee3a55 |
| _internal/motion/replay/r129_balance/altar/frames.dat | 6a07a01b1b55fa6c8a4d987b41677b19e62f4f0155a2470ca1638c457aca6349 |
| _internal/motion/replay/r129_balance/altar/scan.csv | fd08bc5b2f9a792988136ec8c37591821bad93483b2d832f95cb70669a1b3092 |
| skills/k6002_醉仙封魔大法/ref/unity/v008/color.mp4 | 1f3005c78cc001f2a196b0794569b91d5d44708ec0965451205f17b6b7a0fcd6 |
| skills/k6002_醉仙封魔大法/ref/unity/v008/white.mp4 | a40d223c3f89f2f620a2688ba6e4f857063acd5bfecb4a2f49104b09455b617c |
| skills/k6002_醉仙封魔大法/k6002_醉仙封魔大法_peak_v5.png | 90be62dcfc119923ecdfe8da210a3e43028adaf10a9bb783a3e3b87e4b56a2a9 |
| skills/k6002_醉仙封魔大法/ref/film/v06/wine.png | 223c363e0baa4950b039516182430b464c397b70f8be9290d0252df55305df80 |
| skills/k6002_醉仙封魔大法/ref/film/v06/raise.png | b5d5bcbf1f3d2d88710b4c75f9bc5af53e113413a8abef4a3262539ac7aee66f |
| skills/k6002_醉仙封魔大法/ref/film/v05/ember.png | 9413fb6af9a51f615c97a74b2e70741dfd1eb13855621d9675d40e1544255728 |
| skills/k6002_醉仙封魔大法/ref/film/v06/second.png | 66ed47a07f2a63653c2f99d0c2774be0dd9f3f1c06bc7caf5d9d1a4ddb67f2e8 |
| skills/k6002_醉仙封魔大法/ref/film/v06/third.png | 72a974d67feb9d381b9dab6578cc9cb1715bbfae59d878232549d6351d21f1d8 |
| skills/k6002_醉仙封魔大法/ref/film/v06/back.png | c1fb55c5c00e61a003b177730e740ebe32fc901cb8a39d29b4205150e898fa05 |
| skills/k6002_醉仙封魔大法/ref/film/v06/break.png | b7330e77a83dc7fdde7476e5c08e57454e2182be28d3f26fa15499a60c9f3c7f |
| skills/k6002_醉仙封魔大法/ref/film/v06/sleep.png | 58b46d39e9aebde7029c406796aabd2025fbfb0bae1c59929ec1e06a7e440fb7 |
| _internal/motion/history/v008/k6003/r04_retake/k6003_空中落剑救场.md | 69da2ef76fe17f0d37029ffa43d1b4347ca039cf98bc0dcda6584e9ca60902c0 |
| skills/k6003_空中落剑救场/ref/unity/v008/color.mp4 | 6071adbfa32f2b9f631c2d8cdacdeab58006505c46d32ec3d44b853ae9f4c53c |
| skills/k6003_空中落剑救场/ref/unity/v008/white.mp4 | b4dc7dc53d0f7d2d699bb9fc2d81cb11217a0fb87be391c277429e9409c2c0eb |
| skills/k6003_空中落剑救场/k6003_空中落剑救场_peak_v4.png | 4fdc7ffae5f2b2dee9dbd33e26bb488583f29891918ae8048c1453dccf0ccecc |
| skills/k6003_空中落剑救场/ref/film/v04/sky.png | 9923cfa72adffc20dfc4531ca44ea829c8d28c64ea283efb29e29fbecfd3d2c4 |
| skills/k6003_空中落剑救场/ref/film/v06/canopy.png | 96e0b4de001ea9be8cd3db245118271d80b68fd10fd8ae7b6dfd377dd527dcac |
| skills/k6003_空中落剑救场/ref/film/v01/close.png | 4bb001b309b436e673d1845287ebf5d28f3ed83a6b11f0951684a3132f58b740 |
| skills/k6003_空中落剑救场/ref/film/v06/arrival.png | d6816eb81feacb39817749c013a01bda0f3d5cff7b0a034bbaf67e3ce70b8fb8 |
| skills/k6003_空中落剑救场/ref/film/v05/beyond.png | 78b6354fdd91923f99908e2b3c85d096289421ae3bf86c874140ffb2c07be466 |
| skills/k6003_空中落剑救场/ref/film/v06/palm.png | 5e45d5b1fab4a32232fe783b7bf106c70970eeccd69349bf6529d723593d4403 |
| skills/k6003_空中落剑救场/ref/film/v06/look.png | 680337bc20498b39638699a40b03e668ed7b81f46b714401e7a527a67e6fec9e |
| skills/k6003_空中落剑救场/ref/film/v05/stand.png | bcd4657bbee5518992f52681f130a1bbbc6101b504ce2bb33a2d6c599f0b1819 |
| _internal/motion/history/v008/k6004/r04_retake/k6004_飞仙术.md | 3032df71385c3b4767b2c4426e5a09eaf25a541ef9dbfd7e0c0dee6625ce0873 |
| skills/k6004_飞仙术/ref/unity/v008/color.mp4 | 0aa3450e5e9a068d01a54c2b1ec0f40e15643db93ecf221160df7a31d6a4f039 |
| skills/k6004_飞仙术/ref/unity/v008/white.mp4 | bdbc270e8d944ffa08cd70c2212452dfed37f9e5c871721aa099dfcf61d8bf31 |
| skills/k6004_飞仙术/k6004_飞仙术_peak_v1.png | d36f034a89ec3dd9b01a5292c6b8cc32ddaefe341876a54e0acfde3e2be9d062 |
| skills/k6004_飞仙术/ref/film/v04/leave.png | ce8c179199e6d13a01c2cc4689943eab968960791ab2a4a9067e8110181dc874 |
| skills/k6004_飞仙术/ref/film/v03/journey.png | 16e5787d941df2298befc71fd24186bcafe3110267b322d895f7c7d8c32d333b |
| skills/k6004_飞仙术/ref/film/v01/close.png | cf8a174c5da34546bef064abbf5e7cb2c7967f94e9392d1cd8edbc2f2d2d3504 |
| skills/k6004_飞仙术/ref/film/v01/reverse.png | 573ba3d6967450a8b024ede3f084eb26adf8b4df8c4f8ceb63b5ab8a136fb327 |
| skills/k6004_飞仙术/ref/film/v04/arrive2.png | de6392f40007695c8aa19243f2c02402a999bf0d807ea35461b84b9c283aa629 |
| _internal/motion/checks/v009/reopen.json | bb915cdcac067aeeb4c76ad1b2418a0c8289452739937479dfafc6859515db2a |
| _internal/motion/takes/r04_open9/verify-20261230_010512_501.log | 2e59cd0a9058e867efdf44161e97deff97872aaa6ba6394b4406d5fd8356aac5 |
| _internal/motion/reviews/r04/fix/check/r04fix-20261230_011609_554.log | d448a69151cfdc484fa290527ce754679a7a6c23b521fb4a653059a576418f1f |
| _internal/motion/reviews/r04/fix/inputs.json | e354d8f06acf00db1462f49410f0d792af9eb6cbe9ebd312b21de121fb413958 |
| _internal/motion/reviews/r04/fix/packages.json | db71b4cda67484e8e5a4fb29160bca82422844e0d9b9a81c87ed30c3a12b11f9 |
| _internal/motion/reviews/r04/fix/raw-result.json | 05925a4eca70db82c478ebd44a78a1b045d4beb90518a01bdaf575df3043d458 |
| _internal/motion/reviews/r04/fix/followup-v05.json | 5458b285e8292f3d6ffc62c47b7bbe275bee9a5ba8b2166cbb1f99fbb6fdb296 |
| _internal/motion/reviews/r04/fix/tracks.json | b38bd753d34293ff5f8bb6e93cd7f9d86bd938b2ec20a03d31896baf2299d905 |
| _internal/motion/reviews/r04/fix/instrument.py | 1275f1e268dc643ffbb6b2960c4db8e4e1880fb5f80a20003cee2dd231e2dcbb |
| _internal/motion/reviews/r04/fix/probe-used.txt | afe4ec3fcd9f44d1413a51596d84a777476d8dd557949877ac0eb6742edb61a8 |
| _internal/motion/reviews/r04/fix/injected.json | 826c2841a181a59865bdcadd337958adfaf9c947bf483e70ca3d8b1764b5acc0 |
| _internal/motion/reviews/r04/fix/check.py | 5b39db4cf27e66e9f9ab7746205798509c74f53f9421b6ec0a5aa14bb473b6ba |
| _internal/motion/reviews/r04/fix/results.json | db89a429b3a9cb91ada8b042497d6787fa41e97bd5fb5df38f6c651071bb3e16 |

交卷重核，现行 v05 图片和对应正文、送审清单、原始证据、两版工程包、沿用的 6 条视频和 24 张现役电影图均与所审版本相符。
冻结时间 2026-12-30T01:31:12+08:00。
