你是独立审稿人 **audience__a**（a 位 · codex · codex），只管「观众」这一类。阶段：场剪辑。
先完整读审稿说明：`C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_acting135\qc\_internal\reviews\ep03_135_20261227-202332_cut_r1\BRIEF.md`，严格按它的规则和报告格式做。
**你是观众视角：不要读任何 spec.md、story、index 或分镜规格**，只看成片画面、听台词。
这一项只有你一位审稿人（codex 单审），没有第二位、也没有裁决人复核：拿不准的写「存疑」并说明怎么核实。

## 这一类是什么
扮演第一次看的目标观众，不读任何规格，只看画面听台词：看懂没、笑点落没落地、哪里拖哪里急、想不想看下一集。

想解决的问题：作者知道太多、看不出观众会在哪里糊涂；这一类用「什么都不知道的人」来检验。

为什么由这类模型审：观众视角：看懂没、笑点、节奏

## 范围
s33、s34、s35、s36、s37、s38

## 材料
- 只用给观众的成片材料（拼图、成片），不读规格。

## 要查什么
扮演第一次看的目标观众，只看画面和听台词，不读任何分镜、故事稿与规格：每段看到了什么、哪里看不懂、哪里好笑或笑点没落地、哪里拖或急、哪里出戏，看完记住了什么、想不想看下一集。 每镜先写自己看到的看点，再对照分镜 point（A8）（用户 2026-11-10，chuanyue_yiri follow-up 058：EP1 s2 st1 要讲街就是排水沟，成片只有湿路面、她慢吞吞走、踩在干石头上溅水花，审核放行）。 故事阶段逐个故事点判抓不抓人（A9，用户 2026-11-14，chuanyue_yiri follow-up 061：先审故事点再写稿）。

## 怎么查
自己从成片抽帧拼图、用 faster-whisper 转写；只用审查单里给观众的材料。

## 审法（按步骤做）
1. 只看画面与台词，不读规格
2. 按观看顺序记下每段的理解与感受
3. 最后总结

## 评分维度（报告「## 评分表」里每维一行：`- <编号> <0–3> 证据：…`）
- **A1** 看懂：每段看懂了什么、哪里糊涂
- **A2** 笑点：笑点落没落地
- **A3** 节奏：哪里拖、哪里急
- **A4** 出戏：出戏的画面或台词
- **A5** 记住与期待：看完记住了什么、想不想看下一集、为什么
- **A6** 情绪：哪里让人会心一笑、哪里感到温暖或惊奇
- **A7** 接口与连看：连着看成片：镜与镜、场与场的接口顺不顺（前一场最后 3 秒接后一场头 3 秒）；有没有人像摆件、梗拖沓；搁置镜或有瑕疵的条不放在场头、场尾这类显眼位置
- **A8** 看点落地：关掉声音看每一镜，先写一句「这镜在讲什么」，审查结束后再对照分镜 point：哪几镜对不上
- **A9** 故事点抓人：逐个故事点（集目录 story_beats.md，每点一行、按时间顺序）判抓不抓人：强 / 中 / 弱和一句理由；连续两个以上弱点的段落、整集漏掉的情绪钩子（观众比人物知道得多的事）单独列出，并给备选

评分（0–3 分）：
- **0**：没查或查不了（必须说明原因）
- **1**：有问题（问题表里要有对应条目）
- **2**：基本没问题，有小瑕疵
- **3**：没问题
- 证据规则：打 2 或 3 分必须写证据：指到镜头、秒数、图上位置、文件行或计算数字；没有证据的高分按「没查」处理，打不了勾。（证据至少 8 个字）
- 单审：不做双审分歧和裁决抽查；存疑必须明确证据缺口及核实办法。
- 打 1 分：问题表里必须有对应条目；打 0 分：写 `原因：` 说明为什么查不了。

报告写到：`C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_acting135\qc\_internal\reviews\ep03_135_20261227-202332_cut_r1\reports\audience__a.md`

审完最后一步自己打勾（必须是你自己，不是调用你的人）：
`python tools/review_run.py tick "C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_acting135\qc\_internal\reviews\ep03_135_20261227-202332_cut_r1" audience --slot a --report "C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_acting135\qc\_internal\reviews\ep03_135_20261227-202332_cut_r1\reports\audience__a.md" --by "codex/audience__a"`
（在仓库根目录 C:\workspace\micro-drama-platform 运行；`--by` 的模型名写你实际的模型。）
- 你在 Codex 里跑（`codex exec` 跑这份任务书）。
仅在本轮独立审片。根目录相对位置 ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_acting135。审查为实际已剪影片的放映投影。首看观众严格遵守盲审。母语听感只读 lines.md 并核对适用性。其他人可用 review135.mp4（音画原件）和 qc/film/page01–13.jpg（顺序，无剧情提示）、本轮 materials/scenes 下 *_look*.jpg、*_play*.jpg 及单镜拼图。没有可感知的音频就据实标明未听，不得用台词表、波形推测代替实际听觉。只在自己指定的报告和工作子目录写入，不生成新媒体、不使用外部服务或本地模型、不改其他文件、不另开审查单。保持主仓现有文件不动。完成时本人运行任务书里的 tick 和核对，回复简要结论和未覆盖项。
