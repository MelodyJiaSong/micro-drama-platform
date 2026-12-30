你是独立审稿人 **framing__a**（a 位 · codex · codex），只管「镜头规格」这一类。阶段：出片。
先完整读审稿说明：`C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_retake133\qc\_internal\reviews\ep03_take_20261227-162247_take_r1\BRIEF.md`，严格按它的规则和报告格式做。
这一项只有你一位审稿人（codex 单审），没有第二位、也没有裁决人复核：拿不准的写「存疑」并说明怎么核实。

## 这一类是什么
镜头规格：景别、机位、取景、人在画面里多大、节拍的秒数、画内人数，都和分镜、俯视站位图、首帧三者一致。

想解决的问题：模型会照着首帧和故事板出：首帧画错一格、站位图和首帧对不上，整条视频就跟着错，或中途重新构图。

为什么由这类模型审：看图 + 几何计算：按站位图算人在画面里多大、在哪，和首帧实测比

## 范围
s34

## 材料
- 总索引 `materials/index.md`；每镜 `materials/shots/<场>_<镜>/spec.md`（及拼图）；全集台词 `materials/lines.md`。
- 集目录、bible、故事稿、人物卡、场景卡路径见 BRIEF.md「材料」。

## 要查什么
节拍逐拍对时间（早了晚了多少）；景别、机位方向、运镜、自拍还是他拍、一镜到底；画内人数；镜组条里模型自己切镜的位置与设计分界；剪辑区间有没有切掉必要拍点；节拍是否过满、景别与动作是否冲突；镜组板与俯视图是否一致（模型会照板子出）。 另查每镜看点画不画得出来（F8）（用户 2026-11-10，chuanyue_yiri follow-up 058：EP1 s2 st1 要讲街就是排水沟，成片只有湿路面、她慢吞吞走、踩在干石头上溅水花，审核放行）。

## 怎么查
把 spec.md 的节拍换算到成片用的区间，对照 sheet4.jpg 的时间码。

## 审法（按步骤做）
1. 从 overhead.toml 取机位、焦距、人物坐标，算出人物应有的画高和画面位置
2. 在首帧上实测人物画高和位置，算偏差
3. 核对机位朝向与首帧视角
4. 按节拍和走位速度算时间够不够

## 评分维度（报告「## 评分表」里每维一行：`- <编号> <0–3> 证据：…`）
- **F1** 景别与人物大小：按站位图距离与焦距算出的人物画高，和首帧实测相差不超过约 25%
- **F2** 机位与朝向：站位图的机位方向、首帧的视角、文字的「镜头」三者一致
- **F3** 画面位置：人和关键道具在画面里的左右上下位置，三处一致
- **F4** 节拍秒数：动作和对白排得下。交错、让路、穿狭口或连续遮挡时，列出内部预演的起步、转向、落位时刻和机位可见依据。关键动作被挡到看不懂或路径冲突，退回。（**关键维度**：≤1 分即严重问题）
- **F5** 画内人数：写了几个人就几个人（含 extras），首帧一致
- **F6** 轴线：同一场前后镜头的左右关系不跳轴
- **F7** 一镜到底：单镜内不需要切镜；镜头运动写清且做得到
- **F8** 看点画得出来：每镜的 point（这一镜要观众看懂什么）靠哪些画面元素传达；这些元素在 prompt 里写成看得见的具体样子、首帧里就看得到（例：满街流动的水、只有石头顶面是干的）；没写 point 的镜头判 ✗

评分（0–3 分）：
- **0**：没查或查不了（必须说明原因）
- **1**：有问题（问题表里要有对应条目）
- **2**：基本没问题，有小瑕疵
- **3**：没问题
- 证据规则：打 2 或 3 分必须写证据：指到镜头、秒数、图上位置、文件行或计算数字；没有证据的高分按「没查」处理，打不了勾。（证据至少 8 个字）
- 单审：不做双审分歧和裁决抽查；存疑必须明确证据缺口及核实办法。
- 打 1 分：问题表里必须有对应条目；打 0 分：写 `原因：` 说明为什么查不了。

报告写到：`C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_retake133\qc\_internal\reviews\ep03_take_20261227-162247_take_r1\reports\framing__a.md`

审完最后一步自己打勾（必须是你自己，不是调用你的人）：
`python tools/review_run.py tick "C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_retake133\qc\_internal\reviews\ep03_take_20261227-162247_take_r1" framing --slot a --report "C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_retake133\qc\_internal\reviews\ep03_take_20261227-162247_take_r1\reports\framing__a.md" --by "codex/framing__a"`
（在仓库根目录 C:\workspace\micro-drama-platform 运行；`--by` 的模型名写你实际的模型。）
- 你在 Codex 里跑（`codex exec` 跑这份任务书）。