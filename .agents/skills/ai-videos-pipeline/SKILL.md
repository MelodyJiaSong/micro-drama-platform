---
name: ai-videos-pipeline
description: 短剧六模块：故事创作、影视改编、Prompt 编译与出片、剪辑、声音与音乐、成片交付。模块独立保存，上游确定后交接；后期完整流程逐步设计/试行。从一个小场景开始。
---

# 短剧六模块

先读目标剧 README、workflow.json 和本次模块的输入。所有短剧使用下表的六个模块。项目标识只记来源，不改变模块、资产导航或审查规则。未登记的输入须补齐后使用。
全局入口、目录编号及跨 session 接续遵循[AI Video 工作流与覆盖边界](../../references/project/ai_video_workflow.md)；改影响制作的共用源时同步目录。
用户要求 Preview 或预览时，按[共用 Preview 交付标准](../../references/project/preview_standard.md)制作和实测双模式审看页。
各模块交接前按[页面交付与左侧导航](../../../CONVENTIONS.md#页面交付与左侧导航)核对留存清单、正式入口和刷新恢复。不得用 `_transient` 代替正式入口。

每部剧先安装[一页出片清单](../../references/project/production_checklist_template.md)，逐项以当前版本证据标记 complete；未全部完成不得生成视频。执行与失效规则见上述工作流入口，清单不能代替独立审查或用户授权。

**第一原则：观众是主角。** 每个模块的每个选择，先问观众此刻知道什么、在想什么、在等什么，再问人物该怎么做、事情先后怎么排；见[观众](modules/story-audience.md)。

**全剧 Vision 与核心。** 剧 README 开头的「## Vision（观众体验）」是全剧宗旨：一句话 Vision（观众感受到什么）加一行「核心：」（这部剧唯一关于什么，见[观众](modules/story-audience.md)）。下文的「对照 Vision」都包括核心：接不上核心的想法再好也不用。每个模块：**创作前**先读；**创作时**每个取舍对照它，与它冲突的方案不选；**审查时**第一问是「这个产物是否满足 Vision」，答案与理由写进决策记录或审核记录。Vision 由用户定，代理不改；觉得它该改，提出来由用户决定。

| 模块 | 输入 | 输出 | 指南 |
|---|---|---|---|
| 故事创作 | 用户的故事方向 | 小说式故事稿 | [故事结构](modules/story-structure.md) + 本剧[片种](modules/story-formats.md)页 |
| 影视改编 | 已确定的故事 | 可拍的分镜 | [filming](modules/filming.md) + 本剧[片种](modules/filming-formats.md)页 |
| Prompt 编译与出片 | 主版分镜、剧级登记与逐镜选包 | 本镜写实图、俯视、带景几何、对应动作参考与正式清单，获批后生成的条 | [prompts](modules/prompts.md) |
| 剪辑（设计稿，部分试行） | 各镜头的条 | 锁片版本 | [edit](modules/edit.md) |
| 声音与音乐（基础生成已接通，完整后期待设计） | 锁片版本 | 混音与分轨 | [sound](modules/sound.md) |
| 成片交付（待设计） | 锁片版本与终混 | 平台母版 | [delivery](modules/delivery.md) |

创作段：故事创作 → 影视改编 → Prompt 编译与出片；后期段：剪辑 → 声音与音乐 → 成片交付。未完成的模块只按当前设计/试行边界执行，不自行发明数据格式或流程；出视频前先交整集音频预览给用户听。按[出片](modules/prompts-generate.md)准备清单，所有视频须逐批展示后由用户本人在当前对话明确下令「出片」或本人点击。笼统同意不算，代理严禁代点。图片与声音仍自动处理。

故事创作先读剧 README 的「Vision（观众体验）」（剧级一句话体验，用户定；缺了先问，不自行写定），再读共用原则与剧 workflow.json `format` 对应的片种页（`film` 电影 / `series` 连续剧）；未声明就先问用户，不自行假定。连续剧另读剧级 `2_世界观人设/series.md`（全剧方向与伏笔账本），本集钉子留宽；定稿后更新账本。
模块、关卡与交接的全景以[工作流全景](../../references/project/ai_video_workflow_map.json)为准；术语以[术语表](../../references/project/ai_video_glossary.json)为准：剧、季、集、幕、段落、场、拍点、镜头、条、cue 等的定义与相互关系。
交给用户确定前先跑交稿前自检（`tools/audience_check.py`），确定时由用户打评分卡，见[决策记录](modules/decisions.md)。每次创作同时写[决策记录](modules/decisions.md)：故事创作写集级，影视改编写集级与场级；依据写到指南编号与小节。
一次只改一个模块；下游不擅自改上游，冲突先提出修改请求。上游改变，下游内容保留并标记待更新。
创作允许候选；接受的输入与版本固定。编译只做确定性转换，不加入创意。
创作、生成准备和 validation 由当前 Kimi/Codex 会话及本地确定性工具完成；不调用已移除的即梦 Agent 文字接口。不代替现有独立审查或确定性编译。
POC 从一个小场景开始；新规则先明确解决什么问题，再比较是否改善，不自动增加审查层。

**审查以审查单为准。** 每项只由一位与主会话同运行时的独立审稿人审查（Kimi 会话用 Kimi，Codex 会话用 Codex），作者不能代勾或自审冒充独立通过。名册与审法唯一源是 `.agents/references/project/review_roster.json`。

1. `python tools/review_run.py new <集目录> --stage pregen|take|cut|episode` 开单并冻结材料。
2. `dispatch` 派单；审稿人按 rubric 给证据、评分并本人 `tick`，未审成记 `fail`。
3. `issues` 生成问题清单，`fix` 记录方案与改动文件；便宜的上游修复直接做。
4. critical / major 处理完后，用 `new --after <上一轮>` 复核；默认最多 2 轮（用户 2026-11-22，ai_video_management follow-up 401）。
5. `conclude` 收轮并写结果；每轮不另设用户 review 闸门。`corrections` 生成修复前后对照。
6. 按 `--scenes ep01_s1,ep01_s2` 这样的完整分集场号开单。审查读取本场主版、逐镜选包和当前绑定的正式输入。收轮核验报告与材料指纹。每批生成还须执行[视频生成清单](../../references/project/media_generation_service.md#视频生成清单)。

每项审查只走当前独立单审。历史审查保留来源，需重审时按当前材料新开单。作者的 `review.md` 不能替代独立审查。
不追求 100%：视频生成等非确定步骤不在我们控制内，按 2/8 定律把精力花在有价值、能解决的问题上，不为单次失败过度拟合规则；同一镜重试到上限仍不成功就搁置，与用户共同讨论处理方式（见[出片](modules/prompts-generate.md)）。2/8 决定做什么，不降低做到什么程度：纳入范围的部分要高质量、接近 100% 确定，每次改进都用测试固定下来，不让累积的改动拉低整体质量或引入随机问题。
配乐与集级 cue 从新需求设计，不沿用已删除的 legacy BGM 库与 cue 契约。
所有新音频生成（配音、声样、环境音、音效、背景音乐、主题曲、片尾曲与音频预览等）统一调度 [media_generation_service](../../references/project/media_generation_service.md)；从当前服务目录选择非本地能力，不维护替代引擎、供应商参数或失败回退。禁止使用本地 GPU 或本地模型生成声音；后期混音与剪辑继续用本机工具，已有音频可复用。
Seedance视频生成保留本镜指定对白、自然环境声和动作声，明确禁止背景音乐或配乐；无对白镜明确没有人说话。由Prompt编译固定写入，配乐后期独立处理，出片后试听核对。

[Research](resources/research.md) 和 [资产](resources/assets.md) 独立于创作主线，按需读取；资产卡不自动成为当前故事历史。
调用收费服务前遵 CONVENTIONS.md 请求审计；生成与人工剪辑授权继续有效。不得自动提交视频。
运行审计写 .audit/；项目要求写 specs/；禁止私有 memory。版本以实际文件、审批和验收记录为准。
