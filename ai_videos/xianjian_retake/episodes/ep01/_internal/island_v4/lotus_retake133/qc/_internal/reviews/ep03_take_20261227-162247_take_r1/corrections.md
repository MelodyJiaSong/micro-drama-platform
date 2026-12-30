# 修复记录：EP3 第一尊 133 · ST22 实景补拍原条

本轮审查单：`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/qc/_internal/reviews/ep03_take_20261227-162247_take_r1`；还没开下一轮

问题来源：issues.json

有方案的问题 29 / 29 条；严重 16，主要 5，待核实 1，记录 7；已复核通过 0，复核仍有问题 0，待复核 29；首帧换了 0 镜，分镜文字改了 0 镜。

## s34

### s34_st22

- **I11** [严重·implemented·待复核] 镜头规格·F1 景别与人物大小：F1 景别与人物大小 最终 1 分：按站位图距离与焦距算出的人物画高，和首帧实测相差不超过约 25%；原条人高约占 78% 以上至 66%，校准约 40% 至 
  - 方案：不用原条直接入剪。人物、服饰、包剑、脚底与倒影同步缩放至原来的 55.5%，全景里人物高约 258 像素、石像约 450 像素。保留同一写实石台和水面。
  - 改了：`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/verified.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/composite.py`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/look1-5.jpg`
- **I12** [严重·implemented·待复核] 镜头规格·F8 看点画得出来：F8 看点画得出来 最终 1 分：每镜的 point（这一镜要观众看懂什么）靠哪些画面元素传达；这些元素在 prompt 里写成看得见的具体样子、首帧里就看得到
  - 方案：不用原条直接入剪。人物、服饰、包剑、脚底与倒影同步缩放至原来的 55.5%，全景里人物高约 258 像素、石像约 450 像素。保留同一写实石台和水面。
  - 改了：`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/verified.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/composite.py`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/look1-5.jpg`
- **I17** [主要·implemented·待复核] 世界物理·P6 穿模与距离：P6 穿模与距离 最终 1 分：人、动物、道具之间的距离够，走位路线不穿墙、不撞人；prompt.txt 第 1–2 行写 3.25 米与 1.78 米。F74
  - 方案：不用原条直接入剪。人物、服饰、包剑、脚底与倒影同步缩放至原来的 55.5%，全景里人物高约 258 像素、石像约 450 像素。保留同一写实石台和水面。
  - 改了：`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/verified.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/composite.py`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/look1-5.jpg`
- **I18** [主要·implemented·待复核] 世界物理·P8 首帧 = 第 0 秒：P8 首帧 = 第 0 秒 最终 1 分：首帧画的正是第 0 秒的状态，和节拍第一拍接得上；step00-15.jpg 前两行左腿在堤外暗隙，右足先落台；ST2
  - 方案：去掉后靴支点出画的开头。原回片从 F29 取用，首帧双靴在湿石上。上一镜到本镜保留省时切换，未增加离叶登岸动作。
  - 改了：`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/verified.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/decision.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/qc/film/join01.jpg`
- **I19** [主要·implemented·待复核] 连续性·K6 环境接续：K6 环境接续 最终 1 分：同一地点的建筑、陈设、路人、动物在各镜一致，没有凭空出现。按地点跨场列基准与每次回切的场镜和画面证据。核对人物相对位置、坐高、接触
  - 方案：已校正第一尊与人物比例，保留原始湿石纹理。ST23 反打前景石沿仍遮脚，下一镜未裁改，转接另送场剪独立检查。
  - 改了：`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/verified.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/check.jpg`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/qc/film/join01.jpg`
- **I20** [主要·implemented·待复核] 镜头规格·F3：F3：in.jpg 第 1–10 格，后脚从画底水沟方向收回，折堤在更左上方，不足以证实后靴起步支撑。
  - 方案：去掉后靴支点出画的开头。原回片从 F29 取用，首帧双靴在湿石上。上一镜到本镜保留省时切换，未增加离叶登岸动作。
  - 改了：`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/verified.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/decision.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/qc/film/join01.jpg`
- **I21** [主要·implemented·待复核] 镜头规格·F4：F4：arm.jpg 第 4 格手仍在身侧，第 10 格左右触盖，末行才翻起包盖。末帧右手仍抓盖，ST23 已向包内摸。
  - 方案：按上版原声音轨对位两次落步，滑动选帧将右肘抬起放到切出前，直接接 ST23 探包。弃用原回片音轨，保留旧混音末尾一声湿响，未重新配音。
  - 改了：`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/verified.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/decision.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/qc/film/join01.jpg`
- **I22** [待核实·implemented·待复核] 世界物理·P4：P4：F0 后靴被画框裁掉，F5 后才见后靴收起，不能认定踩水或确实悬空。图片1 仅画左侧折堤，未标后脚支点。
  - 方案：去掉后靴支点出画的开头。原回片从 F29 取用，首帧双靴在湿石上。上一镜到本镜保留省时切换，未增加离叶登岸动作。
  - 改了：`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/verified.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/decision.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/qc/film/join01.jpg`
- **I23** [记录·implemented·待复核] 人物逻辑·C3：C3：spec.md 第 11–12 行要求从膝仰看到脸。原条第 48、74、96 帧主要是从背面转为侧面，下颌接近平视，难从这个全景读出石像高度带来的反应。
  - 方案：沿领口跟踪原片抬头方向，调高仰望幅度，停住后再掀包。
  - 改了：`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/verified.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/look.py`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/look1-action.jpg`
- **I24** [记录·implemented·待复核] 连续性·K5、K8：K5、K8：上镜双脚还在莲叶，本镜分镜直接写折堤末端已迈步。F0–6 左脚原支点出画，F7–12 从画面下缘跟进，无法指认在堤上起步，也无证据说脚踩水。
  - 方案：去掉后靴支点出画的开头。原回片从 F29 取用，首帧双靴在湿石上。上一镜到本镜保留省时切换，未增加离叶登岸动作。
  - 改了：`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/verified.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/decision.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/qc/film/join01.jpg`
- **I25** [记录·wontfix·待复核] 时代与世界观·E2：E2：f074_x3.png 右柱有细斜网纹，较图片 1 的风化纹规整，与底图 prompt-v1.txt 第 5 行“绝无斜向条纹”有差距。正常景别仍读作石材
  - 方案：记录右柱局部细斜纹，保留原摄影质感。
- **I26** [记录·wontfix·待复核] 时代与世界观·E7：E7：任务书把古装水阵套进公元 75 年庞贝，并要求主持人穿现代旅行装。临时 qc 目录无 bible.md，角色摘录也未载入本剧人物卡。
  - 方案：按仙侠人物和水阵场景记录，庞贝主持人的规则不适用。
- **I27** [记录·wontfix·待复核] 镜头规格·F2：F2：calibration.json 的 start.eye 与 exit.eye 相差约 0.77 m，预演 1098–1114 帧共 17 帧。promp
  - 方案：沿用正式拍摄的固定全景。
- **I28** [记录·implemented·待复核] 观众·A4：A4：`work/audience__a/feet35_59.jpg` 最后一排第 1 格起双脚已着地，`raw.wav` 约 2.48 秒又听到一下湿脚步声，
  - 方案：按上版原声音轨对位两次落步，滑动选帧将右肘抬起放到切出前，直接接 ST23 探包。弃用原回片音轨，保留旧混音末尾一声湿响，未重新配音。
  - 改了：`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/verified.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/decision.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/qc/film/join01.jpg`
- **I29** [记录·implemented·待复核] 角色立场·c1·V4·仰望辨识：V4·仰望辨识：spec.md 第 12 行要求从石膝看到脸。原条第 56–78 帧转出侧脸，但碎发遮眼，下巴仅略抬。能看出我在打量它，难以分辨起止落点。
  - 方案：沿领口跟踪原片抬头方向，调高仰望幅度，停住后再掀包。
  - 改了：`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/verified.json`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/look.py`、`ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_retake133/post/look1-action.jpg`

### s34 整场 / 未指明镜头

- **I1** [严重·wontfix·待复核] 母语听感·N1 自然度：N1 自然度 最终 0 分：逐句：母语观众听着自然 / 有点怪 / 很怪；materials/lines.md 第 5 行仅有场标题，之后无台词，母语听感未触发
  - 方案：保留无台词表演，母语项记为无文本可审，保留原始零分。

### s34 整场 / 未指明镜头

- **I2** [严重·wontfix·待复核] 母语听感·N2 别扭原因：N2 别扭原因 最终 0 分：直译句式、电报式、时态或视角、讲解腔、指代不清、生僻词
  - 方案：保留无台词表演，母语项记为无文本可审，保留原始零分。

### s34 整场 / 未指明镜头

- **I3** [严重·wontfix·待复核] 母语听感·N3 笑点与回收：N3 笑点与回收 最终 0 分：笑点母语观众接得住；开场目标与结尾、dextram 回收得上
  - 方案：保留无台词表演，母语项记为无文本可审，保留原始零分。

### s34 整场 / 未指明镜头

- **I4** [严重·wontfix·待复核] 母语听感·N4 人设口吻：N4 人设口吻 最终 0 分：像一个二十多岁、亲切的旅行博主在说话，前后口吻一致
  - 方案：保留无台词表演，母语项记为无文本可审，保留原始零分。

### s34 整场 / 未指明镜头

- **I5** [严重·wontfix·待复核] 母语听感·N5 改写：N5 改写 最终 0 分：每句「有点怪 / 很怪」都给最自然的改写（长度不限）
  - 方案：保留无台词表演，母语项记为无文本可审，保留原始零分。

### s34 整场 / 未指明镜头

- **I6** [严重·wontfix·待复核] 母语听感·N6 最不像真人说话的 5 句：N6 最不像真人说话的 5 句 最终 0 分：必须列满至少 5 句并排序、各给改写；不允许「全部自然、无可列」
  - 方案：保留无台词表演，母语项记为无文本可审，保留原始零分。

### s34 整场 / 未指明镜头

- **I7** [严重·wontfix·待复核] 母语听感·N7 说出口测试：N7 说出口测试 最终 0 分：逐句先遮住原句、按画面说明写自己的说法，再对比原句；原句离真人随口说法越远分越低（写出差距最大的几句的两种说法）
  - 方案：保留无台词表演，母语项记为无文本可审，保留原始零分。

### s34 整场 / 未指明镜头

- **I8** [严重·wontfix·待复核] 母语听感·N8 修辞痕迹：N8 修辞痕迹 最终 0 分：自问自答、三连排比、停顿抖包袱、工整对仗、字幕 / 广告文案腔的句子数；每处都列出，像「写出来的台词」就扣分
  - 方案：保留无台词表演，母语项记为无文本可审，保留原始零分。

### s34 整场 / 未指明镜头

- **I9** [严重·wontfix·待复核] 母语听感·N9 处境匹配：N9 处境匹配 最终 0 分：语气、音量、精力和当时处境对得上（深夜独处、刚被赶、边嚼边说、累了一天），不像主持人对镜头念稿
  - 方案：保留无台词表演，母语项记为无文本可审，保留原始零分。

### s34 整场 / 未指明镜头

- **I10** [严重·wontfix·待复核] 母语听感·N10 连着读：N10 连着读 最终 0 分：lines.md 里同一个人相邻两镜的台词连起来读：中间被切开的地方，听着像不像同一个人在同一刻接着说话；像重新开场、重新打招呼、
  - 方案：保留无台词表演，母语项记为无文本可审，保留原始零分。

### s34 整场 / 未指明镜头

- **I13** [严重·wontfix·待复核] 观众·A2 笑点：A2 笑点 最终 0 分：笑点落没落地
  - 方案：保留仰望的短暂停顿，不添加笑料。

### s34 整场 / 未指明镜头

- **I14** [严重·implemented·待复核] 观众·A7 接口与连看：A7 接口与连看 最终 0 分：连着看成片：镜与镜、场与场的接口顺不顺（前一场最后 3 秒接后一场头 3 秒）；有没有人像摆件、梗拖沓；搁置镜或有瑕疵的条不放在
  - 方案：已把新镜按 56 帧接回原声和两侧真实镜头，补做独立场剪盲审，靠岸到取锤可读。

### s34 整场 / 未指明镜头

- **I15** [严重·wontfix·待复核] 观众·A8 看点落地：A8 看点落地 最终 0 分：关掉声音看每一镜，先写一句「这镜在讲什么」，审查结束后再对照分镜 point：哪几镜对不上
  - 方案：保留盲审的未核状态。以独立场剪盲看记录加实片的抬头和取包核对画意。

### s34 整场 / 未指明镜头

- **I16** [严重·wontfix·待复核] 观众·A9 故事点抓人：A9 故事点抓人 最终 0 分：逐个故事点（集目录 story_beats.md，每点一行、按时间顺序）判抓不抓人：强 / 中 / 弱和一句理由；连续两个以上弱
  - 方案：保留盲审的未核状态。以独立场剪盲看记录加实片的抬头和取包核对画意。

