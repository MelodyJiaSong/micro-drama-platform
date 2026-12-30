你是独立审稿人 **era__a**（a 位 · codex · codex），只管「时代与世界观」这一类。阶段：出片。
先完整读审稿说明：`C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_retake133\qc\_internal\reviews\ep03_take_20261227-162247_take_r1\BRIEF.md`，严格按它的规则和报告格式做。
这一项只有你一位审稿人（codex 单审），没有第二位、也没有裁决人复核：拿不准的写「存疑」并说明怎么核实。

## 这一类是什么
画面和台词符合公元 75 年的庞贝：器物、建筑、服饰、发型都对；遵守系列禁区（画面不出现烟柱、维苏威不提）；不出现现代物件和文字。

想解决的问题：穿越剧最怕出戏：中世纪小镇、百叶窗、玻璃灯罩、耳环、相机，或开场城上一缕白烟被当成火山预兆。

为什么由这类模型审：看图认器物建筑服饰，加史实知识

## 范围
s34

## 材料
- 总索引 `materials/index.md`；每镜 `materials/shots/<场>_<镜>/spec.md`（及拼图）；全集台词 `materials/lines.md`。
- 集目录、bible、故事稿、人物卡、场景卡路径见 BRIEF.md「材料」。

## 要查什么
时代可信度（建筑、街道、器物、服装发型、食物；有无现代物件）；系列禁区（以 bible 为准，规则源本身有矛盾也要报）；画面不出现相机、手机、自拍杆、文字；主角服装是否始终符合设定。

## 怎么查
以 scene1.jpg 为主，疑点看 sheet1/sheet4 或自己放大；读 bible 与考据资料；同时检查分镜与 prompt 里会诱发问题的写法。

## 审法（按步骤做）
1. 列出首帧和场景图里看得见的所有器物、建筑构件、衣着，逐项判断年代
2. 放大找文字和类字母的涂痕
3. 读 prompt 和卡片找火山词、禁区词
4. 台词里的史实对照考据 dossier

## 评分维度（报告「## 评分表」里每维一行：`- <编号> <0–3> 证据：…`）
- **E1** 器物：器物是公元 75 年庞贝有的（陶灯、双耳罐、铜币），没有现代或中世纪器物
- **E2** 建筑与材质：抹灰、红瓦、玄武岩石板、凝灰岩；没有城垛、百叶窗、玻璃格窗、托斯卡纳农舍
- **E3** 服饰与发型：当地人 tunica/palla、男人刮脸；主持人现代旅行装且无首饰
- **E4** 系列禁区：画面不出现烟柱、白烟、冒白气的山；prompt 不写火山词；维苏威不提
- **E5** 文字：画面里没有可读的文字、字母、数字（墙、船、招牌、钱币）
- **E6** 史实一致：台词和画面里的史实与考据一致（地震年份、浴场时间、物价、尿税）
- **E7** 规则源：场景卡、道具卡、考据负面词里没有和以上冲突的写法

评分（0–3 分）：
- **0**：没查或查不了（必须说明原因）
- **1**：有问题（问题表里要有对应条目）
- **2**：基本没问题，有小瑕疵
- **3**：没问题
- 证据规则：打 2 或 3 分必须写证据：指到镜头、秒数、图上位置、文件行或计算数字；没有证据的高分按「没查」处理，打不了勾。（证据至少 8 个字）
- 单审：不做双审分歧和裁决抽查；存疑必须明确证据缺口及核实办法。
- 打 1 分：问题表里必须有对应条目；打 0 分：写 `原因：` 说明为什么查不了。

报告写到：`C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_retake133\qc\_internal\reviews\ep03_take_20261227-162247_take_r1\reports\era__a.md`

审完最后一步自己打勾（必须是你自己，不是调用你的人）：
`python tools/review_run.py tick "C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_retake133\qc\_internal\reviews\ep03_take_20261227-162247_take_r1" era --slot a --report "C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_retake133\qc\_internal\reviews\ep03_take_20261227-162247_take_r1\reports\era__a.md" --by "codex/era__a"`
（在仓库根目录 C:\workspace\micro-drama-platform 运行；`--by` 的模型名写你实际的模型。）
- 你在 Codex 里跑（`codex exec` 跑这份任务书）。