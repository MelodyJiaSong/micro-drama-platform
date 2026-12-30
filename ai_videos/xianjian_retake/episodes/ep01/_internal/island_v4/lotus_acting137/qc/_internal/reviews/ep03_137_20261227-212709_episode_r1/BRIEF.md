# 审稿说明（qc · ep03_137 · 整集 · 第 1 轮）

所有审稿人共用，先读完。审查单目录：`C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_acting137\qc\_internal\reviews\ep03_137_20261227-212709_episode_r1`（下文相对路径都相对它）。

## 材料
本轮投影只审对应试剪的实际画面与声音。原片 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_acting137/review137.mp4 ，24 fps，0 起算。严格按各自任务书的取材限制。初看观众可按顺序看 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_acting137/qc/film 中 page01.jpg 至 page12.jpg，共 60 镜，各四格。其他角色有场内 *_look*.jpg、*_play*.jpg 及分镜拼图。在任务书允许听音时，电影原声也有等时的 10 秒一段 WAV，见 C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_acting137/qc/film/audio ，最后一段按实际长度。声音未能实际听见时如实标注，波形不能代替听感。不使用外部服务、本地模型或本地 GPU。报告依照本单的记录要求，表中相同证据用行号互引即可。只据本轮材料写一份完整报告，保留逐项依据，避免重复抄录。
- 总索引：`materials/index.md`。
- 每镜 `materials/shots/<场>_<镜>/`：`spec.md`（分镜规格、视频路径、成片用的区间、语音识别、剪辑理由）、`sheet4.jpg`（每秒 4 帧）、`sheet1.jpg`（每秒 1 帧）。
- 每场 `materials/scenes/<场>_bounds.jpg`（镜头接口）、`<场>_junctions.md`（接点两侧各 4 秒听到的话）与 `<场>_scene1.jpg`（整场每秒 1 帧）。
- 镜间接点表 `materials/junctions.md`：分镜里每个接点上一镜结尾 ↔ 下一镜开头，带机检疑点（⚠ 重新开场类、ℹ 视角来源切换）。
- 集目录：`C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_acting137\qc\ep03_137`；系列规则：`C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_acting137\qc\bible.md`；故事稿：`C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_acting137\qc\ep03_137\story.md`（结构化版 `story.json`）；人物卡：`C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_acting137\qc\2_世界观人设\characters`；场景卡：`C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_acting137\qc\2_世界观人设\background`。
- 需要时可用 ffmpeg 另抽帧或放大裁切，**只写到你自己的目录** `work/<你的代号>/`。

## 已知、不用报告
仅审本段现有影片。影视素材按整片时间投影，未新做语音识别。不要把无证据的项目标为已通过。

## 规则
- **只读**：不改仓库里任何文件（本审查单目录下你自己的报告与 work 目录除外），不调用任何收费服务，不提交生成。
- **只管你自己那条法则**；顺手看到别的问题列在最后「其他」里，一句话。
- 拿不准写「存疑」并说明怎么核实；证据必须指到镜头、秒数、拼图第几格或文件行。
- 既报产物的错，也报「分镜 / prompt / 规则源本身的问题」。

## 审稿与评分（单审）
- 每个审稿项只有一位当前会话运行时的独立审稿人（a 位，Kimi 或 Codex 二选一），没有第二位、也没有裁决人复核；拿不准的写「存疑」并说明怎么核实，不要因为没人复核就放宽。
评分（0–3 分）：
- **0**：没查或查不了（必须说明原因）
- **1**：有问题（问题表里要有对应条目）
- **2**：基本没问题，有小瑕疵
- **3**：没问题
- 证据规则：打 2 或 3 分必须写证据：指到镜头、秒数、图上位置、文件行或计算数字；没有证据的高分按「没查」处理，打不了勾。（证据至少 8 个字）
- 单审：不做双审分歧和裁决抽查；存疑必须明确证据缺口及核实办法。

## 报告格式（缺一不能打勾）
1. `## 评分表`：任务书里每个评分维度一行：`- <维度编号> <0–3> 证据：<镜头·秒数·图上位置·文件行·计算数字>`，例如 `- P1 1 证据：s3_st2 自拍却双手掰面包（见问题表）`、`- P4 3 证据：s1_st1–st5 首帧放大，手里都有支撑`。可写「3分」、全角冒号；打 0 分写 `原因：…`。第 2、3 轮另写一行 `- R <分> 证据：…`（复核上一轮）。
2. 问题表，每个问题一行，按严重度排序（打 1 分的维度在这里必须有对应条目，「法则·子类」写维度编号）：

| 镜头 | 原条秒数 | 法则·子类 | 严重度 | 本该哪关抓到 | 证据 | 建议改动 |
|---|---|---|---|---|---|---|

   严重度：重出 / 可剪 / 记录 / 存疑。本该哪关：① 故事 / ② 分镜文字 / ③ prompt 或首帧 / ④ 模型随机 / 规则源。
   建议改动要标「便宜」（改文字、出图、改工具即可）或「要积分」（必须重出视频）。
   全部没问题时不写空表，写一行「结论：无问题」。
3. 「整体观察」（≤10 行）。
4. **最后一步打勾**：自己运行任务书里的 `tick` 命令，看到「已打勾」才算完成；被拒就按提示改报告再打。
5. 给调用你的人回 300 字以内摘要：最低分的维度、最严重的 5 条、报告路径、打勾结果。