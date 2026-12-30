---
worker_id: yu05r1
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k1001_v05_r1
status: complete
blockers:
  - "R1 原作的多道剑形残影在 v05 后段变为无柄、无格的亮线"
  - "R2 受击主反应提前，原作结算后的闪身拍点缺失"
confidence: high
---

# 李逍遥 · 御剑术 k1001 · v05 独立复审第 1 轮

**本轮审完，退回修改，连续通过 0 轮。** 单剑旋向、指诀和落点已有辨识度。主剑落下后，观众很难看清后续仍是剑影，也看不到整束剑影过后前敌才承受这一下的节拍。两项均需复测。此结论只绑定下列 v05，不代签后续版本。

剧 README 的 Vision 限于 G001 客栈试片。此招发生在学艺后，无法据此证明 G001 的情感效果。按本组目标检查观众能否分清谁施法、剑从何来、谁受击以及何时收手。未引入现有 shot、video 或合击要求。

| 状态 | 本轮结论 |
|---|---|
| 原作还原 | **未通过**。身份、个人仙术 345、消耗 10、单体、近身立诀、单剑空中出现、顺时针旋定及落向成立。R1、R2 阻塞。 |
| 电影美术 | **未通过**。替身足以排演。脸、衣料和发丝仍是简模，不能据此批准真人身份或成片美术。R1 影响招式辨认。 |
| 工程可复用 | **本机替身工程的重开、改参、复位、换角度、分层及定帧重导通过**。整招尚待修正。未实测精模重定向、跨设备重导或所有开关。 |
| Web 归档 | 未审，未打开浏览器。 |
| 用户确认 | 待本人确认。 |

## 证据与范围

- 本人用项目 98 柔情版私有副本新起进程 13748，触发御剑术，读取原始录屏后，于 2026-12-29 10:40:38.654 +08:00 冻结。冻结稿 SHA256 `06921abc12d6321635aab274ee4ee0299c4173e3c04d2d9776cea9f17e7434cf`。独立录屏 frames.dat SHA256 `20695bac4e5a0f0e72e4fcc4c7b67e1047871849824b300ff7c8b8f7b6e20069`。同存档输入与 yu_base 逐字节相同，不能增算变体。冻结后才接触作者材料。
- 被审 k1001_v05_Unity.zip SHA256 `97e89e70ec1c9d9a07557b99d38da7a3061209fb71938af532f7890429ec9a5e`。SHA256SUMS 的 SHA256 `ec273b0028bfa5310883225dd0528f2a3052c523f3097e15dd09b88bca311dfe`。清单内 61 个文件全数实算匹配；说明文字在清单外。独立证据索引 evidence.sha256 的 SHA256 `8cf5a1a393245498ce0b6861549b063ad54702a0bf7ece0fe298b978e3216f11`。
- G 指本次实机原帧，U 指 v05 预演帧。U0 对应 4030 ms，每帧 20 ms。159 个取样点对我本次原录逐一命中。G126 与 G127 同为 5230 ms，原速只见后者足够合理。证据见 raw_index.tsv、effect_delta.png、timing.tsv、sync1.png、slow.png。
- 学习阶段只交叉读本组 m_yu1 实录日志，人物 0 在 3 级从仅 296 变为 296、345。另核 yu_dawn 初学战、yu_3、yu_second 和换装备实录，均属已有材料。换敌槽时首现框由 x120–125、y20–47 移至 x190–195、y0–23。木剑、大刀、龙泉剑三条与我本次原录在 x0–164、y0–132 连续 24 帧像素相同。详见 variant_check.tsv。本轮未亲自复玩教学事件和这些变体，未确认最早可习得等级。
- 本组当前登记 c1_X48B-01 与 B_selected/decision.json 对应。中性正脸 143c3c80…、服装三视图 c72112de…、登记肖像 a1201f1d… 分别实算核对。米麻外衣、白袖、深缠臂、右前腰结、深裤靴及高束发轮廓方向相符。腕指手别、衣摆形态和步序属于模拟设计。未将声样、表情库、精模列作本次验证项。

## 差异与修改建议

| 编号、严重度 | v05 位置及预期 | 本轮实测 | 建议与复测 |
|---|---|---|---|
| R1 主要 | Core、Composite U90–124，参 G137–150。先同轴分离，再见错位近平行的短剑形残影，末段收稀。 | 我对 G126 做静底像素差分，G142、145 各约六个轮廓，短横格及柄可辨，G150 尚有两道。v05 U93 有带格主剑和一痕，U100–122 后续仅尖梭形白线。Spell.cs 的 echo 为发光片；U123–124 已只见零星余尘。见 effect_delta.png、blades.png、flights.png。 | 保留单剑、单敌的设定。给后继剑影补短柄及横格轮廓，让首两道同轴拉开，峰值分组错开，在 U123–124 给末两道极短余像。无需据此设六件实体或六次伤害。修后待重测裸核心和完整层。 |
| R2 主要 | U93 第一处重叠可成立。原 G138–150 敌人未移，G151–152 即 6.520–6.560 秒才有位移和白闪，映至 U125–127。 | v05 U95 起让身，k1001.anim 的 reaction 在 U97 为 0.18、U104 峰值 0.19，到 U127 已为 0。靶根按曲线估算 U104 左移 14.25 mm，U125 只剩约 0.05 mm。U125–127 肩身缺少读得出的最后受力，见 hit.png、timing.tsv。 | 保留 U93 接触反光，把主要位移和一次短亮反馈独立放到 U125–127，再回稳。勿直接整体后移 impact，Spell.cs 也用它算飞剑启动。修后待逐帧对照。 |
| R3 次要 | U136–143，实机至 G159 仍前指，G160 才归位。 | 裸动作 U140 和 U142 的指尖相对 U125 分别低 28.05 和 36.46 cm。U143 已半收，U147 后双脚归稳。见 cmpbody.png。 | 原作跳帧可补间，建议将明显撤臂压后约 4–6 帧，并协调后足及重心。修后待测。 |
| A1 次要 | Face U38–54、Hand U38–50，立诀应读得清脸和手。 | 正面手挡人物右眼，近手位前臂遮部分口鼻，Wide 侧面能读姿态。U60、93 伸出双指可辨。见 scrubFace.png、scrubHand.png。 | 保留侧面动作，若用正面读表情，补偏轴机位或将立手略外摆，复测眼线。 |
| E1 次要 | Score.cs 的 handRight 在 Inspector 可见，当前值为 true。 | 在包内脚本只找到声明，Casting.cs 固定右手做诀。静态核对，未实改该字段。另有三处 CS0618 弃用警告，未影响本次开包。 | 无需为本招增造左手版。可把手别标为只读说明，或完整接线再测试。 |

## 工程和实看记录

- 据 Unity 本机操作指南 unity-cli.md、build-run-test.md，使用 CLI 1.4.0 运行随附入口，未联网查询升级。独立副本 Unity 6000.7.1f1，check 与 test 两次均正常结束，未操作工作工程。按命令行从干净进程重开场景，用 Evaluate 对 U0–158 逐帧采样并跳帧复位，非手拖桌面控件。15 条曲线，未发现缺失引用或编译、着色器错误。U93 步长加 15 mm 后指尖移动 14.99994 mm，复位偏差为零，关核心成功。独立重导 U93 的六幅图、关节表和十机位表与发布包逐字节一致，见 proof.tsv。
- 另以 test 取 Face、Hand、Side、Back、Top 各 18 个时间点的 Body 图，共 90 幅；查看各机位关键样帧及包内 Hero、Contact、High 等视角。右足先移、后足跟进，右臂领指左臂收肋，脚底在持势期稳定。没有看见明显脱节或贯穿，衣摆呈硬三角，下次提升可增加分片垂坠。腿伸长和手臂限幅均为零，计算衣摆最小余量 7.42 mm。右指尖最大单帧走 16.04 cm，落在 U34。上述量不能排除全部遮蔽处穿插。
- 用 FFmpeg 的 -re 按时间戳读取五条预演及两条基线视频，全部解码至尾，无音轨。对五条预演另抽样目检，见 playback.tsv、playback_repeat.tsv 与同目录图表。机器繁忙时部分解码墙钟长于名义片长，不据此判桌面播放器绝无卡顿。原速和四分之一速对照末端原片已切敌方行动，右侧只演己方收势。未自行重导整段视频。
- 仓库配置、8 个技能、工作流 11 组 283 源、follow-up 本会话检查通过。其他会话和旧条目仍有提示，未修改。

## 路径

```
C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\2_世界观人设\characters\c1_李逍遥\_internal\performance\reviews\yu05r1
C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\2_世界观人设\characters\c1_李逍遥\_internal\performance\takes\blind_yu05r1
C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\2_世界观人设\characters\c1_李逍遥\skills\k1001_御剑术\Unity\v05
C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\2_世界观人设\characters\c1_李逍遥\_internal\performance\runtime\blind_yu05r1\C1Motion
C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\2_世界观人设\characters\c1_李逍遥\_internal\performance\runtime\blind_yu05r1\_internal\performance\renders\proof\k1001
C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\2_世界观人设\characters\c1_李逍遥\_internal\performance\runtime\blind_yu05r1\_internal\performance\renders\scrub\k1001
```
