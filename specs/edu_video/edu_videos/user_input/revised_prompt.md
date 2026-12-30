# 教学视频（edu_videos）— 原始意图

2026-11-08 用户：

- 方向：仿照「代理操控 Python、three.js、Blender 等程序渲染，再拼成视频」的做法，做教学类视频——教用户使用工具、网站、服务；给学生讲微积分、线性代数等，需要 3D 可视化辅助；以及 PPT 级的动画。
- 资源：Codex 出图、Suno 配乐视为免费随便用；Blender 本地免费。工具只用免费且可商用的。
- 结构：单独建一个大系列 `edu_videos/`，下分小系列（如线性代数、机器学习），小系列下再按知识点 / topic 分。

---

## 001 — 2026-11-08 10:25:43 — create-edu-videos

### 指令

建立教学视频大系列 edu_videos/：下分小系列（线性代数、机器学习等），小系列下按知识点 tNN_slug 一支视频；工具只用免费可商用的（Manim、MiKTeX、HyperFrames、KaTeX、Playwright、Blender、本地 TTS）；Codex 出图与 Suno 配乐照常记请求日志。

### 摘要

新建 edu_videos 结构、线性代数知识点地图，请求日志支持 edu_videos 归属

---

## 002 — 2026-11-08 12:04:51 — t03-pilot

### 指令

按 edu_videos 试行流程 best effort 做线性代数 t03「矩阵即线性变换」试点：先调研观众喜欢、易懂的讲法，再写讲稿、配音、动画、配乐、合成，独立审稿后交付。

### 摘要

t03 试点成片与配音/时间轴/字幕/合成工具链

---

## 003 — 2026-11-08 13:12:06 — ai-terms-t01-overfitting

### 指令

先做 AI 高频词系列（每支解释一个简单概念，如过拟合、强化学习、卷积神经网络），挑一个先做；线性代数系列暂停。three.js / Blender 用于需要立体感的概念（如 CNN）。

### 摘要

新建 ai_terms 系列，t01 过拟合成片；频道级共用风格与音色

---

## 004 — 2026-11-08 13:37:32 — series-package-bilingual

### 指令

AI 系列升级：统一片头（Apple 发布会式简约大气，介绍本期内容与建议先修知识）、统一转场与片尾，全系列共用；每期内容须覆盖：要解决的问题及其影响、现实世界的影响案例、看待它的视角（认知层面）、生活类比与比喻；配音要更好听（评估 ElevenLabs 等）；中英文两个版本同时出；整体风格简约高级，可用更强的 3D 工具；欢迎补充建议。

### 摘要

系列片包装、内容框架、中英双版本与配音升级

---

## 005 — 2026-11-08 14:08:44 — local-tts-trial

### 指令

配音先实验本地开源模型（ElevenLabs 额度用完、11-17 重置）：评估 Qwen3-TTS、VoxCPM2 等可商用模型，要求同一音色能说中英文、比现在的 MOSS 更好听；出对比样音给用户挑。

### 摘要

本地 TTS 选型实验：Qwen3-TTS、VoxCPM2 与现用 MOSS 对比

---

## 007 — 2026-11-08 17:59:47 — quant-mft-series

### 指令

新开教学视频系列：讲解系统化中频交易（systematic medium-frequency trading），覆盖中国、美国、欧洲、亚太市场；用全机器学习交易；不同数据（行情 bar 数据、外部另类数据等）在中频交易中的角色、类型、特点、难点与影响力。

### 摘要

新建 quant_mft 系列：Vision、受众、模板与知识点地图

---

## 006 — 2026-11-08 16:41:10 — voxcpm-channel-voice

> severity: medium

### 指令

用户试听本地配音选型样音后选定「用 VoxCPM2 · 男声」。

### 摘要

频道配音定为 VoxCPM2 男声，接入 edu_video.py tts

---

## 009 — 2026-11-08 19:14:55 — review-design-benchmark

> severity: high

### 指令

用户：加入审查机制（native speaker、好懂不废话、例子贴切、认知提升与启发；中英重语义不逐字）；不照搬 portal travel，要最适合本系列的审查与验证；成片色彩风格要精修、不要垃圾动画与配图，用好设计师的方法，需要工具说；需要用户选择的给多个选项对比；看网上同类视频、文章、论文与受欢迎程度、评论，吸取精华。

### 摘要

教学视频审查机制（程序检验已落地）、设计选型对比样张、同类对标调研

---

## 008 — 2026-11-08 18:00:07 — ai-terms-t00-what-is-ai

> severity: medium

### 指令

在 AI 高频词系列开做「什么是 AI」一期（概念依赖图的起点，L0 无前置）：按节目模板 v2，中英双版本，讲稿→配音→动画→合成→独立审稿。

### 摘要

ai_terms 新增 t00 什么是 AI（系列开篇），按模板 v2 制作

---

## 010 — 2026-11-08 20:13:03 — ai-terms-duration-quality-first

> severity: low

### 指令

AI 高频词系列：时长不是约束，不为控制时长删减内容；视频质量最重要。

### 摘要

ai_terms 取消 3–5 分钟时长限制，质量优先

---

## 012 — 2026-11-08 22:37:35 — line-review-v2

> target_artifacts:
>   - tools/edu_review.py
> severity: high

### 指令

用户 2026-11-08：「本期内容」台词很突兀，不是正常人会讲的话；视频 PPT 只该列纲要、相对简练，但 PPT 和台词都差很远。要求借鉴 Portal Travel 引入台词 review 机制，review 整个视频的 PPT 与台词（两者标准不同），中文、英文分别 review，确保两种母语观众都觉得通顺易懂；搭好流程后重新 review、修正、重新制作。

### 摘要

新增台词审 v2（edu_review new/check/issues + line_review.json）：口播与屏幕文字 × 中英四项，每项 Claude/Codex 双审 0–3 评分带证据，分歧与抽查交裁决，最多 3 轮；edu_web screen_dump 逐句导出可见文字与截图；t01 全片按此复审、修正、重做。

---

## 011 — 2026-11-08 20:40:16 — design-v1-t01-v3

> severity: high

### 指令

用户从对比样张选定 S3 浅色舞台、P3 暖琥珀、F3 MiSans、I1 哑光陶土 3D；要求按新设计与审查机制重做，并持续汇报进度。

### 摘要

频道设计规范 v1 落地（网页场景渲染、包装换肤、陶土插图）与《过拟合》v3 讲稿三轮审查、中英重做

---

## 013 — 2026-11-09 08:19:47 — spoken-first-shorter

> target_artifacts:
>   - tools/edu_review.py
> severity: high

### 指令

用户 2026-11-09：口播还有一听就出戏的句子（如「现实里的祸，怎么防」），问流程上怎么预防；视频太长，概念应该用更简练的语言讲清，举例一个就行；「学习 ≈ 压缩」保留，能提升认知。

### 摘要

流程：先说后写（讲解员模型按意思口述成稿）；台词审 v3 加逐句「跟朋友复述」（报告缺了不合格）、串场句与章节标题从严、口语黑名单 lint、审查链 --chain；t01 改成 v5 约 4 分钟：5 章（定义＋学生比方、小实验、学习≈压缩、谷歌流感趋势、怎么防），去掉本期内容卡、认猫、300 次实验、胸片、皮肤癌。

---

## 015 — 2026-11-09 12:28:23 — ai-terms-t09-lagrange

> severity: medium

### 指令

在 AI 里要理解拉格朗日，再做一期视频讲解拉格朗日以及和 AI 的关系与应用

### 摘要

AI 高频词新增 t09 拉格朗日乘子：按 v5 流程（先说后写、台词审 v3、3–5 分钟一个例子）制作中英两版；实验为围栏内找最高点（程序算出），AI 例子为 Safe RLHF 自动调 λ，另带正则化、KL 系数一句

---

## 014 — 2026-11-09 12:19:59 — t00-native-review

> target_artifacts:
>   - edu_videos/ai_terms/t00_what_is_ai
> severity: medium

### 指令

成片交付前再做一轮自审与自修，重点是中英母语听感审查；修完后给出管理应用 episode-preview 预览地址

### 摘要

t00 成片追加母语听感审稿轮（cut_r4），按结论修讲稿/画面并重渲染，提供预览 URL

---

## 016 — 2026-11-09 19:38:44 — ai_terms_wordlist_v2

> target_artifacts:
>   - edu_videos/ai_terms/词表提案_v2.md

### 指令

这个list 太少了，你做点reserach，看其他课程是怎么做的，给我一个新的proposal

### 摘要

调研 8 门同类课程/词表，出 AI 高频词词表提案 v2：6 季 39 期、播放顺序、前置、快线，待用户定

---

## 017 — 2026-11-09 19:51:24 — ai_terms_wordlist_v21

> target_artifacts:
>   - edu_videos/ai_terms/词表提案_v2.md

### 指令

可以，但是过拟合真的是放在第二个位置最好吗？你不用被现有的框架限制住，我重出视频又不要钱

### 摘要

词表提案 v2.1：不受已做三期位置限制重排，过拟合移到怎么学之后（1-7），新增模型与参数、损失函数、反向传播，40 期

---

## 018 — 2026-11-09 20:12:30 — ai_terms_syllabus

> target_artifacts:
>   - edu_videos/ai_terms/课程表.md

### 指令

单独做一期，然后把完整的6季写入md文件我要在UI上能看到。left nav 能navigate

### 摘要

ai_terms 课程表.md 定稿（6 季 40 期，损失函数单独一期），README 指向它

---

## 019 — 2026-11-09 20:16:39 — ai_terms_s1_parallel

> target_artifacts:
>   - edu_videos/ai_terms/课程表.md

### 指令

做完之后，请把1-2 ~ 1-6 并行生成

### 摘要

t10 模型与参数、t11 损失函数、t04 梯度下降、t12 神经网络、t13 反向传播 五期并行制作（各一子代理，按 t09 流程与 s1_bible）

---

## 020 — 2026-11-14 10:39:43 — redian_xiangying_series

> target_artifacts:
>   - edu_videos/redian_xiangying/README.md
>   - edu_videos/redian_xiangying/_shared/dossier_template.md
>   - edu_videos/README.md
> severity: low

### 指令

我们开启一个新的系列剧叫做热点相迎：给一个热点词，先大量搜索互联网，找到最近一段时间相关的所有材料，总结归纳，要有自己的立场，提炼认知精华，再以视频形式展现给大众；视频可含相关人或事物的图片、视频节选、Seedance 模拟视频，穿插像 edu_videos 一样的 PPT 视频，剪辑到一起，Suno 配乐。（追加）采用你的 1，2，3，5，其余不采纳。

### 摘要

新建 edu_videos/redian_xiangying 系列（系列级规则）：采纳定位（热点开场、长期认知为正片）、立场（事实/观点/推测分开、反方最强论证、claims.json 带 as_of）、素材版权分级与 media_ledger.json、研究档案模板；不采纳 Seedance 额外限制、固定片子结构、快慢两条线；平台、语言、主持人声音待定

---

## 021 — 2026-11-14 10:42:40 — redian_trend_pick_t01_t02

> target_artifacts:
>   - edu_videos/redian_xiangying/README.md
>   - edu_videos/redian_xiangying/t01_faa_ground_stop/research/
>   - edu_videos/redian_xiangying/t02_jensen_huang_resigns/research/
> severity: low

### 指令

从网上 search 一些热点话题，比如 youtube、tiktok、抖音等等，然后我们选前两名制作热点视频

### 摘要

2026-11-14 跨平台热榜检索（抖音/微博/B站/知乎聚合、TikTok 标签、YouTube 全球趋势）：第一 美国 FAA 全国地面停飞（11-13），第二 黄仁勋辞任英伟达 CEO（11-12）；建 t01、t02 期目录并启动研究档案

---

## 022 — 2026-11-14 11:30:19 — redian_t01_t02_decisions

> target_artifacts:
>   - edu_videos/redian_xiangying/README.md
>   - edu_videos/redian_xiangying/t02_jensen_huang_resigns/research/
> severity: medium

### 指令

t01 用论点 A（动它的时候最危险）。t02：我们要深度挖掘观众感兴趣的，之间是的背后应该是美国两党之间的斗争，老黄是牺牲的对象，还有就是中美竞争大背景，这些才是有意思的点。英伟达官方素材：直接用就行，这种热点类的剧集不用在意这些条款。平台语言：中英双语，B站＋YouTube。

### 摘要

t01 论点定 A；t02 角度改为两党政治斗争与中美竞争背景下的黄仁勋（作为待证假设补充研究，按系列立场规则检验）；本系列素材不再按网站条款分级（用户决定，素材台账只记来源）；中英双语，B站＋YouTube

---

## 023 — 2026-11-14 11:48:22 — redian_t02_thesis_faa_archive

> target_artifacts:
>   - edu_videos/redian_xiangying/README.md
>   - edu_videos/redian_xiangying/t02_jensen_huang_resigns/research/dossier.md
>   - edu_videos/redian_xiangying/t01_faa_ground_stop/research/archive/
> severity: low

### 指令

t02 论点选「科技战＋两党都拿他打仗」；FAA 原文用 Chrome 存档

### 摘要

t02 主线定为「中美科技战让一个 CEO 的私事变成国家安全问题」，第二层「对华芯片上国会两党都要收紧、只有白宫在放，两党都拿他打自己的仗」（标我们的判断），「牺牲品」作中文舆论说法引用并检验；t01 FAA 公告与声明页用 Chrome 存档到 research/archive/

---

## 024 — 2026-11-14 12:10:26 — redian_t01_script_start

> target_artifacts:
>   - edu_videos/redian_xiangying/t01_faa_ground_stop/
> severity: low

### 指令

现在就开，不用等（t01 中英讲稿现在开写，不等 t02）

### 摘要

t01 FAA 停飞开写讲稿：按 edu「先说后写」——先写每拍意思与事实（beats），再由中英讲解员各自口述成稿，作者剪短核事实，lint 后进台词审

---

## 025 — 2026-11-14 12:31:22 — redian_t02_factcheck_applied

> target_artifacts:
>   - edu_videos/redian_xiangying/t02_jensen_huang_resigns/claims.json
>   - edu_videos/redian_xiangying/t02_jensen_huang_resigns/research/dossier.md
> severity: low

### 指令

（执行 follow-up 023 的延续）t02 独立事实核查 r1 意见落实

### 摘要

t02 claims.json 落实核查 r1（改 34 条、新增 C113–C126，共 126 条）；dossier 第二层论点改为「两党都借这件事追问」、新增风险句与截图禁区；coverage.md 隐私说明改正

---

## 027 — 2026-11-14 14:29:09 — chips-series-start

> target_stage: 1
> severity: medium

### 指令

新建芯片科普系列：用虚拟人物缩小到芯片上参观电路结构与纳米级晶体管、参观制造厂房；两个人物一问一答。流程：先 research 全部芯片细节，再创作 AI 视频；先出 t01 故事板图片给用户 review，再定怎么出视频。系列只讲芯片（用户未选『微观之旅』，按芯片立系列，名字可改）。画面为系列级例外：准确结构用 Blender/代码，人物与氛围镜头可用 Seedance。

### 摘要

建 chips 系列、t01 研究档案与故事板

---

## 028 — 2026-11-14 15:07:35 — chips-cinematic-real-humans

> target_stage: 1
> severity: medium

### 指令

芯片系列画风定为电影写实（故事板选项 S2）；人物改为写实真人（虚构人物，不像任何真实个人）；台词草稿认可，按 edu「先说后写」与台词审流程定稿。据此重做人物设定图与 t01 故事板。

### 摘要

chips 系列画风定 S2 电影写实、人物改真人，重做设定图与故事板

---

## 029 — 2026-11-14 15:47:40 — explore-series-cast

> target_stage: 1
> severity: medium

### 指令

芯片升为「探索系列」的第一个主题，后续还有其他主题；两位主角跨主题、跨系列重复使用，选角时要考虑以后的系列。待定：中英各一对演员（中文版两位中国人、英文版两位欧美人），还是一对混血/多元组合只出一个画面版本、中英配音。

### 摘要

探索系列：主角跨主题复用；选角方案待用户选

---

## 030 — 2026-11-14 15:54:32 — explore-casting-v1

> target_stage: 1
> severity: medium

### 指令

选角方案采纳：一套画面、中英两版配音；向导华人、新手中欧混血（作为推荐方向）；目录改为 edu_videos/tansuo（探索系列），芯片为第一个主题。先生成几组候选人物照片供选角：每人要正面、侧面、背面，以及若干表情图。人物跨主题、跨系列复用。

### 摘要

探索系列选角 v1：向导与新手各几组候选（四视图＋表情）

---

## 031 — 2026-11-14 16:08:41 — explore-cast-chosen

> target_stage: 1
> severity: medium

### 指令

探索系列主角选定：向导林 = 选角 G1（齐耳短发、圆框眼镜，即原林工），新手凯 = 选角 K1（中欧混血，深棕卷发、榛色眼睛、高瘦）。之后所有主题都以这两人为准；用他们重出 t01 故事板。

### 摘要

主角定 G1（林）与 K1（凯），重出 t01 故事板 v3

---

## 032 — 2026-11-14 16:09:59 — explore-vfx-imagination

> target_stage: 1
> severity: medium

### 指令

既然用 AI，特效要做得漂亮、发挥想象力。原则：特效华丽但服务内容——画真实存在的现象（光、电信号、电子、尺度变化、剖开结构），标「示意」；结构本身仍按研究档案、不画装饰性假电路花纹与假文字。取代 follow-up 028 画风里「不画发光电路、全息投影」的限制。

### 摘要

探索系列加想象力特效（服务内容、标示意），重设计 t01 故事板 v3 的特效

---

## 033 — 2026-11-14 16:42:00 — explore-cast-turntable

> target_stage: 1
> severity: low

### 指令

用户批准提交林与凯的 Seedance 建立视频（15 秒，中英各一句＋原地转身，seedance2.5 720p 16:9）。

### 摘要

提交林、凯建立视频

---

## 034 — 2026-11-14 16:50:17 — explore-guide-recast

> target_stage: 1
> severity: medium

### 指令

女主（向导林）要很漂亮、知性美、有学识；再出 5 组候选照片（四视图＋表情）与 G1 对比，重新选。

### 摘要

向导重新选角：casting_v2 五组知性美候选

---

## 035 — 2026-11-14 17:00:41 — explore-guide-recast-v3

> target_stage: 1
> severity: medium

### 指令

向导选角以 G5（低发髻、无眼镜、清冷优雅）和 G6（侧分齐耳短发、细黑方框、干练）为基础，再漂亮一点，再出 5 组新照片对比。

### 摘要

向导选角 v3：基于 G5/G6 更漂亮的五组

---

## 036 — 2026-11-14 17:10:47 — explore-guide-g9

> target_stage: 1
> severity: medium

### 指令

向导林定为选角 v3 的 G9（基于 G5：低发髻、不戴眼镜、知性美）；出她的 Seedance 建立视频（用户已同意提交）。原 G1 的参考与建立视频归档作废。

### 摘要

林改定 G9，出立绘与建立视频

---

## 037 — 2026-11-14 17:19:47 — explore-turntable-fullbody

> target_stage: 1
> severity: low

### 指令

人物建立视频必须全身入画（头顶到鞋底完整可见）。林 G9 的建立视频只到大腿，不合格，重出。验收时取景不是全身就判不过。

### 摘要

林建立视频重出（全身）；建立视频验收加全身一条

---

## 026 — 2026-11-14 12:44:32 — redian_t01_full_production

> target_artifacts:
>   - edu_videos/redian_xiangying/t01_faa_ground_stop/
> severity: medium

### 指令

给我 preview url / 等你做完了给我 preview url；素材①②都下；等 Seedance 做完再给 preview

### 摘要

t01 做到成片再给 /episode-preview 链接：网页场景、下载 Commons 公共领域图片与白宫记者会视频（登记 media_ledger）、Seedance 镜头 prompt 交用户点生成、配音、Suno 配乐、合成

---

## 038 — 2026-11-14 17:37:43 — t01-storyboard-g9-selfcheck

> target_stage: 1
> severity: medium

### 指令

用定稿主角（林 G9、凯 K1）重出 t01 整集故事板图；出完自检＋独立审稿，不满意就改到满意（每格最多重出两次，仍不过交用户）；生成视频前先给用户预览。

### 摘要

t01 故事板 v4（G9）整集重出＋自检迭代，出片前用户预览

---

## 040 — 2026-11-14 20:35:09 — tansuo-preview-drama-style-audio

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip/
> severity: medium

### 指令

探索 t01 的故事板预览改成和短剧「拍摄」模块页同样的样式（参照 /drama?drama=ai_videos/chuanyue_yiri&episode=ep01&module=filming）。另加一个整集「音频预览」：不出视频，用本地 TTS 按人物声音模拟出整集对白，让用户真实体验听感；播放器下方像视频一样显示 scene / shot 进度条；音频时间轴尽量和以后真实视频一致，作为出视频前更完整的审阅材料，代理也用它自检。以后每次出视频前的预览都要包括这个音频预览。

### 摘要

t01 故事板预览改为短剧拍摄页样式；新增整集音频预览（本地 TTS、scene/shot 进度条、时间对齐成片），今后出视频前必给

---

## 043 — 2026-11-14 21:31:41 — review-claude-single-only

> severity: high

### 指令

教学视频的台词审、专家审、母语听感审一律只用一位 Claude 审稿人，不用 Codex，不做双审对比裁决。

### 摘要

edu 审查改为 Claude 单审

---

## 045 — 2026-11-14 22:24:38 — tansuo-s2-lipids

> target_artifacts:
>   - edu_videos/tansuo/README.md
>   - edu_videos/tansuo/t11_what_is_ldl/
> severity: high

### 指令

探索系列开新一季：血脂。讲血脂的原理、低密度脂蛋白（LDL）是什么、好与坏，他汀药是否应该服用，正确的健康方法，以及针对不同情景（人群、化验结果）的处理。先做详尽的医学研究与分析、找足够多的资料，再用视频特效与丰富的剧情展现给观众。

### 摘要

探索第二季「血脂」：医学研究档案 → 季地图 → 试点期故事

---

## 046 — 2026-11-14 23:00:48 — tansuo-s2-ldl-root-cause

> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/research/
> severity: medium

### 指令

血脂季研究补一个角度：低密度脂蛋白升高的根本原因是什么；他汀是在解决根本问题，还是只解决表象。

### 摘要

血脂季研究加角度：LDL 升高的根因、他汀治本还是治标

---

## 039 — 2026-11-14 20:31:55 — redian_t02_full_production

> target_artifacts:
>   - edu_videos/redian_xiangying/t02_jensen_huang_resigns/
> severity: medium

### 指令

（电脑重启后接续）不是荒野生活，是热点相迎的两个 topic：黄仁勋、美国飞机事件；没做完的继续；做好了之后给我 preview url；t02 Seedance 4 条同意都提交

### 摘要

t01 已成片待审；t02 从讲稿做到成片：讲稿要点→中英讲解员口述→台词审→配音→网页场景＋Seedance 4 镜（用户已同意，约 480 积分）＋公开图片→Suno 配乐→合成→/episode-preview 链接

---

## 041 — 2026-11-14 20:47:54 — redian_t02_images_voice_fluency

> target_artifacts:
>   - edu_videos/redian_xiangying/t02_jensen_huang_resigns/
> severity: medium

### 指令

图片少了点，没有 public 的图片就让 codex 生成；中文配音一听就是电脑，ElevenLabs 效果会好吗、还有没有其他付费专业中文配音 API → 先试 ElevenLabs；文字不够通顺流畅

### 摘要

t02：补公开图片（国会议员官方照、总部、港口等）＋Codex 生成示意图（不出真人、标 AI 生成）；讲稿中英按通顺流畅重写一轮再进台词审；ElevenLabs 中文母语音色 5 句样音给用户盲听，定了再决定 t01/t02 是否换配音引擎

---

## 042 — 2026-11-14 21:21:17 — edu-line-review-claude-single

> target_artifacts:
>   - tools/edu_review.py
> severity: medium

### 指令

我上次已经说了，审稿之后只用claude，不用codex，不然太慢了，全部改成单一审稿

### 摘要

教学视频台词审（tools/edu_review.py）改 Claude 单审：line_review.json models 去掉 b 位，slots_of() 按 models 定审稿位，单审时 a 位评分即最终分、不对比不裁决；checklist/issues 兼容单审；edu README 同步；t02 lines_r1 进行中的审查单转单审（停掉 4 个 Codex 位）。上次（chuanyue_yiri 065）只改了短剧 review_run.py，没覆盖 edu_review.py

---

## 047 — 2026-11-15 00:26:55 — tansuo-t01-length-principle

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip/
> severity: medium

### 指令

探索 t01 不用在意 3–5 分钟的时长约定，质量优先；第 8 场晶体管开关原理在本期讲透（为什么不加电不通、加电为什么通），不留给下一期。

### 摘要

t01 不限时长、质量优先；开关原理本期讲透（t02 选题顺延）

---

## 048 — 2026-11-15 00:31:57 — tansuo-s2-family-offscreen

> target_artifacts:
>   - edu_videos/tansuo/README.md
>   - edu_videos/tansuo/t11_inside_an_artery/beats.md
> severity: low

### 指令

血脂季：凯的家人不露面，片中只有林和凯两人讲解；家人只通过凯的台词和道具（化验单、出院单）出现，不新增选角与人物资产。

### 摘要

血脂季家人不露面，纯两人讲解

---

## 049 — 2026-11-15 10:38:14 — tansuo-s2-no-doctor-endorsement

### 指令

探索第二季血脂不安排持证医生审稿署名；全季不做任何药物推荐。保留科普边界：只解释机制与证据，不给用药、停药或剂量建议，提醒观众与医生讨论个人风险。

### 摘要

血脂季不请医生署名，不做药物推荐

---

## 050 — 2026-11-15 16:23:23 — tansuo-t11-add-statin-mechanism

### 指令

在探索第二季试点 t11 故事板中加入他汀类药物解释：说明肝细胞胆固醇合成、LDL 受体增加与血中 LDL 清除，以及它对血管壁致病原料和 LDL 升高原因的不同作用。遵守 follow-up 049：不做药物推荐，不给剂量或停药方案。

### 摘要

t11 增加他汀机制与治本治标解释

---

## 051 — 2026-11-15 16:28:31 — tansuo-t11-statin-lipid-outcome

### 指令

t11 他汀段还需解释他汀与血脂的关系：血脂是总称，他汀主要降低 LDL 等致动脉粥样硬化颗粒，而非清除所有血脂；说明降低 LDL 有遗传学与临床结局证据，能减少心梗和卒中，不只是改善化验数字，同时解释绝对获益取决于基线风险、降幅和持续时间，且不能消除全部风险。不作药物推荐。

### 摘要

t11 补充他汀与血脂关系及降 LDL 是否解决问题

---

## 052 — 2026-11-15 17:03:12 — tansuo-storyboard-nav-workflow

### 指令

芯片 t01 与血脂 t11 的故事板都统一为按一期组织、短剧 filming 样式的按场/镜卡片，并能从左侧导航进入；把这一故事板入口与人工审查顺序写进探索系列流程。

### 摘要

芯片与血脂故事板统一入口并写入系列流程

---

## 044 — 2026-11-14 22:20:09 — tansuo-t01-story-rewrite

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip/
> severity: high

### 指令

探索 t01 台词与故事重做：现在的台词太单薄，没有铺垫；要有情节、慢慢引入，提出观众真正感兴趣的问题，解释要详细。先调研别的文章和视频怎么讲「芯片里面有什么」，浓缩精华，再丰富成一个生动的故事，配上情景和特效展示给观众。

### 摘要

t01 重写：调研同类讲解 → 有铺垫的故事、观众关心的问题、详细解释、情景与特效

---

## 053 — 2026-11-15 17:29:56 — t11-v2-review

### 指令

审查探索血脂 t11 故事板 v2（15 格），给出通过与否；解释每个 scene 只有一个 shot 的原因，并核对是否已形成实际分镜。

### 摘要

核查 t11 v2 概念板、场镜映射与独立审稿状态

---

## 054 — 2026-11-15 17:34:23 — t01-visual-shot-decomposition

> severity: high

### 指令

用户指出故事板每个 scene 只有一个 shot，且同地点被拆成多个 scene；要求修正后提供整集 preview。按实际地点重组场景，按画面动作拆多镜，同步故事板与中英文音频预览，保留台词与时间轴。

### 摘要

t01 按实际场景重组并拆分视觉镜头

---

## 056 — 2026-11-15 18:01:32 — chip-storyboard-review-repair

### 指令

Review 探索 t01_inside_a_chip 当前故事板与关联讲稿、事实和资产，把能确认的问题全部修补并独立复审。

### 摘要

复查并修补芯片 t01 故事板

---

## 055 — 2026-11-15 18:00:37 — t11-v3-fix-review

### 指令

修复t11血脂v2审查中该修的全部问题，含真实场镜组织、复杂机制展示顺序、证据措辞与比较图、摄影调度及预览；修后独立复审。

### 摘要

t11 v3分镜修订及复审

---

## 058 — 2026-11-15 18:19:42 — t11-codex-review

### 指令

你来接手，把Kimi没完成的复审做完。用户授权本次由Codex直接完成t11复审，保留实际审稿者身份，不冒充独立Kimi审稿。

### 摘要

t11由Codex接手复审及问题闭环

---

## 059 — 2026-11-15 18:36:24 — t11-liver-motion

### 指令

肝脏讲解段PPT过多、video太少，改为更生动的动态视频表达。保持知识准确，以镜内动作讲清机制，减少文字卡。

### 摘要

t11肝脏段改为连续动态演示分镜

---

## 060 — 2026-11-15 18:37:56 — t11-cinematic-graphics

### 指令

PPT的style也不够fancy。与肝脏动态改造一起，将t11说明性图表升级为更有电影感、景深和精致排版的视觉；不要牺牲科学准确性与可读性。

### 摘要

t11图表视觉升级，与肝脏动态分镜统一

---

## 057 — 2026-11-15 18:19:37 — chip-codex-takeover

### 指令

用户要求Codex接手完成Kimi未完成的t01 review与修补。本次由fresh-context Codex接替额度受限Kimi做独立审稿，仅限此任务，不修改仓库通用审稿规则；补当前故事板缺失首帧及P11改设计重制，按当前版本审图和记录。

### 摘要

Codex接手芯片t01审稿与缺图补齐

---

## 063 — 2026-11-15 19:43:21 — jensen-reboot-resume

### 指令

用户制作追踪热点黄仁勋一期时电脑重启，要求核对实际进度并接续完成；范围为热点相迎 t02_jensen_huang_resigns，保留其他会话改动。

### 摘要

恢复黄仁勋一期，核对成片与审查并继续未完成工作

---

## 061 — 2026-11-15 19:42:34 — t11-reboot-resume

### 指令

电脑重启后核查探索第二季血脂t11的实际制作进度，保留既有产物并从中断处继续完成后续可执行制作。

### 摘要

血脂t11重启续跑：核对v4产物并推进正式双语讲稿和音频准备

---

## 062 — 2026-11-15 19:42:38 — chip-reboot-resume

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip/

### 指令

我之前做芯片这部探索剧，做到一半电脑重启了，帮我看下做到哪里，然后继续做

### 摘要

核对芯片t01重启前存档并接续中英有声故事板样片

---

## 064 — 2026-11-15 19:51:49 — jensen-media-dominant-v2

### 指令

用户指出黄仁勋一期画面存在重大问题，要求以图片和视频为主，图片占据80%的页面空间以抓住观众；重改本期中英视觉与成片，保留已定讲稿和配音，局部规则不升仓库级。

### 摘要

黄仁勋t02视觉v2：图片视频占80%以上，重排并输出中英成片

---

## 065 — 2026-11-15 19:53:47 — t11-liver-lipoprotein-research-vfx

### 指令

深入研究肝脏如何合成组装与释放脂蛋白、脂蛋白类别及LDL亚型、肝脏回收机制与选择性、HDL/残粒路径以及他汀影响，扩充血脂t11讲解，并把该部分设计制作为特效视频。LHL暂按LDL理解并同时核对HDL，不将未确认缩写当正式术语。

### 摘要

血脂肝脏段深化研究并扩展连续特效演示

---

## 066 — 2026-11-15 19:56:36 — chip-role-perspective-dialogue

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip
>   - edu_videos/_shared/review
>   - .agents/skills/ai-videos-character-sim

### 指令

用户指出Kai“行，我先信一半”不像生活中正常人说话。要求主代理逐句代入Kai，另一位独立agent逐句代入Lin，体会当下是否会顺口说出来；全片执行、修复问题，并加入Codex和Kimi共用流程。

### 摘要

芯片t01全片逐角色说出口审查、修复及共用流程补漏

---

## 067 — 2026-11-15 21:16:12 — t11-codex-seedance-visuals

### 指令

t11_inside_an_artery 的肝脏段及其他适合写实呈现的画面改用 Codex 生成更逼真的故事板图片；后续绝大部分镜头计划用 Seedance 制作视频，故事板与镜头提示词需明确高质量特效及其所表达的真实生理过程。

### 摘要

t11 故事板转向 Codex 写实关键帧与 Seedance 高质量特效视频

---

## 068 — 2026-11-15 22:59:26 — chip-jimeng-preview-audio

### 指令

用户明确授权复用 tools.jimeng_api.JimengAPI 或 tools/jimeng.py，为 edu_videos/tansuo/t01_inside_a_chip 当前中文 episode preview 制作配音与背景音乐，积分支出已授权；沿用 RequestLog，结果未知只查询原任务，不重复提交。

### 摘要

用即梦 SeedAudio 与 SeedMusic 完成芯片 t01 中文 preview 配音和背景音乐并验证接入

---

## 069 — 2026-11-21 09:30:36 — chip-elevenlabs-voice

### 指令

用户要求芯片一期改用 ElevenLabs 可商用配音，改善现有配音并更新预览。

### 摘要

核对额度、商用资格与音色，替换双语配音并验证预览。

---

## 071 — 2026-11-21 09:46:51 — chip-more-voice-samples

### 指令

用户要求再提供几句ElevenLabs配音试听。

### 摘要

补充林和凯的少量对白样音并提供可播放媒体链接。

---

## 072 — 2026-11-21 10:15:52 — chip-new-model-sample

### 指令

用户授权用新版ElevenLabs重新生成中文小样，优先核查普通话读音。

### 摘要

查询实际可用模型，生成对照样音并提供试听链接。

---

## 073 — 2026-11-21 10:19:53 — chip-v4-casting-direction

### 指令

用户试听v4后反馈感觉好很多，下一步寻找适合本剧的场景和音色；场景含义待澄清。

### 摘要

记录v4小样正向反馈，确定角色选声与情境试听方向，不视为整集音频放行。

---

## 070 — 2026-11-21 09:36:59 — t11-elevenlabs-commercial-voice

### 指令

血脂 t11 改用 ElevenLabs 的可商用配音改进预览；核对额度、商用条件和现有入口，遵守请求审计与扣额度生成由用户人工点击。

### 摘要

血脂t11改用ElevenLabs可商用配音改进预览

---

## 075 — 2026-11-21 13:24:08 — chip-seedance-720p

### 指令

用户明确要求开始生成芯片视频，直接720p，声音用此前人物建立视频原音作为reference。使用已切换的Dreamina账号。

### 摘要

锁定原人物声样及720p，准备并提交当前镜头，保存回执和视频。

---

## 076 — 2026-11-21 14:34:00 — chip-flow-rebuild

### 指令

用户否定芯片开场剧情台词，要求独立冷眼观众审查并大改故事flow与两人对话。暂停后续付费视频，先修故事因果和接话。

### 摘要

独立观众诊断全篇，重建开场与全片推进，逐角色复核新稿。

---

## 077 — 2026-11-21 15:03:58 — chip-checklist-review

### 指令

按一页checklist完成芯片审查；需要时直接改剧情和重生成故事板图。探索表默认神奇工具，两人直接缩小进去，不解释进入方式。

### 摘要

固化新版双语剧本与分镜、独立逐角色/观众/事实审查，更新预览和清单，真实听审与生成授权不伪造。

---

## 079 — 2026-11-21 16:45:38 — artery-validate-dialogue

### 指令

检查血脂作品当前制作状态并验证修正，重点台词自然度、人物反应与知识准确性。

### 摘要

血脂t11双语台词和制作状态复核修正

---

## 078 — 2026-11-21 16:17:29 — chip-public-animation

### 指令

用户要求减少电路图，改用生动动画和比喻解释基础知识；双人对白更口语，可增删镜头

### 摘要

芯片v4大众叙事改编：去工程电路图，动画动作承接知识，重新逐角色与观众科学审查

---

## 080 — 2026-11-21 18:05:48 — artery-production-resume

### 指令

继续血脂t11制作，不停在状态汇报；完成可自动推进的审查、音频预览及画面准备，沿用既定模型音色和出片审批边界。

### 摘要

血脂v2.2进入实际制作与新版音频预览

---

## 081 — 2026-11-21 18:16:13 — t01-chip-narrative-dialogue-repair

### 指令

修复探索系列芯片 t01 当前剧本和台词：开场直接出现芯片导致观众缺乏处境与目标，整集排查同类叙事断裂；两人对话须符合现实交流。复盘并修复审稿流程为何未拦截，重建相关预览并完成独立复审。

### 摘要

修复芯片 t01 的观眾理解、生活化对白与失效审查流程

---

## 074 — 2026-11-21 11:16:45 — t03-apec-trilateral-video

### 指令

制作热点相迎 t03：深圳 APEC 峰会、中俄美元首会晤及中美俄关系；中英双语，至少 80% 时间由视频或图片覆盖，其余可用网页图形；使用真实新闻素材、配音与 Suno 配乐；大众视角、有梗、有独特观点，事实/观点/推测分开。

### 摘要

制作深圳 APEC 与中俄美元首会晤热点视频中英版

---

## 082 — 2026-11-22 10:51:34 — t11-seedance-native-audio

### 指令

把探索系列血脂 t11 的成片配音改为 Seedance 生成视频的原生配音，不再用外部 TTS 音轨覆盖；保留整集音频预览作为出片前听审，收费视频仍由用户人工提交。

### 摘要

血脂 t11 改用 Seedance 视频原生配音

---

## 083 — 2026-11-22 11:00:16 — redian-topic-selling-points

### 指令

热点相迎今后每期除主 topic 外，先选 2–3 个卖点且不超过 3 个；research 以主 topic 和卖点为中心，讲稿围绕它们做观众愿意看的叙事，不做平铺叙事或资料总结。apec_trilateral 可用中美长期竞争、俄乌战争影响、俄罗斯此后与欧洲关系三个卖点。

### 摘要

热点系列建立主 topic + 最多三个卖点的研究与叙事规则

---

## 085 — 2026-11-22 11:18:18 — t11-high-level-knowledge-spine

### 指令

血脂t11先不出成品，先提炼互相关联的high-level知识点，理顺因果主线，再据此确定拍摄中心；解决当前内容堆砌、主线不够突出的问题。

### 摘要

先理顺血脂t11知识主线与拍摄中心

---

## 087 — 2026-11-22 11:47:15 — t11-outline-selective-retention

### 指令

按讨论结果重新整理血脂t11高层大纲，把LDL跨完整内皮进入、ApoB100与蛋白聚糖结合导致选择性滞留及后续氧化聚集作为全剧中心，再串联斑块、他汀和个人获益；暂不制作成品。

### 摘要

以选择性滞留为中心重整血脂t11大纲

---

## 086 — 2026-11-22 11:28:48 — t01-chip-audience-question-chain

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip/story_v2.md
>   - edu_videos/tansuo/t01_inside_a_chip/beats.md
>   - edu_videos/tansuo/t01_inside_a_chip/script.md
>   - edu_videos/tansuo/t01_inside_a_chip/script.en.md
>   - edu_videos/tansuo/t01_inside_a_chip/storyboard
> severity: high

### 指令

重制探索系列 t01：以观众四问组织全片——上百亿个开关在哪里、东西不动怎么开关、简单通断怎样产生复杂计算、原理不神秘为什么难造。开关解释先用简短静电比喻建立隔空作用直觉，再回到同一晶体管演示，不在首轮口播堆栅极等术语。重做中英剧本、分镜、审查和整集 preview，暂不提交收费视频。

### 摘要

t01按观众兴趣链重制并用生活化比喻解释开关，重建中英预览

---

## 090 — 2026-11-22 13:46:29 — t01-chip-retry-missing-local-audio

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip/audio/preview
> severity: medium

### 指令

已确认 t01 v6 中文林 l27 原请求 aca616ac-937f-52c2-bd56-f5b37cd7915a 无产物、无回执，允许用新的请求ID重新生成这条本地免费配音；继续完成中英修复版preview、冷看与验证，不再询问。

### 摘要

授权t01中文l27在确认无产物后换新ID重配并完成预览

---

## 088 — 2026-11-22 12:00:11 — t11-retention-preview

### 指令

按已确认的选择性滞留大纲更新血脂t11故事板预览，复用现有首帧，突出跨内皮进入、离开与ApoB100-蛋白聚糖滞留、长期斑块、他汀和绝对获益；不提交收费视频。

### 摘要

更新血脂t11选择性滞留故事板预览

---

## 091 — 2026-11-22 13:53:24 — t11-everyday-dialogue-risk-analogy

### 指令

血脂t11对照实验减少学术表达，用大众语言、动画和比喻讲清；全片对话去除官话，像生活中两个人自然交流。暂停旧英文音频，修订故事板后再生成。

### 摘要

血脂t11对话口语化并重做风险类比

---

## 094 — 2026-11-22 16:27:16 — all-audio-via-media-service

### 指令

全仓今后所有音频生成，包括配音、音乐、音效和音频预览，统一通过独立 media_generation_service；本仓库只保留制作编排与HTTP客户端，不直接调用本地模型或供应商。剪辑、混音、格式转换等非生成处理不受此限。

### 摘要

所有音频生成统一走media_generation_service

---

## 095 — 2026-11-22 16:36:45 — remove-other-audio-generation-routes

### 指令

制作仓库只保留media_generation_service作为声音合成知识与生成入口；删除其他声音引擎的兼容脚本、独立后端项目、音色实验、现行文档与配置中的替代路线。保留统一HTTP客户端、后期混音/剪辑、现有音频资产及不可改写的历史审计。

### 摘要

清理其他声音合成路线，仅保留统一媒体服务

---

## 084 — 2026-11-22 11:17:05 — apec-trilateral-remake-selling-points

### 指令

apec_trilateral 按主 topic 与中美长期竞争、俄乌战争影响、俄罗斯此后与欧洲关系三个卖点完成补研和检查，然后重写并重新出片。

### 摘要

t03 按三个卖点重研重写并重出双语成片

---

## 089 — 2026-11-22 13:12:13 — apec-review-new-round-authorization

### 指令

用户明确授权 apec_trilateral 在第三轮台词审未过后继续修订并另开独立审查；清零后再做观众审、配音和出片。

### 摘要

授权t03第三轮未过后继续修订并重审

---

## 097 — 2026-11-22 17:06:06 — t11-remote-audio-preview

### 指令

用media_generation_service接入的远程语音模型生成血脂t11双语音频，禁止本地GPU和本地模型，完成后实测并交付preview URL。

### 摘要

血脂t11改用远程配音生成预览

---

## 098 — 2026-11-22 17:42:31 — t11-evidence-only

### 指令

删除血脂t11雨伞和假设算例；他汀有效性只给权威链接和原文短摘录，无权威则一句话带过，个人风险简短收束，重新生成受影响预览。

### 摘要

血脂t11删除雨伞假设改权威证据

---

## 099 — 2026-11-22 18:19:23 — apec-video-interleaving-voice-options

### 指令

t03中后段增加精选真实视频素材穿插，避免连续信息图；声音提供4个同文本远程音色样音，由用户选择后再重建音频与出片。

### 摘要

t03增加视频素材穿插并提供四个音色选项

---

## 092 — 2026-11-22 14:57:10 — t01-opening-spoken-naturalness-escape

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip/script.md
>   - edu_videos/tansuo/t01_inside_a_chip/reviews/checklist_086
>   - edu_videos/tansuo/README.md
> severity: high

### 指令

用户指出当前l03‘可开关又没脑子。再多也只是通和断，怎么就让手机会算了？’明显拗口、不像对话。追查逐角色、整段会话和静音冷看为何放行，修复中英台词与受影响预览，并把口语自然与知识点意图分开审查；不再询问。

### 摘要

修复t01开场拗口主问题并复盘口语审查逃逸

---

## 093 — 2026-11-22 16:16:44 — t01-spoken-skill-and-audio-performance

> target_artifacts:
>   - .agents/skills/ai-videos-character-sim/SKILL.md
>   - edu_videos/tansuo/README.md
>   - tools/audio_preview.py
>   - tools/tests/test_audio_preview.py
> severity: high

### 指令

研究可用于中文生活化对白创作与验证的现有skill或可靠方法，解决v2仍放行‘单个开关不聪明’的问题；拆解最近配音任务47分38秒实际耗时，定位生成、ASR回听、模型加载和排队成本并优化。继续修订当前预览，不再询问。

### 摘要

研究中文口语skill并拆解优化配音耗时

---

## 096 — 2026-11-22 16:37:05 — audio-remote-models-only

> target_artifacts:
>   - tools/audio_preview.py
>   - .agents/references/project/media_generation_service.md
>   - edu_videos/tansuo/README.md
> severity: high

### 指令

所有声音有关的工作统一通过 media_generation_service，禁止使用本地GPU或本地模型。既有VoxCPM本地预览仅作历史；后续从服务目录选择实际可用的远程声音模型，保留音色一致性、请求审计和回听质检，不再询问。

### 摘要

声音统一走媒体服务且禁用本地GPU和模型

---

## 103 — 2026-11-22 21:06:47 — chip-agent-rereview

### 指令

重新review探索系列芯片t01当前版本，阅读新Agent文本接口并选择适合任务进行一次真实试用；先models，固定request_id并经MediaAgentClient归属审计，结果只作建议，不替代独立审稿。

### 摘要

芯片v6重新审查及storyboard_check单次试用

---

## 104 — 2026-11-22 21:13:17 — chip-agent-empty-result

### 指令

继续排查芯片storyboard_check任务unknown且正文为空的原因，保留原任务ID，核对原回执并修复可验证的接口问题；不盲目重复生成。

### 摘要

排查Agent纯文本空结果并验证修复

---

## 105 — 2026-11-22 21:29:17 — chip-agent-small-validation

### 指令

用户要求现在实际验证新API；用芯片当前小场景做一次真实storyboard_check调用，预先封存已知问题后对照结果和误报；不重复提交原unknown任务，不生成媒体。

### 摘要

新Agent接口小场景真实有效性验证

---

## 102 — 2026-11-22 20:19:06 — t01-natural-switch-question-and-live-chip-vfx

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip/script.md
>   - edu_videos/tansuo/t01_inside_a_chip/script.en.md
>   - edu_videos/tansuo/t01_inside_a_chip/storyboard/plan_v6.json
> severity: high

### 指令

t01当前l03“它们只会通和断”不自然，改为生活化追问并同步英文；缩小进入芯片后增加一段芯片正在运作的华丽特效，信号与内部结构联动。遵守完整validation默认一次的新规则，本次修改后由用户选择局部validation直接ready或重新完整validation，不自动全套重跑。

### 摘要

修复开关问句并新增芯片运作特效段

---

## 106 — 2026-11-23 21:07:32 — t11-720p-release

### 指令

确认血脂t11当前v9按720p出片；保留用户整期听审确认与Seedance本人点击生成的硬门槛。

### 摘要

确认t11 720p出片范围与人工生成边界

---

## 100 — 2026-11-22 18:19:34 — t11-production-readiness

### 指令

完成血脂t11出片前剩余审查与资产机检，达到ready再报告；不得代替用户整期听审或最终生成确认，未满足不得提交正片。

### 摘要

完成血脂t11出片前准备与审查

---

## 101 — 2026-11-22 19:11:20 — apec-c-voice-confirmed-release

### 指令

用户选择C音色并确认当前中英整期音频预览，同意按该版渲染双语视频。

### 摘要

t03 C音色整期听审确认并授权渲染

---

## 108 — 2026-11-23 22:12:31 — t11-bilingual-audio-approved

### 指令

用户明确确认血脂t11当前v9双语整期听审通过，完成audio出片闸门；720p Seedance仍由用户本人点击。

### 摘要

确认t11双语听审通过并完成最终出片闸门

---

## 107 — 2026-11-23 21:08:56 — t03-revised-audio-visual-release

### 指令

用户确认当前中文整期音频预览，并授权按修正版双语音频、1080p真实视频与清晰图表重渲双语成片，完成QC后交付preview。

### 摘要

确认 t03 音频并授权双语重渲

---

## 109 — 2026-11-23 22:12:38 — t03-l21-audio-confirmed

### 指令

用户确认英文l21由Europe改为the EU后的整期音频，授权完成英文修正版及双语最后两处画面修订并交付preview。

### 摘要

确认 t03 l21 修正音频并完成最终重渲

---

## 110 — 2026-11-23 22:29:13 — t11-dreamina-720p-authorized-production

### 指令

澄清Seedance规则为必须获得用户明确授权，不要求用户网页人点；本次已授权代理通过Dreamina按720p生成血脂t11正片，逐段保留任务ID、审计与恢复证据。

### 摘要

授权Dreamina生成t11双语720p正片

---

## 111 — 2026-11-24 08:00:31 — t11-resume-after-credit

> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/production_run.json
> severity: high

### 指令

用户已充值，继续完成t11剩余8段；只重试5个明确失败任务，不重提90个已完成任务。

### 摘要

恢复Dreamina会话，受控重试明确失败片段，完成双语720p正片与预览审查。

---

## 114 — 2026-11-24 21:26:45 — t11-native-voice-consistency

> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery
> severity: high

### 指令

用户要求作者自审当前双语成片，先不重出video；多处声音不一致直接修掉。

### 摘要

只审查画面与叙事问题，音轨经media_generation_service修复，沿用主角自己参考声样，不用preview音色；修复后回贴原画面并更新preview。

---

## 115 — 2026-11-24 21:59:19 — t11-restore-jimeng-native-audio

> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery
> severity: high

### 指令

用户认为固定音色修复版不如之前，要求用即梦里面的声音。

### 摘要

撤销固定SeedAudio后期配音，恢复此前即梦Seedance随视频生成的原声音轨；不重出视频，保留修复版审计。

---

## 116 — 2026-11-24 22:12:04 — t11-seedaudio-reference-dub

> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery
> severity: high

### 指令

用户指出SeedAudio可上传reference声音，要求用统一主角声音reference生成配音。

### 摘要

核对并实现SeedAudio reference音频配音；全片统一主角声样，保持现有视频不重出，完成后替换双语preview音轨。

---

## 112 — 2026-11-24 20:36:05 — new-distillation-video

### 指令

在 AI 高频词系列新建一期讲解什么是蒸馏；独立研究、设计、验证和制作，由代理自行决策并持续做到完整正片 ready，中途不提问。

### 摘要

新建蒸馏教学视频并自主完成研究、验证、制作与正片交付

---

## 113 — 2026-11-24 20:36:06 — distillation-taiwanese-male-voice

### 指令

蒸馏这期的中文配音选用台湾男声那个音色。

### 摘要

蒸馏教学视频中文配音指定台湾男声

---

## 117 — 2026-11-28 09:34:21 — t11-current-production-assessment

### 指令

核对血脂系列当前制作进度、现有成片和质检证据，评估已完成部分、遗留问题与下一步。

### 摘要

核对血脂t11制作现状与验收边界

---

## 118 — 2026-11-28 09:41:15 — t11-native-video-reference-other-audio

### 指令

血脂配音修正：Seedance生成的视频保留对应视频的原生声音；其他部分使用已上传的Seedance audio reference作为声音参考，不再整片统一覆盖原生音轨。恢复并核对双语成片，保留旧版。

### 摘要

血脂t11按画面来源恢复Seedance原声与参考配音

---

## 119 — 2026-11-28 09:59:40 — t11-audio-reference-consistency-query

### 指令

用户反馈当前对白声音仍不一致，要求核实当前成片实际使用的reference；区分Seedance原生生成用的分语言声样与其他画面SeedAudio参考克隆配音，明确听感一致性尚未验收，不据来源校验宣称音色一致。

### 摘要

核对血脂对白参考来源及一致性验收缺口

---

## 120 — 2026-11-28 10:04:40 — t11-v06-native-voice-mismatch

### 指令

用户明确指出血脂V06部分音色与参考声样明显不一致。定位该镜分段、语言与实际提交参考，记录用户未通过及修复范围；保留Seedance视频原声策略，不用SeedAudio直接覆盖原生对白。

### 摘要

定位血脂V06原生对白音色偏离参考的问题

---

## 121 — 2026-11-28 10:16:44 — t11-reference-audio-voice-repair

### 指令

修复血脂当前所有标记待修的音色，核对SeedAudio API上传reference audio能力；若媒体服务没有则直接更新media_generation_service。使用主角参考声样修复待修对白并回贴原画面，保留未受影响原声音轨及旧版，不新增视频生成。

### 摘要

通过SeedAudio参考音频修复血脂待修音色

---

## 123 — 2026-11-28 11:18:20 — hotspot-tracking-modules

### 指令

建立关键词「热点追踪」的共用高层流程：模块1检索最近三天中英文网站与YouTube、TikTok、抖音等平台热点并留存；模块2选择一个topic、深入研究并下载所需图片视频等素材；模块3制作16:9长视频。三个模块解耦，以文件交接，支持一句话执行全流程、单模块或任意连续/非连续组合，允许用户在模块间review。此次只制定流程，不启动检索或媒体制作。

### 摘要

新增热点追踪共用skill及三个独立模块，明确交接、执行范围和review接续。

---

## 122 — 2026-11-28 10:52:47 — t11-full-content-review-revision

### 指令

用户指出S4 st2后半声音变男声须修；开场删父亲支架背景，只说自己的情况；重新review整片图片与视频同讲解的相关性，重点被黏住过程；重新review全部对白口语自然度和接话，并修复。保留旧版，声音统一调度media_generation_service。

### 摘要

血脂全片复审与修订：错声、个人开场、科学画面相关性与口语对白

---

## 124 — 2026-11-28 11:29:49 — hotspot-research-observability

### 指令

优化热点追踪模块1：落实已讨论的72小时时窗、中英文多平台覆盖、开放题材、热度与事实分开、同题归并、长视频潜力和原始发现池/候选表规则；确保足够的observability和metrics，帮助模块2以可追溯、可比较的证据选择最优topic。指标保留原始证据、采样时点、覆盖和未知，不编造增长率或跨平台伪精确总分。此次修改流程，不启动真实热点扫描。

### 摘要

补充模块1的检索可观测性、候选指标和模块2选题比较合同。

---

## 125 — 2026-11-28 11:33:37 — hotspot-date-module-folders

### 指令

热点追踪所属系列在UI左侧导航按系列根目录→日期YYYY-MM-DD→三个独立模块folder组织；research结果应落在执行日期下面模块1folder。同日多批次保留、跨日续跑不改批次归属；本规则仅针对热点相迎系列，保留已有媒体及预览路径。同步skill与目录规则，此次不实际启动research。

### 摘要

定义热点追踪按日期和模块归档及导航规则。

---

## 126 — 2026-11-28 12:41:07 — hotspot-research-20261128

### 指令

用户询问今天research是否完成并索要web URL。检查确认尚无当天结果；执行热点追踪模块1，检索最近72小时中英文网站与核心平台，按日期/01_research批次写原始发现、来源观测和选题指标、报告、覆盖及日志，验证文件网页可访问后交付直达URL。只做模块1，不启动选题深研或视频制作。

### 摘要

执行今日热点扫描并交付UI报告直达链接。

---

## 129 — 2026-11-28 12:50:44 — hotspot-single-daily-research

### 指令

同一日期内仅保留一份Research结果；二次及以后运行必须consolidate已有发现、来源和观测，更新候选与指标后overwrite当天规范文件，不生成按时间分隔的多个research结果。将今天已交付结果迁为日期下模块1的直接文件，更新web URL与记录；执行审计可保留但不作为另一份可见结果。此次仅合并规则和现有文件，不重新扫描。

### 摘要

热点Research改为每日单一结果，重复运行合并后覆盖，迁移今天交付及链接。

---

## 127 — 2026-11-28 12:46:16 — t11-s4-st6-spoken-fix

> severity: medium

### 指令

用户指出scence4 st6的台词不通顺；定位当前v10试听s4第6镜V20，修复l26/l27口语和接话，同步当前源及试听，不重出视频。

### 摘要

血脂S4 st6问答口语局部修复

---

## 128 — 2026-11-28 12:47:32 — t11-statin-mechanism-effects

### 指令

用户要求核实他汀是增加回收还是让肝脏少产生LDL，并在血脂片补充其他影响及如何面对。与正在进行的S4 st6口语修复一起更新稿件与试听；查权威医学来源，区分胆固醇合成、LDL受体清除与LDL产生，不作个体处方。

### 摘要

血脂他汀机制澄清、不良反应与应对补充

---

## 130 — 2026-11-28 12:52:36 — hotspot-module2-topic-research

### 指令

执行热点追踪模块2：依据模块1结果自主选择适合16:9长视频的topic，进一步深入research，下载图片、视频等详细素材并交接模块3；将模块1不足和改进建议document在本次changelog，供用户定期整理，本次不自动升级共用规则。先接续完成已授权的每日唯一research合并覆盖与路径迁移，不启动模块3媒体生成。

### 摘要

选题、深研、素材下载与模块1反馈归档，交付模块3准备包。

---

## 131 — 2026-11-28 13:34:25 — hotspot-two-hooks-evidence-assets

### 指令

模块2固定只选两个视频卖点。每点说明为什么抓住观众，提供同类视频真实表现或其他事实证据，区分相关性与因果/未知，不能凭空想象。总结两点并以此组织全部下载素材；每个素材必须在UI左侧子目录可见且可预览。同步流程与本期包，保留旧版和审查，不启动模块3。

### 摘要

模块二两卖点证据化、素材按点组织与逐项UI预览。

---

## 132 — 2026-11-28 13:56:45 — t11-opening-transition-visual-continuity

### 指令

用户指出血脂视频S1 st1中LDL到血管斑块的过渡过快、不自然；S2 st2配图与后续不一致。定位当前预览/故事板与实际素材，检查两处及相邻镜头，修正节奏与空间/画风连续性；保留其他会话工作及原产物，按当前授权和出片清单处理，不把用户视觉反馈当作新音频或Seedance授权。

### 摘要

修复t11开场转场节奏及S2 st2配图连续性。

---

## 133 — 2026-11-28 13:57:11 — t11-s2-st4-natural-explanation

### 指令

在本次t11视觉反馈修复中追加S2 st4解释不自然：连同相邻问答核对，修正角色当下会说的中英文对白并保留科学含义，按逐角色与独立审查规则处理；已授权其他修复继续，音频与视频遵当前用户听审和生成授权。

### 摘要

S2 st4解释改为自然接话，保留科学边界。

---

## 136 — 2026-11-28 14:12:24 — hotspot-cold-audience-review

> target_artifacts:
>   - edu_videos/redian_xiangying/2026-11-28/02_topic/t04_car_ai_boundaries/research/selling_points.md

### 指令

用户要求加入一位独立冷眼观众，审查当前模块2两个卖点是否吸引、陈述与表达是否需要twist；保存意见、采纳取舍及修订表达，并将此审查加入热点追踪模块2标准流程。

### 摘要

热点追踪模块2加入冷眼观众审查与卖点表达修订

---

## 134 — 2026-11-28 14:01:37 — t11-s2-s4-one-point-spoken

> severity: medium

### 指令

用户指出Scene4 st2至st4讲解不够自然，要求围绕想表达的一个点陈述；追加S2 st4解释不自然。定位当前v10.1 V16/V17/V18 l19-l23和V10 l09，局部重构解释重点与口语、同步画面语义与当前双语试听；保留其他修改和历史证据，不提交新视频。

### 摘要

血脂S2st4及S4st2-4：单一重点、自然讲解修复

---

## 135 — 2026-11-28 14:04:25 — t11-liver-before-statin

> severity: medium

### 指令

用户指出Scene6 st1直接跳到他汀不自然，要求先展示肝脏产生和回收LDL的原理机制，逐渐引出他汀，再解释他汀对肝脏作用。与正在进行的134单一重点/口语修复合并候选，但分别保留用户意图、现有其他修改和历史证据；当前未提交本轮声音或视频。

### 摘要

血脂S6先讲LDL来源与回收，再引入他汀

---

## 137 — 2026-11-28 14:36:10 — hotspot-reader-first-folders

### 指令

用户要求整理热点追踪模块1/2子文件，只突出少量精华Markdown，将JSON及审计/机器文件放入明显非读者区域如_hidden或.folder，建立良好结构并写入标准流程使次日沿用；迁移当前结果并保持素材逐项预览与可追溯交接。

### 摘要

热点追踪模块1/2改为读者优先目录与后台证据分区

---

## 143 — 2026-11-28 14:53:50 — hotspot-month-topic-dedup

### 指令

用户要求模块2选择主题前确保最近一个月本系列没有选择过类似主题，检查应跨日期、旧期与已选未制作主题，比较核心问题和卖点，写入标准流程并核对当前选题。

### 摘要

热点追踪模块2增加近一个月相似主题排重关卡

---

## 138 — 2026-11-28 14:37:31 — t11-s2-st2-image-consistency

> severity: medium

### 指令

用户指出S2st2图片与后续镜头不一致；定位V06，实际比对V08及后续LDL图形语言，按既有金色LDL/浅白ApoB等设定修复这张图并核验后同步故事板和当前试听图片引用，不改声音，不提交新视频。

### 摘要

血脂S2st2 V06图片与后续LDL外观一致性修复

---

## 139 — 2026-11-28 14:44:25 — t11-s6-spatial-seedance

### 指令

用户要求S6st6尽量用Seedance动画，不要PPT；即使diagram也采用Seedance动画特效的空间展示。定位当前L17产生端补充镜，改成连续三维肝细胞/血液/颗粒空间中用镜头和动作展示，图示元素嵌入空间；保留当前对白，准备首帧/提示词/时间轴及路线，不绕过当前音频听审和出片清单。

### 摘要

血脂S6st6从PPT改Seedance空间机制展示

---

## 140 — 2026-11-28 14:44:25 — t11-vldl-definition

> severity: medium

### 指令

用户补充VLDL未解释是什么；在第一次出现的S6正常肝脏段清楚介绍VLDL名称、肝脏来源、主要甘油三酯运输及与LDL的关系，口语围绕一个点，保留部分转化限定，随后才引他汀。同当前S2st2图片修复和S6空间动画方案协同，不丢既有修改。

### 摘要

血脂VLDL首现定义与LDL来源解释

---

## 141 — 2026-11-28 14:46:28 — t11-live-action-vfx-replace-slides

### 指令

用户追加后面的slides也尽量用两人的动画展示，随即纠正不是动画，而是真人视频+特效。以最新纠正为准：本期课件式镜头改为两位写实主角在场景里表演/观察/互动并配空间化特效，必要图示是空间内的对象/少量标注，不是纯动画或整页PPT；S6st6先落实样镜，后续slide类镜头逐镜改路线与设计。保留S2st2一致性修复、VLDL首现定义与此前所有讲稿修改，音频/出片闸门仍执行。

### 摘要

血脂课件镜头改两位写实主角真人视频加空间特效

---

## 142 — 2026-11-28 14:48:21 — t11-medical-disclaimer-platform-ai-label

### 指令

用户要求视频中不额外提示含AI内容，平台会自动打标签；务必清楚提醒本视频不是医疗建议、仅科普知识。覆盖当前本期片内字幕/片尾图/提示设计，保留制作来源审计，不抹历史；与真人视频+特效路线、VLDL定义等当前修订同步。

### 摘要

血脂片内保留科普非医疗建议提醒，AI由平台标签处理

---

## 145 — 2026-11-28 15:21:35 — t11-s4-st2-uptake-visual-vfx

> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/storyboard/keyframes/V16_content122_v1.png
> severity: high

### 指令

s4 st2吞进去的图片我不知道对不对，你检查下，还有别忘了seedance特效也是吸引人的一个重要的点，你可以构思下怎么做

### 摘要

核查V16摄取画面的科学表达、与前后镜连续性并设计真人质感Seedance空间特效

---

## 144 — 2026-11-28 14:59:39 — hotspot-t04-module3-production

### 指令

用户要求启动热点追踪模块3：基于现有汽车AI主题、两个卖点及素材做口语剧本、多scene/shot，优先高质量真实素材及Seedance而非PPT，生动特效和案例，以观众吸引力为重；对白多个独立冷眼观众审查改进，授权Seedance出片，之后精修剪辑及按需背景音乐，最终给成片URL。仍遵守当前整集音频听审、制作检查、剪辑与终混等实际关卡。

### 摘要

启动t04模块3剧本分镜、观众审查与动态视频制作

---

## 148 — 2026-11-28 16:21:47 — hotspot-three-independent-audience-reviews

### 指令

用户要求每次Codex/Kimi均有三个独立观众评审：台词通顺逻辑和去AI味、内容本身是否吸引、视觉与特效效果；三项写入标准流程。

### 摘要

建立共用三视角独立观众评审合同与前后期关卡，实际范围分别记录

---

## 149 — 2026-11-28 16:48:16 — data-history-series

### 指令

新建数据变化与历史建模教学系列；研究CDC、SCD1、SCD2、Bitemporal SCD2及相关概念，形成有来源的概念集合与分季分集大纲，明确集数和每集主题，并在管理UI左侧导航显示系列与各集。

### 摘要

研究数据变化与双时态建模，规划教学系列并接入左导航

---

## 150 — 2026-11-28 16:50:33 — data-history-course-benchmark

### 指令

数据历史建模系列定纲前，对照其他课程及YouTube相关视频的概念分组、前后置与讲解粒度，比较后给出适合本系列的最优组合，并保留研究证据与取舍。

### 摘要

增加课程与YouTube概念分组对标，综合后确定教学结构

---

## 151 — 2026-11-28 17:12:01 — standalone-scd-topics

### 指令

将data_history系列改为无前后依赖、可自由穿插的独立主题；当前范围仅讲清SCD1与SCD2，不标第几集，移除当前40集分季和前置导航安排，UI左侧按主题展示。

### 摘要

数据历史系列收敛为无编号无依赖的SCD1、SCD2独立主题

---

## 152 — 2026-11-28 17:25:29 — finance-scd-combined

### 指令

data_history当前将SCD1和SCD2合并为一个独立教学视频主题，使用金融数据例子，继续无课次编号、无前后观看依赖，更新说明与UI左侧主题入口。

### 摘要

用金融客户及交易数据将SCD1、SCD2合讲为一个主题

---

## 146 — 2026-11-28 15:43:31 — t11-v103-release-720p

> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/production_status.json
> severity: high

### 指令

好了开始出片吧 720p

### 摘要

用户确认当前配图试听后授权v10.3按720p出片；完成当前制作闸门、逐镜生成、审查和整集预览

---

## 153 — 2026-11-28 17:36:55 — t11-concise-quality-cut

> target_stage: 4
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery

### 指令

帮我继续检查，而且生成精简视频；不用在意时间，只要效果好就行

### 摘要

继续核查v10.3成片；以观看效果为先，删重复并重组转场，输出720p精简剪辑，不硬卡分钟数。

---

## 147 — 2026-11-28 16:17:16 — hotspot-t04-event-relevance-repair

### 指令

用户指出本期内容没有本次热点，要求定位模块责任并整体修复热点追踪流程与受影响产物。

### 摘要

追溯热点事件在研究、选题卖点及制作中的丢失，修复事件绑定和跨模块验收

---

## 155 — 2026-11-28 18:38:31 — t11-zh-pronunciation-plaque-review

> target_stage: 4
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery

### 指令

脂蛋白，还有vldl有读音错误，要修正，你看下哪些读音错误，给我一个可能视频要重出的list，我们先只看中文版就行，还有一个问题是，板块的图片被用到了两次，可能是剪辑的问题

### 摘要

仅核中文版脂蛋白/VLDL等读音候选与斑块画面重复，先交付可能重出镜头清单，不新增收费生成。

---

## 156 — 2026-11-28 18:41:27 — t11-zh-s5st10-text-overlap

> target_stage: 4
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery

### 指令

s5 st10 视频出现显示文字的框框位置重叠了有点错乱，你看看

### 摘要

检查当前中文版精简 v3 s5 st10（L24）提示框、字幕与原生文字重叠，补入本轮修复清单。

---

## 157 — 2026-11-28 18:42:58 — t11-zh-s7st1-framing

> target_stage: 4
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery

### 指令

s7 st1为什么是大头特写，显得很突兀

### 摘要

核查当前中文版精简 v3 s7 st1（V35）裁切近景及前后景别连续性，加入本轮修复清单。

---

## 159 — 2026-11-28 19:35:06 — hotspot-module2-collaborative-planning

> target_artifacts:
>   - .agents/skills/hotspot-tracking/modules/02-topic.md
>   - tools/hotspot_review_gate.py
>   - edu_videos/redian_xiangying/2026-11-28/02_topic/t04_car_ai_boundaries/03_handoff.md

### 指令

短期将热点追踪模块2改为共同策划：分别给多条内容逻辑/叙事路线/两个key points，以及特效位置和拍摄手法选项，允许来回讨论与混搭；只有用户确认finalized详细方案后才进入模块3。本期退回模块2，旧试听不作继续出片批准。

### 摘要

模块2新增内容与拍摄双维选项、用户共同定案及模块3交接阻断，保留已有素材和历史审查

---

## 158 — 2026-11-28 19:31:33 — t11-zh-edit-only-v4

> target_stage: 4
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery

### 指令

先不用重出，把剪辑的问题修复重新给我link

### 摘要

仅用现有中文版素材修复斑块重复、L24文字遮罩和V35突兀特写，保留声音，制作精简v4整集预览；禁止新生成。

---

## 154 — 2026-11-28 18:06:38 — quant-scd-storyboard-preview

### 指令

SCD1与SCD2合讲改用quant trading例子，完成本集故事板与视频，并交付管理站整集preview；继续无课次编号、无观看前置。

### 摘要

量化交易案例：制作SCD合讲故事板、声音和视频预览

---

## 161 — 2026-11-28 20:21:42 — t11-zh-v10-speed-v18-pronunciation

> target_stage: 4
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery

### 指令

s2 st4 语速太快，能改吗，不能改就重新出；s4 st3 斑块发音错了，可能要重新出

### 摘要

当前中文版V10优先试声画同步减速，不可用再按授权重出；V18斑块读音反馈记录为待修，先核对现有音频与远程服务能力。

---

## 162 — 2026-11-28 20:24:31 — t11-l16-vldl-ldl-pronunciation

> target_stage: 4
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/reviews/zh155/修复候选清单.md

### 指令

s5 st2 vldl 和 ldl发音都错了，可能要重出

### 摘要

补充当前中文版L16中VLDL和LDL读音均被用户指出错误，合并到待修清单；保持本轮不直接重生成。

---

## 163 — 2026-11-28 20:28:06 — t11-final-notice-text-only

> target_stage: 4
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery

### 指令

最后显示被视频进宫科普，直接ppt大字就行，不用再给画面了，我指的是s7 st3

### 摘要

按上下文将当前中文s7 st3 V38改为纯色全屏大字科普/非医疗建议提示卡，保留静音与时长，不加AI标签。

---

## 160 — 2026-11-28 19:55:20 — hotspot-association-cognitive-proposals

> target_artifacts:
>   - .agents/skills/hotspot-tracking/modules/02-topic.md
>   - edu_videos/redian_xiangying/2026-11-28/02_topic/t04_car_ai_boundaries/03_handoff.md

### 指令

将热点解释作为所有方案的默认基线；模块2在此基础上提供与观众感兴趣对象的有证据关联，并从关联提炼有边界、可迁移的认知收获。写入Codex/Kimi共用流程，按此策略重整当前模块2 proposal；保留多方案讨论与最终详细方案确认后才进模块3。

### 摘要

模块2方案改为热点底稿＋不同关联路径＋两个递进发现＋认知收获，重做当前proposal

---

## 166 — 2026-11-28 20:51:41 — hotspot-plain-concrete-hooks

> target_artifacts:
>   - edu_videos/redian_xiangying/README.md
>   - edu_videos/redian_xiangying/2026-11-28/02_topic/t04_car_ai_boundaries/03_handoff.md

### 指令

用户否定现有所有看点，要求看点本身简单、白话，不搞高深理论；不得靠把理论标题改口语就复用已拒绝的内容。将该要求写入热点策略，撤下当前候选，回到具体发现研究，未有新详细方案不进模块3。

### 摘要

看点必须是一句普通人能懂的具体发现；抽象框架退到研究层，当前三案撤回

---

## 167 — 2026-11-28 21:00:36 — hotspot-concrete-new-options

> target_artifacts:
>   - edu_videos/redian_xiangying/2026-11-28/02_topic/t04_car_ai_boundaries/03_handoff.md

### 指令

按用户要求重新整理模块2新的选择；每个点简单白话、有具体有趣的发现，不复用已经否定的P1/P2/P3。研究依据后给多条可选内容路线，并经独立冷眼观众检查，当前不进入模块3。

### 摘要

重新研究本次广州车展热点的具体看点，提供便于比较的内容选择与独立拍法

---

## 165 — 2026-11-28 20:49:51 — data-engineering-scd-framing

### 指令

系列定位为Data Engineering，不使用Quant Data。开场直接介绍SCD1与SCD2，量化交易数据仅作演示案例；同步标题、系列与UI导航、画面角标、中英讲稿和当前预览，保持不编号、无前置依赖。

### 摘要

将SCD教学恢复为数据工程主题，交易数据仅作案例

---

## 164 — 2026-11-28 20:46:25 — t11-zh-pronunciation-repair

> target_stage: 4
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery

### 指令

请帮我修复

### 摘要

接续用户已指出的中文版V06脂蛋白、V18斑块、L16脂蛋白/VLDL/LDL读音，优先经媒体服务参考原角色声音局部修复，保留v6剪辑、减速与片尾，完成新版预览。

---

## 170 — 2026-11-28 21:38:59 — t11-zh-v8-user-accepted

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery

### 指令

好的不错，这版已经可以了

### 摘要

将当前中文版v8绑定实际成片SHA记录为用户确认可用；保留机器与实际听审证据的区别，不重新渲染或发布。

---

## 169 — 2026-11-28 21:31:00 — hotspot-event-led-options

> target_artifacts:
>   - edu_videos/redian_xiangying/2026-11-28/02_topic/t04_car_ai_boundaries/03_handoff.md

### 指令

用户再次否定停车/车外声纹等琐碎功能主线，要求先讲event本身后重新给选择。撤下N1/N4，以同一本次发布为叙事主线给有分量且白话的内容方向；事件贯穿不是共用短开场之后转成产品功能。更新当前proposal及规则、保留历史，独立观众审查。

### 摘要

事件本身成为叙事主线；重新给家用车竞争与车企合作等有据选项

---

## 171 — 2026-11-28 21:44:33 — t11-day-review-process-proposals

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/reviews/process_review_2026-11-28.md

### 指令

帮我把今天我们的对话以及改动总计一下，告诉我有没有什么值得改进流程，放进流程里的东西

### 摘要

汇总本会话2026-11-28血脂制作/剪辑/声音修复/预览排障与用户确认，区分既有规则落实问题和可新增机制，先写本期复盘及流程提案，不改全局流程。

---

## 168 — 2026-11-28 21:29:33 — scd-technical-first-simple-example

### 指令

放弃金融与行业分类案例；先解释SCD1/SCD2的技术机制，再由代理选择最易懂的例子演示。保留Data Engineering系列、合讲一支、无编号及无前置要求，更新当前故事板和预览。

### 摘要

SCD先讲技术，改用简单客户地址变更案例

---

## 173 — 2026-11-28 21:52:23 — native-audio-pilot-patch-release

> target_stage: 6
> target_artifacts:
>   - edu_videos/README.md
>   - tools/edu_native_video.py
>   - edu_videos/tansuo/t11_inside_an_artery/final

### 指令

好，就落实前三个好了。还有一点，你的final folder里太乱了，最终的定版应该有自己的folder。或者其他的不应该在final里。

### 摘要

落实术语表与代表原生试片、实际音轨检查及修补整镜相邻镜头复查；整理t11确认版交付目录，历史导出移出final并更新当前引用，保持媒体哈希不变。

---

## 174 — 2026-11-28 21:52:55 — t11-background-music-audition

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/audio/music174

### 指令

还有一个小问题，你觉得我们要不要配上背景音乐呢，现在media_generation_service 应该可以产生背景音乐了，要不要试一试？

### 摘要

通过媒体服务默认音乐能力生成稀疏无歌词探索氛围音乐，制作独立带音乐试听版，保留中文v8确认版不变。

---

## 177 — 2026-11-28 22:14:59 — douyin-collection-metadata

### 指令

筹备抖音合集 metadata 与封面：用于放置探索系列（tansuo）芯片、血脂等科普视频；合集级标题、简介、标签、分季结构与封面图。

### 摘要

创建探索系列抖音合集 metadata 并生成封面

---

## 172 — 2026-11-28 21:47:26 — hotspot-ev1-detailed-plan

> target_artifacts:
>   - edu_videos/redian_xiangying/2026-11-28/02_topic/t04_car_ai_boundaries/03_handoff.md

### 指令

用户选择169第一条EV1：华为发布星驰，家用车竞争变化。继续模块2，补关键证据，重新核近一个月主题排重，按两点整理可预览素材、详细段落与拍法，原独立观众与事实评审复核；方向授权不冒充未写详细方案的批准，不进入模块3。

### 摘要

选定EV1，完成事件为主的模块2详细方案与素材包供审阅

---

## 179 — 2026-11-28 22:22:57 — douyin-collection-generic

### 指令

抖音合集标题与简介不要限定芯片、血脂等具体题材，那只是前两集；之后题材不限，标题用科普探索类通用名称，封面同步改为通用科普探索视觉。

### 摘要

合集定位改为通用科普探索并更新封面

---

## 175 — 2026-11-28 22:10:06 — scd-visual-polish

### 指令

精修当前SCD1与SCD2教学片，维持先技术后简单客户城市例子、独立主题无课次编号；检查讲稿并优化视觉演示和节奏。

### 摘要

精修SCD可视化与讲解同步，更新故事板预览并复核

---

## 176 — 2026-11-28 22:12:02 — scd-event-bitemporal

### 指令

在同一个独立教学主题中加入append-only event table与bitemporal，选择能连起SCD1、SCD2、事件表和双时态的简单例子，一次讲清边界和配合关系。

### 摘要

扩展当前SCD精修：员工调岗生效与系统获知不同日，贯穿四个概念

---

## 181 — 2026-11-28 23:09:28 — douyin-collection-cover-general

### 指令

合集封面再通用化：不要探索表、星空、几何结构等具体视觉符号，用更抽象、极简的通用科普探索设计。

### 摘要

重出更通用的合集封面 v3

---

## 178 — 2026-11-28 22:21:33 — t11-opening-ldl-pronunciation-music

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/reviews/opening177

### 指令

开头观众不知道LDL；检查结果显示中文，建立LDL和低密度脂蛋白联系后再用缩写；仔细检查不标准发音、能修则修；交付修正后配背景音乐视频，音乐音量自行判断。

### 摘要

局部重做开头中文全称与LDL对应，区分报告LDL-C与LDL颗粒；全片实际音轨远程复查、局部发音修复，保留v8确认版，另出720p配乐修正版。

---

## 180 — 2026-11-28 22:26:37 — hotspot-ev1-module3-v6

> target_artifacts:
>   - edu_videos/redian_xiangying/2026-11-28/03_production/t04_car_ai_boundaries/README.md

### 指令

用户在详细方案v6交付后回复好的继续做下去吧，确认当前v6并继续模块3。锁定该版，按事件主线和两个点展开口语中英剧本、scene/shot、视觉设计与三项独立审查；经媒体生成服务出整集音频预览，保留原有用户音频听审关卡，未听审前不提交付费视频。

### 摘要

确认EV1 v6，推进新剧本/分镜与独立三审，交完整音频听审

---

## 183 — 2026-11-28 23:18:37 — t11-s1st1-native-regeneration

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/reviews/native_regen

### 指令

怎么动画质量这么差，而且声音也不对，你用的是同一个reference吗?请重新生成。

### 摘要

核实r178参考与后期问题；保留相同人物/场景及每人原始声样，重新生成S1st1，原速保留Seedance原生对白，不再分段变速套补录；仅中文标签字幕配乐后期合成，保留旧版。

---

## 182 — 2026-11-28 23:11:44 — event-first-wide-table-sentence-captions

### 指令

调整为append-only事件表→SCD1→SCD2→bitemporal，逐层讲清特点、解决问题、pros/cons；用更详细多列表展示源如何进入及下游用途；字幕一句话一条显示，不展示大段文字。

### 摘要

事件表为教学入口，多列源数据与下游投影，单句字幕

---

## 185 — 2026-11-29 00:36:10 — t11-native-zhi-second-retry-rejected

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/reviews/native183r2

### 指令

新版仍有错音，是低密度“脂”蛋白；“脂”读zhī第一声。

### 摘要

记录用户退回第二条原生试片；两次重出仍未通过，停止自动付费重试，保留原声原速限制，准备拆为单说话者短镜头的具体替代方案待用户决定。

---

## 186 — 2026-11-29 00:56:59 — t11-native-zhi-authorized-split-regeneration

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/reviews/native185/split_shot_proposal.json

### 指令

按规范一声zhī，忽略本镜重出次数上限，直接重新生成开场。

### 摘要

用户明确解除本期开场的默认重出次数上限并要求直接重出；按已备双短镜方案、同一角色资产与各自原始声样，原速原声重新生成，核查读音后交付试片。

---

## 187 — 2026-11-29 09:18:01 — improve-chip-from-artery

### 指令

复盘血脂 t11_inside_an_artery 的制作方法与经验，据此改进芯片 t01_inside_a_chip。

### 摘要

承接血脂制作经验，改进芯片探索剧

---

## 184 — 2026-11-28 23:22:21 — hotspot-ev1-polished-film

> target_artifacts:
>   - edu_videos/redian_xiangying/2026-11-28/03_production/t04_car_ai_boundaries/README.md

### 指令

用户要求字幕逐句跟口播，增加当次热点原视频和更多Seedance特效；三个不同独立冷眼观众视角审查、改进，配背景音乐并精修完成后再交付，不再中途交静帧预览。

### 摘要

按本轮直接交精修候选的要求，落实逐句字幕、更多原视频与Seedance、独立三审和配乐终混

---

## 188 — 2026-11-29 09:37:31 — t11-approved-native-opening-new-concise-cut

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/production_timeline.revision178.json

### 指令

新的开场读音已确认正确；接回中文版，并重新精简一版。

### 摘要

记录用户对native186r2开场读音的确认；基于现有中文素材重剪更精简候选，保留核心知识链、原生开场声音、配乐和医疗声明，原确认版单独保留。

---

## 192 — 2026-11-29 10:20:29 — t11-restore-full-body-opening-only

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/production_timeline.revision178.json

### 指令

不要整集精简；只改最开始1、2个shot，其余全部恢复。

### 摘要

纠正整集删减范围错误，恢复r178后续全部镜头/对白/时长，仅以确认读音的新原生开场替换原V01；保留背景音乐及原确认版，新候选单独保存。

---

## 190 — 2026-11-29 10:00:40 — three-review-portrait

### 指令

将三审机制固定为三个独立观众：概念表达清晰连贯简练且上下文充分；旁白对白口语自然去AI味；视觉特效与原视频吸引力，避免PPT白板。立即用于当前热点成片，修复问题；中文版9:16，英文保持16:9。

### 摘要

固化三审定义，独立复审修订当前星驰热点片，并重排中英不同画幅。

---

## 191 — 2026-11-29 10:09:35 — append-only-multi-time-case

### 指令

Data Engineering t01_scd_quant：先递进介绍append-only定义、不可变历史、审计与百分之百可重现用途，再依次讲SCD1、SCD2和双时态；使用同一公司多员工、多行、多业务日期与系统时间字段的案例贯穿全片。

### 摘要

重构事件表到双时态的递进讲解和三员工五事件三工时贯穿案例

---

## 193 — 2026-11-29 10:30:04 — chinese-review-before-english

### 指令

data_history t01_scd_quant 先只制作和迭代中文版；中文版经持续review定版后，再生成英文版。当前不继续英文配音或英文版验收。

### 摘要

改为中文版先审先定版，英文版延后生成

---

## 195 — 2026-11-29 11:00:24 — douyin-hotspot-collection

### 指令

发布新视频到抖音，建立名为「热点追踪」的新抖音合集，准备合集标题、简介与配图。

### 摘要

创建热点追踪抖音合集交付文案和3:4封面；核对新视频发布状态，平台最终发布由用户亲手确认

---

## 194 — 2026-11-29 10:57:25 — t11-clean-labels-douyin

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/production_timeline.opening192.json

### 指令

确认opening192版本；去掉视频左上角小字，然后开始publish抖音。

### 摘要

保持整集内容、时长、原声与配乐，只移除左上角后期说明标签；独立定版目录归档，经发布服务准备并执行抖音上传填表。

---

## 196 — 2026-11-29 11:07:03 — portrait-reference-layout

### 指令

去掉左下角AI示意小字；引用视频尽量放大，中文版9:16应按实际屏幕更好布局。英文保持16:9，口播和已审内容不改。

### 摘要

修订本期引用视频的竖屏构图与角标，做视觉局部复核并更新候选预览。

---

## 198 — 2026-11-29 11:41:33 — t11-douyin-native-fill

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/publishing/douyin194/release_manifest.json

### 指令

改用本机抖音App，把所有信息填好，只等最后一步由用户手动点击发布。

### 摘要

检查抖音桌面App投稿入口；如支持，用已确认zh-v9定版和既有发布文案填好投稿，保留人工最终发布，不重复提交旧浏览器任务。

---

## 199 — 2026-11-29 12:06:23 — t11-manual-publish-kit

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/final/zh_v9_20261129/release.json

### 指令

生成包含全部发布信息的publish页面，用户手动操作，提供两个不同比例cover picture。

### 摘要

为中文定版建立可复制、下载的手动发布资料页面，含视频、标题、简介、话题、AI声明、参考来源及4:3/3:4双封面，停止平台自动填表。

---

## 189 — 2026-11-29 09:58:19 — chip-zh-native-pilot

### 指令

中文版先行：用户确认已听完当前中文整集，授权 v6_24 中文两段 720p 原生试片（5秒+9秒），英文暂缓；选择局部验证后 ready。

### 摘要

芯片v6_24中文原生试片授权与局部验证

---

## 202 — 2026-11-29 12:23:59 — t11-larger-zh-subtitles

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/final/zh_v9_20261129/release.json

### 指令

中文版的字幕太小了，要加大。

### 摘要

优先修订中文定版对白字幕字号与换行，保留31段完整剪辑和已确认音轨，检查遮挡后独立导出，英文续作保留待接续。

---

## 201 — 2026-11-29 12:23:14 — xingchi-douyin-publish-kit

### 指令

为当前星驰热点中文竖版成片准备抖音publish page，并制作两个尺寸的封面图片，沿用手动发布资料页的4:3横封面与3:4竖封面。

### 摘要

制作双尺寸封面、抖音文案及可下载手动发布资料页。

---

## 203 — 2026-11-29 12:42:23 — t11-subtitles-52px

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/production_timeline.subtitle202r2.json

### 指令

中文字幕再放大一点。

### 摘要

在46px版本上加大到52px，重新检查两行排版、术语断行及遮挡；声音、31段剪辑和时长不变，更新预览与手动发布资料。

---

## 197 — 2026-11-29 11:30:28 — upfront-event-system-time-pronunciation

### 指令

data_history t01_scd_quant 中文版：开场立即给出多行统一案例表，明确增加数据事件时间和系统入库时间两列并贯穿全片；修正中文配音里英文单词发音不准的问题，屏幕术语可保留英文。

### 摘要

前置5行双时间事件表并改用中文术语念法

---

## 206 — 2026-11-29 12:49:11 — t11-caption-lift-no-top-text

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/production_timeline.subtitle203.json

### 指令

字幕贴底部不好，向上移动一点；把视频顶部的小字去掉。

### 摘要

保持52px字幕，将底边距从38px上移为72px并检查提示框遮挡；删除开场顶部剩余的两条说明，保留对白中完整LDL定义，音轨与剪辑不变，更新预览和发布资料。

---

## 204 — 2026-11-29 12:44:40 — chip-full-episode-preview

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip/previews/episode_animatic_zh/preview.json

### 指令

用户要芯片整集预览，不是单个shot；中文版先。

### 摘要

按当前v6的7场29镜和完整中文音频合成整集故事板粗剪，接入已有动态镜头；不新增付费生成，不冒充实片或锁片。

---

## 205 — 2026-11-29 12:48:53 — portrait-subtitle-readable

> target_stage: 3
> severity: medium

### 指令

字幕太小，太靠下了

### 摘要

修订热点追踪t04中文竖版字幕：放大上移、检查同类字幕与遮挡，保留逐句时序并更新手动发布资料页

---

## 207 — 2026-11-29 13:14:15 — portrait-subtitle-double

> target_stage: 3
> severity: medium

### 指令

字幕再放大一倍，还要再往上

### 摘要

在字幕205基础上按用户要求将中文字幕翻倍到144px并再上移，重新分句排版、独立视觉局部复核、更新候选及发布页

---

## 200 — 2026-11-29 12:22:41 — t11-english-zh-v9-parity

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/final/zh_v9_20261129/release.json

### 指令

开始英文版，把之前中文版全部改进融入进去。

### 摘要

以用户定版中文zh-v9的31段完整结构为基准，核对旧英文素材，更新开场全称与缩写解释、口语与读音、画面一致性/剪辑修复、无左上小字、纯文字科普尾卡和配乐；先完成英文整集听审材料及复用/补拍清单。

---

## 209 — 2026-11-29 14:19:55 — resume-subtitle-double

> target_stage: 3
> severity: medium

### 指令

是的，继续（确认延长本项时限，继续144px/上移字幕独立审查与导出）

### 摘要

续做字幕207：用户确认延长本项时限，完成独立视觉局部审查、144px/底距480px候选导出、机检并更新发布页

---

## 210 — 2026-11-29 14:30:15 — en-s2st2-slower-english-only

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/previews/en200/audio_preview.en.json

### 指令

英文试听S2 st2语速过快，字幕中不要有中文字。

### 摘要

定位V06两句，局部放慢英文试听并按实际音频重排后续时间；角色名与镜头字幕英文化，记录最终V06须自然慢速原生表演，其他对白不改。

---

## 211 — 2026-11-29 14:32:09 — t11-english-three-reviews

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/reviews/en200/production_plan.json

### 指令

请用三审机制审查一遍视频，发现的问题自行改正。

### 摘要

分别独立执行英文概念、口语和视觉审查，绑定当前英文试听与既有原生视频证据；修正实质问题并记录补拍后的待复核范围，不将旧素材审查冒充新版成片通过。

---

## 213 — 2026-11-29 15:02:29 — t11-english-native-production

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/reviews/en210/verification.json

### 指令

好的，开始出片吧。

### 摘要

确认en210整集试听及英文出片授权，按三审修复资料包制作720p原生英语镜头；先做两位角色开场代表试片，依现有原生声音闸门检验后续拍和合成。

---

## 214 — 2026-11-29 15:30:04 — hotspot-20261129-modules12

### 指令

继续热点追踪，执行2026-11-29的模块1最近三天中英文热点扫描和模块2选题深研、共同策划与素材包；不进入模块3。

### 摘要

2026-11-29热点追踪模块1和2

---

## 212 — 2026-11-29 14:32:29 — subtitle-sixtyfive-percent

> target_stage: 3
> severity: medium

### 指令

字幕小一点，是现在的65%就好

### 摘要

将当前中文字幕144px缩至约65%即94px，保持480px底距和原分段时序；局部视觉复核并更新候选与发布页

---

## 216 — 2026-11-29 16:28:28 — subtitle-single-line-first

> target_stage: 3
> severity: medium

### 指令

字幕能一行就不要两行，再缩小个10%也可以

### 摘要

中文字幕改为单行优先：94→85px，能容纳则去换行，超宽才语义两行；底距/字幕起止/声音/镜头保持，局部独立复核及发布页更新

---

## 217 — 2026-11-29 16:59:58 — publish-page-current-subtitles

> target_stage: 3
> severity: low

### 指令

好的，给我准备publish 页面吧

### 摘要

按用户选择准备当前subtitle216中文版本的抖音手动发布页，核验最新视频、双封面、文案复制和下载；不上传发布

---

## 208 — 2026-11-29 13:24:37 — chip-t11-lessons-three-review

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip/reviews/three_review207/

### 指令

把血脂剧积累的经验和修复问题应用到芯片，用概念/口语/视觉三审全部修复后交preview；用户指出配音用错。

### 摘要

撤回错误preview TTS整集候选，按血脂复盘建立芯片修订清单，三位独立审稿人审修，原生声源和实际整集复核后交付。

---

## 218 — 2026-11-29 17:00:05 — hotspot-20261129-independent-language-lists

### 指令

模块1中文世界与英文世界热点分别提供独立候选清单，不按语言硬拆同一列表；英文侧补充检索，真实跨语言题才重合，保持模块2当前选题。

### 摘要

模块1中英文独立热点清单

---

## 219 — 2026-11-29 17:06:26 — english-current-edition

> target_stage: 3
> severity: medium

### 指令

好了，现在帮我制作英文版吧

### 摘要

制作当前热点英文16:9版：复用已审英文讲稿/原配音与实际素材，完成英文字幕单行优先与版式精修、独立视觉局部复核，交付英文整集预览

---

## 215 — 2026-11-29 16:17:00 — t11-full-english-before-review

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/reviews/native213r3/handoff.json

### 指令

我需要你给我剪辑好完整视频我再看。

### 摘要

按用户明确调整本期交付顺序：保留未听审状态，将原生试片实际回听延后到完整成片统一审看；直接完成剩余镜头生成、完整剪辑配乐与英文字幕，继续机检和独立三审，不伪造回听通过。

---

## 221 — 2026-11-29 17:31:32 — english-voice-pace-pronunciation

> target_stage: 3
> severity: medium

### 指令

语速太快了，还有有些英文发音不标准。

### 摘要

修复英文版语速及发音：先审计逐句声音来源/语速/念法，以更慢的英文配音候选修正品牌人名数字并交音频预览，后续待试听确认再同步英文画面字幕

---

## 222 — 2026-11-29 17:37:26 — t11-english-finecut-pacing

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t11_inside_an_artery/production_timeline.english215.json
> severity: high

### 指令

帮我三审机制检查下，然后正式剪辑一版出来，现在这个预览好像有些语速的问题，你看下

### 摘要

对English215完整候选做本次概念、口语节奏、视觉三审，逐句检查实际语速突变及空白，保留31段48句原生对白完成新的正式精剪候选，绑定当前成片证据后交付整集URL，人工锁片仍待确认。

---

## 225 — 2026-11-29 18:45:20 — t11-en-pronunciation-audit

### 指令

检查当前英文精剪版是否有读音不准确的问题，逐段覆盖并区分可确认错误与ASR疑点。

### 摘要

核查English222 fine_v2原声术语读音与实际编码音轨，不预设全部通过。

---

## 226 — 2026-11-29 19:53:52 — t11-english-publish-kit

### 指令

用户确认局部读音修订版，准备英文publish page及cover，用于手动发布TikTok和YouTube。

### 摘要

制作英文明细发布页、双平台封面和完整成片交付包，不执行平台上传或发布。

---

## 223 — 2026-11-29 17:43:48 — black-friday-module2

### 指令

用户指定2026-11-29英文候选T19做热点追踪模块2：Black Friday折扣、通胀与AI购物，围绕零售商为何打折及成本压力下购物者如何变化深研；保持共同策划，不进入模块3。

### 摘要

为T19建立独立模块2研究包，完成排重、深研、素材与共同策划。

---

## 224 — 2026-11-29 18:37:01 — hotspot-shorts-vertical

### 指令

热点相迎系列当前及后续选题尽量压缩为Shorts形态，统一9:16竖屏；当前黑五候选先按约60—90秒、单主线两个递进点策划。历史已完成成片不 retroactively 改写。

### 摘要

将热点系列与当前黑五模块2改为9:16短时长策划，并同步相关指南。

---

## 227 — 2026-11-29 20:19:23 — t11-english-science-playlist

### 指令

在英文TikTok和YouTube发布资料中加上科普探索类playlist。

### 摘要

补充Science Explorations合集名称、英文简介及平台手动选择/新建说明。

---

## 229 — 2026-11-29 21:21:48 — t11-xhs-bilibili-publish-pages

### 指令

准备小红书与bilibili的发布页并提供URL，沿用已完成的手动发布资料流程。

### 摘要

补齐小红书/B站平台文案、科普探索合集、封面用途和可直达的平台发布页面。

---

## 228 — 2026-11-29 21:12:32 — black-friday-r2-variants

> target_stage: 2
> target_artifacts:
>   - edu_videos/redian_xiangying/2026-11-29/02_topic/t06_black_friday_deals/03_handoff.md

### 指令

用户围绕黑五模块2路线R2再要三个选择；保持9:16约60—90秒共同策划，给差异化子路线，不进入模块3。

### 摘要

基于现有NRF、Adobe/Reuters与AI购物证据，将R2拆为等待黑五、清单变化和AI比价入口三个候选，并完成受影响复核。

---

## 231 — 2026-11-29 23:19:45 — chinese-word-origins-series

### 指令

新建中文词汇演化系列：每期讲清一个词或成语的字词来源、历史语境、语义演变与现代用法；以席地而坐为首集。不是所有词都有现成故事，史实、辞书释义、学界解释与创作推演必须分层，不把古代中国没有板凳等绝对说法当作事实。

### 摘要

建立中文词源系列及首集席地而坐创作底稿

---

## 230 — 2026-11-29 23:11:28 — black-friday-r2c-ai-variants

> target_stage: 2
> target_artifacts:
>   - edu_videos/redian_xiangying/2026-11-29/02_topic/t06_black_friday_deals/03_handoff.md

### 指令

用户认可R2C可继续看看，以其为baseline再要三个选择；保持9:16约60—90秒共同策划，不进入模块3。

### 摘要

围绕AI购物入口，将R2C扩展为消费者任务边界、68%转化差归因、商家渠道规模三个候选，保留基线并完成受影响审查。

---

## 232 — 2026-11-30 08:33:27 — hotspot-research-20261130

> target_artifacts:
>   - edu_videos/redian_xiangying/2026-11-30/01_research

### 指令

执行2026-11-30热点追踪模块一：检索最近72小时中英文热点，保存候选、来源、热度快照、指标和覆盖记录，并通过飞书发送结果；不进入模块二或制作。

### 摘要

2026-11-30模块一热点扫描并飞书交付

---

## 233 — 2026-11-30 09:45:31 — shenzhou23-module2-20261130

> target_artifacts:
>   - edu_videos/redian_xiangying/2026-11-30/02_topic

### 指令

用户选择2026-11-30模块一T01神舟二十三号返回，执行模块二：近月排重、深研、素材包、内容路线与拍摄备选、独立冷眼与事实审查；停在用户详细方案定案边界，不进入模块三。

### 摘要

神舟二十三号返回模块二研究与共同策划包

---

## 234 — 2026-11-30 11:14:19 — shenzhou23-r2-detailed-plan-20261130

> target_artifacts:
>   - edu_videos/redian_xiangying/2026-11-30/02_topic/t07_shenzhou23_return

### 指令

用户选择t07的R2内容方向：人回来了，材料实验还在继续。按V2真实素材+V3实验时间轴展开约75秒详细方案，更新排重与受影响审查，停在用户详细方案确认边界，不进入模块三。

### 摘要

神舟二十三号R2详细方案与确认前复核

---

## 235 — 2026-11-30 11:31:00 — shenzhou23-r2-production-feishu-20261130

> target_artifacts:
>   - edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return

### 指令

用户确认R2详细方案并要求制作视频后飞书发送。执行模块三：中英双语9:16、真实素材与本地网页图形、音频预览、三审、候选成片和飞书交付；不使用付费视频模型。

### 摘要

神舟二十三号R2双语视频制作与飞书交付

---

## 236 — 2026-11-30 19:55:23 — shenzhou23-r2-feishu-resend-20261130

### 指令

用户要求再次通过飞书发送已完成的R2双语候选成片ZIP。

### 摘要

再次发送神舟二十三号R2双语候选成片

---

## 237 — 2026-11-30 20:07:28 — shenzhou-vfx-celebration

### 指令

《神舟二十三号返回》中段减少枯燥PPT，改用Seedance特效呈现实验；结尾聚焦庆祝试验成功，不再反复强调人回来不代表实验结束；按概念、口语、视觉三审机制审查并改进。

### 摘要

神舟二十三号返回：中段Seedance实验特效与成功庆祝结尾，并执行三审

---

## 238 — 2026-11-30 20:11:42 — stomach-season

### 指令

参照《探索》第二季血脂t11，新做以胃为主题的剧；沿用双人探索、写实画面与中英双语形式。

### 摘要

发起《探索》胃主题新一季，参照血脂t11制作

---

## 239 — 2026-11-30 21:44:59 — shenzhou-audio-approved-production

### 指令

新版中英文整期音频预览交付后，用户指示继续出片。提交四段Seedance科学模拟，重剪双语成片并执行实际动态三审。

### 摘要

神舟二十三号返回：用户确认继续，开始Seedance出片与双语重剪

---

## 240 — 2026-11-30 23:22:08 — t21-storyboard-av-preview

> target_artifacts:
>   - edu_videos/tansuo/t21_h_pylori/previews/storyboard-av-v1

### 指令

我要的是有图片有音频的preview视频

### 摘要

为胃t21制作带28镜故事板画面、双语远程AI配音、逐句字幕和复用配乐的整期MP4粗剪，管理页带场镜进度条；不提交Seedance动态生成。

---

## 241 — 2026-12-01 12:19:08 — t21-character-own-voices

> target_artifacts:
>   - edu_videos/tansuo/t21_h_pylori/previews/storyboard-av-v2

### 指令

你的配音因该用角色自己的声音

### 摘要

改用林和凯建立视频提取的中英文原声作为SeedAudio reference_asset_ids，重新生成双语配音并替换静帧音画MP4，保留原声资产与逐句审计。

---

## 242 — 2026-12-01 12:26:35 — t21-stomach-specific-backgrounds

> target_artifacts:
>   - edu_videos/tansuo/t21_h_pylori/storyboard/keyframes

### 指令

还有你的图片怎么混合了一些芯片的背景，我们现在在做胃部不是芯片

### 摘要

逐镜检查t21静帧，替换芯片季科技展台、电路光轨与信息屏背景为胃腔、胃黏膜或就诊休息区场景，保持人物、医学机制和双语字幕一致，重新验收后合成角色原声v2。

---

## 243 — 2026-12-01 20:54:47 — shenzhou23-larger-media-l04-voice-cleanup

> severity: medium

### 指令

用户审片反馈：视频和图片再大一点；中段一句读音偏快且有杂音。定位并修复中文l04，保留其他内容，完成后复审并更新预览。

### 摘要

神舟二十三号候选成片局部修订：放大真实视频与图片主画面；中文38–48秒l04重配并放慢、减少杂音，英文配音不动。新版需实际视听复核，不继承旧成片SHA或审查结论。

---

## 245 — 2026-12-01 22:39:17 — shenzhou23-manual-upload-web-url

> severity: low

### 指令

用户要求一个web URL，包含手动publish所需全部信息，剩余由用户手动处理；不执行平台上传。

### 摘要

为神舟二十三号中文手动上传包制作本机发布信息页，集中视频、封面、标题、简介、标签、发布字段、AI声明和下载入口，并实测播放、复制及下载。

---

## 246 — 2026-12-01 22:55:38 — shenzhou23-english-publish-page

> severity: low

### 指令

参考血脂那期publish页面，以后发布页沿用相同结构与交互，为神舟二十三号英文候选制作publish页面，用户手动上传。

### 摘要

复用publishing/manual_en/package.json原生发布资料包，制作英文TikTok/YouTube双平台文案、章节、标签、合集、步骤及16:9和9:16英文封面，不执行上传。

---

## 244 — 2026-12-01 21:08:44 — t21-natural-dialogue-v3

### 指令

胃部首期音画预览中，部分“黏液/粘液”发音不标准，需核查文字与读音；一些对话不通顺、有明显AI腔，例如“越靠近就越不酸”。逐句修订双语台词，保留角色自己的声音，另出v3静帧音画预览，保留v2。

### 摘要

t21修订黏液读音与不自然双语对白，重配并出v3音画预览

---

## 247 — 2026-12-02 08:22:45 — hotspot-research-module1-20261202

### 指令

执行2026-12-02热点追踪模块1：以检索开始时刻回溯72小时，中英双语扫描热点并交付候选，不进入模块2或制作。

### 摘要

2026-12-02最近三天热点扫描与候选清单

---

## 248 — 2026-12-02 09:37:34 — buffett-module2

> target_artifacts:
>   - edu_videos/redian_xiangying/2026-12-02/02_topic/t08_buffett_after_handoff

### 指令

H01，让我们开始模块2

### 摘要

对2026-12-02模块1的H01巴菲特事件执行排重、深研和共同策划，交付多条内容与拍法路线；不写完整台词，不进入模块3。

---

## 250 — 2026-12-02 21:20:54 — chip-layers-not-adder

### 指令

芯片t01进一步降低开关原理篇幅，删除1+1示例；增加芯片内部物理层次、各层作用和适合空间特效展示的其他实用知识，用非学术语言讲解。

### 摘要

芯片t01从开关与加法演示改为芯片分层结构、功能分工与空间探索

---

## 249 — 2026-12-02 21:20:21 — t21-s2-st2-character-continuity

### 指令

《胃里的长期住客》S2-ST2 女主与其他镜头不一致，尤其发型改变；按既有女主身份与造型修复该镜，保留既有版本并局部复核。

### 摘要

修复t21 S2-ST2女主与发型连戏

---

## 251 — 2026-12-02 21:22:33 — t21-gastritis-atrophy-revision

### 指令

《胃里的长期住客》删去“胃溃疡不一定由幽门螺杆菌引起、布洛芬等其他原因”这一小段，改为解释幽门螺杆菌与胃炎、慢性萎缩性胃炎的关系；保持医学限定，避免必然化和癌症恐慌，更新双语音画预览。

### 摘要

t21改讲慢性胃炎与萎缩性胃炎关系

---

## 253 — 2026-12-03 20:28:55 — hotspot-20261203-module1

> target_stage: 1
> target_artifacts:
>   - edu_videos/redian_xiangying/2026-12-03/01_research/report.md

### 指令

开始今天的热点追踪，执行模块一

### 摘要

扫描最近72小时中英文及核心社交平台热点，交付候选与证据指标

---

## 255 — 2026-12-03 21:19:09 — hotspot-shortdrama-20261203-modules23

> target_stage: 2

### 指令

选第2个候选，开启模块2和3，直接出好成片

### 摘要

微短剧专项治理选题深研、独立审稿、详细策划及制作；具体方案与音频听审按真实批准记录推进

---

## 256 — 2026-12-03 21:36:33 — microdrama-v1-production

> target_stage: 3

### 指令

按v1制作

### 摘要

确认t09方案v1并推进模块3双语讲稿、独立三审、声音服务与整集音频听审

---

## 254 — 2026-12-03 20:41:36 — chip-t01-main-soc-teamwork

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip
> severity: high

### 指令

scene1 st2改为自然邀请，并确保教学明确手机主芯片内部区域协作与手机里其他芯片协作的边界，修正后重跑三审、配音和整集预览

### 摘要

用户指出“走，进去”不顺，并要求避免把多颗芯片完成的工作说成一颗芯片独立完成

---

## 257 — 2026-12-03 23:04:18 — chip-t01-episode-three-review

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip
> severity: high

### 指令

用三审机制review并改进当前v9.1中文整集预览

### 摘要

对review254实际整集重新进行科学、口语、视觉独立三审，修复后交付新版

---

## 258 — 2026-12-06 12:05:56 — hotspot-20261206-module1

### 指令

帮我开启今天的热点追踪模块1。执行最近72小时中英文多平台热点扫描，交付当天唯一报告与可追溯记录，不进入模块2或制作。

### 摘要

执行2026-12-06热点追踪模块1

---

## 261 — 2026-12-06 12:22:48 — t01-single-chip-focus

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip/script.md
> severity: low

### 指令

能不能不要主芯片，其他芯片，我们就只讲一个芯片就好

### 摘要

芯片t01聚焦单颗芯片内部结构与区域合作，移除主芯片及其他芯片叙述，同步讲稿分镜与待更新状态

---

## 260 — 2026-12-06 12:22:44 — cr450-topic-research

### 指令

我们做CR450。选定2026-12-06模块1 H02，执行模块2深研、近月排重、素材与多内容路线和拍摄方式共同策划；详细方案尚待用户定案。

### 摘要

选定CR450，开展模块2研究与共同策划

---

## 259 — 2026-12-06 12:20:53 — t21-pronunciation-voice-subtitles

> target_artifacts:
>   - edu_videos/tansuo/t21_h_pylori
> severity: high

### 指令

s1 st1幽门螺杆菌发音错了，请把屏幕上方的文字都去掉，字幕要大3倍，s2 st2 声音和其他的不一致，因该是用错reference了。

### 摘要

胃t21局部修复V01读音、V04音色，移除上方文字并将对白字幕放大3倍

---

## 263 — 2026-12-06 13:08:09 — cr450-public-impact

### 指令

CR450方案还要写通车和对大众的影响，例如城市间距离时间、世界位置与民族自豪感；调整本题内容路线，以核实事实承接感受，不捏造开行日期或时刻表。

### 摘要

CR450主线加入开行、城际时间、大众影响与世界位置

---

## 262 — 2026-12-06 12:37:02 — t01-single-chip-preview

> severity: low

### 指令

请更新，好了之后给我预览

### 摘要

更新芯片单颗芯片版中文配音与受影响画面，合成并验收新版整集预览

---

## 264 — 2026-12-06 13:11:09 — t21-douyin-publish-kit

> target_artifacts:
>   - edu_videos/tansuo/t21_h_pylori/publishing/manual

### 指令

好的，帮我制作publish 页面，我要上传抖音了

### 摘要

胃t21按当前259中文版本准备抖音手动发布页、双比例封面及发布文案

---

## 267 — 2026-12-06 13:40:00 — t21-finish-all-details-publish

> target_artifacts:
>   - edu_videos/tansuo/t21_h_pylori

### 指令

等你你所有的细节都处理完了，cover图片生成好了，给我publish url

### 摘要

胃t21完成声音终验、成片细节及双封面后再交付publish页面

---

## 268 — 2026-12-06 13:46:19 — t21-v04-voice-match-second-retake

> target_artifacts:
>   - edu_videos/tansuo/t21_h_pylori

### 指令

s1 st1没问题，s2 st2 音色好像还跟其他的不一样

### 摘要

记录S1 st1实际试听通过；S2 st2改用相邻已采用镜头林的原音参考再做原生修复

---

## 265 — 2026-12-06 13:17:27 — t01-plain-context-three-review

> severity: medium

### 指令

请用三审机制审查并改进，很多语言不怎么通顺，上下文context不够，还有要用通俗易懂的语言，不要讲一堆技术词汇。

### 摘要

对芯片单颗芯片版进行概念、口语、视觉三审，修复铺垫接话与术语堆积，再更新预览

---

## 266 — 2026-12-06 13:30:51 — cr450-production

> target_artifacts:
>   - edu_videos/redian_xiangying/2026-12-06/03_production/t10_cr450_design_finalization/

### 指令

用户删去正式开行日期，确定大众出行影响、世界位置与民族自豪感，加一个技术问题；随后明确开始制作。沿用已讨论画面方案制作中英9:16，先完成审稿与音频预览，不将制作授权冒充音频听审。

### 摘要

CR450删日期并开始大众影响、世界位置与制动技术版制作

---

## 269 — 2026-12-06 14:12:58 — t21-publish-accept

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t21_h_pylori/_internal/finish267/user_acceptance.json

### 指令

好的，就这样了

### 摘要

用户确认finish267当前中文版本，解除本轮试听待确认提示并交付抖音publish链接；保持未上传。

---

## 270 — 2026-12-06 14:34:20 — t21-english-delivery

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t21_h_pylori/_internal/english_delivery

### 指令

好的，让我们开始制作英文版把

### 摘要

接续胃t21英文正式版：核对既有英文原生整片，处理本地化、字幕与声音疑点，制作英文封面及发布资料；中文已确认版本保持。

---

## 271 — 2026-12-06 14:34:55 — cr450-visual-scale

### 指令

用户要求CR450图片和reference视频占更大屏幕比例，用visual吸引观众。沿既定内容重做竖屏构图，扩大真实素材画面、减少图卡感并复核遮挡；不将此反馈当音频听审批准。

### 摘要

CR450放大实车图片和参考视频的竖屏占比

---

## 272 — 2026-12-06 14:35:27 — cr450-seedance-visuals

### 指令

用户追加要求多用Seedance特效，reference其他视频并补高质量图片；与上一条放大图片/参考视频占比一起升级CR450视觉方案。明确记录Seedance使用授权，音频听审仍未收到，先完成参考/高清素材、特效分镜和新静帧设计，不将视觉追加当已听审。

### 摘要

CR450升级Seedance空间特效及高清参考素材

---

## 275 — 2026-12-06 15:50:21 — t21-en-youtube-tiktok-kit

> target_stage: 6
> target_artifacts:
>   - edu_videos/tansuo/t21_h_pylori/publishing/manual_en/package.json

### 指令

好的，帮我准备英文的publish page，我要cover youtube和tiktok

### 摘要

按当前英文v3准备YouTube与TikTok英文双平台发布页，补TikTok独立9:16封面，沿用YouTube16:9封面与已核验视频；记录用户选用，保留QC真实结论，手动发布。

---

## 274 — 2026-12-06 15:39:16 — chip-single-die-boundary-preview

### 指令

承接同一芯片内部结构与片外部件的澄清，修正判断/渲染/缓存分工及固定三步路线的误导；完成后交付新版整集预览URL。

### 摘要

局部修订芯片内部边界与数据存取示意，更新必要配音和标注，复核后给预览。

---

## 273 — 2026-12-06 15:31:21 — cr450_jinghu_example

> target_stage: 3
> target_artifacts:
>   - edu_videos/redian_xiangying/2026-12-06/03_production/t10_cr450_design_finalization
> severity: medium

### 指令

把CR450出行例子换成北京上海，突出更长路程的节时；做好后给URL。沿用多Seedance和满屏真实素材要求，不写正式开行日期。

### 摘要

京沪1318公里350→400理想匀速约省28分钟，更新双语相关讲稿、画面、配音并验证新版试听URL。

---

## 276 — 2026-12-06 16:20:04 — chip-trim-repeated-all-areas

### 指令

用户指出不用每个地方都用一遍的段落啰嗦，要求一两句讲清；压缩重复解释和追问，同步配音和整集预览。

### 摘要

删重复确认镜头，将任务分工压到两句，并保留简短片外边界说明。

---

## 277 — 2026-12-06 16:20:42 — cr450_jinghu_final_9x16

> target_stage: 3
> target_artifacts:
>   - edu_videos/redian_xiangying/2026-12-06/03_production/t10_cr450_design_finalization
> severity: high

### 指令

用户已听审京沪新版并要求出正片；保持9:16视频，字幕不得超出边界。沿用已明确Seedance授权及满屏真实资料拍法。

### 摘要

按80秒中文/86秒英文当前音轨制作1080x1920动态候选正片，采用Seedance及真实参考，检查字幕安全区并交实际整段预览URL。

---

## 279 — 2026-12-06 17:11:49 — cr450_subtitles_2_5_shared_default

> target_stage: 3
> target_artifacts:
>   - edu_videos/redian_xiangying/2026-12-06/03_production/t10_cr450_design_finalization
> severity: high

### 指令

用户要求当前字幕放大2.5倍，并明确记住字幕大小，不要每个剧重复提醒；修正当前双语9:16影片，持久化跨剧默认，保持字幕不越界。

### 摘要

当前中文48→120、英文44→110字号，重排字幕并更新候选预览；把绝对字号基准及安全区规则接入共用入口和渲染默认。

---

## 278 — 2026-12-06 16:42:54 — chip276-seedance-production-cut

### 指令

用户认可最新精简预览并明确授权开始Seedance出正片，完成剪辑后交付整集预览。沿用v10.2当前49句/26镜，完成实际出片、独立质检与剪辑，保留人工锁片边界。

### 摘要

接收v10.2出片授权，核对现行资料和清单，编译Seedance资料、生成并剪辑整集。

---

## 280 — 2026-12-06 21:22:45 — cr450_subtitle_80pct_raise

> target_stage: 3
> target_artifacts:
>   - edu_videos/redian_xiangying/2026-12-06/03_production/t10_cr450_design_finalization
> severity: medium

### 指令

字幕在当前版基础缩小20%，整体上移，解决太贴近bottom；沿用此前跨剧字幕默认持久化授权。

### 摘要

中96/英88，字幕整体上移120像素，基准底边距260；更新共用默认并局部重烧双语候选，不改内容音轨。

---

## 282 — 2026-12-06 22:55:14 — cr450_publish_files

> target_stage: 3
> target_artifacts:
>   - edu_videos/redian_xiangying/2026-12-06/03_production/t10_cr450_design_finalization/publishing
> severity: medium

### 指令

用户认可当前字幕版并要求准备publish文件；按既有手动发布资料结构生成双语文案、视频字幕、分平台封面及下载，不执行平台上传。

### 摘要

基于subtitle280准备manual_zh/manual_en package.json、publish.txt、平台封面、SRT及ZIP，并实测原生publish页面和下载。

---

## 281 — 2026-12-06 21:23:21 — challenger-deep-research-production

### 指令

用户确定探索系列下一期为马里亚纳海沟挑战者深渊，要求深入研究、准备素材，自主出图、文字、配音及拍摄，完成后提供预览。已明确授权本期生成；遵守整集音频听审、独立审查和剪辑批准，不将授权冒充已听审。

### 摘要

新建挑战者深渊探索期，开展深研、素材准备和可审预览制作。

---

## 283 — 2026-12-06 23:36:56 — challenger-deep-visual-expansion

> target_artifacts:
>   - edu_videos/tansuo/t31_challenger_deep/beats.md

### 指令

感觉能派特效吸引人的东西不够多，比如海景，动物，扫描立体海底景观

### 摘要

t31重排视觉主线：开阔海景、真实深度动物行为、声呐三维地形重建，减少舱内解释与静态卡片

---

## 284 — 2026-12-06 23:49:43 — challenger-deep-preview-v2

> target_artifacts:
>   - edu_videos/tansuo/t31_challenger_deep/production_status.json

### 指令

做好preview视频给我review

### 摘要

落实t31视觉v2到新版双语对白、整集音频和可审阅预览；完成必要准备后等待当前音频实际听审再生成视频

---

## 285 — 2026-12-07 19:25:35 — hotspot-scan-20261207

### 指令

开启今天的热点追踪，执行模块1，扫描最近72小时中英文网站与核心社交平台，交付可追溯的候选清单。

### 摘要

2026-12-07 热点扫描与候选交付

---

## 287 — 2026-12-07 19:44:30 — hotspot-five-alternatives-20261207

### 指令

用户认为本日推荐的美股23小时交易、Fortnite演唱会、MH370重启搜寻三个选题不够好，要求另外提供5个可选热点。撤出当前推荐，补查后更新当天唯一扫描报告与候选记录，不进入模块2或制作。

### 摘要

热点扫描更换五个推荐候选

---

## 286 — 2026-12-07 19:32:10 — challenger-deep-resume-local

> target_artifacts:
>   - edu_videos/tansuo/t31_challenger_deep/production_status.json

### 指令

continue

### 摘要

承接284中断：一次两句口播局部修复与原审稿人复核，完成整集试听；实际用户听审前不出动态视频

---

## 288 — 2026-12-11 20:51:06 — hotspot-scan-20261211

### 指令

开始做今天的热点追踪，按默认范围执行模块1，扫描最近三天中英文网站及YouTube、TikTok、抖音并交付候选清单。

### 摘要

启动2026-12-11热点扫描并保存来源、指标、平台覆盖及接续状态

---

## 289 — 2026-12-11 21:13:06 — hotspot-five-more-20261211

### 指令

用户认为今天推荐的选题不行，继续找5个不同topic；保留原证据并撤出当前推荐，补查最近72小时具体新变化，更新同日模块1报告。

### 摘要

补查五个新选题并替换本轮推荐

---

## 290 — 2026-12-11 21:25:32 — elephant-topic-20261211

### 指令

用户选择本轮第5题：260万年前古人类分食约十吨大象的新研究。进入热点追踪模块2，深研、近月排重、两卖点与观众证据、素材下载及共同策划；具体详细方案仍待用户定案，不自动进入模块3。

### 摘要

深研大象分食新研究并建立模块2共同策划包

---

## 291 — 2026-12-11 22:43:58 — serial-short-format-research

### 指令

用户观察抖音一个核心好奇问题拆三条、每条30—40秒且开头复述上一条，要求研究具体讨论与证据，再共同判断是否用于当前大象题。只研究和讨论，不默认采用、不修改共用时长或生成媒体。

### 摘要

研究短知识连载、跨集复述与悬念效果并评估大象题试验方案

---

## 292 — 2026-12-11 23:00:46 — elephant-one-core-question

### 指令

用户澄清：不固定三集，可以两集；贯穿始终只需一个抓住好奇心的核心问题。将当前大象题的形式讨论收敛为单一问题持续推进，各集不是新问题并列；集数由答案自然长度决定。只更新本题策划，不将局部澄清自动升级全仓规则。

### 摘要

纠正大象题分集策划为一个核心问题贯穿、集数灵活

---

## 293 — 2026-12-12 08:48:10 — elephant-planning-resume-20261212

### 指令

继续昨天的热点追踪，承接2026-12-11模块2 t11大象题。沿用follow-up292已明确的一个核心问题贯穿、集数灵活原则，推进具体叙事与分集候选讨论；不把继续视为详细方案确认。

### 摘要

恢复大象题共同策划，给出连续叙事与自然分集方案

---

## 294 — 2026-12-12 08:55:01 — elephant-production-start

### 指令

用户明确说：好的开始制作吧。确认当前v4两集方案及推荐真实素材拍法A，可按需加局部原理示意B，进入t11制作；先补当前方案排重与必要独立复核，按中英两版9:16制作，保留音频用户听审与出片关卡。

### 摘要

确认大象题v4方案并启动两集双语制作至可听审预览

---

## 296 — 2026-12-12 15:10:35 — elephant-zh-audio-approved

### 指令

用户答复：只通过中文，先制作中文版。明确中文v2（71秒）音频听审通过，本轮仅出中文版两集；英文v1仍未听审，不制作英文动态。继续295的流程修复、制作回归与视频重制，复用当前中文音轨，不重配音。

### 摘要

记录中文音频听审通过并锁定本轮仅重制中文版

---

## 295 — 2026-12-12 15:04:07 — elephant-eval-remake

### 指令

根据评测7ed83b59850e494190a05a7ff365e63f修正本次制作与审查流程，复测到通过后重新制作大象题video。保留原负例与所有失败轮，区分审查检出通过和新版质量通过；按当前已确认题目、两集与中英范围推进，优先复用现有音频。

### 摘要

依据视觉负例评测修正流程并重制大象题视频

---

## 297 — 2026-12-13 13:46:21 — elephant-zh455ep01-evals

### 指令

用 Eval Suite 验证 2026-12-11 t11_elephant_butchery/previews/zh455ep01 现有中文第1集，修正发现的问题并复验。

### 摘要

象尸取肉中文第1集实片评测和修正

---

## 298 — 2026-12-13 14:17:36 — agent-eval

### 指令

制作 AI 教学视频，讲清 Agent Eval 是什么、作用和重要性、底层逻辑、工作流、常见逻辑错误，以及如何逐步做好评测。

### 摘要

用例子演示如何一步步改进智能体评测

---

## 299 — 2026-12-13 16:54:48 — agent-eval-audio-preview-repair

### 指令

单集预览还没有音频预览，读不到 edu_videos/ai_terms/t40_agent_eval/audio_preview.json

### 摘要

定位本期试听页读取问题，恢复双语试听并核验播放与跳转

---

## 300 — 2026-12-13 18:08:03 — hotspot-20261213

### 指令

进行北京时间2026年12月13日热点追踪，交付当日模块1候选清单与可核验证据。

### 摘要

12月13日热点追踪与候选更新

---

## 302 — 2026-12-13 18:26:40 — hotspot-angle-1213

> target_artifacts:
>   - edu_videos/redian_xiangying/2026-12-13/01_research/report.md

### 指令

都不好，你可以再查查热点，还有就是看事情的角度，观众关注度搞得问题是什么，同一事件，切入的角度也很重要

### 摘要

二次扫描新事件，按真实疑问信号比较同一事件不同切口并合并当日报告

---

## 301 — 2026-12-13 18:08:36 — agent-eval-engineers

### 指令

我们这一个剧面向的观众是engineer，developer都是技术背景的，但是不一定有很强的ai背景，所以可以做的技术一点，还有应该多用seedance出特效，在有价值的情况里

### 摘要

按工程师受众改写 Agent Eval，增加可运行测试与有解释价值的特效设计，保留在审预览

---

## 303 — 2026-12-13 18:52:13 — agentic-evals-sources

### 指令

还是不尽人意，你上往搜下解释agentic eval最好的文章，找出几篇，然后把其中的精华拿来拍成视频

### 摘要

检索评测实践与原始论文，取长重写工程师版并制作双语试听与特效分镜

---

## 304 — 2026-12-13 21:16:30 — llm-as-judge

### 指令

我们先做一期llm as a judge 吧，这个感觉更essensial

### 摘要

优先制作 LLM as a Judge，用同一证据区分 Rubric、裁判输出与产品判定，保留现有 Agent Eval。

---

## 305 — 2026-12-13 22:22:07 — judge-human-first

### 指令

我觉得整体你的阐述有几个问题，阐述不怎么清楚，比如我都没理解你的例子，第二逻辑转移不自然，1->2->3.... 总感觉不知道你在说什么，第三，没有重点，我觉得第一个重点是比较人类做裁判和llm做裁判的区别针对这些区别，引入llm裁判需要重要的核心的几个点，然后给出一个具体详细的例子，然后正确的做法和错误的做法都要说

### 摘要

重做 t41，先人审对比模型审，再引出关键设计，以同一具体案例讲透正误做法。保留初版。

---

## 307 — 2026-12-18 15:25:50 — hotspot-1218

### 指令

我们来坐下今天的热点追踪

### 摘要

扫描近72小时中英文热点并交付候选

---

## 308 — 2026-12-18 16:29:49 — h09-sheep

### 指令

H09 继续吧

### 摘要

羊年吉祥物共同策划与通用素材核查

---

## 309 — 2026-12-18 16:43:19 — sheep-plan

### 指令

就按你想的来吧

### 摘要

落实H09 A＋①②，核铭文与独立审稿

---

## 306 — 2026-12-18 15:21:51 — t41_sql_judge

> target_artifacts:
>   - edu_videos/ai_terms/t41_llm_as_a_judge

### 指令

我们用软件工程，或者数据工程作为例子吧，这次的对象是IT从业人员

### 摘要

t41 用实际运行的 SQL 和 AI 代码评审意见讲清人工与模型评审、评分标准及验证，更新双语预览。

---

## 310 — 2026-12-18 17:17:01 — sheep-production

### 指令

制作吧

### 摘要

确认H09 v2并制作中英双版至听审

---

## 311 — 2026-12-18 18:40:36 — t41-judge-engineering

### 指令

继续制作 ai_terms/t41_llm_as_a_judge（用户指向整集音频预览）。面向技术人员，开门见山解释 LLM as a Judge 的定义、与人工裁判的区别、一版如何实现、各步易错点与预防。

### 摘要

t41 改为面向技术人员的模型评判实操版，更新整集试听及相关教学材料。

---

## 314 — 2026-12-19 10:31:25 — t41-engineering-lecture

### 指令

续作 LLM as a Judge，面向 IT 从业者按大学课堂深度讲解，换用更有技术含量的案例。

### 摘要

以成对评测的顺序效应和验收推导重写双语讲稿并制作可复现实验。

---

## 313 — 2026-12-19 10:30:20 — hotspot-20261219-research

### 指令

2026-12-19 用户发起今天的热点追踪；按默认范围执行模块1，以启动时会话时区回溯72小时，中英文分平台检索并交付候选清单，不自动进入选题深研或制作。

### 摘要

扫描2026-12-19最近三天中英文热点，生成模块1候选报告

---

## 315 — 2026-12-19 11:14:10 — t41-preview-lecture

### 指令

先制作面向 IT 从业者的学术版整集视频预览供用户审，再制作正式版。

### 摘要

第五版中文课堂试片，正式版待审。

---

## 316 — 2026-12-19 11:35:14 — t41-expert-first

### 指令

t41 系统性重做，先请当前最强模型以专家身份写详细教程，覆盖 rubric、评估流程、偏差等，再据此设计教学影片。

### 摘要

先做独立专家教材与实验，再按知识依赖设计课程影片。

---

## 317 — 2026-12-19 11:37:00 — hotspot-20261219-thematic-supplement

### 指令

在2026-12-19热点追踪模块1中增补中美关系、国外新闻、民族复兴/国家发展相关候选；同日合并覆盖原报告，保留已有topic ID与记录，补查最近72小时新进展和热度。

### 摘要

增补中美关系、国际与国家发展热点候选

---

## 318 — 2026-12-19 12:54:02 — t41-lecture-screening

### 指令

直接给出 LLM as a Judge 整集教学影片预览。

### 摘要

完成中文课堂整集预览，核实声音与实际播放，交付链接。

---

## 319 — 2026-12-19 13:56:38 — t41-reference-opening

### 指令

参考指定 YouTube 视频，重做 t41 教学预览的例子和话题带入方式。

### 摘要

核对参考视频实际教学方法，重构开场与贯穿案例。

---

## 320 — 2026-12-19 13:57:35 — t41-series-coverage

### 指令

确保新版覆盖 NeuralCanvas 指定播放列表全系列知识点。

### 摘要

逐集核查内容并映射到预览讲解位置。

---

## 322 — 2026-12-19 14:52:52 — judge-v8-opening

### 指令

去掉订单案例，直接用第一个 YouTube 视频的开场

### 摘要

沿用第一集开场逻辑与百万篇作文类比，改为模型评测论文实例

---

## 321 — 2026-12-19 14:26:27 — embodied-ai-robotics-video

### 指令

制作具身智能与robotics研究型视频：研究、分析并对比国内外技术与产业情况，展望未来发展；尽量使用高质量真实视频/图片引用和Seedance特效，少用PPT。用户明确授权本次Seedance视频生成，但仍须完成研究、详细方案、出片清单、独立审查和整集音频听审后再提交。

### 摘要

启动具身智能与机器人国内外对比研究型视频

---

## 323 — 2026-12-19 22:44:19 — embodied-robotics-audio-previews

### 指令

继续按v2完成具身智能与robotics视频：完成中英文讲稿、分镜、人物与会话审查，并生成整集中英文音频预览，供用户听审后再提交Seedance。

### 摘要

中英文整集音频预览完成，等待用户实际听审

---

## 324 — 2026-12-20 13:28:00 — embodied-robotics-preview-image-fix

### 指令

用户发现t42预览图片不显示；修复未生成的占位图引用，生成并绑定实际分镜图，浏览器验证预览图片、播放器和进度条。

### 摘要

修复具身智能预览图片缺失并完成浏览器实测

---

## 325 — 2026-12-20 13:38:48 — embodied-robotics-competitor-landscape

### 指令

补充具身智能与robotics竞争厂商研究：列出国内外主要厂商、产品类目、当前实际应用和下一步宏伟计划，对比证据来源并区分公开目标、愿景与已实现结果；保留现有讲稿和音频，后续再评估改版。

### 摘要

建立具身智能厂商产品、应用与下一步计划对比研究

---

## 327 — 2026-12-20 16:09:34 — judge-fast-intro

### 指令

引入整体要快，没必要在考试批卷子的例子了

### 摘要

删去批卷比喻，首段直接进入定义和换序实验

---

## 328 — 2026-12-20 16:34:21 — judge-english

### 指令

英文版优先，按五步结构完整讲解，选用 SeedAudio 1.5 英文音色

### 摘要

V10 英文课程有声预览和逐步输入输出案例

---

## 326 — 2026-12-20 15:59:50 — embodied-robotics-v3-vendor-preview

> target_artifacts:
>   - edu_videos/tansuo/t42_embodied_robotics
> severity: high

### 指令

不要跳舞机器人，开场直接世界机器人发展、厂商、产品、真实reference图片视频与研究进展；修复s2/s4/s5重复人物。

### 摘要

具身智能视频改为世界机器人与厂商产品研究；移除跳舞及重复人物图

## 220 — 2026-11-29 17:31:04 — t01_more_seedance_switch_computation

> target_artifacts:
>   - edu_videos/tansuo/t01_inside_a_chip
> severity: high

### 指令

用户要求更多篇幅解释开关含义及其与计算的联系，增加手机芯片铺垫；多用Seedance视频和特效、少用PPT，对照血脂实景做法改稿并再做三审。

### 摘要

芯片t01新版从手机日常体验铺垫，扩充开关非机械通断、01编码、输入规则输出和1+1计算演示；全片转为实景人物＋空间特效，减少信息图。先完成创作三审与整集音频试听，批准后生成更多Seedance镜头并实片三审。

## 252 — 2026-12-02 22:58:55 — t08-buffett-production

> target_stage: 3
> target_artifacts:
>   - edu_videos/redian_xiangying/2026-12-02/03_production/t08_buffett_after_handoff/production/handoff.md
> severity: medium

### 指令

开始模块3

### 摘要

H01巴菲特剩余表决权：v3定案制作。中英讲稿/视觉三审通过；中文v03 89秒、英文v02 68秒音频预览已解码和浏览器播放跳转验证；7项清单complete，等待用户音频听审与出片确认，未渲染视频。

## 312 — 2026-12-19 10:28:11 — t41-lecture

### 指令

继续制作 LLM as a Judge，本次希望更学术，像大学教授授课。

### 摘要

第41期尝试大学课堂讲授版

## 329 — 2026-12-21 12:59:00 — judge-voice-fix

### 指令

请把问题解决，然后给我preview url

### 摘要

恢复V10英文旁白、接入并验证有声预览

## 330 — 2026-12-25 17:27:21 — llm-judge-from-scratch

### 指令

从零制作一部全新的 LLM-as-a-Judge 教学短视频；建立两个独立的苏格拉底式学习会话，分别反复学习教学短视频拍摄和 LLM-as-a-Judge，再融合成交片；可舍弃旧方案。

### 摘要

两个独立学习会话驱动全新 LLM-as-a-Judge 教学片
