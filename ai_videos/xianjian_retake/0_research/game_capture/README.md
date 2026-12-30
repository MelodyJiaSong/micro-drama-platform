# 《仙剑奇侠传》游戏取材规范

## 原作还原度

[荷叶水阵实机与预演对照](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=fidelity&audit=lotus) 在「1_资产库 → 原作还原度」。本剧新采集和改编沿用以下做法，旧片未对照的部分不推定通过。

1. **采集。** 正常玩一遍，另走岔路、重复交互，再改一个条件复玩。保留触发前、触发中、触发后连续原帧和事件时间。给移动镜头额外留停步观察，避免背景滚动掩盖局部变化。
2. **先看原作。** 分镜前全画面逐帧扫描，不预先圈定目标。先找动了什么，再找相邻什么没动。另查全局移动、零散消隐、颜色渐变、音效及切镜处。只把变化当候选。未观察到不能写成原作不存在。
3. **登记。** 每个选段至少对应一条原作事实，标记时间、复玩条件、证据和不确定处。按事实关联资产和前后状态，再写预演机位、位置图、提示词、改编取舍与责任环节。刻意删改有明确依据时标为改编，待确认的差异不能自行豁免。
4. **独立对照。** 同一位独立审查者先只看原片，冻结带时间的观察，再看预演和拟用输入。记录取样密度与盲区。分歧回查原帧和事件。独立记录缺失、输入过期或片段未覆盖时标未完成。变更影响到的层次重新审查，不能复用旧签名。
5. **送审。** 有偏差或待核时可给问题对照，不能称还原合格。无关场景不套用本场数量、颜色和节奏。使用原作、预演、生成条三个不同版本时，实片另验。

在仓库根运行，令 `$g='ai_videos/xianjian_retake/0_research/game_capture/_internal'`。所有过程数据放在对应事件的内部目录。

- 新录像执行 `python "$g/fidelity/scan.py" <单段录像> <变化记录.json>`。原始录制有事件索引时优先按原时钟读取。检查 changes、wide、scattered 和 pulses，记录阈值及覆盖时间。压缩噪声、运镜和采样不足时回到原帧。
- 以 `fidelity/lotus/notes.json` 为字段示例，为每场独立保存原作观察和对照表。独立审查分两次提交，绑定源文件摘要。依照 `fidelity/report.py` 关联本场的机位和确定性判据。该脚本只复现本场；其他场景须重设判据。将报告路径和摘要登记在本剧 review_navigation.json 的 fidelity 中。
- 本例重放依次运行 `python "$g/fidelity/lotus_scan.py"`、`python "$g/fidelity/report.py" --register`。源变更后先重新生成独立证据。不能为了过检而改审查锁。
- 新改编交付前执行 `python "$g/action_review.py" <实机或预演目录> --require-fidelity`。分别核查原片和预演。无报告不放行，材料变更时重新核对。未登记历史资料保留原有技术检查，不能据此宣称已还原。

## 最新取材 · 将军冢东廊到锁妖塔

[按台词、招式与场号查找](http://127.0.0.1:8797/)　·　[三条速看与全部连看清单](后续实机取材.md)　·　[酒剑仙传艺后的三招实战](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/field_trial)

G220–G558 按地点和事件收录，暂不分集。已到镇狱明王放行之后，下一场从 G559 起。

## 剧中动作与实机对照

每次送审同时给出两个能直接播放的链接，先给当次的实机取材，再给对应的改编预览。两边要能回跳。实机放在「0_游戏素材与调研 → 实机连看与复战」，并在对应的人物、道具或场景卡放关键时点。改编沿用所在模块。不得用审看页的通过按钮替代观众意见。

本次样例可看[泉边与客栈实机](http://localhost:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_spring_game)、[泉边改编](http://localhost:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/first_meeting_zl75)和[整集连看](http://localhost:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep03_island_full)。

1. 先看本场剧情触发和实机事件记录。把台词之间的停顿、画外动作、相邻音效、光效、位移、角色消失与重新入画逐条列出来。对白清单不能代替动作清单。场外剧情和战斗菜单的同名技能分开录。
2. 关键动作至少两次独立重玩，从触发前录到反应结束。第二次换停顿、走位或战术。给原速连续段保留时间轴，短动作另出慢放，注明声音来源。记录采样、原帧、技能号、每次效果出现的时间和对应角色。没拍到起手，就注明画外或待补，不能拿另一场的动作冒充。
3. 每场自行列要核对的动作。对照两次事件日志和可见画面，区别游戏实况与改编。先判断什么时候出手、几次、从哪边来、对方如何躲、结果是什么，再决定怎么剪。多条记录同一毫秒时，以该时刻最终显示的一帧为准，保留原始记录。
4. 新动作资料沿用样例的 `_internal/capture_plan.json` 和 `_internal/evidence.json`。本剧的核对脚本从各次实录重新读时间和音效，核对短暂画面、分解图、重复触发、原速、网页时间线和互链。次数与节奏只属于该场采集计划。不能拿机器通过当作动作表演已被人认可。

从仓库根运行 `python ai_videos/xianjian_retake/0_research/game_capture/_internal/action_review.py ai_videos/xianjian_retake/episodes/ep01/previews/ep03_spring_game`。核对其他场时替换最后一个目录。再打开左侧入口并实际播放，查看起手和收尾。

一次走一个地点。原始截图、实际游戏声音和对白是改编时核对空间、动作和人物关系的依据。页面上的「通过」只表示本场参考资料已由用户看过，不代表成片审查或对外使用授权。

## 从 G120 到 G219

[一百文 · 真人造型关键帧](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_59) · [剧情剪辑 · 林家堡到将军冢 · 48分59秒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_58) · [同一场战斗的两次结果](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_57) · [将军冢东廊](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=game&scene=G219)

实机编号和改编集数各自连续。剧情剪辑分 20 章，从 100 场实机中剪出 137 段。每场下方三幅分镜可点，播放器跳到剪辑后的对应位置，图旁是原场秒数。在左栏「游戏素材与调研」的「实机连看与复战」中，展开「分章剪辑」可单看每一章，视频下方有对应的真人造型或环境构图。展开「实机原片」可核对完整录屏。实机 21 至 40 合计 88 分 17 秒。

如果只看三处，先看米铺开价一百文，再看黑水镇用糯米，最后看同一存档的两次交锋。游戏的回合顺序和用药时点留在原片，分镜里的掩护、视线与光影是改编设想。

| 分章剪辑 | 完整实录 | 场次 | 原片时长 | 剧情剪辑起点 | 剪后时长 |
| --- | --- | --- | --- | --- | --- |
| [第 21 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_60) | [实机 21 · 冬梅看见的脸](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_29) | G120–G124 | 04:10 | 00:00 | 02:43 |
| [第 22 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_61) | [实机 22 · 你怎么也来了](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_30) | G125–G129 | 04:16 | 02:43 | 02:31 |
| [第 23 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_62) | [实机 23 · 隐龙窟的岔路](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_31) | G130–G134 | 05:15 | 05:15 | 01:22 |
| [第 24 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_63) | [实机 24 · 贴着岩壁走](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_32) | G135–G137 | 03:56 | 06:36 | 01:01 |
| [第 25 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_64) | [实机 25 · 石台后的伏击](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_33) | G138–G140 | 04:50 | 07:38 | 00:59 |
| [第 26 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_65) | [实机 26 · 谁是灵儿](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_34) | G141–G144 | 05:00 | 08:37 | 02:48 |
| [第 27 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_66) | [实机 27 · 先救人](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_35) | G145–G149 | 05:05 | 11:25 | 03:16 |
| [第 28 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_67) | [实机 28 · 白河村的长队](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_36) | G150–G156 | 03:43 | 14:41 | 03:00 |
| [第 29 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_68) | [实机 29 · 一百文一包](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_37) | G157–G161 | 03:53 | 17:41 | 02:43 |
| [第 30 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_69) | [实机 30 · 我们一人三样](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_38) | G162–G166 | 03:38 | 20:24 | 03:03 |
| [第 31 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_70) | [实机 31 · 鹿兄，对不起](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_39) | G167–G171 | 04:56 | 23:27 | 01:47 |
| [第 32 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_71) | [实机 32 · 去请和尚的人](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_40) | G172–G175 | 03:30 | 25:15 | 02:44 |
| [第 33 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_72) | [实机 33 · 一声阿弥陀佛](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_41) | G176–G181 | 04:28 | 27:59 | 02:50 |
| [第 34 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_73) | [实机 34 · 和尚想下山](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_42) | G182–G186 | 03:26 | 30:48 | 02:30 |
| [第 35 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_74) | [实机 35 · 去拿剃剪](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_43) | G187–G189 | 04:11 | 33:18 | 03:09 |
| [第 36 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_75) | [实机 36 · 小石头下山](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_44) | G190–G195 | 04:16 | 36:27 | 03:06 |
| [第 37 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_76) | [实机 37 · 糯米和佛光](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_45) | G196–G199 | 04:33 | 39:34 | 02:07 |
| [第 38 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_77) | [实机 38 · 荒坟里的声音](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_46) | G200–G204 | 04:37 | 41:41 | 02:28 |
| [第 39 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_78) | [实机 39 · 守在墓门口](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_47) | G205–G212 | 05:27 | 44:09 | 02:08 |
| [第 40 章](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_79) | [实机 40 · 将军冢的机关](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_48) | G213–G219 | 05:07 | 46:17 | 02:42 |

### 打斗、道具与复战

实机收录 83 段遭遇及各自的音乐切换，含一次剧情触发。原件库保留 540 次我方行动和 448 次敌方行动的三帧对照。以下八段另取其中 169 次我方行动，画面和音效半速，配乐原速，分别点起手、出招、余势定位。黑水镇还有左右同步的对比版，声音跟随右边的复战。

| 打开拆招 | 时长 | 定位点 |
| --- | --- | --- |
| [半速拆招 · 半人蛇与金刚符](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_49) | 02:30 | 25 |
| [半速拆招 · 月如救人](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_50) | 03:38 | 25 |
| [半速拆招 · 罗汉围阵](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_51) | 02:31 | 27 |
| [半速拆招 · 对阵智修](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_52) | 02:12 | 18 |
| [半速拆招 · 糯米落点](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_53) | 02:13 | 22 |
| [半速拆招 · 再战飞头](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_54) | 03:02 | 19 |
| [半速拆招 · 受伤时的照应](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_55) | 02:14 | 14 |
| [半速拆招 · 东廊突围](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_56) | 02:58 | 19 |
| [同阵对照 · 黑水镇两次交锋](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_57) | 01:36 | 8 |

沿途人物按游戏署名保留，泛称按场次核对。演员定妆、声音、远景布局和游戏证据分别标记。新角色进入剧版对白前，先落实试镜和外形。

## 从 G020 到 G119

[林家堡后花园](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=game&scene=G119) · [回到改编](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=board) · [交接词](采集提示词.md)

首录连续 100 场，每批有原片、分离配乐和截图。前 20 组保留游戏原声、主线、岔路和路人交谈，共 96 分 12 秒。每场的三格取材板取自实录。点入场、场中或收尾，就能暂停对照。第 21 组是 G032、G033、G077 的复战，第 24 组是选角用的苏州原页。其他六组可逐招暂停，177 次我方出手各有三张原帧，右侧动作提示供改编时参考。点击画面下方原帧可暂停对应时刻。招式音效随画面降速，配乐保持原速。

| 打开实机取材 | 场次 | 时长 | 可定位片段 |
| --- | --- | --- | --- |
| [实机 01 · 她也只有我](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_01) | G020–G025 | 04:13 | 50 |
| [实机 02 · 锤、药和一叶船](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_02) | G026–G031 | 04:17 | 52 |
| [实机 03 · 荷叶迷阵](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_03) | G032–G036 | 04:38 | 54 |
| [实机 04 · 隔着树说话](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_04) | G037–G039 | 04:48 | 46 |
| [实机 05 · 我有名字](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_05) | G040–G043 | 05:07 | 61 |
| [实机 06 · 既不回头](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_06) | G044–G048 | 05:25 | 72 |
| [实机 07 · 忘了什么](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_07) | G049–G054 | 04:49 | 95 |
| [实机 08 · 赴三更之约](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_08) | G055–G059 | 04:29 | 119 |
| [实机 09 · 密道里的病人](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_09) | G060–G066 | 05:18 | 68 |
| [实机 10 · 来晚一步](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_10) | G067–G072 | 04:29 | 51 |
| [实机 11 · 掌柜的来了](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_11) | G073–G078 | 05:24 | 79 |
| [实机 12 · 娘留的手卷](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_12) | G079–G085 | 05:04 | 68 |
| [实机 13 · 树下的两个人](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_13) | G086–G091 | 04:18 | 60 |
| [实机 14 · 这回是真的](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_14) | G092–G095 | 04:44 | 71 |
| [实机 15 · 苏州城的闲话](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_15) | G096–G102 | 04:57 | 68 |
| [实机 16 · 一边是赌债，一边是药](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_16) | G103–G106 | 05:02 | 60 |
| [实机 17 · 为书生出头](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_17) | G107–G109 | 04:53 | 73 |
| [实机 18 · 擂台两侧](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_18) | G110–G113 | 04:49 | 65 |
| [实机 19 · 怎么成了姑爷](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_19) | G114–G116 | 04:24 | 66 |
| [实机 20 · 月下那一问](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_20) | G117–G119 | 05:05 | 62 |
| [复战 · 用药、投掷与合击](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_21) | 复战 | 02:24 | 52 |
| [半速拆招 · 道具与合击](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_22) | 半速动作 | 03:09 | 31 |
| [半速拆招 · 从林外到擂台](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_23) | 半速动作 | 05:14 | 46 |
| [苏州 · 街坊与客人原页](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_24) | 苏州人物 | 04:14 | 64 |
| [半速拆招 · 上岛与归路](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_25) | 半速动作 | 01:45 | 16 |
| [半速拆招 · 十里坡夜路](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_26) | 半速动作 | 03:22 | 37 |
| [半速拆招 · 天明与客栈首战](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_27) | 半速动作 | 03:02 | 31 |
| [半速拆招 · 林间复战与补给](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/game_arc_28) | 半速动作 | 01:54 | 16 |

### 交接要点

- [100 场取材板索引](_internal/_internal/s020_s119/source_boards.json)共 300 张原帧。敌方 201 次出手另留[动作前中后三帧](_internal/_internal/s020_s119/opponent_frames.json)。左栏资产库里可以从[合体气功](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=arts&id=combo)、[蜂巢](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=battleitems&id=hive)和[月如擂台剑招](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=counter&id=attack-483)直接看片段的原帧。
- [逐场清单与出手时点](_internal/_internal/s020_s119/notes.json)及[招式三帧](_internal/_internal/s020_s119/action_frames.json)保留实录批次和毫秒位置。[对白索引](_internal/_internal/s020_s119/voices_by_source.json)里的泛称按场次分开，核对前后文和站位再认人。
- G021 实际买的是二百文短刀，旧回执中的铁剑名有误。G086 才取到铁剑。G034 至 G037 依次击碎一、二、二、一座石像，末击之后锤已断。G077 首战与复战的道具消耗分列，不能接成同一轮行动。
- G119 结束于林家堡后花园。其后已探到蛇洞石门，待拆分的连录和存档位于 `_internal/_internal/s020_s119/ch25`。先核对 G119 的入出点和后续现场，`end.rpg` 是探路之后的存档，不能当作后花园直接续拍点。

## 历史记录 · G004 桂花酒已入怀

从 G002 的副本连续游玩。[G003 门槛](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=game&scene=G003) 有 5 页对白，最后一页来自再次交谈。[G004 送酒](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=game&scene=G004) 有 12 页对白和提示。先与窗边青衣客、桌旁蓝巾客分别交谈，去后厨端盘，再听客人退酒。原作署名「苗人喽啰」未区分两人，送餐后按站位分配话语。录屏保留拐进储藏间找路的过程。没有战斗和对白人声。

两场是同次连录。G003 起点为存档，G004 本地计时起于连录第 26 秒。原始帧、按键和游戏声在 `_internal/_internal/dec19_inn`。下次只读 `_internal/G004/r01/raw/2.rpg` 的副本，S002、地图 12、1360/1048，五百文，桂花酒一壶。还没有把酒送给道士。所有素材仍待人工审阅。

## G002 门槛前 · 取材记录

[第二场实录](http://127.0.0.1:8766/game-capture?drama=ai_videos/xianjian_retake&scene=G002&view=items&category=record) · [逐页对白](http://127.0.0.1:8766/game-capture?drama=ai_videos/xianjian_retake&scene=G002&category=lines) · [接赏钱的动作](http://127.0.0.1:8766/game-capture?drama=ai_videos/xianjian_retake&scene=G002&category=motion&item=r01%2Fmoney) · [客房与后厨](http://127.0.0.1:8766/game-capture?drama=ai_videos/xianjian_retake&scene=G002&category=scout) · [井巷和河埠](http://127.0.0.1:8766/game-capture?drama=ai_videos/xianjian_retake&scene=G002&category=streets) · [两场试片](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/yuhang_v3&audio=1)

用户指定在看第一场的同时多做一场。G001 和 G002 各自待审。左栏按「第一关 · 余杭镇 → 余杭客栈 → 游戏场景 → 素材类别」选择，带人名的类可继续选人。点「回看这一刻」回到同批录像。图片和动作关键帧保留游戏时码，两个探路分支各自从零开始。

| 批次 | 件数 | 内容 | 用法 |
| --- | ---: | --- | --- |
| r01 | 58 | 出卧房，经回廊与楼梯到柜台，11 屏对白和 1 张入账提示 | 主剧情、人物站位及下一次接戏 |
| r02 | 10 | 空客房、楼梯脚、后厨、双灶与酒菜 | 独立副本看室内空间 |
| r03 | 33 | 店面两侧、井台、竹篱、跳绳、河市、栈桥和帆船 | 独立副本看镇子，提取室外音乐 |

主线停在 S004、地图 10，坐标 1088、1616，面向左下，身上五百文。大娘回了柜台，门边人还没搭话。只续 `_internal/G002/r01/raw/2.rpg` 的副本，已读回核对。探路为看门外街景推进过支线，不把后续酒菜、人物状态或对话写回主线。第二场 8 段动作另有 36 张关键帧，不重复计数。本段未战斗，独立音效轨全静音。游戏音乐另留客栈和街市两段，游戏对白为原字，无人声。

## G001 · 卧房留档

[本场实录](http://127.0.0.1:8766/game-capture?drama=ai_videos/xianjian_retake&scene=G001&category=record) · [动作关键帧](http://127.0.0.1:8766/game-capture?drama=ai_videos/xianjian_retake&scene=G001&view=items&category=motion&item=r01%2Fpan) · [旧版有声试片](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/g001_v1&audio=1&screen=1) · [旧版逐镜对照](http://127.0.0.1:8766/storyboard-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/g001_v1) · [试拍复盘](试拍复盘.md)

首轮 r01 已采集并读档验证，尚待用户审阅。首批共 74 件。7 段动作另有 26 张从原始帧复核的关键时刻，作为回看索引，不增加入库件数。试片和三视图不占实机名额。左边按关卡、地点、游戏场景、素材类型、人物选择。点动作图可放大，点毫秒时码回整段原片。

从卧房第一次清晰可见开始，到李逍遥走到门内、尚未切图为止。开场动画可略过。切入卧房前已开始、进画面还在说的话，保留在第一条记录并注明缺头。先留一次连贯记录，再补细节。走廊、楼下、客栈外各留到实际进入的那场。

本机游戏目录为 `Pal98/`。先检查是否已有游戏窗口、录制任务和存档。先确认录制正常，再进入本场，避免错过不能暂停的对白。已有录屏的 S002 只用于认路，本轮按实际画面判定场界，不套用旧时码。每次重拍记录新实录名，原始长录屏放该批 `raw/`，网页直接播放的各段单独存到批次目录。

G001 的 S002 指实际游戏场景号。最后停在地图 12 的红门内，坐标 1184、368，朝左下。独立存档在 `_internal/G001/r01/raw/1.rpg`。如需复现，把它复制到隔离运行目录的空存档位，保留原件。往门外移动前停下。第二场从这个门内存档的副本开始。

- **边界**　一次进入、一个连续空间为一场。原地的对话、行走、交互及回到原地的战斗属同场。换地图或明确转到另一空间就停。重访另编 G 号，用同一地点名和建筑名串联。G 号独立于游戏地图号和剧集、分镜号。
- **交接**　一次只操作一个场界。采集会话提交，用户在页面逐件保留或要求补采，再确认整场。没录到、游戏里没有、文件损坏要分开记录。补采沿用 G 号，换新批次，历史原件保留。确认本场后也不自动开下一场。
- **停点**　记录游戏版本、进入方式、关键人物与道具状态、空槽号或复现步骤、面向和下一动作。不能安全存档就不存。意外过门立刻停止，注明越界时刻，后段不入本场。

## 每场采什么

| 内容 | 现场操作与证据 |
| --- | --- |
| 空间与建筑 | 先全景，再从入口、内部、出口换站位，留相邻画面的共同参照物。外部拍正门、两侧、屋顶与街巷关系，内部逐室记录门窗、家具、楼梯、格局。内外场都用同一建筑名，门两侧可用同一门名。固定镜头只写实际站位和偏移。 |
| 角色 | 每名角色按同一造型记录正、侧、背，保留真实左前、右后等斜向和立绘。说清哪个朝向缺失、因何不可得。服装或状态变了另列，严禁镜像顶替。 |
| 对话与交互 | 一页一张完整图，一条原文。按实际顺序记录署名、停顿、选项、选择结果、道具提示。无署名写「未署名」，不清楚的字标「待核」。不把推断写进原文。 |
| 剧情与技能 | 实录保留动作前后。战斗按角色、招式和敌人分条，留起手、轨迹、命中、受击、收招和声效。剧情中的肢体动作另列。无战斗不外出寻找。 |
| 音乐与声音 | 每次换曲或变奏分别记录进入与结束点，在静止处尽量留一轮或至少 20 秒。注明循环是否确认、混入声及音量设置。音效留触发前后余量。混合声不得称纯音乐，曲名没有证据就记未知。 |
| 细节 | 特别记录可交互物件、机关、光照变化、标识和关键动作前后状态。只写本场实际遇到的内容。 |

优先保留原尺寸 PNG，录屏片段用浏览器可播的 MP4（H.264 / AAC）或 WebM，声音优先 WAV，也支持 MP3、M4A、OGG、FLAC。原声剪取只做必要的切段或转封装。不要录入桌面、聊天、其他应用声音或麦克风。不得自动批量跑剧情、拆游戏包填缺口、调用生成服务或将实录传出。

## 从试拍倒推取材

1. **先录整场，后截动作。** 从第一帧可操作之前录到停点，带游戏时钟。出现对白框、淡入和不可逆事件时不断录。动作建立、关键变化和收势至少各检查一帧，能留时在两端各放一秒。片段切短了可以从整场找回。锅铲抬起到落下仅 0.3 秒，按固定间隔截屏会漏。
2. **把人和声音分开记。** 标出人物什么时候进画、出画、最后朝向，画外喊话单独注明。截一帧角色离开后的空间。两个人说话不等于两个人还在同一处。立绘方向也不能证明人在房内。
3. **记住机关和道具的状态。** 同一参照物上留操作前、触发、操作后，拍手脚位置、遮挡和谁还看得见。截图看不见的内部结构和中间动作写明缺口。先区分看见密道、打开密道、进入密道。若已经到下一张地图的边界，绝不为补图踏进去。
4. **给空间留连接点。** 在同一建筑下记房名和门名，站在两端各留一帧，标记镜头、人物、光源和屏幕滚动。能移动人物但不能旋转镜头时，只登记不同位置。窗、床、书桌和门的哪些关系看得见，哪些要设计，逐项分开。室外等轮到室外场再配对。
5. **区分主线和再触发。** 对白逐页有序，保留原署名与末字。另记选择条件、再次触发、支线道具和停止位置。重访不同台词不要去重。截图必须保留全幅，局部只用 `focus` 记录原始像素的左、上、宽、高。
6. **录可剪的声音。** 先听连续原声。条件允许再留单独的音乐、触发音与静止底噪，标出音画起点、混入声、饱和和确认循环的依据。无口播、无环境声就记缺失。合成配音、临时音效和改编音乐只入剧集，不冒充游戏音源。
7. **交接前从镜头倒查。** 每个动作回答人物在哪里、在做什么、做完变了什么。把有依据的细节关联到批次、条目和毫秒。能从已有全录补出的先补索引。只有必须重玩的缺口才列补采，固定视角给不了的另列美术设计。

当前 SDLPAL 录制格式保留逐帧差分和游戏时钟。动作索引的输入是本场 `continuity/selection.json`，一条动作配有按时间排列的原始帧号和标签。完成本场入库和选帧后，在仓库根目录执行 `python ai_videos/xianjian_retake/0_research/game_capture/_internal/continuity.py G001`。工具核对录制指纹、逐像素验证 PNG、核对动作时码并写入独立的 `continuity.json`。只适用这类原始记录。别的录制格式按实测毫秒定位，不能套用本场帧号。没有试片时省略 adaptation。索引损坏不会改变原批次状态。

## 如何交接文件

本机根目录如下。所有媒体只在本机保存。机器清单、批次、停点和反馈均在本资料库的 `_internal` 下。

```text
C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\0_research\game_capture
```

| 相对位置 | 归属 |
| --- | --- |
| `_internal/index.json` | 在用场景顺序和标题。首轮只登记 G001。 |
| `_internal/G001/plan.json` | 本场起止点、清单、最低件数和条件项。 |
| `_internal/G001/samples/` | 只读定位帧，取自本机已录画面。帧号从 0 开始，时码为该次录制时间。永不计入新采集。 |
| `_internal/G001/r01/` | 采集员放媒体和 manifest.json。下一轮为 r02，已经登记的批次不覆盖。长原始实录可在本批 raw 子目录分段保存。 |
| `_internal/G001/register.json` | 服务自动写入的批次快照、SHA-256 和用户意见。采集员不编辑。 |

在工作区根目录用 PowerShell 获取**当前**接力位置。新开一场时只改场号。使用页面对应的本机服务地址。

```powershell
$origin = 'http://127.0.0.1:8766'
$drama = 'ai_videos/xianjian_retake'
$scene = 'G001'
$api = "$origin/api/game-capture"
$state = Invoke-RestMethod -Uri "${api}?drama=$drama&scene=$scene"
$state | Select-Object status, start, stop, scene_note, next_batch
$state.checks | Format-Table id, label, kind, min_count, conditional, count, skip, hint -Wrap
$state.items | Where-Object { $_.decision -eq 'retake' -and -not $_.superseded }
$batch = Join-Path $state.folder $state.next_batch
$batch
```

确认场号、状态和批次。首次创建该批目录，若已存在先检查并接续未完的同一批。媒体使用本目录内的简单文件名，英文字母、数字、短横线或下划线加小写扩展名。每页对白用完整截图，录屏按可独立播放的段落放置。先核对原片再保存 UTF-8 的 `manifest.json`。下例只演示结构，字段内容和时码均须换成现场记录。

```json
{
  "scene": "G001",
  "source": "实测游戏版本、实录名、录制时间、起点与采集方式",
  "resume": "空槽或复现步骤、站位、剧情状态、下一动作",
  "limits": "缺向、噪声、未覆盖分支或其他缺口",
  "view_limits": { "李大娘": "填写实际缺向与原因，例如人物不可控、未出现正面" },
  "skipped": { "skill": "本次在卧房内没有触发战斗" },
  "items": [
    { "id": "room01", "category": "space", "title": "床边全景", "file": "room01.png", "at_ms": 0, "subject": "余杭客栈", "view": "床边朝门" },
    { "id": "line01", "category": "lines", "title": "对白第 1 页", "file": "line01.png", "at_ms": 1000, "speaker": "照画面署名", "text": "照录原字" },
    { "id": "face01", "category": "role", "title": "人物朝向", "file": "face01.png", "at_ms": 2000, "subject": "李逍遥", "view": "左前" },
    { "id": "move01", "category": "motion", "title": "动作说明", "file": "move01.mp4", "at_ms": 3000, "end_ms": 8000, "subject": "人物名", "note": "动作前后与触发原因" },
    { "id": "bgm01", "category": "music", "title": "房内音乐", "file": "bgm01.wav", "at_ms": 9000, "end_ms": 29000, "subject": "曲名未知", "note": "实际循环和混入声音" }
  ]
}
```

- `id` 以小写字母开头，批内唯一，可含小写字母、数字、短横线、下划线。`category` 取当前清单 id，`at_ms` 是相对本批原实录起点的毫秒。音视频尽量填写同一时间轴上的结束点 `end_ms`。文件按实际出现顺序登记。不同源时间轴另起一批。媒体文件在本批内直接引用，禁止链接和越界路径。
- 人物按 `subject` 的实际姓名、`view` 的真实朝向分别登记。正面、左侧或右侧、背面分别计为正、侧、背。左前、右后等斜向按原样保留，不算正侧背。确实看不到的方向，把人物名和具体原因写进 `view_limits`，页面保留缺向提示供人决定。未写原因的缺向不能通过。
- `skipped` 只用于条件项确实未发生或无法取得的情形，逐项注明观察和理由。常规项缺失时可先提交已有部分，保留缺口。其余局限写进 `limits`，不能虚填已齐。每项最低件数只是检查底线，人物朝向、对白完整性、音乐是否纯净由人核对。
- 补录新增素材直接追加。补漏掉的中间一页对白，写 `"before": "r01/line03"` 放在这条现用对白前。替换某件时在**新批**对应条目写 `"replaces": "r01/room01"`，沿用类别和原顺序。旧条会留在历史版本，不再计入现用。批内或跨批同类完全相同的文件不要重复凑数。
- 首批必须有实际素材。若后续只需补交条件项或人物缺向说明，仍在新批列出依据、停点和 `skipped` 或 `view_limits`，写 `"items": []` 即可。说明不会清除单件的补采标记。

全部文件写完后，用上面读取的同一状态提交。页面检测到本批清单时也可点「检查并入库」。两种方式任选一种。

```powershell
$body = @{ drama=$drama; scene=$scene; revision=$state.revision; action='ingest'; target=$state.next_batch } | ConvertTo-Json
$result = Invoke-RestMethod -Method Post -Uri $api -Headers @{ Origin=$origin } -ContentType 'application/json; charset=utf-8' -Body $body
$result | Select-Object status, gaps, blocked, batches
"$origin/game-capture?drama=$drama&scene=$scene"
```

若冲突或超时，重新读取状态确认本批是否已入库，禁止盲目重提或覆盖。校验失败先修本批。回到页面，点开每类代表文件、逐页核字、播放音视频并核对位置。损坏或变动的已登记文件恢复原字节或在新批替换。正式入库不表示已经审过。

## 审阅与下一场

用户可以逐件「保留」或写理由「补采」，也可对整场提出要求。将页面的采集提示词复制给采集会话，里面包含当前批次和未解决意见。整场确认前，检查类别、缺向、原声、停点和所有未单独标记的素材。所有未处理的补采项、坏文件和缺项会阻止通过。

用户明确要继续时，按下一次实际进入的位置在索引末尾追加相邻场号，填写独立场界与清单。不能把补景的站位当成连续剧情停点。默认按顺序逐场审阅。用户明确要求预先多看一场时，可在本剧索引中指定 `preview_scene`。前一场齐备且待审时能预览相邻场。保持两份审阅记录独立，确认整场仍按先后顺序。没有授权不再开 G003。

### 补景时多走几步

1. 先录完整剧情，另存可复现停点，再复制存档去探路。需要触发后续事件才能过门的，只将无后续对白的环境片段纳入本次参考。原始记录分批保留。
2. 跨门前后各退几步，先看全貌，再找共同物件。客栈用红格门、花盆、楼梯和柜台作参照。镇上沿井台、晒物架、巷口、石堤、栈桥走，补侧墙、生活动作和停泊处。
3. 分别保留人和空景、主通道与反向走位、能单独剪出的局部。每张写明来源批次和用途。世界观补镜回答一个问题就够，例如从哪里来、店开在哪儿、为什么楼下会没人。
4. 每场试片先听接话，再看眼神和手上物件。白巾跟随本人右肩，不能从正面换到背面就换肩。新增动作或道具记入改编说明，保持原作文本独立。

## 对照人物与空间

[大娘 A / B 与逍遥对戏](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c2) · [三位住客](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c3) · [醉道士](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c6) · [余杭鸟瞰](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=sets&id=town) · [客栈楼层](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=sets&id=inn) · [道具接戏](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=props&id=towel)

先对头像，再对行走图。臂围、脸宽、发际线和后脑细节若没有足够像素，记录为推定。实机素材保留来源批次。补拍醉道士头像来自 2 号存档副本的对话页第 157 帧，仅用来校正造型，未作为 G003 剧情入库。
