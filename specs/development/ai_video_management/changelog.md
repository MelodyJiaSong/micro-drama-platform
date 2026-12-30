# Changelog — ai_video_management

## Follow-up 275 — 2026-10-17 22:55:00

Source: user_input/follow_ups/202610.md - section 275
Summary: 出图 auto 改为 ElevenLabs → Codex，ElevenLabs 额度不够才换 Codex；背景出图器加 --quality / --resolution。

Auto-updated:
- `tools/image_engine.py`（`AUTO_ORDER`、`fallback_ok`）；`tools/gen_bg_images.py`、`gen_bg_assets.py`、`gen_char_images.py`、`gen_outfit_views.py`、`gen_equipment.py`
- `CONVENTIONS.md`、`.agents/skills/ai-videos-pipeline/resources/assets.md`、`modules/prompts-references.md`、`.agents/references/project/{paid_services,ai_video_workflow}.md`、`.agents/skills/codex-imagegen/SKILL.md`
- 测试：`tools/tests/test_scene_image_policy.py`

Validation: tools 测试 131 passed。

## Follow-up 269 — 2026-10-17 11:45:58

Source: user_input/follow_ups/202610.md - section 269
Summary: 剪辑模块（5_剪辑）做成只读页面：每场草稿剪辑 / 正片剪辑分开，按版本看成片（干净版 / 标注版）与时间线；导航展开到场次。

Auto-updated:
- 后端（新）：`libs/common/scene_cut.py`、`libs/domain/errors/scene_cut__error.py`、`libs/infrastructure/readers/scene_cut__reader.py`、`libs/application/dtos/scene_cut__dto.py`、`libs/application/queries/scene_cut__query.py`、`apps/api/routes/scene_cut__route.py`；接线 `apps/api/{container.py,app_factory.py,routes/__init__.py}`；导航 `libs/infrastructure/readers/tree__reader.py`
- 前端：`apps/ui/src/lib/sceneCuts.ts`、`apps/ui/src/components/EditStagePanel.tsx`（新）、`EpisodeWorkflowPage.tsx`、`EpisodeWorkflowPage.css`
- 测试：`tests/test_scene_cut.py`、`apps/ui/test/edit-stage.test.tsx`（新）；`apps/ui/test/episode-scenes.test.tsx`
- `final_specs/spec.md` — 新增「剪辑模块：草稿剪辑与正片剪辑」一节；`README.md`
- 仓库：`tools/scene_cut.py` 改按 `edit/draft|final/` 分阶段；`.agents/skills/ai-videos-pipeline/modules/edit.md` 加「草稿剪辑与正片剪辑」「试行实现」

Validation: 后端 361 passed / 1 skipped；UI 80 条里 79 过，1 条失败是 workflow-map 旧有失败（未变）；tsc 通过；运行中的后端已热加载新接口。浏览器扩展未连接，没有截图核对页面。

## Follow-up 268 — 2026-10-17 09:40:00

Source: user_input/follow_ups/202610.md - section 268
Summary: 整合 fight-prompt-director 与 video-combat-skill 的方法，新增影视改编「动作戏」页（1.2.3.2）并接入分镜、决策记录、overhead 与 Seedance 写法。

Auto-updated:
- `.agents/skills/ai-videos-pipeline/modules/filming-action.md`（新）
- `.agents/skills/ai-videos-pipeline/modules/{filming,filming-scenes,filming-scene-anatomy,decisions,prompts-seedance,prompts-overhead}.md`
- `.agents/references/project/workflow_catalog.json`、`.agents/references/project/ai_video_workflow.md`
- 出处：`.audit/adhoc_agents/2026-10-17/fight-skills/sources.md`

No conflicts found in: `final_specs/spec.md`（管理应用规格不涉及指南正文）

## Follow-up 267 — 2026-10-16 21:52:03

Source: user_input/follow_ups/202610.md - section 267
Summary: 场次页加「草稿」tab：全场镜头最新草稿的缩略视频网格，点开放大预览，可直接审草稿、在镜头间切换。

Auto-updated:
- `apps/ui/src/components/SceneDraftsPanel.tsx`（新）、`apps/ui/src/components/EpisodeWorkflowPage.tsx`、`apps/ui/src/components/EpisodeWorkflowPage.css`
- `apps/ui/test/scene-drafts.test.tsx`（新）
- `final_specs/spec.md` — 「两步出片」一节补场次草稿 tab

Validation: UI 75 passed（workflow-map 旧有 1 条失败未变）；tsc 通过；界面重新构建。

## Follow-up 266 — 2026-10-16 21:14:30

Source: user_input/follow_ups/202610.md - section 266
Summary: 草稿条单独放每镜 `drafts/`；按用户指令提交 EP1 s1、s2 的 480p 草稿时实测 Dreamina CLI 的 Seedance 2.5 不收 480p（只收 720p / 1080p，未扣费），已停下等用户决定。

Auto-updated:
- `tools/shot_take.py`、`tools/tests/test_shot_take_stages.py`、`tools/wow_version_gate.py`
- 管理应用：`libs/infrastructure/readers/shot_renders__reader.py`、`libs/infrastructure/writers/shot_take__writer.py`、`libs/common/series_shared.py`；测试 `tests/test_shot_take_verdict.py`、`tests/test_api_write_origin_guard.py`
- `.agents/skills/ai-videos-pipeline/modules/prompts-generate.md`、`.agents/references/project/paid_services.md`

Validation: tools 115 passed；后端相关 107 passed；界面重新构建。

## Follow-up 265 — 2026-10-16 20:44:10

Source: user_input/follow_ups/202610.md - section 265
Summary: 出片分两步：先出 480p 草稿（便宜、快），用户在管理界面点「通过」后，用通过的草稿作参考视频出 720p 正式条。

Auto-updated:
- `tools/shot_take.py`、`tools/shot_pack.py`、`tools/tests/test_shot_take_stages.py`（新）、`tools/tests/test_shot_take_media_check.py`
- `ai_videos/shengji_zhilu/workflow.json`（`prompt.draft_resolution`）
- 管理应用：`libs/domain/errors/shot_take__error.py`、`libs/infrastructure/writers/shot_take__writer.py`、`libs/application/commands/shot_take__command.py`、`apps/api/routes/shot_take__route.py`、`apps/api/{container,app_factory}.py`、`apps/api/routes/__init__.py`、`libs/infrastructure/readers/shot_renders__reader.py`、`apps/ui/src/{components/EpisodeWorkflowPage.tsx,components/EpisodeWorkflowPage.css,lib/episodeWorkflow.ts}`、README；测试 `tests/test_shot_take_verdict.py`（新）、`tests/test_api_write_origin_guard.py`、`apps/ui/test/take-verdict.test.tsx`（新）
- `.agents/skills/ai-videos-pipeline/modules/prompts-generate.md`、`.agents/references/project/paid_services.md`
- `final_specs/spec.md` — 新增「两步出片」一节

Validation: tools 115 passed；后端 355 passed / 1 skipped；UI 新测试通过（workflow-map 旧有失败未变）；workflow_catalog、sync_agent_skills 检查通过。

No conflicts found in: interview、findings、validation。

## Follow-up 264 — 2026-10-16 20:27:05

Source: user_input/follow_ups/202610.md - section 264
Summary: 从流程中彻底删除 R2 媒体同步：删同步工具、索引与 hooks 模板，规范、skills、服务审计说明不再要求媒体走 R2；媒体仍不进 git、只存本机。

Auto-updated:
- 删除 `tools/assets_sync.py`、`tools/assets/`、`ai_videos/assets.json`；`requirements.txt` 去掉 boto3 依赖行
- `AGENTS.md`、`CONVENTIONS.md`、`.agents/skills/ai-videos-pipeline/resources/assets.md`、`.agents/references/project/paid_services.md`、`.agents/references/project/workflow_catalog.json`
- `.gitignore`、`tools/previz/review.py`、`tools/fetch_wow_maps.py`、`tools/build_scene.py`、`projects/ai_video_management/README.md`

Validation: tools 106 passed；后端 344 passed / 1 skipped；workflow_catalog 11 组 / 141 源；sync_agent_skills --check 通过。

No conflicts found in: final_specs/spec.md、interview、validation（均无 R2 内容）；历史 changelog 与各剧记录不回写。

## Follow-up 263 — 2026-10-16 09:40:00

Source: user_input/follow_ups/202610.md - section 263
Summary: Codex 出图超时在 Windows 上杀整棵进程树，不再挂到 Codex 自己放弃。

Auto-updated:
- tools/codex_image.py — 新 run_codex（Popen + 新进程组 / 会话，超时 taskkill /T /F 或 killpg 后抛 TimeoutExpired），generate 经它调用；其余行为不变。
- 测试 — tools/tests/test_codex_image.py 原用例改替换 run_codex；新增真进程用例（孙进程握管道，超时 3 秒后 30 秒内返回且孙进程已退出），先红后绿。

验证：tools/tests/test_codex_image.py 7 passed。

## Follow-up 261 — 2026-10-15 23:55:00

Source: user_input/follow_ups/202610.md - section 261
Summary: 镜头可选 background：朝另一方向的镜用自己的场景视角图与描写，不再被场级场景图拉回原视向。

Auto-updated:
- 后端 — episode_workflow 实体：OPTIONAL_SHOT_FIELDS 加 background 并校验 bg 编号；shot_materials 读参考：镜头有 background 时取该环境资产的图与 Shot prompt 场景段。
- UI — episodeWorkflow.ts 镜头类型加 background；EpisodeWorkflowPage 镜头详情显示「本镜场景」。
- 测试 — test_episode_workflow 新增 6 条（先红后绿）：镜头视角替换场景图与「场景」行、非法值、缺资产拒绝编译。
- spec — 分镜字段与编译段落。

验证：后端 344 passed / 1 skipped；UI tsc -b 通过。

## Follow-up 226 — 2026-10-09 17:46:44

Source: user_input/follow_ups/202610.md - section 226
Summary: 编译器 v4 易读版式；Prompt 每镜一页、字段高亮。

Auto-updated:
- 后端 — episode_workflow 常量与编译器 v4；字幕读回兼容 v3/v4；导航树 Prompt 场次显示地点；测试（多句台词读回、场次标签）。
- UI — EpisodeWorkflowPage 每镜一页与场次镜头列表；renderer 字段高亮正则扩充并导出、镜头编号行样式；测试 2 条。
- 共用 pipeline — prompts-structure.md、prompts-rules.md、ai_video_workflow.md 与 v4 对齐。

验证：后端 test_episode_workflow 20 通过；全量 462 通过、21 失败均为既有问题（wukong_juexing 已删、seam 插值、拼接、预演、端口），不涉及本次改动的模块。UI vitest 15 文件 101 通过（含新增 2 条），tsc 与 vite build 通过。

## Follow-up 225 — 2026-10-09 15:10:38

Source: user_input/follow_ups/202610.md - section 225
Summary: 决策记录制度：规范页、流程要求、剧内导航显示。

Auto-updated:
- 共用 pipeline — modules/decisions.md（新）；SKILL.md、filming.md 要求产出；ai_video_workflow_map.json 文件清单。
- workflow_catalog.json — 1.0.3 决策记录，总览说明。
- 后端 — tree reader 在每集（decisions/{module}.md）与每场（scenes/sN/decisions.md）下挂记录；新增导航测试。
- UI — 总览导航加入决策记录；测试更新。

Validation: workflow_catalog --check、check_canon、sync_agent_skills、后端 53 项（1 项 symlink 跳过，含决策记录导航测试）、tsc、前端全量 99 项、生产构建通过。浏览器实测：魔兽世界 3_影视改编 › EP1 下显示「决策记录（本集）」与 10 场，点开正常渲染。

## Follow-up 224 — 2026-10-09 14:31:21

Source: user_input/follow_ups/202610.md - section 224
Summary: 影视改编编号按拍摄单位从大到小：片种（幕 / 集）→ 场 → 覆盖 → 镜头。

Auto-updated:
- workflow_catalog.json — 源顺序与编号、覆盖升为一级、标题与组说明。
- 共用 pipeline — filming.md、filming-scenes.md、filming-coverage.md、filming-formats/film/series 标题与链接。
- 术语表位置、ai_video_workflow.md、README、e2e 期望。

Validation: workflow_catalog --check（241 源）、check_canon、sync_agent_skills、后端全局工作流 34 项（1 项 symlink 跳过）、前端全量 99 项、生产构建通过；API 返回的影视改编源按 1.2.1–1.2.5.6 排序、覆盖无父页。

## Follow-up 223 — 2026-10-09 14:27:46

Source: user_input/follow_ups/202610.md - section 223
Summary: 场页拆为总纲 + 好场的构成 + 覆盖。

Auto-updated:
- 共用 pipeline — filming-scene-anatomy.md（新）、filming-coverage.md（由场页拆出）、filming-scenes.md（总纲）、story-structure.md（「场」行）。
- workflow_catalog.json — 1.2.3.1、1.2.3.2；片种 adapts 改指覆盖页。
- 术语表 — 覆盖、长镜头位置，场的注释。

Validation: workflow_catalog --check（241 源）、check_canon、sync_agent_skills、后端全局工作流 34 项（1 项 symlink 跳过）、前端全量 99 项、生产构建通过。浏览器实测：场总纲显示电影、连续剧的片种适配链接，导航含 1.2.3.1 好场的构成、1.2.3.2 覆盖、1.2.4 片种。同期第二、三份粘贴为覆盖讲义重复件，仅补《惊爆点》一例。

## Follow-up 222 — 2026-10-09 14:25:56

Source: user_input/follow_ups/202610.md - section 222
Summary: 影视改编分共用（镜头、场）与片种（电影、连续剧）。

Auto-updated:
- 共用 pipeline — filming-formats.md、filming-film.md、filming-series.md；filming.md、SKILL.md 指向片种页。
- workflow_catalog.json — 1.2.4 片种与两个子页（formats、adapts），影视改编组说明。
- 审计 `.audit/adhoc_agents/2026-10-09/filming-formats/README.md` — 出处。

Validation: workflow_catalog --check（239 源，含 adapts 小节存在性）、check_canon、sync_agent_skills、后端全局工作流 34 项（1 项 symlink 跳过）、前端全量 99 项、生产构建通过。

## Follow-up 221 — 2026-10-09 14:23:03

Source: user_input/follow_ups/202610.md - section 221
Summary: 商用清理落地：Eleven Music 入口与草稿删除，可灵直连出图停用，OpenAI 与 IndexTTS 有条件可用。

Auto-updated:
- paid_services.md — Dreamina / 即梦保留（用户决定）；Eleven Music、可灵状态；新增 OpenAI 图像与 IndexTTS 行；音乐接口说明改为已删除。
- tools — 删除 gen_music_szzl.py、gen_bgm_sk2.py；workflow_catalog.json 撤下并 --fix。
- 剧资产 — 删除魔兽世界 music/drafts（回执与 mp3 哈希存审计）。
- 管理应用 — actor__route 两个出图接口 403；ActorPoolGenerator 可灵选项停用、提示改 Dreamina；ActorGrid 按钮说明；新增 tests/test_actor_kling_blocked.py。

Validation: check_canon、workflow_catalog --check（236 源，补登记 indextts_dub.py）、后端 actor/global/workflow/boot 60 项（1 项 symlink 跳过，含新增 Kling 拦截测试）、tsc、前端全量 99 项、生产构建通过。

## Follow-up 220 — 2026-10-09 13:57:32

Source: user_input/follow_ups/202610.md - section 220
Summary: 商业用途闸门：条款不允许或不明确的工具不用；逐工具结论入 paid_services.md。

Auto-updated:
- paid_services.md — 「商业用途（全局必经）」表与规则。
- CONVENTIONS.md — 外部服务调用第 1 步核对商业用途。
- 审计 `.audit/adhoc_agents/2026-10-09/commercial-use-terms/README.md` — 条款原文要点与出处。

Validation: check_canon、sync_agent_skills --check。Dreamina / 即梦待用户决定，未改动其调用入口。

## Follow-up 219 — 2026-10-09 13:51:52

Source: user_input/follow_ups/202610.md - section 219
Summary: 1.0 总览（工作流全景 + 术语表），层级高于模块。

Auto-updated:
- `.agents/references/project/ai_video_workflow_map.json` — 新唯一源；SKILL、CONVENTIONS、ai_video_workflow.md 指向。
- tools/workflow_catalog.py — overview 组编号为类别号 .0；工具测试新增。
- 全局工作流 reader — 编号校验允许第二段为 0；后端仓库测试排除总览组的连续性检查。
- workflow_catalog.json — glossary 组改为 overview（1.0），登记工作流全景源。
- UI — WorkflowMapPage、OverviewTabs、lib/workflowMap.ts、路由与导航（总览为分组行，两页带源编号）；术语表页换总览抬头；测试 test/workflow-map.test.tsx 与导航测试更新。
- README — 总览一节。

Validation: workflow_catalog --check（11 组 / 236 源）、工具测试 5 项、sync_agent_skills、check_canon、后端 83 项（1 项 symlink 跳过；wukong_juexing 既有失败与本次无关）、tsc、前端全量 99 项、生产构建通过。浏览器实测：导航 1.0 总览分组无重复 key、两页切换、全景图蛇形布局与点选详情、模块一览表。

## Follow-up 218 — 2026-10-09 13:34:15

Source: user_input/follow_ups/202610.md - section 218
Summary: 三模块扩为六模块，后期三个为占位；出片并入 Prompt 模块。

Auto-updated:
- 共用 pipeline — edit.md、sound.md、delivery.md、prompts-generate.md；prompts.md、filming.md、SKILL.md（description 变更，已重跑 sync）。
- workflow_catalog.json — 新组 1.4–1.6，Prompt 组改名，登记出片页与被引用的 stems.py、grade_match.py；--fix 重排。
- 后端 — PLACEHOLDER_STAGES、STAGE_LABELS、导航标签；tree reader 加占位 stage；测试覆盖。
- UI — StageId、模块卡片待设计标记、剧内占位页；测试改为局部 mock 并新增占位页用例；e2e 标签更新。
- AGENTS、CONVENTIONS、ai_video_workflow.md、README（项目、剧）、术语表所属模块。

Validation: sync_agent_skills 重跑并 --check、workflow_catalog --check（11 组 / 235 源）、check_canon、后端 global/workflow/boot/tree 83 项通过（1 项 symlink 跳过；test_tree_walker_consumer_walk 依赖已在 05d24b4a 删除的 wukong_juexing，既有失败，与本次无关）、tsc、前端全量 96 项、生产构建通过。

## Follow-up 217 — 2026-10-09 12:33:15

Source: user_input/follow_ups/202610.md - section 217
Summary: 术语表（中英定义、关系、时间轴）与 React Flow 可视化；场页加覆盖。

Auto-updated:
- `.agents/references/project/ai_video_glossary.json` — 新唯一源；SKILL、ai_video_workflow.md 指向它。
- 共用 pipeline — filming-scenes.md 加「覆盖」（覆盖谱系、对话场对照、本剧用法）。
- workflow_catalog.json — 新组 1.5 术语表及源数据。
- UI — GlossaryPage / GlossaryGraph / GlossaryTimeline、lib/glossary.ts、路由与导航；依赖 @xyflow/react 12.11.6（精确版本）。
- 测试 — test/glossary.test.tsx（数据完整性、结构结论、三视图交互）。
- README — 术语表一节。

Validation: workflow_catalog --check（8 组 / 229 源）、sync_agent_skills、check_canon、后端 global/workflow/boot 42 项（1 项 symlink 跳过）、tsc、前端全量 95 项（含 glossary 7 项）、生产构建通过。浏览器实测：关系图选中高亮与基数标注、关系类型筛选、三条时间轴、详情栏来源链接；术语源数据页内容未被脱敏误伤。

## Follow-up 216 — 2026-10-09 12:12:00

Source: user_input/follow_ups/202610.md - section 216
Summary: 第二类改名「系统与代码」并分三组，代码与配置迁出 AI Video；影视改编分镜头与场。

Auto-updated:
- workflow_catalog.json — 类别与组、135 份源迁移、新增 filming-scenes.md、镜头总纲改名；--fix 重排编号。
- 共用 pipeline — filming-scenes.md；filming-shots.md 标题改「镜头」；filming.md、prompts.md 链接。
- AGENTS.md、CONVENTIONS.md、ai_video_workflow.md、README、final_specs — 分类名称与说明。
- UI — 备用导航与模块页链接文字；vitest 与 e2e 期望值。

Validation: workflow_catalog --check（7 组 / 228 源）、sync_agent_skills、check_canon、后端 global/workflow/boot 42 项（1 项 symlink 跳过）、tsc、前端全量 88 项、生产构建通过。

## Follow-up 215 — 2026-10-09 12:04:44

Source: user_input/follow_ups/202610.md - section 215
Summary: 镜头设计新增运镜（跟拍）子页，总纲加运镜维度。

Auto-updated:
- 共用 pipeline — 新增 filming-movement.md；filming-shots.md 加运镜维度、选镜顺序与 camera 写法。
- workflow_catalog.json — 1.2.2.6 运镜。
- ai_video_workflow.md — 子页清单。

Validation: workflow_catalog --check、后端全局工作流测试、sync_agent_skills、check_canon。

## Follow-up 214 — 2026-10-08 20:52:32

Source: user_input/follow_ups/202610.md - section 214
Summary: Prompt 编译基础版文档：总纲 + Prompt 结构 + 固定规则，与编译器 v3 一致。

Auto-updated:
- 共用 pipeline — prompts.md 改写为总纲；新增 prompts-structure.md、prompts-rules.md。
- workflow_catalog.json — 1.3.1 改名「Prompt 编译」，子页 1.3.1.1–2。
- ai_video_workflow.md — 记录基础版范围。

Validation: workflow_catalog --check、后端全局工作流测试、sync_agent_skills、check_canon；示例 prompt 由编译器在内存中对 EP1 冷开场编译得到，未写入 prompts.json。

## Follow-up 213 — 2026-10-08 20:37:26

Source: user_input/follow_ups/202610.md - section 213
Summary: 影视改编镜头知识拆为镜头设计总纲与五个子页；旧知识页改为重定向。

Auto-updated:
- 共用 pipeline — 新增 filming-shots / functions / sizes / framing / angles / focus；filming.md 指向镜头设计；删除 ai_video_shot_sizes.md（内容已并入）。
- workflow_catalog.json — 1.2.2 镜头设计及 1.2.2.1–5，生产键顺延为 1.2.3。
- UI — FilmingKnowledgePage 改为重定向；备用导航节点改名并指向新源；模块页链接改名；删除专属样式；e2e 用例改为新导航。
- README、final_specs、ai_video_workflow.md — 同步。

Validation: workflow_catalog --check（224 源）、后端 global/workflow/boot 42 项（1 项 symlink 跳过）、前端全量 88 项、tsc 与生产构建、sync_agent_skills、check_canon 通过。浏览器实测：旧网址重定向到 1.2.2 镜头设计，导航嵌套五个子页，景别页表格正常。e2e 用例已改但本地无 Playwright 配置，未运行。

## Follow-up 212 — 2026-10-08 19:30:21

Source: user_input/follow_ups/202610.md - section 212
Summary: 去掉片种切换器、片种说明行和导航片种标签/变灰；片种适配链接保留并列出全部片种。

Auto-updated:
- UI — GlobalWorkflowContext 不再保存片种选择；导航、Sidebar、样式回到 follow-up 211 前；源页面只保留「片种适配」。
- ai_video_workflow.md、项目 README — 同步说明。

Validation: tsc、前端全量 88 项通过。

## Follow-up 211 — 2026-10-08 19:12:52

Source: user_input/follow_ups/202610.md - section 211
Summary: 故事创作分共用原则与片种（电影、连续剧），UI 加片种标签、切换与适配反向链接。

Auto-updated:
- 共用 pipeline 故事模块文档 — story-formats 改为电影/连续剧对比入口；电影、连续剧页加小节标题；三幕页不再写连续剧专属规则；SKILL 按 workflow.json `format` 读片种页。
- workflow_catalog.json 与 tools/workflow_catalog.py — `formats` 声明、source `formats`/`adapts`；连续剧迁到 1.1.2.2，新登记 1.1.2 片种、1.1.2.1 电影；--check 校验片种与小节引用。
- 全局工作流 reader/DTO/query — 透传 formats 与 adapts。
- UI — 导航片种标签与变灰、源页面片种切换、片种说明、片种适配反向链接、标题锚点。
- ai_video_workflow.md、项目 README — 记录分层与元数据约定。

Validation: workflow_catalog --check（5 组 / 218 源）、tools 目录测试 4 项、后端 global/workflow/boot 42 项（1 项 symlink 跳过）、前端全量 88 项、生产构建、sync_agent_skills --check、check_canon 通过。浏览器实测：切换片种后不适用页变灰、标签显示、片种适配按片种过滤、链接跳到连续剧「三幕放在哪一层」。未改任何剧的 workflow.json。

## Follow-up 197 — 2026-10-05 10:53:08

Source: user_input/follow_ups/202610.md - section 197
Summary: 将Seedance无背景配乐、保留指定对白及自然环境/动作声写入三模块规则和确定性编译。

Auto-updated:
- 共用pipeline、filming/prompts指南、CONVENTIONS与当前制作参考 — 显式声音要求，无对白镜不生成人声，实际音轨出片试听。
- common/episode_workflow与domain编译器 — compiler v3，key后及末尾固定加入声音约束；旧版本待更新。
- 软件/剧README、需求日志、规格和验证 — 同步规则，不恢复legacy BGM，不改历史或当前EP内容。

Validation: 三模块、故事profile、拼接与单镜/整集字幕相关91项测试通过，包含有/无对白、旧版本失效、确定性及字幕兼容。canon与25个skills/50个Claude入口检查通过。当前EP1无镜头/kit，无资料包sync/check范围；没有调用生成服务。审计：`.audit/adhoc_agents/2026-10-05/seedance-no-background-music/`。

## Follow-up 196 — 2026-10-05 10:42:32

Source: user_input/follow_ups/202610.md - section 196
Summary: 删除legacy BGM，解除旧库、情绪预设、cue格式与生成实现对新配乐创作的影响。

Auto-updated:
- 管理应用UI/API/DI、下载导入、启动与导航 — 移除旧音乐库、cue和BGM合成页面及接口，启动不重建目录。
- ai_videos/_bgm、旧集bgm目录及旧带配乐派生视频 — 删除本地legacy产物；媒体索引删除6条旧引用，未调用远端服务。
- 共用pipeline与当前制作参考、README/final_specs/validation — 明确旧机制停用，新的cue流程另行设计；保留独立音乐资产、通用音频技术工具及历史审计。
- specs/development/bgm_library — 规格/访谈/研究/验证标已停用，原需求与历史证据保留。

Validation: 104项后端范围回归、9项静态页面测试、100项全量前端测试、生产构建通过；527项后端测试可正常收集。canon和25个skills/50个Claude入口检查通过。53个删除文件核对无残留；72份历史故事/run文件SHA256未变。浏览器结论与完整审计见 `.audit/adhoc_agents/2026-10-05/retire-legacy-bgm/`。

## Follow-up 195 — 2026-10-05 09:17:23

Source: user_input/follow_ups/202610.md - section 195
Summary: 分离 background 环境资产与剧情 scene，增加集→场→镜头层级，统一 ep1_s1_st1 key。

同步分镜/编译 JSON 契约、稳定编号与数组播放顺序、派生 prompt.txt、侧栏与精确导航、下载唯一 key 路由、定版/拼接/字幕/首尾帧消费者。其他剧仍兼容旧 scenes/shotNN。历史故事与媒体保全，不自动确定 EP1。

Validation: 后端相关回归151项与后续补充44项、工具29项、前端全量99项通过；生产构建及4项浏览器用例通过。新场次浏览器使用模拟 tree/workflow，现有EP1用实际本地数据；没有付费服务调用。canon与25个skills/50个Claude入口同步检查通过。证据：`.audit/adhoc_agents/2026-10-05/scene-background-migration-20261005-091723/`。

## Follow-up 181 — 2026-10-03 09:47:03

Source: user_input/follow_ups/202610.md - section 181
Summary: 四个服务调用文档、先落盘后请求的审计与按集/资产集合查看的 UI。

Auto-updated:
- 共用 `paid_services.md`、CONVENTIONS、pipeline skill — 服务说明、日志归属与调用前必经步骤。
- `tools/service_request.py`、`service_call.py` 与既有生成适配器、Cascadeur 桥、Blender addon — 完整请求与结果关联、脱敏、日志失败阻断、未知提交不重提。
- 管理应用 reader/query/DTO/route、侧栏与请求日志页 — 只读分页审查；普通编辑路径不能覆盖日志。
- final_specs/spec.md、validation/{strategy,acceptance_criteria}.md、user_input/revised_prompt.md — 同步新增需求和局部验证。

边界：不提交付费任务；不补造历史；Dreamina CLI 内部 HTTP 不可逐条观测，外部安装的 addon 必须更新重载才生效。

Validation: 17 个日志/适配器测试、10 个后端/启动测试、2 个前端组件测试、生产/开发两种模式的 2 个浏览器测试通过；生产构建、skill 入口同步与 canon 检查通过。浏览器使用本机 Edge（默认 Playwright 浏览器未安装），tree 与日志数据均为模拟，不产生服务请求。生产包现有 WebAssembly CSP 报错在首页和请求日志页均可复现，作为既有问题记录；本次浏览器检查断言新页面不增加首页基线之外的错误。

Append-only follow-up audit log. Each entry records what the follow-up changed and which downstream artifacts were patched in the same turn.

## Follow-up 112 — 2026-05-24 10:04:44
Source: user_input/follow_ups/112-20260524-100444-kling-actor-429-retry.md
Summary: 修 actor 生成时 Kling `/v1/images/generations` POST 返回 429 Too Many Requests 导致 batch 内整批 slot 阵亡的 bug。Root cause: follow-up 027 引入的 9-worker frontend pool × `generate_batch(count=1)` 内的 face+body 双 Kling submit = 瞬时 18 并发请求超过 Kling 商业端 per-account QPS cap；`KlingProvider._submit` 单次 `raise_for_status()` 抛 `httpx.HTTPStatusError` 冒泡到 `generate_batch except Exception` 写 `http_failed`。Fix 复用 follow-up 018 (pollinations rate-limit retry) 设计：3 retries + [3s, 6s, 12s] backoff + 429 时尊重 `Retry-After`（cap 60s）+ httpx 超时同 backoff 重试 + 其他 HTTP 错误立即 propagate。新增 `_KLING_RETRY_BACKOFFS` / `_KLING_RETRY_AFTER_CAP` 常量 + `_kling_retry_sleep_seconds` / `_kling_call_with_retry` helper，`_submit` 包 POST、`_poll` 包 GET。前端 9-worker 并发保留（018 同款判断：retry-on-server 优于牺牲吞吐）。

Auto-updated:
- `projects/ai_video_management/libs/infrastructure/writers/actor__writer.py` — imports 新增 `from collections.abc import Callable`；常量区新增 `_KLING_RETRY_BACKOFFS = (3.0, 6.0, 12.0)` + `_KLING_RETRY_AFTER_CAP = 60.0`；模块函数新增 `_kling_retry_sleep_seconds(attempt, retry_after_header)` + `_kling_call_with_retry(fn)`；`KlingProvider._submit` 把 `client.post(...) + raise_for_status()` 包成 `_do_post` 闭包并改走 `_kling_call_with_retry(_do_post)`；`KlingProvider._poll` 同款包成 `_do_get` 闭包 + `_kling_call_with_retry(_do_get)`。
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated 2026-05-24 09:58:34 → 2026-05-24 10:04:44；header 摘要描述 429 cascade root cause + retry helper 设计 + smoke 5/5 PASS + 下游 no-change verified 三处 + open question (CONCURRENCY 调节 vs token-bucket)。

No conflicts found in: `libs/application/commands/actor__command.py` (接口契约不变), `apps/api/routes/actor__route.py` (route handler 透传 `GenerateResult.to_payload()`，无 Kling 知识), `apps/ui/src/components/ActorPoolGenerator.tsx` (9-worker pool 保留), `specs/development/ai_video_management/validation/security.md` ("no rate limit" carve-out 是 spec 侧 PUT/regen，本 follow-up 在 Kling 外部依赖边界加 retry 不冲突), `specs/development/ai_video_management/final_specs/spec.md` (Kling render-API 集成在 "Out of scope" 区域，不约束重试行为).

Smoke (ad-hoc local script, .venv/Scripts/python.exe):
- 三档 backoff 默认 `[3.0, 6.0, 12.0]` ✓
- `Retry-After` 数字 `4` → 4.0 ✓；低于 base 的 `1` 回退到 base ✓；非数字 `abc` 回退到 base ✓；负数 `-2` 回退到 base ✓；`120` 被 cap 到 60.0 ✓
- retry-on-429（2 次 429 + 1 次成功，3 attempt）✓
- exhaustion（连续 4 个 429，attempt #4 后 raise）✓
- 500 立即 propagate（1 attempt）✓
- timeout-retry（1 次 ReadTimeout + 1 次成功，2 attempt）✓

Severity: Medium — bug fix for user-facing batch-actor-gen failure mode; backward compatible (无 schema / 无 interface 变化；retry 透明吸收 transient 429 + timeout)。

## Follow-up 110 — 2026-05-23 12:37:01
Source: user_input/follow_ups/110-20260523-123701-add-five-popular-xianxia.md
Summary: 用户要求 (a) resume in-progress novel downloads (恢复 `guangyin_zhiwai` 240/1383 起继续) + workers=2; (b) Assistant 从 sudugu xianxia 排行榜挑 5 部 ongoing/complete 高人气作品补进 catalog。Background task `bxxhdmqun` 已用 `--workers 2` 启动，新增 5 个 entries 后下次启动会自动跑这 5 部。

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated bumped to 2026-05-23 12:37:01；header 摘要描述 5 部新 entries + sudugu IDs + 不强行 restart 当前 background task 的理由。
- `projects/ai_video_management/libs/domain/value_objects/novel__valueobject.py` — 仙侠 section 末尾追加 5 个 `NovelSpec`（`jianlai` 287 / `xian_ni` 410 / `dafeng_dagengren` 405 / `chixin_xuntian` 56 / `dadao_zhengfeng` 435）。注释 `# 仙侠 — added in follow-up 110 (popular ongoing/complete picks from sudugu xianxia ranking)` 与 follow-up 103 的 expanded comment 风格一致。所有 entries 用单一 `_sudugu(...)` source（ttkan 备源 deferred）。
- (Zero changes to `apps/cli/novel_download.py` / `libs/infrastructure/writers/novel__writer.py` — `download_all` 已 iterates `CANONICAL_NOVELS`，新 entries 透传)。

Runtime state:
- Background task `bxxhdmqun` (workers=2) 在恢复 `guangyin_zhiwai` 后继续；新增 5 部不会在当前 task 内被发现（task 启动时已 capture 旧 tuple）。
- 用户下次手动跑 `python -m apps.cli.novel_download --workers 2` 即拉新 5 部下载（resumable 状态机 + 现有 done chapters skip）。
- No forced restart — 当前 task 正常跑完 `guangyin_zhiwai` + 其余 in-progress 仙侠 novels 是较优策略。

Deferred (not in this follow-up):
- ttkan 备源（参考 follow-up 107 multi-source pattern；若 sudugu 抓不下来时再补）。
- 玄幻 / 都市 / 历史 / 科幻 / 言情 catalog 扩充。
- workers 默认值调整（保持 follow-up 106 的 serial-by-default + opt-in `--workers N`）。

Severity: Low — additive catalog entries, no breaking changes, no schema changes.

## Follow-up 109 — 2026-05-21 20:31:17
Source: user_input/follow_ups/109-20260521-203117-cn-ttkan-jitter-end-of-chapter.md

Trigger: user asked whether `xueant-t/novel` (Java fork of `freeok/so-novel`) could help speed up novel downloads. Investigation cloned the upstream `freeok/so-novel` repo, read `bundle/rules/{main,rate-limit,no-search,proxy-required,cloudflare}.json` + `rule-template.json5` + the Java package layout under `src/main/java/com/pcdd/sonovel/`. Reported back with a 3-tier extract plan (quick wins / declarative rule-engine refactor / 3rd-4th fallback hosts). User picked path 1 only — three trivial wins, no architectural commitment. Architectural refactor and new hosts deferred until a 3rd source is actually needed.

### What was taken from so-novel

- **`cn.` subdomain for ttkan** — `bundle/rules/no-search.json` targets `cn.ttkan.co` which serves Simplified Chinese. Follow-up 107 added `ttkan.co` via the `www.` subdomain which serves Traditional Chinese (acknowledged in 107's "Caveats" as a deferred opencc problem). Switching the subdomain dissolves that caveat at the source.
- **`(本章完)` filter regex** — every site rule in `bundle/rules/*.json` lists `chapter.filterTxt: "\\(本章完\\)"`. It's a near-universal Chinese-web-novel end-of-chapter boilerplate marker; my `_extract_paragraphs` was preserving it in body files.
- **1.0–2.0 s random jitter delay** — so-novel's `crawl.minInterval`/`maxInterval` for both sudugu + ttkan converged on `1000`/`2000` ms with random uniform jitter per request. Anti-bot fingerprinting cares about request *cadence*, not just average rate — jitter at the same average is harder to fingerprint than a fixed 0.8 s.

### What was deliberately NOT taken

- **Declarative `SourceRule` dataclass + bs4/selectolax CSS-selector engine.** so-novel's `rule-template.json5` schema (CSS selectors, XPath, `crawl.concurrency`/`minInterval`/`maxInterval`, `chapter.filterTxt`/`filterTag`, `toc`/`chapter.pagination`/`nextPage`) is genuinely better than my hardcoded `_TTKAN_*_RE` + `_INDEX_LIST_RE` regex approach. Held until a 3rd source actually appears.
- **`xbiqugu.la` / `22biqu.com` / `shuhaige.net` as 3rd/4th fallback hosts.** Each would need either new `_fetch_index_via_*` + `_fetch_chapter_via_*` pairs (deepens the per-host pattern) or the refactor above. Bundled with the refactor.
- **`@js:` post-processing rules.** ~3 sites in `main.json` embed JavaScript snippets (base64 decode, paragraph reordering). Python equivalent is mini-racer / pyjsdom — heavy for narrow use.
- **Cloudflare and proxy-required tier hosts** (`69shuba.com`, `quanben5.com`, `xhytd.com`, etc.). Would need `curl_cffi` for TLS fingerprint spoofing or actual proxies. Not pursued.
- **The Legado scaffolding from follow-up 108** (`libs/infrastructure/readers/legado__reader.py` + `sources/ttkan_co.json`). Stays unwired and untouched — 109 is a different direction (surgical patches to existing helpers, not a rule-engine swap).
- **opencc 繁→简 conversion** of pre-migration Traditional Chinese body fragments. Still deferred per 107.

### Code changes

1. **`libs/domain/value_objects/novel__valueobject.py`** — `_ttkan(source_slug)` factory returns `NovelSource("cn.ttkan.co", source_slug)` (was `"ttkan.co"`). Single-line change. All 5 ttkan-bearing entries (`fanren_xiuxian_zhuan`, `guangyin_zhiwai`, `wanmei_shijie`, `ze_tian_ji`, `lingjing_xingzhe`) flip together.

2. **`libs/infrastructure/writers/novel__writer.py`**:
   - Module docstring rate-limit line `0.8 s` → `1.0–2.0 s random jitter (follow-up 109)`.
   - Added `import random`.
   - Constant `_INTER_REQUEST_DELAY = 0.8` replaced with `_INTER_REQUEST_DELAY_MIN = 1.0` + `_INTER_REQUEST_DELAY_MAX = 2.0`.
   - New module-level `_END_OF_CHAPTER_MARKER_RE = re.compile(r"\(本章完\)")`.
   - `NovelDownloader.__init__` signature: `delay_seconds: float` → `delay_min_seconds: float, delay_max_seconds: float`. Stored as `self._delay_min` / `self._delay_max`.
   - `_http_get` computes `required = random.uniform(self._delay_min, self._delay_max)` and sleeps for `required - elapsed` instead of the old fixed `self._delay - elapsed`.
   - `_download_in_isolated_worker` plumbs both new delays to per-worker `NovelDownloader` instances.
   - `_extract_paragraphs` strips the end-of-chapter marker after entity decode and before the empty-paragraph drop, so a paragraph that contained only the marker is removed entirely.
   - `_fetch_index_via_ttkan` URL templates drop the `www.` prefix: `https://www.{src.host}/...` → `https://{src.host}/...`. `src.host` now carries `cn.` already.
   - `_fetch_chapter_index_for_source` host comparison `if src.host == "ttkan.co"` → `if src.host == "cn.ttkan.co"`.
   - `_fetch_chapter_full` host comparison `if host == "ttkan.co"` → `if host == "cn.ttkan.co"`. `_host_of_url` regex `https?://(?:www\.)?([^/]+)` does NOT strip `cn.` (only `www.`), so chapter URLs of shape `https://cn.ttkan.co/...` parse to host `cn.ttkan.co` correctly.
   - `download_all` docstring updated to reflect the new per-worker rate (~3.3 req/s aggregate at 5 workers, was ~6 req/s).
   - `_download_in_isolated_worker` docstring expanded with the rate-justification line.

3. **CLI (`apps/cli/novel_download.py`)** — no change. Uses default delays.

4. **Application layer / frontend / API routes / container** — no change. `NovelSource` and `NovelSpec` schemas unchanged; compat properties `source_host`/`source_id` still return `sources[0].host`/`source_id` byte-identical to before from the caller's perspective.

### Migration semantics on next launch

For the 5 ttkan-bearing novels, existing `_meta.json` files carry `active_source_host="ttkan.co"`. New spec exposes `cn.ttkan.co` → `_ensure_index` evaluates `meta.active_source_host != active.host` to True → re-fetches ttkan index from the new `cn.` subdomain → builds new chapter list with `cn.ttkan.co` URLs → for each new chapter looks up the old chapter at the same `idx` and preserves `done` / `hash` / `error` (last only if `not prev.done`). Already-downloaded Traditional Chinese chapter content in the body `.md` files stays verbatim — only un-done chapters get the Simplified URL going forward, so the body file is mixed-script at the migration boundary. Sudugu-only novels (`active_source_host="sudugu.org"`) are unaffected since host is unchanged.

### Verification

- **Static / import smoke (5/5 PASS)**: 5 ttkan sources resolve to `cn.ttkan.co`; `_END_OF_CHAPTER_MARKER_RE.sub('', 'final.(本章完)').strip() == 'final.'`; constants `_INTER_REQUEST_DELAY_MIN=1.0` / `_MAX=2.0`; `NovelDownloader(delay_min_seconds=0.5, delay_max_seconds=1.5)` constructs and stores both; `find_novel('fanren_xiuxian_zhuan').sources` returns `[NovelSource('sudugu.org', '128'), NovelSource('cn.ttkan.co', 'fanrenxiuxianchuan-wangyu')]` in order.
- **Live HTTP probe** against `https://cn.ttkan.co/novel/chapters/fanrenxiuxianchuan-wangyu`: HTTP 200; final URL is `cn.ttkan.co` (no redirect to `www.`); first paragraph of chapter 1 reads "二愣子睁大着双眼，直直望着茅草和烂泥糊成的黑屋顶..." (fully Simplified — `着` not `著`, `烂` not `爛`, `仓` not `倉`, etc.); 0/8 Traditional char hits, 5/8 Simplified char hits on a sample of common 简↔繁 pairs (`这国时间个学发说` vs `這國時間個學發說`); 2453 chapter links parse with existing `_TTKAN_CHAPTER_LINK_RE` (same count as follow-up 107's `www.ttkan.co` index — index shape byte-identical). First chapter link `/novel/pagea/fanrenxiuxianchuan-wangyu_1.html` confirms the chapter URL pattern is unchanged.
- **No filesystem mutation this turn**: existing `_meta.json` files untouched. Migration triggers automatically on the next `python -m apps.cli.novel_download` invocation.

### Auto-updated

- `user_input/revised_prompt.md` — `**Last regenerated:**` header bumped from 108 to 109; the 108 entry demoted to `**Prior bump:**` chain.
- `changelog.md` — this entry.

### No conflicts found in

- `interview/qa.md`, `findings/*.md`, `final_specs/spec.md`, `validation/*.md` — none reference `ttkan.co`, `0.8 s` delay, or specific `(本章完)` boilerplate handling.

## Follow-up 107 — 2026-05-21 00:11:30
Source: user_input/follow_ups/107-20260521-001130-multi-source-fallback-ttkan-co.md

Trigger: user picked "1 + 3" from the recovery menu — wait for the sudugu.org IP block to expire AND add multi-source fallback. The block in follow-up 106 exposed a structural weakness (single source per novel); multi-source is the architectural fix.

### Probing summary

9 candidate alt-sites tried; one verified usable: **ttkan.co**. Others returned 403 / connection-reset / DNS-fail (69shuba, biquge.tw, ddyueshu, biquge88, biqugesf, biqu5200, biquge.info, biquge365, bqg5). ttkan.co confirmed:
- Has 5 of the popular novels via slug guessing (fanren_xiuxian_zhuan, guangyin_zhiwai, wanmei_shijie, ze_tian_ji, lingjing_xingzhe).
- Chapter index served on a single page (no pagination — simpler than sudugu).
- Chapter body in `<div class="content">` with `<p>` paragraphs — same shape as sudugu.
- Content is Traditional Chinese (sudugu was Simplified). Body files will end up mixed for novels that source-switch; user can run opencc later if uniform script is needed.

### Design

- New `NovelSource(host, source_id)` frozen dataclass in domain VO.
- `NovelSpec.sources: tuple[NovelSource, ...]` replaces single `source_host` + `source_id` fields. Compat properties (`spec.source_host`, `spec.source_id`) return `sources[0]` so all callers (queries, mappers, DTOs, frontend) stay byte-identical.
- `NovelMeta` gains `active_source_host` + `active_source_id` fields. Empty until first successful index fetch. JSON `from_json` falls back to `source_host` / `source_id` for legacy meta files (zero migration noise).
- 5 novels updated to multi-source: `fanren_xiuxian_zhuan` (sudugu→ttkan), `guangyin_zhiwai`, `wanmei_shijie`, `ze_tian_ji`, `lingjing_xingzhe`. The other 34 stay sudugu-only — extending the manifest requires manual ttkan-slug discovery per novel.

### Infrastructure dispatch

Writer rewritten with per-host scrapers:
- `_fetch_index_via_sudugu(src)` — paginated index (existing logic, factored out).
- `_fetch_index_via_ttkan(src)` — single-page index, anchor pattern `<a href="/novel/pagea/{slug}_{N}.html">第N章 标题</a>`.
- `_fetch_chapter_via_sudugu(chapter, host)` — chapter with `下一页` pagination (existing logic).
- `_fetch_chapter_via_ttkan(chapter)` — single chapter page, content in `<div class="content">`.
- `_fetch_chapter_index(spec)` iterates `spec.sources`, returns first success; dispatcher uses `src.host` to pick scraper.
- `_fetch_chapter_full(spec, chapter)` dispatches on the URL's host (parsed via static `_host_of_url`), so chapter URLs from different sources route to the right fetcher even if a meta carries mixed URLs (it shouldn't normally — `_ensure_index` rewrites all chapter URLs on source switch).

### Source switch — done flags preserved by idx

When `_ensure_index` detects `meta.active_source_host != active.host` (e.g. existing meta says sudugu but sudugu is now blocked, falling through to ttkan), it:
1. Indexes the *new* active source.
2. Builds a new chapter list with the new source's URLs.
3. For each new chapter, looks up the old chapter at the same `idx` and copies `done` / `hash` / `error` (the last only if `not prev.done`).
4. Replaces `meta.chapters` and writes meta.

Verified live on a copy of `xianxia/fanren_xiuxian_zhuan/_meta.json` (501 chapters done from sudugu): post-migration meta has 2453 chapters (ttkan count, vs sudugu's 2512), `done count == 501` preserved, all URLs rewritten to ttkan format, `active_source` populated. ✓

### Caveats acknowledged

- Chapter count differs between sources (sudugu 2512 vs ttkan 2453 for fanren). After source switch, the last ~59 sudugu-only chapters become unreachable. Acceptable: the bulk of the novel transfers cleanly. User can manually re-add them later if sudugu unblocks.
- Traditional vs Simplified Chinese: source-switched body files will have mixed scripts at the boundary. Out of scope for this turn (opencc conversion deferred).
- Auto-detect-and-switch mid-novel still not implemented — switch only happens at `_ensure_index` time (i.e. next launch). Acceptable: chapter-fetch failures already mark `error` in meta and stop further attempts for that chapter; next launch re-indexes and probably picks a working source.

### Changes

1. **Modified Python files (2)**:
   - `libs/domain/value_objects/novel__valueobject.py` — `NovelSource` dataclass; `NovelSpec.sources` schema + compat properties; manifest updated (5 novels gain ttkan as 2nd source).
   - `libs/infrastructure/writers/novel__writer.py` — `NovelMeta` gains `active_source_*` fields; new per-host fetcher methods (`_fetch_index_via_*`, `_fetch_chapter_via_*`); `_ensure_index` detects source change + migrates chapter URLs preserving `done`-by-idx; new patterns `_TTKAN_CHAPTER_LINK_RE` + `_TTKAN_CONTENT_BLOCK_RE`; new dispatcher `_host_of_url`.
2. **No code change**: application layer (queries / mappers / DTOs), frontend, API routes, container — all unchanged. The new fields exist behind the existing surface.
3. **No filesystem change** this turn: existing `xianxia/fanren_xiuxian_zhuan/_meta.json` is untouched; the source migration will trigger automatically the next time the downloader launches and finds sudugu still blocked.

### Verification

- `pytest tests/test_boot_smoke.py tests/test_tree_walker_consumer_walk.py::test_tree_sections_order tests/test_tree_walker_consumer_walk.py::test_novels_section_walks_repo_novels_dir tests/test_api_security_three_shapes.py::test_get_tree_unguarded` → 10/10 passing ✓
- `_fetch_chapter_index(spec)` on fanren_xiuxian_zhuan: sudugu fails (302→google→parse fail), falls through to ttkan, returns 2453 chapters, active=`ttkan.co/fanrenxiuxianchuan-wangyu` ✓
- `_fetch_chapter_full` on chapter 1 via ttkan: 350-char body extracted in Traditional Chinese ✓
- Source-switch migration on copy of real fanren meta: 501 done flags preserved, URLs rewritten to ttkan, total chapters 2512→2453, active_source populated ✓

### Scope deferred

- Mid-novel source switch (currently only at `_ensure_index` time).
- Search-driven ttkan slug discovery for the other 34 novels.
- Multi-site fallback beyond ttkan (other candidates currently hostile/down).
- opencc conversion for source-switched novels.
- 302→google.com circuit-breaker in `_http_get` (better error reporting, not a correctness fix).

## Follow-up 106 — 2026-05-20 23:57:18
Source: user_input/follow_ups/106-20260520-235718-sudugu-ip-block-revert-to-serial-default.md

Trigger: within ~10 s of launching the 5-worker parallel downloader from follow-up 105, every chapter request started returning **HTTP 302 → https://www.google.com/**. Verified the block with 3 different User-Agents (Chrome / Firefox / curl) from the same client IP — all 3 got the same 302. Sudugu.org's edge fired a per-IP anti-bot rule.

User had explicitly accepted this risk in 105 ("可能封 IP" was in the choice prompt); this follow-up captures the consequence + the immediate mitigation.

### Changes

1. **Modified Python file**:
   - `apps/cli/novel_download.py` — default `workers` reverted from 5 → 1. Three lines: `Usage:` docstring, the comment line above the default, the `workers = N` initializer. Parallel-mode code path (`download_all`'s ThreadPoolExecutor body + `_download_in_isolated_worker` from 105) stays intact; user can opt back into parallel via `--workers 3` once the block clears.
2. **No filesystem cleanup** — every chapter the parallel workers attempted is `done=False` with an `error` field set; the resume loop picks them up automatically on next launch. `xianxia/fanren_xiuxian_zhuan/` checkpoint preserved at 501.
3. **Background job**: parallel downloader killed; no relaunch this turn (waiting for the block to clear).

### Verification

- 3 separate UA probes (Chrome 120, Firefox 120, curl/8) to `sudugu.org/128/` and `sudugu.org/128/10643.html` — all 4 return 302 to google.com. Block is per-IP, not per-UA.
- `apps/cli/novel_download.py` `--workers` flag still parses; `--workers 3` (or higher) still wires into `download_all(max_workers=3)`. Parallel path is dormant, not deleted.

### What surfaced as a missing defense

The misleading error chain was: 302 → google.com → httpx followed redirect → 200 with google's HTML → `<div class="con">` regex missed → `DownloadFailed: content block not found at <chapter URL>`. The chapter URL in the error is the *original* requested URL, not the *final* response URL, which made the message confusing. Future improvement (deferred): `_http_get` should check `response.url.host == source_host` and raise a `SourceBlocked` error early instead of letting parsing fail downstream.

### User-facing trade-offs

- Sidebar `Novels` section will stay empty for longer than originally hoped — the 105 parallel-run wasted ~10 s of wall-clock and traded that for a multi-minute-to-multi-hour IP block.
- Once the block lifts (likely 15-60 min, possibly longer; CDN edge rules typically have short TTLs), `python -m apps.cli.novel_download` will resume `fanren_xiuxian_zhuan` from chapter 502, single-threaded, polite-rate.

### Scope deferred

- 302-detect-and-halt in `_http_get` (better error reporting for the next time we get blocked).
- Multi-source fallback (route around a blocked source).
- VPN/proxy integration.
- Auto-back-off across CLI launches (detect the block, sleep, retry).

## Follow-up 105 — 2026-05-20 23:51:17
Source: user_input/follow_ups/105-20260520-235117-parallel-downloader-thread-pool.md

Trigger: user picked "2 + 3" from a speedup menu: option 2 = parallel downloads (accepting higher request rate to sudugu.org), option 3 = keep existing fanren progress alive. After follow-up 104's strict-serial design, the wall-clock estimate for the 39-novel manifest was ~9 hours; the user wanted faster.

### Design

- `download_all` switched from serial loop to `ThreadPoolExecutor(max_workers=5)`. Each future runs `_download_in_isolated_worker(spec)` which creates a **fresh `NovelDownloader` per call** with its own `httpx.Client` + its own `_last_request_at` clock. This is critical: sharing the existing instance would have serialized workers on the shared rate-limit mutex, defeating the parallelism.
- Per-worker 0.8 s polite delay still applies, so each individual stream is polite; but with 5 workers the aggregate request rate to sudugu.org peaks around ~6 req/s. User explicitly accepted this risk.
- `download(slug)` (the single-novel path used by `NovelCommand.download(slug)`) is unchanged — still synchronous, still one client, still one rate clock. Parallel behavior only kicks in via `download_all`.
- Results are sorted back into canonical (`CANONICAL_NOVELS`) order before `_write_index_md` writes the markdown index, so `_index.md` reads predictably regardless of completion-order interleaving.
- Dead `_stub_results_for_remaining` helper from follow-up 104 removed (no longer needed — `_write_index_md` runs once at the end of `download_all`).
- CLI gains an optional `--workers N` flag (default 5) so the user can tune up/down without code edits.

### Resume contract preserved

Each `novels/{cat}/{slug}/` directory is owned by exactly one worker for the duration of that novel's download — no two threads touch the same `_meta.json`. The `_load_or_init_meta` → `_ensure_index` → per-chapter `_write_meta` chain stays unchanged. `xianxia/fanren_xiuxian_zhuan/` at checkpoint 501 was picked up by the parallel runner and resumed from chapter 502.

### Changes

1. **Modified Python files (2)**:
   - `libs/infrastructure/writers/novel__writer.py`:
     - Imports added: `ThreadPoolExecutor`, `as_completed` (from `concurrent.futures`), `Lock` (from `threading`).
     - `download_all` body replaced with thread-pool runner; new `_download_in_isolated_worker(spec, on_progress)` helper; new `_reorder_to_canonical(results)` helper.
     - `_stub_results_for_remaining` removed (dead code from follow-up 104).
   - `apps/cli/novel_download.py`:
     - `--workers N` / `--workers=N` flag parsing.
     - Banner now reads `downloading all canonical novels (parallel, workers={n})`.
2. **Background job**: serial downloader killed at fanren=501/2512; parallel downloader relaunched with 5 workers. Verified: 5 novels in flight (fanren_xiuxian_zhuan, guangyin_zhiwai, jie_jian, meiqian_xiu_shenme_xian, xuanjian_xianzu) — all xianxia, all resuming from `_meta.json` checkpoints.

### Verification

- `pytest tests/test_boot_smoke.py tests/test_tree_walker_consumer_walk.py::test_tree_sections_order tests/test_tree_walker_consumer_walk.py::test_novels_section_walks_repo_novels_dir tests/test_api_security_three_shapes.py::test_get_tree_unguarded` → 10/10 passing ✓
- `inspect.signature(NovelDownloader.download_all)` returns `(self, on_progress, max_workers)` ✓
- 5 worker folders observed on disk within ~8 s of launch — confirms concurrent activity.
- Fanren resume monitor armed; will fire when chapter 502 appears in log.

### Trade-offs (the user explicitly accepted)

- Aggregate request rate ~6 req/s → some risk that sudugu.org rate-limits or temp-blocks the IP. Mitigation: existing exponential backoff in `_http_get` (retries on 429 / 5xx, up to 3 attempts with 1.5^attempt backoff).
- CPU/memory: 5 simultaneous httpx clients = 5 TCP connections + 5 SSL contexts. Negligible on a desktop.
- Order of completion is non-deterministic; the sidebar's `complete-only` filter (from 104) hides this — novels just appear in arrival order as they finish.

### Scope deferred

- Cross-source / per-IP global rate limit (would force serial across workers).
- Adaptive worker count (e.g. drop to 2 if 429s arrive).
- async-IO refactor (would let us reach the polite-rate ceiling without OS threads, but ROI low at this scale).

## Follow-up 104 — 2026-05-20 23:34:36
Source: user_input/follow_ups/104-20260520-233436-novels-serial-mode-complete-only-sidebar.md

Trigger: user — "每一部小説為社麽只有第一章，我要完整的小説所有章節，如果只有一張，那就直接刪掉，我只要有完整章節的小説".

User correcting follow-up 103's round-robin design: they want each novel fully downloaded (every chapter `done=True`) before any other novel starts, and the sidebar should surface only completed novels. Round-robin's 1-chapter stubs are visual noise to be deleted.

Asked clarifying question about `xianxia/fanren_xiuxian_zhuan/`'s 348-chapter checkpoint; user opted to preserve + continue it.

### Three changes

1. **`download_all` reverted to strict serial**:
   - Phase 1 / Phase 2 two-phase shape from 103 removed.
   - New body: `for spec in CANONICAL_NOVELS: download(spec.slug)`. Each novel completes before the next starts.
   - `download(slug)`, `_ensure_index`, `_download_one_chapter`, `_NovelState` from 103 all kept — only `download_all`'s top-level loop changed.
   - Added `_stub_results_for_remaining(last_done)` helper so `_index.md` continues to list every canonical novel between iterations (with 0/0 placeholders for not-yet-touched ones).

2. **Tree filter — complete-only**:
   - `libs/infrastructure/readers/tree__reader.py::_novels_section` now reads each `novels/{cat}/{slug}/_meta.json` and skips folders where `complete != True`.
   - New helper `_novel_is_complete(novel_dir)` does the JSON read defensively (returns False on missing/corrupt).
   - Category folders with zero complete children are also hidden (handled by existing "if not novel_nodes: continue" guard).
   - Net effect: sidebar `Novels` section is empty until a novel actually finishes; in-progress novels stay on disk for resume but invisible.

3. **One-time cleanup — delete round-robin stubs**:
   - 38 novel folders deleted (all the 5-7 chapter stubs Phase 2 of 103 had produced before the user redirected).
   - Preserved per user clarification: `xianxia/fanren_xiuxian_zhuan/` at 355/2512 chapters.
   - Empty category folders (`dushi/`, `kehuan/`, `lishi/`, `xuanhuan/`, `yanqing/`) also removed; only `xianxia/` remains.

### Verification

- `pytest tests/test_boot_smoke.py tests/test_tree_walker_consumer_walk.py::test_tree_sections_order tests/test_tree_walker_consumer_walk.py::test_novels_section_walks_repo_novels_dir tests/test_api_security_three_shapes.py::test_get_tree_unguarded` → 10/10 passing ✓
- `GET /api/tree`: `Novels` children count = 0 (fanren incomplete, filter active) ✓.
- Downloader relaunched; `xianxia/fanren_xiuxian_zhuan/_meta.json` re-loaded at chapter 355, resumed serially from chapter 356.
- Background monitor armed to fire on first "fanren_xiuxian_zhuan] 356" log line; confirms serial resume.

### Changes

1. **Modified Python files (2)**:
   - `libs/infrastructure/writers/novel__writer.py` — `download_all` body replaced with serial loop + `_stub_results_for_remaining` helper.
   - `libs/infrastructure/readers/tree__reader.py` — `_novel_is_complete` predicate, filter applied inside `_novels_section`, `json` import added.
2. **Filesystem cleanup**:
   - Deleted 38 novel folders across 5 categories (all with `chapters_done <= 7 AND complete == False`).
   - Removed 5 now-empty category folders.
   - Preserved: `novels/xianxia/fanren_xiuxian_zhuan/` (355 chapters).
3. **Background job**: serial downloader running; will complete `fanren_xiuxian_zhuan` (~30 min for remaining 2157 chapters at 0.8 s/req), then proceed to `guangyin_zhiwai`, then through the rest of `CANONICAL_NOVELS` in order. Each novel pops into the sidebar at the moment its `complete: true` flips.

### Trade-offs the user accepted

- Empty `Novels` section in the sidebar until the first novel finishes (~30 minutes). Explicitly chosen via "我只要有完整章節的小説".
- Deep-narrow visibility (one fully-readable novel at a time) instead of broad-shallow (39 partial novels). Aligned with the user's reading-focused intent.
- The downloader sequence is now strict-fixed in `CANONICAL_NOVELS` order; no priority queue. Manifest already puts all 21 xianxia entries first, so 仙侠 will be fully completed before 玄幻 / 都市 / 历史 / 科幻 / 言情 start.

### Scope deferred

- Visible "currently downloading" indicator (e.g. progress badge above the empty Novels section). Could be added if the empty-sidebar UX feels disorienting.
- Tree filter relaxation (e.g. show novels where `complete OR chapters_done > 100`) — keeping the strict filter per literal user directive.
- Concurrent downloads — explicitly rejected; user wants serial.

## Follow-up 103 — 2026-05-20 22:44:06
Source: user_input/follow_ups/103-20260520-224406-more-xianxia-index-first-round-robin.md

Trigger: user — "I can only see 1 凡人修仙傳，please help me download more novels, 仙俠題材爲主".

The blocker was UX: 凡人修仙传's 2512 chapters at 0.8 s/req took ~33 min before the *second* novel even started under serial `download_all`. Only one xianxia novel appeared in the sidebar during that window despite 27 others being queued.

### Two changes

1. **Add 11 more xianxia novels** (manifest 28 → 39; xianxia 10 → 21). All probed against sudugu.org index pages; title + author + first-page chapter count verified before write. New entries: 苟在妖武乱世修仙 / 从箭术开始修行 / 诸天道祖，从遮天开始 / 苟在修仙界吞噬成圣 / 长生修仙：从薅妖兽天赋开始 / 长生：筑基成功后，外挂才开启 / 西游：从拜师太乙救苦天尊开始 / 泼刀行 / 戏神！ / 青葫剑仙 / 从送子鲤鱼到天庭仙官. These are sudugu.org's xianxia category page-1 entries not already in the manifest.

2. **`download_all` refactored to index-first + round-robin**:
   - Phase 1 (index pass): for every spec, fetch chapter index, write `_meta.json` + body header. All 39 novel folders appear within ~1 min of launch (single-threaded, 0.8 s polite rate).
   - Phase 2 (round-robin chapter pass): cycle through every novel that still has undone chapters, downloading one chapter per cycle. Broad-shallow visible progress beats deep-narrow invisible progress.
   - Rate-limit stays global (single `httpx.Client`, single `_last_request_at`), so the source sees the same 0.8 s/req pace it saw before — not 39× polite-rate.
   - Resume contract preserved: `_meta.json[chapters][i].done` is the only checkpoint. Re-running picks up exactly where it left off in either phase. xianxia/fanren_xiuxian_zhuan/'s 348-chapter checkpoint at restart time was honored; download resumed from chapter 349.

### Code shape

- New `_NovelState` dataclass for `(spec, meta, meta_path, body_path)` — keeps the round-robin loop one-line per iteration.
- New `_ensure_index(spec)` helper extracted from the head of the old `download(slug)`.
- New `_download_one_chapter(state, chapter, on_progress)` helper extracted from the body of the old chapter loop.
- `download(slug)` rewritten on top of the new helpers — public signature + semantics unchanged.
- `download_all` body completely replaced (no surgical edits) — clean two-phase shape.

### Changes

1. **Modified Python files (2)**:
   - `libs/domain/value_objects/novel__valueobject.py` — 11 new xianxia entries appended to `CANONICAL_NOVELS`.
   - `libs/infrastructure/writers/novel__writer.py` — `download_all` two-phase rewrite + helpers + `_NovelState` dataclass.
2. **Background job**: downloader killed at xianxia/fanren_xiuxian_zhuan 348/2512, refactor applied, downloader relaunched. Resume confirmed.

### Verification

- `pytest tests/test_boot_smoke.py tests/test_tree_walker_consumer_walk.py::test_tree_sections_order tests/test_tree_walker_consumer_walk.py::test_novels_section_walks_repo_novels_dir tests/test_api_security_three_shapes.py::test_get_tree_unguarded` → 10/10 passing ✓
- Index pass: 10 novels indexed within ~30 s of restart (background monitor confirmed); 39 expected once Phase 1 completes.
- Manifest count + categories: `len(CANONICAL_NOVELS) == 39`, xianxia count 21, all 6 categories represented.

### Scope deferred

- Parallel/concurrent HTTP — single-threaded round-robin meets the visibility goal; concurrent would need per-source rate-limit bookkeeping.
- Cross-category priority logic — manifest order already puts all 21 xianxia entries first, so they naturally enter Phase 2 ahead of other genres.
- Auto-discovery from sudugu.org rankings — manifest stays hand-curated.

## Follow-up 102 — 2026-05-20 21:56:38
Source: user_input/follow_ups/102-20260520-215638-novels-categorize-and-chinese-display.md

Trigger: user — "幫我下載更多的小説，在UI上名字要顯示中文，下載的小説要按題材分類， 比如仙俠類".

Three compounded asks: (1) expand the novel manifest, (2) display Chinese titles in the sidebar (not pinyin slugs), (3) group novels by genre under category folders.

### Design

- `NovelSpec` gains `category: str` (slug, ASCII) + `category_zh: str` (Chinese label). New helper `categories()` returns the unique (slug, zh) pairs in canonical order.
- `CANONICAL_NOVELS` expanded **10 → 28** entries spread across 6 categories:
  - **仙侠 (xianxia, 10)**: 凡人修仙传 / 光阴之外 / 玄鉴仙族 / 没钱修什么仙？ / 借剑 / 苟在两界修仙 / 我的模拟长生路 / 谁让他修仙的！ / 山河稷 / 阵问长生 (unchanged from 101).
  - **玄幻 (xuanhuan, 5)**: 诡秘之主 / 完美世界 / 择天记 / 普罗之主 / 青山.
  - **都市 (dushi, 4)**: 我不是戏神 / 深空彼岸 / 国民法医 / 捞尸人.
  - **历史 (lishi, 3)**: 状元郎 / 晋末长剑 / 明朝败家子.
  - **科幻 (kehuan, 4)**: 吞噬星空 / 黎明之剑 / 异度旅社 / 灵境行者.
  - **言情 (yanqing, 2)**: 我在惊悚游戏里封神 / 灯花笑.
  - All 18 new source_ids verified against sudugu.org index pages (title + author + first-page chapter count probed before the manifest was finalized).
- Filesystem layout migrated from flat `novels/{slug}/` to grouped `novels/{category}/{slug}/`. Existing in-flight `novels/fanren_xiuxian_zhuan/` (100 chapters done at time of migration) was moved to `novels/xianxia/fanren_xiuxian_zhuan/`; `_meta.json` got two new fields (`category`, `category_zh`) backfilled in place; download resumed from chapter 101 (confirmed in log) — zero re-downloads.
- `TreeReader._novels_section` rewritten as a category-aware two-level walker. Category folders + novel folders emit a `display_name` field carrying the Chinese label (仙侠 / 凡人修仙传); other intermediate folders + leaf files keep the existing shape.
- React Sidebar (`Sidebar.tsx`) renders `node.display_name || node.name` — one-token change in the label expression. Type added to `TreeNode` in `apps/ui/src/types.ts`.
- `NovelDownloader._write_index_md` rewritten to group rows by category — one `## {category_zh}` section per genre with a status table inside.
- `NovelQuery.list()` walks two levels (`novels/{cat}/{slug}/_meta.json`).
- DTOs (`NovelStatusQdto`, `NovelDownloadResultCdto`) + mapper + `NovelMeta` + `NovelDownloadResult` all gain `category` + `category_zh` fields. `NovelMeta.from_json` accepts legacy meta files without those fields (defaults to xianxia/仙侠).

### Changes

1. **Modified Python files (7)**:
   - `libs/domain/value_objects/novel__valueobject.py` — `NovelSpec` schema + manifest 10 → 28 + `categories()` helper.
   - `libs/infrastructure/writers/novel__writer.py` — `{category}/{slug}/` write path, category fields on `NovelMeta` + `NovelDownloadResult`, `_write_index_md` grouped by category.
   - `libs/application/dtos/novel__dto.py` — category fields on both Qdto + Cdto.
   - `libs/application/mappers/novel__mapper.py` — propagate category fields.
   - `libs/application/queries/novel__query.py` — two-level walk.
   - `libs/infrastructure/readers/tree__reader.py` — `_novels_section` rewritten with category awareness + `display_name` emission; imports `CANONICAL_NOVELS` + `categories()`.
2. **Modified frontend files (2)**:
   - `apps/ui/src/types.ts` — `display_name?: string` on `TreeNode`.
   - `apps/ui/src/components/Sidebar.tsx` — render `display_name || name`.
3. **Filesystem migration**: `novels/fanren_xiuxian_zhuan/` → `novels/xianxia/fanren_xiuxian_zhuan/`; `_meta.json` patched with `category` + `category_zh`.

### Verification

- `pytest tests/test_boot_smoke.py tests/test_tree_walker_consumer_walk.py::test_tree_sections_order tests/test_tree_walker_consumer_walk.py::test_novels_section_walks_repo_novels_dir tests/test_api_security_three_shapes.py::test_get_tree_unguarded` → 10/10 passing ✓
- `GET /api/tree` `children[name=="Novels"]` now returns `[{name: "xianxia", display_name: "仙侠", type: "directory", children: [{name: "fanren_xiuxian_zhuan", display_name: "凡人修仙传", ...}]}]` ✓ (verified via TestClient smoke).
- `GET /api/novels` returns 1 item: `xianxia/fanren_xiuxian_zhuan` with 106/2512 chapters done, category fields populated ✓.
- Background downloader restarted; resumed at chapter 101 from the 100-chapter checkpoint — no re-downloads.
- Manifest count verified: `len(CANONICAL_NOVELS) == 28`; `categories()` returns 6 entries in canonical order.

### Scope deferred

- Renaming `{slug}.md` files to use Chinese — file names stay pinyin per ASCII-paths convention.
- Sidebar grouping of `ai_videos/` by sub-type (orthogonal change; novels-only here).
- Auto-discover novels from sudugu.org rankings rather than the hand-curated manifest.
- Adding more entries to lightly-populated categories (历史: 3, 言情: 2). Architecture supports adding more without code changes.

## Follow-up 101 — 2026-05-20 20:53:02
Source: user_input/follow_ups/101-20260520-205302-novels-section-and-downloader.md

Trigger: user — "帮我把这几部小说完整dwonload下来，在ai_video_management里加一个新的栏目，用来让我看所有下载好的小说，并且把现在research里的内容全部删掉".

Three bundled changes:
1. **Delete `research/` top-level** — 9 curated xianxia-drama md files + `xianxia_storylines/` folder + `research/` root removed. Recoverable via `git checkout HEAD -- research/`.
2. **Replace Research section with Novels section** in the webapp tree. `_ALLOWED_TOP_LEVEL` admit-list dropped `"research"`, added `"novels"`; `TreeReader` renamed `_research_section` → `_novels_section`; section label "Research" → "Novels". Frontend Sidebar auto-renders new section name; no React change needed.
3. **Add novel-downloader pipeline** (DDD + CQRS per CLAUDE.md project rules):
   - Domain: `libs/domain/value_objects/novel__valueobject.py` (`NovelSpec` + `CANONICAL_NOVELS` tuple of 10) + `libs/domain/errors/novel__error.py` (4 named errors).
   - Infrastructure: `libs/infrastructure/errors/novel__error.py` + `libs/infrastructure/writers/novel__writer.py` (`NovelDownloader` with sudugu.org HTML scraper, paginated chapter follow, atomic `_meta.json`, resume-from-checkpoint, 0.8 s rate limit, exponential backoff on 5xx/429, max 3 retries).
   - Application: 4 files — `libs/application/dtos/novel__dto.py` (Qdto+Cdto), `mappers/novel__mapper.py`, `commands/novel__command.py` (`.download(slug)` + `.download_all()` re-raises infra errors as domain errors), `queries/novel__query.py` (reads `_meta.json` files into status payloads).
   - API: `apps/api/routes/novel__route.py` — read-only `GET /api/novels`; download deliberately CLI-only to prevent browser clients from spawning multi-hour scrapes. Route mounted in `routes/__init__.py`.
   - CLI: `apps/cli/__init__.py` + `apps/cli/novel_download.py` — runnable via `python -m apps.cli.novel_download` (all novels) or `python -m apps.cli.novel_download <slug>` (single).
   - Container: `novels_root` Singleton + `novel_downloader` Singleton + `novel_command`/`novel_query` Factories wired into `apps/api/container.py`.

Per-novel folder shape: `novels/{slug}/{slug}.md` (concatenated readable markdown, appended chapter-by-chapter) + `novels/{slug}/_meta.json` (chapter manifest with done/hash flags, `complete` invariant — true IFF every chapter is done) + `novels/_index.md` (auto-regenerated status table).

Canonical novel manifest (10 xianxia novels, sudugu.org as v1 source):
凡人修仙传 / 光阴之外 / 玄鉴仙族 / 没钱修什么仙？ / 借剑 / 苟在两界修仙 / 我的模拟长生路 / 谁让他修仙的！ / 山河稷 / 阵问长生.

Honest scale note: combined ~5000-10000 chapters at 0.8 s polite rate = 70-130 minutes of network I/O minimum (likely longer with retries). Download is launched in background at end of this turn; CLI is resumable — re-running picks up from the last gap. The "no partial downloads" constraint is enforced as a `_meta.json.complete` invariant (only flips true at 100% chapter coverage).

### Changes

1. **Deleted**: `research/` (full folder).
2. **NEW Python files (8 application/domain/infra)** + 1 route + 2 CLI files:
   - `libs/domain/value_objects/novel__valueobject.py`
   - `libs/domain/errors/novel__error.py`
   - `libs/infrastructure/errors/novel__error.py`
   - `libs/infrastructure/writers/novel__writer.py`
   - `libs/application/dtos/novel__dto.py`
   - `libs/application/mappers/novel__mapper.py`
   - `libs/application/commands/novel__command.py`
   - `libs/application/queries/novel__query.py`
   - `apps/api/routes/novel__route.py`
   - `apps/cli/__init__.py`
   - `apps/cli/novel_download.py`
3. **Modified Python files**:
   - `libs/common/exposed_tree.py` — admit-list, renamed `research_dirs()` → `novel_dirs()`.
   - `libs/common/safe_resolve.py` — admit-list.
   - `libs/infrastructure/readers/tree__reader.py` — renamed `_research_section` → `_novels_section`, label "Research" → "Novels".
   - `apps/api/routes/__init__.py` — include `_novel_router`.
   - `apps/api/container.py` — `novels_root`/`novel_downloader` Singletons + `novel_command`/`novel_query` Factories.
4. **Test updates (3 files)**:
   - `tests/test_boot_smoke.py` — section list `["AI Videos", "Research"]` → `["AI Videos", "Novels"]`.
   - `tests/test_tree_walker_consumer_walk.py` — section list assertion; renamed `test_research_section_walks_repo_research_dir` → `test_novels_section_walks_repo_novels_dir`.
   - `tests/test_api_security_three_shapes.py` — section list assertion.
5. **NEW empty dir**: `novels/.gitkeep`.

### Verification

- `python -m pytest tests/test_boot_smoke.py tests/test_tree_walker_consumer_walk.py::test_tree_sections_order tests/test_tree_walker_consumer_walk.py::test_novels_section_walks_repo_novels_dir tests/test_api_security_three_shapes.py::test_get_tree_unguarded` → 10/10 passing ✓
- Full suite: 5 pre-existing `wukong_juexing`-fixture failures unchanged (project not present in repo); zero regressions introduced by 101.
- `GET /api/tree` returns `children: [{name: "AI Videos"}, {name: "Novels"}]` ✓ (verified via TestClient smoke).
- `GET /api/novels` returns 200 with `{"items": []}` when no novels yet downloaded ✓.
- Sudugu.org index page probe (book 128 / 凡人修仙传): chapter index regex matches, content `<div class="con">` extraction works, paginated `下一页` link followed ✓.

### Scope deferred to follow-up

- Multi-source fallback per book (v1 = sudugu.org only).
- Pagination/raise of FileReader's 1 MiB `MAX_FILE_BYTES` cap for novel `.md` files (some will be 5-20 MB; user will hit this when reading; quick fix is to raise the cap for the novels/ tree or add `/api/novels/read`).
- POST `/api/novels/download` endpoint (CLI-only for now).
- Search/chapter-jump UI inside a novel (v1 = scroll the single .md).

### Number collision note

The previous turn filed this follow-up as 096-20260520-205302; existing follow-ups already had a `096-20260518-224047-...` (character-ref 7s locked-framing) so the new file was renumbered to **101** in the current turn. The earlier 096 file's changelog entry (line ~165) is unchanged; this 101 entry is the canonical record for the novels-section + downloader work.

## Follow-up 099 — 2026-05-19 20:22:33
Source: user_input/follow_ups/099-20260519-202233-character-ref-v11-simplified-prompt.md

Trigger: user, after rendering v10.2 character mp4s: "the camera did not move as you intended in the charactor prompt, I think kling got confused, you need to tell it in a more simple way and only once in the prompt. currently the it shart to turn around to side view at only about 5s. ... yes, the video does not have a backview in it, I think it start to move around 4~5s so the last frame in the video is still side view. Please update the prompt now".

Diagnosis: v10.2's prompt had the camera motion path described in 4 different fields with different vocabularies — 镜头 line (5-phase enumeration), 动作 5 timed beats (each repeating phase description), 节奏 line (repeating 5-phase + 3 statics + 2 motion bridges), 负向 line (14 items with qualifier paragraphs like `不要 motion 跨越目标角度 (1s motion bridge 必须精确终止在 90° (t=3s)...)`). Model averages across the redundant descriptions and under-commits to motion. Result: motion delayed to ~5s in rendered output.

Fix: rule #12.5 v10.2 → v11 — same 5-phase schedule, same `CANONICAL_VIEWS` timestamps, but motion described ONCE only (in 动作 timed beats field) using plain Chinese. **No code change** — value object constants unchanged.

### v11 prompt field consolidation

| Field | v10.2 | v11 |
|---|---|---|
| 镜头 | 5-phase enumeration with motion path + framing all mixed, "motion bridge"/"锁定机位"/"locked-framing" jargon | Framing + lens specs ONLY — no motion path |
| 动作 | 5 beats each repeating "锁定机位 X medium-full" / "motion bridge 缓慢顺时针 orbit X°→Y°" | 5 beats in plain Chinese — single source of truth for motion |
| 节奏 | "锁定 framing 5-phase 单 take, 3 static landings (0-2s / 3-4s / 5-7s) + 2 motion bridges (2-3s / 4-5s 各 1s)" — REPEATS motion path | "单 take 7s, 角色站立不动只说话, 镜头按 动作 timed beats 旋转 + 停顿" — minimal |
| 负向 | 14 items with qualifier paragraphs | 10 simple bans, no qualifier paragraphs |

Plain Chinese examples replacing jargon:
- "锁定机位 正面 medium-full" → "镜头正面拍角色 medium-full"
- "motion bridge 缓慢顺时针 orbit 0° → 90° (1s motion bridge, no dolly, no zoom, 终止在精确 90° = 左侧身)" → "镜头围绕角色顺时针绕 90° 到角色左侧身"
- "锁定机位 左侧身 90° medium-full (1s static lock — 镜头完全不动 ...)" → "镜头停在左侧身角度不动"
- 锁定机位 jargon removed entirely — model interprets "锁定" as "全程不要动" which conflicts with subsequent motion beats.

### Changes (3 source files + 12 audit/character files)

1. **`.claude/agent_refs/project/ai_video.md` rule #12.5 v10.2 → v11** — cross-cutting rule patch:
   - Active spec section rewritten: 「为什么 7s 5-phase single-take with simplified plain-Chinese prompt (rule #12.5 v11)」 replaces 「为什么 7s locked-framing 5-phase single-take with static landings (rule #12.5 v10.2)」 with diagnosis of v10.2's empirical failure (model averaging across 4-field redundancy) + v11's field-consolidation design.
   - v10.2 demoted to archive with explicit 「为什么 v10.2 verbose multi-field prompt 不再生效」 paragraph documenting the user's empirical observation (motion delayed to ~5s under v10.2 vs spec 2s).
   - File-note line, h1 heading, prompt-block title, 镜头 line, 动作 6-line block, 台词 enumeration, 光线 line, 节奏 line, 负向 line, table heading, table 3 用途 columns, 抽帧时间戳 callout, 设计原则 section, locked-fields section, 文件结构 sibling-file comment — all rewritten for v11 plain-Chinese simplified form.
   - Footer attribution: appended v11 rev paragraph with diagnosis + design rationale + retreat paths (v12 = shift schedule earlier breaking 0-2s truncate-compat, v13 = multi-clip).
2. **`projects/ai_video_management/libs/domain/value_objects/character_video__valueobject.py`** — **no change** (CANONICAL_VIEWS constants stay `(1.0, 3.5, 6.0)` — v11 keeps v10.2's static-landing schedule + timestamps).
3. **10 character md files** (`ai_videos/mozun_chongsheng/characters/c{1..10}_*/c{N}_*.md`) patched via two-script sequence:
   - `C:/Users/light/AppData/Local/Temp/patch_chars_v11.py` — 12 substitutions per file (10 fixed-string + 2 regex). Covered: 文件说明 line / h1 / table heading / 3 table 用途 rows / 场景 line / 镜头 line / 节奏 line / 负向 v10.2-block → v11-block / 动作 6-line block (regex preserving character name + 标志台词 #1/#2 via 3 named capture groups) / 台词 5-line enumeration block (regex preserving same character-specific content).
   - `C:/Users/light/AppData/Local/Temp/patch_chars_v11_fix.py` — corrective patch for 2 patterns the first script missed: title line (used different wording in files vs the rule template, so regex didn't match) + 光线 line (no `**轮廓光 + key 在 orbit 全程保持稳定**` tail in files). Title applied to all 10; 光线 applied to 7 (3 characters without character-specific aura segment kept v10.2 wording — cosmetic, non-load-bearing).
   - All 10 confirmed at v11, zero v10.2 motion-jargon markers remaining (sanity-checked: `5-phase locked-framing single-take` / `motion bridge 缓慢顺时针` / `锁定机位 左侧身 90° medium-full` / `motion bridge 段速度 ≤ 90°/s` / `motion 跨越目标角度` / `(reference 上传上限 v10.2)` — all zero).
4. **`specs/development/ai_video_management/user_input/revised_prompt.md`** — header bump 099.
5. **`specs/development/ai_video_management/changelog.md`** — 本条目.

### Verification

- Python: `python -c "from libs.domain.value_objects.character_video__valueobject import CANONICAL_VIEWS; print(...)"` still returns `[(1.0, 'front'), (3.5, 'side'), (6.0, 'back')]` ✓ (no code change in 099).
- Spot-check c1_沧冥.md:
  - Title line at v11: `沧冥 · 魔尊本相 — 角色 reference 7s 单 take` ✓
  - 镜头 line: framing/lens only, no motion path ✓
  - 动作: 5 plain-Chinese beats, motion described ONCE ✓ (preserves character name "沧冥" in beat 2-3s, preserves 标志台词 #1 "当年你们怎么对我，今日我便十倍奉还" + #2 "本尊从不解释，只清算" in beat 5-7s)
  - 节奏: one short sentence ✓
  - 负向: 10 simple bans, no qualifier paragraphs ✓
  - Character bible (lines 1-78) untouched ✓
  - 渲染样式: character-specific style adders preserved (cinematic + 4K HDR + ... + 真实皮肤微瑕) ✓

### Risks acknowledged in the spec

1. **Model may still under-commit to motion despite simpler prompt.** If v11 also has motion delayed beyond ~3s, the issue is a fundamental model bias toward static front-facing content (not prompt redundancy). Retreat paths:
   - v12: shift schedule earlier — 0-1s static front + 1-3s motion + 3-4s static side + 4-5s motion + 5-7s static back. Breaks 0-2s truncate-compat byte-identical contract; `CANONICAL_VIEWS` side would change 3.5 → 3.5 (unchanged), front 1.0 → 0.5 (mid 0-1s static front instead of mid 0-2s), back 6.0 unchanged.
   - v13 multi-clip: render front / side / back as 3 separate 2-3s clips, concatenate at file-system level. Most expensive, most bulletproof — each clip is a static shot, no motion required.
2. **Bare-bones negatives may let unwanted defaults slip through.** v10.2 had explicit `不要 motion 跨越目标角度` preventing the model from rotating past 180°. v11 drops this. If the model over-rotates (e.g., 270° instead of 180°), retreat is to add back ONE qualifier (`不要 镜头超过 180°`) without re-inflating the entire negatives section.

### Sibling mozun_chongsheng follow-up 028

Pending in same turn (post this entry): `specs/ai_video/mozun_chongsheng/user_input/follow_ups/028-…` documenting the v10.2 → v11 ripple already applied to the 10 character md files via the patch scripts; mozun_chongsheng 027 (v10.2 patch) marked SUPERSEDED at top; mozun_chongsheng revised_prompt + changelog bumped.

No conflicts found in: `interview/qa.md` / `findings/dossier.md` / `final_specs/spec.md` / `validation/strategy.md` (none reference character ref prompt text), `apps/api/routes/character_video__route.py` (route unchanged), `apps/api/container.py` (DI graph unchanged), backend `CharacterViewExtractor` (writer unchanged), frontend Reader.tsx + SiblingMedia.tsx (UI unchanged from 097 state).

## Follow-up 098 — 2026-05-19 00:06:05
Source: user_input/follow_ups/098-20260519-000605-character-ref-v10.2-static-landings.md

Trigger: user, after rendering first v10 character mp4s + clicking 🖼 — "the side is still almost front, the back picture actually shows side ... the video does not have a backview in it, I think it start to move around 4~5s so the last frame in the video is still side view. Please update the prompt now".

Diagnosis: video model under-rotates v10's single 4s continuous orbit (~22°/s, ~half spec speed) with apparent motion-start delay to t≈4-5s. Spec math `(t-2)×45°/s = angle` is correct but the rendered video doesn't follow linearly. Root cause is structural: video models don't honor timed-beat *speed* instructions for "slow continuous motion".

Fix: rule #12.5 v10 → v10.2 — replace single 4s continuous orbit with **3 static landings + 2 short motion bridges**. Each angle pick now lands at a guaranteed-static moment. The angle contract changes from "time × speed" to "explicit landing angle hold".

### v10.2 5-phase camera path

| Phase | Time | Camera | Pick |
|---|---|---|---|
| Static front | 0-2s | locked, medium-full | front @ t=1.0s |
| Motion bridge | 2-3s | orbit 0° → 90° (1s) | — |
| Static side | 3-4s | locked at 90°, medium-full | **side @ t=3.5s** |
| Motion bridge | 4-5s | orbit 90° → 180° (1s) | — |
| Static back | 5-7s | locked at 180°, medium-full, settle | back @ t=6.0s |

### Changes (3 source files + 12 audit/character files)

1. **`.claude/agent_refs/project/ai_video.md` rule #12.5 v10 → v10.2** — cross-cutting rule patch:
   - Active spec section rewritten: 「为什么 7s locked-framing 5-phase single-take with static landings (rule #12.5 v10.2)」 replaces 「为什么 7s locked-framing single-take (rule #12.5 v10)」 with full diagnosis of v10's empirical under-rotation + design rationale for the 5-phase architecture.
   - v10 demoted to archive with explicit 「为什么 v10 的 4s 连续 orbit 不再生效」 paragraph.
   - File schema header line: `7s locked-framing single continuous take + 0-2s 一/二 lock + 180° orbit` → `7s locked-framing 5-phase single-take + 0-2s 一/二 lock + static landings at 0°/90°/180°`.
   - Prompt body code block rewritten: 3-phase → 5-phase schedule; timed beats split into 5 beats (0-1s/1-2s/2-3s/3-4s/4-5s/5-7s — slot 4 covers static-side hold + motion-to-back transition); negatives bumped from 13 items to 14 items (drop `不要 mid-shot freeze` which conflicts with v10.2's explicit mid-shot statics, add `不要 motion 跨越目标角度` + `不要 静态段内继续微调机位` + modify quals for motion speed/cut/blur).
   - 设计原则 section rewritten for v10.2 (5-phase + bookended motion + 3-static-landings architecture); footnote about why v10's "time × speed" contract failed empirically.
   - Locked-fields list updated: 节奏 = "锁定 framing 5-phase 单 take, 3 static landings + 2 motion bridges"; 镜头 = 5-phase template; negatives count 13 → 14.
   - Footer attribution: appended v10.2 rev paragraph with diagnosis, design pivot rationale, retreat paths (v10.3 / v10.4 / v11+ multi-clip), and reference to the value-object code change.
2. **`projects/ai_video_management/libs/domain/value_objects/character_video__valueobject.py`** — code change:
   - `CANONICAL_VIEWS` tuple: `(front 1.0, side 4.0, back 6.0)` → `(front 1.0, side 3.5, back 6.0)`. Front unchanged; side moves 4.0 → 3.5 (mid 3-4s static side; was in motion segment in v10); back unchanged (still 6.0s but now reliably lands in static 5-7s window).
   - Module docstring rewritten to reference v10.2's 5-phase camera path and derive each timestamp from a static-landing window (not from `(t-2)*45°/s` arithmetic).
3. **`projects/ai_video_management/apps/ui/` (no change)** — the 🖼 button + path-gate + Cdto / mapper / endpoint wiring all driven by `CANONICAL_VIEWS` and unchanged. v10.2 propagates purely through the value-object constant + the cross-cutting rule.
4. **10 character md files** under `ai_videos/mozun_chongsheng/characters/c{1..10}_*/c{N}_*.md` — patched via two one-shot Python scripts:
   - `C:/Users/light/AppData/Local/Temp/patch_chars_v10_2.py` — 13 fixed-string + 4 regex substitutions per file (17/file). Updated: 文件说明 line / h1 heading / 镜头 line / 动作 heading / 节奏 line / 负向 line / table heading / 3 table 用途 rows / 3 enumeration line tweaks / prompt-block title (regex preserving NAME · ROLE) / beat 2-3s wording (regex preserving character name).
   - `C:/Users/light/AppData/Local/Temp/patch_chars_v10_2_fix.py` — 1 multi-line regex per file. Split v10's combined 3-5s + 5-7s beat pair (which I had collapsed from v9's 3-line structure during v8 → v10 patching) into v10.2's 3-line structure (3-4s static side + 4-5s motion bridge + 5-7s static back), preserving 标志台词 #1 and #2 via two capture groups. The first script's regex assumed v10 had 3 motion-beat lines; reality was 2; corrective script fixed it.
   - All 10 confirmed at v10.2, zero v10 markers remaining (sanity-checked: no `single continuous take + 0-2s 一/二 lock + 180° orbit` / no `3 阶段连续运动` / no `(reference 上传上限 v10)` / no `side t=4.0s` / no `over orbit 0-90°` / no `3-5s: 镜头继续缓慢 orbit, 45° → 135°` / no `5-7s: 镜头继续缓慢 orbit 135° → 180°`).
5. **`specs/development/ai_video_management/user_input/revised_prompt.md`** — header bump 098.
6. **`specs/development/ai_video_management/changelog.md`** — 本条目.

### Verification

- TypeScript: no changes to .ts files in 098 (frontend unchanged).
- Python: `python -c "from libs.domain.value_objects.character_video__valueobject import CANONICAL_VIEWS; print(...)"` returns `[(1.0, 'front'), (3.5, 'side'), (6.0, 'back')]` ✓.
- Spot-check c1_沧冥.md: 5 distinct timed beats (0-1s / 1-2s / 2-3s / 3-4s / 4-5s / 5-7s) ✓; static side hold at 3-4s with 标志台词 #1 起声 ✓; motion bridge at 4-5s with 标志台词 #1 续声 + 落声 ✓; static back lock at 5-7s with 标志台词 #2 + 自然定格收尾 ✓; character bible (lines 1-78) untouched.

### Risks acknowledged in the spec

1. **Kling validator may flag v10.2's mid-shot static landings as "stop-and-go".** Hypothesis: bookended motion segments with 0 velocity at landing boundaries are categorically different from v6 whip-pans (720°/s continuous spin). If v10 passed validator, v10.2 should pass since motion total time is shorter (2s × 2 bridges vs v10's continuous 4s). Retreat paths:
   - v10.3: drop one motion bridge — 0-2s front + 2-3s motion + 3-7s side hold (4s). Loses back angle; extract degrades to front + side reliable.
   - v10.4: drop both bridges — 7s static front = v8 + v10.2 negatives. Loses side + back; extract degrades to front-only.
   - v11+ multi-clip: render 3 separate 2-3s clips and concatenate at file-system level. Most expensive, most bulletproof.

2. **Pre-v10.2 mp4s already rendered (the v10 batch just rendered this morning) are invalidated for the extract pipeline.** v10 sources extracted with new (1.0, 3.5, 6.0) timestamps would: front OK (same mid-static), side land at v10's motion-segment mid (improvement over t=4.0s but still in-motion), back land at v10's static back (= v10's settle = actually OK since v10's 6-7s segment was static). User re-renders character mp4s with v10.2 prompt to get clean 3-still extraction.

### Sibling mozun_chongsheng follow-up 027

Pending in same turn (post this entry): `specs/ai_video/mozun_chongsheng/user_input/follow_ups/027-…` documenting the v10 → v10.2 ripple already applied to the 10 character md files via the patch scripts; mozun_chongsheng 026 (v10 patch) marked SUPERSEDED at top; mozun_chongsheng revised_prompt + changelog bumped.

No conflicts found in: `interview/qa.md` / `findings/dossier.md` / `final_specs/spec.md` / `validation/strategy.md` (none reference character ref schedule timing), `apps/api/routes/character_video__route.py` (route unchanged), `apps/api/container.py` (DI graph unchanged), backend `CharacterViewExtractor` (writer unchanged — consumes `CANONICAL_VIEWS` as opaque tuple).

## Follow-up 097 — 2026-05-18 23:57:49
Source: user_input/follow_ups/097-20260518-235749-extract-views-button-on-direct-mp4-page.md

Trigger: user — "make the button appear on each mp4 page please". Discovered when the user navigated directly to a v10 character mp4 in the file tree and couldn't see the 🖼 "提取三视图+音频" button — the button existed only on per-tile thumbnails inside the SiblingMedia panel (which renders below md / shot-pair / image-ref files), so reaching it required first opening the character `.md` file and scrolling past the rendered markdown.

Fix: frontend-only dual-placement parity. The 🎞 "Extract Frames" button already had this dual placement from follow-up 062 (one copy in SiblingMedia tiles + one copy in the direct-video toolbar inside Reader). Follow-up 093 wired the new 🖼 button only to SiblingMedia tiles. 097 mirrors the 🎞 pattern so 🖼 also appears in the direct-video toolbar.

### Changes (2 source files + 2 audit files)

1. **`projects/ai_video_management/apps/ui/src/components/SiblingMedia.tsx`** — single-line change: `function isCharacterVideoPath` → `export function isCharacterVideoPath`. Promotes the path-shape gate from module-private to named export so Reader.tsx can import it without duplicating the regex. No behavior change in SiblingMedia itself.
2. **`projects/ai_video_management/apps/ui/src/components/Reader.tsx`** — additive changes:
   - Imports: `extractCharacterViews` added to the api import block; `isCharacterVideoPath` added to the SiblingMedia import.
   - State: `const [extractingViews, setExtractingViews] = useState<boolean>(false);` parallel to existing `extracting` state.
   - Handler: new `onExtractCharacterViewsClick` useCallback — parallels `onExtractFramesClick` line-for-line. Calls `extractCharacterViews(path)`, derives `okCount = result.views.length + (result.audio ? 1 : 0)` + `failCount = result.failures.length`, announces toast (`Extracted N views + audio from ${name} → views/` on full success, `Extracted N from ${name} (M failed)` on partial, `Extract views failed: ${kind}` on exception), triggers `onSaved()` to refresh tree so the new `views/` subfolder appears.
   - Derived values: `mediaActionsBusy` extended to `archiving || deleting || extracting || extractingViews` so all 4 mutually-blocking actions disable each other; new `viewsExtractLabel = extractingViews ? "⏳ 提取中…" : "🖼 提取三视图+音频"` (byte-identical Chinese wording to SiblingMedia's tile button); new `showViewsBtn = isVideo && !isArchivedFile && !isDeletedFile && isCharacterVideoPath(path)` combining all 4 gate conditions.
   - Render: new `{showViewsBtn ? <button … /> : null}` block placed between the existing 🎞 Extract Frames button and the 📦 Archive button inside the `<div className="reader-media-actions">` block (lines 265-285 in the direct-video-view branch). Same className convention as the SiblingMedia counterpart (`sibling-media-views-btn` → `reader-media-views-btn` — naming parallels the 🎞 button's `sibling-media-extract-btn` → `reader-media-extract-btn` split, even though no CSS rules exist for either reader-* class today — preserves the prefix scheme so future CSS work can target both contexts independently).
   - Tooltip text: `"提取三视图 (front / side / back) + 音频 (.mp3) 到 ./views/ — 适用于 v10 character turntable (7s locked-framing + 180° slow orbit)"`. References v10 since the rule was bumped v9 → v10 by the prior follow-up 096. **The SiblingMedia tile button's tooltip still says v9** (stale post-096); not bundled here to keep the 097 diff focused on the dual-placement parity. Separate cleanup follow-up if desired.
3. **`specs/development/ai_video_management/user_input/revised_prompt.md`** — header bump 097 with full code-change rationale + tooltip-staleness acknowledgment.
4. **`specs/development/ai_video_management/changelog.md`** — 本条目.

### Verification

- TypeScript check (`npx tsc --noEmit` from `apps/ui/`): no errors in touched files. Two pre-existing errors in `vite.config.ts` (`Cannot find module 'path'` + `Cannot find name '__dirname'`) — unrelated, present on the prior commit too.
- No runtime test executed — pure additive UI change with no behavioral risk to existing flows (the new button gate is strictly additive; SiblingMedia tile behavior unchanged; api.ts wire-up unchanged; backend untouched). Manual smoke deferred to user: open a character mp4 directly, confirm 🖼 button appears, click it, confirm toast + views/ subfolder appears alongside the existing extract behavior.

### Out of scope

- No backend changes (route shape / Cdto / mapper / value-object / writer / domain-error all byte-identical to post-096 state).
- No SiblingMedia tile changes beyond the single export promotion (button behavior identical, gate logic identical, no tooltip update).
- No new CSS for `.reader-media-views-btn` (deferred — current CSS for `.reader-media-extract-btn` etc. is also absent today; both rely on inherited button styling).
- No keyboard shortcut for the new button (deferred — 🎞 also lacks a shortcut).
- No batch-extract-all-character-mp4s feature at the character-folder level (deferred per 093 "out of scope").

No conflicts found in: `interview/qa.md` (no UI button content), `findings/dossier.md` (no UI button content), `final_specs/spec.md` (no per-button render rules), `validation/strategy.md` (no UI parity check), `apps/api/routes/character_video__route.py` (route unchanged), `apps/api/container.py` (DI graph unchanged), backend `CharacterViewExtractor` (writer unchanged).

## Follow-up 096 — 2026-05-18 22:40:47
Source: user_input/follow_ups/096-20260518-224047-character-ref-7s-locked-framing-3view-extract.md

Trigger: user — 「在生成 character 视频之后, 我需要能可靠抽出 4 样东西 — 全身正面（要能看清脸）/ 全身侧面 / 全身背面 + 一段音频。7s 的视频 prompt 你帮我设计成抽这 4 样东西最容易的形态」.

Re-designs character ref turntable as 7s locked-framing single-take, bottom-up around the extract-3-views + audio pipeline introduced by follow-up 093. Supersedes v9 (15s slow-push-in + slow-orbit + reverse-dolly, follow-up 092) which had a structural mismatch with the extract pipeline: v9's dolly-in and reverse-dolly vary head-size-in-frame across the take, so the 3 angle picks land at inconsistent framings (front pick at wide, side at head-1/3-frame mid-pull-back, back near-wide mid-pull-back), making them unusable as a coherent 3-view character sheet.

### Design decision — locked medium-full framing throughout

User picked (via clarifying question this turn): "locked medium-full framing throughout" over "mixed framing with dedicated face MCU". The trade-off:
- **Picked**: 3 extracted stills at IDENTICAL framing (head ~1/5 frame, full body, toe-safe), face still recognizable (~360-400px tall at 9:16 1080p), suitable as image-to-video reference.
- **Rejected**: dedicated face close-up window (v9's 2-5s dolly to MCU) — but at the cost of inconsistent 3-still framings that defeat the extract pipeline's purpose.

### Schedule (3-phase camera path)

| Phase | Time | Camera | Framing throughout |
|---|---|---|---|
| Static front lock | 0-2s | 锁定机位 正面, no motion | medium-full ~40mm, head ~1/5 frame, head-to-toe visible |
| Slow ccw 180° orbit | 2-6s | 顺时针 45°/s × 4s, locked distance, no dolly, no zoom | identical medium-full — only angle changes |
| Static back lock | 6-7s | 锁定机位 背面, no motion | identical medium-full, character's back to camera |

Extract-ready timestamps (algebraic image of the 3-phase schedule):
- `front` at t=1.0s (mid 0-2s static intro)
- `side` at t=4.0s ((4.0-2.0) × 45°/s = exactly 90° left-side)
- `back` at t=6.0s ((6.0-2.0) × 45°/s = exactly 180° back, coincides with orbit-end + back-lock-start)
- `audio` = full 7s mp3

### Dialogue retimed (5 slots, same structure as v8/v9)

| # | 台词 | 时段 | Camera state |
|---|---|---|---|
| 1 | 一 | 0-1s | static front lock |
| 2 | 二 | 1-2s | static front lock (must finish by 2.0s) |
| 3 | 三, 我是 {角色名} | 2-3s | orbit start, 0° → 45° |
| 4 | {标志台词 #1} | 3-5s | orbit 45° → 135° (through 90° at t=4.0s) |
| 5 | {标志台词 #2} | 5-7s | orbit 135° → 180° + back-lock settle |

### Changes (3 source files + 2 audit files)

1. **`.claude/agent_refs/project/ai_video.md` rule #12.5 v9 → v10** — cross-cutting rule patch:
   - Active spec section rewritten: 「为什么 7s locked-framing single-take (rule #12.5 v10)」 replaces 「为什么 15s slow-push-in + slow-orbit single-take (rule #12.5 v9)」 with full rationale for the reversal.
   - v9 demoted to archive with explicit 「为什么 v9 的 15s mixed-framing single-take 不再生效」 paragraph documenting the extract-pipeline mismatch.
   - 2s truncate-compat section updated: v8 / v9 / v10 共同契约 (content byte-identical: 静态 + 正面 + 全身 + 一/二; framing in v10 fractionally tighter wide ~35mm → medium-full ~40mm).
   - File schema header line: `15s slow-push-in + slow-orbit single continuous take + 0-2s 一/二 lock` → `7s locked-framing single continuous take + 0-2s 一/二 lock + 180° orbit`.
   - File 用法 line: `≤ 15s 硬上限 (reference 上传约束 per rule #12.5 v9)` → `≤ 7s (rule #12.5 v10 时长)` + explicit 抽帧契约 callout (front t=1.0s / side t=4.0s / back t=6.0s).
   - Prompt body code block rewritten: 5-phase → 3-phase schedule; timed beats retimed; framing field locked at medium-full throughout; negatives bumped from 11 items to 13 items (added no-dolly / no-zoom / no-framing-change bans, dropped v9's reverse-dolly-allowed carve-out).
   - 5-row dialogue table retimed: slot 3 (2-5s → 2-3s), slot 4 (5-10s → 3-5s), slot 5 (10-15s → 5-7s).
   - New 「抽帧时间戳契约」 callout under the dialogue table, citing the CANONICAL_VIEWS constants in the value object and the algebraic derivation from camera path.
   - 设计原则 section rewritten for v10: 3-phase template + locked-framing + 180° orbit; v9-specific bullets (dolly-in face MCU, reverse-dolly hidden in orbit, 360° orbit) all replaced with v10-specific bullets (no-dolly / no-zoom contract, 180° suffices via bilateral symmetry, framing locked for extract pipeline).
   - Locked-fields list updated: 时长 = 7s; 节奏 = 锁定 framing 单方向慢速 orbit 7s 单 take; negatives count 11 → 13; 镜头 = 3-阶段 locked-framing template.
   - Footer attribution: appended v10 rev paragraph with full design rationale, supersedes note for v9, retreat paths (v10.1 / v10.2), and reference to the value-object code change.
2. **`projects/ai_video_management/libs/domain/value_objects/character_video__valueobject.py`** — code change:
   - `CANONICAL_VIEWS` tuple: `(front 1.0, side 7.0, back 9.0)` → `(front 1.0, side 4.0, back 6.0)`.
   - Module docstring updated: references v10's 3-phase camera path instead of v9's 5-phase; explains the algebraic derivation of new timestamps; notes that all 3 picks share IDENTICAL medium-full framing because v10 forbids dolly / zoom.
   - No other code change. The extract route, the `CharacterViewExtractor` class, the Cdto / mapper / command wiring, and the frontend button all work unchanged — they consume `CANONICAL_VIEWS` as a tuple, so changing the timestamps is sufficient.
3. **`specs/development/ai_video_management/user_input/revised_prompt.md`** — header bump 096 with full v10 design rationale + risk acknowledgment + sibling-ripple deferral note.
4. **`specs/development/ai_video_management/changelog.md`** — 本条目.
5. **`specs/development/ai_video_management/user_input/follow_ups/096-…`** — follow-up draft itself.

### Risks acknowledged in the spec

1. **Kling validator may still reject v10 uploads.** Same hypothesis as v9: slow continuous single-direction motion passes; only fast / direction-reversing motion is judged as cut. v10's orbit is at the same 45°/s speed cap as v9 — if v9 passes, v10 should pass. Retreat paths if empirical data shows rejection:
   - v10.1: drop the orbit entirely, ship 7s of static front lock (= v8 + 2-7s per-character 标志台词). Extract pipeline degrades to front-only reliable; side/back fall back to "extract failed" partial-failure shape (which the 093 pipeline already handles).
   - v10.2: keep orbit but insert ~0.3s static holds at 90° (t=4.0s) and 180° (t=6.0s). Breaks v10's "no mid-shot stop-and-go" rule but each motion segment is < 2s so the validator may still pass. Worth trying only if v10.0 fails AND v10.1's reference loss is unacceptable.

2. **Medium-full framing may make face too small for casting decisions.** At 9:16 1080×1920, head ~1/5 frame height = ~384px tall. Borderline for eye-color / mouth-shape reads. If users find face details insufficient, retreat: introduce a separate FACE-only short clip (~3s static MCU) as a sibling file to the turntable, decoupling "body silhouette ref" from "face detail ref". v1 sticks with single-clip 3-view design per user pick this turn.

3. **Pre-v10 mp4s already rendered in `ai_videos/mozun_chongsheng/characters/c*` won't extract cleanly at the new timestamps.** v9 sources extracted with new (1.0, 4.0, 6.0) timestamps would land side at t=4.0s in the v9 dolly-in window (not at any clean angle) and back at t=6.0s also pre-orbit-arrival in v9's schedule. Mitigation: users re-render character refs to v10 before extracting. The webapp's extract endpoint returns the same shape regardless of source provenance; only the visual quality of the 3 stills differs.

### Deferred to user

- **Sibling mozun_chongsheng follow-up**: a `specs/ai_video/mozun_chongsheng/user_input/follow_ups/` entry would patch the 10 character `c{N}_*.md` files via a one-shot script (s/15s/7s/ + replace timed-beats table + replace 镜头 line + replace 负向 clauses). Same pattern as 092 / 091 / 088 / 078 — user runs the script after reviewing this draft. **NOT performed in this turn**, follow-up 096 explicitly scopes the ripple as user-side.
- **Character re-rendering**: not auto-triggered. Users re-render character refs to v10 at their discretion. Until they do, the extract button will produce inconsistent-framing stills from pre-v10 sources (still 200 OK shape, just visually mismatched).

No conflicts found in: `interview/qa.md` (no character ref schema content), `findings/dossier.md` (no character ref schema content), `final_specs/spec.md` (no embedded duration / schedule details — defers to agent_refs rule #12.5), `validation/strategy.md` (no v9-specific checks), `apps/api/routes/character_video__route.py` (route shape byte-identical), `apps/ui/src/components/SiblingMedia.tsx` (button behavior + path-gate unchanged).

## Follow-up 095 — 2026-05-18 22:30:27
Source: user_input/follow_ups/095-20260518-223027-gender-bleed-fix-and-actor-tile-redirect.md

Trigger: user — "there is bug in actor generation, when I ask to batch generate for men, half of them are women, also help me change 1 behaviour, when I click a specific actor in grid view, it should redirect me to the actor main page instead of just a jpg view".

Two fixes bundled because both improve actor UX.

### Fix 1 — gender bleed in Chinese structured prompts

Root cause: the 7 descriptor pools (`_EYES_ZH` / `_NOSE_ZH` / `_LIPS_ZH` / `_BROW_ZH` / `_CONTOUR_ZH` / `_SKIN_ZH` / `_BODY_ZH` in `libs/infrastructure/writers/actor__chinese_prompt.py`, ~22 entries each) mix neutral and gendered descriptors uniformly. `_pick_biased` and `_resolve_batch_picks` draw with no gender filter, so a male prompt has ~30-45% chance per pool of pulling a feminine descriptor; cumulated across 7 attribute lines it's >95% probability of at least one cross-gender leak, enough to push Kling toward female rendering even with `性别：男性` in the header.

修法:
- New module-level constants in `actor__chinese_prompt.py`:
  - `_FEMALE_ONLY_MARKERS` (18 unambiguous identity terms: 少女 / 女孩 / 美人 / 闺秀 / 佳人 / 妩媚 / 妖艳 / 妖媚 / 娇憨 / 楚楚动人 / 致命诱惑 / 贤淑 / 仕女 / 邻家姐姐 / 萌妹 / 娇媚柔弱 / 弱不禁风 / 婴儿肥).
  - `_MALE_ONLY_MARKERS` (10 unambiguous identity terms: 男性化 / 男性硬朗 / 邻家男孩 / 阳光男孩 / 健壮型男 / 长腿欧巴 / 偶像身材 / 腹肌分明 / 魁梧 / 强壮有力).
  - Marker selection rule: only unambiguous identity terms — borderline-feminine physical attributes (性感 / 丰满) and borderline-masculine physical attributes (肌肉 / 肩宽) are deliberately excluded because they can apply across genders.
- New helper `_filter_pool_by_gender(pool, bias_indices, gender_slug) -> (filtered_pool, translated_bias_indices)`: substring-matches markers against descriptors, drops matches, builds an `original_to_new` index map so `bias_indices` can be translated (entries whose source descriptor was stripped are dropped from the bias tuple).
- `build_face_prompt` + `build_body_prompt`: apply `_filter_pool_by_gender` to each of the 7 pools (eyes / nose / lips / brow / contour / skin / body) before calling `_pick_biased` / `_pick`.
- `_resolve_batch_picks`: signature gains `gender_slug: str`; each pool is filtered before passing to `_batch_sample_pool`.
- `actor__writer.py:2080` (sole caller of `_resolve_batch_picks`): pass `gender_slug=attrs.gender`.

Verification:
- Boot smoke 7/7 pass (no import / wiring regressions).
- Smoke against `build_face_prompt(gender=male, look=righteous, archetype=leading_hero)` × 10 seeds: 0 female markers found across all 10 prompts (was ~30-45% per pool / >95% cumulative before fix).
- Smoke against `build_face_prompt(gender=female, look=seductive, archetype=femme_fatale)` × 10 seeds: 0 male markers found.
- Smoke against `_resolve_batch_picks(gender_slug=male)` × 10 slots: 0 female markers in batch-coordinated picks.
- Smoke against `_resolve_batch_picks(gender_slug=female)` × 10 slots: 0 male markers in batch-coordinated picks.

Risk acknowledged in spec: substring-marker filter is the 80/20 fix. Some residual feminizing is possible from non-marker descriptors (e.g., "高颧骨, 立体感强, 模特脸" is gender-neutral on paper but Kling might still skew). If empirical Kling output remains skewed >10% post-fix, fallback options: (a) expand marker lists, (b) introduce gender-specific sub-pools per attribute, (c) repeat `性别:` line later in the prompt.

### Fix 2 — actor tile → main page redirect

UX change in `apps/ui/src/components/ActorGrid.tsx::onTileClick`: replace `navigate("/file/" + encodeURIComponent(imagePath))` with `const mdPath = "ai_videos/_actors/" + actorId + "/" + actorId + ".md"; navigate("/file/" + encodeURIComponent(mdPath));`. The `imagePath` parameter is preserved in the closure signature but renamed `_imagePath` to flag it as deliberately unused (avoids TS lint warnings without removing the second arg from the caller signature).

Reader's existing `^ai_videos/_actors/actor_[^/]+/actor_[^/]+\.md$` shape detector (Reader.tsx:216) routes the file to `ActorView`, which renders the actor's bible + attribute table + assignments + delete button — the actual "actor main page" the user expects on click-through. The jpg thumbnail is still shown on the tile itself; only the click target changes.

修法 (3 source files + 2 audit files):
1. `projects/ai_video_management/libs/infrastructure/writers/actor__chinese_prompt.py`: + 2 marker tuples + `_filter_pool_by_gender` helper + 7-pool filtering in `build_face_prompt`/`build_body_prompt`/`_resolve_batch_picks`; signature change to `_resolve_batch_picks` adds `gender_slug` parameter.
2. `projects/ai_video_management/libs/infrastructure/writers/actor__writer.py`: 1-line change at the `_resolve_batch_picks` call site to pass `gender_slug=attrs.gender`.
3. `projects/ai_video_management/apps/ui/src/components/ActorGrid.tsx`: rewrite `onTileClick` navigate target to the actor md path.
4. `specs/development/ai_video_management/user_input/revised_prompt.md`: header bump 095.
5. `specs/development/ai_video_management/changelog.md`: 本条目.

No backend API changes (route shapes byte-identical). No new DTOs / errors. No `agent_refs` changes (project-scoped fix, not a cross-cutting rule).

## Follow-up 094 — 2026-05-18 22:24:55
Source: user_input/follow_ups/094-20260518-222455-actor-grid-look-filter.md

Trigger: user — 「在演员页面，外貌气质也应该是可以filter的选项」.

修法 (1 file, frontend-only):
- `projects/ai_video_management/apps/ui/src/components/ActorGrid.tsx`: add `filterLook` state (init `FILTER_ALL`); add 5th predicate `if (filterLook !== FILTER_ALL && a.look !== filterLook) return false;` inside `filteredActors` useMemo; add `filterLook` to the page-reset useEffect deps; add new `<select>` block populated from `ATTR_OPTIONS.look` (13 canonical values), matching the existing 民族 / 性别 / 年龄段 dropdown pattern (Chinese label, English-slug options).

No backend / API / type changes — `actor.look` was already exposed on `ActorInfo` and the 13 canonical values were already in `ATTR_OPTIONS.look`.

## Follow-up 093 — 2026-05-18 20:39:39
Source: user_input/follow_ups/093-20260518-203939-character-views-and-audio-extract.md

Trigger: user request — "turns the character video into 3 pictures from different angle, like front, side and back, and also extract the audio from it".

Design choices confirmed in this turn (AskUserQuestion):
- Output layout: new `views/` subfolder inside character folder.
- Audio: single full-length .mp3, libmp3lame VBR ~165kbps (`-q:a 4`).
- UI trigger: manual per-tile button "🖼 提取三视图+音频" gated by character-folder path.

Timestamps (anchored to rule #12.5 v9's 5-phase camera path; pinned in `CharacterViewSpec` constants):
- front = 1.0s (mid 0-2s static frontal intro)
- side = 7.0s (25% / 90° into 5-13s slow orbit)
- back = 9.0s (50% / 180° into orbit)

修法 (12 files, no breaking changes):

1. `libs/domain/value_objects/character_video__valueobject.py` (NEW): `CharacterViewSpec` frozen dataclass + `CANONICAL_VIEWS` tuple of 3 + `view_output_filename` / `audio_output_filename` helpers. Domain knowledge — timestamps are the algebraic image of rule #12.5 v9's camera path, must update if v10+ changes the schedule.
2. `libs/infrastructure/errors/character_video__error.py`: add `ViewExtractFailed`, `AudioExtractFailed` exceptions.
3. `libs/domain/errors/character_video__error.py`: add `ViewExtractFailedError`, `AudioExtractFailedError` named domain errors.
4. `libs/infrastructure/writers/character_video__writer.py`: append `CharacterViewExtractor` class (~200 lines, 3rd operation alongside Truncator + ShotConcatBuilder). Reuses `CharacterVideoTruncator._is_under_character_folder` for sandbox validation. Output folder mkdir + sweep `.png`/`.mp3` on each run for idempotency. 3 sequential ffmpeg view extracts (`-ss {t} -i {src} -frames:v 1 -q:v 1`) + 1 audio extract (`-vn -c:a libmp3lame -q:a 4`). Partial failures accumulate in tuple; raises only if all 4 outputs fail (parallels `FrameExtractor`'s "raise if no frames produced" semantics). New dataclasses `ViewResult` / `AudioResult` / `ViewExtractResult` with `to_payload()`.
5. `libs/application/dtos/character_video__dto.py`: add 4 new frozen Cdtos — `CharacterViewCdto`, `CharacterAudioCdto`, `CharacterViewFailureCdto`, `ExtractCharacterViewsResultCdto`.
6. `libs/application/mappers/character_video__mapper.py`: add `views_to_cdto(r: ViewExtractResult)` static method on `CharacterVideoMapper`.
7. `libs/application/commands/character_video__command.py`: add `extract_views(rel_path)` method on `CharacterVideoCommand`; `__init__` gains 3rd dep `extractor: CharacterViewExtractor`.
8. `apps/api/routes/character_video__route.py`: add `POST /api/extract-character-views` with `ExtractCharacterViewsBody{path: str}` Pydantic body. Maps 6 named domain errors to `detail.kind` strings (invalid_path / not_a_character_video / not_found / ffmpeg_missing / view_extract_failed / audio_extract_failed).
9. `apps/api/container.py`: add `character_view_extractor: Singleton[CharacterViewExtractor]`; update `character_video_command` Factory wiring to pass `extractor=character_view_extractor`.
10. `apps/ui/src/api.ts`: add 4 new TS interfaces (CharacterView / CharacterAudio / CharacterViewFailure / ExtractCharacterViewsResult) + `extractCharacterViews(path)` fetch wrapper.
11. `apps/ui/src/components/SiblingMedia.tsx`: import `extractCharacterViews`; new `CHARACTER_VIDEO_PATH_RE` + `isCharacterVideoPath` path-shape gate; new `extractingViewsPath` state; new `handleExtractCharacterViews` handler; `MediaTile` props gain `extractingViews` + `onExtractCharacterViews`; new 🖼 button rendered only when `isCharacterVideo && !archived`. Both `MediaTile` call sites (active + archived sections) wired with new props.

Verification:
- Boot smoke 7/7 pass.
- `app.routes` enumeration confirms `POST /api/extract-character-views` registered.
- E2E smoke against real character mp4 (`ai_videos/mozun_chongsheng/characters/c10_司空玄/c10_司空玄1.mp4`): 200 OK; `views = [front@1.0s, side@7.0s]`, `audio = views/c10_司空玄_audio.mp3` produced (77 KB), `failures = [('back', 'ffmpeg_failed')]`. Back failed because the source is a pre-v9 take shorter than 9s — exactly the partial-failure semantics the spec defines. Outputs landed in `ai_videos/mozun_chongsheng/characters/c10_司空玄/views/`.
- 4 unrelated test failures (`wukong_juexing` fixture missing) are pre-existing env issues, not introduced.

No spec rule changes (this is a downstream-of-v9 webapp tool, not a cross-cutting contract). No `.claude/agent_refs/` changes. No sibling mozun_chongsheng ripple needed (project-scoped feature).

## Follow-up 092 — 2026-05-18 19:49:56
Source: user_input/follow_ups/092-20260518-194956-character-ref-slow-push-in-slow-orbit.md

Trigger: user directive 「镜头由远到近，要能拍清楚脸部，而且缓慢旋转能看到侧身和背面」 — explicit reversal of 091's v8 static-camera lockdown. User rejects v8's trade-off: static frontal full-body means face never gets a close-up read (~1/6 frame is too small for casting-detail) and 侧身/背面 silhouette reference is entirely lost.

Hypothesis (the design's premise, not yet empirically validated): Kling validator's "cut/transition" rejection was triggered by **speed + direction reversal**, not motion itself. v5/v6 ran ~720°/s spin (0.5s whip-around) + 6-segment push/pull reversals; v9 caps motion at ≤ 45°/s slow orbit + monotone push-in + reverse-dolly hidden inside orbit arc.

修法 — v8 → v9 (reintroduces motion under speed + direction constraints):
- 时长 7s → 15s (room for slow push-in + slow 360° + settle)
- 镜头 line: "静态单镜头 locked camera · 零运动" → "单镜头连续运镜 single continuous take · 5 阶段连续运动 + 全程匀速 / 无方向反转 / 无定格中断"
- 5 timed beats retimed: 0-2s lock (unchanged from v8) → 2-5s slow dolly-in to medium close-up (face clear) → 5-13s slow CW 360° orbit + concurrent slow reverse-dolly to wide (侧身 + 背面 reveal) → 13-15s lock at wide (settle)
- dialogue table 5-row preserved, slot 3 (2-5s) / slot 4 (5-10s, over orbit front-half) / slot 5 (10-15s, over orbit back-half + settle) retimed
- 0-2s 一/二 byte-identical 跨角色 preserved exactly (downstream 2s truncate output identical to v8)
- 节奏: "静态" → "缓慢连续运镜 15s 内单 take, 镜头匀速运动, 全程单方向无反转"
- negatives swap (11 items): drop no-camera-motion / no-cut bans; add **slow-motion-only ≤45°/s** + **no-reversal** + **no-stop-and-go** + **no-spin-blur** Kling-validator-aware bans

Risk acknowledged in the spec: v9 is a hypothesis. If Kling still rejects uploads, retreat to v9.1 (drop 5-13s orbit, keep only 2-5s push-in, upload 5s clip) or back to v8 (7s static). 092 records both retreats as fallback paths.

修法 (3 surfaces, no ai_video_management 项目代码改动):
1. `.claude/agent_refs/project/ai_video.md` rule #12.5 v8 → v9:
   - 新「为什么 15s slow-push-in + slow-orbit single-take」rationale 段 + risk acknowledgment + v8 demoted to archive entry alongside v6/v5/v4.
   - 主 prompt 体重写: 镜头 段 "静态单镜头 locked camera · 零运动" → "单镜头连续运镜 single continuous take · 5 阶段". 动作 5 段 retimed (2-3s/3-5s/5-7s v8 → 2-5s/5-13s/13-15s v9 with motion phases). 节奏 段 "静态" → "缓慢连续运镜". 时长 7s → 15s.
   - 负向段 (11 items): drop v8 的 no-camera-motion 全禁 + no-cut 单 take 双重 ban; 加 v9 的 slow-motion-only ≤45°/s + no-reversal + no-stop-and-go + no-spin-blur + no-超过-15s 四组 Kling-validator-aware ban (含 v8 的 no-cut/no-transition + no-character-turn 保留).
   - Schema header 块 + 文件说明 line + 用法 line + 标题块 + locked-fields list 全部 v8 文案 → v9 文案 (静态 → 缓慢连续, 7s → 15s, 5-7s → 10-15s, no-camera-motion → ≤45°/s slow).
   - Dialogue table 5-row 时段 column retimed (slot 3 2-3s → 2-5s, slot 4 3-5s → 5-10s, slot 5 5-7s → 10-15s).
   - 设计原则段 "0-2s lock + 2-7s 静态单 shot" → "0-2s lock + 2-15s slow-motion single-take" with new bullets explaining slow-velocity smooth handoff between phases + face close-up read (2-5s) + multi-angle silhouette (5-13s) features that v8 lacked.
   - 0-2s 自包含 段补 v9 加入共同契约 list (v5/v6/v8/v9) + 明确 0-2s 在 v8 + v9 完全相同, 下游 webapp 2s 切片输出不变.
   - 末尾 attribution 段加 v9 rev (092 — 2026-05-18 晚段, supersedes v8).
2. `specs/development/ai_video_management/user_input/revised_prompt.md` — header bump 092 (v9 hypothesis + 5-phase design + risk acknowledgment).
3. `specs/development/ai_video_management/changelog.md` — 本条目.

Sibling cross-project ripple:
- `specs/ai_video/mozun_chongsheng/user_input/follow_ups/025-20260518-194956-character-ref-15s-slow-orbit.md` — sibling follow-up (supersedes 024's v8 patch; new v9 patch for the same 10 character md files).
- `specs/ai_video/mozun_chongsheng/user_input/revised_prompt.md` — header bump.
- `specs/ai_video/mozun_chongsheng/changelog.md` — entry.

**Out-of-band user steps** (not in this turn):
- Patch `ai_videos/mozun_chongsheng/characters/c{1..10}_*/c{N}_*.md` 10 files via one-shot script (parallel to 091's `/tmp/patch_chars_v8.py`): v8 5-segment static dynamics → v9 5-phase slow-motion dynamics, 时长 7s → 15s, 镜头 line static-declaration → continuous-motion-declaration, dialogue table slot times retimed, negatives swap. Each character's existing bible 标志台词 #1 + #2 (already plugged in by 088 → 091) stay in slots #4 + #5 with new time windows (now 5-10s / 10-15s).
- Re-render 10 turntable mp4 files at 15s with the new prompt + upload to Seedance / Kling reference channel for empirical validator validation. If accepted, v9 confirmed; if rejected, fall back to v9.1 (push-in only, 5s) or v8 (7s static).

Numbering note: v8 (091) → v9 (092), no skip. v8 is demoted to archive entry but the 091 follow-up file + mozun_chongsheng/024 sibling stay on file as audit trail of the static-camera retreat that 092 reverses.

修法 (no ai_video_management 项目代码改动): ai_video_management webapp 不变 — 2s trim path 仍 slices byte-identical first 2s (0-2s segment 在 v8 + v9 完全相同).

## Follow-up 091 — 2026-05-18 00:15:44
Source: user_input/follow_ups/091-20260518-001544-character-ref-7s-static-camera-kling-compat.md

Trigger: user reported Kling 拒收 v6 15s casting reel uploads with:
> the current video contains cuts or transitions, and no clear, complete character is detected, please upload a single shot clear character video

诊断: v5 4s / v6 15s / planned v7 7s 全部在 0-2s 段做 fast 360° orbit, validator 判 cut/transition + spin blurs character detector miss subject。v6/v7 在 tail 加 push-in/pull-out/pan, 同样判 transitions。Every prior version structurally violates Kling 的 single-shot constraint。

修法 — v6 → v8 (skip v7): **完全弃 multi-camera ambition, 走 7s 全程静态正面单镜头 single take**:
- 5 段 timed beats 全部以「同机位同构图」开头 (anti-cut 显式语义)
- 0-2s 段保 一/二 byte-identical 跨角色 truncate-compat, 但**弃 v5/v6/v7 的 0-2s 360° silhouette pass** (incompatible with single-shot rule) — 用户接受 truncate output 降级为 frontal voice baseline
- 2-7s 段 per-character: 三 + 自报姓名 / 标志台词 #1 baseline / 标志台词 #2 catch+peak+final-lock
- Negatives 加 no-camera-motion + no-cut/transition + no-turn-in-place 三组 Kling-validator-aware ban
- 8-row dialogue table → 5-row

Numbering note: 本 turn 原 spec'd v7 (follow-up 090, 7s 3-camera-move casting reel) 在 user 报 Kling 反馈后 superseded before implementation。090 + sibling mozun_chongsheng/023 文件标 SUPERSEDED 留作 audit trail; 实际改动走 091 + mozun_chongsheng/024。

修法 (3 surfaces, no ai_video_management 项目代码改动):
1. `.claude/agent_refs/project/ai_video.md` rule #12.5 v6 → v8 (跳 v7):
   - 新「为什么 7s static-camera single-shot」rationale 段 + v7-superseded explanation + v6 archive 段 + v5/v6/v8 共同 "前 2s 自包含" 契约段。
   - 主 prompt 体重写: 镜头 段从 6-camera-move enumeration → "静态单镜头 single take · 锁定机位 ..." declaration。
   - 动作 段从 7-segment 15s casting reel → 5-segment 7s static block (全部以「同机位同构图」开头)。
   - 台词 enumeration 从 8 行 → 5 行。
   - 节奏 段从 "分段 (15s 内 ...)" → "静态 (7s 内无任何镜头运动 + 无任何 cut / transition ...)".
   - 时长 15s → 7s。
   - 负向 段 drop v6's "不要 跳过任何 6 个 camera-move 段" + "不要 镜头回切倒退（要单向 360°）"; 加 v8's "不要 任何镜头运动" + "不要 任何 cut / transition" + "不要 角色转身 / 走动 / 大幅度肢体动作"; swap "不要 超过 15s" → "不要 超过 7s"。
   - 8-row 对照表 → 5-row。
   - 设计原则段 + locked-fields 段 + footer attribution 全部 v8 重写。
2. `specs/ai_video/mozun_chongsheng/user_input/follow_ups/024-{ts}-character-ref-7s-static-camera-kling-compat.md` sibling follow-up (supersedes 023)。
3. `ai_videos/mozun_chongsheng/characters/c{1..10}_*/c{N}_*.md` patch via `/tmp/patch_chars_v8.py`: 标题/文件说明/镜头/动作/台词/节奏/时长/负向 + 5-row 对照表 + 6-line stripper 清除 v5 360°-related negatives 残留。

Smoke:
- 10/10 character files: 镜头 line 已是 "静态单镜头 single take..." ✓
- 0/10 files 含 v6/v5 stale 标记 (`15s casting reel` / `6 段 camera-move` / `全身远景起手`) ✓
- 0/10 files 含 v5 360°-related negatives (`不要 镜头回切倒退` / `不要 全身在快速环绕中被裁切` / `不要 横向运镜大偏移`) ✓
- c1 沧冥 spot-check: slot 4 = "当年你们怎么对我，今日我便十倍奉还" / slot 5 = "本尊从不解释，只清算" ✓
- 5-row dialogue table 全部 10 个 ✓
- 时长: 7s 全部 10 个 ✓

Pre-v8 multi-camera ambition 完全弃。无 backward-compat — 历史 4s v5 / 15s v6 rendered mp4s 不动 (user 按需 re-render 到 7s static)。HTTP routes + JSON shapes + ai_video_management 项目代码 byte-identical (无 webapp 改动)。

Auto-updated:
- .claude/agent_refs/project/ai_video.md — rule #12.5 v6 → v8 全条 patched (含 footer 091 attribution + 090-v7-superseded 备注)。
- ai_videos/mozun_chongsheng/characters/c{1..10}_*/c{N}_*.md — 10 个文件 v8 schema 应用。
- specs/ai_video/mozun_chongsheng/user_input/follow_ups/024-... — sibling follow-up。
- specs/ai_video/mozun_chongsheng/changelog.md — entry。
- specs/ai_video/mozun_chongsheng/user_input/revised_prompt.md — header bump。
- specs/development/ai_video_management/user_input/follow_ups/090-... — marked SUPERSEDED at top (kept as audit trail)。
- specs/ai_video/mozun_chongsheng/user_input/follow_ups/023-... — marked SUPERSEDED at top。
- specs/development/ai_video_management/user_input/revised_prompt.md — header bump 091。

No conflicts found in:
- `projects/ai_video_management/libs/infrastructure/writers/character_video__writer.py` — 2s trim + concat path 不动; v8 源 mp4 静态 + 一/二 仍 satisfies 0-2s self-sufficient 契约 (just 不再有 360° silhouette pass)。
- ai_video_management webapp UI/code — 不动。
- 其他 ai_video 项目 (如未来 sibling project) — agent_refs 规则 v8 update 直接 inherit。
- final_specs/spec.md / interview/qa.md / findings/* / validation/* — 时长 / 镜头 实现细节非 spec-level。
- 历史 rendered 4s/15s mp4 — 不动; user 按需 re-render 到 7s static。

## Follow-up 089 — 2026-05-17 23:45:00
Source: user_input/follow_ups/089-20260517-234500-stale-backend-blocking-half-body-fixes.md
Summary: 用户："Kling 调出来一直 portrait / half-body, 不是全身". 诊断: 代码端 085 + 087 fix 已经全部在磁盘上, 但用户最近一次生成的 `ai_videos/_actors/actor_0141/actor_0141.md` (今天 22:12 生成) 的 sidecar prompt 是 PRE-085/PRE-087 的旧格式 — 第一行 `镜头【强制 MANDATORY · 全身从头到脚】...`, 含 `85mm f/1.4 人像镜头` 和 `严禁 portrait` baked-in positive prompt — 这些字符串在当前 source 里 `grep` 0 matches。`actor_0141.md` 是在生成那一刻写出的, 内容反映真正 ship 给 Kling 的 prompt — 证明 backend uvicorn 进程加载的是旧 module (Python module cache, 不会自动 reload), 080-087 期间所有 prompt 文件 edit 都没被 in-memory module pick up。"还是 half-body" 不是 085/087 的 structural fix 不够, 而是 fix 从来没被运行时加载。

Action: 用户重启 backend (`uvicorn` 或 docker container 或者无论用什么 launcher), 生成 ONE 测试 actor, 检查新生成的 `actor_NNNN.md` 第一行是否为 `镜头：full body shot · head to toe · 9:16 vertical · long shot · 全身照` (087 的 `_POSITIVE_COMPOSITION_TAG`)。如果是 → fix is live, 看 JPG 判断 Kling 实际 framing。如果仍是 chest-up, 才考虑升级 `KLING_DEFAULT_MODEL = "kling-v1"` 到 newer 模型 — 但这是 separate follow-up, 不在 089 范围。

代码改动: 0 (085 + 087 已经完整在 disk 上, 不需要再 edit prompt builder)。089 唯一的 deliverable 是诊断记录 + future-proof convention: "每次 prompt 文件 edit 后, 下一次生成的 sidecar md 是 ground truth — 如果 sidecar 不含新 string, backend 没 pick up, 重启后再下结论"。

Auto-updated:
- specs/development/ai_video_management/changelog.md — this entry.
- specs/development/ai_video_management/user_input/follow_ups/089-20260517-234500-stale-backend-blocking-half-body-fixes.md — created.

No conflicts found in: interview/qa.md, findings/dossier.md, final_specs/spec.md, validation/strategy.md, projects/ai_video_management/libs/* — 089 是 operational diagnosis, 不触发 surgical patch downstream。

## Follow-up 088 — 2026-05-17 23:13:50
Source: user_input/follow_ups/088-20260517-231350-character-ref-15s-proper-casting.md
Summary: 用户："lets change the charactor video prompt to from 4s to 15s, ... let the charactor speak a lot more than 1,2,3. but since I have a use case to also need to truncate the vidoe to 2s, so lets make sure we have a proper first 2s, and charactor speak 1,2 at least, and then you can use the result of time, to show more angle of the charactor in casting and let him talk more". 升级 character reference turntable 从 v5 4s → v6 **15s casting reel**，给每个角色更多时间做 proper casting (6 个 camera angles + 角色 bible 自己的 3 句标志台词 + 表情 range silent capture + 标志特征点 final-lock close-up)。**保留** v5 的 0-2s 自包含契约 byte-identical 跨角色 — `_CONCAT_SEGMENT_S = 2.0` 短角色合辑 + `✂ 截到 2s` 按钮 (`_TRUNCATE_DURATION_S = 2.0`) 切到的前 2s 仍含 "一 + 二 + 正面定场 + 360° 回正"，跨 10+ 角色 voice baseline 可对齐。

**No code change to webapp** — `character_video__writer.py` 的 2s trim path 已经 do what 088 needs (slices 0-2s)。新 15s 源 mp4 只是在 2s 标记之后有更多内容; truncator 不 care。

修法 — 此 follow-up 为 cross-cutting rule update + mozun_chongsheng 项目 ripple, 不动 ai_video_management 项目代码:
1. **`.claude/agent_refs/project/ai_video.md`** rule #12.5 v5 → v6:
   - "为什么 N 硬上限" 段重写: v6 = 15s casting reel, ref upload ceiling 2026-05 中旬放宽到 ≥ 15s 同 rule #12.10 v3 dim-comparable; v5 archive 段保留作历史交代。
   - "为什么前 2s 必须自包含" 段标注为 v5/v6 共同契约。
   - 文件位置约定 schema 注释从 "4s turntable + 一, 二, 三 数字计数台词" → "15s casting reel + 0-2s 一/二 lock + 2-15s per-character dialogue from 标志台词"。
   - 主 prompt 体重写: 7 段 timed-beats (was 4 段)，0-2s = 一/二 lock byte-identical, 2-3s = 三 + 自报姓名, 3-5s = 反向 90° + 标志台词 #1, 5-8s = 3/4 侧像 + 标志台词 #2, 8-11s = 横向 pan + 表情 range silent, 11-13s = medium close-up + 标志台词 #3, 13-15s = 推至特写 + catch-phrase close。
   - 镜头 段从 "全身远景起手 + 360° + 推近" 一句话扩成 6-camera-move 结构枚举 (① 全身远景 360°, ② 推近, ③ 反向 90°, ④ 拉远 3/4, ⑤ 横向 pan 360°, ⑥ 推至特写)。
   - 节奏 段重写: "分段（15s 内: 0-2s 极速定场 + 360° 锁定 truncate-compat / 2-15s 较慢 casting reel ...）"。
   - 时长: 4s → 15s。
   - 负向 段去掉 "不要 超过 4s（v5）", 加 5 条 v6 新增: "不要 超过 15s（v6）/ 不要 把 一/二 延后到 2s 之后 / 不要 在 0-2s 段加入额外台词 (保 truncate byte-identical) / 不要 跳过任何 6 个 camera-move 段 (结构性破坏 casting reel) / 不要 让任何台词 over-emote 至失真 (声线 baseline 优先)"。
   - 配音对照表 4 行 → 8 行 (0-2s lock byte-identical 跨角色 + 2-3s 三 + 自报姓名 + 3 个 character-specific 标志台词 slots + 8-11s silent 表情 range + 13-15s catch close)。
   - 设计原则段重写: "0-2s lock + 2-15s casting reel 设计原则"。
   - Locked-fields 段重写: 仍 9 字段 byte-identical, 但加 `台词 0-2s` byte-identical 跨角色 + `台词 2-15s` per-character (取自 bible) 的明确 carve-out。
   - Footer 加 `rev — ai_video_management follow-up 088 — 2026-05-17: rule #12.5 v6 ...` lineage line。
2. **`specs/ai_video/mozun_chongsheng/user_input/follow_ups/022-{ts}-character-ref-15s-casting-reel.md`** 新 sibling follow-up: 把 v6 schema 应用到 10 个 character md files, 每角色 bible 中的 3 句 `## 标志台词或口头禅` plug 入 3-5s / 5-8s / 11-13s slots, 最短一句 reuse 作 13-15s catch close。
3. **10 个 character md files** (`ai_videos/mozun_chongsheng/characters/c{1..10}_*/c{N}_*.md`): 经一次性 Python 脚本 (`/tmp/patch_chars_15s.py`, 临时 not shipped) 应用 v5 4-segment dynamics block → v6 7-segment block + 4-row dialogue table → 8-row table + 标题/文件说明/节奏/时长/负向 line uniform header edits。每角色的 3 句台词从其 bible 自身 `## 标志台词或口头禅` 段提取 (剥离 trailing 中文 parenthetical context), 自动 plug 入。
4. **`specs/ai_video/mozun_chongsheng/changelog.md`** 追加 entry。
5. **`specs/ai_video/mozun_chongsheng/user_input/revised_prompt.md`** header bump。

Smoke:
- 10/10 character files 应用了 v6 dynamics block ("动作（timed beats，15s ...) ✓
- 0 个文件残留 v5 dynamics 4s opener ✓
- c1 沧冥: slot 4 = "当年你们怎么对我，今日我便十倍奉还" / slot 5 = "本尊从不解释，只清算" / slot 7 = "无情无怒，才是最大威压" / slot 8 = "本尊从不解释，只清算" (shortest reused) ✓
- c10 司空玄: slot 4 = "你前世并非全清白" / slot 5 = "道在何处？道在阴影里" / slot 7 = "本座只是看着" / slot 8 = "本座只是看着" (shortest reused, after parenthetical strip) ✓
- 时长 line: 4s → 15s 全 10 个 ✓
- 负向 line: 加 5 条新 v6 negative ✓
- 8-row dialogue table 全 10 个 ✓

Auto-updated:
- .claude/agent_refs/project/ai_video.md — rule #12.5 v5 → v6 全条 patched。
- ai_videos/mozun_chongsheng/characters/c{1..10}_*/c{N}_*.md — 10 个文件 dynamics + table + header edits。
- specs/ai_video/mozun_chongsheng/user_input/follow_ups/022-... — sibling follow-up。
- specs/ai_video/mozun_chongsheng/changelog.md — entry。
- specs/ai_video/mozun_chongsheng/user_input/revised_prompt.md — header bump。
- specs/development/ai_video_management/user_input/revised_prompt.md — header bump 088 + Composed-from 段追加。

No conflicts found in:
- `projects/ai_video_management/libs/infrastructure/writers/character_video__writer.py` — 2s trim path (_CONCAT_SEGMENT_S = 2.0) 和 truncate path (_TRUNCATE_DURATION_S = 2.0) 不动; 新 15s 源 mp4 走相同 trim logic, 切到的 0-2s 仍 self-sufficient。
- ai_video_management webapp UI/code — 不动; 显示的 mp4 时长从 4s 变 15s 是 user-rendered media metadata 变化, 与 webapp 渲染无关。
- 其他 ai_video 项目 (如未来 sibling project) — agent_refs 规则 update 直接 inherit, 走相同 v6 schema。
- final_specs/spec.md / interview/qa.md / findings/* / validation/* — 时长 数字非 spec-level, 概念契约 ("character video reference") 不变。
- 历史 rendered 4s mp4 — 不动; user 按需 re-render 个别角色到 15s。

## Follow-up 087 — 2026-05-17 22:35:38
Source: user_input/follow_ups/087-20260517-223538-negative-prompt-split-shorten-positive.md
Summary: 用户："生成的图片还是只有上半身" (post-085 canvas fix). 085 fix 了 canvas → 9:16 + 把 `定妆照` swap 了 + 重写了 photography pool — 图像确实回来 9:16 了, 但 SUBJECT 在 9:16 frame 内仍是 chest-up composition。诊断: 我们 080-083 一直在 prompt 层 escalate ("更大声地告诉 Kling 全身"), 但实际上 prompt 越长越糟糕, 因为:

1. **Negative-tokens-in-positive-prompt 是 diffusion-model 反模式**。扩散模型解析每个 token 的 semantic 含义, 不解析否定 context。在 positive prompt 写 `严禁 portrait` / `不要 头肩` / `生成失败 = portrait crop` **把 `portrait` token 注入到模型的 attention pool**。模型在 1660 字 prompt 里反复看到 `portrait`, 逐步漂向它看到最多的概念。081/082/083 每轮 escalate 都让这个 antipattern 更严重。
2. **Kling 的 `negative_prompt` API field 没用上**。Submit body 一直只有 `{model_name, prompt, aspect_ratio, n}` 4 个字段。kling-v1 接受 `negative_prompt` 作为 dedicated field, 有独立 negative attention pass。所有 `严禁/不要/失败/portrait/half-body/close-up/crop` token 应该走 negative_prompt, 不应该污染 positive attention。
3. **Positive prompt 1660 字超 Kling effective attention budget** (~500-800 chars typical), 真正的 subject description 被 framing instruction 淹没。

Numbering: 本 turn 原 slot 086 撞上 parallel "actor-grid-assigned-filter" follow-up (`is_assigned` DTO field 已存在), renumber 到 087。slot 084 撞过 "delete-toast-never-disappears" frontend fix, slot 086 撞 "assigned filter chip" — 现在 actor pipeline 系列连续 077/078/079/080/081/082/083 → 085 → 087, 留 086 给已 ship 的 grid filter, 留 084 给 ship 的 toast fix。

修法 (3 文件):

1. **`libs/infrastructure/writers/actor__writer.py`**:
   - `KlingProvider.generate(prompt, seed, width, height, negative_prompt=None)`: 新增 optional `negative_prompt`。Docstring 说明 087 antipattern fix。
   - `KlingProvider._submit(... negative_prompt=None)`: 当 non-empty 时 `body["negative_prompt"] = negative_prompt`。Backward-compat — None 时 body shape byte-identical to pre-087。
   - `ActorPool._build_prompts_for_slot(...)` 现返回 3-tuple `(face_prompt, body_prompt, negative_prompt)` (was 2-tuple)。negative 在 face + body 之间共享 (composition / photorealism / wardrobe-fallback bans 对两个 shot 都适用)。
   - 新 module-level `_shared_negative_prompt() -> str` thin wrapper around `actor__chinese_prompt.build_negatives()` — lazy import 避免 chinese-prompt 模块在 actor__writer import time 加载。
   - `preview_prompts`: each slot payload 加 `negative_prompt` 字段 (visibility for the preview pane)。
   - `generate_batch` (standard mode): 把 `neg_prompt` 透传到 `self._provider.generate(...)` 的 face + body 两次调用。
   - `preview_diverse_prompts` (diverse mode): 每 slot payload 加 `negative_prompt: _shared_negative_prompt()`。
   - `generate_diverse_batch` (diverse mode): 同样把 `neg_prompt = _shared_negative_prompt()` 透传到 face + body 两次 Kling 调用。

2. **`libs/infrastructure/writers/actor__chinese_prompt.py`**:
   - **删除** `_NEGATIVES_ZH` (was 8-line 严禁/避免/媚态 内含 negative-in-positive antipattern)。
   - **删除** 3 个 framing-mandate 常量 `_LEADING_FRAMING_MANDATE` / `_RESTATE_FRAMING_MANDATE` / `_TAIL_FRAMING_MANDATE` (083 引入, 现 superseded — 它们 contain "严禁 portrait" / "生成失败" / "不合格" tokens, 都是 antipattern)。
   - **新增** `_NEGATIVE_PROMPT_ZH` 常量 (~390 chars): comma-separated EN + ZH token list, 内容覆盖 composition negatives (`portrait, half body, headshot, close-up, head and shoulders, head-shoulder crop, upper body only, chest up, waist up, cropped feet/legs/hands/head, head too large, body too small`) + photorealism / anti-AI-face (was old _NEGATIVES_ZH leading list: `塑料感皮肤, 蜡像感, 卡通比例...`) + wardrobe-fallback bans (was 080 addition: `宽松衣物, T 恤, 长裤, 长裙, 大衣, 厚外套`) + glamour drift (was 080 addition: `故意性感姿势, 媚态, 内衣广告, glamour pose`) + generic quality (`blurry, low quality, deformed, extra limbs`)。EN + ZH 都有 — Kling-v1 双语训练, 任一边都能 catch。Plain comma-separated tokens (无 `严禁/不要/不合格` 装饰)。
   - **新增** `build_negatives()` public helper returning `_NEGATIVE_PROMPT_ZH` (future-proof for per-archetype/per-attrs negative tuning)。
   - **新增** `_POSITIVE_COMPOSITION_TAG` 常量 (~80 chars): `镜头：full body shot · head to toe · 9:16 vertical · long shot · 全身照` — canonical diffusion-model composition keywords, positive-only。Replaces 3 framing-mandate 常量 (减 ~600 chars)。
   - **4 builder variants 重写** (`build_face_prompt`, `build_body_prompt`, `build_face_prompt_with_picks`, `build_body_prompt_with_picks`):
     - Line 0 = `_POSITIVE_COMPOSITION_TAG` (was 3 lines `_LEADING + _RESTATE` + descriptor wrap)。
     - Line 1 = 简化 descriptor `正面全身模特造型照 / fashion comp card full-body shot：{ethn} {gender}，{age}` (去掉 `**【强制全身】**` markdown-bold + `（远景 wide / long shot · 整图必须包含头顶到脚趾 zero-crop · ...）` 括号 enumeration)。
     - 姿态 line 去掉 `头部清晰可辨, 双手 + 双脚 完整入框不可被裁切` (now in negative_prompt)。
     - 画面 line 简化 `9:16 竖屏, 头顶到脚趾完整入画, 头部 1/5 + 身体 4/5, 中性纯灰背景` (去掉 `~5% 顶边 / 双脚下方留 ~5% 底边` 细节)。
     - **删除** trailing `_TAIL_FRAMING_MANDATE` + `_NEGATIVES_ZH`。
   - Positive prompt 长度 1660 → ~750 chars (-55%)。

3. **`libs/application/dtos/actor__dto.py`** — touch only `PreviewPromptQdto` to optionally carry `negative_prompt` (deferred to next turn if frontend needs preview-pane visibility; current `preview_prompts` payload already includes the field as a top-level dict key in `{seed, prompt, body_prompt, negative_prompt}`)。

Smoke (`preview_prompts` end-to-end with `batch_seed=7777, batch_size=10, slot_index=3`):
- Positive prompt 762 chars (was 1660) ✓
- Positive contains `严禁`: False ✓
- Positive contains `不要`: False ✓
- `negative_prompt` payload field present (392 chars) ✓
- Negative starts: `portrait, half body, headshot, close-up, head and shoulders, ...` ✓
- `_shared_negative_prompt()` returns same ✓
- DummyProvider asserts neg_prompt threaded through `.generate(...)` ✓
- pytest 15 pass / 3 pre-existing wukong fixture failures (= 085 baseline, 0 regressions)。

Pre-087 framing constants + `_NEGATIVES_ZH` block fully superseded — 无 backward-compat shim。Look bias (077) / minimal wardrobe (080) / batch coordination (082) / canvas 9:16 + photography pool (085) 全部 unchanged — 新 negative_prompt + slim positive 仅清理 prompt engineering antipattern, 不动 pool 抽样 / canvas / wardrobe / bias 路由。

Auto-updated:
- projects/ai_video_management/libs/infrastructure/writers/actor__writer.py — KlingProvider `generate/_submit` accept negative_prompt + `_build_prompts_for_slot` 3-tuple + `_shared_negative_prompt` module helper + 4 generate-path sites (standard preview/generate + diverse preview/generate) plumb neg_prompt。
- projects/ai_video_management/libs/infrastructure/writers/actor__chinese_prompt.py — delete `_NEGATIVES_ZH` + 3 framing-mandate 常量 + 新 `_NEGATIVE_PROMPT_ZH` + `build_negatives()` + `_POSITIVE_COMPOSITION_TAG` + 4 builder rewrite。
- specs/development/ai_video_management/user_input/revised_prompt.md — header bump 087 + Composed-from 段追加。

No conflicts found in:
- `_kling_aspect_ratio` (085 fix — 720x1280 → "9:16") — unchanged。
- `_resize_jpeg` aspect-preserving (085) — unchanged。
- `_LOOK_FEATURE_BIAS_ZH` / `_LOOK_OVERLAY_ZH` / `_SYNTHESIS_BY_ARCHETYPE` / `_BODY_BIAS_BY_ARCHETYPE` / `_BIAS_WILD_PROB` / `_classify_actor_attrs` / `_casting_wardrobe` / 7 face-body pools / `_CASTING_REQUIREMENTS_ZH` / `_PHOTOGRAPHY_ZH` (085 wide-angle rewrite) — 全部 untouched。
- `_batch_sample_pool` / `_resolve_batch_picks` / `_build_with_picks_lines` — 全部 unchanged。
- HTTP routes / response shapes (additive `negative_prompt` field in preview slot — backward-compat for clients that ignore unknown fields)。
- Frontend ActorPoolGenerator / ActorGrid / ActorView / api.ts — 不动 (preview pane 现 receives `negative_prompt` field 但不渲染; future polish 加 negative-prompt section 渲染)。
- Parallel slots 084 (toast TTL fix) + 086 (assigned filter chip) — 不动。
- final_specs/spec.md / interview/qa.md / findings/* / validation/* — 概念契约 ("full-body comp-card reference") 不变, prompt-engineering 实现细节非 spec-level。

## Follow-up 086 — 2026-05-17 22:20:00
Source: user_input/follow_ups/086-20260517-222000-actor-grid-assigned-filter.md
Summary: ActorGrid (`/actors` 路由) 加 "分配状态" filter dropdown — 全部 / 🎬 已分配 / ⚪ 未分配。Backend `GET /api/actors` payload 加 `is_assigned: bool` 字段，每个 actor 标记是否在任一 drama 的 `casting.md` 出现。Tile 右上角加 🎬 小 badge "全部" 模式下也能一眼区分已用 vs 空闲 actor。

Backend:
- `libs/infrastructure/writers/casting__writer.py`: 新 `Casting.assigned_actor_ids() -> set[str]`，单次扫所有 drama casting.md (跳 `_`-prefix 系统 folder)，返回 actor_id union。
- `libs/domain/repositories/casting__repository.py`: Protocol 加 `assigned_actor_ids() -> set[str]` declaration。
- `libs/application/dtos/actor__dto.py` `ActorListRowQdto`: 加 `is_assigned: bool = False` field（default False 向后兼容）；`to_dict()` 输出加 `"is_assigned"`。
- `libs/application/mappers/actor__mapper.py`:
  - `info_to_qdto(info, is_assigned=False)` 加 kwarg。
  - `list_to_qdto(infos, assigned_ids=None)` 可选 set；提供则 per-row `is_assigned = info.id in assigned_ids`。
- `libs/application/queries/actor__query.py` `ActorQuery.list()`: 取 `assigned_ids = self._casting.assigned_actor_ids()` 一次，passed 给 mapper。

Smoke test:
- 临时 repo 含 2 drama × 各 1 casting.md (一共 3 actor 行 actor_0001 ×2 + actor_0002 ×1)；`Casting.assigned_actor_ids()` 返 `{actor_0001, actor_0002}` ✓
- AST + 模块 load 全 5 backend 文件无错 ✓

Frontend:
- `apps/ui/src/api.ts` `ActorInfo`: 加 optional `is_assigned?: boolean`。
- `apps/ui/src/components/ActorGrid.tsx`:
  - 新 state `filterAssigned: "all" | "assigned" | "unassigned"`。
  - `filteredActors` predicate 加 `if (filterAssigned === "assigned" && !a.is_assigned) return false; if (filterAssigned === "unassigned" && a.is_assigned) return false`。
  - filter row 加第 4 个 dropdown "分配状态"（与 民族/性别/年龄段 平行 pattern）。
  - page reset effect dep 加 `filterAssigned`。
  - 每个 tile 的 `actor-tile-id` 行末加 🎬 badge（`actor.is_assigned` 时显示）。
- `apps/ui/src/styles.css`:
  - `.actor-tile-id` 改 `display: flex + align-items: center + gap: 6px`。
  - 新 `.actor-tile-assigned-badge { font-size: 11px; opacity: 0.85; line-height: 1; }`。

No conflicts found in:
- follow-up 043 (`_cast.md` write contract + casting flow) — 沿用既有 `Casting._parse` 解析 casting.md row 的 actor_id 字段；新 `assigned_actor_ids` 复用同 parser。
- follow-up 053 (diverse mode archetype filter) — ActorGrid 既有 archetype filter 与新 assigned filter 平行无冲突。
- follow-up 067/064 (look enum + Chinese labels) — ActorListRowQdto 字段加是向后兼容；既有字段不动。
- follow-up 084 (delete-toast) + 085 (half-body root cause) — 与本 follow-up 正交；本 follow-up 不动 actor generation / sidecar / delete flow。

`is_assigned` 是 payload 字段新增，老前端忽略字段（typescript optional），新前端解析。Container.py 无改（`ActorQuery` 既有 `casting` 注入）。

User-input:
- `user_input/follow_ups/086-20260517-222000-actor-grid-assigned-filter.md` (NEW; originally numbered 084 — 与用户 parallel 084 + 085 撞号，本 follow-up renumber 至 086)。

## Follow-up 085 — 2026-05-17 22:18:15
Source: user_input/follow_ups/085-20260517-221815-fix-half-body-root-cause.md
Summary: 用户："为什么生成的actor照片还是半身照"。用户贴了 084 之后的实际 prompt — 4 个 framing anchor 完整 (lead + restate + descriptor + tail), 但生成结果仍是半身照。诊断: prompt 文本无法 override **3 个结构性 root cause** — 我们之前 080-084 一直在 prompt 层面 escalate (越来越大声地告诉 Kling "全身"), 但 Kling 收到的 API 请求几何上不允许全身:

1. **Face shot canvas = 1:1 (512x512)** — 人体头到脚解剖学上没法塞进方画幅, Kling 的 compositional sampler 解 "human subject + 1:1 canvas" 必然 → 头肩 / 胸上 / 半身 crop。`_kling_aspect_ratio(512,512)` → "1:1" 上传 Kling API → portrait 优先级 hard-locked at API layer。Body shot 用 576x1024 (9:16) — 那张大概率是全身, 用户只是在看 face JPEG。
2. **"定妆照" 是 Chinese beauty-headshot prior** — 中文摄影 taxonomy 里 「定妆照」压倒性指 face/headshot (TV/电影 production 拍演员妆容时用)。`全身` 修饰词压不住 noun-level prior。
3. **`_PHOTOGRAPHY_ZH` 10 entries 一半 actively bias portrait** — 85mm 人像镜头 / 哈苏中画幅人像 / Portra 400 (世上最有名的人像胶片) / 105mm / SX-70 (方画幅)。用户 paste 的 prompt picked Portra 400 → 模型当然生成 portrait, 我们在 prompt 体里 explicit 选择了人像胶片。

Numbering note: 本 turn 原 slot 084 撞上 parallel "is_assigned filter chip" follow-up (DTO + query + api.ts 已有 "Per follow-up 084" comments 但 follow-up 文件 yet-uncreated), renumber 到 085 避免主题 collision。

修法 (2 文件):
1. **`libs/infrastructure/writers/actor__writer.py`**:
   - `IMAGE_WIDTH/IMAGE_HEIGHT`: 512x512 → **720x1280** (face shot now 9:16 capable, 短视频原生 res)。
   - `IMAGE_WIDTH_BODY/IMAGE_HEIGHT_BODY`: 576x1024 → 720x1280 (统一两个 shot 同 res, 同 aspect)。
   - `_kling_aspect_ratio(720, 1280)` 自动 → "9:16" sent to Kling API — canvas geometry now agrees with prompt-body 9:16 line。
   - `_resize_jpeg(jpeg_bytes, target_px)` rewrite: 旧版 `img.resize((target_px, target_px))` forced square; 新版 scale 最长边到 `target_px`, 短边按 source aspect 推 — `720x1280 + "2k" → 1152x2048`, `720x1280 + "4k" → 2304x4096`。Docstring 重写, 注释 follow-up 084 (现 085)。
2. **`libs/infrastructure/writers/actor__chinese_prompt.py`**:
   - 4 个 builder variant 的 descriptor 行 `**【强制全身】**正面全身定妆照` → `**【强制全身】**正面全身模特造型照 / fashion comp card full-body shot` (replace_all)。「模特造型照」/「fashion comp card」 是 talent-agency body-evaluation 行业术语, 无 headshot prior。
   - `_CASTING_REQUIREMENTS_ZH` 开头 `全身定妆 comp-card 标准照` → `全身模特造型照 / fashion editorial full-body shot`。
   - `_PHOTOGRAPHY_ZH` 10 entries 全部重写: 35mm 全身广角 / 24mm 全身镜头 / 28mm 全身 / 50mm 全身大画幅 / Ektar 100 (landscape film) 35mm 全身 / Cinestill 50D 35mm 全身 / 28mm 全身抓拍 / iPhone 0.5x 超广角 全身 / 35mm 全身镜头 / 32mm 全身中画幅。每个 entry: 焦距 24-50mm (从无 85mm/105mm 人像镜) + 显式「全身」cue + 弃 Portra 400/SX-70 这种 portrait 胶片 prior + 保留 074/077/080 依赖的 真实质感 / 真实毛孔 / 化学色偏 anti-AI-face 锚点。

Smoke:
- Canvas: face 720x1280 (ratio 0.5625) + body 720x1280 (0.5625) == 9:16 target (0.5625) ✓
- _PHOTOGRAPHY_ZH portrait-bias hits: 0/10; 全 10 entries 含「全身」 ✓
- 4 builder variant 全部 `定妆照=False / 全身模特造型照=True` ✓
- `_resize_jpeg(720x1280 source, 2048)` → (1152, 2048) ✓; `(..., 4096)` → (2304, 4096) ✓
- pytest: 15 pass / 3 pre-existing wukong fixture failures (= 083 baseline, 0 regressions)

Pre-085 1:1 face canvas + 定妆照 prior + portrait photography pool 完全替换, 无 backward-compat shim。历史 1:1 generated JPEG 不动 (user 按需 regenerate); 新 generate 走 9:16 canvas + 模特造型照 descriptor + wide-angle 全身 photography cue, 三层全部 agree → Kling 不再有 portrait-favoring 信号。

HTTP routes + JSON shapes + endpoint behaviors byte-identical (canvas dims 仅 internal; preview pane JPEG src URL 路径不变; ActorGrid / ActorView 渲染任何 aspect 的 JPG, frontend 无 change)。Look bias (077) / minimal wardrobe (080) / batch coordination (082) / triple-anchor framing (083) 全部 unchanged — 新 canvas + 新 descriptor + 新 photography pool 只是 align 三层 signal, 不动 pool 抽样 / bias 路由 / batch 协调 / anchor 文本。

Auto-updated:
- projects/ai_video_management/libs/infrastructure/writers/actor__writer.py — canvas constants + `_resize_jpeg` aspect-preserving。
- projects/ai_video_management/libs/infrastructure/writers/actor__chinese_prompt.py — descriptor swap (4 builders) + `_CASTING_REQUIREMENTS_ZH` + `_PHOTOGRAPHY_ZH` (10 entries rewrite)。
- specs/development/ai_video_management/user_input/revised_prompt.md — header bump 085 + Composed-from 段追加。

No conflicts found in:
- `_kling_aspect_ratio()` mapper — 自动 derive "9:16" from 720x1280 (existing mapping)。
- `ActorPool.preview_prompts` / `generate_batch` / `_build_prompts_for_slot` (082 dispatcher) — width/height 直接从 IMAGE_WIDTH/IMAGE_HEIGHT 常量读, 自动跟随。
- `_LOOK_FEATURE_BIAS_ZH` / `_LOOK_OVERLAY_ZH` / `_SYNTHESIS_BY_ARCHETYPE` / `_BODY_BIAS_BY_ARCHETYPE` / `_BIAS_WILD_PROB` / `_classify_actor_attrs` / `_casting_wardrobe` / 7 face-body pools — 全部 untouched。
- Frontend (`ActorPoolGenerator.tsx` / `ActorGrid` / `ActorView` / `api.ts`) — JPEG dimensions 变化 但 file format + filename convention + sidecar shape 不变, React 自动适配新 aspect ratio (no layout breakage; `<img>` 默认 preserve-aspect)。
- Parallel "follow-up 084" (is_assigned filter chip) 在 DTO + query + api.ts 留的 "Per follow-up 084" comments — 不动, 等其 own follow-up 文件 land 后会成 valid reference。
- final_specs/spec.md / interview/qa.md / findings/* / validation/* — canvas dims 不在 spec 硬编码, 概念契约 ("全身 reference") 不变。

## Follow-up 083 — 2026-05-17 22:03:13
Source: user_input/follow_ups/083-20260517-220313-mandatory-full-body-triple-anchor.md
Summary: 用户："请确保生成的actor照片是全身照从头到脚，请在所有prompt 提开始强调这点，而且是必须执行"。081 已经加了 leading `镜头:` line 在 prompt 最前面, 082 在 batch-coordinated builder 中保留了它 — 但 line 内 `严禁` token 落在 line 尾 attention 最弱位置, line 整体读作 enumeration of preferences 而非 hard contract。用户报告 Kling 仍偶尔 drop full-body intent。修法 — 把 full-body contract 从 single anchor 升到 **triple anchor**, 在 prompt 的 3 个不同位置 restate, attention 摊薄了 1 个也不会被 3 个 token 同时 ignore。

修法 (`libs/infrastructure/writers/actor__chinese_prompt.py`):
1. **3 个 module-level 常量 (新)** — 把 framing mandate 文本提到顶层避免 4 个 builder variant 漂移:
   - `_LEADING_FRAMING_MANDATE`: `镜头【强制 MANDATORY · 全身从头到脚】：full-body wide shot · long shot · 9:16 竖屏 · 头顶到脚趾完整入画 · MUST show entire body from top of head to toes · 严禁 portrait / half-body / close-up / head-shoulder crop · 任何裁切均视为生成失败。` — 前缀 `【强制 MANDATORY · 全身从头到脚】` 把 MUST contract 钉在最高 attention 位置 + 双语 (EN duplicate `MUST show entire body...`) 对 EN-trained 模型 backstop + `·` 分隔符 (less token-merge issues) + `任何裁切均视为生成失败` explicit failure semantics。
   - `_RESTATE_FRAMING_MANDATE`: `【再次强调 · 必须执行】整张图必须显示完整全身：从 ① 头顶（含发丝）→ ② 面部 → ③ 颈 → ④ 肩 → ⑤ 胸 → ⑥ 腰 → ⑦ 臀 → ⑧ 大腿 → ⑨ 小腿 → ⑩ 脚趾, 上下 zero crop。生成任何 portrait / 半身 / 特写 / 头肩 / 腰上 / 胸上 构图 = 生成失败。` — 10-waypoint anatomy checklist 强制模型 visualize 每个 body part, numbered enumeration 进一步降 drift。
   - `_TAIL_FRAMING_MANDATE`: `【强制构图 · 最后强调】整图必须 9:16 竖屏 + 头顶到脚趾 zero-crop + 头部仅占画面 1/5 + 身体占 4/5 + 头顶留 ~5% 顶边 + 脚趾下方留 ~5% 底边。如未满足任何一项均视为不合格。` — 放在 `_NEGATIVES_ZH` 上方作 prompt 倒数第二行, framing contract 是模型 apply 负向约束前最后读到的 token batch。
2. **4 个 builder variant** (`build_face_prompt`, `build_body_prompt`, `build_face_prompt_with_picks`, `build_body_prompt_with_picks`) 全部统一应用 triple-anchor 结构:
   - Line 0 = `_LEADING_FRAMING_MANDATE`
   - Line 1 = `_RESTATE_FRAMING_MANDATE`
   - Line 2 = 强化版 descriptor: `**【强制全身】**正面全身定妆照（远景 wide / long shot · 整图必须包含头顶到脚趾 zero-crop · {face: 头部清晰仅用于身份识别, 不主导构图 | body: 形体对焦}）：{ethn} {gender}，{age}` — markdown-bold `**【强制全身】**` 把 full-body contract 也钉在 descriptor 行 (4th anchor 实际上, 但仍在 high-attention prefix 段)。
   - Line -2 (between `_CASTING_REQUIREMENTS_ZH` and `_NEGATIVES_ZH`) = `_TAIL_FRAMING_MANDATE`。
3. 081 的 leading line 文本 (`镜头：full-body wide shot / long shot, ...`) + 082 的 picks-builder 同 line 完全被新 `_LEADING_FRAMING_MANDATE` 替换 — 无 backward-compat shim。

Smoke (4 builder variants all share triple-anchor + descriptor):
- `face_legacy / body_legacy / face_with_picks / body_with_picks` 全部 verified: `lead=True restate=True descriptor=True tail=True tail@-2=True` ✓
- 第一行 = `镜头【强制 MANDATORY · 全身从头到脚】：...` ✓
- 第二行 = `【再次强调 · 必须执行】... ① 头顶 → ② 面部 → ... → ⑩ 脚趾 ...` ✓
- 第三行 = `**【强制全身】**正面全身定妆照 ...` ✓
- 倒数第二行 = `【强制构图 · 最后强调】整图必须 9:16 竖屏 + 头顶到脚趾 zero-crop ...` ✓
- pytest: 15 pass / 3 pre-existing wukong fixture failures (= 082 baseline, 0 regressions)。

Pre-083 leading line (single anchor) + post-082 picks-builder 同 line 完全 superseded。HTTP routes + JSON shapes + endpoint behaviors byte-identical (只 prompt 文本变化, preview pane 显示更长 prompt — 069+070 已支持长 text wrap)。Batch coordination (082) / look bias (077) / minimal wardrobe (080) / look-led classifier (079) / 25% wild-card (074) 全部 unchanged — 新 anchors 仅在 prompt 体的固定位置 inject, 不动 pool 抽样或 dispatch 逻辑。

Auto-updated:
- projects/ai_video_management/libs/infrastructure/writers/actor__chinese_prompt.py — 3 个 module constants + 4 个 builder variant rewrite。
- specs/development/ai_video_management/user_input/revised_prompt.md — header bump 083 + Composed-from 段追加。

No conflicts found in:
- `_LOOK_FEATURE_BIAS_ZH` / `_LOOK_OVERLAY_ZH` / `_BODY_BIAS_BY_ARCHETYPE` / `_BIAS_WILD_PROB` / `_classify_actor_attrs` / `_casting_wardrobe` / pool sampler / batch dispatch — 全部 unchanged。
- `_NEGATIVES_ZH` (081 imperative escalation) — 保留 verbatim, 现在 prompt 中 tail-mandate 与 negatives 双重 framing emphasis 互补。
- 6-dropdown random_dim diversity (deferred phase-2) — 与本 follow-up 正交。
- `actor__writer.py` / queries / commands / DTOs / repository protocol / Pydantic body / TS API / `ActorPoolGenerator.tsx` — 全部不动 (无 wire-shape change)。
- final_specs/spec.md / interview/qa.md / findings/* / validation/* — framing contract 仍是 implementation detail; spec 仅引用 "comp-card 全身 reference" 概念契约。

## Follow-up 082 — 2026-05-17 20:38:12
Source: user_input/follow_ups/082-20260517-203812-batch-pool-diversity.md
Summary: 用户："对一个batch里，除了我explictly选择的外，在同一个batch里不得有重复的，比如我选择的asian，25岁，美丽型的，那这个batch里的10张图都要符合这些，但是我没选择的部分，要强制他们不一样，比如一个嘴大，另一个就一定嘴小，一个眼睛大另一个就一定眼睛小，一个高，另一个就矮，一个丰满另一个就苗条等等"。用户的 4 个例子 (嘴/眼/高矮/丰满苗条) 全部 map 到 7 个 face/body pool；今前 N 个 parallel count=1 calls 各 seed 自己的 RNG, 独立 `_pick_biased` → pool draws 间 collision 是 birthday-problem 概率, 22-element pool × 10 slots 期望 ~4 distinct, 用户看到 "10 张脸都长一样"。

Scope (per user clarification this turn): **Pools-only** within-batch diversity (the 7 face/body pools). Dropdown random_dim diversity deferred. Bias exhaustion strategy: **exhaust bias first, then fall through to full pool** + 074's 25% wild-card retained at batch level.

修法 (4 文件 + 1 新 helper):
1. **`libs/infrastructure/writers/actor__chinese_prompt.py`** 加 2 个 helper + 2 个 new builder:
   - `_batch_sample_pool(batch_rng, pool_len, bias_indices, count, wild_prob=_BIAS_WILD_PROB) -> list[int]`: deterministic batch-coordinated sampler. 算法 — `wild_count = sum(rng.random() < wild_prob for _ in range(count))`; bias 先 shuffle + take `bias_count = count - wild_count`; 不足 fall through 到 full_pool 的未用 indices; wild_count 个 slot 从 full_pool 未用 indices 随机抽; 整体 final shuffle 防 slot_index 与 bias/wild 位置耦合; count > pool_len 时 cycle。Pure deterministic in `(batch_rng state, pool_len, bias_indices, count)` — 同 batch_seed 的 N 个并行 call 各自重算同 list, 各取 slot_index。
   - `_resolve_batch_picks(batch_seed, batch_size, slot_index, look, archetype) -> dict[str,str]`: 一次性 resolve 这个 slot 的 7 个 pool 描述符。skin 不进 bias (074 决策); body bias = look_bias.get('body') or archetype_bias 兜底。
   - `build_face_prompt_with_picks(attrs, seed, archetype, picks) -> str` + `build_body_prompt_with_picks(...)` — 接受 caller-supplied pool picks, 其余字段 (镜头 / 服装 / 画面 / 摄影 / 要求 / 避免) 与 pre-082 build_face_prompt / build_body_prompt 行对齐 (081 framing line 仍在最前)。photo cue 仍 per-slot via `random.Random(seed)`。
2. **`libs/infrastructure/writers/actor__writer.py`**: 加 `ActorPool._build_prompts_for_slot(attrs, seed, archetype, batch_seed, batch_size, slot_index) -> (face_prompt, body_prompt)` dispatcher — 当 3 个 batch 字段全 non-None, 走 `_resolve_batch_picks` + `*_with_picks`; 否则 fallback 到 legacy `_build_face_prompt + _build_body_prompt`。`preview_prompts` + `generate_batch` 签名各加 3 个 optional kwargs (`batch_seed/batch_size/slot_index`), call site 切到 new dispatcher。
3. **`libs/application/dtos/actor__dto.py`**: `GenerateActorsInputCdto` 加 3 个 optional 字段 + lineage comment。
4. **`libs/application/queries/actor__query.py::ActorQuery.preview_prompts`** + **`libs/application/commands/actor__command.py::ActorCommand.generate`**: 转发 3 个 cdto 字段到 pool layer。
5. **`libs/domain/repositories/actor__repository.py::ActorRepository` Protocol**: `preview_prompts` + `generate_batch` 签名加 3 个 optional kwargs (Protocol 必须 match concrete)。
6. **`apps/api/routes/actor__route.py::GenerateActorsBody`** Pydantic body 加 3 个 optional int 字段; `_generate_input` 把 body.archetype + body.batch_seed/batch_size/slot_index 全部映到 CDTO。
7. **`apps/ui/src/api.ts::GenerateActorsRequest`** 加 3 个 optional `batch_seed?/batch_size?/slot_index?` 字段。
8. **`apps/ui/src/components/ActorPoolGenerator.tsx`**: `onPreview` 中 `batchSeed = Date.now()` + `batchSize = count` + 每个 parallel `previewPrompts` call 加 `batch_seed/batch_size/slot_index: i`; 新 `previewBatchRef = useRef<{batchSeed, batchSize} | null>(null)` 把 preview 时的 batch 元数据 stash 起来; `onConfirmGenerate` 的 worker pool 在每次 `generateActors` 调用中 forward `previewBatchRef.current.batchSeed + .batchSize + slot_index: slot - 1`, 保证 Kling 实际渲染的 prompt 与 preview byte-equal。

Smoke (end-to-end via `ActorPool.preview_prompts`):
- batch-coordinated (count=10, look=sinister, batch_seed=7777): 眼/鼻/嘴/眉/轮廓/皮肤/体型 全部 **10/10 distinct** ✓
- legacy uncoordinated 同 setup: 眼睛 4/10, 体型 6/10 (birthday-problem collision) ✓
- bias exhaustion (look=cunning, 2-element lips bias subset, count=10): lips 仍 10/10 distinct (bias 取尽 → fall through to full pool 不重复) ✓
- determinism: `_resolve_batch_picks(12345, 10, 3, 'sinister', 'femme_fatale')` 两次调用 == ✓
- 081 framing line 仍在 prompt 最前 ✓
- pytest: 15 pass / 3 pre-existing wukong fixture failures (= 081 baseline, 0 regressions); legacy CDTO without batch fields 仍 OK (backward compat) ✓

HTTP route paths + response shapes byte-identical (只 request body 加 3 optional 字段)。Worker-pool concurrency / `_reap_incomplete_folders` mtime guard / Kling client / look bias overlay (077) / look-led classifier (079) / minimal wardrobe (080) / 081 full-body framing 全部 unchanged。

Auto-updated:
- projects/ai_video_management/libs/infrastructure/writers/actor__chinese_prompt.py — 2 helpers + 2 builder variants.
- projects/ai_video_management/libs/infrastructure/writers/actor__writer.py — `_build_prompts_for_slot` dispatcher + `preview_prompts` / `generate_batch` kwargs.
- projects/ai_video_management/libs/application/dtos/actor__dto.py — `GenerateActorsInputCdto` 3 字段。
- projects/ai_video_management/libs/application/queries/actor__query.py — forward。
- projects/ai_video_management/libs/application/commands/actor__command.py — forward。
- projects/ai_video_management/libs/domain/repositories/actor__repository.py — Protocol align。
- projects/ai_video_management/apps/api/routes/actor__route.py — `GenerateActorsBody` + `_generate_input`。
- projects/ai_video_management/apps/ui/src/api.ts — `GenerateActorsRequest` 3 字段。
- projects/ai_video_management/apps/ui/src/components/ActorPoolGenerator.tsx — `onPreview` + `previewBatchRef` + worker pool forward。
- specs/development/ai_video_management/user_input/revised_prompt.md — header bump 082 + Composed-from 段追加。

No conflicts found in:
- `preview_diverse_prompts` / `generate_diverse_batch` (follow-up 059 cross-archetype path) — orthogonal, batch coordination 不应用; 留作 phase-2 follow-up 如果需要。
- 6-dropdown random_dim diversity — 用户 explicit chose "pools only", 留待 phase-2。低 cardinality dropdowns (gender ∈ {male, female} with count=10) 仍可能 collide, expected。
- `_classify_actor_attrs` (079) / `_casting_wardrobe` (080) / 081 framing line — 全部 stack 在 batch-coordinated pool draws 之上, 完整保留。
- final_specs/spec.md / interview/qa.md / findings/* / validation/* — batch coordination 是 implementation detail, 概念契约 ("comp-card per-slot prompts") 不变。
- 历史 generated jpg — 不触, user 按需 regenerate 个别 archetype。

## Follow-up 081 — 2026-05-17 20:26:25
Source: user_input/follow_ups/081-20260517-202625-actor-force-full-body-framing.md
Summary: 用户："生成actor是，请强制生成全身从头到脚的全身照"。即使 080 加了 minimal wardrobe + 11-metric body-readability + 头顶到脚趾 framing language, `build_face_prompt` 的开行 `正面全身定妆照（头部对焦）` 和 姿态行 `头部对焦清晰` 仍是 head-emphasis 信号 — Kling 会把它解读为 portrait crop。本 follow-up 把 framing 决策从模型手里拿走 ↓ 钉死在 prompt 高 attention prefix 段。

修法 (`libs/infrastructure/writers/actor__chinese_prompt.py`，5 处微改):
1. **新增首行** `镜头：full-body wide shot / long shot, 9:16 竖屏构图, 头顶到脚趾完整入框, 头部上方 ~5% 顶边, 双脚下方 ~5% 底边, 严禁任何 portrait crop / head-shoulder framing / 半身像 / close-up。` — 插在 `build_face_prompt` + `build_body_prompt` 两个 prompt 体的最前面。Kling 等 caption-style 模型把前导 token 当 compositional anchor；framing 锚在 prefix 比埋在中段（旧 画面: line）有效得多。
2. **`build_face_prompt` 开行重写**：`正面全身定妆照（头部对焦）：{ethn}...` → `正面**全身**定妆照（远景 wide / long shot; 头到脚完整入框; 头部清晰仅用于身份识别, 不主导构图）：{ethn}...`。删 head-emphasis 词 "头部对焦", 改为 explicit wide-shot wording + 主从关系说明。
3. **`build_body_prompt` 开行重写**：同上风格，保留 `形体对焦` (body variant 本就 body-emphasis)，但加 `远景 wide / long shot; 头到脚完整入框` prefix。
4. **姿态行**：两个 variant 都末尾加 `双手 + 双脚 完整入框不可被裁切`。face variant 同时把 `头部对焦清晰` → `头部清晰可辨` (退掉 "对焦" 词)。
5. **画面行重写**：`从头顶到脚趾全身可见（一帧定格不裁切）, 中性纯灰背景, 头部居画上 1/3` → `9:16 竖屏 / 从头顶到脚趾完整可见 / 头部上方留 ~5% 顶边 / 双脚下方留 ~5% 底边 / 头部占画面上 1/5 (留 4/5 给身体) / 中性纯灰背景`。数字 framing 比 1/3 比例更紧, 头部占比 1/5 强制 body 占 4/5。body variant 同样改 + 保留 `形体居画中`。
6. **`_NEGATIVES_ZH` 升级 imperative**：原 `裁切脚部 / 裁切大腿 / 半身构图 / 头肩特写` 段替换为 4 条 **严禁** 子句：(a) 头肩特写 / 半身像 / portrait crop / close-up / 任何裁切头部 / 双手 / 双脚 / 大腿 的构图；(b) 头部 > 整图 1/4 (头部占比过大暗示 portrait framing)；(c) 身体高度 < 整图 70% (身体占比不足暗示 framing 错误)；(d) 手部 / 脚部 越出画面边缘。其余 080 加的 modest-fallback wardrobe 段 + glamour-pose drift 段保留。

Smoke (`build_face_prompt(east-asian/female/26-35/modern-casual, seed=42, archetype=femme_fatale)`):
- 第一行 = `镜头：full-body wide shot / long shot, 9:16 竖屏构图, ...` ✓ (framing 在 prefix)
- 开行无 `头部对焦`, 改为 `（远景 wide / long shot; 头到脚完整入框; 头部清晰仅用于身份识别, 不主导构图）` ✓
- 姿态行末 `双手 + 双脚 完整入框不可被裁切` + 头部 `清晰可辨` (无 "对焦") ✓
- 画面行 9:16 + ~5% margins + 头部 1/5 + 4/5 给身体 ✓
- 避免行 4 个 **严禁** 子句 ✓
- module import + draw deterministic ✓

Pre-081 framing language (头部对焦 / 头部对焦清晰 / 头部居画上 1/3) 完全替换；无 backward-compat shim — Kling/Sora 等下游模型从此次 turn 起收 full-body wide-shot anchored prompt。Look bias (077) + minimal wardrobe (080) + body bias (074) + 25% wild-card (074) + look-led classifier (079) 全部仍正常 fire 在新 framing 之上。HTTP routes + JSON shapes byte-identical。

Auto-updated:
- projects/ai_video_management/libs/infrastructure/writers/actor__chinese_prompt.py — 5 处微改 per 上面 spec。
- specs/development/ai_video_management/user_input/revised_prompt.md — header bump 081 + Composed-from 段追加。

No conflicts found in:
- `_LOOK_FEATURE_BIAS_ZH` / `_LOOK_OVERLAY_ZH` (077) — bias 在 五官 + 综合描述 + 气质 overlay 层, 与 framing 正交。
- `_BODY_BIAS_BY_ARCHETYPE` / `_BIAS_WILD_PROB` (074) — body type bias 仍 fire；framing 不影响 body-pool 抽样。
- `_classify_actor_attrs` (079) — look-led classifier 与 framing 完全 orthogonal。
- `_casting_wardrobe` (080) — wardrobe text 不被 081 触碰。
- `actor__writer.py` preview_prompts seeds 注入 / 9-way 并发 / Kling client / `_reap_incomplete_folders` mtime guard — 全部不动。
- final_specs/spec.md / interview/qa.md / findings/* / validation/* — framing contract 未硬编码在 spec, 概念契约 ("comp-card 全身 reference") 不变。

## Follow-up 080 — 2026-05-17 20:02:56
Source: user_input/follow_ups/080-20260517-200256-actor-minimal-wardrobe-full-body.md
Summary: 用户："生成actor时，请确保生成的actor是全身照，从头到脚，我要看到身材，要知道腿长还是腿短，退直的还是弯的，胸大还是胸小，所以穿越少越好"。把 actor comp-card 服装从 076 的紧身背心 + booty shorts 升到 industry swimwear-standard (运动比基尼 / 赤膊 + 高叉紧身短) — talent-agency fit-cast 标准，最大化 单帧 body-shape 读取。

Numbering note: 本 turn 计划用 slot 079 但发现已被另一个 follow-up "look-led-archetype-classification" 抢占 (11:39:48 timestamp 早于本 turn)，renumber 到 080。

修法 (`libs/infrastructure/writers/actor__chinese_prompt.py`，4 处微改):
1. `_casting_wardrobe('女性')` → "运动比基尼上装（窄肩带细带 + 紧贴胸型 + 完全露肩 / 露上胸 / 露背 / 露腹 / 露腰）+ 高叉紧身运动比基尼下装（高腰线露髋骨 + 高开叉露大腿全长 / 显腿型 / 腿长短 / 腿型直弯 / 大腿内外侧线条 / 臀型）+ 赤足"。`_casting_wardrobe('男性')` → "上身赤膊（露胸肌 / 腹肌 / 肋骨线 / 肩宽 / 腰线 / 腰臀比）+ 紧身贴身运动短裤（高开叉短款露大腿全长 / 显腿型 / 腿长短 / 腿型直弯 / 大腿内外侧线条 / 臀型）+ 赤足"。Docstring 标注 "Per follow-ups 076 + 080" 保 lineage。
2. `_CASTING_REQUIREMENTS_ZH` 形体可辨清单扩展：胖瘦 / 腿长短 / 腿型直弯 / **大腿内外侧线条 / 胸大胸小** / 胸型 / 肩宽 / **腰线** / 腰臀比 / **臀型 / 上身肌肉线条**（新增 5 个 metric 与用户原话 "胸大还是胸小" / 赤膊 male 配套）。"头顶到脚踝" → "头顶到脚趾, 一帧定格不裁切"（脚踝允许 crop 脚, 脚趾强制 toe inclusion）。
3. `build_face_prompt` + `build_body_prompt` 内 `画面:` line: "从头顶到脚踝" → "从头顶到脚趾...（一帧定格不裁切）" — 与 requirements line 对齐。
4. `_NEGATIVES_ZH` 追加 3 段：(a) "裁切脚部 / 裁切大腿 / 半身构图 / 头肩特写" 防 framing 退化；(b) "宽松遮形衣物 / T 恤 / 长裤 / 长裙 / 大衣 / 任何遮挡躯干或大腿轮廓的服装" 防模型回退到 modest fallback；(c) "故意性感化姿势 / 媚态 / 内衣广告感 (本图是 body-reference comp-card, 中性站姿即可)" — 关键：minimal wardrobe 是 body-shape 评估工具, 非 glamour, 姿态保持 follow-up 052 的 自然站立 + 双臂略外开 15° 中性站姿。

Smoke (`build_face_prompt(east-asian/female/26-35/modern-casual, seed=42, archetype=femme_fatale)`): 服装行渲染新比基尼 + 高叉短 verbatim ✓; 画面行渲染 "从头顶到脚趾...（一帧定格不裁切）" ✓; 要求行含新 11-metric body 清单 ✓; 避免行含新 3 段 ✓; module import clean。

Pre-080 wardrobe (076: "黑色紧身运动背心..." + "黑色紧身贴身运动背心...") 完全替换, 无 backward-compat shim。HTTP routes + JSON shapes + endpoint behaviors byte-identical (preview pane 仅显示新 prompt 文本)。历史 generated jpg 不动 (user 可按需重 generate 个别 archetype)。

Auto-updated:
- projects/ai_video_management/libs/infrastructure/writers/actor__chinese_prompt.py — 4 处微改 per spec 上面。
- specs/development/ai_video_management/user_input/revised_prompt.md — header bump 080 + "Composed from" 段追加。

No conflicts found in:
- `_LOOK_FEATURE_BIAS_ZH` / `_LOOK_OVERLAY_ZH` (follow-up 077) — look bias 独立于 wardrobe, 在 五官 + 综合描述 + 气质 overlay 三层正常叠加在新 wardrobe 之上。
- `_BODY_BIAS_BY_ARCHETYPE` / `_BIAS_WILD_PROB` (follow-up 074) — body type bias 仍 fire；新 wardrobe 只换面料量, 不动 archetype 体型分布。
- `_classify_actor_attrs` look-led classification (follow-up 079) — look → archetype 映射逻辑不变；新 wardrobe 在 wardrobe layer 下游 of 该 classifier, 完全正交。
- pose line — unchanged, neutral standing 与 minimal wardrobe 联合保证 body-shape read。
- `actor__writer.py` preview_prompts seeds 注入 / 9-way 并发 / Kling client / `_reap_incomplete_folders` mtime guard — 全部不动。
- `ai_videos/{drama}/characters/cN_*/cN_*.md` (character bibles) — in-story costume reference, 与 casting comp-card 是两条独立 pipeline, 不受影响。
- final_specs/spec.md / interview/qa.md / findings/* / validation/* — 这些只引用 "comp-card body-shape reference" 概念契约, 具体 wardrobe 文本不在 spec 里硬编码, 无需 patch。

## Follow-up 079 — 2026-05-17 11:39:48
Source: user_input/follow_ups/079-20260517-113948-look-led-archetype-classification.md
Summary: 修复 actor preview 综合描述 与用户所选 look 矛盾的 regression。`look=sinister + gender=female` 之前 fall-through 到 `everyman`，synthesis 行变成"市井百姓 烟火气十足"——与"阴邪"完全相反。

Backend:
- `libs/infrastructure/writers/actor__writer.py::_classify_actor_attrs`: rewrote as look-led 4-priority classifier (strict 4-way → gender + look + age/style → gender + look → look-only → fallback).
- `libs/infrastructure/writers/actor__writer.py::_ARCHETYPES`: cross-gendered the follow-up 064 看法 (sinister/cunning → femme_fatale; seductive → leading_warm; righteous → ingenue_kind; innocent → youth_fresh) 让每个 look 在每个性别都有锚定 archetype。

Smoke-test passed on 10 edge cases including user's exact bug (sinister female → femme_fatale; was everyman) + legacy 4-way path intact (handsome male 18-25 ancient → leading_hero).

## Follow-up 078 — 2026-05-17 19:28:26
Source: user_input/follow_ups/078-20260517-192826-character-ref-4s-truncate-2s.md
Summary: 角色 reference turntable 时长 2.9s → 4s（下游 Seedance 等 reference 上传上限放宽，多 ~38% on-screen 时间做身份捕捉），同时锁定「前 2s 必须自包含」契约 — 中文 「一」/「二」必须在 2.0s 前完成发声 + 镜头回正到正面，以对齐 `ai_video_management` 已有 短角色合辑 `ShotConcatBuilder._ffmpeg_concat` 的 `_CONCAT_SEGMENT_S = 2.0` 切片边界 + ✂ 截到 2s 按钮 (`_TRUNCATE_DURATION_S = 2.0`) 的下游截取。Arabic 「1, 2, 3」→ 中文「一, 二, 三」；动作 beats 由三段 (0-1 / 1-2 / 2-2.9) 重排为四段 (0-1 / 1-2 / 2-3 / 3-4)，3-4s 新增 1s 面部特写定格作为 face viewer 的 final lock。

**No code change to `character_video__writer.py`.** Shot-char concat 已在 follow-up 054 引入的 `_CONCAT_SEGMENT_S = 2.0` + ffmpeg `-filter_complex trim=duration=...` 路径上自动 trim 每段到 2s。本 follow-up 仅 reaffirm 该行为为 canonical contract，并把 prompt 模板的 0-2s 信息密度配合该 2s 切片。

Numbering note: 此 slot 原排到 076 但发现 077 entry (look-dominates-feature-bias) 引用了 orphan 076（指 `actor__writer.py` 内 wardrobe 注释的待回填）—— 为避免主题冲突，新文件 renumber 至 078。slot 076 留待 future 回填 wardrobe / framing / `_classify_actor_attrs` 兜底。

Auto-updated:
- .claude/agent_refs/project/ai_video.md — rule #12.5 v4 → v5: 2.9s → 4s + 中文「一, 二, 三」+ 4-segment timed beats + 前 2s 自包含契约 + 负向 `不要 超过 2.9s` → `不要 超过 4s（v5）/ 不要 把 "一" / "二" 延后到 2s 之后`；schema 段、locked-fields 段、设计取舍段、bottom 配音对照表 (3 → 4 行)、attribution footer 全部同步。
- ai_videos/mozun_chongsheng/characters/c{1..10}_*/c{N}_*.md — 全部 10 个角色文件按新 schema patched: 文件说明 line + section header + 内嵌 ```text``` fence 内 (动作 / 台词 / 节奏 / 时长 / 负向) + bottom 配音对照表。批处理脚本 `/tmp/patch_chars.py` (临时, 未 ship) idempotent 跑了一遍；c10 之前已部分手工 migrate，仅补 section header。
- specs/ai_video/mozun_chongsheng/user_input/follow_ups/019-20260517-192826-character-ref-4s.md — 跨项目 sibling follow-up，应用同一规则到 mozun_chongsheng 角色文件 + 自身 revised_prompt.md + changelog.md。
- specs/development/ai_video_management/user_input/revised_prompt.md — 追加 078 段（"Composed from" + "Last regenerated" header bump，描述 4s/2s 契约 + auto-truncate 既存代码路径 + cross-project 联动）。

No conflicts found in:
- projects/ai_video_management/libs/infrastructure/writers/character_video__writer.py — 已存在的 `_CONCAT_SEGMENT_S = 2.0` + `_TRUNCATE_DURATION_S = 2.0` 即用户要求的 "auto-truncate to 2s then concat"，无需改。
- projects/ai_video_management/apps/ui/* — 截到-2s 按钮 + 生成角色合辑 按钮 文案 / 行为不变（"2s" 文案与新契约一致）。
- specs/development/ai_video_management/final_specs/spec.md, interview/qa.md, findings/*, validation/* — 这些没有引用具体的 character ref 时长数字（仅引用 ai_video task_type 的 cross-cutting 规则，那条规则已在 agent_refs 中 patched）。
- specs/ai_video/mozun_chongsheng/{final_specs,findings,validation}/* — grep 确认 0 个 2.9s 引用，无需 patch。changelog.md 与历史 follow-ups (015 / 016 / 017) 中的 2.9s 引用是历史记录，保留不动。

## Follow-up 077 — 2026-05-17 19:22:20
Source: user_input/follow_ups/077-20260517-192220-look-dominates-feature-bias.md
Summary: 用户报"在角色生成是，预览显示的prompt跟我所要的有比较大的出入，我在选项中已经选择了要淫邪的，但是预览里的10个prompt都跟淫邪不太相关，你可以在眼睛大小，鼻子形状等等细节自由发挥，但整体需要按我的要求来"。根因：075 把 prompt 改成结构化中文后，仅 `体型` 一行按 archetype bias，其余 五官/轮廓/皮肤 全部 uniform 随机 — 即使 archetype 命中 `villain_cold`，`综合描述` 一行压不住 7 行 uniform 随机；池里有 阴邪向 descriptor (凌厉/狐眼/凤眼/挑眉冷峻/薄唇紧抿 等) 但 uniform 抽到概率低，10 个 prompt 跑下来大多是 大眼/桃花/樱桃小嘴 之类与 sinister 无关组合。

修法：在 `libs/infrastructure/writers/actor__chinese_prompt.py` 加 `_LOOK_FEATURE_BIAS_ZH` (5 个 character-archetype look slug × 6 个 pool 的 index 子集) + `_LOOK_OVERLAY_ZH` (5 条 ≥10 字中文气质句); `build_face_prompt` + `build_body_prompt` 把 5 个 五官+轮廓 行从 `_pick` 切到 `_pick_biased(look_bias.get(pool))`; body bias 优先用 look bias，兜底 archetype；选 5 个 character-look 时在 `综合描述` 之后追加 `气质：{overlay}` 行。25% wild-card 保留 — `0.75^6 ≈ 18%` 概率全 bias 命中，大多数 actor 仍有 1-2 个 wild-card feature 保 within-batch 多样性（"细节自由发挥"），但 整体气质 + 综合描述 + 气质 overlay 三层叠加，10 个 preview prompt 都能感受到所选 look。皮肤保留 uniform (074 决策 — 跨-archetype skin variety 最大化)。8 个物理 look (handsome/beautiful/cute/mature/rugged/soft/aristocratic/fierce) byte-identical to pre-077 — `look_bias = {}` 时 `_pick_biased` 退化 uniform，无 `气质：` 行。

Smoke (sinister look male, 30 seeds, archetype=None — 等效用户最常见 case 即 look 命中但 age/style 随机所以 `_classify_actor_attrs` 走 `everyman` 兜底): 描述行匹配 sinister 关键词 30/30 vs 同样 setup 的 handsome look 18/30；10 sinister seeds → 5 distinct 眼睛 descriptor (variety 保留)；handsome look prompt assert `'气质：' not in p` ✓。

Auto-updated:
- projects/ai_video_management/libs/infrastructure/writers/actor__chinese_prompt.py — 新 `_LOOK_FEATURE_BIAS_ZH` + `_LOOK_OVERLAY_ZH` 字典；`_BIAS_WILD_PROB` docstring 注明 077 复用；`build_face_prompt` + `build_body_prompt` 切 5 个 五官+轮廓 行到 `_pick_biased(look_bias.get(...))` + 选 character-look 时追加 `气质：{overlay}` 行 + body bias 优先 look bias 兜底 archetype。
- specs/development/ai_video_management/final_specs/spec.md — FR-9j 末尾追加 077 段：5 character-archetype look 触发 per-pool bias + 气质 overlay；25% wild-card preserved；8 物理 look byte-identical to pre-077。
- specs/development/ai_video_management/user_input/revised_prompt.md — `Composed from` + `Last regenerated` 双 header bump 加 077 段，描述 look bias map + overlay map + smoke 结果 + Discovery note (in-code "follow-up 076" 引用但 follow-up 076 文件不存在 — 历史遗留，留待回填)。

No conflicts found in: interview/qa.md, findings/dossier.md, validation/* (validation 层不动；prompt 内容的 acceptance criterion 是 "prompt 上 wire" — 仍然成立), final_specs/promoted.md, validation/promoted.md, 既有 5 个 character-look 的下游 (archetype 反查 / migrate_archetypes / ActorView / ActorGrid filter 都不读 prompt 内容), 8 个物理 look 全部 (`_pick_biased` 退化 uniform，byte-identical to pre-077)，所有 053 + 064 + 071 + 074 + 075 之前的 actor-pool follow-up (无 wire 行为冲突)。

Out-of-band (not fixed in this follow-up): `actor__writer.py` line 332/354/356/390 + `actor__writer.py` line 1358/1471 都有 "Per follow-up 076" comment 引用但 `specs/development/ai_video_management/user_input/follow_ups/076-*.md` 文件不存在 — 历史遗留 orphan reference。一次回填可写一个 076 entry 描述 075 之后的 wardrobe (comp-card 紧身露肩 + 露大腿) + 全身 framing (头顶到脚踝) + `_classify_actor_attrs` 兜底 这三处实际改动。本 follow-up 不回填。

## Follow-up 075 — 2026-05-17 17:51:00
Source: user_input/follow_ups/075-20260517-175100-chinese-structured-prompt.md
Summary: 把发给 Kling 的所有 actor-generation prompt 全部改为 **结构化中文**，按用户指定格式：眼睛/鼻子/嘴巴/眉毛/轮廓/皮肤/体型 + 综合描述 (妖艳/正值/...) + 服装/摄影/避免。Kling 是快手中文模型，对中文 prompt 支持优于英文；follow-up 072 之前的 `(中文)` 失败仅因 English 主体内 parens-CJK 切换破 tokenizer，纯中文 prompt 无此问题。

New file (per SRP): `libs/infrastructure/writers/actor__chinese_prompt.py`:
- 7 个中文 variance pools (每池 ≥ 20 条覆盖大小/形状/颜色多维度):
  - `_EYES_ZH` (22): 含 桃花/丹凤/鹿/狐/卧蚕/凤/杏 全套 Chinese 眼型
  - `_NOSE_ZH` (22): 含 高挺/驼峰/蒜头/挺直/小巧/塌/鹰钩/K-beauty 标准
  - `_LIPS_ZH` (22): 樱桃小嘴/薄/厚/丰满嘟嘴/咬唇/古典樱唇 + 唇形 + 厚度
  - `_BROW_ZH` (22): 剑/柳叶/远山/卧蚕/上挑/平直/古典蛾眉 + 粗细 + 弧度
  - `_CONTOUR_ZH` (22): 方/V字/鹅蛋/圆/瓜子/国字/心形/婴儿肥/骨感/刀削 + 颧骨
  - `_SKIN_ZH` (22): 颜色 (白皙→乌黑) + 质地 (玻璃/水光/哑光/婴儿肌/雀斑/沧桑)
  - `_BODY_ZH` (22): **新增体型池** — 高矮 + 胖瘦 + 整体姿态 (用户要求 "形体的描述, 高矮胖瘦之类的")
- `_PHOTOGRAPHY_ZH` (10) 中文相机 cue (佳能 EOS R5 / 索尼 / 富士 / 哈苏 / 柯达 Portra / iPhone …)
- `_SYNTHESIS_BY_ARCHETYPE` 10 entries: archetype slug → 中文 综合描述 (e.g., `femme_fatale` → "一位妖媚妩媚的女配, 风情万种, 美艳动人, 致命诱惑")
- `_BODY_BIAS_BY_ARCHETYPE` 10 entries: 体型 bias per archetype (leading_hero → 高挑/魁梧/健硕; femme_fatale → 高挑/纤瘦/丰满/曲线/娇媚; etc.) + 25% wild-card fallthrough preserved from 074
- `build_face_prompt(attrs_dict, seed, archetype) -> str`: emits 13-line structured Chinese
- `build_body_prompt(attrs_dict, seed, archetype) -> str`: same structure + 灰色 T 恤 + 黑色运动短裤 industry comp-card uniform (preserved from 052) + 9:16 full-figure framing
- 中英文映射 dicts (`_AGE_ZH`/`_ETHNICITY_ZH`/`_GENDER_ZH`/`_STYLE_ZH`) for the 角色描述 + 服装 lines
- `_NEGATIVES_ZH`: 中文 negative 段 (避免 塑料感/蜡像感/卡通比例/过度磨皮/对称完美脸/AI 同质化/影楼美化/网红脸)

`actor__writer.py` changes:
- `_build_face_prompt(attrs, variance)` → `_build_face_prompt(attrs, seed, archetype)`; delegates `build_face_prompt(attrs.to_dict(), seed, archetype)`
- `_build_body_prompt(attrs, variance)` → `_build_body_prompt(attrs, seed, archetype)`; delegates `build_body_prompt(attrs.to_dict(), seed, archetype)`
- 4 call sites (preview_prompts / preview_diverse_prompts / generate_batch / generate_diverse_batch) 丢 `variance = _variance_for(...)` 直接 `self._build_face_prompt(attrs, seed, archetype)` (or `spec.slug` for diverse 路径) — Python 脚本一次性 replace 完成 (2+2 = 4 sites)
- English `Variance` machinery (`_VARIANCE_*` pools / `_variance_for` / `_ARCHETYPE_FEATURE_BIAS` / `_pick_biased` / `_LOOK_ENRICHED`) 现为 dead code 对 wire prompt 内容；留在 source 不删 (deferred cleanup — follow-up 075 out of scope)
- `_CJK_PARENS_RE` strip 留在 `_variance_for` 内但 no longer load-bearing — 071 的 English pool 已不上 wire

Smoke (sample face prompt for femme_fatale, seed=42):
```
角色描述：东亚 女性，30 岁左右
眼睛：端庄秀眼, 双眼皮, 杏眼, 温柔贤淑
鼻子：小巧鼻型, 精致玲珑, 鼻头微翘
嘴巴：樱桃小嘴, 薄唇, 唇形精致
眉毛：平直眉, 韩式眉, 温柔大气
轮廓：长脸型, 五官立体, 高级感
皮肤：深棕色, 巧克力质感, 性感浑厚
体型：高大魁梧, 健壮型男, 肌肉发达
综合描述：一位妖媚妩媚的女配, 风情万种, 美艳动人, 致命诱惑
服装：中国古装, 仙侠武侠风
摄影：尼康 Z9 105mm f/1.4, 超自然渲染, 不平滑皮肤
要求：人像写真, 自然光, 真实质感, 8K 高清, 抓拍随意感, 真实毛孔, 自然不对称
避免：塑料感皮肤, 蜡像感, 卡通比例, 过度磨皮, 对称完美脸, AI 生成同质化脸, 影楼美化, 千篇一律的网红脸
```

Pytest: 18 pass / 5 pre-existing wukong fixture failures (=074 baseline, 0 regressions); `import apps.api.main` + `import apps.api.asgi` boot clean.

Out of scope (deferred):
- Removing dead English variance machinery (`_VARIANCE_*` pools 27 个 + `_variance_for` + bias maps + helpers) — would shrink `actor__writer.py` 2300 → ~600 行；SRP/file-size flag 持续标记。
- Per-五官 archetype bias on the Chinese side (currently 5 of 7 sections uniform random; only 体型 has bias). 综合描述 carries archetype direction; tightening 五官 bias is future follow-up if 妖艳/英俊 不够 consistent.
- Frontend prompt-preview UI 自动更新 — `PromptPreviewModal` 会显示新的中文结构 prompt (069+070 已让 modal 支持 multi-line/wrap 显示 long text)。

Auto-updated:
- `projects/ai_video_management/libs/infrastructure/writers/actor__chinese_prompt.py` (NEW, ~250 行)
- `projects/ai_video_management/libs/infrastructure/writers/actor__writer.py`:
  - `_build_face_prompt` 签名 + 函数体重写 (delegate to ZH builder)
  - `_build_body_prompt` 签名 + 函数体重写 (delegate to ZH builder)
  - 4 个 call sites 改 `_variance_for` + 旧 builder → 新 builder 直接 invocation
- `specs/development/ai_video_management/user_input/follow_ups/075-20260517-175100-chinese-structured-prompt.md` (NEW)
- `specs/development/ai_video_management/user_input/revised_prompt.md` — header bumped (next)
- `specs/development/ai_video_management/final_specs/spec.md` / `validation/*` — 不需 surgical patch；纯 wire-content 语言切换 + 内部结构化，HTTP shapes byte-identical (frontend 收到的 preview prompt 现是中文)。

No conflicts found in:
- follow-up 074 (within-archetype diversity)：本 follow-up 把 074 的 wild-card + skin 扩展从 English path 搬到了 Chinese path (_BODY_BIAS_BY_ARCHETYPE 中 25% wild-card 保留；skin 不在 bias 保 uniform random — 跨 archetype skin variety 最大化)。
- follow-up 073 (reap mtime threshold)：并发 race fix 与 prompt 内容正交。
- follow-up 072 (CJK strip)：strip 仍存活 (legacy guard) 但不再 load-bearing — 新 Chinese 直接上 wire 不经 strip。
- follow-up 052 (face+body dual generation)：face + body 共享 seed → 共享身份锚 (五官+体型) 仍 preserved；body comp-card 灰色 T 恤 + 黑色短裤 wardrobe lock 保留 (Chinese 表达)。
- follow-up 053 (10-archetype taxonomy)：`_SYNTHESIS_BY_ARCHETYPE` + `_BODY_BIAS_BY_ARCHETYPE` 用 archetype slug 与 053 完全一致；archetype 行为不变。
- follow-up 064/051 (unified mode + DDD)：command/route 层不动；wire format 改变对上层透明。
- follow-ups 001-068：HTTP routes + JSON shapes byte-identical。

## Follow-up 074 — 2026-05-17 17:28:56
Source: user_input/follow_ups/074-20260517-172856-within-archetype-diversity-skin-eyeshape.md
Summary: 用户反馈 within-archetype 演员差异性还是不够 (e.g. 妩媚 women 都长一样)。三步走解决：(1) 扩 skin_tone (10→22, 全色谱 alabaster→ebony) + skin_texture (8→21, 全 tactile spectrum)，覆盖用户提的 皮肤白/皮肤黑。(2) 加 5 个 Chinese 眼型 到 EYES pool (22→27): 桃花眼/杏眼/鹿眼/狐眼/卧蚕。(3) `_pick_biased` 加 `_BIAS_WILD_PROB = 0.25` wild-card fallthrough — 25% 概率 archetype bias 被忽略走全 pool uniform。6 个 biased 五官 全 archetype-biased 概率 = 0.75^6 ≈ 18% → 大多数演员有至少一个 wild 五官 break sameness。Skin pool 不进 bias map (保留 uniform random) → 跨 archetype skin variety 最大化，正是用户想要的。

Pool expansions:
- `_VARIANCE_SKIN_TONE`: 10 → 22 (+ alabaster, translucent moonlight, cream rice, peachy rose-flushed, golden-honey, caramel, chestnut, umber, cocoa, ebony, deep mahogany, neutral-medium)
- `_VARIANCE_SKIN_TEXTURE`: 8 → 21 (+ freckled constellation, glass K-beauty, porous realistic, chok-chok dewy, scarred lived-in, ruddy windburn, matte velvet, silken satin, doll-flawless, sun-aged crinkled, pearlescent moonlit, olive-velvet matte, vellum parchment)
- `_VARIANCE_EYES`: 22 → 27 (+ 桃花眼/杏眼/鹿眼/狐眼/卧蚕，中文标在 parens 内做 in-source docs；072 strip 在 wire 上去掉 parens)

Wild-card mechanic:
- 新 module-level `_BIAS_WILD_PROB: float = 0.25`
- `_pick_biased(rng, pool, biased)` 改为 `if biased and rng.random() >= _BIAS_WILD_PROB: ... else: return rng.choice(pool)` — 25% 概率全 pool uniform random，否则 archetype biased
- Pure deterministic — same seed reproduces same choice
- 6 biased facial picks → P(all archetype-biased) = 0.75^6 ≈ 18% → 82% 演员有至少一个 wild 五官

Archetype eye-shape bias 扩展 (5 archetype 加新眼型 indices):
- `leading_warm`: + 22 (桃花眼) / 23 (杏眼) / 24 (鹿眼) / 26 (卧蚕) — 温润如玉 scholar
- `ingenue_kind`: + 23 (杏眼) / 24 (鹿眼) / 26 (卧蚕) — kind doe-eyed
- `ingenue_lively`: + 22 (桃花眼) / 25 (狐眼) / 26 (卧蚕) — lively flirty
- `femme_fatale`: + 22 (桃花眼) / 23 (杏眼) / 25 (狐眼) — 妩媚 textbook eye vocabulary
- `youth_fresh`: + 23 (杏眼) / 24 (鹿眼) / 26 (卧蚕) — fresh innocent
- 其它 5 archetype (leading_hero / villain_cold / sage_elder / martial_drifter / everyman) 不显式加新眼型 — 通过 wild-card fallthrough 仍能命中 ~25%

Smoke (30 femme_fatale gens):
- unique skin-tones seen: 17/22 (palette 横扫 alabaster→ebony) ✓
- unique eye-shapes seen: 8 (含 桃花眼 9× / 狐眼 8× / 杏眼 11× / catlike 12× / phoenix 6× / dark intense 7×) ✓
- CJK leaks in wire: 0/30 (072 strip 保留) ✓
- 18 pass / 5 pre-existing wukong fixture failures (=073 baseline, 0 regressions) ✓
- main+asgi boot clean ✓

Pre-074 同样 30 gens 大约只会出现 ~4 unique skin tones (small pool) + ~4 unique eyes (narrow bias)。差异化 step-change 明显。

Auto-updated:
- `projects/ai_video_management/libs/infrastructure/writers/actor__writer.py`:
  - `_VARIANCE_SKIN_TONE` 加 12 新条目 (10→22)
  - `_VARIANCE_SKIN_TEXTURE` 加 13 新条目 (8→21)
  - `_VARIANCE_EYES` 加 5 新中文眼型条目 (22→27)
  - 新 `_BIAS_WILD_PROB: float = 0.25` 常量
  - `_pick_biased` 函数体重写 (加 wild-card fallthrough)
  - `_ARCHETYPE_FEATURE_BIAS` 5 archetype 的 "eyes" 子集扩展加新眼型 indices
- `specs/development/ai_video_management/user_input/follow_ups/074-20260517-172856-within-archetype-diversity-skin-eyeshape.md` (NEW)
- `specs/development/ai_video_management/user_input/revised_prompt.md` — header bumped (next)
- `specs/development/ai_video_management/final_specs/spec.md` / `validation/*` — 不需要 surgical patch；纯 prompt 内容多样性扩展，HTTP shapes byte-identical。

No conflicts found in:
- follow-up 073 (reap mtime threshold)：并发 race fix；与本 follow-up 的 prompt 多样性扩展正交。
- follow-up 072 (CJK strip)：本 follow-up 新加的中文眼型 (桃花眼 etc.) 仍依赖 072 的 strip — 已 smoke-tested 0 leak。
- follow-up 071 (feature pools + bias)：本 follow-up 在 071 的 bias 框架上加 wild-card + 加新眼型 + 扩 skin。
- follow-ups 052-053-064 (face+body / diverse mode / unified mode)：所有上层不变。
- follow-ups 001-068：HTTP routes + JSON shapes byte-identical。

## Follow-up 073 — 2026-05-17 17:21:07
Source: user_input/follow_ups/073-20260517-172107-reap-mtime-threshold-concurrent-race.md
Summary: 并发 race-condition bugfix。用户 6 张里 2 张失败 `[Errno 2] No such file or directory` 写 jpg 时。根因：前端 (per follow-up 064 + 059 worker-pool) 并行发 N 个 `count=1` 请求；每个请求进 `generate_batch` 顶部都 run `_reap_incomplete_folders`，该 reaper 无 mtime 判断 — 删除任何无 jpg 的 actor 文件夹，包括 sibling 并发请求刚 allocate 但还在等 Kling HTTP (30-120s) 的文件夹。修法：reaper 加 mtime threshold (5 分钟，安全覆盖 Kling face 120s + body 120s worst-case)。

Fix:
- 新加 `_REAP_MIN_AGE_SECONDS: float = 300.0` 模块常量
- `_reap_incomplete_folders` 每个 candidate 加 guard: `if entry.stat().st_mtime > cutoff: continue` 其中 `cutoff = time.time() - _REAP_MIN_AGE_SECONDS`；OSError on stat 也 skip
- 既有 keep-if-has-jpg 规则 (follow-ups 018/027/033) 完整保留

Smoke (临时目录三场景):
- 刚 mkdir 的 fresh folder → 不再被 reap ✓ (修复 race)
- mtime 回拨过 300s 的 stale folder → 仍被 reap ✓ (genuine orphan cleanup 保留)
- 含 jpg 的 folder 无论 age → 不被 reap ✓ (keep-if-has-jpg 保留)
- 18 pass / 5 pre-existing wukong fixture failures (=072 baseline, 0 regressions)

Auto-updated:
- `projects/ai_video_management/libs/infrastructure/writers/actor__writer.py`:
  - 新加 `_REAP_MIN_AGE_SECONDS: float = 300.0` 在 JPEG_QUALITY 后
  - `_reap_incomplete_folders` 加 mtime guard 与解释 docstring
- `specs/development/ai_video_management/user_input/follow_ups/073-20260517-172107-reap-mtime-threshold-concurrent-race.md` (NEW)
- `specs/development/ai_video_management/user_input/revised_prompt.md` — header bumped (next)
- `specs/development/ai_video_management/final_specs/spec.md` / `validation/*` — 不需要 surgical patch；纯并发 race 修复，HTTP shapes / endpoint contract / actor-folder schema 全部 byte-identical。

Class-of-bug note: 任何 "scan-then-act" pattern 跨并发调用都要么用 lock (这里 over-engineering) 要么靠 mtime/sentinel 防误删 sibling 工作。如果未来 reap 想做更强 (e.g., 检测整个 batch 失败后立即 cleanup 而非等 300s)，可加 explicit per-folder sentinel file (`.in_progress` marker) + 删除在 write_bytes 成功后 — 本 follow-up 选 mtime 简化方案。

No conflicts found in:
- follow-up 072 (CJK-in-prompt strip) / 071 (feature pools + bias)：纯 prompt 内容改动 / archetype 抽样改动，与 reaper/race 正交。
- follow-up 059 (diverse mode worker pool) / 064 (unified mode 并行 preview→confirm)：本 follow-up 修的就是这两 follow-up 引入的并发 pattern 暴露出的 reaper race；workflow / UX 不变。
- follow-up 052 (face+body dual gen 30-120s 各)：300s threshold 已覆盖最坏 worst-case (face 120 + body 120 + assembly buffer)。
- follow-up 027 (race-safe id 分配 via mkdir(exist_ok=False) + reap moved into generate_batch)：本 follow-up 是 027 reaper 设计的 follow-on bugfix — 027 假设 reap 仅 cleanup 已-orphaned；并发 worker pool 引入后该假设不成立。
- follow-ups 001-058：HTTP routes + JSON shapes byte-identical；行为变化仅是 reap 更保守 (从不立删，等 5 分钟)。

## Follow-up 072 — 2026-05-17 17:12:15
Source: user_input/follow_ups/072-20260517-171215-strip-cjk-annotations-from-kling-prompt.md
Summary: Bugfix to follow-up 071。UI 报 "失败 6 张 / #1: 500 HTTP 500 ..." — 全是 Kling API 拒绝 prompt (per-slot HTTP 500，surfaced through `result.errors` 的 `http_failed: …` 条目，不是 Python 异常)。根因：071 给新 pool 条目埋了 CJK-in-parens 注释作为 in-source docs (e.g. ` (高挺鼻梁)`, ` (小眼睛)`, ` (蒜头鼻)` 等 9 处)，但这些条目直接 join 进 `features_text` 上 wire 到 Kling，Kling-v1 silently 拒绝 → 500 per slot。修法：assembly 时一次性 strip。源 docs 保留。

Fix:
- 新加 module-level `_CJK_PARENS_RE = re.compile(r"\s*\([^)]*[一-鿿][^)]*\)")` (matches CJK Unified Ideograph U+4E00–U+9FFF in parens with optional leading space)
- `_variance_for` 末尾改 `features_text = _CJK_PARENS_RE.sub("", ", ".join(parts))`
- 源条目不动 — `(高挺鼻梁)` 等仍在 pool 定义里供 devs 看映射关系

Smoke:
- `_CJK_PARENS_RE.sub('', '...nose... (高挺鼻梁), ...eyes (小眼睛)')` → `'...nose..., ...eyes'` ✓
- 6 seeds × 4 archetype-branches (含 None) = 24 combos，每个 `features_text` CJK 字符数 = 0 ✓
- 18 pass / 5 pre-existing wukong fixture failures (=071 baseline, 0 regressions)
- main+asgi boot clean

Auto-updated:
- `projects/ai_video_management/libs/infrastructure/writers/actor__writer.py`:
  - 加 `_CJK_PARENS_RE` 模块常量 (放在 `_VARIANCE_NEGATIVE_ROTATION` 后)
  - `_variance_for` 中 `features_text = ", ".join(parts)` → `features_text = _CJK_PARENS_RE.sub("", ", ".join(parts))`
- `specs/development/ai_video_management/user_input/follow_ups/072-20260517-171215-strip-cjk-annotations-from-kling-prompt.md` (NEW)
- `specs/development/ai_video_management/user_input/revised_prompt.md` — header bumped (next)
- `specs/development/ai_video_management/final_specs/spec.md` / `validation/*` — 不需要 surgical patch；纯 wire-content sanitization fix，HTTP shape 不变。

Class-of-bug note: 任何 bake 非-ASCII 字符进 LLM/text-to-image prompt 都要 sanitize。Kling 静默拒绝 (无明确 error code 解释)；下次类似集成应该 (a) ASCII-only by convention 或 (b) sanitize at prompt-build (本 follow-up 选 b — 保留 in-source 多语言 docs)。如果未来 Kling-v2/3 支持 CJK，移除 strip 即可。

No conflicts found in:
- follow-up 071 (feature pools + archetype bias)：本 follow-up 是 071 的 bugfix；071 的 pool expansion + bias map 全部保留并正常工作 — 只是 wire content 现在干净 ASCII。
- follow-up 069 (prompt preview card polish) / 070 (markdown pre overflow)：纯前端，与 backend prompt sanitization 正交。
- follow-ups 052-053-064 (actor body / diverse mode / unified mode + 5 new look enriched)：`_LOOK_ENRICHED` 不含 CJK，不受 strip 影响。
- follow-ups 001-068：HTTP routes + JSON shapes byte-identical；fix 仅影响 prompt 字符串内容。

## Follow-up 071 — 2026-05-17 17:02:53
Source: user_input/follow_ups/071-20260517-170253-feature-pools-expand-archetype-bias.md
Summary: 演员生成 prompt 更深的多样性 + archetype 连贯性。两个 coupled changes 到 `libs/infrastructure/writers/actor__writer.py`:
(1) 6 个面部五官 variance pools 全部扩到 ≥20 条 — eyes 14→22 (含大眼/小眼/圆眼/泪眼); nose 10→21 (含蒜头鼻/驼峰鼻/高挺鼻梁); jawline 10→22; cheekbones 9→20; brow 10→21; lips 10→20。新条目用 inline parentheses 标中文 (e.g. `(蒜头鼻)`)。原有条目全保留。
(2) 新增 `_ARCHETYPE_FEATURE_BIAS: dict[str, dict[str, tuple[int, ...]]]` 10 archetype → pool_name → preferred indices map。`_variance_for(seed, gender, archetype=None)` 签名加 `archetype` 参数；给定时面部五官 picks 走 `_pick_biased(rng, pool, biased_indices)` helper (filter to subset then random.choice)；不给或 unknown 时回退到 uniform random。

Bias 设计示例：
- `leading_hero` (英俊男主气场冷峻): jawline 5 indices (square / chiseled / Roman / catlike / K-beauty), eyes (1, 2, 4, 10, 15 = 丹凤眼 + deep-set + piercing + dark intense + 小眼), nose (aquiline / Roman / 高挺鼻梁 / chiseled / K-beauty), lips thin/balanced/tight.
- `femme_fatale` (妖艳女配): jawline (V-shaped / heart / swan-neck / catlike), eyes heavy-lidded + 丹凤眼 + catlike, lips Bardot / bee-stung / pouty.
- `ingenue_kind` (清纯善良女主): jawline soft/oval/apple-cheek/fawn-curve, eyes 大眼 + 圆眼 + wide innocent + double-eyelid, nose petite/snub/button/ski-jump.
- 7 more archetypes (leading_warm, ingenue_lively, villain_cold, sage_elder, martial_drifter, everyman, youth_fresh) 同样 dict shape; 全 10 个都有 bias 条目。

Implementation: 一次性 Python script `_apply_069.py` (本 turn 后删除) 用 regex 替换 6 个 pool 定义 + insert bias map after `_ARCHETYPE_BY_SLUG` + 修改 `_variance_for` 签名和函数体。然后 4 处 `_variance_for(...)` 调用点 (`preview_prompts`, `preview_diverse_prompts`, `generate_batch`, `generate_diverse_batch`) 用 Edit 修改 forward `archetype`：preview/generate 路径用 `archetype=archetype` (from kwarg) — diverse 路径用 `archetype=spec.slug` (per-slot ArchetypeSpec)。`preview_prompts` 签名加 optional `archetype: str | None = None` kwarg。

Out-of-scope (deferred — SRP/file-size 已 flag):
- 把 variance pools 抽到独立文件 (`libs/infrastructure/writers/actor__variance_pools.py` 或 `libs/domain/value_objects/actor__variance.py` — 它们是 business knowledge 应在 domain): `actor__writer.py` 现 ~2200 行，未来 stage-5 抓。
- 非面部 pools (hair, skin, expression, lighting, mood) 的 archetype bias — 用户只问 五官，其它保持 uniform random。
- Frontend dropdown 不需改 — diverse mode 已通过 `_distribute_archetypes` 驱动 archetype。

Smoke test:
- 6 pool sizes verified: jawline 22, cheekbones 20, brow 21, nose 21, lips 20, eyes 22。
- `_ARCHETYPE_FEATURE_BIAS` 10 archetype keys ✓。
- `_variance_for(seed=42, gender='male')` (no archetype) → uniform output (soft oval jaw + porcelain cheeks 等)。
- `_variance_for(seed=42, gender='male', archetype='leading_hero')` → "powerful Roman-bust jawline" + "sharply angled cheekbones" (bias indices 7 + 3 命中) ✓。
- `_variance_for(seed=42, gender='female', archetype='femme_fatale')` → "elongated swan-neck jawline" + "sharply angled cheekbones" (bias indices 12 + 3 命中) ✓。
- `python -m pytest tests/` — 18 pass / 5 pre-existing wukong fixture failures (= 070 baseline, 0 regressions)。

Auto-updated:
- `projects/ai_video_management/libs/infrastructure/writers/actor__writer.py`:
  - 6 个 _VARIANCE_{JAWLINE,CHEEKBONES,BROW,NOSE,LIPS,EYES} pool definitions 扩展 (旧 entries 保留 + 新 entries 追加)。
  - 新 _ARCHETYPE_FEATURE_BIAS dict (10 archetype × 6 pool × ~5-8 indices each) 插在 _ARCHETYPE_BY_SLUG 后。
  - 新 _pick_biased helper function。
  - _variance_for 签名 + body 重写以 forward archetype + 用 bias。
  - 4 个 _variance_for(...) call sites + preview_prompts 签名 forward archetype。
- `specs/development/ai_video_management/user_input/follow_ups/071-20260517-170253-feature-pools-expand-archetype-bias.md` (NEW)。
- `specs/development/ai_video_management/user_input/revised_prompt.md` — header bumped (next)。
- `specs/development/ai_video_management/final_specs/spec.md` / `validation/*` — 不需要 surgical patch；纯 prompt 内容扩展 + 内部 archetype bias 实现，HTTP shapes byte-identical，0 endpoint 改动。

No conflicts found in:
- follow-up 070 (markdown pre no horizontal scroll) / 069 (prompt preview card polish)：纯前端，与 backend variance 扩展正交。
- follow-up 068 (SRP infra exceptions extracted)：本 follow-up 不动 exception classes，新增的 _pick_biased helper 是 pure function 不需要 errors 文件。
- follow-up 067 (look enum sync) + 064 (unified mode + 5 新 look 值)：bias map 用 archetype slug 而非 look slug — 与 look 扩展正交；新 look 值会通过 `_LOOK_ENRICHED` 在 prompt 中展开，与 facial-feature bias 互补。
- follow-up 053 (diverse mode + 10 archetype): 本 follow-up 在 053 已有的 10 archetype 基础上加深 bias 到 facial 层；`_ARCHETYPES` tuple 不动 — 只是为每个 slug 加额外的 `_ARCHETYPE_FEATURE_BIAS` entry。
- follow-up 052 (actor body image + diversity strategy)：variance dataclass + 17-pool 微特征不动 — 本 follow-up 给其中 6 pool 加深度 + 加 bias，其它 11 pool 保持 uniform。
- follow-ups 001-051：所有 HTTP routes + JSON shapes byte-identical；prompt 内容更丰富 (用户感知就是图更多样 + archetype 更连贯)。

## Follow-up 070 — 2026-05-17 17:00:51
Source: user_input/follow_ups/070-20260517-170051-markdown-pre-no-horizontal-scroll.md
Summary: Reader 内 markdown-rendered shotXX.md / 角色 ref / 等 fenced ``` ```text ``` ``` 代码块仍有横向滚动条 — follow-up 069 仅修了 `PromptPreviewModal` 内 prompt 卡片，没动 Reader 渲染 markdown 时的 `<pre>` 元素。三处 `<pre>` 容器 `.markdown-view pre` / `.code-view pre` / `.jsonl-line pre` 都改 `white-space: pre-wrap` + `overflow-wrap: anywhere` + `word-break: break-word` + `overflow-x: hidden`（替代旧的 `overflow-x: auto`）— 长 prompt 自然换行无横条；换行符仍由 pre-wrap 保留不破多行 prompt 结构。

Frontend only:
- `apps/ui/src/styles.css`:
  - `.markdown-view pre`: 删 `overflow-x: auto`；加 wrap 三件套 + `overflow-x: hidden`；line-height 1.6→1.65。
  - `.code-view pre`: 同上 wrap 策略。
  - `.jsonl-line pre`: `white-space: pre` → `pre-wrap`；删 `overflow-x: auto`；加 wrap 三件套。
- 零 JSX / 后端 / endpoint / spec FR 改动。

Safety:
- pre-wrap 保留 `\n`：multi-line YAML / JSON / shot prompt 结构（每个 `字段: 值` 一行）不被破坏。
- 复制粘贴行为不变 — wrap 仅视觉；剪贴板内容是 raw text。
- `overflow-wrap: anywhere` 在 long URL 中间也会 break；本场景 shot prompt 不放 URL，可接受。

## Follow-up 069 — 2026-05-17 16:49:15
Source: user_input/follow_ups/069-20260517-164915-prompt-preview-card-polish-no-overflow.md
Summary: `PromptPreviewModal` 每张 prompt card 视觉优化 + 强制无横向滚动条。三层 overflow 防御保证 2000+ 字 prompt 不出横条：(a) `.prompt-preview-card` outer `overflow: hidden`；(b) `.prompt-preview-body` `overflow-x: hidden + overflow-y: auto + max-height: 360px` 内滚；(c) `.prompt-preview-toggle` / `.prompt-preview-attrs` / `.prompt-preview-body` 三处都加 `overflow-wrap: anywhere + word-break: break-word`。同步美化：圆角 4→6、padding 8/10→12/14、background `bg-toolbar`→`bg-panel`、hover 加 `border-strong + 阴影`、`<ol decimal inside>` → `list-style: none`（与 meta 行 "第 N 张" 重复 marker 删）、seed pill (圆角 10 + 1px border)、attrs 加底色 + 边框 + padding 5/9、details 原生 marker 隐藏自定义 ▸/▾ 箭头、body line-height 1.5→1.7 + font-size 12→12.5、panel max-width 900→980 / width 90vw→92vw。

Frontend only:
- `apps/ui/src/styles.css` `.prompt-preview-*` 9 个 class block 重写（panel / hint / list / card / meta / seed / attrs / toggle / body）。
- 零 JSX / 后端 / endpoint / spec FR 改动。
- 跨浏览器: `::marker` + `::-webkit-details-marker` 双写覆盖 Safari + Chromium + Firefox。

User-input:
- `user_input/revised_prompt.md`: composed-from + Last regenerated narrative for 069。
- `user_input/follow_ups/069-20260517-164915-prompt-preview-card-polish-no-overflow.md` (NEW; originally 068 — 与用户 parallel 068 (SRP-extract-infra-exceptions) 撞号，本 follow-up renumber 到 069)。

## Follow-up 068 — 2026-05-17 16:44:19
Source: user_input/follow_ups/068-20260517-164419-srp-extract-infra-exceptions.md
Summary: 应用 SRP 到 infrastructure：exception class 不再混在 writer/reader 文件里，全部抽到 `libs/infrastructure/errors/{aggregate}__error.py`（与 `libs/domain/errors/` 镜像）。43 个 exception class 从 8 个 writer/reader 文件抽出到 7 个 errors 文件。Writer/reader 用 `from libs.infrastructure.errors.X import (...)` 重新 import 以保持向后兼容（commands 仍可 `from libs.infrastructure.writers.X import SomeException`）。

Common-level rule 加 (`agent_refs/project/development.md` §1 + `CLAUDE.md` § Project rules):
- **Single Responsibility Principle — one concern per file**：exception 不在 writer；DAO dataclass 不在 writer (`libs/infrastructure/daos/`)；DTO 不在 command/query (`libs/application/dtos/`)；Pydantic request body 不在 command/query (route handler)。

Exception extractions (43 总数):
- `writers/actor__writer.py`: 6 (InvalidAttribute, GenerationDirMissing, ActorNotFound, ActorAlreadyDeleted, ActorDeleteTargetExists, ActorDeleteFailed) → `errors/actor__error.py`
- `writers/casting__writer.py`: 2 (InvalidActorId, InvalidRole) → `errors/casting__error.py`
- `writers/character_video__writer.py`: 8 (InvalidPath, NotFound, FfmpegMissing 共享 + NotCharacterVideo, TruncateFailed, NotShotMd, NoCharacterTable, ConcatFailed) → `errors/character_video__error.py`
- `writers/downloads__writer.py`: 1 (DownloadsDirMissing) → `errors/downloads__error.py`
- `writers/file__writer.py` + `readers/file__reader.py`: 9 (UnsupportedExtension, FileTooLarge, InvalidBodyEncoding, OutsideSandbox, MissingIfUnmodifiedSince, StaleWrite from writer; FileTooLarge, OutsideSandbox, UnsupportedExtension from reader — dedup) → `errors/file__error.py`
- `writers/frame__writer.py`: 5 (InvalidPath, NotFound, NotVideo, FfmpegMissing, ExtractFailed) → `errors/frame__error.py`
- `writers/media__writer.py`: 12 (InvalidPath, NotFound, NotMedia, AlreadyArchived, NotInArchive, AlreadyDeleted, NotInAiVideos, NotInDeleted, TargetExists, MoveFailed, InvalidDramaPath, DramaNotFound) → `errors/media__error.py`

Implementation: one-shot Python script `_extract_errors.py` (deleted after this turn) scanned each writer/reader, regex-extracted `^class Xxx(Exception):` blocks (including multi-line bodies like `StaleWrite.__init__`), built per-aggregate errors files with proper docstrings, and inserted `from libs.infrastructure.errors.X__error import (...)` at top of each rewritten writer. `# noqa: F401` on re-imports because external callers (commands) still resolve `from libs.infrastructure.writers.X import SomeException` via the writer's re-export.

Domain side unchanged: `libs/domain/errors/{aggregate}__error.py` already exists per follow-up 056. Naming distinction preserved — domain errors are `*Error` (semantic, raised by commands for app-layer concerns), infra exceptions are bare names (raised by infra primitives for filesystem/HTTP/subprocess failures); commands catch infra → re-raise as domain.

Out of scope (deferred):
- DAO dataclass extractions to `libs/infrastructure/daos/{aggregate}__dao.py` (e.g., TruncateResult, ConcatResult, MoveResult, RenameResult, GenerateResult, ActorInfo, …). Rule is in place to flag at next stage-5 review.
- Command rewrites to import from errors files directly (currently they import from writer; that still works via re-export). Mechanical cleanup, orthogonal.

Smoke test:
- `python -c "import every libs/* module"` — 0 errors
- `python -c "import apps.api.main; import apps.api.asgi"` — boot clean (still relevant after follow-up 066 fix)
- `python -m pytest tests/` — 18 pass / 5 pre-existing wukong fixture failures (=066/067 baseline, 0 regressions)
- `grep -E "^class \w+\(Exception\):" libs/infrastructure/writers/*.py libs/infrastructure/readers/*.py` — 0 matches (acceptance gate passes)
- `find libs/infrastructure/errors -name "*.py" -not -name "__init__.py" | wc -l` = 7

Auto-updated:
- `.claude/agent_refs/project/development.md` §1 — 新增 SRP paragraph (4 concrete extractions listed) 放在 dependency-arrow 段后、file-size guideline 前。
- `CLAUDE.md` § Project rules — 新增 SRP bullet 引用 development.md §1。
- `projects/ai_video_management/libs/infrastructure/errors/{actor,casting,character_video,downloads,file,frame,media}__error.py` (7 NEW files, 43 class definitions).
- `projects/ai_video_management/libs/infrastructure/writers/*.py` 7 files + `readers/file__reader.py` — 各加 `from libs.infrastructure.errors.X__error import (...)` re-export，原 inline exception class definitions 删除。

No conflicts found in:
- follow-up 067 (look enum domain/infra sync)：纯 enum extension，与 SRP exception extraction 正交。
- follow-up 066 (main/asgi create_app import fix)：纯 import path bugfix，本 follow-up 不动 main/asgi。
- follow-up 065 (routes split + file-size rule)：本 follow-up 是 65/66 系列的姊妹 — SRP 是 "one concern per file" 的更深刻表达，file-size 是其表象之一。
- follow-ups 052/053/054 (actor body image / diverse mode / character_video)：新 exception class（如果有）会自动落入正确的 errors 文件，无 conflict。
- follow-ups 001-064：所有 commands 仍按旧路径 import exceptions from writers (re-export 保留 back-compat)，HTTP routes + JSON shapes byte-identical。

## Follow-up 067 — 2026-05-17 16:35:05
Source: user_input/follow_ups/067-20260517-163505-look-enum-domain-infra-sync.md
Summary: 修 follow-up 064 漏的第二份 `LOOK_OPTIONS`。064 把 5 个新 look 值（righteous / sinister / seductive / cunning / innocent）只加到 infrastructure 层 `actor__writer.py::LOOK_OPTIONS`，但 domain 层 `actor__valueobject.py::LOOK_OPTIONS` 仍是原 8 项；application layer 的 `ActorQuery.preview_prompts` / `ActorCommand.generate` 先调 `ActorAttrs.validate()`（domain）→ `InvalidActorAttributeError` → routes 映射 400 invalid_attribute → 用户看到 "预览失败: 400 invalid_attribute"。

Fix:
- `libs/domain/value_objects/actor__valueobject.py::LOOK_OPTIONS` frozenset 加 5 个 slug `righteous` / `sinister` / `seductive` / `cunning` / `innocent`；inline 注释提醒 MUST stay in sync with infrastructure 层 LOOK_OPTIONS。

Smoke test:
- `ActorAttrs(look="righteous"|...).validate()` 5 个新值全部 pass ✓
- `ActorAttrs(look="unknown_xyz").validate()` 仍正确 raise InvalidActorAttributeError ✓

Class-of-bug note: DDD enum-duplication anti-pattern — 6 个 closed enums (ETHNICITY / GENDER / AGE_RANGE / LOOK / STYLE / RESOLUTION) 每个都在 domain + infra 各定义一份；任何扩展 must touch both。Long-term cleanup: infra 应 `from libs.domain.value_objects.actor__valueobject import LOOK_OPTIONS` 而非自定义。本 follow-up 不做结构 refactor，仅修 064 漏的具体 mismatch。

No frontend / spec FR / endpoint changes.

## Follow-up 066 — 2026-05-17 16:29:55
Source: user_input/follow_ups/066-20260517-162955-fix-main-asgi-create-app-import.md
Summary: Bugfix to follow-up 065. `apps/api/main.py:13` + `apps/api/asgi.py:16` 还在 `from apps.api.routes import create_app` 旧位置 — 但 `apps/api/routes` 现在是 per-aggregate routes 包，`create_app` 实际在 `apps/api/app_factory.py` (since follow-up 051)。一行修：两处 import 改 `from apps.api.app_factory import create_app`。Pytest 漏抓因为 `tests/conftest.py:make_app` 已在 065 中修过；`make run-backend` (走 main.py) 才触发 ImportError。

Auto-updated:
- `projects/ai_video_management/apps/api/main.py` — line 13 import path fix。
- `projects/ai_video_management/apps/api/asgi.py` — line 16 import path fix。
- `projects/ai_video_management/specs/development/ai_video_management/user_input/follow_ups/066-...md` (NEW)
- `projects/ai_video_management/specs/development/ai_video_management/user_input/revised_prompt.md` — header bumped (next).
- `specs/development/ai_video_management/final_specs/spec.md` / `validation/*` — 不需要 surgical patch；纯 import-path fix，行为零变化。

Smoke test:
- `python -c "import apps.api.main"` — 0 errors。
- `python -c "import apps.api.asgi"` — app constructs OK, title='ai_video_management'。
- `python -m pytest tests/` — 18 pass / 5 pre-existing wukong fixture failures (与 065 baseline 完全一致，0 regressions)。

Class-of-bug note: 这是 follow-up 065 的回滚-recovery 步骤里未跑遍的 import site。065 用 Python regex sweep 改了 `from libs.infrastructure.X` 路径但 `from apps.api.routes import create_app` 是 `apps.*` 不在那个 sweep 范围；conftest.py 后来手动修了，main.py + asgi.py 漏。未来可加 stage-5 smoke: `python -m apps.api.main --no-reload` 跑 1 秒收 SIGINT — 现在的 boot_smoke 测试用 `make_app()` 路径，跳过了 main.py / asgi.py 入口。

No conflicts found in:
- follow-up 065 (routes split + file-size rule)：本 follow-up 是 065 routes-split 工作的 import-site-完整性 bugfix；065 的所有 contracts/layout 全部保留。
- follow-ups 062/063/064 (前端 UI changes / unified mode / shot concat tweaks)：纯前端 / 内容契约，与 backend boot fix 正交。
- follow-up 051 (create_app moved to app_factory)：本 follow-up 终于把 main.py + asgi.py 也对齐到 app_factory 位置（051 时移过 routes.py 但忘了同步 main/asgi import — 该 import 一直 broken 但未被 pytest 抓到，因为 conftest 单独 import path）。

## Follow-up 065 — 2026-05-17 16:22:02
Source: user_input/follow_ups/065-20260517-162202-split-routes-by-aggregate-file-size-rule.md
Summary: 双重改动：(1) 加文件大小规则 (`< 100 行 preferable, split by sub-concern when bigger`) 到 `agent_refs/project/development.md` §1。(2) 拆分 `apps/api/routes.py` (847 行) 到 `apps/api/routes/{aggregate}__route.py` 8 个 per-aggregate 文件 + `_helpers.py` + `__init__.py` (combined router)。同时清理本 turn 开局发现的 OLD/NEW 路径混乱状态 (5 flat infra 文件 / 11 OLD-path imports / container.py + agent_refs §1 + CLAUDE.md 都被回滚到 pre-051 状态)。

Routes split (apps/api/routes/):
- tree__route.py: 18 行 (GET /api/tree)
- file__route.py: 81 行 (GET/PUT /api/file)
- media__route.py: 204 行 (serve / archive / unarchive / delete / hard_delete / rename + 6 method_not_allowed)
- frame__route.py: 54 行 (POST /api/extract-frames)
- downloads__route.py: 44 行 (POST /api/import-from-downloads)
- actor__route.py: 238 行 (generate / generate-diverse / preview-prompts / preview-diverse / list / delete / assignments + 7 method_not_allowed + helpers)
- casting__route.py: 105 行 (read / assign / unassign)
- character_video__route.py: 84 行 (truncate / concat-shot)
- _helpers.py: 55 行 (file_security_headers, method_not_allowed, actor_assigned_409, map_move_failure)
- __init__.py: 30 行 (combines 8 sub-routers)

File-size rule (common-level, in `agent_refs/project/development.md` §1):
- Guideline: `< 100 行 preferable`, split direction matches layer's existing role taxonomy
- Hard cap `~1000 行` 无清晰 sub-concern boundary = stage-5 `warning` (not blocker)
- Aggregates with legitimately complex business logic (variance pools / prompt assembly) may exceed
- Examples: routes.py → routes/{aggregate}__route.py; bulky *__writer.py 按 operation 切分 if no shared state

Pre-turn recovery work (codebase was in inconsistent OLD/NEW state):
- Detected: `apps/api/{container,asgi,main,routes}.py`, `apps/api/routes.py`, `libs/infrastructure/{actor_pool,casting,downloads__importer,...}.py`, `agent_refs/project/development.md` §1, `CLAUDE.md` § Project rules — 全被回滚到 pre-051 状态
- BUT `libs/{application,domain,infrastructure}/` 子目录 + apps/api/app_factory.py + 我这 turn 写的 apps/api/routes/ 都还在 (NEW layout exists alongside OLD)
- Forward-fix per user 选择：
  - Moved 5 flat infra files into sub-folders (casting__writer, file__writer, file__reader, tree__reader, origin_host__middleware)
  - Deleted 5 superseded flat infra files (actor_pool, downloads__importer, frame__extractor, media__archiver, media__renamer) — writers/ 子目录已有 newer versions (含 follow-up 052/053/054 work)
  - Deleted apps/api/routes.py (新 routes/ folder takes over)
  - Bulk import rewrite: 17 subs across 7 files (apps/api/asgi.py + main.py + container.py + tests + libs/infrastructure/writers/casting__writer.py)
  - Rewrote apps/api/container.py: 12 Factory providers (post-061 aggregate Q/C wiring with `wiring_config = packages=["apps.api.routes"]` per 062)
  - Restored agent_refs/project/development.md §1 sub-bucketing tree + file-per-aggregate + one-class-per-Q/C + routes-mirror rules
  - Restored CLAUDE.md § Project rules bullets (solution-layout mandate + commands-via-domain + file-size guideline)

Note on NOT restored: follow-ups 051/056/060/061 had broader common-ref work (§6b empty-application-layer blocker, §11b validation grep checks, §3 application-layer rewrite, §4 file-pattern table) — those were ALSO rolled back this turn but NOT re-restored. The codebase enforces the rules; the documentation just doesn't currently cite them. Future cleanup can re-add if desired.

Smoke test:
- `python -c "import every module under libs/"` — 0 errors
- App constructs OK (41 routes via 12 Q/C aggregate classes wired via Container)
- `python -m pytest tests/` — 18 pass / 5 pre-existing wukong fixture failures (identical to baseline; 0 regressions)
- `wc -l apps/api/routes/*.py` — every per-aggregate file ≤ 238 lines (vs old 847-line single file)
- `wiring_config = packages=["apps.api.routes"]` — all per-aggregate route modules auto-wired

Common refs:
- `.claude/agent_refs/project/development.md` §1 — restored sub-bucketing tree (4 layers × role sub-folders) + file-per-aggregate / one-class-per-Q/C / routes-mirror rules + NEW file-size guideline.
- `CLAUDE.md` § Project rules — restored solution-layout / commands-via-domain bullets + NEW file-size guideline bullet.

Project-scoped (specs/development/ai_video_management/):
- `user_input/follow_ups/065-20260517-162202-split-routes-by-aggregate-file-size-rule.md` (NEW)
- `user_input/revised_prompt.md` — header bumped (after this commit)
- `final_specs/spec.md` / `validation/*` — 不需要 surgical patch；routes/ 拆分是内部结构，HTTP 行为零变化。

Auto-updated:
- `.claude/agent_refs/project/development.md` — §1 sub-bucketing 恢复 + file-size 规则。
- `CLAUDE.md` — § Project rules bullets 恢复 + file-size guideline。
- `projects/ai_video_management/apps/api/routes/` (NEW dir + 10 files)
- `projects/ai_video_management/apps/api/routes.py` (DELETED)
- `projects/ai_video_management/apps/api/container.py` (rewritten — 12 aggregate Q/C Factory providers + `packages=` wiring)
- `projects/ai_video_management/apps/api/{asgi,main}.py` (import path fix + `packages=` wiring)
- `projects/ai_video_management/libs/infrastructure/{actor_pool,downloads__importer,frame__extractor,media__archiver,media__renamer}.py` (DELETED — superseded by sub-folder versions)
- `projects/ai_video_management/libs/infrastructure/{casting__writer,file__writer,file__reader,tree__reader,origin_host__middleware}.py` → moved to sub-folders
- `projects/ai_video_management/libs/infrastructure/writers/casting__writer.py` — internal imports fixed (actor_pool / media_renamer → writers/ paths)
- `projects/ai_video_management/tests/{conftest,test_*}.py` — import path updates (create_app from app_factory, BoundOrigin from common.origin, infra paths to sub-folders)

No conflicts found in:
- follow-up 062 (confirm-send modal) / 063 (dropdown labels) / 064 (shot concat + unified mode)：纯前端 / 内容契约，与 routes split 正交。
- follow-up 061 (one-class-per-Q/C)：本 follow-up 在 061 的 aggregate Q/C 单类基础上对 routes 做同样的 per-aggregate 拆分 — pattern 一致。
- follow-up 060 (libs file-per-aggregate)：routes/ 现在 mirror application/{queries,commands}/ 的 per-aggregate file 命名。
- follow-up 056 (sub-bucketing)：routes/ 是同样的 per-role sub-folder 模式，apps/api/ 内的应用。
- follow-up 051 (DDD layering)：routes/ 内每 handler 仍 inject aggregate Q/C 并 call method (per 061 convention)；零 infra import。
- follow-ups 001-050 + 052-058：所有 HTTP routes + JSON shapes byte-identical；routes 拆分 + file-size 规则仅文档/结构变化。

## Follow-up 064 — 2026-05-17 15:34:14
Source: user_input/follow_ups/064-20260517-153414-unified-mode-random-defaults-look-extension.md
Summary: 合并 standard / diverse mode 为一；每个属性下拉加 🎲 随机 sentinel 作 default；扩 look 枚举加 5 个角色性格值（正义 / 阴邪 / 妩媚 / 狡诈 / 天真）；删除 mode toggle radio。Backend `preview_prompts` 加 optional `seeds` 参数（previously N 并行 count=1 调用因毫秒精度 `time.time()` 撞同 base_seed → 同 prompt → 同图）。前端 onPreview 给每个 slot 滚 random（仅对 `__random__` 字段） + 显式 `seeds: [Date.now()+i]` + `Promise.all` 并行 N 个 `previewPrompts({count: 1, ...})`，聚合成 `PromptPreviewResult`。Confirm 路径从 preview entries 取 per-slot resolved attrs。

Backend:
- `libs/infrastructure/writers/actor__writer.py`:
  - `LOOK_OPTIONS` 加 5 slug: righteous / sinister / seductive / cunning / innocent。
  - 新 `_LOOK_ENRICHED: dict[str, str]` 映射 5 新 slug 到 enriched English prompt fragment（旧 8 slug 保留 bare adjective behavior 经 `.get(slug, slug)` fallback）。
  - `_build_face_prompt` + `_build_body_prompt` 用 `_LOOK_ENRICHED.get(attrs.look, attrs.look)` 替代 raw `attrs.look`。
  - `preview_prompts` 签名加 `seeds: list[int] | None = None`，validate `len(seeds) == count` + 全 int；providing → per-slot seed = seeds[i]；omitted → fallback base_seed + i.
- `libs/domain/repositories/actor__repository.py`: `preview_prompts` Protocol 同步 seeds 参数。
- `libs/application/queries/actor__query.py` `ActorQuery.preview_prompts`: plumb `input_cdto.seeds` 到 `pool.preview_prompts`。

Frontend:
- `apps/ui/src/api.ts`:
  - `ATTR_OPTIONS.look` append 5 new slug。
  - 新 `ATTR_LABELS_ZH: { [K in keyof typeof ATTR_OPTIONS]: Record<string, string> }` 6 字段全中文映射（含 5 新 look slug：正义 / 阴邪 / 妩媚 / 狡诈 / 天真）。
  - 新 export `RANDOM_SENTINEL = "__random__"` + `rollRandomAttr<K>(field)` helper。
  - 新 interface `PromptPreviewSlot { seed, prompt, body_prompt?, attrs? }`；`PromptPreviewResult.prompts` 类型从 `{seed, prompt}[]` → `PromptPreviewSlot[]`。
  - `GenerateActorsRequest` 加 optional `archetype?: string | null` (forward-compat with future archetype-tagging via per-slot generate)。
- `apps/ui/src/components/ActorPoolGenerator.tsx`:
  - 删除 mode state + radio toggle (`mode === "standard"` / `mode === "diverse"`)。
  - 5 个 attr state 默认值 `useState<string>(RANDOM_SENTINEL)`（resolution 仍默认 normal — 混合 1024/2K/4K 输出 rarely 是用户想要的）。
  - 每个 `<select>` 第一个 `<option value={RANDOM_SENTINEL}>🎲 随机</option>` + 后续具体 options 用 `ATTR_LABELS_ZH[field][o]` 显示中文。
  - `onPreview` 重写：roll random per-slot per-field，N parallel `previewPrompts(count=1, seeds=[base+i])`，聚合 `PromptPreviewResult` 含每 slot 的 resolved attrs。
  - `onConfirmGenerate` worker：从 `previewSnapshot.prompts[slot-1].attrs` 取 per-slot resolved attrs 传给 `generateActors`。
  - `setPreview(null)` 在 onConfirmGenerate 启动 worker pool 前（follow-up 062 carry-over）。
  - 移除 backdrop `onClick={onCloseRequest}` + footer "关闭" button（follow-up 058 carry-over）。
  - Count input switch to `type="text" inputMode="numeric"` + countText string state + derived count + 三重 event guard（follow-up 055 + 057 carry-over）。
- `apps/ui/src/styles.css`: 加 `.prompt-preview-attrs` (monospace muted)。

Spec / validation: deferred batch.

User-input:
- `user_input/revised_prompt.md`: composed-from + Last regenerated 重写为 064。
- `user_input/follow_ups/064-20260517-153414-unified-mode-random-defaults-look-extension.md` (NEW)。

## Follow-up 063 — 2026-05-17 15:31:00
Source: user_input/follow_ups/063-20260517-153100-generator-dropdown-chinese-labels.md
Summary: ActorPoolGenerator 6 个下拉菜单 option 文本汉化（民族 / 性别 / 年龄段 / 外貌气质 / 风格 / 画质）。`<option value>` 保留 slug；仅显示中文。已 bundled 入 follow-up 064 落地。

## Follow-up 062 — 2026-05-17 15:22:34
Source: user_input/follow_ups/062-20260517-152234-confirm-send-close-preview-show-progress.md
Summary: 修 "点击确认发送后 UI 没反应" 的 bug。`onConfirmGenerate` 启动 9-worker pool 但从不调 `setPreview(null)`，预览模态遮住 ProgressPanel。`apps/ui/src/components/ActorPoolGenerator.tsx::onConfirmGenerate`：在 busy guard 之后立刻 `setPreview(null)` —— 关闭预览模态让 ProgressPanel 浮上来。已 bundled 入 follow-up 064 落地（previewSnapshot 局部变量保留 plan，setPreview(null) 触发 unmount）。

## Follow-up 045 — 2026-05-14
Source: user_input/follow_ups/045-20260513-231500-env-file-location-and-asgi-mismatch.md
Summary: Backend boot 失败 `RuntimeError: kling env keys missing` 的两层修复：(1) `apps/api/asgi.py` 的 env-path bug — 残留 `Path(__file__).resolve().parent.parent / ".env"` 来自原 `backend/libs/asgi.py`，在新路径 `apps/api/asgi.py` 下解析到 `apps/.env`（高了一层），与 `main.py` 的 `apps/api/.env` 不一致；改为 `parent / ".env"` 对齐。(2) 创建 `apps/api/.env` 包含 `KLING_ACCESS_KEY` + `KLING_SECRET_KEY`（用户私下提供，已通过 `git check-ignore` 确认被 repo root `.gitignore` line 138 catches；密钥值本身**不**写入任何 spec / changelog / 提交文件）。

Auto-updated:
- projects/ai_video_management/apps/api/asgi.py — `Path(__file__).resolve().parent.parent / ".env"` → `Path(__file__).resolve().parent / ".env"`，与 `main.py` 一致。
- projects/ai_video_management/apps/api/.env — 新建（**untracked**, gitignored），包含 KLING_ACCESS_KEY + KLING_SECRET_KEY 用户私下提供的值。
- specs/development/ai_video_management/user_input/revised_prompt.md — `Last regenerated` header bumped；`Composed from` 列表更新到 001–044 + 045。

Smoke verification: `python -c "from apps.api.asgi import app; ..."` 报告 `asgi build OK, routes: 36`，`KLING_ACCESS_KEY loaded: True`，`KLING_SECRET_KEY loaded: True`，并且 `git ls-files apps/api/.env` 返回空（未追踪）。

No conflicts found in: final_specs/spec.md, validation/*, libs/common/env_loader.py（已正确容忍 FileNotFoundError）, apps/api/main.py（路径表达式已正确）. Spec acceptance unchanged — 045 is an implementation gap fix, not a behavior change.

## Follow-up 044 — 2026-05-13 23:05:00
Source: user_input/follow_ups/044-20260513-230500-missing-lib-dramas-ts.md
Summary: 修 Vite import-analysis 错误 `Failed to resolve import "../lib/dramas" from "src/components/ActorView.tsx"`. follow-up 043 item #9 把 `extractDramas` / `findChild` / `DramaChoice` 从 `ActorGrid.tsx` 抽取到 `apps/ui/src/lib/dramas.ts`，但抽取目标文件从未被写入；ActorGrid.tsx + ActorView.tsx 的 `../lib/dramas` import 因此解析失败。新建 `apps/ui/src/lib/dramas.ts` 含 043 之前 commit (5abfd1a) 的原始 inline 实现——byte-for-byte 等价，零行为变化。

Auto-updated:
- projects/ai_video_management/apps/ui/src/lib/dramas.ts — 新建，包含 `DramaChoice` interface + `extractDramas(tree)` + `findChild(node, name)`。
- specs/development/ai_video_management/user_input/revised_prompt.md — `Last regenerated` header bumped to 2026-05-13 23:05:00；`Composed from` 列表归并到 001–043 + 044。

No conflicts found in: final_specs/spec.md, validation/*, projects/ai_video_management/apps/ui/src/components/{ActorView,ActorGrid}.tsx（imports 已是 `../lib/dramas`，无需修改）. Spec/AC unchanged — 044 fixes an implementation gap, not a behavior change; 043's spec walk and acceptance still apply.

## Follow-up 043 — 2026-05-13 22:47:37
Source: user_input/follow_ups/043-20260513-224737-assign-from-actor-page-character-link.md
Summary: ActorView 新增"🎬 角色分配 (N)"区块 + 级联 drama→role dropdown + assign/unassign 行内按钮；后端 `Casting.assign` / `unassign` 同步维护 `ai_videos/{drama}/characters/{role}/_cast.md`（含 face 图 markdown 链接 + 演员档案链接）；`POST /api/actors/delete` 从 cascade-unassign 改为 refuse-if-assigned；`POST /api/archive-media` / `POST /api/delete-media` 对 `_actors/{id}/` 下路径同样 409 if assigned；新 endpoint `GET /api/actors/assignments`。一个 actor 可分配到多个 drama+role，同一 (drama, role) 上仅一个 actor（casting.md upsert 已保证）。

Backend:
- `libs/casting.py`:
  - 新常量 `CAST_LINK_FILE_NAME = "_cast.md"`、`_ACTOR_ID_SHAPE_RE`。
  - `Casting.assign()` 末尾追加 `_write_character_link(drama_dir, role, actor_id, notes)` — character folder 不存在则静默跳过，否则原子写 `_cast.md`（temp+os.replace），内容 Chinese metadata 表 + 内嵌 `![face]` + 演员档案链接 + 维护注释。
  - `Casting.unassign()` 末尾追加 `_remove_character_link(drama_dir, role)` — best-effort `unlink(missing_ok=True)`。
  - `Casting.unassign_actor_everywhere()` 内循环增加 `_remove_character_link` 调用（保留方法供 admin 工具用，endpoint 不再调）。
  - 新方法 `find_assignments_for_actor(actor_id)`：扫所有 drama 的 casting.md，返回 `[{drama, role, notes, character_folder, character_folder_exists}, ...]` 按 (drama, role) 排序；shape-validation 失败抛 `InvalidActorId`。
  - 新静态方法 `_build_character_link_body(drama, role, actor_id, notes, face_filename)`：返回完整 markdown body。
  - `__all__` 加 `CAST_LINK_FILE_NAME`。
- `libs/actor_pool.py`:
  - 新公开方法 `actor_face_filename(actor_id) -> str | None`：wraps `_find_actor_jpg`，返回 jpg 的 bare filename；用于 `_cast.md` 内嵌图相对路径计算。
- `libs/api.py`:
  - `POST /api/actors/delete` 重写：先调 `casting.find_assignments_for_actor`；非空 → 409 `{kind:"actor_is_assigned", assignments:[...]}` 不动文件夹；空 → 原 `actor_pool.delete_actor` 路径，响应 `unassigned: []`（保留字段空数组兼容 v1 client）。`casting.unassign_actor_everywhere` 不再调用。
  - 新 endpoint `GET /api/actors/assignments?actor_id=...`：调 `find_assignments_for_actor` → 200 / 400 invalid_actor_id / 405 method_not_allowed。
  - 新 inner helper `_refuse_if_actor_assigned(path)`：若 path 形如 `ai_videos/_actors/actor_NNNN/...`，extract actor_id 并查 `find_assignments_for_actor`；非空返 `JSONResponse(409, ...)` 否则 None。
  - `POST /api/archive-media` 与 `POST /api/delete-media` 在入口处调 `_refuse_if_actor_assigned(body.path)`；非 None 直接返回。

Frontend:
- `src/lib/dramas.ts` (NEW)：抽出 `extractDramas` + `findChild` + `DramaChoice` 类型；ActorGrid + ActorView 共享。
- `src/components/ActorGrid.tsx`：移除本地 `extractDramas` / `findChild` 与 `DramaChoice` interface；import 共享版本；行为完全相同。
- `src/api.ts`：新增 `ActorAssignment` / `ActorAssignmentsResult` interface + `fetchActorAssignments(actorId)` 函数。
- `src/App.tsx`：`<Reader>` 调用追加 `tree={tree}` prop。
- `src/components/Reader.tsx`：`ReaderProps` 加 `tree: TreeNode | null`；`<ActorView>` 调用追加 `tree={tree}`。
- `src/components/ActorView.tsx`:
  - 新 import `useCallback`/`useEffect` + `castingAssign`/`castingUnassign`/`fetchActorAssignments`/`ActorAssignment` + `extractDramas`/`DramaChoice` + `TreeNode`。
  - Props 加 `tree: TreeNode | null`。
  - 新 state：`assignments` / `assignLoading` / `assignError` / `unassigning` / `formOpen`。
  - 新 `loadAssignments` callback；`useEffect` mount 时拉。
  - 新 `onUnassign(a)` handler：调 `castingUnassign` + 刷新；失败 inline alert。
  - 新 `onAssigned()` callback：关表单 + `onSaved()` + 重拉。
  - delete 按钮 `disabled` 增 `deleteDisabledReason !== null` 条件 + tooltip 文案 "actor 当前已分配到 N 个角色，无法删除"。
  - 新 JSX 区块 `actor-view-assignments`：header + 错误 alert + assignment 列表 + "＋ 添加分配" 按钮 / 行内 `<AssignForm>`。
  - 新内部组件 `AssignForm`：drama / role 级联 `<select>` + notes textarea + 已分配预警 + 确认按钮；调 `castingAssign(path=ai_videos/{drama}, role, actorId, notes)`。
  - 新 helper `formatError(err)`：识别 `actor_is_assigned` kind 并把 assignments 摘要拼进文案。
- `src/styles.css`：新增 `.actor-view-assignments` 容器 + `.actor-view-assignment-list` / `-row` / `-drama` / `-sep` / `-role` / `-warn` / `-notes` / `-unassign-btn` + `.actor-view-assign-btn` + `.actor-view-cancel-btn` + `.actor-view-assign-form` + form-row + form-actions 规则。复用既有 token `--bg-panel` / `--border` / `--text-muted` / `--error-border` / `--error-text` / `--bg-hover`。

Spec / validation:
- `final_specs/spec.md` FR-9g：追加 follow-up 043 amendment 段描述 `_cast.md` 同步写入（路径、内容、character folder 不存在时静默跳过）。
- `final_specs/spec.md` FR-9h：追加 follow-up 043 amendment 段描述 `_cast.md` 同步删除（unlink missing_ok）。
- `final_specs/spec.md` FR-9i：完整改写 — 从 cascade-unassign 改为 refuse-on-assignment，加 `actor_is_assigned` 409 状态码；保留 `unassigned: []` 字段向后兼容；`Casting.unassign_actor_everywhere` 保留但 endpoint 不再调用。
- `final_specs/spec.md` FR-9s 新增：`GET /api/actors/assignments` 端点契约。
- `final_specs/spec.md` FR-9c / FR-9k extension 新增：archive-media / delete-media 对 `_actors/{id}/` 下路径的 409 enforcement。
- `final_specs/spec.md` FR-95 新增：ActorView assignments section 完整契约（区块、级联 dropdown、`_cast.md` 副作用链、delete 按钮 gating、`lib/dramas.ts` 共享）。
- `validation/acceptance_criteria.md` U3.23 新增：8 段 Gherkin 覆盖加载 / 表单提交 / `_cast.md` 写入 / delete 按钮 disabled / 三种 409 拒绝路径 / 取消分配 / `_cast.md` 删除 / character folder 不存在时静默跳过。
- 覆盖矩阵：FR-9s + FR-95 两行 → U3.23。

User-input:
- `user_input/revised_prompt.md`：composed-from 加 043；Last regenerated narrative 重写为 043 内容；原 042 narrative 降为 "Prior regen 4"。
- `user_input/follow_ups/043-20260513-224737-assign-from-actor-page-character-link.md` (NEW；最初以 038→041 命名，因 user 在同 turn 抢占 041 号被重命名为 043)。

Auto-updated:
- `projects/ai_video_management/backend/libs/casting.py` — assign/unassign/sweep 同步维护 `_cast.md` + 新 `find_assignments_for_actor` + `_build_character_link_body`。
- `projects/ai_video_management/backend/libs/actor_pool.py` — `actor_face_filename` 公开方法。
- `projects/ai_video_management/backend/libs/api.py` — `actors_delete` 改 refuse-on-assigned；新 `GET /api/actors/assignments`；`_refuse_if_actor_assigned` 内置 helper 接入 archive-media + delete-media。
- `projects/ai_video_management/frontend/src/lib/dramas.ts` (NEW) — 共享 drama/character 抽取。
- `projects/ai_video_management/frontend/src/components/ActorGrid.tsx` — import 改共享 `dramas.ts`；本地复制删除。
- `projects/ai_video_management/frontend/src/api.ts` — `fetchActorAssignments` + interfaces。
- `projects/ai_video_management/frontend/src/App.tsx` — `<Reader tree={tree} ...>` 透传。
- `projects/ai_video_management/frontend/src/components/Reader.tsx` — `tree` prop + `<ActorView>` 透传。
- `projects/ai_video_management/frontend/src/components/ActorView.tsx` — 主要扩展：assignments state / handlers / AssignForm 内部组件 / delete 按钮 gating。
- `projects/ai_video_management/frontend/src/styles.css` — `.actor-view-assignments` 区块与级联 form 样式。
- `specs/development/ai_video_management/final_specs/spec.md` — FR-9g / FR-9h / FR-9i / FR-9s / FR-9c-9k extension / FR-95 改写或新增。
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — U3.23 + 覆盖矩阵补 FR-9s / FR-95。

No conflicts found in:
- follow-up 014 (CastingView)：CastingView 仍走同一 `castingAssign`/`castingUnassign` API，因此 `_cast.md` 也会随 CastingView 操作同步写/删；零代码改动。
- follow-up 030 (ActorGrid bulk assign)：`AssignCharacterModal` 走相同 `castingAssign` → `_cast.md` 自动同步；本 follow-up 把 `extractDramas` 抽到共享 module，AssignCharacterModal 仍直接 import 它，行为零变化。
- follow-up 034 (ActorView read view)：ActorView dispatch / 三面板 / SiblingMedia skip 不变；assignments section 是第四个区块。
- follow-up 036 (actor folder 折叠)：sidebar 行 🗑 按钮仍调 `deleteActor` (FR-9i)；新增 server-side 409 通过 toast `archiveErrorKind` 显示 — Sidebar 已有 ApiError detail.kind 解析，无前端改动需要。
- follow-up 041 (frame extraction v2)：frame_extractor.py / MediaRenamer / FR-9r 全部不动；本 follow-up 仅改 casting + actor 相关路径。
- follow-up 042 (uvicorn force-exit)：纯进程退出兜底，不动任何 endpoint 实现。

Verification:
- `curl GET /api/actors/assignments?actor_id=actor_0013` → 200 `{actor_id, assignments: []}` ✓
- `curl POST /api/casting/assign actor_0013 → c1_沧冥` → 200 + 磁盘上 `ai_videos/mozun_chongsheng/characters/c1_沧冥/_cast.md` 出现，内容含 `actor_0013` + face filename + 中文 metadata + `![face]` + `[查看演员档案]` ✓
- `curl POST /api/actors/delete {actor_id:"actor_0013"}` while assigned → 409 `{kind:"actor_is_assigned", assignments:[{drama:"mozun_chongsheng", role:"c1_沧冥", notes:"test 041", character_folder, character_folder_exists:true}]}` ✓
- `curl POST /api/archive-media path="ai_videos/_actors/actor_0013/<jpg>"` while assigned → 409 `actor_is_assigned` ✓
- `curl DELETE /api/casting/assign role="c1_沧冥"` → 200 + `_cast.md` 文件消失 ✓
- 测试 fixture 清理：casting.md 恢复 header-only 状态，文件树未污染 ✓

## Follow-up 042 — 2026-05-13 22:50:19
Source: user_input/follow_ups/042-20260513-225019-uvicorn-force-exit-watchdog.md
Summary: 修 follow-up 037 没修干净的 dev-reload 卡死。`timeout_graceful_shutdown=2` 让 uvicorn asyncio task 在 2s 后 cancel，但 FastAPI sync `def` endpoint 在 anyio threadpool 里跑，cancel asyncio wrapper 不 kill 底层 OS 线程；Kling 30-120s HTTP / `/api/media` range stream / ffmpeg / pollinations 这些 blocking sync 调用让非-daemon 线程占住 Python 进程使 `sys.exit` 永久 join。新 `libs/uvicorn_force_exit.py::install()` monkey-patch `uvicorn.Server.handle_exit` 在 signal handler 后启动 daemon `threading.Timer((config.timeout_graceful_shutdown or 0) + 2.0, lambda: os._exit(0))`，~4s 内进程必死。`main.py` 与 `libs/asgi.py` 顶部各调一次（覆盖 reload 子进程 + --no-reload 两条启动路径）。

Backend:
- `libs/uvicorn_force_exit.py` (NEW):
  - 常量 `FORCE_EXIT_GRACE = 2.0`。
  - `install()`：检测 `uvicorn.Server._force_exit_installed` 幂等；wrap `Server.handle_exit(sig, frame)` — 先调原方法（保持 uvicorn 自己的 `should_exit` / `force_exit` 流程）再起 daemon `threading.Timer` deadline=`(config.timeout_graceful_shutdown or 0) + FORCE_EXIT_GRACE` → `os._exit(0)`。
  - 设 `Server._force_exit_installed = True` 防重复 wrap。
- `main.py`：import `from libs.uvicorn_force_exit import install as _install_force_exit_watchdog`；`args = parser.parse_args()` 之后立即调 `_install_force_exit_watchdog()`，覆盖 `--reload` / `--no-reload` 两分支。
- `libs/asgi.py`：顶部 import `_install_force_exit_watchdog` 并立即调用（reload 模式子进程通过 `uvicorn.run("libs.asgi:app", reload=True)` 启动时 import asgi → patch 生效）。

Spec / validation:
- `final_specs/spec.md` FR-2：追加 follow-up 042 amendment 段，描述 `install()` 调用点、wrap 行为、deadline 公式、~4s 总窗口、不动 `Server.config` / `Server.run` / endpoints 的边界。
- `validation/acceptance_criteria.md`：新增 manual **U2.5** scenario — reload 模式 + 长任务 in-flight 时改 libs/ 文件 → 进程 ≤ 4s 死 + 新 PID ≤ 6s 响应；2× CTRL+C 幂等；`--no-reload` SIGTERM 对称。
- `validation/acceptance_criteria.md`：覆盖矩阵 FR-2 行补 `, U2.5 (follow-up 042 force-exit watchdog)`。

User-input:
- `user_input/revised_prompt.md`：composed-from 加 042；Last regenerated narrative 重写为 042 内容；原 041 narrative 降为 "Prior regen 3"；原 040 / 039 narrative 各下移一格。
- `user_input/follow_ups/042-20260513-225019-uvicorn-force-exit-watchdog.md` (NEW)。

Auto-updated:
- `projects/ai_video_management/backend/libs/uvicorn_force_exit.py` (NEW) — `install()` patch.
- `projects/ai_video_management/backend/main.py` — import + 调用点。
- `projects/ai_video_management/backend/libs/asgi.py` — import + 调用点。
- `specs/development/ai_video_management/final_specs/spec.md` — FR-2 amendment。
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — U2.5 manual scenario + 覆盖矩阵 FR-2 行扩展。

No conflicts found in:
- follow-up 037 (`timeout_graceful_shutdown=2`)：watchdog 的 deadline 公式直接读 `config.timeout_graceful_shutdown`；037 配置是本 follow-up 的前置依赖，不动其值。
- follow-up 040 (`_deleted/` 置底)：纯 `tree_walker._ai_videos_section` 改动，与 uvicorn lifecycle 正交。
- follow-up 041 (frame extraction v2)：`/api/extract-frames` 是 sync def + 调 ffmpeg 子进程；ffmpeg 进程在 watchdog 触发时不会被 cleanup（属于"interpreter dies → OS reaps subprocess" 范畴），与 follow-up 041 的 idempotent sweep 设计无冲突 — 下次启动 `frames/*.png` 重新清扫。
- follow-up 039 (`apps/+libs/` DDD+CQRS layout)：未应用到代码；当迁移时 `libs/uvicorn_force_exit.py` 搬到 `libs/infrastructure/` 或 `libs/common/`，patch 语义不变。
- follow-up 038 (hard-delete media)：`Path.unlink` 是单 syscall，watchdog 触发不会留半完成的 hard-delete。
- follow-up 026 (actor folder delete) / 023 (soft delete)：rename 是单 syscall atomic，同样无 watchdog 触发风险。
- Kling generation (follow-up 014/025/027/029)：actor jpg + sidecar md 是两个独立 atomic write；若 watchdog 在两者之间触发，下次启动 `_reap_incomplete_folders()` (follow-up 027) 扫掉残缺 folder。

## Follow-up 041 — 2026-05-13 22:58:00
Source: user_input/follow_ups/041-20260513-225800-frame-naming-v2-8-frames-priority-rank.md
Summary: 重做 scene 视频抽帧约定 — 5 帧 → 8 帧（5 dwell + 3 战略 transition），命名从 `_f{N}_{role}.png` → `_r{rank}_{role}_{shot_size}.png`（rank 1-8 = 上传优先级，字典序 = 优先级序）；`MediaRenamer` 两条 caller 加 `"frames"` 排除避免命名丢失实测 bug；extract 起点新增 `frames/*.png` sweep idempotent 清理。

Auto-updated:
- projects/ai_video_management/backend/libs/frame_extractor.py — `CANONICAL_FRAMES` 改 4 元组 shape `(timestamp, role, shot_size, rank)` 8 条；`FrameResult` 加 `rank: int` + `shot_size: str` 字段及 `to_payload`；`extract()` 头部新增 `_sweep_pngs(frames_dir)` 步骤；filename 模板 `{prefix}_r{rank}_{role}_{shot_size}.png`；module docstring 全面重写（8 帧 + rank + shot_size + sweep + idempotent 覆盖语义）。
- projects/ai_video_management/backend/libs/api.py — `POST /api/rename-media` handler 的 `media_renamer.rename_drama(body.path)` 调用增 `excluded_folder_names=frozenset({"frames"})` kwarg。
- projects/ai_video_management/backend/libs/downloads_importer.py — `self._renamer.rename_drama(rel_drama_path, ...)` 的 `excluded_folder_names` 从 `frozenset({NOT_MATCHED_DIR_NAME})` 扩到 `frozenset({NOT_MATCHED_DIR_NAME, "frames"})`。
- projects/ai_video_management/frontend/src/api.ts — `ExtractedFrame` interface 新增 `shot_size: string` 与 `rank: number` 字段。
- specs/development/ai_video_management/user_input/revised_prompt.md — 文件列表追加 041 + Last regenerated header bump（含 8 帧 schema 摘要 + renamer bug 修复说明 + FR-9r 新增说明）；040 历史段下移为 "Prior regen 2"。
- specs/development/ai_video_management/final_specs/spec.md — 在 FR-9j 与 FR-9i 之间插入新 FR-9r（`POST /api/extract-frames` 端点契约 v2：8 帧 CANONICAL_FRAMES 表 + rank rationale + sweep 语义 + `MediaRenamer` companion contract）。

No conflicts found in: interview/qa.md, findings/dossier.md, findings/angle-*.md, validation/strategy.md, validation/acceptance_criteria.md, validation/backend_tests.md, validation/security.md, validation/bdd_scenarios.md, frontend/components/SiblingMedia.tsx（仅消费 frames 数组，不解析 path 形状）, frontend/components/Reader.tsx（同上）, frontend/components/ActorView.tsx, backend/libs/media_archiver.py, backend/libs/actor_pool.py, backend/tests/test_boot_smoke.py（POST 路由矩阵已含 `/api/extract-frames`）, README, Makefile, `.claude/agent_refs/project/ai_video.md` rule #12.10-C（保留作为手动覆盖退路，不动）。

Severity: 中。Backend `FrameExtractor` 改动 + 数据模型变更（5→8 fields，frame dataclass +2 字段），但 HTTP route shape / request body / status code 全部保留。Frontend ExtractedFrame interface 新增字段是非破坏性扩展（SiblingMedia 与 Reader 仅消费 frames 数组本身，不读 role/rank/shot_size，未来若要展示这些字段是 follow-up 工作）。实测验证待 user 在 webapp 内点 "🎞 Extract Frames" 按钮触发并核对 frames/ 输出。

## Follow-up 040 — 2026-05-13 22:46:35
Source: user_input/follow_ups/040-20260513-224635-deleted-folder-bottom-of-nav.md
Summary: sidebar `AI Videos` section 内把 `_deleted/` directory 节点 sort 到列表底部；其它顶层目录（含 `_actors/`）保持 alphabetical。

Auto-updated:
- projects/ai_video_management/backend/libs/tree_walker.py — `_ai_videos_section` 分离 `_deleted` 节点 + 循环末尾 append（其余 sort 与 walk 逻辑不变）。
- specs/development/ai_video_management/user_input/revised_prompt.md — 顶部文件列表追加 040 + header bump，037/039 历史段下移为 Prior regen。
- specs/development/ai_video_management/final_specs/spec.md — FR-20 增加 follow-up 040 amendment 行说明 `_deleted` hoist 规则与仅限顶层 slot 的范围。

No conflicts found in: interview/qa.md, findings/*, validation/strategy.md, validation/acceptance_criteria.md, validation/backend_tests.md, validation/security.md, validation/bdd_scenarios.md, frontend/Sidebar.tsx（消费 backend 顺序，零改动）, frontend/* 其它组件, backend/libs/* 其它模块, backend/tests/*, README, Makefile。

## Follow-up 038 — 2026-05-13 22:23:41
Source: user_input/follow_ups/038-20260513-222341-bulk-hard-delete-deleted-folder.md
Summary: `ai_videos/_deleted/` 内 bulk hard-delete — 新 `POST /api/hard-delete-media` (第 18 个 endpoint，`Path.unlink()` 仅接受 `_deleted/` 前缀)；sidebar `_deleted/` 行加 "🧹 永久清理" 按钮 → 新 `/deleted` route 渲染 `DeletedView`（递归 tree walk + media tile grid + select mode 跨页多选 + PAGE_SIZE=50 分页 + typed-DELETE 模态确认 + per-file loop 删除 + tree refresh）。

Backend:
- `libs/media_archiver.py`:
  - 加 `class NotInDeleted(Exception)`。
  - 加 `MediaArchiver.hard_delete(rel) -> str`：`_validate_media_source` 复用 + 强校验 `parts[0]=="ai_videos" && parts[1]=="_deleted"`（否则 `NotInDeleted`）+ `src.unlink()`（`OSError` → `MoveFailed`）+ 返回相对 root 字符串。
  - 模块 docstring 顶部加 follow-up 038 段落。
- `libs/api.py`:
  - import 加 `NotInDeleted`。
  - 顶部 docstring：endpoint count 17 → 18 + endpoint 列表加 `POST /api/hard-delete-media`。
  - 新 endpoint `POST /api/hard-delete-media`（body `ArchiveMediaBody` 复用）：错误映射 `InvalidPath→400 invalid_path` / `NotMedia→400 extension_not_allowed` / `NotInDeleted→400 not_in_deleted` / `NotFound→404 not_found` / `MoveFailed→500 delete_failed`；成功 200 `{deleted: <rel>}`。405 handler 覆盖 GET/PUT/PATCH/DELETE。

Frontend:
- `src/api.ts`：加 `interface HardDeleteMediaResult { deleted: string }` + `hardDeleteMedia(path)` POST 到 `/api/hard-delete-media`。
- `src/App.tsx`：import `DeletedView`；新 route `/deleted` → `<DeletedView tree={tree} onChange={...}/>`。
- `src/components/Sidebar.tsx`：加 `isDeletedRoot` 派生 (`dramaPathParts[1] === "_deleted"`)；在该行渲染 "🧹 永久清理" 按钮（`className="drama-rename-btn"` 复用样式），点击 `e.stopPropagation()` + `navigate("/deleted")`。
- `src/components/DeletedView.tsx` (NEW)：
  - Props `{tree, onChange}`。
  - `collectDeletedMedia(tree)` 递归 walk + path-prefix filter + image/video 类型 + 按 path 升序。
  - State：`selectMode` / `selectedPaths: Set<string>` (跨页) / `page` / `modalOpen` / `typedConfirm` / `busy`。
  - Tile：image `<img>` / video `<video preload="metadata" muted playsInline>` via `mediaUrl(path)` + filename + 去前缀 subPath；select mode 加蓝边 + checkmark；非 select 点击 navigate `/file/{path}`。
  - Header 按钮：✅ 选择 / ✕ 退出选择 + （>50 时）分页 5 控件。
  - 底部 sticky bar (select mode)：已选 N / 总 M + 全选 + 全清 + 红色 "🗑 永久删除 (N)" 主按钮。
  - 确认模态：红 banner role=alert "此操作不可撤销 — ..." + 前 10 path 列 + 超额 "+ X 个其他文件…" + typed-DELETE input（严格 `=== "DELETE"`）+ disabled 主按钮 → enable 后 loop `hardDeleteMedia` per file + 累计 toast + `onChange()` refresh tree。
  - Empty state：`回收站为空 — 软删除的文件（来自 mp4 / 图片 Reader 的 🗑 Delete 按钮）会出现在此处`。
- `src/styles.css`：新增 `.deleted-view-page` / `.deleted-view-header` / `.deleted-view-header-actions` / `.deleted-view-empty` / `.deleted-view-grid` / `.deleted-tile` / `.deleted-tile-selected` (蓝边) / `.deleted-tile-thumb` (16:9 black bg cover) / `.deleted-tile-meta` / `.deleted-tile-name` / `.deleted-tile-path` / `.deleted-view-confirm-warning` (red banner) / `.deleted-view-confirm-list` (scroll 220px) / `.deleted-view-confirm-input` (monospace) / `.deleted-bulk-purge` (red primary)；复用现有 `.actor-grid-pagination` / `.actor-grid-page-indicator` / `.actor-grid-select-bar` / `.actor-grid-checkbox` / `.modal-backdrop` / `.modal-panel` / `.form-field` / `.modal-primary` 不重定义。

Spec / validation:
- `final_specs/spec.md` 新增 **FR-94** (五段)：endpoint 契约 + DeletedView grid 行为 + typed-DELETE 模态 + sidebar 入口 + 与 FR-9i (actor soft-delete 的 `_deleted/_actors/` sidecar `.md` 无法 hard-delete) 的 coverage 关系。
- `validation/acceptance_criteria.md` 新增 **U3.22** Gherkin：sidebar 按钮 → DeletedView grid → tile click 默认 navigate / select mode toggle → 跨页 selection → typed-DELETE 模态严格大小写 → per-file loop 含失败 continue → empty state → 后端 4 个错误码（`not_in_deleted` / `extension_not_allowed` / `not_found` / `invalid_path`）+ 405。
- `validation/acceptance_criteria.md` 覆盖矩阵补 `FR-94 → U3.22`。

User-input:
- `user_input/revised_prompt.md`：插入 "Prior follow-up 038" 段（不动用户为 039 写的 `Last regenerated` 头）。Composed-from 经用户重写为 "every follow_ups/*.md in numerical order" 形式，无需再列举。
- `user_input/follow_ups/038-20260513-222341-bulk-hard-delete-deleted-folder.md` (NEW)。

Auto-updated:
- `projects/ai_video_management/backend/libs/media_archiver.py` — `NotInDeleted` exception + `hard_delete()` method + docstring 段落。
- `projects/ai_video_management/backend/libs/api.py` — `NotInDeleted` import + endpoint count 17→18 + `POST /api/hard-delete-media` handler + 405 handler。
- `projects/ai_video_management/frontend/src/api.ts` — `HardDeleteMediaResult` 类型 + `hardDeleteMedia()` function。
- `projects/ai_video_management/frontend/src/App.tsx` — `DeletedView` import + `/deleted` route。
- `projects/ai_video_management/frontend/src/components/Sidebar.tsx` — `isDeletedRoot` 派生 + "🧹 永久清理" 按钮。
- `projects/ai_video_management/frontend/src/components/DeletedView.tsx` (NEW) — recycle bin 多选页面 + typed-DELETE 模态。
- `projects/ai_video_management/frontend/src/styles.css` — `.deleted-*` 一组 CSS 类。
- `specs/development/ai_video_management/final_specs/spec.md` — 新 FR-94 五段。
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — 新 U3.22 + 覆盖矩阵 FR-94 行。

No conflicts found in:
- follow-up 023 (`/api/delete-media` 软删除)：hard-delete 是其镜像 + 真删；soft-delete 流不动；`_deleted/` 内文件 reader 隐藏 archive / delete 按钮的规则保持有效（follow-up 023 决策）。
- follow-up 026 (`/api/actors/delete` cascade unassign)：actor folder 整体被 rename 进 `_deleted/_actors/actor_NNNN/`，其内 jpg 可被 hard-delete 但 `.md` 受 `MEDIA_EXTENSIONS` 限制无法 — v1 接受（FR-94 末尾段说明）。
- follow-up 030 (ActorGrid bulk delete + assign)：`DeletedView` 复刻 `selectMode` / `selectedPaths` / 跨页 / 分页 / sticky footer / per-file loop pattern；CSS class 部分复用（`.actor-grid-pagination` / `.actor-grid-checkbox` / `.actor-grid-select-bar`），主按钮换为红色 `.deleted-bulk-purge`。
- follow-up 036 (actor folder 折叠成单 leaf)：`_deleted/_actors/` 子树仍按递归 directory 渲染（folded 规则不适用），所以 hard-delete `_deleted/_actors/actor_NNNN/<>.jpg` 走的是普通 image leaf 路径，与 DeletedView walker 兼容。
- follow-up 037 (uvicorn `timeout_graceful_shutdown=2`)：hard-delete 是 single `unlink` syscall ~ms 级，不会延长 graceful shutdown 窗口；shutdown 行为不变。
- follow-up 039 (apps/+libs/ DDD+CQRS 布局)：FR-94 的内部实现位置在 039 执行后将从 `backend/libs/media_archiver.py` 迁移到 `apps/api/libs/infrastructure/...`（具体目标位置由 039 spec 决定），HTTP route `POST /api/hard-delete-media` shape 不变，DeletedView 组件路径从 `frontend/src/components/` → `apps/ui/src/components/`。039 应在迁移时保留 `hard_delete` method + `NotInDeleted` exception + `_deleted/` 前缀校验。

## Follow-up 039 — 2026-05-13 12:00:00
Source: user_input/follow_ups/039-20260513-120000-apps-libs-ddd-cqrs-layout.md
Summary: 项目采纳 `.claude/agent_refs/project/development.md` §1–6 的 `apps/+libs/` 解决方案布局：`backend/` → `apps/api/`，`frontend/` → `apps/ui/`，`backend/libs/*.py` 拆分到 `libs/{infrastructure,domain,application,common}/`，文件名/类名采用 `__` 后缀约定，加 `dependency_injector`。HTTP 路由 + JSON 形状不变，仅内部组织调整。

Auto-updated:
- specs/development/ai_video_management/user_input/revised_prompt.md — `Last regenerated` header bumped; "Composed from" 列表归并；layout 改述。
- specs/development/ai_video_management/final_specs/spec.md — header amendment block 加入，统一映射 `backend/`/`frontend/`/`backend/libs/`/`backend/static/` 到新路径。
- specs/development/ai_video_management/validation/strategy.md — header amendment 同款 remap + 新 blocker（跨层导入违反 §1 依赖方向）。

No conflicts found in: interview/qa.md, findings/{dossier,angle-*}.md, validation/{acceptance_criteria,bdd_scenarios,backend_tests,e2e,security,accessibility_and_manual}.md（被 strategy.md umbrella amendment 覆盖）, 历史 follow-ups 001–038 (immutable history; preserved).

## Follow-up 036 — 2026-05-13 22:23:53
Source: user_input/follow_ups/036-20260513-222353-actor-folder-collapsed-single-leaf.md
Summary: 把 `ai_videos/_actors/actor_NNNN/` 在 sidebar 树里折叠成单 leaf（`type: "actor"`），点击进入 ActorView；ActorView header 新增 🗑 delete 按钮复用 `POST /api/actors/delete` (FR-9i)。

Backend:
- `libs/tree_walker.py`:
  - 加 `_ACTOR_FOLDER_RE = re.compile(r"^actor_\d{4,}$")`
  - `_walk_filtered`：在递归进 directory 前，先调 `_collapsed_actor_leaf(entry)`，命中则发射单 leaf 跳过递归。
  - 新方法 `_collapsed_actor_leaf(entry)`：要求 (1) 名匹配 `_ACTOR_FOLDER_RE`，(2) 相对 root 恰好是 `ai_videos/_actors/<actor_id>` 三段（`_deleted/_actors/*` 因 `rel_parts[1] != "_actors"` 自动排除），(3) 内部存在 `<actor_id>.md` sidecar；满足时返回 `{type:"actor", name, path:<md>, face_path:<first jpg/png/webp>, children:[]}`，否则 None 走原递归路径。
  - 新方法 `_first_face_image(folder)`：扫 folder 内文件，返回首个匹配 `_IMAGE_EXTENSIONS` 的相对路径；None 表示 actor folder 尚未生成 face 图。
- 零 API 改动 — `POST /api/actors/delete` (FR-9i) 复用既有 endpoint。

Frontend:
- `src/types.ts`：`TreeNodeType` 新增 `"actor"`；`TreeNode` 加可选 `face_path?: string | null`。
- `src/lib/linkResolver.ts` `collectFilePaths`：遇到 `type==="actor"` 时把 `node.path`（md）+ `node.face_path`（jpg/png/webp，若有）都 push 到 `knownPaths`，确保 `ActorView.findFaceImage` 在折叠后仍能定位 face 图。
- `src/components/Sidebar.tsx`:
  - `isLeaf` 把 `"actor"` 纳入 leaf 集合。
  - 自动展开 effect 跳过 `"actor"` 节点（不再写入 `expanded` 字典）。
  - `isActorEntry` 改判 `item.node.type === "actor"` + path 4 段（含 md 文件名）+ 排除 `_deleted` 路径。
  - 行 icon：`type==="actor"` 渲染 🎭。
  - 点击 leaf 行调 `onSelect(path)` → 触发 Reader 加载 md → 命中 `isActor` → 渲染 ActorView。
- `src/components/ActorView.tsx`:
  - 新 import：`useNavigate` / `deleteActor` / `ApiError`。
  - Props 加可选 `onSaved?: () => void`。
  - 新 state：`deleting` / `deleteError`。
  - 新 `onDelete()` handler：`window.confirm` → `POST /api/actors/delete` (FR-9i) → 成功 `onSaved()` + `navigate("/")`；失败设 `deleteError`。
  - Header 改成 flex 容器，title 旁追加 "🗑 删除" 按钮；error 时下方 inline `role="alert"` 红色 banner。
- `src/components/Reader.tsx`：`<ActorView>` 调用新增传 `onSaved={onSaved}`。
- `src/styles.css`：`.actor-view-header` 改 flex；新增 `.actor-view-delete-btn` / `.actor-view-delete-btn:hover` / `:disabled` + `.actor-view-delete-error` 规则；色彩复用已有 token + 与 `.actor-delete-btn` (follow-up 026) 同 palette。

Spec / validation:
- `final_specs/spec.md` FR-87：actor sub-row 描述改为"单 leaf"（不再 directory），追加 click → ActorView 导航路径 + `_deleted/_actors/` 不适用规则。
- `final_specs/spec.md` FR-93 新增：完整契约（tree shape + frontend type + sidebar 行为 + ActorView delete 按钮 + 失败 alert）。
- `validation/acceptance_criteria.md` U3.21 新增：tree shape / leaf 渲染 / ActorView delete / 失败路径 / `_deleted/` 豁免 5 段 Gherkin。
- 覆盖矩阵加 `FR-93 → U3.21`。

User-input:
- `user_input/revised_prompt.md`：composed-from 加 036；header summary 重写为 036 内容；Last regenerated 2026-05-13 22:23:53。
- `user_input/follow_ups/036-20260513-222353-actor-folder-collapsed-single-leaf.md` (NEW)。

Auto-updated:
- `projects/ai_video_management/backend/libs/tree_walker.py` — `_ACTOR_FOLDER_RE` + `_walk_filtered` 加折叠分支 + `_collapsed_actor_leaf` + `_first_face_image` 两个新方法。
- `projects/ai_video_management/frontend/src/types.ts` — `TreeNodeType` 加 `"actor"` + `TreeNode.face_path?`。
- `projects/ai_video_management/frontend/src/lib/linkResolver.ts` — `collectFilePaths` 处理 `type==="actor"` 时把 path + face_path 都收进 knownPaths。
- `projects/ai_video_management/frontend/src/components/Sidebar.tsx` — `isLeaf` / 自动展开 / `isActorEntry` / 行 icon 4 处更新。
- `projects/ai_video_management/frontend/src/components/ActorView.tsx` — delete 按钮 + handler + state + Props.onSaved + import 新增。
- `projects/ai_video_management/frontend/src/components/Reader.tsx` — `<ActorView ... onSaved={onSaved}/>` 传参。
- `projects/ai_video_management/frontend/src/styles.css` — `.actor-view-header` flex + `.actor-view-delete-btn*` + `.actor-view-delete-error` 规则。
- `specs/development/ai_video_management/final_specs/spec.md` — FR-87 更新 + FR-93 新增。
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — U3.21 新增 + 覆盖矩阵补 FR-93。

No conflicts found in:
- follow-up 034 (ActorView read view)：`isActor` dispatch / SiblingMedia skip 全部保留；036 仅在 header 加按钮 + 在 props 加 `onSaved`；face image 通过 `face_path` 字段经 `knownPaths` 流回 `findFaceImage()`，渲染路径完全等价。
- follow-up 026 (actor folder delete)：sidebar 行内 🗑 按钮逻辑不变；036 把检测条件从 `type==="directory"` 改为 `type==="actor"`，但 `actorId` 提取规则等价。
- follow-up 033 (filename convention)：jpg 文件名 `{eth}__{g}__{age}.jpg` 仍由 backend 直接探测并填到 `face_path`，扩展名匹配 `_IMAGE_EXTENSIONS`；legacy `actor_NNNN.jpg` 也命中（按 lexicographic first），向后兼容。
- follow-up 030 (grid bulk delete)：`/actors` route 与 sidebar leaf 各自独立；grid 仍按 `/api/actors` 列表渲染，与 tree shape 无关。
- backend tests：boot-smoke 不查 _actors/ 内部 — `/api/tree` 仍返回 200 + section shape；tree_walker 单元测试若存在需手验（test_tree_walker_consumer_walk.py）。

Verification:
- `curl /api/tree` 返回 `_actors/` children 全为 `{type:"actor", name:"actor_NNNN", path:"ai_videos/_actors/actor_NNNN/actor_NNNN.md", face_path:"ai_videos/_actors/actor_NNNN/<jpg>", children:[]}` ✓
- 不再出现 `actor_NNNN.md` / `*.jpg` 独立 file/image 节点 ✓
- `_deleted/_actors/` 路径仍按原递归 directory 渲染（未触发折叠分支）— 由 `rel_parts[1] != "_actors"` 保证 ✓
- `face_path` 实测样本 `actor_0013` → `ai_videos/_actors/actor_0013/asian__male__18-25.jpg` ✓

## Follow-up 037 — 2026-05-13 22:25:21
Source: user_input/follow_ups/037-20260513-222521-uvicorn-graceful-shutdown-timeout.md
Summary: dev `--reload` backend reload 卡死修复——`uvicorn.run(...)` 加 `timeout_graceful_shutdown=2`，根因是同步 def endpoint 在 graceful-shutdown 默认 wait-forever 中持续占线程。

Auto-updated:
- projects/ai_video_management/backend/main.py — 两条 `uvicorn.run(...)` 各加 `timeout_graceful_shutdown=2` kwarg。
- specs/development/ai_video_management/user_input/revised_prompt.md — 文件列表追加 037 + header bump + Prior 036 行收纳。
- specs/development/ai_video_management/final_specs/spec.md — FR-2 行更新 `uvicorn.run` 调用 shape 描述（含 reload 分支 + timeout_graceful_shutdown=2 + 根因 sync def long-tail 说明）。

No conflicts found in: interview/qa.md, findings/dossier.md, findings/angle-*.md, validation/strategy.md, validation/acceptance_criteria.md, validation/backend_tests.md, validation/security.md, validation/bdd_scenarios.md, frontend/*, libs/*（除 main.py）, README, Makefile, tests/*.

## Follow-up 035 amendment — 2026-05-13 11:30:00
Source: 同 follow-up 035；用户在初次实现后追加细化要求："I need a button I can manually click to do it, and after generation it should put generated pictures in a local folder, regeneration of images under the same scene will always overwrite, so the prefix of the image is not the mp4 file name but instead the scene folder name"。

变更:
- **Backend `libs/frame_extractor.py`**：
  - 新增 `FRAMES_SUBDIR = "frames"` 常量。
  - `FrameExtractor.extract()` 改写：输出目录从 `src.parent` → `src.parent / "frames"`（在抽帧前 `mkdir(parents=True, exist_ok=True)`，失败则 `ExtractFailed`）；文件名前缀从 `src.stem`（mp4 文件名）→ `src.parent.name`（场景文件夹名）。所以 `s1_长阶顶/s1_长阶顶3.mp4` 与 `s1_长阶顶/s1_长阶顶1.mp4` 都会输出到 `s1_长阶顶/frames/s1_长阶顶_f{N}_{role}.png` 同一组 5 文件 — 任一 mp4 take 重抽帧都覆盖同一组 PNG，user 不会被多 take 多份 PNG 噪声困扰。
  - Docstring 顶部新增 "Output convention" 段说明 `{src.parent}/frames/{src.parent.name}_f{N}_{role}.png` 路径模板。
- **Frontend `src/components/Reader.tsx`**（NEW — 直接打开 mp4 时也能抽帧）：
  - import 新增 `extractFrames` 到既有 archive/delete imports 行。
  - 新增 `const [extracting, setExtracting] = useState<boolean>(false)`。
  - 新增 `onExtractFramesClick` async callback（mirror `onArchiveToggle` 结构）。
  - `mediaActionsBusy` 三项联动 `archiving || deleting || extracting`。
  - 新增 `extractLabel` 计算（`"⏳ Extracting…"` / `"🎞 Extract Frames"`）。
  - mp4 view 的 `.reader-media-actions` 内在 Archive / Delete 按钮前插入 `.reader-media-extract-btn`，仅在非 archived 时显示（archived 视频不抽帧）。
- **Frontend `src/components/SiblingMedia.tsx`**：
  - 按钮 tooltip 更新为 `"...into ./frames/ — overwrites previous extraction from this scene folder"`。
  - announce toast 更新为 `"Extracted N frames from {basename} → frames/"`，明确告知 user 输出目录。
- **Frontend `src/styles.css`**：
  - `.reader-media-archive-btn` 选择器扩展 `.reader-media-archive-btn, .reader-media-extract-btn`（共享 inline-block / padding 6px 14px / border-radius 4px / 13px 字号样式）。
  - `.reader-media-actions` flex-row 不变；子按钮 margin-top 12px 同时 apply 给 extract-btn。

实测（HTTP TestClient via `/api/extract-frames`）:
- 输入：`ai_videos/mozun_chongsheng/scenes/s1_长阶顶/s1_长阶顶3.mp4`（15.07s real mp4）
- 输出：
  - `ai_videos/mozun_chongsheng/scenes/s1_长阶顶/frames/s1_长阶顶_f1_hero.png`
  - `ai_videos/mozun_chongsheng/scenes/s1_长阶顶/frames/s1_长阶顶_f2_reverse.png`
  - `ai_videos/mozun_chongsheng/scenes/s1_长阶顶/frames/s1_长阶顶_f3_vert.png`
  - `ai_videos/mozun_chongsheng/scenes/s1_长阶顶/frames/s1_长阶顶_f4_mid.png`
  - `ai_videos/mozun_chongsheng/scenes/s1_长阶顶/frames/s1_长阶顶_f5_detail.png`
- HTTP 200，0 failures，`frames/` 子目录在第一次调用时自动创建。
- 验证幂等覆盖：再次 POST 相同 path → 5 PNG 被 ffmpeg `-y` 覆盖（mtime 更新，filename 不变）。

清理：
- 删除 v1 残留的 `s1_长阶顶3_f{1..5}_*.png`（旧 per-mp4-stem 命名）— 实查时已不存在（疑是 user 手动清理或 hook 清理），无 cruft 残留。

不影响:
- `final_specs/spec.md` FR-9r 已记，本 amendment 仅刷新 FR-9r 描述的"输出路径"项（`{src.parent}/frames/`）+"命名前缀"项（`{src.parent.name}`）+"幂等覆盖"语义；不增删 FR。
- `validation/strategy.md` 与 8 个 level files：现有 levels 全部适用；security level 已纳入 imageio-ffmpeg supply chain。
- 其它端点 / 组件行为不变。
- mozun_chongsheng 9 个 scene .md / 9 个 scene .mp4 不动。

Severity: 低 blast radius — 仅修改 frame_extractor 输出路径与命名 + 新增 Reader.tsx mp4 直视图的按钮 + 共享样式。后端 API 契约不变（请求 body 与响应 schema 不变；仅 `frames[*].path` 值的 path 形状从 `{folder}/{stem}_fN_role.png` 变为 `{folder}/frames/{parent_name}_fN_role.png`，frontend 不做 path 解析，仅原样显示，不破坏既有调用方）。

## Follow-up 035 — 2026-05-13 11:00:00
Source: user_input/follow_ups/035-20260513-110000-scene-frame-extract-button.md
Summary: 用户："now I can generate a 15s scene video we disucssed about about the scene, now lets add a new button for the scene, when click, you take pictures from those scene, where the pictures will be used as a reference about the scene to generate shot videos"。新增 SiblingMedia 每个 .mp4 tile 的 "🎞 Extract Frames" 按钮 + 后端 `POST /api/extract-frames` 端点，使用 `imageio-ffmpeg` 抽取 5 个 canonical 参考帧（对齐 `agent_refs/project/ai_video.md` rule #12.10 v3 抽帧建议 t=0.5/4.4/7.9/11.4/14.6s），命名 `{stem}_f{N}_{role}.png` 落同 folder。

Backend:
- `libs/frame_extractor.py` 新建（150 行）— 镜像 `media_archiver.py` 风格：`FrameExtractor` class + `CANONICAL_FRAMES` 常量 `((0.5,'hero'),(4.4,'reverse'),(7.9,'vert'),(11.4,'mid'),(14.6,'detail'))` + `VIDEO_EXTENSIONS` frozenset (.mp4/.mov/.webm/.mkv/.avi/.m4v) + `_FFMPEG_TIMEOUT_S=30` + 异常类 `InvalidPath` / `NotFound` / `NotVideo` / `FfmpegMissing` / `ExtractFailed` + frozen dataclass `FrameResult` / `ExtractResult` 带 `to_payload()` + `_validate_video_source` 复用 `ExposedTree.is_inside` + `SafeResolver.resolve` + 拒 symlink。每帧用 `subprocess.run([ffmpeg, '-y', '-ss', str(t), '-i', src, '-frames:v', '1', '-q:v', '1', '-loglevel', 'error', out])` 30s timeout。Partial-failure 容忍（部分帧失败 200 + failures 字段；全失败 500）。
- `libs/api.py`：(a) docstring 端点计数 16→17；(b) 新增 `ExtractFramesBody(BaseModel) { path: str }`；(c) import `frame_extractor` 各 symbol（`ExtractFailed` / `FfmpegMissing` / `FrameExtractor` / `InvalidPath as FrameInvalidPath` / `NotFound as FrameNotFound` / `NotVideo`）；(d) `create_app` 内 `frame_extractor = FrameExtractor(exposed, resolver)`；(e) `@app.post("/api/extract-frames")` handler — 异常映射：`FrameInvalidPath`→400 invalid_path / `NotVideo`→400 not_a_video / `FrameNotFound`→404 not_found / `FfmpegMissing`→500 ffmpeg_missing / `ExtractFailed`→500 extract_failed；(f) 405 method-not-allowed 兜底。
- `requirements.txt`：新增 `imageio-ffmpeg>=0.5`。

Frontend:
- `src/api.ts`：新增 `ExtractedFrame { timestamp: number; role: string; path: string }` + `ExtractFramesResult { src: string; frames: ExtractedFrame[]; failures: {timestamp,role,error}[] }` + `extractFrames(path): Promise<ExtractFramesResult>` 函数。
- `src/components/SiblingMedia.tsx`：(a) import `extractFrames`；(b) `MediaTileProps` 增加 `extracting: boolean` + `onExtractFrames: (path) => void`；(c) tile 内引入 `<div className="sibling-media-actions">` 容器包裹两个按钮（垂直 stack）；(d) `🎞 Extract Frames` 按钮仅在 `isVideo && !archived` 显示，busy 时显示 `⏳ Extracting…`，aria-label 含完整说明，title 述 5 个 canonical 角色；(e) `SiblingMedia` 增加 `extractingPath: string | null` state + `handleExtractFrames(path)` async handler（aria-live announce: "Extracted N frames from {basename} (M failed)"，成功后 `onChange?.()` 触发 tree refresh，新 PNG 立即作为新 tiles 出现）；(f) 两处 `<MediaTile>` 实例（active + archived sections）传入新 props。
- `src/styles.css`：`.sibling-media-archive-btn` 选择器扩展 `.sibling-media-archive-btn, .sibling-media-extract-btn` 共享样式；新增 `.sibling-media-actions { display: flex; flex-direction: column; gap: 4px; align-items: stretch; margin-top: 6px; }` + 子按钮 `align-self: stretch; margin-top: 0; text-align: center;`。

实测:
- `s1_长阶顶3.mp4` (15.07s) 抽 5 帧成功：`s1_长阶顶3_f1_hero.png` ~1.31 MB / `f2_reverse.png` ~1.29 MB / `f3_vert.png` ~1.21 MB / `f4_mid.png` ~1.22 MB / `f5_detail.png` ~1.30 MB，5 个 MD5 全异（非 duplicate）。失败 0 项。
- TypeScript 类型检查通过（仅 pre-existing `vite.config.ts` node 类型告警，与本 follow-up 无关）。
- 后端 import smoke test 通过。

No conflicts found in:
- `final_specs/spec.md` — FR 列表新增 FR-9r 端点契约即可（spec walk 待 user 触发 stage-4 regen）
- `validation/strategy.md` 与 8 个 level files — 现有 levels 8 维度全部适用（FR-9r 自然纳入 functional level；imageio-ffmpeg 是新增依赖纳入 security level 的 supply chain 审计；非破坏性 frontend-only 改动）
- 现有 endpoints / lib 模块行为不变（archive/unarchive/delete/rename/casting/actor_pool）
- mozun_chongsheng 9 个 scene .md 文件 / 9 个 scene .mp4 文件 — 内容不动，本 follow-up 仅在 webapp 层增加抽帧功能
- `agent_refs/project/ai_video.md` rule #12.10 v3 — 不动，抽帧时间点和 role 命名严格对齐既有规则

User next steps:
1. 用更新后的 9 份 scene .md 第三段 `场景 reference video prompt` 在 Kling / Seedance 重新渲染 15s walk-through mp4，替换或新增 `scenes/s{N}_*/s{N}_*.mp4`。
2. 在 webapp Sidebar 打开 scene .md（例如 `s1_长阶顶.md`）→ 在底部 SiblingMedia 视图里看到 mp4 tile → 点击 "🎞 Extract Frames" → 5 张 PNG 立即出现在同视图中 → 单击 PNG 即可下载 / 在 shot prompt 中作为 reference image 上传给 Kling / Seedance。

Severity: 中等 blast radius — 新增 1 个端点 + 1 个 frontend 按钮 + 1 个 pip 依赖。所有现有 endpoints / 组件不动。

## Follow-up 033 — 2026-05-13 00:25:47
Source: user_input/follow_ups/033-20260513-002547-filename-convention-and-filters.md
Summary: 用户："lets introduce some convention for the actor file names, it should be always {民族}__{性别}__{年龄段}.jpg, and then in the main 演员池page, lets add filters, like filter by race, filter by gendor, filter by age etc. and make your best guess to update existing actors to follow this new rule"。三个相关改动：jpg 文件名约定 + grid filter UI + 自动 migration。

Backend:
- `libs/actor_pool.py`:
  - 新增 `_NEW_FILENAME_RE = re.compile(r"^[^/\\]+__[^/\\]+__[^/\\]+\.jpg$")` + helper `_attrs_to_filename(attrs)` 返回 `{ethnicity}__{gender}__{age_range}.jpg`
  - 新增 helper `_find_actor_jpg(folder)`：先找匹配 `_NEW_FILENAME_RE` 的 jpg，没有则 fallback 找 `{folder.name}.jpg` (legacy)
  - 修改 `generate_batch`：jpg 路径 `actor_folder / _attrs_to_filename(attrs)` 替代 `actor_folder / f"{actor_id}.jpg"`
  - 修改 `list_actors`：先校验 sidecar 存在，然后 `_find_actor_jpg(child)` 找 jpg；image_path 反映实际 filename
  - 修改 `actor_exists`：`_find_actor_jpg(folder) is not None`
  - 修改 `_reap_incomplete_folders`："有 jpg" 检查改为 `_find_actor_jpg`，partial migration 中间状态不被误判为 incomplete
  - 新方法 `migrate_filenames() -> dict[str, int]`：idempotent 扫 `_actors/`，per-folder try/except；已含 `_NEW_FILENAME_RE` jpg → skip；含 legacy `actor_NNNN.jpg` + sidecar → parse attrs → rename；目标已存在 → skip；返回 `{migrated, skipped, errors}`；跳过 `_deleted/_actors/`（构造期不动）
  - `ActorPool.__init__` 末尾自动调 `migrate_filenames()`（try/except 兜底，best-effort，不阻塞启动）
- 零 API 改动 — 全部 frontend / sidecar 兼容自动 fall through

Frontend:
- `src/components/ActorGrid.tsx`:
  - 加常量 `FILTER_ALL = "__all__"`
  - 新增 3 个 state: `filterEthnicity` / `filterGender` / `filterAgeRange`，default `FILTER_ALL`
  - 派生 `filteredActors`：先 filter，再分页
  - filter 变化时 `setPage(0)`
  - header `<h2>` 显示 `filtered / total`
  - 新增 `<div className="actor-grid-filters">` 三个 `<select>` (民族/性别/年龄段) + "全部" default option，复用 `ATTR_OPTIONS`
- `src/styles.css`：加 `.actor-grid-filters` (flex + gap + flex-wrap) + label/select 样式
- 零 api.ts 改动

Spec / validation:
- `final_specs/spec.md` FR-9f: 描述新文件名 `{ethnicity}__{gender}__{age_range}.jpg`；sidecar 保持 `actor_NNNN.md` 不变；migration 在 `__init__` 自动跑
- `final_specs/spec.md` FR-91: 加 filter UI 描述 + filter→page reset 0 + header 显示 `filtered/total`
- `validation/security.md` 无新 carve-out — migration 仅 rename 在 EXPOSED_TREE 内；filter 纯前端
- `validation/acceptance_criteria.md`: U3.15 加 jpg 文件名格式 + sidecar 不变 + auto-migrate 断言；U3.18 加 filter UI 断言

User-input:
- `user_input/revised_prompt.md`：composed-from 加 033；Last regenerated 改 2026-05-13 00:25:47；header summary 重写为 033 内容；Prior 032/031 更新

Auto-updated:
- `projects/ai_video_management/backend/libs/actor_pool.py` — `_NEW_FILENAME_RE` + `_attrs_to_filename` + `_find_actor_jpg` + generate path + `list_actors` + `actor_exists` + `_reap_incomplete_folders` + `migrate_filenames` + 构造期自动调用
- `projects/ai_video_management/frontend/src/components/ActorGrid.tsx` — 3 filter state + filteredActors + 3 dropdown UI + header count
- `projects/ai_video_management/frontend/src/styles.css` — `.actor-grid-filters` rules
- `specs/development/ai_video_management/final_specs/spec.md` — FR-9f / FR-91 改写
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — U3.15 / U3.18 加断言
- `specs/development/ai_video_management/user_input/revised_prompt.md` — header / composed-from / 033 summary
- `specs/development/ai_video_management/user_input/follow_ups/033-20260513-002547-filename-convention-and-filters.md` (NEW)

No conflicts found in:
- follow-up 032 (preview-then-confirm)：preview 计算的 prompt 不依赖 jpg filename，033 不动 preview 流程
- follow-up 031 (anti-wax prompt)：prompt 内容不变，仅文件名约定改
- follow-up 030 (grid bulk/assign)：filter 与 select mode 互相独立；filter + select 同时使用：在 filtered set 上 select / delete / assign
- follow-up 028 (ActorGrid)：filter 是新 surface，分页 / tile click 行为保留
- follow-up 026 (actor delete) + 014 (casting)：actor_id (folder 名) 仍稳定，casting.md 不需要重写
- backend tests：boot-smoke 7/7 仍 pass；migration 在空 `_actors/` 上 no-op

Verification:
- `_attrs_to_filename(attrs)` → `'asian__male__18-25.jpg'` ✓
- `generate_batch` 写入 `actor_0001/asian__male__18-25.jpg` 而非 `actor_0001.jpg` ✓
- `list_actors` 返回新文件名路径 ✓
- `migrate_filenames` legacy → 新格式 + idempotent re-run noop ✓
- `pytest tests/test_boot_smoke.py`: 7/7 ✓

## Follow-up 032 — 2026-05-13 00:19:36
Source: user_input/follow_ups/032-20260513-001936-grid-page-size-and-prompt-preview.md
Summary: 用户："每页的演员展示上限可以多一点， 比如50个，当batch gen以前，加一个步骤，然我review 以下你准备发给kling api的prompt的final 版本，我确定之后点另一个button 在执行"。两个小改: PAGE_SIZE 12→50；新 `POST /api/actors/preview-prompts` endpoint + `generate_batch` 接 `seeds: list[int]` 实现字节级一致 preview-then-confirm。

Backend:
- `libs/actor_pool.py` 新增 `preview_prompts(attrs, count, resolution)` 方法：校验 attrs/count/resolution → 计算 N 个 `{seed: base_seed+i, prompt: _build_prompt(attrs, _variance_for(seed, gender))}` 返回 `{prompts: [...], resolution}`；不写磁盘 / 不调 Kling / 不分配 actor folder
- `generate_batch` 签名加 `seeds: list[int] | None = None`：当提供时校验 `len == count` + 全 int（否则 `InvalidAttribute`）；主循环改为 `seed = seeds[i] if seeds is not None else base_seed + i`
- `libs/api.py`: `GenerateActorsBody.seeds: list[int] | None = None`；新 endpoint `POST /api/actors/preview-prompts` 复用同 body（seeds 字段被 preview 忽略）→ 调 `actor_pool.preview_prompts` → 200 + JSON；新 method-not-allowed handler → 405；`actors_generate` 把 `body.seeds` 传给 `generate_batch`
- docstring endpoint count 15 → 16；endpoint 列表加 `POST /api/actors/preview-prompts`

Frontend:
- `src/api.ts` 加 `PromptPreviewResult` interface + `previewPrompts(req)` POST `/api/actors/preview-prompts`；`GenerateActorsRequest.seeds?: number[]`
- `src/components/ActorPoolGenerator.tsx` 大改:
  - 新 state: `previewBusy` / `preview: PromptPreviewResult | null` / `previewError`
  - 主按钮 onClick 从 `onSubmit` 改为 `onPreview`：调 `previewPrompts` → 设 preview state → 自动打开内嵌 `PromptPreviewModal`
  - `onSubmit` 重写为 `onConfirmGenerate`：从 preview 取 seeds，构造 worker pool，每 worker 调 `generateActors({..., seeds: [previewSeeds[slot-1]]})`
  - 新内嵌组件 `PromptPreviewModal`: 显示 N 张 `<details>` 卡片，summary 显示前 180 字符 + 展开；footer "取消" / "✓ 确认发送 (N)"
  - 主按钮 label：`"预览 prompt"` / `"计算预览中…"` / `"生成中… (X/N)"`
  - Modal close 重置 preview state
- `src/components/ActorGrid.tsx`: `PAGE_SIZE = 12` → `PAGE_SIZE = 50`
- `src/styles.css`: 加 `.prompt-preview-panel` / `.prompt-preview-hint` / `.prompt-preview-list` / `.prompt-preview-card` / `.prompt-preview-meta` / `.prompt-preview-seed` / `.prompt-preview-toggle` / `.prompt-preview-body` 8 条 rules

Spec / validation:
- `final_specs/spec.md` 新增 **FR-9j** `POST /api/actors/preview-prompts` 完整契约 (body / response shape / 无副作用 / preview→confirm 流程)
- `final_specs/spec.md` FR-9f body 加 `seeds?: list[int]`；详述 seeds 校验
- `final_specs/spec.md` FR-88: 主按钮改为 "预览 prompt"；描述内嵌 PromptPreviewModal + 确认发送 流程
- `final_specs/spec.md` FR-91: PAGE_SIZE 12 → 50（两处）
- `validation/security.md` 无新 carve-out — preview 是 read-only dry-run（无 Kling 调用 / 无文件 IO）；seeds 来自用户但走 InvalidAttribute 校验，仅作为 `_variance_for` RNG seed（无路径 / shell injection 面）；JSON response ~75KB / 50 prompts × 1500 chars 仍合理范围
- `validation/acceptance_criteria.md` U3.15 加 preview→confirm seeds 字节级一致 + seeds 长度校验 + seeds 类型校验 + 405 + PAGE_SIZE=50 断言

User-input:
- `user_input/revised_prompt.md`：composed-from 加 032；Last regenerated 改 2026-05-13 00:19:36；header summary 重写为 032 内容；Prior 031/030/029 与 032 的 surface 关系更新

Auto-updated:
- `projects/ai_video_management/backend/libs/actor_pool.py` — `preview_prompts` + `generate_batch` seeds 参数
- `projects/ai_video_management/backend/libs/api.py` — `GenerateActorsBody.seeds` + 新 endpoint + method-not-allowed + docstring
- `projects/ai_video_management/frontend/src/api.ts` — `PromptPreviewResult` + `previewPrompts` + `GenerateActorsRequest.seeds`
- `projects/ai_video_management/frontend/src/components/ActorPoolGenerator.tsx` — preview 流程改写 + `PromptPreviewModal`
- `projects/ai_video_management/frontend/src/components/ActorGrid.tsx` — PAGE_SIZE 50
- `projects/ai_video_management/frontend/src/styles.css` — 8 条 preview-modal rules
- `specs/development/ai_video_management/final_specs/spec.md` — 新 FR-9j + FR-9f/FR-88/FR-91 改
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — U3.15 加 preview 断言
- `specs/development/ai_video_management/user_input/revised_prompt.md` — header / composed-from / 032 summary
- `specs/development/ai_video_management/user_input/follow_ups/032-20260513-001936-grid-page-size-and-prompt-preview.md` (NEW)

No conflicts found in:
- follow-up 031 (anti-wax prompt)：032 preview 显示的就是 031 改写后的 prompt，含 anti-wax + camera cue —— preview 真实反映 Kling 收到的内容
- follow-up 030 (grid bulk/assign)：PAGE_SIZE 50 不影响 select 模式 / 跨页 selection / bulk delete / assign 流程
- follow-up 029 (variance + resolution + Pillow)：preview 调 `_variance_for` 与 `_build_prompt`，与 generate 同代码路径
- follow-up 027 (concurrency)：seeds 流让每个 worker 用确定的 seed，9 路并发不变
- follow-up 026 (actor delete)：032 不动 delete 路径
- backend tests：boot-smoke 7/7 仍 pass

Verification:
- `preview_prompts(attrs, 3, 'normal')` 返 3 个 {seed, prompt}，每 prompt ≥1000 字符 + 含 anti-wax keywords ✓
- `generate_batch(attrs, 3, 'normal', seeds=preview.seeds)` 写入 sidecar，prompt 与 preview 字节级一致 ✓
- `generate_batch` seeds 长度 mismatch → `InvalidAttribute` ✓
- `generate_batch` seeds 含非 int → `InvalidAttribute` ✓
- `pytest tests/test_boot_smoke.py`: 7/7 ✓
- 全套 `pytest tests/`: 18 pass / 5 pre-existing fail（零回归）

## Follow-up 031 — 2026-05-13 00:16:00
Source: user_input/follow_ups/031-20260513-001600-photorealism-no-wax-face.md
Summary: 用户："请确保kling生成的人像是真人，目前生成的太假了，一看就是AI生成的，有的甚至像是蜡像脸"。Backend-only prompt 改写修 Kling 输出的蜡像脸 / 过度光滑 / 完美对称问题。

Backend:
- `libs/actor_pool.py`:
  - 改写 `_build_prompt(attrs, variance="")`:
    - 移除 `"photorealistic"` + `"sharp focus"` + `"8k"` 三个 AI/CG-correlated token（这些 token 在训练数据中常关联 render/CG aesthetic，把 Kling 推向蜡像脸）
    - 开头从 `"portrait headshot of ..."` → `"candid unposed portrait photograph of ..."`（candid + photograph 暗示真实照片）
    - 末尾追加固定段: `"natural ambient lighting, neutral uncluttered background, natural skin texture with visible pores and subtle imperfections, slight natural facial asymmetry, RAW unedited photograph aesthetic, no plastic skin, no waxy smoothness, no symmetrical perfection, no CG render look"` — positive 描述 + "no X" 形式的 anti-token（Kling text-to-image 不支持 negative_prompt 字段，但 prompt 内含 "no X" 仍有缓解效果）
  - 新增第 **18 个 variance pool `_VARIANCE_PHOTOREALISM`** (12 items): 真实相机 / 镜头 / 胶卷感 — Canon EOS R5 85mm f/1.4, Sony A7 IV 50mm f/1.8, Fujifilm X-T5 classic-chrome, Hasselblad medium-format, Kodak Portra 400 grain, Cinestill 800T halation, Leica M11, iPhone 15 Pro candid, Nikon Z9 105mm f/1.4, Pentax 67 medium-format, 35mm point-and-shoot, Polaroid SX-70。每 fragment 60-90 字符
  - `_variance_for(seed, gender)` 末尾加 `rng.sample(_VARIANCE_PHOTOREALISM, k=2)` — batch 中每张抽 2 个不同 camera/film cue，使一批生成像多个摄影师拍的而非同一 AI 出
- 长度 length-guard 不变（仍 ≥1000 chars）；signature 兼容

Frontend:
- 零改动 — 用户感知通过 backend prompt 改写自动生效，UX surface 不变

Spec / validation:
- `final_specs/spec.md` FR-9f: "17 池" → "18 池"；加 anti-wax 永久注入描述 (移除 photorealistic/sharp focus/8k + 追加 RAW/natural skin/no waxy 等)
- `validation/security.md`: 无新 carve-out — variance pool 仍 server-side hardcoded，prompt 改写不引入新输入面
- `validation/acceptance_criteria.md` U3.15: 加三项断言 — (a) sidecar 不含 "photorealistic"/"sharp focus"/"8k" 单独 token；(b) sidecar 含 "candid"/"natural skin texture"/"no waxy smoothness"/"RAW unedited"；(c) sidecar 至少含一项 `_VARIANCE_PHOTOREALISM` camera cue

User-input:
- `user_input/revised_prompt.md`：composed-from 加 031；Last regenerated 改 2026-05-13 00:16:00；header summary 重写为 031 内容；新增 "Prior follow-up 030" 行；Prior 029 描述更新（031 在其 17 池基础上加 PHOTOREALISM 第 18 池）

Auto-updated:
- `projects/ai_video_management/backend/libs/actor_pool.py` — `_build_prompt` 重写 + 新 pool + `_variance_for` 增 sample
- `specs/development/ai_video_management/final_specs/spec.md` — FR-9f 文案
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — U3.15 加三断言
- `specs/development/ai_video_management/user_input/revised_prompt.md` — header / composed-from / 031 summary + Prior 030/029 行
- `specs/development/ai_video_management/user_input/follow_ups/031-20260513-001600-photorealism-no-wax-face.md` (NEW)

No conflicts found in:
- follow-up 030 (grid bulk delete + assign)：030 仅改 frontend，031 仅改 backend prompt，正交
- follow-up 029 (rich variance + resolution)：031 在其 17 池基础上加第 18 池；`_build_prompt` 签名不变；resolution / Pillow / length-guard / sidecar 不动
- follow-up 027 (concurrency)：generate_batch 主循环不动；只是每张的 prompt 文本变化
- 已存在的 actor_0001..0009 sidecar：不重新生成（retro-fit 不在范围）；新生成立刻有 anti-wax + camera cue
- backend tests：boot-smoke 7/7 仍 pass

Verification:
- `_build_prompt(attrs)` 输出不含 "photorealistic" / "sharp focus" / "8k"，含 "candid"/"natural skin texture"/"RAW unedited"/"no waxy" ✓
- `_variance_for(seed=1, 'male')` 输出含至少一个 `_VARIANCE_PHOTOREALISM` 元素（Canon/Sony/Fujifilm/etc. 关键词出现）✓
- variance 长度仍 ≥1000 ✓
- `pytest tests/test_boot_smoke.py`: 7/7 ✓
- 全套 `pytest tests/`: 18 pass / 5 pre-existing fail（零回归）

## Follow-up 030 — 2026-05-13 00:11:16
Source: user_input/follow_ups/030-20260513-001116-grid-bulk-delete-and-assign.md
Summary: 用户："在演员池页面，加入以下功能，第一个是bulk delelte，第二个功能是assign charactor, 给我drop down的选项，先选择哪个短剧，在选择短剧里的人物，然后确定后，此演员会标记参演这部短剧的这个角色。一个演员可以同时出演多部剧.you may need a more powerful data store to store this kind of relationship..."。Interactive 决策: 复用 per-drama `casting.md`（many-to-many 原生支持）+ 单一 window.confirm + 客户端 loop 批量删除。**零 backend 改动** — 全部 frontend feature 走现有 endpoints。

Frontend:
- `src/components/ActorGrid.tsx` 大幅扩展：
  - 新增 props `tree: TreeNode | null`, `onChange: () => void`
  - 新 state: `selectMode` / `selectedIds: Set<string>` (跨页保留) / `busyBulk` / `assignOpen`
  - 派生 `DramaChoice[]` from tree (`extractDramas`)：filter `ai_videos/` 直接子目录 non-`_*`，对每个 drama 找 `characters/c*/` 子目录名
  - Tile click: select mode → `toggleSelected(id)`；否则 → navigate (现有行为)
  - Header 加 "✅ 选择" / "✕ 退出选择" 切换按钮
  - Tiles 加 `actor-tile-selected` class + checkmark overlay
  - Sticky footer bar (selectMode 时显示)：`已选 N / 总 M` + 全选 / 全清 / 🗑 批量删除 / 🎬 分配角色 按钮
  - `onBulkDelete`：window.confirm 单次 → loop `deleteActor(id)` for each id → 累计 ok/fail/unassign 计数 → toast + tree reload + onChange
  - 新内嵌组件 `AssignCharacterModal`：drama `<select>` + character `<select>` (filter regex `^c\d+(_.*)?$`) + notes textarea + 确认按钮 → loop `castingAssign(drama.path, role, actor_id, notes)` for each selected id → toast + onChange
- `src/App.tsx`：`<Route path="/actors" element={<ActorGrid tree={tree} onChange={() => setRefreshKey(...)} />} />`
- `src/styles.css`：加 `.actor-grid-header-actions` / `.actor-tile-selected` (蓝边 + box-shadow) / `.actor-grid-checkbox` (overlay 左上角圆形 checkbox) / `.actor-grid-select-bar` (sticky bottom + box-shadow) / `.actor-grid-select-count` (monospace) / 按钮 hover/disabled + `.actor-grid-bulk-delete` 危险红 hover

Backend:
- 零改动。所有逻辑走现有：
  - `POST /api/actors/delete` (FR-9i / follow-up 026) — 自带 cascade unassign
  - `POST /api/casting/assign` (FR-9g / follow-up 014)
  - `GET /api/tree` (FR-10) — 提取 dramas + characters

Spec / validation:
- `final_specs/spec.md` FR-91 大幅扩展：select mode + 跨页 Set selection + sticky footer + bulk delete 单 window.confirm + loop + per-actor 错误隔离 + assign modal (drama dropdown 从 tree 派生 + character dropdown regex `^c\d+(_.*)?$` + loop castingAssign + per-drama casting.md 原生支持多剧) 全部说明
- `validation/security.md` 无新 carve-out — 全部复用已有 endpoint surfaces
- `validation/acceptance_criteria.md` U3.18：加 select mode 切换 / 跨页 selection 保留 / 批量删除 toast + cascade / assign 模态 drama+character dropdown + 多剧分配同 actor 不冲突 断言

User-input:
- `user_input/revised_prompt.md`：composed-from 加 030；Last regenerated 改 2026-05-13 00:11:16；header summary 重写为 030 内容；Prior 029 / 028 与 030 的 surface 关系标注

Auto-updated:
- `projects/ai_video_management/frontend/src/components/ActorGrid.tsx` — select mode + bulk delete + AssignCharacterModal + 派生 dramas
- `projects/ai_video_management/frontend/src/App.tsx` — `<ActorGrid tree onChange />` props
- `projects/ai_video_management/frontend/src/styles.css` — 8 条新 rules + sticky footer
- `specs/development/ai_video_management/final_specs/spec.md` — FR-91 扩展
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — U3.18 扩展
- `specs/development/ai_video_management/user_input/revised_prompt.md` — header / composed-from / 030 summary
- `specs/development/ai_video_management/user_input/follow_ups/030-20260513-001116-grid-bulk-delete-and-assign.md` (NEW)

No conflicts found in:
- follow-up 029 (rich variance + resolution)：030 不动 generate 路径
- follow-up 028 (ActorGrid)：030 在其基础上扩展，分页 + 单 tile click → detail 默认行为不变
- follow-up 026 (actor delete)：030 通过 client-side loop 复用相同 endpoint
- follow-up 014 (CastingView)：030 写入相同 `casting.md` markdown 表；CastingView 读视图自动反映新写入
- `backend/libs/casting.py.Casting.unassign_actor_everywhere`：bulk delete 时每张都自动 cascade unassign
- backend tests：boot-smoke 7/7 仍 pass（零 backend 改动）

Verification:
- `pytest tests/test_boot_smoke.py`: 7/7 ✓
- 全套 `pytest tests/`: 18 pass / 5 pre-existing fail (与 029 同基线，零回归)
- Frontend tsc：新 ActorGrid 类型零错误（vite.config.ts 2 个 pre-existing path-typing 错误与本 follow-up 无关）

## Follow-up 029 — 2026-05-13 00:00:12
Source: user_input/follow_ups/029-20260513-000012-richer-variance-and-resolution-picker.md
Summary: 用户："当生成一个batch的时候，你需要加一些random的形容词到prompt里，... 你至少要加1000字以上的random形容词，然后在发给kling api。 然后生成的时候应该让我选在像素，default可以不用2k，4k 普通画质就可以"。Interactive 决策：resolution 选项 = 普通 / 2K / 4K，default 普通。

Backend:
- `libs/actor_pool.py` 加 17 个 variance pool tuples（gender-aware look archetype + gender-aware face features + jawline + cheekbones + brow + nose + lips + eyes + hair length/style/color + skin tone/texture + expression + mood + lighting + photography）；每池 8-14 项，每项 30-60 字符
- 重写 `_variance_for(seed, gender)`：每池 1-3 picks，~30-40 fragments 总和；末尾 `while len(result) < 1000:` 兜底循环；同 seed 完全可复现
- 加 `_RESOLUTION_PRESETS = {"normal": None, "2k": 2048, "4k": 4096}` + `DEFAULT_RESOLUTION = "normal"` + `RESOLUTION_OPTIONS = frozenset(...)`；常量 `JPEG_QUALITY = 95`
- `generate_batch(attrs, count, resolution="normal")` 签名扩展；校验 `resolution in RESOLUTION_OPTIONS` 否则 raise `InvalidAttribute`；Kling 返回 bytes 后若 `target_px is not None` 调 `_resize_jpeg(bytes, target_px)`；失败归入 `errors[]: resize_failed`，batch 继续
- 新静态方法 `_resize_jpeg(jpeg_bytes, target_px)`：Pillow `Image.open(BytesIO)` → `.convert("RGB")` → `.resize((target_px, target_px), Image.LANCZOS)` → `save(buf, "JPEG", quality=95)`
- `_build_sidecar(actor_id, attrs, prompt, seed, resolution="normal")` 加 resolution 字段到属性表
- `result.generated[i]` 携带 `"resolution"` 字段
- `__all__` 加 `DEFAULT_RESOLUTION` + `RESOLUTION_OPTIONS`
- imports 加 `random` (follow-up 027 已加) + `io.BytesIO` + `from PIL import Image`
- `libs/api.py`：`GenerateActorsBody.resolution: str = "normal"`；`actors_generate` 把 `body.resolution` 传给 `generate_batch`
- `backend/requirements.txt` 加 `pillow>=10.0`

Frontend:
- `src/api.ts`：`GenerateActorsRequest.resolution?: string`；`ATTR_OPTIONS.resolution = ["normal", "2k", "4k"] as const`
- `src/components/ActorPoolGenerator.tsx`：`useState<string>("normal")` for resolution；onSubmit pass through；useCallback dep 加 resolution；form-grid 加第 7 个 dropdown "画质"，option label "普通 (~1024px, Kling 原始)" / "2K" / "4K"

Spec / validation:
- `final_specs/spec.md` FR-9f 重写：body 加 `resolution`；详述 17 池 + ≥1000 字符 length-guard + Pillow Lanczos resize + `resize_failed` 错误类
- `final_specs/spec.md` FR-86：加 `resolution` enum 行
- `final_specs/spec.md` FR-88：六 → 七 dropdown，注明 resolution UX
- `validation/security.md` carve-out #7：加 (d) Pillow image-decode + resize hardening（仅信任 Kling JPEG / 已 SSRF-vetted / 5MB cap 前置 / 失败兜底）+ (e) resolution enum closed schema；Pillow 新 dep 跟踪上游 advisories
- `validation/acceptance_criteria.md` U3.15：标题加 "+ 029 rich variance + resolution"；新增 ≥1000 字符断言 + resolution=2k → 2048×2048 / 4k → 4096×4096 / normal → Kling 原始 / 8k → 400 invalid_attribute 四个分支

User-input:
- `user_input/revised_prompt.md`：composed-from 加 029；Last regenerated 改 2026-05-13 00:00:12；header summary 重写为 029 内容；Prior 028 / 027 描述与 029 的 surface 关系

Auto-updated:
- `projects/ai_video_management/backend/libs/actor_pool.py` — 17 池 + `_variance_for` 重写 + `_RESOLUTION_PRESETS` + `_resize_jpeg` + `generate_batch` 签名 + `_build_sidecar` resolution 字段 + `__all__`
- `projects/ai_video_management/backend/libs/api.py` — `GenerateActorsBody.resolution` + 传参
- `projects/ai_video_management/backend/requirements.txt` — `pillow>=10.0`
- `projects/ai_video_management/frontend/src/api.ts` — `GenerateActorsRequest.resolution` + `ATTR_OPTIONS.resolution`
- `projects/ai_video_management/frontend/src/components/ActorPoolGenerator.tsx` — 第 7 dropdown + state + dep
- `specs/development/ai_video_management/final_specs/spec.md` — FR-9f 重写 + FR-86 / FR-88 扩展
- `specs/development/ai_video_management/validation/security.md` — carve-out #7 加 (d) / (e)
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — U3.15 扩
- `specs/development/ai_video_management/user_input/revised_prompt.md` — header / composed-from / 029 summary
- `specs/development/ai_video_management/user_input/follow_ups/029-20260513-000012-richer-variance-and-resolution-picker.md` (NEW)

No conflicts found in:
- follow-up 028 (ActorGrid)：029 不动 grid 路径；grid 仍用 `/api/actors` + lazy thumbnail，2K/4K 选项不影响 grid 行为
- follow-up 027 (concurrency + race-safe)：029 在 `_variance_for` 函数体扩展 pools，不动外层并发 / 分配 / cap
- follow-up 026 (actor delete)：029 不重叠 delete 路径
- follow-up 025 (Kling-only)：KlingProvider / JWT / SSRF-vet / cap 完全不动；resolution upscale 仅作用于 provider 返回的 bytes
- 已生成的 `_actors/actor_0001..0009` 老 sidecar：不重写（历史 artifact 保留；未来 regen 才有 `resolution` 字段 + 长 variance prompt）
- backend tests：boot-smoke 7/7 仍 pass

Verification (inline smoke):
- `_variance_for(seed=1, gender='male')` 输出长度 ≥ 1000；`_variance_for(seed=1, gender='male')` 二次调用 byte-equal（可复现）✓
- `_variance_for(seed=1, gender='male')` ≠ `_variance_for(seed=2, gender='male')` (不同 seed 不同 variance) ✓
- `_resize_jpeg(test_1024_jpeg, 2048)` 输出 Pillow 解码 size = (2048, 2048) ✓
- `_resize_jpeg(test_1024_jpeg, 4096)` 输出 size = (4096, 4096) ✓
- `generate_batch(attrs, count=1, resolution="invalid")` raise InvalidAttribute ✓
- `pytest tests/test_boot_smoke.py`: 7/7 ✓
- 全套 `pytest tests/`: 18 pass / 5 pre-existing fail (与 028 同基线，零回归)

## Follow-up 028 — 2026-05-12 23:43:09
Source: user_input/follow_ups/028-20260512-234309-actor-grid-view.md
Summary: 用户："current view of actors is only one at a time, need to first give me a grid like view to compare all pictures you could do paging if cannot fit all into one page, but one at a time is not efficient"。**新 `ActorGrid` 视图**: 一屏多图对比的演员池 grid，替代单张点击 workflow。**零 backend 改动** — 全部走 follow-up 014 已存的 `GET /api/actors` + follow-up 005 的 `GET /api/media`。

Frontend:
- `src/components/ActorGrid.tsx` (NEW)：React 组件，mount 时 `listActors()` → 内部 state；`PAGE_SIZE = 12`；响应式 CSS grid `repeat(auto-fill, minmax(180px, 1fr))`；每 tile 是 `<button>` 含 `<img loading="lazy">` + `actor_NNNN` + 4 个属性 chip (ethnicity / gender / age_range / look)；click 触发 `navigate('/file/' + encodeURIComponent(image_path))`；pagination 控件 (首页 / 上一页 / `第 N / M 页` / 下一页 / 末页) 仅 `actors.length > 12` 时渲染；empty / loading / error 三态 (error banner + reloadKey state-bump 重试)；`aria-live="polite"` 在页码指示
- `src/App.tsx`：import `ActorGrid`；加 `<Route path="/actors" element={<ActorGrid />} />`
- `src/components/Sidebar.tsx`：import `useNavigate` from `react-router-dom`；构造期拿 `navigate`；在 `isActorsRoot` 现有 🎭 生成演员 按钮后加 🔲 网格 按钮 sibling，onClick 跳 `/actors`
- `src/styles.css`：新增 14 条 `.actor-grid-page` / `.actor-grid-header` / `.actor-grid-pagination` / `.actor-grid-page-indicator` / `.actor-grid` / `.actor-tile` (hover + focus-visible) / `.actor-tile-image` / `.actor-tile-meta` / `.actor-tile-id` / `.actor-tile-chips` / `.actor-tile-chip` / `.actor-grid-empty` rules

Backend:
- 零改动（`GET /api/actors` from follow-up 014 已满足全部数据需求）

Spec / validation:
- `final_specs/spec.md` 新增 **FR-91** ActorGrid 完整契约 (route / fetch / tile / pagination / empty/loading/error 三态)
- `final_specs/spec.md` 扩 **FR-87** 提及网格按钮 + 路由 + 入口位置
- `validation/acceptance_criteria.md` 新增 **U3.18** scenario：空池 empty state / 5 actors 无分页 / 13 actors 跨页 2 / 25 actors 3 页 / tile click → `/file/{path}` / error retry
- `validation/acceptance_criteria.md` 覆盖矩阵加 `FR-91 | U3.18 (ActorGrid 分页，follow-up 028)`
- `validation/security.md` 无新 carve-out — grid 是纯 GET 读取面 (`/api/actors`)，follow-up 014 carve-out 已涵盖；本 follow-up 不引入新写入面或新出站 HTTP

User-input:
- `user_input/revised_prompt.md`：composed-from 加 028；Last regenerated 改 2026-05-12 23:43:09；header summary 重写为 028 内容；Prior 027 / 026 跟 028 的 surface 关系标注

Auto-updated:
- `projects/ai_video_management/frontend/src/components/ActorGrid.tsx` (NEW) — paginated grid
- `projects/ai_video_management/frontend/src/App.tsx` — 加 `/actors` route + import
- `projects/ai_video_management/frontend/src/components/Sidebar.tsx` — 加 🔲 按钮 + `useNavigate`
- `projects/ai_video_management/frontend/src/styles.css` — 14 条新 CSS rules
- `specs/development/ai_video_management/final_specs/spec.md` — FR-91 新增 + FR-87 扩展
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — U3.18 scenario + matrix
- `specs/development/ai_video_management/user_input/revised_prompt.md` — header / composed-from / 028 summary
- `specs/development/ai_video_management/user_input/follow_ups/028-20260512-234309-actor-grid-view.md` (NEW)

No conflicts found in:
- follow-up 027 (concurrency + variance)：028 不动 generate 路径或 actor_pool，完全正交
- follow-up 026 (actor delete)：028 不重叠 delete 按钮，sidebar 🗑 仍是删除入口；grid 是 read-only
- follow-up 025 (Kling-only)：028 不动 provider
- follow-up 014 (CastingView)：CastingView 的 assign-mode grid 是 drama-scoped + filtered；ActorGrid 是 pool-level + 无 filter，surface 独立
- follow-up 022 (sidebar collapse-all)：028 加按钮但不动 collapse 逻辑
- `_actors/_deleted/` (follow-up 026)：grid 不显示已删除 actor（`GET /api/actors` 只 list `_actors/` 不含 `_deleted/`），一致行为

Verification:
- `pytest tests/test_boot_smoke.py`: **7/7 通过** ✓ (零 backend 改动)
- 全套 `pytest tests/`: 18 pass / 5 pre-existing fail (与 follow-up 027 完成时同样基线，零回归)
- TypeScript 编译：新 `ActorGrid.tsx` 导入 / 类型零错误（vite.config.ts 的 2 个 pre-existing path-typing 错误与本 follow-up 无关）
- 手工验证：route `/actors` 渲染、tile click 跳 `/file/...`、pagination 按钮 disabled/enabled 切换正确

## Follow-up 027 — 2026-05-12 23:26:56
Source: user_input/follow_ups/027-20260512-232656-concurrency-and-variance.md
Summary: 用户："current generation of actor picture is too slow, kling api allow 9 concurrent request, please remove any limitation on your side and leverage the 9 concurrency on kling api, also, when I let you do batch generation, you should introduce a lot of variance to the text on top of the basic info, ..."。**两个独立修复**: (1) **9-way 并发** — frontend `ActorPoolGenerator` 从串行 await 改用 9-worker pool (`CONCURRENCY=9` 对齐 Kling API)；20 张 batch 从 ~50s 降到 ~6-9s。Backend FastAPI sync endpoint 已经跑在 threadpool，9 个并发请求自然分配 9 个工作线程。(2) **Per-image variance** — `_variance_for(seed, gender)` 从 5 个 server-side 英文 tuple pool (gender-specific face features / skin tones / face shapes / eye descriptors / hair descriptors) 按 seed 抽 fragment 注入 prompt，避免同 base prompt 产生 near-duplicates。**Race-safe ID 分配**：之前的 "pre-compute `next_id + offset`" 在 9 并发下同 id 冲突；改用 `_allocate_actor_id` 循环 `mkdir(exist_ok=False)` 原子分配；`_reap_incomplete_folders` 独立提取，仅 batch 开始调一次（之前混在 `_next_actor_id_num` 内会跟 concurrent allocators 互相 reap）。**`MAX_BATCH_COUNT` 20→50**。

Backend:
- `libs/actor_pool.py`: import 加 `random`；新增 `_MAX_ID_ALLOC_SCAN = 1000` 常量
- 加 5 个 variance pool tuples (`_VARIANCE_FACE_FEATURES_MALE/FEMALE`, `_VARIANCE_SKIN_TONES`, `_VARIANCE_FACE_SHAPES`, `_VARIANCE_EYE_DESCRIPTORS`, `_VARIANCE_HAIR_DESCRIPTORS`)，每池 6-8 项 English fragments
- 新 module-level fn `_variance_for(seed, gender) -> str`：`random.Random(seed)` 每池 `choice` 一项 join 成单字串；同 seed 同 gender 完全可复现
- `ActorPool._build_prompt(attrs, variance: str = "") -> str`：在 base parts 中 `attrs.look` 之后 / `style` 之前插入 variance（不传时行为不变，向后兼容）
- 新方法 `ActorPool._allocate_actor_id(actors_dir) -> tuple[str, Path]`: `mkdir(exist_ok=False)` 循环往上找 free slot；OSError → `GenerationDirMissing`；1000 attempts 越界也 `GenerationDirMissing`
- `_reap_incomplete_folders(actors_dir)` 提取为独立 staticmethod（之前嵌在 `_next_actor_id_num` 里跟并发 race）；`_next_actor_id_num` 现在纯扫描无副作用
- `generate_batch` 主循环重写：开头 `_reap_incomplete_folders` 一次；每张图片 `_allocate_actor_id` 原子分配 → `_variance_for(seed, gender)` → `_build_prompt(attrs, variance=...)` → provider call → sidecar 用 varianced prompt
- `MAX_BATCH_COUNT = 50`

Frontend:
- `src/components/ActorPoolGenerator.tsx`:
  - 加常量 `CONCURRENCY = 9` + `MAX_BATCH_COUNT = 50`
  - `Progress.current: number` → `Progress.inFlight: number`
  - `onSubmit` 主循环重写为 worker pool：`claimSlot` 抽 slot；9 个 worker `await Promise.all([])` 并发；每 worker 循环到 slot 用完；`inFlight` 计数随 in-flight workers 起落；`cancelledRef` 检查放在 `claimSlot` 内 — 取消时新 slot 拿不到，已 in-flight 的 worker 完成后正常 tally
  - count 输入 `max={20}` → `max={MAX_BATCH_COUNT}`；clamp 同步
  - Button busy 文字 `生成中… (current / total)` → `生成中… (done+failed / total)` (current 已被 inFlight 替换，进度按"已完成数"展示更直观)
  - `ProgressPanel`：增 `⚡ 并发 N` chip 显示当前 in-flight workers
- `src/styles.css`：加 `.progress-inflight { color: #1e40af; font-weight: 600; }`

Spec / validation:
- `final_specs/spec.md` FR-9f 重写：详述 race-safe `_allocate_actor_id` (mkdir-exist_ok-False atomic) + variance pool 注入流程 + 9 并发 backend threadpool 路径；count cap 20→50
- `final_specs/spec.md` FR-88: 模态 count input 上限 20→50；描述 9-worker pool + `⚡ 并发 N` chip
- `validation/security.md` carve-out #7：增 3 项硬化 — (a) race-safe ID allocation 关闭 9 并发下的 ID 冲突 race；(b) variance pools server-side hardcoded，无新 prompt-injection 面；(c) count cap 50 仍 bound 总 outbound HTTP wave
- `validation/acceptance_criteria.md` U3.15：标题加 "+ 027 concurrency + variance"；新增断言 (sidecar prompt 互不相同 / 至少含一个 variance fragment / count cap 改 21→51 / 9 并发 distinct ids)

User-input:
- `user_input/revised_prompt.md`：composed-from 加 027；Last regenerated 改 2026-05-12 23:26:56；header summary 重写为 027 内容；Prior 026 与 Prior 025 重写描述跟 027 的 surface 关系

Auto-updated:
- `projects/ai_video_management/backend/libs/actor_pool.py` — variance pools + `_variance_for` + `_allocate_actor_id` + `_reap_incomplete_folders` + 重写 `generate_batch` + cap 50
- `projects/ai_video_management/frontend/src/components/ActorPoolGenerator.tsx` — worker pool + cap 50 + progress shape (current→inFlight) + 并发 chip
- `projects/ai_video_management/frontend/src/styles.css` — `.progress-inflight` rule
- `specs/development/ai_video_management/final_specs/spec.md` — FR-9f 重写 + FR-88 改写
- `specs/development/ai_video_management/validation/security.md` — carve-out #7 第一段增 3 项硬化
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — U3.15 扩
- `specs/development/ai_video_management/user_input/revised_prompt.md` — header / composed-from / 027 summary
- `specs/development/ai_video_management/user_input/follow_ups/027-20260512-232656-concurrency-and-variance.md` (NEW)

No conflicts found in:
- follow-up 026 (actor folder delete)：027 改 generate 路径，026 改 delete 路径，正交
- follow-up 025 (Kling-only)：027 仍用同一 KlingProvider，只是前端并发数 + variance + race-safe 分配；KlingProvider 的 JWT / SSRF-vet / 30s timeout / 5MB cap 全部不动
- follow-up 023 (mp4 delete)：完全独立 surface
- follow-up 018 (pollinations retry)：retry 代码 follow-up 025 已删；027 不依赖 retry
- `backend/libs/api.py` / `backend/libs/casting.py`: `ActorPool(exposed, resolver)` 构造签名不变；`generate_batch(attrs, count)` 公开签名不变
- `backend/tests/` 全部测试：boot-smoke 7/7 仍 pass；其他测试不依赖 actor_pool generate 路径
- 已生成的 `_actors/actor_0001..0009/actor_NNNN.md` 老 sidecar 中无 variance fragment 字样：那是 follow-up 027 之前生成的，retroactive 不重写；用户用新按钮重新生成才会有 variance

Verification (inline smoke):
- `_variance_for(seed=1, gender='male')` 与 `_variance_for(seed=2, gender='male')` 输出不同；同 seed 多次调用输出相同 ✓
- `_build_prompt(attrs, variance=v)` 含 v；`_build_prompt(attrs)` 不含 ✓
- 9 个线程并发调 `_allocate_actor_id(空 _actors/)` → 9 个 distinct actor_0001..0009 ✓
- `_reap_incomplete_folders` 仍正确回收 jpg-less folders；保留有 jpg 的 folder ✓
- `pytest tests/test_boot_smoke.py`: **7/7 通过** ✓
- 全套 `pytest tests/`: 18 pass / 5 pre-existing fail (与 follow-up 026 完成时同样 5 个 wukong_juexing-fixture failures，零回归)

## Follow-up 026 — 2026-05-12 23:10:14
Source: user_input/follow_ups/026-20260512-231014-actor-folder-delete.md
Summary: 用户："lets add a delete button at actor folder level, after delete, it will be moved to _delete folder similar to the mp4 delete feature"。**Sidebar 每个 `ai_videos/_actors/actor_NNNN/` 行加 🗑 软删除按钮**：移动整个 actor folder 到 `ai_videos/_deleted/_actors/actor_NNNN/`（镜像 follow-up 023 的 `_deleted/` 子路径 pattern，但作用于 folder 而非单文件）。Interactive 决策："Auto-unassign then delete" → cascade-unassign 模式：endpoint 先 sweep 所有 drama 的 `casting.md` 移除引用该 actor_id 的行，再原子 rename folder。响应携带 `unassigned: [{drama, role}]` 列表供 UI 报告。

Backend:
- `libs/actor_pool.py` 加 4 个 exceptions: `ActorNotFound` / `ActorAlreadyDeleted` / `ActorDeleteTargetExists` / `ActorDeleteFailed`；加方法 `ActorPool.delete_actor(actor_id: str) -> dict[str, str]`：校验 `_ACTOR_ID_RE` → `is_dir()` + `is_symlink()` reject → target = `resolver.root / "ai_videos" / "_deleted" / "_actors" / actor_id` → target.exists 拒 → mkdir parents → atomic `src.rename(target)` → 返回 `{from, to}`；`__all__` 扩展含 4 个新 exceptions
- `libs/casting.py` 加方法 `Casting.unassign_actor_everywhere(actor_id: str) -> list[dict[str, str]]`：walk `ai_videos/` 直接 children（跳 `_`-prefix system folders 与 non-dir / symlink），对每个 drama 的 `casting.md` parse → 过滤 actor_id 匹配的行 → 若有移除则 `_write()` 重写文件（复用 `assign()` 的 atomic temp+os.replace 路径）→ 累计 `{drama, role}` 返回；不动 unchanged casting.md 减少 mtime churn
- `libs/api.py` import 加 4 个新 actor_pool exceptions；新 Pydantic `DeleteActorBody { actor_id: str }`；新 endpoint `POST /api/actors/delete`：cascade 先 (OSError → 500 `cascade_failed`)，folder move 后；exception 映射 `InvalidAttribute` → 400 `invalid_actor_id`、`ActorNotFound` → 404 `actor_not_found`、`ActorDeleteTargetExists` → 409 `target_exists`、`ActorDeleteFailed` → 500 `move_failed`；method-not-allowed handler `GET/PUT/PATCH/DELETE` → 405；docstring endpoint count 14 → 15

Frontend:
- `src/api.ts` 加 `interface DeleteActorResult { from, to, unassigned: { drama, role }[] }` + `export async function deleteActor(actorId)` POST `/api/actors/delete`
- `src/components/Sidebar.tsx` 加 `ACTOR_ID_RE = /^actor_\d{4,}$/` 常量；`deletingActorId` state；`onActorDeleteClick` useCallback (window.confirm → deleteActor → 复用 `renameToast` surface 上 "已删除 actor_NNNN（解除 N 个 casting 引用）")；render loop 派生 `isActorEntry` flag (path parts.length===3 且 parts[0]==="ai_videos" 且 parts[1]==="_actors" 且 parts[2] 匹配 ACTOR_ID_RE) + 在该行 render 🗑 按钮（与 `_actors/` 的 🎭 生成演员 sibling pattern）；按钮 in-flight label "删除中…"
- `src/styles.css` 加 `.actor-delete-btn` rule（与 `.drama-rename-btn` 同基线尺寸；hover 时 border-color → `var(--error-border, #c53030)`；disabled opacity 0.55）

Spec / validation:
- `final_specs/spec.md` 新增 **FR-9i** `POST /api/actors/delete` 完整契约：body shape / cascade-first 顺序 / 状态码 / 符号链接 reject / `_next_actor_id_num` 不扫 `_deleted/` 故 ID 可复用 / EXPOSED_TREE 不变；扩 **FR-87** 加 row-level 🗑 按钮描述（hides under `_deleted/`）
- `validation/security.md` carve-out 加 **#7-bis**：4 项硬化 (actor_id shape strict、source/target 完全 derived 无 user-path、symlinks reject、atomic rename) + 3 项 residual risk (GUARDED_ROUTES gap 与 carve-out #7 同步、ID 复用是 intentional v1、cascade multi-file 非原子 race window) + coverage matrix 加 FR-9i 行 → `SEC-ACTORS-DELETE`
- `validation/acceptance_criteria.md` 加 **U3.17** scenario：fixture 2 个 actor + 2 个 drama casting.md → POST /api/actors/delete → 验证 unassigned 列表 + folder 移动 + casting.md 重写 + 重复删除返 404 + shape 400 + 不存在 actor 404 + ID slot 复用 + 405；coverage 矩阵加 `FR-9i | U3.17 (actors/delete，follow-up 026)`

User-input:
- `user_input/revised_prompt.md`：composed-from 加 026；Last regenerated 改 2026-05-12 23:10:14；header summary 重写为 026 范围；prior follow-up 025 标记为 "保持有效；026 在其上加新写入面 `POST /api/actors/delete`"

Auto-updated:
- `projects/ai_video_management/backend/libs/actor_pool.py` — 4 个新 exceptions + `delete_actor()` 方法 + `__all__` 扩展
- `projects/ai_video_management/backend/libs/casting.py` — `unassign_actor_everywhere()` 方法
- `projects/ai_video_management/backend/libs/api.py` — import 扩展 + `DeleteActorBody` + `POST /api/actors/delete` 实现 + method-not-allowed handler + docstring endpoint count 15
- `projects/ai_video_management/frontend/src/api.ts` — `DeleteActorResult` + `deleteActor()`
- `projects/ai_video_management/frontend/src/components/Sidebar.tsx` — 🗑 button + state + callback + 派生 flag
- `projects/ai_video_management/frontend/src/styles.css` — `.actor-delete-btn` rule
- `specs/development/ai_video_management/final_specs/spec.md` — FR-9i 新增 + FR-87 扩展
- `specs/development/ai_video_management/validation/security.md` — carve-out #7-bis + coverage matrix FR-9i 行
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — U3.17 scenario + coverage matrix FR-9i 行
- `specs/development/ai_video_management/user_input/revised_prompt.md` — header / composed-from / 026 summary
- `specs/development/ai_video_management/user_input/follow_ups/026-20260512-231014-actor-folder-delete.md` (NEW)

No conflicts found in:
- follow-up 023（mp4 delete）: 026 在 sub-path mirroring + soft-delete 语义上对齐；不抢同一文件路径（mp4 = file，026 = folder）
- follow-up 025（Kling-only provider）: 026 不动 actor_pool 的 Kling 调用面；新 `delete_actor` 与 Kling provider 独立
- follow-up 014（casting workflow）: 026 通过 cascade 主动保持 casting.md 一致；不破坏 FR-9g / FR-9h
- follow-up 022（sidebar collapse-all）: 026 加新按钮但不动 expand state 逻辑
- 已生成的 `_actors/actor_0001..0009/` 文件夹: 用户使用新按钮后会软删除，原 sidecar 内容（提到 "pollinations.ai" 的历史 artifact）随 folder 移到 `_deleted/_actors/`，不会被修改
- backend tests: 现有 7 boot-smoke 测试不依赖 actor_pool 写入面，未受影响

Verification (inline smoke):
- `python -c "from libs.actor_pool import ActorNotFound, ActorDeleteFailed, ActorDeleteTargetExists, ActorAlreadyDeleted; from libs.casting import Casting; from libs import api; print(hasattr(Casting,'unassign_actor_everywhere'), hasattr(api,'DeleteActorBody'))"` → `True True` ✓
- `pytest tests/test_boot_smoke.py`：**7/7 通过** ✓
- 全套 `pytest tests/`：18 pass / 5 pre-existing fail (与 follow-up 025 完成时同样的 5 个 wukong_juexing-fixture-missing failures，零回归)

## Follow-up 025 — 2026-05-12 22:51:47
Source: user_input/follow_ups/025-20260512-225147-kling-only-provider-and-env-file.md
Summary: 用户："Lets remove the rest options to generate pictures, only use kling api key, here is the key you can put it in some local env file that is not tracked by git" + 直接提供 Access/Secret Key。**把 face generation 收窄为 Kling-only**：删除 follow-up 021 引入的 multi-provider chain (Pollinations + AI Horde) + follow-up 024 的 chain-fallback 静默 skip 行为；Kling env vars 升为 **required**，缺失时启动期 failfast。**凭证存储**：新增 `projects/ai_video_management/backend/.env`（根 `.gitignore` `.env` pattern 已覆盖，不入 git）+ stdlib `libs/env_loader.py`（KEY=VALUE 解析，**不引入 python-dotenv**）+ `main.py` 与 `libs/asgi.py` 启动期 `load_env_file()`。

Backend:
- `libs/actor_pool.py` 重写：删除 `PollinationsProvider` + `AIHordeProvider` + `Provider` Protocol + `ProviderChain` + `_FetcherShimProvider` + `HttpFetcher` + `_default_fetcher` + `_parse_retry_after` + `_RETRY_BACKOFFS_SECONDS` + `_RETRY_AFTER_CAP_SECONDS` + `POLLINATIONS_BASE` + `_build_pollinations_url` + 全部 `AIHORDE_*` 常量 + `PROVIDERS_ENV_VAR` + `_DEFAULT_PROVIDER_NAMES` + `_PROVIDER_FACTORIES` + `_build_default_chain`
- `KlingProvider` 保留并升为唯一 provider；`from_env()` 行为不变；`ActorPool.__init__` 移除 `fetcher` + `chain` kwargs，新增 `provider: KlingProvider | None`；缺 env → 构造期 `RuntimeError("kling env keys missing; set KLING_ACCESS_KEY + KLING_SECRET_KEY ...")`
- `_build_sidecar` 字符串 "AI-generated actor face (pollinations.ai, follow-up 014)" → "(Kling text-to-image, follow-up 025)"
- `__all__` 收窄到 Kling-only + 通用常量
- `libs/env_loader.py` (NEW)：~30 行 stdlib `load_env_file(path: Path) -> int`；skip 空行 + `#` 注释；只 `os.environ.setdefault`（已存在 env 优先）；FileNotFoundError + OSError → return 0
- `main.py`：`load_env_file(Path(__file__).resolve().parent / ".env")` 在 import `libs.api` 前调用
- `libs/asgi.py`：同上，`Path(__file__).resolve().parent.parent / ".env"` (从 libs/ 上一级)

Frontend:
- `frontend/src/components/ActorPoolGenerator.tsx`：删除 `INTER_REQUEST_THROTTLE_MS = 2000` 常量 + 主循环 `await setTimeout(2000)` 块；删除 `phase: "throttling"` 状态 (`Progress.phase` 收窄到 `"idle" | "generating"`)；删除 ProgressPanel "⏸ 等待限速冷却…" 分支 + footer "等待 2s 防限速…" 按钮文本；删除 `<p className="rate-limit-hint">ℹ️ pollinations.ai 免费 endpoint 有限速 …</p>` banner
- `frontend/src/styles.css`：删除 `.rate-limit-hint { ... }` 整个 rule block（follow-up 018 引入的 CSS class 已无引用）

Spec / validation:
- `final_specs/spec.md` FR-9f 重写：删除 (a) Pollinations + (b) AI Horde 段；保留 Kling 段并提到 Kling env vars 升 required + .env 加载流程 + failfast；删除 `AI_VIDEO_MGMT_FACE_PROVIDERS` 提及；FR-9 master 注释 "outbound HTTP calls (pollinations.ai)" → "Kling text-to-image per follow-up 025"
- `validation/security.md` carve-out #7 重写：从 3-provider chain hardening 收窄为 Kling-only；新增 .env 加载流程 + .env 文件不在 EXPOSED_TREE (`projects/` 不在 FR-7 的 5 个 root 内) 的说明；residual risks 收窄为 (i) Kling 单点 + (ii) Kling CDN TOCTOU + (iii) 内容过滤 + (iv) 内网 egress
- `validation/security.md` 全文 `SEC-OUTBOUND-POLLINATIONS` → `SEC-OUTBOUND-KLING`（两处）
- `validation/acceptance_criteria.md` U3.15：标题 + Given 行的 monkey-patch 注释改为 Kling；新增 "KLING env 已设" precondition

User-input:
- `user_input/revised_prompt.md`：composed-from 加 025；Last regenerated 改 2026-05-12 22:51:47；header summary 替换为 025 内容（删除 024 长 summary 文本但保留 follow-up 024 reference）；Prior follow-up 024 标记为 "已被 025 部分覆盖：KlingProvider + JWT + aspect ratio mapper + SSRF-vet 保留，chain 抽象删除"

Auto-updated:
- `projects/ai_video_management/backend/.env` (NEW，untracked) — Kling access + secret key
- `projects/ai_video_management/backend/libs/env_loader.py` (NEW) — stdlib KEY=VALUE 加载器
- `projects/ai_video_management/backend/libs/actor_pool.py` — Kling-only 重写 (~340 行 net delete)
- `projects/ai_video_management/backend/main.py` — `load_env_file()` 调用
- `projects/ai_video_management/backend/libs/asgi.py` — `load_env_file()` 调用
- `projects/ai_video_management/frontend/src/components/ActorPoolGenerator.tsx` — throttle + hint UI 删除
- `projects/ai_video_management/frontend/src/styles.css` — `.rate-limit-hint` CSS 删除
- `specs/development/ai_video_management/final_specs/spec.md` — FR-9f Kling-only 重写
- `specs/development/ai_video_management/validation/security.md` — carve-out #7 Kling-only 重写 + SEC-OUTBOUND-KLING rename
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — U3.15 Kling
- `specs/development/ai_video_management/user_input/revised_prompt.md` — header / composed-from / 025 summary
- `specs/development/ai_video_management/user_input/follow_ups/025-20260512-225147-kling-only-provider-and-env-file.md` (NEW)

No conflicts found in:
- `frontend/src/api.ts` / `frontend/src/components/Sidebar.tsx` / `frontend/src/components/Reader.tsx` / `frontend/src/components/ImageRefView.tsx`：HTTP API shape (`POST /api/actors/generate`) 不变
- `backend/libs/api.py` / `backend/libs/casting.py` / `backend/libs/media_archiver.py`：`ActorPool(exposed, resolver)` 构造签名兼容（新增的 `provider` kwarg 是可选）
- `backend/tests/`：无 actor_pool 测试 (follow-up 014-024 推迟 pytest)，无 `fetcher=` / `chain=` 引用，零回归
- 已生成的 `ai_videos/_actors/actor_0001..0009/actor_NNNN.md` sidecar 中 "pollinations.ai, follow-up 014" 字样：保留为历史 artifact（未来 regen 才覆盖）
- follow-up 014-024 follow-up draft 文件本身：保留为审计历史，不删
- `.claude/skills/agent_team/` 与 `.claude/agent_refs/`：本 follow-up 是 project-scoped instruction，不动 common surface

Verification (inline smoke):
- `load_env_file(backend/.env)` 加载 2 个 keys ✓；二次调用 already-set env 不被覆写 ✓；missing file → 0 ✓
- `actor_pool.__all__` 收窄；`PollinationsProvider` / `AIHordeProvider` / `ProviderChain` / `_FetcherShimProvider` / `POLLINATIONS_BASE` / `AIHORDE_BASE_URL` / `PROVIDERS_ENV_VAR` / `_build_default_chain` / `HttpFetcher` / `Provider` 全部 `hasattr` 为 False ✓
- `KlingProvider.from_env()` 加载 env 后返 `KlingProvider` instance ✓
- `_make_kling_jwt('AKtest','SKtest', exp_seconds=60)` 仍生成 3-part JWT ✓
- `ActorPool(FakeExposed, FakeResolver)` 在缺 env 时 raise `RuntimeError("kling env keys missing ...")` ✓
- `pytest tests/test_boot_smoke.py`: **7/7 通过** ✓
- 全套 `pytest tests/`: 18 pass / 5 pre-existing fail (sub_type_lookup / tree_walker + 2 origin-host edge — 全部在 stashed pre-025 tree 上同样 5 fail，零回归)
- Frontend `tsc --noEmit`：仅 vite.config.ts 的 2 个 pre-existing `path` typing 错误，actor-pool / sidebar 编辑零 error

## Follow-up 024 — 2026-05-12 23:30:00
Source: user_input/follow_ups/024-20260512-233000-kling-text-to-image-provider.md
Summary: 用户提议 "if I give you kling text to image api, would that help?" 后，先 push back 之前用户提的方案 A (TPDNE — StyleGAN/FFHQ documented Asian bias，命中率仅 10-30%，需 ML classifier 或人工 curation) 与方案 C (Generated.Photos — ToS 明禁 "caching, stockpiling, or downloading photos as stand-alone files")，研究确认两者均不可行；Kling 是真正适配（商业级 + 用户已有 access + ~1-3s/img + prompt-based attribute control）。**加 Kling 作为第 3 个 face provider，放 chain 首位**。

实现:
- 新增 `KlingProvider` 类：JWT HS256 + async submit + poll + r2-CDN download；遵循 follow-up 021 引入的 Provider Protocol
- `_make_kling_jwt(ak, sk)`：纯 stdlib (`hmac` + `hashlib` + `json` + `base64`)，3-segment JWT (header.payload.signature)，claims `{iss: ak, exp: now+1800, nbf: now-5}`；**不引入 `PyJWT` 依赖**
- `_kling_aspect_ratio(width, height)`：从 (512, 512) 推断 "1:1" / "16:9" / "9:16" / "4:3" / "3:4"（Kling 不接受任意分辨率必须 enum）
- `KlingProvider.from_env()`：lazy 读 `KLING_ACCESS_KEY` + `KLING_SECRET_KEY` env vars，缺任一返 None 让 chain factory 静默跳过
- 流程: POST `https://api.klingai.com/v1/images/generations` `{model_name: "kling-v1", prompt, aspect_ratio, n: 1}` → 检 `code == 0` → 拿 `data.task_id` → poll GET `/v1/images/generations?pageSize=500` 每 2s（max 120s）→ 找匹配 task → 检 `task_status == "succeed"` (or `"failed"` → raise) → `task_result.images[0].url` → 复用现有 `_is_safe_download_host` SSRF-vet → download with `follow_redirects=True` + 30s timeout + 5MB cap
- `_PROVIDER_FACTORIES["kling"] = lambda: KlingProvider.from_env()` —— factory 可返 None
- `_build_default_chain` 加 `if instance is None: continue` 支持 None-returning factories
- `_DEFAULT_PROVIDER_NAMES = ("kling", "pollinations", "aihorde")` —— Kling 优先；factory None→skip 让无 env 用户自动降级回 follow-up 021 chain（零 breaking change）
- `__all__` 加 `KlingProvider` / `KLING_BASE_URL` / `KLING_ACCESS_KEY_ENV` / `KLING_SECRET_KEY_ENV` / `KLING_DEFAULT_MODEL`

Spec / validation:
- `final_specs/spec.md` FR-9f 加 provider (c) Kling 描述：JWT HS256 stdlib-only 实现 + claims + async POST+poll+download 流程
- `validation/security.md` carve-out #7 hardening (g-bis): KLING_SECRET_KEY 仅 env 读、仅 `hmac.new` 输入用、不 log / 不进 URL / 不进 response；KLING_ACCESS_KEY 在 JWT `iss` claim 是 identifier 非 secret；`code != 0` 显式检查；JWT 每次 generate() 现生（30 分钟有效期，无 stale 风险）

前端零改动 — chain 对调用方透明，HTTP API shape 不变。

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated 改 2026-05-12 23:30:00；Composed-from 加 follow-up 024；header 摘要描述 push back 两方案 + Kling 选型 + 实现 + verification；prior follow-up 023 line 移到 prior 列表
- `projects/ai_video_management/backend/libs/actor_pool.py` — 新增 ~150 行 KlingProvider + JWT helpers + aspect ratio mapper + provider factory；`_PROVIDER_FACTORIES` 加 "kling" slot；`_build_default_chain` 支持 None-returning factory；`_DEFAULT_PROVIDER_NAMES` 加 "kling" 在最前；`__all__` 扩展
- `specs/development/ai_video_management/final_specs/spec.md` — FR-9f provider 列表加 (c) Kling
- `specs/development/ai_video_management/validation/security.md` — carve-out #7 (g-bis) Kling secret 硬化
- `specs/development/ai_video_management/user_input/follow_ups/024-20260512-233000-kling-text-to-image-provider.md` (NEW) — full follow-up draft 含 评估 / Kling API 摘要 / 实现 / 安全 / 不在范围

Verification (inline smoke):
- `from libs.actor_pool import KlingProvider, _make_kling_jwt, _kling_aspect_ratio, _build_default_chain, _DEFAULT_PROVIDER_NAMES` 全部 import 成功
- JWT 生成 byte-equality verify：解码 header `{"alg":"HS256","typ":"JWT"}` ✓；payload `{iss, exp, nbf}` 正确；signature `hmac.new(sk, header.payload, sha256)` byte-byte 匹配 ✓
- aspect ratio: 512×512 → "1:1"，1920×1080 → "16:9"，1080×1920 → "9:16" ✓
- `KlingProvider.from_env()`：无 env → None ✓；有 env (ak+sk) → KlingProvider instance ✓
- `_DEFAULT_PROVIDER_NAMES == ('kling', 'pollinations', 'aihorde')` ✓
- `_build_default_chain()` 有 env → `('kling', 'pollinations', 'aihorde')` ✓；无 env → graceful fallback `('pollinations', 'aihorde')` ✓
- `make boot-smoke`: **7/7 通过** ✓

No conflicts found in:
- 与 follow-up 023 (delete-media + `_deleted/`) 完全正交 —— 一个改 frontend reader + media_archiver，一个改 backend actor_pool outbound HTTP
- 与 follow-up 022 (sidebar collapse-all) 正交
- 与 follow-up 021 (multi-provider chain) 增强：在其 Provider 抽象基础上加新 provider 类
- 与 follow-up 020 / 019 (archive UI for direct media views) 正交
- 与 follow-up 018 (pollinations retry) 兼容：PollinationsProvider 仍封装 follow-up 018 retry 逻辑；Kling 不复用同样 retry (Kling 商业 endpoint 限速远松，简单 raise + chain failover 已足够)
- `validation/acceptance_criteria.md` U3.15 / U3.16 — pytest fixture 仍用 `fetcher=lambda` 路径通过 `_FetcherShimProvider`；Kling 不参与，无 conflict
- 所有 frontend 组件 / 其他 backend libs / casting.md / media archiver / api.py — 零影响

User next step:
1. 在 `app.klingai.com/global/dev` 创建账号 → API keys page → 拿 Access Key + Secret Key
2. PowerShell: `$env:KLING_ACCESS_KEY = "<your_ak>"` + `$env:KLING_SECRET_KEY = "<your_sk>"`
3. `make run-backend` 重启 backend 让 env 生效（`--reload` 只追代码改动，不追 env）
4. 点 "🎭 生成演员" → chain 现在 `kling,pollinations,aihorde` → 第 1 张走 Kling (~1-3s)，第 2 张走 pollinations，第 3 张走 AI Horde，第 4 张 wrap 回 Kling…
5. 若不设 env：chain 自动降级回 `pollinations,aihorde`，**完全没变化**，零风险
6. 单 Kling-only：`$env:AI_VIDEO_MGMT_FACE_PROVIDERS = "kling"` (跳过 pollinations + AI Horde fallback；要求 Kling 100% 可用)

Severity: Medium. Performance / user-blocking 真长效解（kling 商业级速度 10-30× 快过现有 free providers）；按用户 explicit 提议实现；零 breaking change（无 env 自动降级回 follow-up 021 chain）；secret handling hardening 已落地（hmac 计算 + 不 log + 不 leak）。改动范围：1 backend lib 加新类（~150 行）；前端零变动；API endpoint shape 零变动；安全 carve-out 扩展但所有新硬化点已落地。

## Follow-up 023 — 2026-05-12 22:15:39
Source: user_input/follow_ups/023-20260512-221539-delete-media-to-deleted-folder.md
Summary: mp4 / image reader 加 Delete 按钮 — soft-move 当前文件到 `ai_videos/_deleted/{保留 ai_videos 之下的子路径}`。新 backend endpoint `POST /api/delete-media` + 前端 Reader.tsx 双按钮 row（Archive + Delete）+ `_deleted/` 内文件两按钮全部隐藏。

Auto-updated:

**user_input:**
- `revised_prompt.md` — header bump：composed-from 末尾加 follow-up 023；Last regenerated 时间戳更新；follow-up 022 / 021 / 020 demote to "Prior"；新写 follow-up 023 summary（详述端点 mapping、target path 保留子结构、`_deleted/` 内按钮隐藏规则、警示红色 hover、不引入 in-app restore）。

**Generated outputs:**
- `backend/libs/media_archiver.py` —
  - 模块 docstring 加一段说明 follow-up 023 delete 行为。
  - 新增常量 `DELETED_DIR_NAME = "_deleted"`、`AI_VIDEOS_ROOT_NAME = "ai_videos"`。
  - 新增 exceptions `AlreadyDeleted`、`NotInAiVideos`。
  - `MediaArchiver` 新增 method `delete(self, rel: str) -> MoveResult`：复用 `_validate_media_source` 做 ext/sandbox/symlink 校验；relative parts[0] != "ai_videos" → `NotInAiVideos`；parts[1] == "_deleted" → `AlreadyDeleted`；target = `resolver.root / "ai_videos" / "_deleted" / Path(*parts[1:])`；`target.parent.mkdir(parents=True, exist_ok=True)`；target 存在 → `TargetExists`；`src.rename(target)` atomic；不删 src 原 parent。
- `backend/libs/api.py` —
  - 模块顶部 docstring：13 endpoints → 14 endpoints，列表加 `POST /api/delete-media`。
  - import from `media_archiver` 加 `AlreadyDeleted`、`NotInAiVideos`。
  - 新 endpoint `POST /api/delete-media` 复用 `ArchiveMediaBody` schema；mapping：InvalidPath→400 `invalid_path` / NotMedia→400 `extension_not_allowed` / NotInAiVideos→400 `not_in_ai_videos` / AlreadyDeleted→400 `already_deleted` / NotFound→404 `not_found` / TargetExists→409 `target_exists` / MoveFailed→500 `move_failed`。
  - 对应 method_not_allowed handler GET/PUT/PATCH/DELETE → 405 + Allow: POST。
- `frontend/src/api.ts` — 加 `export async function deleteMedia(path: string): Promise<ArchiveMediaResult>` POST `/api/delete-media`，复用 `ArchiveMediaResult` 类型。
- `frontend/src/components/Reader.tsx` —
  - import 加 `deleteMedia` from `../api`。
  - 加 `deleting: boolean` state。
  - 加 `onDeleteClick` useCallback (依赖 `[path, onSaved, navigate]`)：`window.confirm` 拦一次，确认后 `deleteMedia(path)` → 成功 announce + `onSaved()` + `navigate(/file/encoded)` → 失败 announce 错误 + button re-enable。
  - 派生 `isDeletedFile = path.startsWith("ai_videos/_deleted/")`、`mediaActionsBusy = archiving || deleting`、`deleteLabel`（`🗑 Delete` / `Deleting…`）。
  - `isVideo` / `isMediaImage` 分支：原 single archive button 包入新 `<div className="reader-media-actions">` flex row + Delete button；整个 actions 块在 `!isDeletedFile` 下渲染（`_deleted/` 内文件两按钮都隐藏，视频/图片仍正常播放）。
  - 两按钮共享 busy guard `disabled={mediaActionsBusy}` 防止并发 archive + delete。
- `frontend/src/styles.css` — 加 `.reader-media-actions`（flex row + justify-content center + gap 10px）+ `.reader-media-delete-btn`（基线尺寸同 archive；hover → color `--error-text` / bg `--error-bg` / border-color `--error-border` 警示红，全部复用既有 light-theme error 色板不引入新色）。

No conflicts found in: `SiblingMedia.tsx`（未触碰；批量 archive grid 仍服务 markdown / imageRef / shotPair 分支）; `Sidebar.tsx`（`_deleted/` 默认 walk 进 tree，无需 EXCLUDED_DIRS 改动；follow-up 022 的 collapse-all 让噪声可控）; `App.tsx`（onSaved 仍触发 tree refresh）; `exposed_tree.py`（`_deleted/` 不在 `_EXCLUDED_DIRS`，默认可见，与 `_actors/` 一致）; `_validate_media_source`（沿用 archive 路径校验链）; `interview/qa.md`, `findings/dossier.md`, `final_specs/spec.md`, `validation/*`（均未 prescribe 唯一目录布局 / 唯一移动语义 — follow-up 008 + 011 + 019 + 020 + 023 是 UX 渐进迭代）。

Verification (静态 reasoning + manual smoke 路径)：
- 后端：`media_archiver.delete("ai_videos/mozun/characters/c1/c1_1.mp4")` 预期返回 `{from: "ai_videos/mozun/characters/c1/c1_1.mp4", to: "ai_videos/_deleted/mozun/characters/c1/c1_1.mp4"}`；新建链上每级目录；原 c1/ folder 不删。
- 后端边界：non-media ext → `extension_not_allowed`；non-`ai_videos/` 路径 → `not_in_ai_videos`；已在 `_deleted/` 下 → `already_deleted`；target 已存在（罕见：先 delete 再撤销再 delete）→ `target_exists`。
- 前端：mp4 reader 显示 `<video>` + 两按钮 row；点 Delete → confirm 弹窗 "Move {filename} to _deleted/?"；OK → 请求 + navigate；Cancel → 不发请求。点 Archive 与 Delete 期间双向 disabled。点进已在 `_deleted/` 下的视频 → 视频正常播放，两按钮都不渲染。
- 安全：Origin/Host gate + sandbox + symlink reject + atomic rename 沿用既有契约，无新 carve-out。

## Follow-up 022 — 2026-05-12 22:07:24
Source: user_input/follow_ups/022-20260512-220724-sidebar-collapse-all-icon.md
Summary: Sidebar 顶部加 collapse-all 图标按钮 — 点击 `⊟` 折叠左 nav 全部 folder 节点。Toolbar 行紧贴 sidebar 顶部、`renameToast` 之上；状态利用现有 `expanded: Record<string,boolean>`，与 line-50 tree-init effect 的合并顺序天然兼容（collapse 跨 tree refresh 持久，新 folder 仍默认展开）。

Auto-updated:

**user_input:**
- `revised_prompt.md` — header bump：composed-from 末尾加 follow-up 022；Last regenerated 时间戳更新；follow-up 021 从 latest 降为 "Prior follow-up 021"；新写 follow-up 022 summary。

**Generated outputs:**
- `frontend/src/components/Sidebar.tsx` —
  - 加 `onCollapseAll` useCallback（依赖 `[tree]`）：walk tree → 把所有 `type` 非 file/image/video 的节点 path 收集进 `accum: Record<string, boolean>` 都设为 `false` → `setExpanded(accum)` 直接覆盖 prev。
  - 在 `<nav className="sidebar">` 内、`renameToast` 渲染之前，插入 `<div className="sidebar-toolbar">` 内置单按钮 `<button className="sidebar-collapse-all" aria-label="折叠全部" title="折叠全部 · Collapse all folders" onClick={onCollapseAll}>⊟</button>`。
  - 不动 line-50 / line-62 useEffect（tree-init 默认 expand-all 行为对新 folder 仍正确；`prev` 覆盖让 collapse 状态跨 tree refresh 持久）。
  - 不动 keyboard navigation / ActorPoolGenerator / renameToast 等既有 sidebar 功能。
- `frontend/src/styles.css` — 紧贴 `.sidebar-loading` 之后新增 `.sidebar-toolbar`（flex row + justify-content flex-end + border-bottom var(--border) + bg var(--bg-sidebar) + padding 4px 10px 6px）与 `.sidebar-collapse-all`（transparent bg / muted color / 16px / padding 2px 8px / border-radius 3px / hover → text + bg-toolbar + border / focus-visible → 2px solid var(--border-strong) outline）。

No conflicts found in: backend（纯前端 client-side state，零调用后端）; `App.tsx`（sidebar 仍接 `tree / currentPath / onSelect / onTreeReload` 旧 props，零 prop 签名变化）; `ActorPoolGenerator.tsx`（modal 触发逻辑不变）; `interview/qa.md`, `findings/dossier.md`, `final_specs/spec.md`, `validation/*`（均未 prescribe sidebar 必须无 toolbar / 默认全展开为契约 — 本 follow-up 是 UX 增量不是契约破坏）。

Verification (静态 reasoning)：点击按钮 → `setExpanded(allFalseMap)` → flat memo 重算 → 任何 `depth > 0` 的节点 `isOpen = expanded[path] === true` 为 `false` → 子节点不被 walk 进 flat array → 视觉上只剩 top-level；`depth === 0` 由 line 97 强制 `isOpen=true` 不受影响。用户实测路径 `ai_videos/mozun_chongsheng/characters/c1_沧冥/c1_沧冥1.mp4`：点 collapse-all 后 sidebar 应只看到 `ai_videos/`（或其下两个 top-level drama 名），其余隐藏；breadcrumb + reader 仍显示当前文件路径，用户可手动重新展开。键盘 Tab 到 button 后 Enter / Space 都触发 onCollapseAll。Focus-visible outline 走 `--border-strong` (#afb8c1) 已定义。

## Follow-up 021 — 2026-05-12 23:00:00
Source: user_input/follow_ups/021-20260512-230000-multi-provider-face-generation.md
Summary: 应用户提议"is pollination.ai the only site you could download free ai generated pictures? is there any other free alternative?"引入 **multi-provider face generation 架构**。Research 9 个候选（pollinations / AI Horde / Cloudflare Workers AI / Together AI / HuggingFace Inference / Puter.js / DeepAI / ZSky / Generated.Photos）；否决 Generated.Photos (ToS 禁 download)、Puter.js (browser-only 无 server-side path)、其他需要 signup / token / cold start 的。用户答**保留 pollinations + AI Horde fallback**（不引入 Cloudflare 因要 signup），策略 **round-robin per image with failover**。

Backend 重构：
- 新增 `Provider` Protocol：`name: str` + `generate(prompt, seed, width, height) -> bytes`
- 新增 `PollinationsProvider`：封装 follow-up 018 的 `_default_fetcher` 重试逻辑 + URL 构建。行为契约不变（3 retries on 429 + timeout，Retry-After honored capped 60s）
- 新增 `AIHordeProvider`：async POST→poll→download；base URL `https://aihorde.net/api/v2` + anonymous apikey `"0000000000"` 写死；流程 POST `/generate/async` → poll `/generate/check/{id}` 每 5s 直到 `done:true` 或 `faulted:true` (max 180s) → GET `/generate/status/{id}` 拿 `generations[0].img` (r2.dev URL) → SSRF-vet hostname (`_is_safe_download_host`: https only + 拒 loopback/RFC1918/link-local/multicast/reserved IPs via `socket.getaddrinfo`) → GET 该 URL with `follow_redirects=True` + 30s timeout + 5MB cap
- 新增 `ProviderChain` 类：`__init__(providers)` 拒空 list；`generate(...)` 每次前进 index 1 (round-robin)，失败时 fall through 同 chain 余下 provider 直到一个成功或全失败；全失败抛 `RuntimeError` 含 `last_exc` chain + 所有 provider 失败原因汇总
- 新增 `_FetcherShimProvider`：把 legacy callable `(url, timeout, max_bytes) -> bytes` 包成 Provider，让现有测试 `fetcher=lambda` 参数继续 work 无需重写
- 新增 `_build_default_chain()`：读 env var `AI_VIDEO_MGMT_FACE_PROVIDERS` (默认 `"pollinations,aihorde"`)，map 到工厂 dict；garbage 输入降级为单 pollinations chain
- `ActorPool.__init__` 签名扩展 `fetcher | chain | (env default)` 三路：fetcher 路径走 shim，chain 路径直接用，默认路径 `_build_default_chain()`
- `generate_batch` 把 `self._fetcher(url, ...)` 改为 `self._chain.generate(prompt, seed, IMAGE_WIDTH, IMAGE_HEIGHT)`；URL 构建从 ActorPool 移到 PollinationsProvider 内部
- 删除 `ActorPool._build_url` 静态方法（已下沉到 provider）

Spec / validation 改动：
- `final_specs/spec.md` FR-9f 重写：扩展为"通过 ProviderChain 调度，round-robin per image with failover"，列两 provider 完整流程契约
- `validation/security.md` Open carve-out #7 扩展：双 provider 各自的硬化（pollinations no-redirect / AI Horde SSRF-vet + follow-redirect 安全），加 4 类残余风险（双 provider 可用性依赖 / SSRF TOCTOU 子毫秒窗 / 无内容过滤 / localhost 触发外部 IO）

前端零改动 — chain 对调用方透明，`POST /api/actors/generate` body / response shape 不变。follow-up 017 frontend loop + follow-up 018 throttle 全部继续 work。

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated 改 2026-05-12 23:00:00；Composed-from 加 follow-up 021；header 摘要描述 research 否决理由 + 两 provider 流程 + chain 行为 + verification；prior follow-up 020 line 保留
- `projects/ai_video_management/backend/libs/actor_pool.py` — 完全重构 outbound HTTP 层：新增 ~200 行 Provider 抽象 + AIHordeProvider 实现 + ProviderChain 实现 + env-driven 默认工厂；删除 `ActorPool._build_url`；调整 `ActorPool.__init__` 接受 `chain` 参数 + 内部用 `self._chain.generate(...)`；imports 加 `socket` / `ipaddress` / `os` / `urlparse` / `Protocol`；模块 docstring + `__all__` 更新
- `specs/development/ai_video_management/final_specs/spec.md` — FR-9f 改写
- `specs/development/ai_video_management/validation/security.md` — Open carve-out #7 改写
- `specs/development/ai_video_management/user_input/follow_ups/021-20260512-230000-multi-provider-face-generation.md` (NEW) — full follow-up draft 含 research summary + 用户决策 + 架构设计 + 安全 / 边界扩展 + 不在范围

Verification (inline smoke checks):
- imports: 所有新 symbol (Provider / ProviderChain / PollinationsProvider / AIHordeProvider / `_build_default_chain` / PROVIDERS_ENV_VAR / `_is_safe_download_host`) 全部 import 成功
- `_build_default_chain()` 默认 → `('pollinations', 'aihorde')`
- `_is_safe_download_host`: sandbox 环境 DNS 受限故全 False（safe default）；reject `http://` (无 https) / `https://127.0.0.1` / `https://localhost` 均确认；生产 user 机器能 resolve `cdn.aihorde.net` → admit
- ProviderChain round-robin: A + B chain 调 3 次，A 始终 fail → A.calls=2 (起步位 0,_,0) + B.calls=3 (always 接管或起步) → 与设计一致
- ProviderChain failover: A fail + B ok → A.calls=1 + B.calls=1 + 返回 B bytes
- ProviderChain all-fail: 全 fail → RuntimeError 含 "all providers failed: A: ...; B: ..."
- ProviderChain([]) → ValueError
- ActorPool 集成: poll-always-fail + horde-ok chain → generate_batch(count=3) → 3 actor 全成功通过 horde 落盘
- Back-compat fetcher: `ActorPool(..., fetcher=lambda u,t,m: bytes)` → 仍能 generate 2 actor 通过 shim
- env var: `pollinations` → `('pollinations',)`；`aihorde,pollinations` → 逆序；`unknown,garbage` → 降级为 `('pollinations',)`
- `make boot-smoke`: **7/7 通过**（含 follow-up 014 加的 5 endpoint registration 断言）

No conflicts found in:
- `backend/libs/casting.py` / `media_renamer.py` / `media_archiver.py` / `downloads_importer.py` / `api.py` — 零影响；`api.py` 只用公共接口 `ActorPool` / `ActorAttrs` / `InvalidAttribute` / `GenerationDirMissing`，签名不变
- 所有前端组件 — chain 对前端透明，HTTP API shape 不变
- `validation/acceptance_criteria.md` Scenario U3.15 / U3.16 — 仍 valid；测试 fixture 用 `fetcher=lambda` 路径，通过 `_FetcherShimProvider` 走通
- 与 follow-up 020 (mp4 page single archive button) 完全正交

User next step:
1. Backend `--reload` (follow-up 012 默认) 自动检测 `libs/actor_pool.py` 改动 + reload。无需手动重启。
2. 可选设置 env var：PowerShell `$env:AI_VIDEO_MGMT_FACE_PROVIDERS = "pollinations,aihorde"` (默认值)；或 `"aihorde,pollinations"` 让 AI Horde 优先；或 `"aihorde"` 单 provider 跳过 pollinations。env 改动需 `make run-backend` 重启才生效（`--reload` 只追代码改动）。
3. 重试 count=20：第 1 张走 pollinations，第 2 张自动走 AI Horde；失败时另一 provider 接管。pollinations 限速但快，AI Horde 慢但无限速；混合后整体 throughput + 成功率应显著提升。
4. AI Horde 首次匿名调用 wait 可能 60-120s（kudos 0 → 队列末位）；后续 wait 通常 20-60s。如希望更快，独立 follow-up 加 Cloudflare Workers AI provider（需用户提供 free tier token）。

Severity: Medium. 用户报告的限速 blocker 的长效解。改动范围：1 backend lib 重构（新增 ~200 行 Provider 抽象 + AIHorde implementation），前端零变动；API 契约 / spec FR-9f 文字扩展但 endpoint shape 不变；安全 carve-out 扩展但所有新硬化点已落地。

## Follow-up 020 — 2026-05-12 21:57:51
Source: user_input/follow_ups/020-20260512-215751-mp4-page-single-archive-button.md
Summary: 收窄 follow-up 019：用户反馈 mp4 / image single-file reader 页面只要一个 archive 按钮，不需要 SiblingMedia grid + checkbox + toolbar。`isVideo` / `isMediaImage` 分支替换为内联 archive/unarchive 按钮，path-based 自动判定方向，成功后导航到新路径。`isImageRef` / `isShotPair` 分支的 SiblingMedia 保留不变。

Auto-updated:

**user_input:**
- `revised_prompt.md` — header bump：composed-from 末尾加 follow-up 020；Last regenerated 时间戳更新；follow-up 019 从 latest 降为 "Prior follow-up 019" 并注明 video + image 分支收窄、imageRef + shotPair 保留；新写 follow-up 020 summary。

**Generated outputs:**
- `frontend/src/components/Reader.tsx` —
  - import 加 `useNavigate` from react-router-dom、`archiveMedia` + `unarchiveMedia` from api。
  - 加 `archiving: boolean` state。
  - 加 `onArchiveToggle` useCallback：path 分段，`parts[length-2] === 'archive'` 判定 inArchive；调用 unarchive 或 archive；成功 `announceToast` + `onSaved()` + `navigate(/file/encoded)` 到新路径；失败公告。
  - 派生 `isArchivedFile` + `archiveLabel`（`📦 Archive` / `↺ Unarchive` / `Archiving…` / `Unarchiving…`）。
  - `isVideo` 分支：移除 follow-up 019 加的 `<SiblingMedia>`，回到单 `<div className="media-view">`，里面 `<video>` 之下加 `<button className="reader-media-archive-btn">`。
  - `isMediaImage` 分支：同上。
  - `isImageRef` / `isShotPair` 分支：**保留 follow-up 019 加的 SiblingMedia 不变**。
  - 文件底部加 module-level `announceToast` + `archiveErrorKind` helpers（与 SiblingMedia.tsx 内同名 helper 行为一致；不抽 util 文件以保持单文件修改）。
- `frontend/src/styles.css` — 新增 `.reader-media-archive-btn` 样式：inline-block、margin-top 12px、padding 6px 14px、light-theme bg-panel + text-muted、hover 时切到 bg-toolbar + text；disabled 时 cursor: progress + opacity 0.55。挂在 `.media-view video { width: 100%; }` 之后。

No conflicts found in: backend (`backend/libs/media_archiver.py` + `POST /api/archive-media` / `POST /api/unarchive-media` 已支持单 path 原子调用); `SiblingMedia.tsx`（未触碰；仍服务 markdown / imageRef / shotPair 分支）; `interview/qa.md`, `findings/dossier.md`, `final_specs/spec.md`, `validation/*`（均未 prescribe 单文件 archive UI 形态 — follow-up 008 + 011 + 019 的描述均为渐进迭代，本 follow-up 是 UX 收窄不是契约破坏）。

Verification: 用户实测路径 `ai_videos/mozun_chongsheng/characters/c1_沧冥/c1_沧冥1.mp4`。预期：reader 上半 `<video>`，正下方一个 "📦 Archive" 按钮；点击后请求 archive endpoint → 文件移到 `c1_沧冥/archive/c1_沧冥1.mp4` → URL 自动跳新路径 → reader 重新加载同一 mp4 但按钮变成 "↺ Unarchive"（用户可立刻 misclick recovery）。Sidebar 同时 refresh 显示新位置。Aria-live toast 公告 "Archived c1_沧冥1.mp4"。点 ImageRefView 或 ShotPairView 路径行为不变（仍显示 SiblingMedia 批量 grid）。

## Follow-up 019 — 2026-05-12 21:43:45
Source: user_input/follow_ups/019-20260512-214345-archive-ui-for-direct-media-views.md
Summary: archive feature 在 character / scene / shot folder 内**只对 markdown reader 可见**的回归 — follow-up 008 (per-tile archive) + 011 (批量 multi-select archive) 完全实现，但 `Reader.tsx` render-mode dispatch 只在 `isMarkdown` 分支挂 `<SiblingMedia>`。用户最自然的工作流是点 sidebar 里的 `.mp4` 直接看，走 `isVideo` 分支 → 没归档 UI。

Auto-updated:

**user_input:**
- `revised_prompt.md` — header bump：composed-from 末尾加 follow-up 019；Last regenerated 时间戳更新；follow-up 018 从 latest 降为 "Prior follow-up 018"；新写 follow-up 019 summary。

**Generated outputs:**
- `frontend/src/components/Reader.tsx` — `reader-body` JSX 内，`isVideo` / `isMediaImage` / `isImageRef` / `isShotPair` 四个分支各挂一份 `<SiblingMedia currentPath={path} knownPaths={knownPaths} onChange={onSaved} />`（props 与既有 markdown 分支完全一致），用 React fragment `<>...</>` 包住。零后端改动、零 CSS 新增、零新 endpoint。`isCasting` / `isShotlistTable` / `isJsonl` / `isCode` / `isTxt` 不挂（drama-root 级文件，无 ref-video 用例）。

No conflicts found in: backend (`backend/libs/media_archiver.py` + `POST /api/archive-media` / `POST /api/unarchive-media` 已支持 011 的批量循环用例); `SiblingMedia.tsx` (返回 `null` 当 `siblings.length === 0 && archived.length === 0` — 单文件文件夹无视觉回归); `styles.css` (复用 008 + 011 已有 grid / toolbar / checkbox 样式); `interview/qa.md`, `findings/dossier.md`, `final_specs/spec.md`, `validation/*` (均未 prescribe SiblingMedia 仅在 markdown 下渲染的 invariant — follow-up 005 的"在 markdown 渲染下方"是描述当时实现而非约束，本 follow-up 是 render-scope 扩展不是契约破坏).

Verification: 用户实测路径 `ai_videos/mozun_chongsheng/characters/c1_沧冥/` 含 1 个 `.md` + 8 个 `.mp4`。预期：点 sidebar 任一 mp4 → Reader 上半显示 `<video>`，下半显示 SiblingMedia grid（剩余 7 个 mp4 + 任何同 folder png/jpg），始终可见左上角 checkbox + section toolbar "📁 Folder media · 同 folder 媒体" + "Select all" / "Clear" / "📦 Archive Selected (N)"。Scene `s1_长阶顶/` (4 mp4)、shot folder 同 grid 行为。`isImageRef` (`_seedream.md`) + `isShotPair` 同样受惠 — 比如 character ref_images folder 内多张 _seedream.md 互为 sibling 时可批量归档实验稿。

## Follow-up 018 — 2026-05-12 22:30:00
Source: user_input/follow_ups/018-20260512-223000-pollinations-rate-limit-retry.md
Summary: 修用户实测中暴露的 **pollinations.ai 429 rate limit cascade**。用户 count=20 第 1 张成功后所有后续 429，所有 error 报相同 `actor_0003`。**两个独立 bug 合流**：(A) **限速无重试** — follow-up 014 `_default_fetcher` 单次 GET，pollinations.ai 免费 endpoint 限速激进，一连发 ≥2 请求即 429，无 backoff 直接冒泡。(B) **incomplete folder 占 ID** — follow-up 014 `_next_actor_id_num` 用 `_ACTOR_DIR_RE` regex 数 max+1，旧批失败时若 mkdir 成功但 jpg 没写盘（429 / timeout 在 stream 期间），cleanup 路径有时 swallow OSError 失败，残留空 folder 被下批算进 max → 死循环每次 `actor_0003`。

**三处修复**：

1. **Backend retry-with-backoff** (`actor_pool.py:_default_fetcher` 重写)：
   - 最多 3 次重试，backoff `[3s, 6s, 12s]` 累计 21s + httpx timeout
   - 单图 worst case wall-clock ~81s（仍远低于浏览器 fetch timeout，且前端 follow-up 017 已搬循环出 backend）
   - 429: honor `Retry-After` header（delta-seconds form per RFC 7231 §7.1.3）capped 60s；缺则用 backoff 默认
   - 读 / 连接 / 写 timeout: 同 backoff 重试
   - 其他 4xx/5xx（404/500/...）不重试直接 raise（避免浪费 wall-clock）
   - 新 helper `_parse_retry_after(header_value, default)` —— 解析 header_value or fallback to default, capped at 60s, 处理 garbage 输入
2. **Incomplete folder reap** (`actor_pool.py:_next_actor_id_num` 重写)：
   - 命中 `_ACTOR_DIR_RE` 但缺 `<id>.jpg` 的 folder：**不计 max**、立即 cleanup（删 folder 内任何 partial 文件 → rmdir）
   - cleanup 失败 silently swallow（与 `_cleanup_empty_folder` 一致，磁盘 dirty 不阻塞批次）
   - 副作用：用户**手动**创建的空占位 folder 会被删；不在 v1 contract 内，可接受
3. **Frontend inter-iteration throttle** (`ActorPoolGenerator.tsx`)：
   - 新增 `INTER_REQUEST_THROTTLE_MS = 2000` 常量
   - 每次 `await generateActors()` 完成后、下一轮开始前 sleep 2s（最后一轮不 sleep；cancelled 状态下也不 sleep）
   - `Progress.phase` 新 enum 字段 `"idle" | "generating" | "throttling"` —— UI 在 throttle 期间显示 `⏸ 等待限速冷却…` + 按钮文案 `等待 2s 防限速… (i / N)`
   - modal 内加 `.rate-limit-hint` 文字行告知用户机制："pollinations.ai 免费 endpoint 有限速 — 每张间隔 2 秒；遇到 429 后端自动重试 3 次（最长等 60s）"

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated 改 2026-05-12 22:30:00；Composed-from 加 follow-up 018；header 摘要描述两根因合流 + 三处修复 + verification；prior follow-up 017 line 移到 prior 列表。
- `projects/ai_video_management/backend/libs/actor_pool.py`：
  - 新增 module-level 常量 `_RETRY_BACKOFFS_SECONDS=(3.0, 6.0, 12.0)` + `_RETRY_AFTER_CAP_SECONDS=60.0` + helper `_parse_retry_after`
  - `_default_fetcher` 重写：retry loop 4 attempts (1 initial + 3 retries) over 429 / timeouts；honor Retry-After；non-retriable HTTP 错误 raise_for_status 冒泡；max_bytes cap 检查保留
  - `_next_actor_id_num` 重写：跳过 + cleanup incomplete folders；保留 OSError swallow 模式
- `projects/ai_video_management/frontend/src/components/ActorPoolGenerator.tsx`：
  - `Progress` interface 加 `phase: "idle" | "generating" | "throttling"` 字段；每个 `setProgress` 调用同步更新 phase
  - `onSubmit` for-loop 末尾加 inter-iteration sleep 块（带 cancellation check）
  - `ProgressPanel` 子组件根据 phase 渲染不同 emoji + 文字（throttle → ⏸ / generating → 🔄）
  - footer "生成中…" 按钮 label 根据 phase 拆两种文案
  - modal-body 新加 `<p className="rate-limit-hint">` 行告知用户机制
- `projects/ai_video_management/frontend/src/styles.css` — 新增 `.rate-limit-hint` 样式（small info bar，复用 `--text-muted` / `--bg-toolbar` / `--border` CSS vars）

Behavior changes:
- **Before**: count=20 → 第 1 张成功 → 第 2 张 timeout / 429 → cleanup → 第 3 张 mkdir 成功 → 429 → cleanup 失败遗留空 folder → 第 4-20 张都 mkdir 新 folder（next_id_num 把残留 folder 算进 max 不前进）→ 全部 429。最终用户得到 1 张图 + 19 个失败 error 都报 `actor_0003`。
- **After**: count=20 → 第 1 张成功 → sleep 2s → 第 2 张请求（若 429 → backend 自动等 Retry-After / 3s → retry → 大概率成功；最坏 4 attempts 后才彻底失败）→ 若成功 sidebar 立即多 1 个 folder + UI 显示 `🔄 生成中… 2 / 20` → 完成后 `⏸ 等待限速冷却…` 显示 2s → 第 3 张……持续。worst case 单图 81s + 2s throttle = 83s；count=20 worst case = ~27 min（远超用户期望但不会卡死）；nominal case 单图 < 30s + 2s throttle ≈ 8 min for 20 张。
- 残留 incomplete folder（包括用户先前批次失败留下的）在下次 generate_batch 调用时被 reap → ID 单调推进，不再卡 `actor_0003`。

Verification (smoke checks):
- Python imports: `from libs.actor_pool import ActorPool, _parse_retry_after, _default_fetcher` 成功。
- `_parse_retry_after` 单元: `None / "5" / "999" / "garbage"` → `3.0 / 5.0 / 60.0 / 3.0`（默认 / 解析 / cap / fallback）✓
- `_default_fetcher` 重试 unit-test（patch `httpx.Client` with FakeClient）:
  - Test 1: 429 + Retry-After=1 → 第 2 attempt 200 → 返回 bytes；elapsed ≥ 1s；calls=2 ✓
  - Test 2: 持续 429 + Retry-After=0 → 4 次尝试后 raise HTTPStatusError ✓
- `_next_actor_id_num` cleanup unit-test（tmpdir 模拟先前批次残留）:
  - pre-state: `actor_0001` (jpg+md ✓) + `actor_0002` (空 incomplete) + `actor_0003` (md only, 缺 jpg)
  - `generate_batch(count=1)` → 落 `actor_0002` (reclaim 该 slot) + cleanup `actor_0003` (incomplete)
  - 第二批 `generate_batch(count=1)` → 落 `actor_0003`（单调推进）✓
- `make boot-smoke`: **7/7 通过**，含 follow-up 014 加的 5 个 endpoint registration 断言。
- Frontend `npx tsc --noEmit`: 无新错误（仅两个 pre-existing `vite.config.ts` 错误）。

No conflicts found in:
- `final_specs/spec.md` FR-9f — `POST /api/actors/generate` 契约不变（仍 `count: 1..20` + invalid_attribute + actors_dir_unwritable 错误码面）；retry 在单次 HTTP 调用内部完成，对调用方透明。
- `validation/acceptance_criteria.md` U3.15 — fake fetcher 仅返回 stub bytes，不触发 retry 路径；测试断言仍 valid。如需覆盖 retry path，独立 follow-up 加 `_default_fetcher` 单元测试（本 follow-up 已在 inline smoke 验证）。
- `validation/security.md` carve-out #7 — 出站 HTTP 边界**不弱化**：retry 仍 single base URL hardcoded、URL-encoded prompts、follow_redirects=False、30s/请求 timeout、5MB cap；仅在 429 / timeout 时多 ≤3 次相同硬化的请求 + Retry-After 受信但 capped 60s（避免恶意 / buggy header 触发长 sleep DoS）。
- `agent_refs/project/ai_video.md` — 与本 follow-up 正交。
- 其他 backend libs (`casting.py` / `media_renamer.py` / `media_archiver.py` / `downloads_importer.py` / `api.py` 等) — 零影响。
- 其他前端组件 (`Sidebar.tsx` / `CastingView.tsx` / `Reader.tsx` / `ImageRefView.tsx` 等) — 零影响。

User next step:
1. Backend `--reload` (follow-up 012 默认开) 自动检测 `actor_pool.py` 改动 + reload；Vite HMR 自动重载 `ActorPoolGenerator.tsx` + `styles.css`。浏览器刷新即可。
2. **重要**：用户先前批次留下的 `_actors/actor_0002/` 等 incomplete folder 会在下次点 "🎭 生成演员" 时**自动被 reap**（看到 sidebar 内残留 folder 突然消失属正常）。
3. 重试 count=20 验证：每张间隔 2s + 429 自动重试；预期成功率显著高于上次（pollinations.ai 实际限速强度未知，nominal case 应该 ≥80% 通过；若仍大量失败，独立 follow-up 加 per-image inter-iteration 间隔到 5s+）。
4. 若仍频繁 429：考虑改用其他 AI face source（独立 research follow-up），或人工降低 batch size 到 ≤5。

Severity: Medium. 用户报告的实际可用性 blocker；后端 retry 是首次出站 HTTP 路径上的稳定性 hardening；folder reap 修 follow-up 014 的隐性 bug。改动范围：1 backend lib 重写 2 函数 + 1 frontend 组件加 phase state + 1 CSS 行。后端 / API 契约 / spec FR / 安全 carve-out 零变动。

## Follow-up 017 — 2026-05-12 22:00:00
Source: user_input/follow_ups/017-20260512-220000-actor-generation-progress-visibility.md
Summary: 修 follow-up 014 引入的 batch generate UX 问题 — 用户报告点 "🎭 生成演员" 选 count=20，磁盘只出现 1 张图片，剩 19 张状态不明（仍在跑？失败？已结束？）。**根因**：`POST /api/actors/generate` 同步串行循环 count 次 pollinations.ai 请求（每次 5–30s），count=20 worst case = 10 分钟，浏览器 fetch 默认 timeout ~5 min 中途断开 → 后端 silently 继续 loop、前端 catch ApiError 显示 "失败" toast、用户无任何 in-flight 状态指示。后端 errors[] 数组也因连接断开永远到不了前端。**Fix**：搬移循环到前端，**不动后端**。`ActorPoolGenerator` 重写：把 count=N 拆 N 次 count=1 串行调用，每次秒级返回；实时显示 progress bar + 累积 errors 列表 + 已生成 ID 列表；每次成功 / 失败立即调 `onGenerated()` 触发 sidebar refresh；"停止" 按钮设 cancellation flag (React `useRef`，避免 stale closure)，loop 跳出但当前 inflight 请求继续完成；modal 关闭时若 busy 触发 cancel 而不立即 unmount，等 inflight 结束再关。

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated 改 2026-05-12 22:00:00；Composed-from 加 follow-up 017；header 摘要描述同步循环 + 浏览器 timeout + 前端循环 fix；prior follow-up 016 line 移到 prior 列表。
- `projects/ai_video_management/frontend/src/components/ActorPoolGenerator.tsx` — 完全重写 `onSubmit`：从 1 次 `generateActors({count: N, ...})` 改为 N 次 `generateActors({count: 1, ...})` 串行循环；新增 `Progress` state interface (`done` / `failed` / `total` / `current` / `errors` / `generatedIds`)；`useRef<boolean>` 持有 cancellation flag（不用 state 因为 stale closure 会让 loop 看不见更新）；新加 `ProgressPanel` 子组件渲染进度条 + 摘要 (`✓ N · ✗ E · pct%`) + collapsible details（已生成 ID 列表 + 失败原因列表 with `#i: message`）；modal footer 在 busy 状态把 "取消" 按钮改 "停止"，busy 状态下 "关闭" 按钮 = "中断后关闭"；按钮文案 `生成中…` 改 `生成中… (i / total)` 实时刷新。
- `projects/ai_video_management/frontend/src/styles.css` — 新增 `.progress-panel` 容器 + `.progress-summary` + `.progress-ok` / `.progress-err` 颜色 + `.progress-bar` / `.progress-bar-fill` (CSS transition width 0.3s 让进度变化平滑) + `.progress-details` (collapsible summary / code block / ul) + `.progress-details-err` 错误列表色板。复用既有 `--accent` / `--border` / `--bg(-toolbar)` / `--error-text` / `--text(-muted)` CSS vars，无新增色板。

Behavior changes:
- **Before**: 点 "生成" count=20 → 浏览器发 1 个 POST → 等待 10 分钟 → 浏览器 timeout → 前端 toast `生成失败: 504` 或 `生成失败: Failed to fetch`；后端继续静默处理 19 张；用户不知所措。
- **After**: 点 "生成" count=20 → 前端发 20 个独立 POST 顺序 →
  - 进度条 0 → 100% 实时增长；
  - 数字 `0 / 20 → 1 / 20 → ... → 20 / 20`；
  - 每张完成后 sidebar 立即多 1 个 `actor_NNNN/` folder（onGenerated triggers tree reload）；
  - 任何一张失败：accumulator 加 error `#i: <reason>`，进度条仍前进 (failed 计入 done+failed)，loop 不中断；
  - 中途 "停止" → 当前 inflight 完成 → loop 跳出 → toast `已中断 — 已生成 X / 失败 Y / 跳过 Z`；
  - 关闭后再打开 modal：progress / toast / cancellation flag 全部重置（`useEffect [open]` 清理）。
- 单张请求 wall-clock ~5–30s，远小于浏览器 fetch timeout，故连接稳定不再 mid-batch 断开。
- 后端零改动 — pytest scenarios U3.15 仍 valid（仍用 count=3 单次调用），actor_pool.py 行为契约不变。

Verification (smoke checks):
- Frontend `npx tsc --noEmit`: 无新错误（仅两个 pre-existing `vite.config.ts` 错误与本 follow-up 无关）。
- 渲染流验证（手动 trace）：modal open → state 全部 default → 用户调参 → 点 "生成" → busy=true, cancelledRef=false, progress 初始 0/N → for-loop i=1..N → 每轮 setProgress current=i → await generateActors(count=1) → 解构 generated[0].id + errors[] → push 到 accumulator → setProgress 更新 → onGenerated 触发 tree refresh → 下一轮；loop 结束 → setProgress current=0 → setToast 总结 → setBusy=false。
- "停止" 按钮路径：busy 时点击 → cancelledRef.current=true → 当前 await 完成后 for-loop 头部检测 cancelledRef → break → 进入 toast 总结。Modal 仍打开，progress 显示部分结果，用户可看 errors 然后关闭。
- 关闭 modal 路径：点击 backdrop / 关闭按钮 → onCloseRequest → if busy: cancelledRef.current=true (modal 不 unmount，等 inflight 完成)；if !busy: onClose() 直接 unmount。useEffect[open] 在下次 open=true 时重置 state（toast/progress 清空, cancelledRef=false）。
- Race conditions: `setProgress` 在 await 前后各调一次，确保 UI 在 in-flight 期间也显示 `(i / N)`；errors / generatedIds 用浅拷贝 `[...errors]` 保证 React 检测变化触发 re-render。

No conflicts found in:
- `backend/libs/actor_pool.py` — `generate_batch(attrs, count)` 实现完全不动；`count=1` 走同一路径，`MIN_BATCH_COUNT=1` 已存在所以 count=1 一直 valid。
- `backend/libs/api.py` `POST /api/actors/generate` 契约不动；前端循环对后端透明。
- `final_specs/spec.md` FR-9f / FR-88 — spec 文字说 "count: 1..20"，前端拆 count=20 为 20 次 count=1 仍满足契约（每次都是合法 count）。如要在 FR-88 加 "frontend 串行循环显示进度" 行为约束，可独立 follow-up；本 fix 不弱化任何 FR。
- `validation/acceptance_criteria.md` Scenario U3.15 — 测试 `POST /api/actors/generate count=3` 一次成功 + invalid attr / count 边界。前端循环不改 backend 测试。
- `validation/security.md` carve-out #7 — 出站 HTTP 限制不变（每次 count=1 仍 30s timeout + 5MB cap + base URL hardcoded）；前端连发 20 次的总流量仍由 backend 单次限制控制，且每次串行（无并发放大）。
- `Sidebar.tsx` / `CastingView.tsx` / `Reader.tsx` 等其他前端组件 — 零影响。
- `casting.py` / `media_renamer.py` / 其他 backend libs — 零影响。

User next step:
1. Vite HMR 自动重载 `ActorPoolGenerator.tsx` + `styles.css` → 浏览器刷新 modal 立即可见新 UI。
2. 旧批未完成的 19 张：可能磁盘上没出现（pollinations.ai 限速 / 后端进程已不再运行 / mid-batch 失败），可直接再次点 "🎭 生成演员" 跑新 batch；ID 单调自增不会冲突（已生成的 actor_0001 保留，新批从 actor_0002 起）。
3. 跑 count=20 验证：观察 modal 进度条 + 数字一张张跳；每张完成 sidebar 同步出现新 actor folder。

Severity: Medium-Low UX bug (后端无数据丢失风险 / 无 security 影响). 改动范围：1 个前端组件重写 + CSS 进度条样式。Backend / API 契约 / spec FR 零变动。

## Follow-up 016 — 2026-05-12 21:30:00
Source: user_input/follow_ups/016-20260512-213000-jpg-preview-uses-api-media.md
Summary: 修用户报告的 `.jpg` preview bug — 点击 `ai_videos/_actors/actor_NNNN/actor_NNNN.jpg`，Reader 显示一大段 base64 文本而非图片。**根因**（两件事的交叉）：① `backend/libs/file_reader.py:72-74` 对 `.png`/`.jpg` 走 `base64.b64encode` 返回 JSON `{content: "<base64>", encoding: "base64"}` —— 浏览器把它当 JSON 收，不是图片字节；② `frontend/src/components/Reader.tsx:43` 的 `isMediaOnly = isMediaVideo || (isMediaImage && ext !== ".png" && ext !== ".jpg")` 显式把 png/jpg 排除在 media-only 之外，加上 render 分支 `isMediaImage && ext !== ".png" && ext !== ".jpg" ? <img src={mediaUrl(path)}>` 也排除，导致 png/jpg fall through 所有 isVideo/isCasting/isImageRef/isShotPair/.../isMarkdown/isTxt 条件，最终落到 `<pre className="text-view">{file.content}</pre>` 兜底，渲染 base64 文本。其他 image 扩展（webp/gif/bmp）和 video 扩展走 `/api/media` raw bytes 正常 —— 这个差异性 bug 潜在了 5+ follow-up（005 引入 /api/media 后留下的不一致），follow-up 014 引入大量 `.jpg` 资产后首次暴露。**Fix**：让 `.png`/`.jpg` 也走 `/api/media`：① `Reader.tsx:43` `isMediaOnly = isMediaVideo || isMediaImage`；② `Reader.tsx` render 分支去掉 `ext !== ".png" && ext !== ".jpg"` 双重否定，统一为 `isMediaImage`；③ `ImageRefView.tsx` 两处 `imageUrl()` 换 `mediaUrl()` + import 同步换名（修同根因的二次 bug —— 仓库目前无 `_seedream.png` 加载过，本 follow-up 顺手治 root cause）。`/api/media` 端点 sandbox 限制（`exposed.is_inside` + `resolver.resolve`）与 `/api/file` 等价，不弱化安全。

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated 改 2026-05-12 21:30:00；Composed-from 加 follow-up 016；header 摘要描述 base64 fall-through + 三处 fix；prior follow-up 015 line 移到 prior 列表。
- `projects/ai_video_management/frontend/src/components/Reader.tsx` — line 43 `isMediaOnly` 去掉 png/jpg 排除；render 分支 `isMediaImage && ext !== ".png" && ext !== ".jpg"` → `isMediaImage`。两处共 2 行改动。
- `projects/ai_video_management/frontend/src/components/ImageRefView.tsx` — import `imageUrl` → `mediaUrl`；line 55 (image-only layout) `imageUrl(...)` → `mediaUrl(...)`；line 86-87 (companion 立绘) `imageUrl(...)` → `mediaUrl(...)`。三处共 3 行改动 + 1 行 import。

Behavior changes:
- 点击 `.jpg` / `.png` 在 Reader 中：之前显示 base64 字符串墙（看上去像随机字符），现在显示 inline 图片（80vh max-height + center 对齐，与 `.webp`/`.gif`/`.mp4` 等同一 `.media-view` 容器）。
- ImageRefView companion 立绘右窗格：之前 `<img src="/api/file?path=...">` 加载 JSON 响应而失败渲染（HTTP 200 但 content-type=json），现在 `<img src="/api/media?path=...">` 加载 raw bytes 正常显示。注：仓库目前无 `_seedream.png` 资产被加载过，所以此分支的破损此前从未暴露。
- 之前 Reader load 对 png/jpg 也跑 `fetchFile()` 拿 base64 JSON（白白消耗 1MB cap 内的带宽 + memory）；现在跳过 `fetchFile()` 走 `/api/media` 流式响应，与其他 media 一致。

Verification (smoke checks):
- Frontend `npx tsc --noEmit`: 无新错误（仅两个 pre-existing `vite.config.ts` 错误与本 follow-up 无关）。
- 路径检查：点击 `ai_videos/_actors/actor_0001/actor_0001.jpg` → Reader 状态 `isMediaImage=true, isMediaOnly=true, ext=".jpg"` → load() skip fetchFile → setFile() 放 placeholder → render 分支命中 `isMediaImage` → `<img src={mediaUrl(path)}>` → 浏览器 GET `/api/media?path=ai_videos/_actors/actor_0001/actor_0001.jpg` → backend FileResponse 返回 image/jpeg bytes → 图片渲染。✓
- Existing `.png` paths in `characters/ref_images/` (e.g. 未来的 `_seedream.png`) 同理：之前 broken（不显示），现在正常渲染。✓
- `.webp/.gif/.bmp/.mp4` 等扩展：之前已通过 mediaUrl 正常工作，本 follow-up 零影响。✓

No conflicts found in:
- `backend/libs/file_reader.py` — base64 编码逻辑保留（其他调用方 e.g. potential 测试 / curl 直接 GET /api/file 可能仍依赖；本 follow-up 只改前端 render 路由，不改 `/api/file` 契约）。
- `backend/libs/api.py` `/api/media` endpoint — 不动；本身已有正确的 sandbox + MIME map + FileResponse + range support。
- `frontend/src/api.ts` `imageUrl` helper — 保留（公共 API，可能被 type-check / 测试 / 外部代码引用）；ImageRefView 已不再调用，可后续 follow-up 清理。
- `frontend/src/components/Sidebar.tsx` / `App.tsx` / `Editor.tsx` / `ShotPairView.tsx` / `ShotlistTableView.tsx` / `SiblingMedia.tsx` / `CastingView.tsx` 等 — 零影响。
- `final_specs/spec.md` FR-61 — spec 文字仍写 `<img src="/api/file?path={enc}&mtime={mtime}">`，但实际实现现在用 `/api/media`。这是 specs 的历史陈述 drift，**不阻碍 fix**；如需对齐，独立 follow-up 改 FR-61 + FR-19 image leaf 描述。
- `validation/*` — 无 acceptance scenario 显式断言 `.jpg` 渲染走 `/api/file` 还是 `/api/media`；行为契约「图片应当 inline 显示」继续满足。

User next step:
1. **若 backend + Vite dev server 都跑着**（follow-up 012 默认 `--reload` + Vite HMR）：浏览器刷新 `http://127.0.0.1:8766/` 即可。点 `_actors/actor_0001/actor_0001.jpg`（先用 "🎭 生成演员" 按钮生成至少 1 张）→ Reader 显示图片预览。
2. **若用 production build**（`make run-prod`）：需 `cd frontend && npm run build` 重建 + 拷贝到 `backend/static/`，然后重启 backend。

Severity: Low (UI render-only bug，no data corruption, no security impact). Surgical 5 行修改（Reader.tsx 2 行 + ImageRefView.tsx 3 行 + 1 import 换名）。`/api/file` 后端契约保留。

## Follow-up 015 — 2026-05-12 21:05:00
Source: user_input/follow_ups/015-20260512-210500-actors-bootstrap-folder.md
Summary: 修 follow-up 014 留下的 **chicken-and-egg UX bug** — 用户报告打开 webapp 后看不到 "🎭 生成演员" 按钮。**根因**：follow-up 014 的 `Sidebar.tsx` 把按钮 conditional 在 `dramaPathParts[1] === "_actors"` 行上，但 `ai_videos/_actors/` 目录只在 `ActorPool.generate_batch()` 第一行 `mkdir(parents=True, exist_ok=True)` 时 lazy 创建 —— 新用户从未触发过 endpoint，所以 TreeWalker `iterdir()` 看不到 `_actors/`，sidebar 不渲染该行，按钮永远不出现。**修复**：在 `api.py:create_app()` 实例化 `ActorPool` 后立即 eager `actor_pool.actors_dir().mkdir(parents=True, exist_ok=True)`。`exist_ok=True` 让已有 `_actors/` 安装零影响；`OSError` swallowed（与现有 `serve_static` 静默 mount-fail 模式一致 —— mkdir 失败不应阻止整个 webapp 起动）。

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated 改 2026-05-12 21:05:00；Composed-from list 加 follow-up 015；header 摘要描述 chicken-and-egg 根因 + fix 一行；prior follow-up 014 line 移到 prior 列表。
- `projects/ai_video_management/backend/libs/api.py` — `create_app()` 内 `actor_pool = ActorPool(...)` 后插入 3 行：`try: actor_pool.actors_dir().mkdir(parents=True, exist_ok=True) except OSError: pass`，带 3 行 inline comment 标注 follow-up 015 + 解释 chicken-and-egg。无其他 api.py 改动。
- `ai_videos/_actors/` — 当前仓库新建空目录（boot-smoke 运行 `create_app()` 时自动创建；前端 sidebar 重启后即可看到该行 + "🎭 生成演员" 按钮）。

Verification (smoke checks):
- `make boot-smoke` (pytest test_boot_smoke.py): **7/7 通过**，含 follow-up 014 加的 5 个 endpoint registration 断言。
- `ls ai_videos/`: 输出含 `_actors`（新建）+ `mozun_chongsheng`（既有），与预期一致。
- TreeWalker 行为：空 `_actors/` directory 通过 `_walk_project` 走，生成 `{type:"directory", children:[], project_meta: null}` 节点 —— sub_type_lookup 对空 folder 自然返回 None (无 episodes/ 无 script.md/shotlist.md)。前端 `Sidebar.tsx` `isAiVideoChild && dramaPathParts[1] === "_actors"` 触发 `isActorsRoot=true` → 渲染 🎭 emoji icon + "🎭 生成演员" 按钮（开 ActorPoolGenerator modal）。

No conflicts found in:
- 所有 frontend 代码 (`Sidebar.tsx` / `Reader.tsx` / `ActorPoolGenerator.tsx` / `CastingView.tsx` / `api.ts` / `styles.css` 等) — 行为契约不变；唯一改动是后端启动时 eager mkdir，前端 fetch tree 时新增一个 directory node。
- `actor_pool.py` lazy mkdir 仍在 `generate_batch` 第一行 — 双重保险（启动时已 mkdir，但若 follow-up 014 行为被独立调用也 safe）。
- `casting.py` / `media_renamer.py` / `downloads_importer.py` / 其他 backend libs — 零影响。
- `final_specs/spec.md` FR-87 (`_actors` 非 drama 约定) — 行为不变；FR-87 只规定 `_actors` 在 sidebar 中的展示规则，不规定 何时创建。新加的 eager mkdir 是 implementation detail，与 FR 契约 orthogonal。
- `validation/*` — 测试场景 U3.15 / U3.16 用 tmpdir fixture 显式创建 actor folder，与生产 eager mkdir 行为正交，不需改动。

User next step:
1. **若 backend 还在跑（follow-up 012 默认 `--reload`）**：uvicorn 自动 detect `libs/api.py` 改动 + reload，下次浏览器刷新 `http://127.0.0.1:8766/` 即可看到 sidebar AI Videos 下出现 `_actors/` 行（🎭 emoji）+ "🎭 生成演员" 按钮。
2. **若 backend 没跑或用了 `--no-reload`**：`make run-backend` 重启即可。

Severity: Low. UI bootstrap bug in follow-up 014；3-line fix；零业务逻辑改动；不影响已生成的 actor / cast 数据；不影响已有 webapp 行为。

## Follow-up 014 — 2026-05-12 20:15:00
Source: user_input/follow_ups/014-20260512-201500-actor-face-pool-casting-ref-video.md
Summary: 新增 **actor face pool + casting workflow** 大功能。① 在 `ai_videos/_actors/` 维护 AI 生成的演员人脸池，每张 face 一个 `actor_NNNN/{actor_NNNN.jpg, actor_NNNN.md}` folder；sidecar md 记录六字段属性表（ethnicity / gender / age_range / look / style / notes）+ 生成 prompt + seed。② backend 调用 **pollinations.ai 免费 API**（`https://image.pollinations.ai/prompt/{prompt}?model=flux&seed=...`，无 API key，无 signup，MIT 协议）完全自动批量生成 + 落盘 —— 这是 backend **首次** 出站 HTTP，硬化：base URL 写死、prompt URL-encoded as path、30s/请求超时、5MB 响应 cap、批量上限 20、`follow_redirects=False` 防 SSRF。③ `ai_videos/{drama}/casting.md` 维护 role → actor_id 映射，新 `CastingView` 渲染表格 + 缩略图 + filter chips + 一键复制 ref-video prompt（即 rule #12.5 的 2.9s Seedance turntable schema + 演员图路径 inline）。④ ref-video 生成本身不进 webapp —— 用户拿 prompt + 演员图 在 Seedance 外部跑，下载后走已有 follow-up 009 import 流程落到 `characters/c{N}_*/c{N}_*.mp4`。`_actors/` 通过下划线前缀标记非-drama（sub_type 检测 None，sidebar 不渲染 drama-only rename 按钮，改渲染 "🎭 生成演员" 按钮打开 ActorPoolGenerator 模态）。

Research (决策依据):
- thispersondoesnotexist.com — 仅随机脸无属性控制 → 否决
- Generated.Photos API — ToS 禁 caching / downloading / standalone files → 否决（与本功能直接冲突）
- HuggingFace Inference (SDXL/FLUX) — 要 token + 1000/day 上限 + cold start → 否决
- pollinations.ai — 0 auth + MIT 协议 + 属性 in-prompt 自然 label + 100% free → 选中

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated 改 2026-05-12 20:15:00；Composed-from list 加 follow-up 014；header 摘要描述三段功能（pool / casting / ref-video）+ pollinations.ai 选型 + sandbox 出站 HTTP 边界 + `_actors/` 前缀约定；prior follow-up 013 line 移到 prior 列表。
- `specs/development/ai_video_management/user_input/follow_ups/014-*.md` — 追加 `## 决策 (interactive 收集)` 段：四问答案（pool 位置 / face 生成姿势 / casting 持久化 / ref-video 姿势）+ 六字段属性 schema + 文件 layout + 5 个新 endpoint 契约 + 3 个前端组件 + 安全 / 边界扩展 + 不在范围列表。
- `specs/development/ai_video_management/final_specs/spec.md` — FR-1 backend libs 列表加 `actor_pool.py` + `casting.py` (follow-up 014)；FR-9 注释扩展提及 follow-up 014 的 3 个 state-changing endpoint + 出站 HTTP；新增段 `### Actor pool + casting (follow-up 014)` 含 **FR-9f/g/h** (POST /api/actors/generate, POST/DELETE /api/casting/assign 完整契约)、**FR-10b/c** (GET /api/actors, GET /api/casting)、**FR-86** (六字段闭合 enum schema)、**FR-87** (`_actors` 非 drama 约定 + 下划线前缀 system folder)、**FR-88** (ActorPoolGenerator 模态)、**FR-89** (CastingView 两 mode + ref-video prompt 复制按钮)、**FR-90** (sidebar `_actors/` 🎭 图标)。
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — 新增 Scenario U3.15 (actor/generate 批量 + pollinations.ai 出站 + ID 自增 + invalid_attribute + count 边界 + per-image error 不 fail batch) + Scenario U3.16 (casting upsert / delete / GET /api/casting / GET /api/actors + 完整错误码面)；FR→Scenario 矩阵加 FR-9f→U3.15, FR-9g/h→U3.16, FR-10b/c→U3.16, FR-86→U3.15。
- `specs/development/ai_video_management/validation/security.md` — coverage matrix 加 FR-9f (`partial` 因首次出站 HTTP)、FR-9g/h (`partial` 因 Origin/Host gate 沿用现有 pattern，未扩展 GUARDED_ROUTES)、FR-86 (`covered`，闭合 schema 限制 prompt injection 面)；Open carve-outs #7 新增详述 `/api/actors/generate` 的 7 条出站硬化 + 3 类残余风险（外部依赖 / 无内容过滤 / localhost 触发外部 IO）+ casting 写也走相同 Origin gap。
- `projects/ai_video_management/backend/libs/actor_pool.py` (NEW) — `ActorPool` 类 + `ActorAttrs/ActorInfo/GenerateResult` dataclasses + 闭合 enum 常量 (ETHNICITY/GENDER/AGE_RANGE/LOOK/STYLE_OPTIONS) + `POLLINATIONS_BASE`/`MAX_BATCH_COUNT=20`/`MAX_RESPONSE_BYTES=5MB`/`DEFAULT_TIMEOUT_SECONDS=30`；`generate_batch(attrs, count)` 顺序循环：validate → mkdir `ai_videos/_actors/actor_NNNN/` → httpx GET pollinations.ai (stream, follow_redirects=False, max_bytes cap, timeout) → 写 jpg + 写 sidecar md（属性表 + prompt + seed）；per-image error → errors[] 不中断 batch + cleanup 空 folder；ID 通过扫描 max actor_NNNN+1 单调自增防覆盖；`_build_prompt` deterministic 英文 Seedream-style 拼接；`list_actors` 扫 _actors/ + 解析 sidecar md attrs；`actor_exists(id)` 给 casting 校验用；`fetcher` 参数允许测试注入 fake。
- `projects/ai_video_management/backend/libs/casting.py` (NEW) — `Casting` 类 + `CastEntry/CastingResult` dataclasses + `InvalidActorId/InvalidRole` 异常；`read(drama)` / `assign(drama, role, actor, notes)` / `unassign(drama, role)` 三入口；drama path validation 复用 `MediaRenamer.validate_drama`（同 invalid_drama_path / not_found 边界）；actor_id 校验通过 `ActorPool.actor_exists` 跨模块；assign 用 upsert 语义（同名 role 覆盖）；整文件 atomic temp-then-replace 重写，避免 markdown table line-level surgery 边界 case；表头固定为 `| role | actor_id | notes |`，empty notes 渲染为 `—`。
- `projects/ai_video_management/backend/libs/api.py` — module docstring "8 endpoints" → "13 endpoints"；imports 加 `ActorPool/ActorAttrs/InvalidAttribute/GenerationDirMissing` + `Casting/InvalidActorId/InvalidRole`；新 Pydantic models `GenerateActorsBody` / `CastingAssignBody` / `CastingUnassignBody`；instantiate `actor_pool = ActorPool(exposed, resolver)` + `casting = Casting(exposed, resolver, media_renamer, actor_pool)`；路由：`POST /api/actors/generate` (200 / 400 invalid_attribute / 500 actors_dir_unwritable / 405) + `GET /api/actors` (200 / 405) + `GET /api/casting` (200 / 400 invalid_drama_path / 404 not_found / 405) + `POST /api/casting/assign` (200 / 400 invalid_drama_path / 400 invalid_role / 400 invalid_actor_id / 404 not_found / 405) + `DELETE /api/casting/assign` (同 POST 错误码 + 404 role 不在 casting.md)。
- `projects/ai_video_management/backend/tests/test_boot_smoke.py` — `test_all_post_endpoints_registered` expected set 加 5 项：`("POST", "/api/actors/generate")` / `("GET", "/api/actors")` / `("POST", "/api/casting/assign")` / `("DELETE", "/api/casting/assign")` / `("GET", "/api/casting")`。`make boot-smoke` 7/7 通过。
- `projects/ai_video_management/frontend/src/api.ts` — 新增 types `ActorAttrs` / `ActorInfo` / `GenerateActorsRequest` / `GenerateActorsResult` / `CastEntry` / `CastingResult` + helpers `generateActors` / `listActors` / `fetchCasting` / `castingAssign` / `castingUnassign` + 闭合 enum 常量 export `ATTR_OPTIONS` 给前端下拉 + filter chips 使用。
- `projects/ai_video_management/frontend/src/components/ActorPoolGenerator.tsx` (NEW) — 模态对话框组件：六字段 select + count number input (1–20) + notes textarea + 提交按钮；in-flight disable + 进度文本；toast 显示 `已生成 N / 失败 E`；成功后 `onGenerated()` 触发 tree refresh。
- `projects/ai_video_management/frontend/src/components/CastingView.tsx` (NEW) — Reader 在 path 命中 `^ai_videos/[^/]+/casting\.md$` 时 dispatch 的渲染组件。两 mode：**read** = 渲染当前 casting 表（role / actor 缩略图 / 属性 / notes / row actions），row actions 含 `▶ 复制 ref-video prompt`（拼 rule #12.5 schema + actor.image_path）+ `🗑 取消`；**assign** = 角色名 input + filter chips（按 5 个属性筛 actor）+ actor 缩略图网格 → 点击 tile 调 `POST /api/casting/assign`。Toast announce 操作结果；onChange 回调让 Reader 刷新 sibling tree。
- `projects/ai_video_management/frontend/src/components/Reader.tsx` — import `CastingView`；新增 `isCasting` 检测（`/^ai_videos\/[^/]+\/casting\.md$/`）；render dispatch 在 `isImageRef` 之前优先匹配 `isCasting` → `<CastingView castingPath={path} onChange={onSaved} />`；Editor 按钮在 `isCasting` 时也隐藏（与 isShotPair / isImageRef 一致，casting 走自己的 mutation 路径）。
- `projects/ai_video_management/frontend/src/components/Sidebar.tsx` — import `ActorPoolGenerator`；新增 `generatorOpen` state；in render loop 新增 `isAiVideoChild` / `isSystemFolder` (name 起 `_`) / `isDrama` (重定义 = isAiVideoChild && !isSystemFolder) / `isActorsRoot` (`_actors`) 四个布尔；drama-row "📥 导入 + 重命名" 按钮现在排除 system folder（`_actors` 等不显示）；`_actors/` row 显示 🎭 emoji icon + "🎭 生成演员" 按钮（开 modal）；底部挂 `<ActorPoolGenerator>` 组件，关闭后若有生成则触发 `onTreeReload`。
- `projects/ai_video_management/frontend/src/styles.css` — 新增 modal 样式（`.modal-backdrop` / `.modal-panel` / `.modal-header` / `.modal-body` / `.modal-footer` / `.modal-toast(-ok/-err)` / `.form-grid` / `.form-field`）+ casting 样式（`.casting-view` / `.casting-header(-actions)` / `.casting-add-btn` / `.casting-toast(-ok/-err/-dismiss)` / `.casting-table` + 表头/行/缩略图/role/actor-cell/actor-id/missing/attrs/row-actions / `.casting-assign-pane(-form)` / `.casting-filter-chips` / `.casting-actor-grid` + tile/id/attrs）。全部 light-theme compliant，复用既有 CSS var `--accent` / `--border` / `--tint-a(-border)` / `--error-bg/text/border` / `--text(-muted)` / `--bg(-toolbar)`，无新增色板。

Verification (smoke checks):
- Python imports compile clean: `from libs.actor_pool import ActorPool, ActorAttrs` + `from libs.casting import Casting` + `from libs.api import create_app` 无异常。
- ActorPool smoke test（fake fetcher 返回 stub JPEG，tmpdir 模拟仓库）：3-batch 生成 ID 升序 actor_0001..0003，磁盘 jpg + md 都落盘；二次 batch 接 actor_0004..0005 单调自增；invalid `ethnicity="klingon"` → `InvalidAttribute`；count=21 → `InvalidAttribute`；`list_actors()` 解析回六字段属性表 + 跳过缺图/缺 md 的 folder。
- Casting smoke test（同 tmpdir + ActorPool 先生成 2 个 actor）：assign 创建 casting.md + 1 row；同 role 第二次 assign 覆盖；不同 role 第二次 assign 共 2 row；read 回正确顺序；unassign 减 1；invalid actor_0009 → `InvalidActorId`；path "ai_videos/" → `InvalidDramaPath`；role 含 `|` → `InvalidRole`。
- `make boot-smoke` (pytest test_boot_smoke.py): **7/7 通过**，含新加的 5 个 endpoint registration 断言。
- Frontend `npx tsc --noEmit`: 无新错误（仅 vite.config.ts 两个 pre-existing 错误，与本 follow-up 无关；与 follow-up 008-013 verification log 一致）。

Deferred (not in this follow-up):
- backend pytest for `actor_pool.py` + `casting.py` + 5 个新 endpoint 路由（与 follow-ups 005-013 一致推迟到批量补测；test_boot_smoke 已含 endpoint registration 断言作 baseline）。fixture 需要 monkey-patch `ActorPool._fetcher` 注入 fake JPEG bytes，以及 tmp_path drama scaffold。
- e2e Playwright 验证 ActorPoolGenerator 模态 + CastingView read/assign 两 mode + sidebar "🎭 生成演员" 按钮（同上推迟）。
- pool 内 actor 删除 endpoint (v1 用文件系统手工 rm；后续可加 `DELETE /api/actors/{id}`)。
- regenerate-same-attrs 功能（v1 不复用同 prompt + seed，每次 batch 都是新 seed）。
- 跨 drama casting clone / template（每 drama 独立 casting.md）。
- Origin/Host gate 扩展到新 POST/DELETE 端点（与现有 rename / archive / import 一致沿用现有 pattern；已知 security gap，留给独立 follow-up）。
- Actor attribute auto-classification (v1 attrs 来自用户填的表单 → 100% 准确，无 ML 推断需要)。
- ActorGalleryView 专用浏览模式（v1 简化：sidebar 展开 _actors/ 看 actor folders，每个 actor_NNNN.md 用现有 markdown view + SiblingMedia 渲染图）。

Severity: Medium-Low. Additive feature, no breaking changes to existing endpoints. 新 sandbox 边界（首次出站 HTTP）已通过 7 层硬化 + 残余风险记录在 security.md carve-out #7；用户决策"pollinations.ai 无 auth"避免引入 secret-handling；用户决策"ref-video 生成本身不进 webapp"保持 webapp 不直接调 Kling/Seedance API 的既有 invariant 不变。

No conflicts found in:
- `agent_refs/project/ai_video.md` rule #12.5 (character turntable 2.9s) — 本 follow-up 把 actor face + 这条规则的 prompt schema **组合** 后 expose 给用户，规则本身不动。
- `agent_refs/project/ai_video.md` rule #12.10 (scene reference 3.9s) — 与本 follow-up 正交。
- `projects/spec_driven/` — 完全不受影响。
- 其他 backend libs (`media_renamer.py` / `media_archiver.py` / `downloads_importer.py` / `file_reader.py` / `file_writer.py` / `api_security.py` / `exposed_tree.py` / `tree_walker.py` / `sub_type_lookup.py`) — 不动；`sub_type_lookup` 对 `_actors/` 自然返回 `None` (无 episodes/ 无 script.md/shotlist.md)；`exposed_tree.is_inside` 已 admit `ai_videos/**` 故 `_actors/` 自然 in sandbox。
- 其他前端组件 (`App.tsx` / `Editor.tsx` / `ShotPairView.tsx` / `ShotlistTableView.tsx` / `ImageRefView.tsx` / `SiblingMedia.tsx` / `Breadcrumb.tsx` / `BrokenLink.tsx` / `Home.tsx` / `ParseFallback.tsx`) — 保持不动。

## Follow-up 013 — 2026-05-12
Source: user_input/follow_ups/013-20260511-125029-batch-trim-character-mp4-to-2.9s.md
Summary: **一次性 data-op，webapp 代码零改动**。批量把 `ai_videos/mozun_chongsheng/characters/c*/c*.mp4` 19 个 character turntable mp4 in-place re-encode trim 到 ≤ 2.9s，对齐 rule #12.5 v4 的 Seedance reference ≤2.9s 上传约束 — 用户手工渲染的实际时长 3.04s–15.07s 不等，现已统一。ffmpeg 通过 `pip install --user imageio-ffmpeg` 拉的 v7.1 bundled binary（不污染系统 PATH）；每文件 `-t 2.9 -c:v libx264 -preset fast -crf 18 -c:a aac -movflags +faststart` 写 `<src>.trim.mp4` 临时文件 → atomic `os.replace` 覆盖原文件。结果：11 个文件 = 精确 2.9s，8 个文件 = 2.92s（mp4 packet-boundary 不可消的 ~20ms 过冲；远低于 3s 实际 Seedance 上限）。19/19 成功，无遗留 `.trim.mp4` 临时文件，无 stderr 错误。Hook 标 ai_video_management 项目，artifact 实际改动登记于 `specs/ai_video/mozun_chongsheng/changelog.md` cross-ref 条目。

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated 改 2026-05-12；Composed-from list 加 follow-up 013；header 摘要描述 19 文件 in-place re-encode 2.9s + 11+8 分布 + ffmpeg 来源；prior follow-up 012 line 移到 prior 列表。
- `ai_videos/mozun_chongsheng/characters/c*/c*.mp4` (19 文件) — in-place re-encoded H.264 / AAC 2.9s（详见下表）；mtime 全部跳到 2026-05-12 19:51；文件 size 大幅下降（原 3-15s 的源 vs 现统一 2.9s 后 size 比例缩放）。
- `.audit/trim_chars_2.9s.py` (NEW) — 复用脚本，imageio-ffmpeg locate ffmpeg binary + ffmpeg metadata 解析时长 + atomic temp-rename + JSON summary 输出。下次想再 trim character mp4（或其他 drama 的 character）直接改 `ROOT` 路径运行即可。
- `.audit/trim_chars_2.9s_result.json` (NEW) — 19 文件 before/after duration + encode 时长 JSON summary。
- `specs/ai_video/mozun_chongsheng/changelog.md` — 追加 cross-ref 条目记录 19 mp4 的 byte-level patch + 时长 before/after 表。

Before / after 时长（all 19）:

| 文件 | before | after |
|---|---|---|
| c10_司空玄/c10_司空玄1.mp4 | 2.9s | 2.9s |
| c10_司空玄/c10_司空玄2.mp4 | 3.04s | 2.92s |
| c1_沧冥/c1_沧冥1.mp4 | 12.04s | 2.92s |
| c1_沧冥/c1_沧冥2.mp4 | 15.07s | 2.9s |
| c1_沧冥/c1_沧冥3.mp4 | 3.04s | 2.92s |
| c1_沧冥/c1_沧冥4.mp4 | 4.06s | 2.9s |
| c1_沧冥/c1_沧冥5.mp4 | 4.04s | 2.92s |
| c3_苏璃月/c3_苏璃月1.mp4 | 15.07s | 2.9s |
| c3_苏璃月/c3_苏璃月2.mp4 | 15.07s | 2.9s |
| c3_苏璃月/c3_苏璃月3.mp4 | 12.04s | 2.92s |
| c3_苏璃月/c3_苏璃月4.mp4 | 15.07s | 2.9s |
| c4_柳红袖/c4_柳红袖.mp4 | 15.07s | 2.9s |
| c5_苓夭夭/c5_苓夭夭.mp4 | 12.04s | 2.92s |
| c6_白月清/c6_白月清.mp4 | 12.04s | 2.92s |
| c7_赵焚天/c7_赵焚天1.mp4 | 4.06s | 2.9s |
| c7_赵焚天/c7_赵焚天2.mp4 | 4.06s | 2.9s |
| c7_赵焚天/c7_赵焚天3.mp4 | 3.04s | 2.92s |
| c8_方鼎元/c8_方鼎元.mp4 | 4.06s | 2.9s |
| c9_韩夺心/c9_韩夺心.mp4 | 4.06s | 2.9s |

No conflicts found in:
- `projects/ai_video_management/` (webapp 代码 — 不 parse 时长字段；trimmed mp4 仍是合法 H.264/AAC，前端 `<video>` tag 照常播放)
- `agent_refs/project/ai_video.md` rule #12.5（character turntable 锁 2.9s — 本 op 是把 artifact 主动对齐到现有规则，无规则改动）
- rule #12.10 v2 (scene reference 3.9s) — 不在范围（scene mp4 不动）
- `ai_videos/mozun_chongsheng/scenes/` 任何 mp4（明确排除；rule 不同）
- `episodes/ep*/prompts/shot*/shot*.md` shot prompt — `{ref_c{N}_*}` placeholder 引用按文件名不按时长，path 不变；仅 mtime + 时长变了，shot prompt 文件本身不需要 patch
- `characters/c*/c*_seedream.md` Seedream 立绘 prompt — 不动
- `interview/qa.md` / `findings/` / `final_specs/spec.md` / `validation/*` — webapp scope / 数据-op 都不冲突

Operational notes:
- 之前用户报告的 `导入失败: Method Not Allowed`（follow-up 012）必须先 restart backend（`make run-backend` 现 default `--reload`，新 session 起就生效）— 否则点 `📥 导入 + 重命名` 按钮仍走旧进程。本 follow-up 与 012 是同一会话内独立 op，互不影响。
- `imageio-ffmpeg` 安装位置 `%LOCALAPPDATA%\Packages\PythonSoftwareFoundation.Python.3.13_*\LocalCache\local-packages\Python313\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe`；调用方式 `python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"` 给出绝对路径。后续如果要支持「webapp 内一键 trim」，backend 加 `imageio-ffmpeg` 依赖 + 新 endpoint，但本 follow-up 不引入这层（用户原 prompt 是 one-shot ask，没要功能化）。

## Follow-up 012 — 2026-05-11 12:28:33
Source: user_input/follow_ups/012-20260511-122833-backend-autoreload-stale-routes.md
Summary: 修复用户报告的 `导入失败: Method Not Allowed` bug — 根因诊断为 stale-backend：`backend/main.py` 用 `uvicorn.run(app, ...)` app-instance 启动，**不开 `--reload`**；follow-up 009 加的 `POST /api/import-from-downloads` 在代码层 register 正确（TestClient 命中 → 200），但用户的 Python 进程是 follow-up 009 之前启动的旧实例，浏览器 POST 撞 fastapi 默认 405 fallback（体 `{"detail":"Method Not Allowed"}`，被前端 `readJson` 当作 string detail 塞进 toast，渲染为带空格 Title Case 错误串）。修复：让 `make run-backend` 默认开 uvicorn `--reload`，新 endpoint 即时生效，dev workflow 不再要求手动重启。Immediate workaround：Ctrl+C → `make run-backend` 重启即可点按钮成功。

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated 改 2026-05-11 12:28:33；Composed-from list 加 follow-up 012；header 摘要描述根因 + 修复 + workaround；prior follow-up 011 line 移到 prior 列表。
- `projects/ai_video_management/backend/main.py` — 加 `--no-reload` argparse flag（default 不传 = reload 开）；reload 分支调 `uvicorn.run("libs.asgi:app", host=..., port=..., reload=True, reload_dirs=["libs"])` —— uvicorn reload 模式硬约束必须传 import-string 而非 app instance；no-reload 分支保持原 `create_app(...)` + `uvicorn.run(app, ...)` 行为不变，给 `make run-prod` 之后想跑长任务用。
- `projects/ai_video_management/backend/libs/asgi.py` (NEW) — `libs.asgi:app` 入口 module；闭包 `create_app(RepoRoot.find(), BoundOrigin(HOST=127.0.0.1, PORT=8766), serve_static=True)`；dev 模式下 `backend/static/` 为空（只有 .gitkeep），mount 不报错，SPA 由 Vite 5174 提供。
- `projects/ai_video_management/backend/tests/test_boot_smoke.py` — 新加 `test_all_post_endpoints_registered`：枚举 `app.routes` 的 `(method, path)` pair，断言 `{("POST","/api/rename-media"), ("POST","/api/archive-media"), ("POST","/api/unarchive-media"), ("POST","/api/import-from-downloads")}` 全部在内；下次有人 rename / typo / 漏 register 这四个 endpoint 之一，boot-smoke 立刻红，避免相同 stale-routes UX 退化。已 verify `make boot-smoke` 7/7 通过。

No conflicts found in:
- `Makefile` — `run-backend` target 不动（仍是 `python main.py`，新 default `--reload` 自动启用）
- `frontend/src/api.ts` `readJson` — string vs object detail 解析路径不变；stale-backend 不再发生后，405 体只会来自我们自己结构化 catch-all (`{detail:{kind:"method_not_allowed"}}`)，toast 串变 lowercase snake_case
- `OriginHostMiddleware.GUARDED_ROUTES` — 与本 bug 无关；POST endpoint 加 Origin/Host gate 留给后续 follow-up
- `final_specs/spec.md` / `validation/*` / `interview/qa.md` / `findings/` — 行为契约不变，只是部署 / 进程管理姿势改了
- 其它 backend libs / frontend 组件

## Follow-up 011 — 2026-05-11 20:25:46
Source: user_input/follow_ups/011-20260511-202546-batch-archive-media-multi-select.md
Summary: 在 SiblingMedia grid 加 multi-select + 批量 Archive / Unarchive — 每个 media tile 左上角 always-visible checkbox；per-section toolbar (`Select all` / `Clear` / `Archive Selected (N)` 或 `Unarchive Selected (N)`)；批量串行调用已存在的 `POST /api/archive-media` / `POST /api/unarchive-media`（无新 backend endpoint）；continue-on-error 聚合成功/失败 announce 到 `#aria-live-toast`；per-tile 单文件按钮保留兼容，批量 in-flight 期间整段 disabled。Selection state 在 active / archived 两 section 独立。范围 = SiblingMedia 已经覆盖的所有 folder（character / scene / shot / episode / 任何含 media 的 `.md` 同 folder）— 无需 per-folder 分别加。

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated bumped to 2026-05-11 20:25:46；Composed-from list 加 follow-up 011；header 摘要描述 multi-select + 批量按钮 + 无新 backend endpoint + continue-on-error；prior follow-up 010 line 移到 prior 列表。
- `specs/development/ai_video_management/final_specs/spec.md` — FR-9 注释扩展提及 follow-up 011 的批量层是 PURELY FRONTEND，循环已存在的 FR-9c / FR-9d endpoint，无新 endpoint。
- `projects/ai_video_management/frontend/src/components/SiblingMedia.tsx` — `MediaTile` 加 `selected` / `onToggleSelect` / `selectionBusy` props + 左上角 corner checkbox；`SiblingMedia` 新增两组独立 selection state (`selectedActive`, `selectedArchived`)、整段 `busy` 锁、批量 `handleBatchArchive` / `handleBatchUnarchive` 串行循环 + continue-on-error 聚合 announce；per-section `Toolbar` 子组件含 `Select all` / `Clear` / `Archive Selected (N)` (active) 或 `Unarchive Selected (N)` (archived)；per-tile 单文件按钮保留 + 共享 busy disable。
- `projects/ai_video_management/frontend/src/styles.css` — 新增 `.sibling-media-toolbar` (flex row, padding, light-theme bg) + `.sibling-media-toolbar button` 颜色 / disabled 灰阶 + `.sibling-media-item input.tile-checkbox` 左上角 absolute + 半透明白底 + scale 1.3。

No conflicts found in:
- backend `media_archiver.py` / `api.py`（批量纯前端循环已存在 endpoint，无 backend 改动）
- `interview/qa.md` / `findings/` / `validation/*`（webapp scope 未变；批量只是 UI 层增强已有的 FR-9c / FR-9d 功能）
- 其它 frontend 组件 (`Reader.tsx`, `api.ts` 等保持不动 — `onChange` 回调链已支撑 tree refresh)

## Follow-up 010 — 2026-05-11 12:04:54
Source: user_input/follow_ups/010-20260511-120454-scene-ref-video-3.9s-all-angles.md
Summary: **Cross-project rule change — ai_video_management webapp 本身不受影响**。把 ai_video pipeline 的 scene reference video prompt 时长上限 2.9s → **3.9s**；schema 从原"全景定场 + 中景横移 + 长焦推近"三段重写为"**正面建场 + 水平 360° 环绕 + 垂直三视角 + 中景横移 + 长焦特写**"**五段 all-angle 序列**（起手必须 front view）；prompt body 显式加 `音频: 无（视频纯视觉 reference）` 字段并把 byte-identical 字段集合 7→8。目标：给 Seedance 等下游 video 模型最大密度场景 reference，让它据此生成真正 shot 视频。Character turntable rule #12.5 保持 2.9s 不动。Hook 把本 prompt 归属到 ai_video_management 项目；用户在三选题中再次确认 follow-up 持久化位置 — 故登记于此。

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated 改 2026-05-11 12:04:54；Composed-from 加 follow-up 010；header 摘要描述 3.9s + 五段 all-angle + visuals-only + 跨项目改动范围；prior follow-up 009 line 移到 prior 列表。
- `.claude/agent_refs/project/ai_video.md` — rule #12.10 全段重写（"为什么 2.9s 硬上限" → "为什么 3.9s 硬上限"；schema header / 用法 / body header / timed beats / 节奏 / 时长 / 负向 全部由 2.9s 改 3.9s；schema body 从三段改五段；新增 `音频: 无` 行；byte-identical 字段集 7→8；origin 行追加 follow-up 010 来源）。
- `ai_videos/mozun_chongsheng/scenes/s1_长阶顶/s1_长阶顶.md` 至 `s9_识海/s9_识海.md`（9 文件） — 「场景 reference video prompt — Seedance / Sora / Veo / Runway Gen-3 / Kling」段全段重写：header `2.9s` → `3.9s`；用法说明 `≤ 2.9s 硬上限` → `≤ 3.9s 硬上限`；body header 描述更新为 `正面建场 + 水平 360° 环绕 + 垂直三视角 + 中景横移 + 长焦特写`；动作 timed beats 五段（0-0.8s 正面建场 / 0.8-1.7s 水平 360° 环绕 / 1.7-2.5s 垂直三视角 / 2.5-3.3s 中景横移 / 3.3-3.9s 长焦特写定格）；节奏行 `极快（2.9s 内...）` → `极快（3.9s 内...全角度覆盖）`；时长行 `2.9s` → `3.9s`；新增 `音频: 无（视频纯视觉 reference，不要 BGM / 音效 / 旁白 / 环境音）` 行；负向 `不要 超过 2.9s` → `不要 超过 3.9s`，并加 `不要 任何音频 / BGM / 音效 / 旁白 / 环境音`。
- `specs/ai_video/mozun_chongsheng/changelog.md` — 追加 cross-ref 条目指向本 follow-up，记录 9 个 scene .md 被 patch。

No conflicts found in:
- `projects/ai_video_management/` (webapp 代码 — 不解析 .md 时长字段，schema 改动只是字节差)
- `specs/development/ai_video_management/interview/qa.md` / `findings/` / `final_specs/spec.md` / `validation/*` (webapp scope 未变)
- `.claude/agent_refs/project/ai_video.md` rule #12.5 (character turntable，按用户确认保持 2.9s)
- 其它 `ai_videos/` 项目（目前仅 mozun_chongsheng 一个）

## Follow-up 009 — 2026-05-11 19:56:38
Source: user_input/follow_ups/009-20260511-195638-import-from-downloads-classifier.md
Summary: 把 drama-row "🏷 重命名" 按钮升级为 "📥 导入 + 重命名" 一键流程 — 后端扫描用户 OS 的 Downloads folder（过去 7 天 by mtime 的 image/video 文件，只 immediate children），按文件名 substring-match drama 下 `characters/c*/` + `scenes/s*/` + `episodes/ep*/prompts/shot*/` folder 名（含下划线-split tokens + shot 额外的 epNN_shotNN / epNN tokens），longest-match 胜（tie shot > scene > character）；无匹配 → `ai_videos/{drama}/not_matched/`；移完后调 `MediaRenamer.rename_drama()` 并 exclude `not_matched/`，保留原始文件名供用户人肉 triage。新增 `POST /api/import-from-downloads` endpoint。**首次允许后端读取 EXPOSED_TREE 外路径** — 源端硬化：只读 Downloads immediate children + 扩展名白名单 + mtime 窗 + 拒 symlink + basename 正则 + 长度上限。

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated bumped to 2026-05-11 19:56:38；Composed-from list 加 follow-up 009；header 摘要描述 import+rename 一键流程 + sandbox 外读取的硬化要点；prior follow-up 008 line 移到 prior 列表。
- `specs/development/ai_video_management/final_specs/spec.md` — FR-1 backend libs 列表加 `downloads_importer.py` (follow-up 009)；FR-9 注释扩展提及 follow-up 009 的 import endpoint + sandbox 外读取；新增 FR-9e 描述 `POST /api/import-from-downloads` 完整契约（drama-scope body / Downloads 源端硬化 / 分类器算法 / target_exists 处理 / chain 调 MediaRenamer.rename_drama exclude not_matched / 返回 schema / 错误码表）。
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — FR→Scenario 矩阵加 FR-9e → U3.14 行；新增 Scenario U3.14 覆盖 7-fixture 文件分类正确性（character/scene/shot/unmatched）+ window 静默跳过 + 非 media 跳过 + symlink 跳过 + 二次空运行 + 错误码面 (400/404/405/500) + Origin/Host gate。
- `specs/development/ai_video_management/validation/security.md` — coverage matrix 加 FR-9b / FR-9c / FR-9d / FR-9e 行（FR-9e 标记 `partial` 因为新引入 sandbox 边界）；Open carve-outs 加 #6 详述 `/api/import-from-downloads` 是首个外读端点，列出 6 条硬化 + 2 类残余风险（destination collision 由 target_exists 兜底；任意名匹配靠 not_matched 兜底），明确若需更严格则后续 follow-up 加 per-file 用户确认。
- `projects/ai_video_management/backend/libs/downloads_importer.py` (NEW) — `DownloadsImporter` 类 + `ImportResult` dataclass + `_Candidate` 内部 dataclass + `DownloadsDirMissing` 异常；`import_drama(rel)` 入口 validate drama 路径（复用 `MediaRenamer.validate_drama`）→ 验证 Downloads 目录存在 → `_collect_candidates(drama)` 拉取 characters/scenes/shots 三类 candidate folder 及其 lowercase tokens → `_iter_downloads(cutoff)` 扫 Downloads immediate children 过滤 ext/mtime/symlink → 每文件 basename 形状校验 + `_classify` 选目标 → `dst.mkdir(parents=True, exist_ok=True)` + `shutil.move` → 目标已存在 / mkdir 失败 / move 失败均加入 errors[] 不中断 batch → 最后调 `MediaRenamer.rename_drama(rel, excluded_folder_names=frozenset({"not_matched"}))` 把 rename_result 塞入 ImportResult；`_classify` 用 tuple key 排序选最佳 (score, kind_priority, lex-tiebreak)；`_tokens(folder_name)` 抽 primary + 下划线-split tokens (length ≥ 2)，去重保序；`_is_safe_basename` regex + 长度检查；`_display_src` 把 Downloads 路径渲染为 `~/<rel>` 避免泄露 home；环境变量 `AI_VIDEO_MGMT_DOWNLOADS_DIR` 可覆盖 Downloads 默认路径以便测试；`NOT_MATCHED_DIR_NAME = "not_matched"` constant 公开导出。
- `projects/ai_video_management/backend/libs/media_renamer.py` — `rename_drama()` 签名加 optional kwarg `excluded_folder_names: frozenset[str] | None = None`（None / 空集时行为完全不变 — 现有 /api/rename-media 调用方零影响）；非空时 merge 进 `self._exposed.excluded_dirs()` 形成更大的 excluded set 传入 `_iter_folders`；新增 public method `validate_drama(rel)` 作 `_validate_drama` 的 thin wrapper，给 DownloadsImporter 用避免跨模块调私有。
- `projects/ai_video_management/backend/libs/api.py` — module docstring "7 endpoints" → "8 endpoints"；imports 加 `DownloadsImporter` + `DownloadsDirMissing`；`ImportFromDownloadsBody` Pydantic model；`downloads_importer = DownloadsImporter(exposed, resolver, media_renamer)` 实例化；`POST /api/import-from-downloads` 路由 (200 / 400 invalid_drama_path / 404 not_found / 500 downloads_dir_missing) + 405 method-not-allowed guard。
- `projects/ai_video_management/frontend/src/api.ts` — 新增 `ImportFromDownloadsResult` type (含 nested `rename: RenameMediaResult`) + `importFromDownloads(path)` POST helper。`renameMedia` helper 保留（不再被 Sidebar 调，但保留以兼容、便测试）。
- `projects/ai_video_management/frontend/src/components/Sidebar.tsx` — import 把 `renameMedia` 替换为 `importFromDownloads`；`onRenameClick` 改调 `importFromDownloads` + toast text 改 `已导入 N / 未分类 M / 已重命名 K / 失败 E`；button label "🏷 重命名" → "📥 导入 + 重命名"，aria-label / title 同步更新描述新行为（"从 Downloads 按文件名分类导入近 7 天的图片/视频，并按 parent folder 重命名"）。

Verification (smoke checks):
- Python imports compile clean: `from libs.downloads_importer import DownloadsImporter, NOT_MATCHED_DIR_NAME, DownloadsDirMissing` + `from libs.api import create_app` 无异常。
- 分类器 smoke test（ASCII fixture，7 sample filenames）：`kling_c1_aaa_test.mp4` → c1_aaa (character) ✓；`jimeng-yewuchen-pic.png` → c2_yewuchen (character) ✓；`ep01_shot01_kling.mp4` → shot01 (shot) ✓（通过 ep01_shot01 长 token 命中）；`random_file.mp4` → not_matched ✓；`shot03_v2.mp4` → shot03 (shot) ✓；`shandao_seedance.mp4` → s7_shandao (scene) ✓；`just_c1.mp4` → c1_aaa (character) ✓（短 token 命中也算）。
- Frontend `npx tsc --noEmit` 无新错误（仅 vite.config.ts 两个 pre-existing 错误，与本 follow-up 无关）。

Deferred (not in this follow-up):
- backend pytest under `backend/tests/` for `downloads_importer.py` + `api.py /api/import-from-downloads` 路由（与 follow-ups 005-008 一致推迟到批量补测）。fixture 需要 `AI_VIDEO_MGMT_DOWNLOADS_DIR` env override + tmp_path drama scaffold。
- e2e Playwright 验证按钮 + toast 行为（同上推迟）。
- dry-run 预览模式 (`?dry_run=true`) 允许用户在 move 前看到将分到何处。
- 单文件 import / 多选 import（v1 batch only）。
- 跨 drama 比对（v1 只匹配点击的 drama；如果文件名包含其他 drama 的 character/scene 名，会被分到 not_matched 而非其他 drama）。
- 防 collision 自动重命名（v1 target_exists 直接报 error；后续可加 `<basename>_1.mp4` 自动 suffix）。

Severity: Medium-Low. Additive endpoint, no breaking changes. Security 边界扩展（首次读 sandbox 外）已通过 6 层硬化 + 残余风险记录在 security.md carve-out #6；用户决策"`excluded_folder_names={"not_matched"}`"保证未分类文件的原始 Downloads 文件名留存。其他 endpoint 零影响。

## Follow-up 008 — 2026-05-10 20:18:26
Source: user_input/follow_ups/008-20260510-201826-archive-unarchive-media.md
Summary: 在 SiblingMedia 每个 media tile 上加一个 inline "📦 Archive" / "↺ Unarchive" 按钮，点击把单个 image/video 文件移动到（或移出）同 folder 下的 `archive/` 子目录。新增两个后端 endpoint `POST /api/archive-media` + `POST /api/unarchive-media`；archive/ 在 tree sidebar 作为常规 folder 显示（不加进 `_EXCLUDED_DIRS`）；unarchive 后若 archive/ 已空自动 rmdir；rename-media batch 不跳 archive/（archive/ 内文件按 parent name "archive" 也参与 rename — 用户决策）。

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated bumped to 2026-05-10 20:18:26；Composed-from list 加 follow-up 008；header 摘要描述新功能；prior follow-up 007 line 移到 prior 列表。
- `specs/development/ai_video_management/final_specs/spec.md` — FR-1 backend libs 列表加 `media_archiver.py` (follow-up 008)；FR-9 注释扩展提及 follow-up 008 的 archive endpoints；新增 FR-9c (`POST /api/archive-media`) 与 FR-9d (`POST /api/unarchive-media`) 描述 body / response / error surface (`400 invalid_path/extension_not_allowed/already_archived/not_in_archive`、`404 not_found`、`409 target_exists`、`500 move_failed`)；FR-9b 注释提示 archive/ 不被 rename-media 排除。
- `specs/development/ai_video_management/validation/acceptance_criteria.md` — FR→Scenario 矩阵加 FR-9b (U3.12) / FR-9c (U3.13) / FR-9d (U3.13) 行；新增 Scenario U3.12 (rename-media，补 follow-up 007 缺漏) + U3.13 (archive/unarchive-media 完整错误码面 + Origin/Host gate)。
- `projects/ai_video_management/backend/libs/media_archiver.py` (NEW) — `MediaArchiver` 类 + `MoveResult` dataclass + 异常 `InvalidPath/NotFound/NotMedia/AlreadyArchived/NotInArchive/TargetExists/MoveFailed`；`archive(rel)` 入口 validate path（在 sandbox 内 + ext ∈ MEDIA_EXTENSIONS + 文件存在 + 不是 symlink + parent 不是 archive）→ mkdir archive/（exist_ok=True）→ 检查目标不存在 → atomic `Path.rename()`；`unarchive(rel)` 入口 validate path + 要求 parent.name == "archive" → 检查目标 parent dir 不存在同名 → atomic rename → 若 archive/ 空则 rmdir（best-effort）；`ARCHIVE_DIR_NAME = "archive"` constant 公开导出。
- `projects/ai_video_management/backend/libs/api.py` — module docstring "5 endpoints" → "7 endpoints"；imports 加 `media_archiver` 全部异常 + `MediaArchiver`（用 `as ArchiveInvalidPath/ArchiveNotFound` 别名避免与 media_renamer 同名异常冲突）；`ArchiveMediaBody` Pydantic model；`media_archiver = MediaArchiver(exposed, resolver)` 实例化；`POST /api/archive-media` 路由 (200 / 400 invalid_path/extension_not_allowed/already_archived / 404 not_found / 409 target_exists / 500 move_failed) + `POST /api/unarchive-media` 路由 (同 400 套 + `not_in_archive` / 404 / 409 / 500)；两个端点各自的 GET/PUT/PATCH/DELETE 405 method-not-allowed guard。
- `projects/ai_video_management/frontend/src/api.ts` — 新增 `ArchiveMediaResult` type + `archiveMedia(path)` + `unarchiveMedia(path)` POST helpers，签名 `Promise<{from: string, to: string}>`。
- `projects/ai_video_management/frontend/src/components/SiblingMedia.tsx` — Props 加 `onChange?: () => void`；新 helper `findArchivedMedia` 扫 `<currentParent>/archive/` 内 media；新 `MediaTile` 子组件渲染 figure + per-tile "📦 Archive" / "↺ Unarchive" button（in-flight disabled、`aria-label`、tooltip）；section 内拆 "📁 Folder media" + "📦 Archived · 已归档" 两个 grid；archive / unarchive 成功后 `announce()` 写 `#aria-live-toast` 并调 `onChange`；错误时 announce 错误 kind。
- `projects/ai_video_management/frontend/src/components/Reader.tsx` — `<SiblingMedia>` 透传 `onChange={onSaved}`（命名复用：archive/unarchive 也是 tree mutation → 触发 refreshKey bump）。
- `projects/ai_video_management/frontend/src/styles.css` — 新增 `.sibling-media-archive-btn` (右下角浮动 inline button，11px pill 风格 + hover/disabled 状态) + `.sibling-media-item.is-archived` (opacity 0.7 + 灰阶 filter 0.5) 视觉降权区分已归档 tile。

Verification (smoke checks):
- Python imports compile clean: `from libs.media_archiver import MediaArchiver, ARCHIVE_DIR_NAME` + `from libs.api import create_app` 无异常。
- Frontend `npx tsc --noEmit` 无新错误（仅 vite.config.ts 两个 pre-existing 错误，与本 follow-up 无关）。
- 两个 endpoints 405 guard 与已有 `/api/rename-media` 形状一致。

Deferred (not in this follow-up):
- backend pytest under `backend/tests/` for `media_archiver.py` + `api.py /api/{archive,unarchive}-media` 路由（与 follow-up 005/006/007 一致推迟到批量补测）。
- e2e Playwright 验证 per-tile button 行为（同上推迟）。
- 批量归档 / 多选归档（v1 per-file，单独 follow-up 触发批量）。
- archive/ 嵌套层级限制（v1 不阻止 `archive/archive/`，只用 immediate parent.name 判定）。

Severity: Low — additive feature, no breaking changes, no schema changes to existing endpoints. archive/ 与 rename-media 的交互（archive/ 内文件也参与 rename）是用户主动选择的 design tradeoff，不属 bug。

## Follow-up 007 — 2026-05-10 17:04:38
Source: user_input/follow_ups/007-20260510-170438-rename-media-to-parent-folder.md
Summary: 在每个短剧（drama）level 加一个 "🏷 重命名" 按钮，点击触发后端递归扫描该短剧 folder 树下所有 image/video 文件，按 immediate parent folder name 重命名（同扩展名 1 个 → `{folder}.ext`，多个 → `{folder}1.ext`、`{folder}2.ext`、…，按 lexicographic 顺序）。新增 `POST /api/rename-media` endpoint；只 touch media 文件；非法路径 / 非 drama-level 拒绝；两阶段 temp-rename 处理 intra-folder collision；refresh tree on完成。

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated bumped to 2026-05-10 17:04:38；Composed-from list 加 follow-up 007；header 摘要描述新功能。
- `specs/development/ai_video_management/final_specs/spec.md` — FR-9 加注释指向 follow-up 007；新增 FR-9b 描述 `POST /api/rename-media` body / response / behavior；FR-10 提及 `/api/media` (follow-up 005) 的存在 (旧文未补齐) 并保持 read endpoints 列表完整。
- `projects/ai_video_management/backend/libs/media_renamer.py` (NEW) — `MediaRenamer` 类 + `RenameOp/RenameError/RenameResult` dataclasses + `InvalidDramaPath/DramaNotFound` 异常；`rename_drama(rel)` 入口验证 path 形状（必须 `ai_videos/{drama}`，immediate child of `ai_videos/`）+ 在 sandbox 内 + dir 存在；`_iter_folders` 递归（跳过 `_EXCLUDED_DIRS` + symlink）；`_plan_folder` 按扩展名分组生成 RenameOp 列表（已是 target name → skip）；`_apply_ops` 两阶段 temp-rename 避免 collision，OSError 单独记录到 errors 不中断 batch。
- `projects/ai_video_management/backend/libs/api.py` — module docstring 改 "4 endpoints" → "5 endpoints"；imports 加 `MediaRenamer/InvalidDramaPath/DramaNotFound`；`RenameMediaBody` Pydantic model；`media_renamer = MediaRenamer(exposed, resolver)` 实例化；`POST /api/rename-media` 路由 (200 / 400 invalid_drama_path / 404 not_found)；`/api/rename-media` GET/PUT/PATCH/DELETE 405 method-not-allowed guard。
- `projects/ai_video_management/frontend/src/api.ts` — 新增 `RenameMediaResult` type + `renameMedia(path)` POST helper。
- `projects/ai_video_management/frontend/src/App.tsx` — Sidebar prop 加 `onTreeReload={() => setRefreshKey((k) => k + 1)}` 让 sidebar 在 rename 完成后能 trigger 整树 refresh。
- `projects/ai_video_management/frontend/src/components/Sidebar.tsx` — props 加 `onTreeReload?`；新增 `renamingPath/renameToast` state + `onRenameClick` callback；导入 `renameMedia` + `ApiError`；drama 节点（path 形如 `ai_videos/{name}` 且 type==directory）row 上紧邻 subtype-badge 渲染 "🏷 重命名" button (in-flight disabled)；sidebar 顶部 conditional toast 显示结果摘要 (renamed/skipped/errors counts) 或错误信息，带 dismiss 按钮 + `aria-live="polite"` 公告。Button click `e.stopPropagation()` 避免触发 row 的 expand-collapse。
- `projects/ai_video_management/frontend/src/styles.css` — 新增 `.drama-rename-btn` (轻量 11px pill style，hover/disabled 状态) + `.sidebar-toast/.sidebar-toast-ok/.sidebar-toast-err/.sidebar-toast-dismiss` (顶置 inline notification using existing `--tint-a` / `--error-bg` 色板)。

Verification (smoke tests run in tempdir):
- 多文件 + 单文件 + 已正确命名 + 跨扩展名混合 → 正确分组、正确编号、正确 skip。
- swap-collision (`aaa.mp4` 抢 `foo1.mp4`，原 `foo1.mp4` push 到 `foo2.mp4`) → 两阶段 temp-rename 无数据丢失。
- 入参形状错误 (`research/foo`、`ai_videos/X/sub`) → `InvalidDramaPath`。
- 不存在的 drama → `DramaNotFound`。

Deferred (not in this follow-up):
- backend pytest under `backend/tests/` for `media_renamer.py` + `api.py /api/rename-media` 路由（与 follow-up 005/006 一致地批量补测）。
- e2e Playwright 验证按钮行为（同上推迟）。
- dry-run 预览模式 (`?dry_run=true`)。

Severity: Low — additive feature, no breaking changes, no schema changes to existing endpoints.

## Follow-up 006 — 2026-05-10 16:40:54
Source: user_input/follow_ups/006-20260510-164054-stale-runtime-instructions.md
Summary: 用户报告 follow-up 005 后 mp4 仍不在 webapp 左侧 nav 显示（user 已 drop `c3_苏璃月{1,2,3}.mp4` 共 3 个 video 文件 + 1 个 md 到 `ai_videos/mozun_chongsheng/characters/c3_苏璃月/`）。**根因：用户运行中的 webapp 进程没 reload 新代码**，不是代码 bug。验证：直接调用 `TreeWalker.build()` 已 emit `type: "video"` 节点；`MEDIA_EXTENSIONS` 包含 `.mp4`；`exposed.is_inside('ai_videos/mozun_chongsheng/characters/c3_苏璃月/c3_苏璃月1.mp4')` 返回 `True`。Zero code changes 本 follow-up — 仅记录 reload 操作步骤 + 标记 deferred quality-of-life improvements。

Diagnosis (verified):
- Files exist: 3 mp4 + 1 md in `c3_苏璃月/` folder (sizes 11.9MB / 12.0MB / 21.6MB / 10K).
- Backend code verified at runtime: `TREE_VISIBLE_EXTENSIONS` ⊃ `.mp4` ✓; `MEDIA_EXTENSIONS` ⊃ `.mp4` ✓; tree walker emits `video` type for mp4 leaves ✓.
- `backend/static/` is empty (just `.gitkeep`). `frontend/dist/` doesn't exist. → user is running vite dev server for frontend (auto-reloads) + `python main.py` for backend (NO auto-reload).
- `python main.py` is plain spawn (no `uvicorn --reload`), so backend stays on stale code until manually restarted.

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated bumped to 2026-05-10 16:40:54 + follow-up 006 摘要.
- (Zero code changes — follow-up 005 backend / frontend code is correct as written.)

User next steps (resolve immediately):

1. **Restart backend**: kill the running `python main.py` process (Ctrl+C in its terminal, or kill via Task Manager — the one bound to port 8766) → re-run `make run-backend` (or `cd backend && PYTHONPATH=. python main.py`).
2. **If using vite dev server (`make run-frontend`)**: should auto-reload; if stale, hard-refresh browser (Ctrl+F5).
3. **If using production build**: rebuild frontend (`cd frontend && npm run build`) and ensure backend's `static/` dir contains the built dist (currently empty — separate Makefile gap deferred).
4. **Verify** by selecting `c3_苏璃月/` folder in left nav → expect 4 children: `c3_苏璃月.md` (📄) + 3× `c3_苏璃月N.mp4` (🎬) → click any mp4 → inline HTML5 `<video controls>` plays in right Reader pane (HTTP range supported for seeking).

Deferred surgical follow-ups (independent):
- (a) Add `--reload` argv to `backend/main.py` for `uvicorn.run(... reload=True)` dev-mode hot-reload (would require switching `app` from instance to import-string — minor refactor).
- (b) Makefile `run-prod` should `cp -r frontend/dist/* backend/static/` after `build-frontend` so backend serves the bundle (currently `backend/static/` stays empty even after build).
- (c) Backend tests: `test_api_media_route.py` + `test_tree_walker_includes_video.py` (already deferred per follow-up 005).

Severity: Zero (no behavior change, no code change). This entry exists to document a runtime-state issue and to write the reload procedure into the project's follow-up log so future regressions on similar "code change not visible" reports have an immediate playbook.

## Follow-up 005 — 2026-05-10 16:18:39
Source: user_input/follow_ups/005-20260510-161839-media-display-playback.md
Summary: 用户把生成好的 video / image 放进 `ai_videos/{project}/{characters,scenes,shots}/{folder}/` 文件夹（per mozun_chongsheng follow-up 014 的 folder-per-asset schema），但 webapp 左侧 nav 不显示这些 media 文件 + 不能在 Reader 内 inline 显示 / 播放。修复：(A) 后端 `MEDIA_EXTENSIONS` 引入 (mp4/mov/webm/mkv/avi/m4v + jpeg/webp/gif/bmp 共 12 项)；`TREE_VISIBLE_EXTENSIONS = ALLOWED ∪ MEDIA` 让 sidebar 显示 media；视频 tagged 为 `"video"` (新 TreeNodeType)；新增 `/api/media` route by FastAPI FileResponse with proper MIME (bypass 1MB MAX_FILE_BYTES; HTTP range for video seeking)；(B) 前端 Reader 检测 video / image 扩展 → 直接渲染 `<video controls>` / `<img>`；新增 `SiblingMedia` 组件让用户查看 .md 时下方 grid display 同 folder 媒体；新增 `mediaUrl()` helper；Sidebar / linkResolver 加 "video" 类型识别 + 🎬 icon；CSS 加 `.media-view` + `.sibling-media-grid` styling.

Auto-updated:
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Last regenerated bumped to 2026-05-10 16:18:39 + follow-up 005 摘要.
- `projects/ai_video_management/backend/libs/exposed_tree.py` — 新增 `MEDIA_EXTENSIONS` (12 项 image+video) + `TREE_VISIBLE_EXTENSIONS = ALLOWED ∪ MEDIA`. `ALLOWED_EXTENSIONS` / `MAX_FILE_BYTES` 不变（`/api/file` 行为对 .md/.json 等 unchanged；只添加新的 media surface).
- `projects/ai_video_management/backend/libs/tree_walker.py` — `_is_allowed_leaf` 改用 `TREE_VISIBLE_EXTENSIONS`；`_leaf_for` 扩展 type tagging：`.mp4/.mov/.webm/.mkv/.avi/.m4v` → `type: "video"`；`.png/.jpg/.jpeg/.webp/.gif/.bmp` → `type: "image"`. `_IMAGE_EXTENSIONS` / `_VIDEO_EXTENSIONS` 各自定义.
- `projects/ai_video_management/backend/libs/api.py` — 新增 `_MEDIA_MIME_MAP` (12 ext → MIME) + `GET /api/media` 路由 (查询 `path` → exposed.is_inside sandbox check → resolver.resolve → FastAPI FileResponse with media_type)；新增 `/api/media` PUT/PATCH/DELETE/POST 405 method-not-allowed guard (镜像 `/api/file` 的 method 限制风格)；module docstring 改 "3 endpoints" → "4 endpoints".
- `projects/ai_video_management/frontend/src/types.ts` — `TreeNodeType` 加 `"video"`.
- `projects/ai_video_management/frontend/src/api.ts` — 新增 `mediaUrl(path, mtime?)` helper return `/api/media?path=...&mtime=...`.
- `projects/ai_video_management/frontend/src/components/SiblingMedia.tsx` (NEW) — `<SiblingMedia currentPath knownPaths>` scans knownPaths for sibling media in same folder, renders `<img>` for images / `<video controls>` for videos via `mediaUrl()`. `findSiblingMedia` helper filters by parent prefix + media regex.
- `projects/ai_video_management/frontend/src/components/Reader.tsx` — extended `extOf` is now reused at component top; added `IMAGE_EXTS` / `VIDEO_EXTS` / `isMediaImage` / `isMediaVideo` / `isMediaOnly` flags. `load()` skips `fetchFile` for media-only paths (videos can exceed 1MB) — sets minimal placeholder file. Render branch adds: video → `<video controls src={mediaUrl(path)}>`; non-png-jpg image → `<img src={mediaUrl(path)}>`; markdown branch now appends `<SiblingMedia />` below `<Renderer />`. Edit toggle hidden for both image + video.
- `projects/ai_video_management/frontend/src/components/Sidebar.tsx` — `node.type` checks updated in 4 places to include `"video"` (auto-collapse / leaf detection / Enter-key select / leaf rendering branch). Added `🎬` icon for video tree leaves.
- `projects/ai_video_management/frontend/src/lib/linkResolver.ts` — `collectFilePaths` 添加 `"video"` type to leaf collection.
- `projects/ai_video_management/frontend/src/styles.css` — 新增 `.media-view` (full-bleed image/video with shadow + 80vh max) + `.sibling-media-grid` (folder-context gallery card with grid row of figure items, max 320×240 thumbnails).

总计 patch 范围: **1 backend libs amend (exposed_tree + tree_walker + api) + 1 frontend types amend + 1 frontend api amend + 1 NEW SiblingMedia.tsx + 1 frontend Reader amend + 1 frontend Sidebar amend + 1 frontend linkResolver amend + 1 styles.css amend + 1 revised_prompt header bump = 9 file changes (8 modified + 1 new)**.

Behavior changes:
- `GET /api/tree` now includes `.mp4/.mov/.webm/.mkv/.avi/.m4v/.jpeg/.webp/.gif/.bmp` files under `ai_videos/**` and `research/**` (was previously only `.md/.json/.yaml/.yml/.jsonl/.txt/.png/.jpg`).
- New endpoint `GET /api/media?path=<rel>` returns raw bytes with proper Content-Type (no base64, no JSON wrapper, no 1MB limit). Same EXPOSED_TREE sandbox + same security headers as `/api/file`.
- Sidebar shows new media files with 🎬 icon for video / 🖼 icon for images (existing). User clicks → Reader displays inline.
- Markdown viewer (e.g., `c1_沧冥.md`) now shows a `📁 Folder media` gallery section below the markdown body, listing all media files in the same folder with inline previews.

No conflicts found in:
- `projects/ai_video_management/backend/libs/file_reader.py` / `file_writer.py` — unchanged (still allows only ALLOWED_EXTENSIONS for /api/file; /api/media is separate route bypassing the size limit).
- `projects/ai_video_management/backend/libs/api_security.py` — unchanged (`/api/media` is GET-only; only PUT routes are in GUARDED_ROUTES; SecurityHeadersMiddleware still applies via global middleware).
- `projects/ai_video_management/backend/libs/safe_resolve.py` / `repo_root.py` — unchanged (sandbox + path resolution reused as-is).
- `projects/ai_video_management/backend/tests/` — TBD: new `test_api_media_route.py` + `test_tree_walker_includes_video.py` deferred to independent surgical follow-up. Existing tests still pass (extension allowlist unchanged for /api/file).
- `projects/spec_driven/` — unchanged.

Severity: Low blast radius (additive only — new MEDIA_EXTENSIONS set, new /api/media route, new SiblingMedia component, new TreeNodeType variant). Existing /api/file + /api/tree contracts preserved (same ALLOWED_EXTENSIONS for /api/file; tree includes new media file types but field names unchanged). Webapp boots and renders existing markdown / image / shot-pair content without regression.

User next steps:
1. Drop a turntable.mp4 into `ai_videos/mozun_chongsheng/characters/c1_沧冥/` → refresh webapp → see `turntable.mp4` appear in left nav under `c1_沧冥/` folder with 🎬 icon → click → video plays inline in Reader.
2. Drop a `ref.png` into `scenes/s1_长阶顶/` → see it in nav with 🖼 icon → click → image displays at 80vh max-height.
3. Open any character / scene / shot `.md` file → see markdown content + new `📁 Folder media · 同 folder 媒体` section at bottom listing all media in same folder with inline previews.

Out of scope (deferred to independent surgical follow-up):
- Backend tests for `/api/media` route + tree_walker video inclusion.
- Audio file support (.mp3 / .wav / .m4a / .ogg).
- Video thumbnail generation (HTML5 `<video preload="metadata">` already provides poster frame fallback).
- PUT /api/media for uploading media via webapp (current contract is read-only — user drops files via filesystem).
- frontend test for SiblingMedia + media route detection.

## Follow-up 004 — 2026-05-09 19:48:37
Source: user_input/follow_ups/004-20260509-194837-allow-chinese-filenames.md
Summary: ai_video_management 已支持 UTF-8 中文文件名（`is_inside` 仅拦截 backslash / NUL byte / 已知 excluded dirs；前端 React Sidebar 直接渲染 `node.name` 中文字符串），无需代码改动。本 follow-up 仅做规则与 spec 文档侧 amend，配合 mozun_chongsheng/002 让 `ai_videos/mozun_chongsheng/characters/` 等"内容性"目录可 opt-in 中文文件名。

Auto-updated:
- `.claude/agent_refs/project/ai_video.md` — 规则 1 amend：明确"内容性"文件可 opt-in 中文命名（结构性文件 shotlist.md / episode.md / shot{NN}_*.md 等仍 English/pinyin；task_name 仍硬性 pinyin/English 因 task_id 构造与跨平台 path stability）。
- `specs/development/ai_video_management/user_input/revised_prompt.md` — Composed-from header 加入 follow_ups/004；Last regenerated bumped 到 2026-05-09 19:48:37。

No conflicts found in: 
- final_specs/spec.md（FR-7 EXPOSED_TREE / FR-8 is_inside / FR-12 path-traversal 与字符集无关；UTF-8 中文路径段已通过现有 sandbox）
- 所有 backend libs（exposed_tree.py / safe_resolve.py / file_reader.py / file_writer.py / api.py / api_security.py 与字符集解耦，仅校验 backslash/NUL/leading-slash/excluded-dirs）
- 所有 frontend src 代码（Sidebar.tsx / Reader.tsx 用 React 渲染 node.name 字符串，浏览器原生支持 UTF-8）
- validation/* 与 tests/*（path-traversal 测试覆盖 ASCII 与 percent-encoded UTF-8 已存在；中文 path segment 通过现有测试集）

不需 code 改动；现有 webapp 直接支持。

## Follow-up 003 — 2026-05-09 15:21:35
Source: user_input/follow_ups/003-20260509-152135-research-folder-and-viewer.md
Summary: Introduce a new repo-root `research/` folder for free-form reference dumps, and surface its contents through the ai_video_management webapp's sidebar viewer alongside the existing AI Videos section. First content drop: 8 仙侠剧 storyline mds (+ index README) under `research/xianxia_storylines/`, sourced from public material on Wikipedia / 百度百科 / 豆瓣 / mainstream press. Backend `EXPOSED_TREE` widened to admit `research/**`; tree walker emits a new `Research` section at the canonical position 2 (after AI Videos). No frontend code changes — Sidebar walks `tree.children` uniformly, so the new section surfaces with working disclosure carets / keyboard nav / file-open behavior automatically. Same Origin/Host gate, same path-traversal hardening, same extension allowlist apply to research files.

Auto-updated:
- specs/development/ai_video_management/final_specs/spec.md — FR-7 amended (5 EXPOSED_TREE roots, research/** added as #2); FR-8 amended (`is_inside` admits `ai_videos/` and `research/`); FR-18 amended (sections in fixed order: AI Videos, Research, Specs, Context — Specs/Context still not-yet-implemented; AI Videos and Research are live); FR-43 amended (sidebar fixed-order section list updated). No new FR/NFR/AC.
- specs/development/ai_video_management/user_input/revised_prompt.md — Composed-from header bumped to include follow-up 003; new "Last regenerated" line at 2026-05-09 15:21:35 documenting the EXPOSED_TREE extension and content drop.
- projects/ai_video_management/backend/libs/exposed_tree.py — new module-level `_ALLOWED_TOP_LEVEL` frozenset {`ai_videos`, `research`}; `is_inside` keys off the set instead of a hardcoded `if first == "ai_videos":`; new `research_dirs()` accessor symmetrical to `ai_video_dirs()`. Class docstring updated to call out the two roots and reference follow-up 003.
- projects/ai_video_management/backend/libs/tree_walker.py — new `_research_section()` method paralleling `_ai_videos_section()`. Walks `research/` recursively via the existing `_walk_filtered` helper using `_is_allowed_leaf`. NO `project_meta` payload (research dirs don't have a sub_type). `build()` updated to include `_research_section()` ordered after `_ai_videos_section()` (matches FR-18).
- projects/ai_video_management/backend/tests/test_tree_walker_consumer_walk.py — `test_tree_single_ai_videos_section` renamed/replaced by `test_tree_sections_order` (asserts `["AI Videos", "Research"]`); old `test_no_other_sections_in_tree` dropped (replaced by the order assertion); new `test_research_section_walks_repo_research_dir` asserts the Research section exists, has `type=section`, and contains at least one child when the repo's `research/` directory has content.
- projects/ai_video_management/backend/tests/test_boot_smoke.py — `test_get_tree_returns_single_ai_videos_section` renamed to `test_get_tree_returns_expected_sections`; assertion updated to `["AI Videos", "Research"]` per FR-18.
- projects/ai_video_management/backend/tests/test_api_security_three_shapes.py — `test_get_tree_unguarded` assertion updated to `["AI Videos", "Research"]` per FR-18.
- research/xianxia_storylines/ — NEW directory at repo root. 9 markdown files: `README.md` (index), `sansheng_sanshi_shili_taohua.md` (三生三世十里桃花 2017), `xiangmi_chenchen_jin_rushuang.md` (香蜜沉沉烬如霜 2018), `liu_li.md` (琉璃 2020), `chenxiang_ru_xie.md` (沉香如屑·沉香重华 2022), `cang_lan_jue.md` (苍兰诀 2022), `chang_yue_jin_ming.md` (长月烬明 2023), `lian_hua_lou.md` (莲花楼 2023, tagged 武侠 not strict 仙侠 — flagged in-file), `yu_feng_xing.md` (与凤行 2024). Each file captures basic info, one-line setting, multi-volume plot synopsis, character table, key虐点/名场面 list, genre tags, AI-video visual-element notes, source citations.

No conflicts found in: interview/qa.md, findings/* (research is not a pipeline output and does not participate in regen prompts; FR-30/FR-32 promotion gates already exclude `ai_videos/{name}/` and now implicitly exclude `research/` too since `stage` allowlist remains `{interview, findings, final_specs, validation}`), validation/* (no AC referenced the section count directly; AC-Level-2 schema assertions still hold — TreeNode shape unchanged), projects/ai_video_management/backend/libs/{api.py, file_reader.py, file_writer.py, safe_resolve.py, repo_root.py, sub_type_lookup.py, api_security.py} (untouched — they all key off `is_inside` for sandbox enforcement, so the EXPOSED_TREE extension flows through automatically), projects/ai_video_management/frontend/src/* (untouched — Sidebar walks `tree.children` uniformly, Reader's path-based render-mode dispatch already handles `.md`/`.png`/`.jpg` under any path; locked-block pill, breadcrumb, link resolver all path-agnostic).

Discovery (out of scope, not fixed): 5 pre-existing backend test failures stem from `ai_videos/wukong_juexing/` no longer existing in the repo (`ai_videos/` is currently empty): `test_put_file_loopback_alias_admit`, `test_put_file_extension_rejected_as_400`, `test_lookup_wukong_juexing_is_short`, `test_lookup_shot_count_for_wukong_juexing`, `test_ai_videos_section_has_project_meta_for_wukong`. These are independent of follow-up 003 and predate this turn — flagged for a future follow-up that either (a) re-creates a synthetic ai_video fixture at `tests/fixtures/`, or (b) marks these tests as `@pytest.mark.skipif(not (repo_root() / "ai_videos" / "wukong_juexing").is_dir(), reason="...")`.

## Follow-up 001 — 2026-05-05 12:15:36

Source: `user_input/follow_ups/001-20260505-121536-ai-videos-only-scope.md`
Summary: narrow ai_video_management scope to `ai_videos/` only — drop `specs/`, `CLAUDE.md`, `.claude/` from EXPOSED_TREE; drop the regen-prompt + pinning + stages features along with their endpoints and frontend surface.

Auto-updated:

**user_input:**
- `revised_prompt.md` — regenerated as raw + follow-up 001; goal section now states "focused viewer/editor"; out-of-scope list expanded to include spec-pipeline operations.

**Generated outputs (`projects/ai_video_management/`):**
- `backend/libs/safe_resolve.py` — `_ALLOWED_TOP_LEVEL` reduced to `{"ai_videos"}`; `.claude/` and `specs/` branches removed from `resolve()`.
- `backend/libs/exposed_tree.py` — entire module rewritten; `is_inside` admits only `ai_videos/`; `claude_root_files`, `claude_skill_files`, `claude_agent_refs`, `specs_ai_video_dirs`, `CANONICAL_STAGES`, `SCRATCH_DIRNAME` constants removed.
- `backend/libs/tree_walker.py` — `_specs_section()`, `_context_section()`, `_build_dotclaude_node()` removed; `build()` now returns a single "AI Videos" section.
- `backend/libs/sub_type_lookup.py` — heuristic switched from `qa.md` parse to `episodes/` directory existence + `script.md`/`shotlist.md` presence (specs/ no longer reachable).
- `backend/libs/api_security.py` — `GUARDED_ROUTES` reduced to `{("PUT", "/api/file")}`.
- `backend/libs/api.py` — entire module rewritten; `/api/regen-prompt`, `/api/promote` (POST + DELETE), `/api/stages` endpoints removed; `RegenPromptBody`, `PromotePostBody`, `PromoteDeleteBody`, `ScopeEpisodeRange` Pydantic models removed.
- `backend/libs/regen_prompt.py` — DELETED.
- `backend/libs/promotions.py` — DELETED.
- `backend/libs/stages.py` — DELETED.
- `backend/tests/test_boot_smoke.py` — assertions updated to expect single AI Videos section; added explicit `test_stages_endpoint_dropped`, `test_regen_prompt_endpoint_dropped`, `test_promote_endpoint_dropped`.
- `backend/tests/test_sub_type_lookup.py` — switched from qa.md-fixture tests to episodes/-directory + shotlist-presence heuristic tests; added synthetic novel + synthetic short + empty-project cases.
- `backend/tests/test_tree_walker_consumer_walk.py` — assertion updated to expect `["AI Videos"]` instead of three sections; added `test_no_specs_or_context_section_in_tree` guard.
- `backend/tests/test_api_security_three_shapes.py` — switched all guarded-route probes from `POST /api/regen-prompt` to `PUT /api/file`; added `test_put_file_extension_rejected_as_400` (image-write rejection at 400).
- `frontend/src/App.tsx` — `/project/:type/:name` and `/stage/:type/:name/:stage` routes removed; `Home` import simplified.
- `frontend/src/types.ts` — removed: `Stage`, `StageModule`, `RegenWarning`, `RegenResult`, `ScopeKind`, `ScopeEpisodeRange`, `PromoteRequest`, `UnpromoteRequest`, `PromoteResult`, `RegenRequest`, `StaleWriteDetail`. Kept: `TreeNode`, `ProjectMeta`, `FileResult`, `WriteResult`, `ApiError`.
- `frontend/src/api.ts` — removed: `fetchStages`, `postRegenPrompt`, `postPromote`, `deletePromote`. Kept: `fetchTree`, `fetchFile`, `putFile`, `imageUrl`.
- `frontend/src/components/Home.tsx` — dropped `Link` to project pages; project list now renders as plain entries with sub-type badges only; added explanatory paragraph pointing users to spec_driven for regen.
- `frontend/src/components/Sidebar.tsx` — `classifySpecPath` and `navigateForNode` removed; `useNavigate` import removed; double-click behavior now toggles directory only.
- `frontend/src/components/Reader.tsx` — entire module simplified; removed `RegeneratePanel`, `QaView`, `QaErrorBoundary` imports + dispatch arms; cross-tree "查看规格" link removed; pinning logic + `pinContext` + `extractMarkdownItemBody` + all `postPromote`/`deletePromote` calls removed.
- `frontend/src/markdown/renderer.tsx` — `PinContext`, `PinButton`, `extractPinId`, custom `p` and `li` overrides for pin buttons removed; locked-block pre-render preserved.
- `frontend/src/components/RegeneratePanel.tsx` — DELETED.
- `frontend/src/components/ProjectPage.tsx` — DELETED.
- `frontend/src/components/StagePage.tsx` — DELETED.
- `frontend/src/components/QaView.tsx` — DELETED.
- `frontend/src/components/QaErrorBoundary.tsx` — DELETED.
- `frontend/src/lib/autonomousMode.ts` — DELETED (no regen panel).
- `frontend/src/lib/qaParser.ts` — DELETED (no QaView).
- `frontend/e2e/golden_path.spec.ts` — Specs/Context section assertions removed; "POST /api/regen-prompt" foreign-Origin test replaced with "PUT /api/file" foreign-Origin test; new `Spec routes return 404` assertion added confirming `specs/...` and `CLAUDE.md` are unreachable.
- `README.md` — overview rewritten as "focused viewer/editor"; spec-pipeline language removed; coexistence note now says "spec-pipeline operations live in spec_driven on port 8765"; sub_type detection note clarified as heuristic.

**Spec-pipeline artifacts that retain stale references** (not auto-patched per "smallest change that resolves the conflict" — surfaced here so future regens know):
- `interview/qa.md` — Regen-scope-UI category and Sidebar-organisation category are now obsolete; cross-tree-link probe is moot. Future stage-2 regen would re-derive these from the revised prompt and naturally drop them.
- `findings/dossier.md` + per-angle files — extensive references to specs/, regen prompts, sub_type-from-qa.md. Historical record; future stage-3 regen would re-derive.
- `final_specs/spec.md` — many FRs (FR-7 EXPOSED_TREE, FR-9 mutation surface, FR-22..FR-24 sub_type, FR-30..FR-39 regen + promote, FR-43..FR-46 sidebar, FR-65..FR-66 locked block, FR-70..FR-78 RegeneratePanel + cross-tree, FR-82..FR-85 tests) need surgical patches OR full stage-4 regen. Recommended: full stage-4 regen via spec_driven once user confirms follow-up 001 is final.
- `validation/strategy.md` + per-level files — security.md, e2e.md, accessibility_and_manual.md all reference dropped features. Recommended: full stage-5 regen via spec_driven once stage 4 is updated.

No conflicts found in: `findings/angle-spec-driven-parallel-audit.md` (read-only inventory), `validation/divergences.md` (does not exist for this project).

Backend test verification: 22/22 pytest pass after follow-up 001 patches.

## Follow-up 002 — 2026-05-05 13:05:48

Source: `user_input/follow_ups/002-20260505-130548-zero-claude-coupling.md`
Summary: zero-coupling cleanup. Backend must not read or reference `CLAUDE.md`, `.claude/`, or `specs/` even at internal-anchor level. Source code grep for those literals across `projects/ai_video_management/` returns nothing after this follow-up.

Auto-updated:

**user_input:**
- `revised_prompt.md` — header amended to compose from raw + 001 + 002; preface line rewritten to drop spec_driven cross-reference and assert anchor-on-`ai_videos/`.

**Generated outputs:**
- `backend/libs/repo_root.py` — `RepoRoot.find()` now walks up looking for an `ai_videos/` child directory; the parent of that match becomes the workspace root. `CLAUDE.md` + `.claude/` no longer referenced. New `ANCHOR_DIR_NAME` constant.
- `backend/libs/safe_resolve.py` — comment cleanup (no behavioral change).
- `backend/libs/exposed_tree.py` — docstring rewritten without follow-up / spec_driven reference.
- `backend/libs/tree_walker.py` — docstring rewritten.
- `backend/libs/sub_type_lookup.py` — module docstring rewritten without specs/ / qa.md narrative.
- `backend/libs/api.py` — module docstring trimmed; comment in PUT handler rephrased without "FR-28" / "spec_driven" terms.
- `backend/libs/api_security.py` — comment cleanup.
- `backend/libs/file_writer.py` — `MissingIfUnmodifiedSince` docstring + inline comment rephrased without "FR-15" / "spec_driven" references.
- `backend/tests/conftest.py` — `repo_root()` helper switched to `ai_videos/`-based anchor (matching `RepoRoot.find()`).
- `backend/tests/test_boot_smoke.py` — docstrings cleaned of "follow-up 001" / "Per follow-up" narrative.
- `backend/tests/test_sub_type_lookup.py` — module docstring rewritten.
- `backend/tests/test_tree_walker_consumer_walk.py` — docstrings cleaned; `test_no_specs_or_context_section_in_tree` renamed to `test_no_other_sections_in_tree`.
- `backend/tests/test_api_security_three_shapes.py` — module + per-test docstrings rewritten; "Port 8765 (spec_driven)" → "Any port other than 8766".
- `frontend/src/components/Reader.tsx` — docstring trimmed.
- `frontend/src/components/Home.tsx` — explanatory paragraph pointing users to "spec_driven webapp on port 8765" removed.
- `frontend/src/components/ShotPairView.tsx` — docstring trimmed; "FR-50" mention removed from inline error message.
- `frontend/src/components/ShotlistTableView.tsx` — docstring trimmed.
- `frontend/src/components/ImageRefView.tsx` — docstring trimmed.
- `frontend/src/styles.css` — "(FR-44)" / "(FR-65, FR-66)" comment annotations removed.
- `frontend/e2e/playwright.config.ts` — "(catches the spec_driven-006 Origin-rewrite regression)" softened to "(catches Origin-rewrite regressions)".
- `frontend/e2e/golden_path.spec.ts` — "Per follow-up 001" comments removed; the "Spec routes return 404" test rewritten as "Out-of-sandbox paths return 404" with non-specs probe paths (`node_modules/anything.md`, `../escape.md`, `random_top_level/file.md`).
- `frontend/test/shotPairing.test.ts` — `specs/ai_video/...` test paths replaced with paths that don't reference specs/.
- `README.md` — entire file rewritten removing all references to `specs/`, `spec_driven`, `CLAUDE.md`, `.claude/`, follow-up numbers. Architecture section now describes the `ai_videos/`-anchor strategy.

Backend test verification: 22/22 pytest pass.

Verification grep for `spec_driven|specs/|CLAUDE|.claude|FR-\d+|follow-up` across `projects/ai_video_management/` (case-insensitive): **zero matches**.

Note: The `specs/development/ai_video_management/` directory itself (this audit trail) continues to use those terms — it's the agent_team workflow's persistence surface, not webapp source. The webapp reads none of it.

## Follow-up 034 — 2026-05-13 00:38:00
Source: user_input/follow_ups/034-20260513-003800-actor-md-styled-read-view.md
Summary: actor sidecar md (`ai_videos/_actors/actor_NNNN/actor_NNNN.md`) gets a dedicated `ActorView` — large face image + key/value attrs + read-mode prompt card with Copy button; Reader dispatch skips `SiblingMedia` so the bulk-selection toolbar disappears on actor pages.

Auto-updated:
- `user_input/revised_prompt.md` — header bumped; `Composed from` extended with follow-up 034; prior-033 note appended.
- `final_specs/spec.md` — added `FR-92` (ActorView read view + Reader dispatch + skip-SiblingMedia rule) above FR-91.
- `validation/acceptance_criteria.md` — added Scenario U3.19 (actor md → ActorView dispatch, no bulk toolbar, image + dl + prompt-card + Copy button + Edit-toggle escape hatch + empty-prompt + missing-image edge cases); FR↔scenario map row `FR-92 | U3.19` appended.
- `projects/ai_video_management/frontend/src/components/ActorView.tsx` — new component (image resolve, attribute-table parse, fenced-block prompt extract, copy-to-clipboard).
- `projects/ai_video_management/frontend/src/components/Reader.tsx` — `isActor` regex (`^ai_videos/_actors/actor_[^/]+/actor_[^/]+\.md$`) added to dispatch; ActorView branch inserted before generic markdown branch; SiblingMedia not mounted on actor branch; Edit toggle exempted for actor (matches imageRef / casting / shotPair exemption pattern).
- `projects/ai_video_management/frontend/src/styles.css` — new `/* ActorView */` block (responsive 2-col grid → 1-col under 820px; image pane on `#fafafa`; meta pane with section titles; prompt card on `--pre-bg/--pre-fg` tokens; copy button absolutely positioned).

No conflicts found in: backend libs (FR-9f / FR-9i / FR-9j unchanged), ActorPoolGenerator, ActorGrid, CastingView, ImageRefView, ShotPairView, ShotlistTableView, casting / archive / delete endpoints, env / Kling provider stack.

## Follow-up 084 — 2026-05-17 22:19:24
Source: user_input/follow_ups/084-20260517-221924-delete-toast-never-disappears.md
Summary: 修复 "删除成功提示在前端永远不消失" bug — `lib/announce.ts` 的 shared `announceToast(msg, ttlMs=4500)` 自带 TTL 自动清除 + `.is-visible` class 移除 (follow-up 060 引入), 但 4 个 component 各自复制了一份缺 TTL clear 的本地 helper, 导致 `#aria-live-toast` region 一旦写入永久驻留。补做 follow-up 060 utility 引入时漏掉的 caller migration。

根因: 4 个 component 的本地 `announceToast` / `announce` 函数只做了 `textContent = ""` + `setTimeout(... textContent = message, 30)`, 没有 `setTimeout(..., 4500)` 把 region 清空 + 移除 visible class — 删除提示永久驻留 DOM。

Auto-updated:
- specs/development/ai_video_management/user_input/follow_ups/084-20260517-221924-delete-toast-never-disappears.md — 新建 follow-up 084 (本 fix 抽象到 follow-up 060 utility migration 补做)。
- specs/development/ai_video_management/user_input/revised_prompt.md — `Last regenerated` 头 bumped 到 084; 083 bump 保留为 Prior bump。
- projects/ai_video_management/apps/ui/src/components/Reader.tsx — 删除本地 `announceToast` helper (line 361-366); 顶部 `import { announceToast } from "../lib/announce";` 加入; 7 处 call sites (Archive/Unarchive/Delete/Delete failed/concat 角色合辑/Extract frames + 各自 failure) 不动 — 函数签名一致。
- projects/ai_video_management/apps/ui/src/components/ActorGrid.tsx — 删除本地 `announceToast` helper (line 406-411); 顶部 import 加入; 2 处 call sites (批量删除完成 + assign 完成) 不动。
- projects/ai_video_management/apps/ui/src/components/DeletedView.tsx — 删除本地 `announceToast` helper (line 298-303); 顶部 import 加入; 1 处 call site (永久删除提示) 不动。
- projects/ai_video_management/apps/ui/src/components/SiblingMedia.tsx — 删除本地 `announce` helper (line 66-74); 顶部 `import { announceToast as announce } from "../lib/announce";` aliased 加入; 8 处 archive/unarchive/extract frames call sites 不动 (aliased import 保留 `announce(...)` 命名)。

总计 patch 范围: **4 component files 修改 (各 +1 import, -1 local helper) + 1 follow-up 文件新建 + 1 revised_prompt header bump = 6 文件改动**。

Verification:
- `grep -c "function announceToast" src/components/` → 0 (4 local 副本全部清除)。
- `grep "announceToast" src/lib/announce.ts` → 1 (唯一权威 export, line 19)。
- `npx tsc --noEmit` → 仅 2 个 pre-existing vite.config.ts 错误 (不在本 fix 范围); 4 个 component 文件 0 errors。
- `npx vitest run` → 10/10 passed (no regression)。

No conflicts found in: lib/announce.ts (utility 已正确, 不动), App.tsx (`#aria-live-toast` div mount 不动), styles.css (`.a11y-live-region` / `.is-visible` CSS 不动), apps/api/ (纯前端 UX bug 无后端 ripple), 其他 component (本 follow-up 只覆盖 4 个 buggy 副本; 如未来发现新 buggy 副本同样应迁移到 shared)。

User next steps (manual browser verification — Claude 不能在 session 内做):
1. `npm run dev` 起前端。
2. 触发 ① 删除一个 media (Reader.tsx flow), ② 批量删除 actor (ActorGrid flow), ③ 永久清理 _deleted (DeletedView flow), ④ archive/unarchive 单文件 + 批量 (SiblingMedia flow)。
3. 观察右上角 toast: 出现 → 4.5 s 后自动消失 + DOM 中 `#aria-live-toast` 失去 `.is-visible` class + textContent 空。
4. 多次连续触发: 每次都重置 TTL 计时器 (`lib/announce.ts:30 clearTimeout`)。

Severity: **UX blocker** — 删除/归档完成后的 4.5 s 后自动消失语义破坏, 影响所有删除/归档/帧提取/合辑路径; 本 follow-up 完成后 4 个 component 已统一接到 shared utility, 无新增 utility 或新增组件。

## Follow-up 100 — 2026-05-20 21:33:34
Source: user_input/follow_ups/100-20260520-213334-clickable-breadcrumb-navigation.md
Summary: Reader breadcrumb segments become clickable buttons that navigate up the path; prefer the self-named `<folder>/<folder>.md` index file when present in `knownPaths`, fall back to `/file/<accumulated-prefix>`.

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/Breadcrumb.tsx — `BreadcrumbProps` gains optional `knownPaths: string[]` + `onNavigate: (target: string) => void`. Each non-last segment renders a `<button class="breadcrumb-link">`; `resolveTarget(prefix, segment)` returns `prefix/segment.md` if that path is in `knownPaths`, else `prefix`. Last segment unchanged.
- projects/ai_video_management/apps/ui/src/components/Reader.tsx — passes `knownPaths={knownPaths}` (already a prop) + `onNavigate={(t) => navigate("/file/" + encodeURIComponent(t))}` to `<Breadcrumb />`. No other changes.
- projects/ai_video_management/apps/ui/src/styles.css — adds `.breadcrumb-link` rules (transparent button styling, hover/focus underline, `:focus-visible` outline) and explicit `.breadcrumb-sep` padding. `.breadcrumb`, `.breadcrumb-list`, `.breadcrumb-current` unchanged.
- specs/development/ai_video_management/user_input/revised_prompt.md — header bump (Last regenerated 2026-05-20 21:33:34, follow-up 100 narrative + previous 099 demoted to Prior bump).

No conflicts found in: final_specs/spec.md (only structural mention of Breadcrumb.tsx as a ported component — no behavioral contract), findings/dossier.md (same), validation/* (no breadcrumb requirements), interview/qa.md, apps/api/* (pure frontend change), other UI components.

## Follow-up 101 — 2026-05-21 00:24:55
Source: user_input/follow_ups/101-20260521-002455-sidebar-default-collapsed.md
Summary: Sidebar tree defaults to every directory collapsed on initial load; deep-link auto-expand of currentPath ancestors and user toggle persistence across refreshes are preserved.

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/Sidebar.tsx — line 91 `accum[node.path] = true` → `accum[node.path] = false` in the tree-load `useEffect`. The render-side `isOpen = depth === 0 ? true : expanded[node.path] === true` (line 133) is unchanged, so top-level sections stay always-open. The `{ ...accum, ...prev }` merge order keeps user-toggled state across `onTreeReload` refreshes. The currentPath ancestor-expansion effect (lines 98-108) is unchanged.
- specs/development/ai_video_management/user_input/revised_prompt.md — header bump (Last regenerated 2026-05-21 00:24:55, follow-up 101 narrative + previous 100 demoted to Prior bump).

No conflicts found in: final_specs/spec.md (FR-90 mentions `_actors/` icon "Standard expand/collapse + folder navigation behavior is unchanged" — refers to that one folder’s behavior, not the global default expansion contract; no FR pins the default-expanded state), findings/dossier.md, interview/qa.md, validation/* (no sidebar default-state requirements), apps/api/* (pure frontend change), apps/ui/e2e/* (no expand/toggle assertions), other UI components.

## Follow-up 108 — 2026-05-21 00:52:00
Source: user_input/follow_ups/108-20260521-005200-legado-rule-reader.md
Summary: Add a Legado-3.0-rule-driven HTML reader as opt-in scaffolding so future novel-source fallbacks can be added by dropping a JSON book-source under `libs/infrastructure/readers/sources/` instead of hand-coding per-host scrapers. No existing download path touched; Legado would not help with follow-up 106's speed/anti-bot problem (same HTTP signature would trip the same rate limit), so this targets follow-up 107's extension axis only.

Auto-updated:
- projects/ai_video_management/libs/infrastructure/daos/__init__.py — new role folder under infrastructure (first DAO entry for this solution).
- projects/ai_video_management/libs/infrastructure/daos/legado_source__dao.py — frozen-dataclass DAO mirroring the Legado book-source JSON (snake_case attrs); nested `LegadoTocRulesDao` / `LegadoContentRulesDao` / `LegadoBookInfoRulesDao` / `LegadoSearchRulesDao`; `from_legado_json(dict)` constructor that drops unknown fields.
- projects/ai_video_management/libs/infrastructure/errors/legado_source__error.py — `LegadoRuleError`, `LegadoUnsupportedSyntaxError`, `LegadoFetchError`.
- projects/ai_video_management/libs/infrastructure/readers/legado__reader.py — `_LegadoEngine` (stateless rule evaluator: XPath / CSS / default tag-class-id path / `&&` concat / trailing `##pat##rep##`; raises on `@js:` / JSONPath / AllInOne single-colon regex) and `LegadoReader` (HTTP client + `fetch_toc` / `fetch_chapter` / `fetch_book_info`; `from_json_file(path)` classmethod; context-manager protocol; owns its `httpx.Client` with the existing downloader's UA + zh-CN headers).
- projects/ai_video_management/libs/infrastructure/readers/sources/ttkan_co.json — vendored Legado 3.0 community source for `cn.ttkan.co` (from XIU2/Yuedu#85); first data point that exercises the rule grammar (XPath in ruleBookInfo, default-path syntax `class.content@tag.p@text` in ruleContent, `class.full_chapters@children[1]@tag.a` + bare `text`/`href` accessors in ruleToc).
- projects/ai_video_management/pyproject.toml — add `lxml>=5.0` and `cssselect>=1.2` (HTML parse + XPath + CSS). Both ship precompiled Windows wheels for Python 3.10+; no native build chain.
- projects/ai_video_management/requirements.txt — mirror the new deps.

No conflicts found in: novel__writer.py (Legado reader is additive; existing `_fetch_index_via_sudugu` / `_fetch_index_via_ttkan` helpers unchanged — switching them to Legado JSON form would be a future follow-up with parity tests), application layer (no new query/command since nothing consumes the reader yet), apps/api/* + apps/ui/* (no route or UI surface change), apps/cli/novel_download.py (no CLI change; `--workers 1` default from follow-up 106 stays), final_specs/spec.md (no FR pins the scraper architecture; spec describes downloader behavior, not internal extensibility), findings/dossier.md, interview/qa.md, validation/* (no requirements on rule-engine layering), root pyproject.toml + requirements.txt (scoped to spec_studio platform; ai_video_management is a separate solution).


## Follow-up 111 — 2026-05-24 09:58:34
Source: user_input/follow_ups/111-20260524-095834-novels-split-per-chapter.md
Summary: Split each downloaded novel's single `{slug}.md` (3–19 MB, exceeds `MAX_FILE_BYTES = 1 MiB`) into per-chapter `chapters/{NNNN}-{title}.md` files (5–80 KB each) so the webapp can finally open them. Closes follow-up 101's deferred "pagination / single-file > 1 MiB" item.

Auto-updated:
- projects/ai_video_management/libs/infrastructure/writers/novel__writer.py — `ChapterRecord` gains nullable `file: str | None`; module-level `_safe_filename_segment` + `_build_chapter_filename` helpers (Windows-reserved-char strip + 80-char cap, preserves CJK per follow-up 004); `_NovelState.body_path` replaced by `chapters_dir` + `readme_path`; `_ensure_index` now mkdir-p's `chapters/` and writes a per-novel `README.md` (title/作者/来源) instead of seeding `{slug}.md`; `_download_one_chapter` writes `chapters/{NNNN}-{safe_title}.md` with body `# {title}\n\n{body}\n` and fills `ChapterRecord.file`; `_write_index_md` link target changed from `{slug}/{slug}.md` to `{slug}/README.md`; `__all__` exports the new helpers for the splitter.
- projects/ai_video_management/apps/cli/novel_split.py — NEW one-shot splitter (`python -m apps.cli.novel_split [<slug>] [--dry-run] [--keep]`). Splits `^## ` headings into per-chapter files; reuses `_build_chapter_filename`; idx-aligned title match via dict (last-wins on duplicate-heading retries from resumable-download); UTF-8 stdout reconfigure for Windows cp1252 console. Re-run-safe via `_repair_meta_from_chapters_dir`: when chapter files exist but meta is out of sync (concurrent legacy-writer downloader corruption), filename→idx rebuild restores `file` + `done`. Graceful degradation: chapters present in meta but absent from body get `done=False` + `file=None` so `download_all` re-fetches them. After successful split, the concatenated `{slug}.md` is deleted (per user direction; pass `--keep` to preserve). Auto-resolves `downloaded_novels/` first, falls back to `novels/` (forward-compat with in-flight follow-up 112 folder rename).
- specs/development/ai_video_management/user_input/revised_prompt.md — header bump (Last regenerated 2026-05-24 09:58:34, follow-up 111 narrative + previous 110 demoted to Prior bump).

Runtime — splitter executed against `downloaded_novels/xianxia/`:
- 7 novels split cleanly (`guangyin_zhiwai` 1383, `xuanjian_xianzu` 1659, `meiqian_xiu_shenme_xian` 941, `jie_jian` 465, `gou_zai_liangjie_xiuxian` 463, `shei_rang_ta_xiuxian_de` 1431, `shan_he_ji` 858).
- 4 novels had `done=True` chapters whose bodies never landed in `{slug}.md` (truncation from a concurrent legacy-writer downloader run); split what was findable, marked the rest for re-download — `fanren_xiuxian_zhuan` 1939+573, `wode_moni_changsheng_lu` 615+1188, `zhen_wen_changsheng` 1018+460, `gou_zai_yaowu_luanshi` 500+602. User's next `python -m apps.cli.novel_download` pass will refill the missing slots into the per-chapter layout.
- 3 novels skipped: `cong_jianshu_xiuxing`, `zhutian_daozu`, `gou_zai_xiuxianjie` — empty folders, never downloaded.

Coordination note: user is concurrently landing follow-up 112 (rename `novels/` → `downloaded_novels/`, add sibling `my_novel/` for original manuscripts). The novel_writer docstring already mentions 112; the splitter is dual-path so it runs cleanly under either name. Follow-up 112 will still need to update `_resolve_novels_root` in `apps/cli/novel_download.py`, `_ALLOWED_TOP_LEVEL` in `libs/common/exposed_tree.py` + `libs/common/safe_resolve.py`, and the section-name + walker target in `libs/infrastructure/readers/tree__reader.py`. None of 111's changes block 112.

No conflicts found in: libs/infrastructure/readers/tree__reader.py (`_walk_filtered` recurses into `chapters/` automatically; default-collapsed sidebar from follow-up 101 keeps the chapter list hidden until the user expands the novel's folder), libs/common/exposed_tree.py (`MAX_FILE_BYTES = 1 MiB` is unchanged — per-chapter files stay well under it), apps/api/routes/novel__route.py (`GET /api/novels` still aggregates by `_meta.json.complete`; the four partially-missing novels will flip to `complete=false` until re-downloaded, which is correct), final_specs/spec.md (no FR pins novel storage layout — the spec describes the downloader pipeline, not on-disk file granularity), findings/dossier.md, interview/qa.md, validation/*, apps/cli/novel_download.py (writer signature unchanged; CLI imports stay byte-aligned).


## Follow-up 113 — 2026-05-24 10:14:28
Source: user_input/follow_ups/113-20260524-101428-split-novels-into-downloaded-and-my-novel.md
Summary: Rename top-level `novels/` → `downloaded_novels/` (scraped baseline corpus) and add new sibling `my_novel/` (original manuscripts authored for AI-short-drama production). Webapp `ExposedTree` now admits three roots; `tree_reader` renders three sections (`AI Videos`, `Downloaded Novels`, `My Novel`). Path-level updates to sandbox allowlist, container DI, CLI downloader, frontend type comment, and three test files. Application/domain layer is path-agnostic (Path injection via DI) and unchanged. The number 112 is occupied by `112-kling-actor-429-retry.md`; the prior splitter follow-up (111) misremembered the rename as "follow-up 112" — corrected to 113 here.

Auto-updated:
- novels/ → downloaded_novels/ (OS-level rename; git will surface as renames once staged). New sibling `my_novel/.gitkeep` placeholder so the empty folder commits.
- projects/ai_video_management/libs/common/safe_resolve.py — `_ALLOWED_TOP_LEVEL = {"ai_videos", "downloaded_novels", "my_novel"}` (was `{"ai_videos", "novels"}`).
- projects/ai_video_management/libs/common/exposed_tree.py — same allowlist update; `novel_dirs()` split into `downloaded_novel_dirs()` + `my_novel_dirs()`; class docstring rewritten to describe the three-root surface.
- projects/ai_video_management/libs/infrastructure/readers/tree__reader.py — `_novels_section()` renamed/refactored to `_downloaded_novels_section()` (pointing at `downloaded_novels/`, retaining the `_meta.json.complete == True` filter and CANONICAL_NOVELS sort); new `_my_novel_section()` walks `my_novel/` without the completeness filter, ordered by lowercase name, reusing `_project_zh_title()` for `README.md` H1 中文 display name. `build()` emits children in order: AI Videos, Downloaded Novels, My Novel.
- projects/ai_video_management/apps/api/container.py — `novels_root` provider renamed to `downloaded_novels_root`; new `my_novel_root` Singleton; `NovelDownloader` + `NovelQuery` rebound to `downloaded_novels_root` (their `novels_root=` param name is preserved — it refers to the abstract "novels root" concept).
- projects/ai_video_management/apps/cli/novel_download.py — `_resolve_novels_root()` walks for `downloaded_novels/`; `NOVELS_ROOT` env-var name kept (backwards-compat). Progress label `novels_root:` → `downloaded_novels_root:`.
- projects/ai_video_management/libs/infrastructure/writers/novel__writer.py — module docstring path strings updated `novels/{slug}/` → `downloaded_novels/{cat}/{slug}/`; references follow-ups 096 + 111 + 113. Behaviour unchanged (writer receives Path via DI).
- projects/ai_video_management/libs/application/queries/novel__query.py — module docstring rewritten to clarify the new wiring (constructor param `novels_root` stays; container now points it at `downloaded_novels/`).
- projects/ai_video_management/apps/ui/src/types.ts — `display_name` comment extended to mention both `downloaded_novels/{category}/{slug}/` and `my_novel/{name}/` usage sites. No code change (frontend reads section names verbatim from the API).
- projects/ai_video_management/tests/test_tree_walker_consumer_walk.py — `test_tree_sections_order` updated to assert the three-section ordering; `test_novels_section_walks_repo_novels_dir` split into `test_downloaded_novels_section_walks_repo_downloaded_novels_dir` + new `test_my_novel_section_walks_repo_my_novel_dir`.
- projects/ai_video_management/tests/test_boot_smoke.py — `test_get_tree_returns_expected_sections` updated to expect three sections; docstring rewritten to track the 003 → 096 → 113 progression.
- projects/ai_video_management/tests/test_api_security_three_shapes.py — `test_get_tree_unguarded` updated to expect three sections.
- specs/development/ai_video_management/user_input/revised_prompt.md — surgical edit to technical-contract item 12 ("EXPOSED_TREE membership"): replaced the stale "single root" wording with "three roots — `ai_videos/**`, `downloaded_novels/**`, `my_novel/**`", noting the 003 → 096 → 113 progression and per-section behaviour (completeness filter on/off; README H1 display name).

Test results: `pytest tests/test_boot_smoke.py tests/test_api_security_three_shapes.py tests/test_tree_walker_consumer_walk.py` — 15 pass, 3 fail. The 3 failures are pre-existing wukong_juexing fixture failures (project deleted from disk earlier; reproduced against pristine working tree pre-113); zero regressions from this follow-up.

No conflicts found in: agent_refs/project/ai_video.md (no path-level reference to `novels/`), agent_refs/project/development.md (project-output rules untouched), CLAUDE.md (only `novels` reference is to the AI-video novel sub_type, unrelated to the top-level folder), apps/api/routes/novel__route.py (`/api/novels` endpoint is concept-named — still serves "downloaded-novel status"), libs/application/dtos/novel__dto.py + libs/application/commands/novel__command.py + libs/application/mappers/novel__mapper.py + libs/domain/value_objects/novel__valueobject.py (path-agnostic), follow-ups 096/101/102/103/104/105/106/107/108/109/110/111/112 (historical record; not retroactively updated). The original `novels/` top-level reference inside follow-up 111's changelog narrative (`forward-compat with in-flight follow-up 112 folder rename`) is preserved verbatim — it was correct at the time even though the rename later slipped to 113.


## Follow-up 114 — 2026-05-24 05:55:07
Source: user_input/follow_ups/114-20260524-055507-phase1-simplicity-refactor.md
Summary: Phase 1 simplicity refactor. Collapsed every aggregate's parallel error hierarchy (deleted `libs/infrastructure/errors/{actor,casting,character_video,downloads,file,frame,media,novel}__error.py` — 8 files; infrastructure now raises domain errors directly). Centralized HTTP error mapping at the FastAPI boundary via `app.exception_handler` registrations in `apps/api/app_factory.py` (one handler per domain error class), removing the per-endpoint try/except gauntlets and the `*_method_not_allowed` shim routes. Moved input validation into `GenerateActorsInputCdto.__post_init__` and `ActorAttrs.__post_init__` so neither Command nor Query has to call `validate_*` explicitly. Deduplicated the `LOOK_OPTIONS` / `ETHNICITY_OPTIONS` / `GENDER_OPTIONS` / `AGE_RANGE_OPTIONS` frozensets between `actor__writer.py` and `actor__valueobject.py` — domain is the single source of truth, infrastructure imports. Deleted the 32-line `libs/domain/entities/actor__entity.py` (a holder with no methods); moved `validate_actor_id` into the valueobject. Replaced `ActorAttrs.to_dict` with `dataclasses.asdict` at 7 call sites in `actor__writer.py`. Dropped `@runtime_checkable` from `ActorRepository`. Fixed the swallowed `OSError` in `app_factory.create_app` (actor dir creation now fails loudly if the filesystem rejects it). Net deletion: ~700 lines across infra-error files + per-endpoint translation blocks + manual input-DTO builders + method-not-allowed shims.

Auto-updated:
- projects/ai_video_management/libs/domain/errors/actor__error.py — added `ActorAlreadyDeletedError`, `ActorDeleteTargetExistsError`, `ActorDeleteFailedError`, `ActorGenerationDirMissingError`, `AssignmentsScanFailedError` (previously infra-only, now domain so infrastructure can raise them directly).
- projects/ai_video_management/libs/domain/errors/media__error.py — added `MediaTargetExistsError`, `MediaMoveFailedError` (same reason).
- projects/ai_video_management/libs/domain/value_objects/actor__valueobject.py — rewritten: `ActorAttrs.__post_init__` calls `self.validate()`; `validate_actor_id` moved in from the deleted entity; `to_dict` removed in favor of `dataclasses.asdict` at call sites.
- projects/ai_video_management/libs/domain/repositories/actor__repository.py — dropped `@runtime_checkable`; corrected `list_actors() -> list[ActorInfo]` (was the lying `list[ActorEntity]`); guarded the `ActorInfo` import under `TYPE_CHECKING` (transitional — Phase 2 will move `ActorInfo` to the domain).
- projects/ai_video_management/libs/domain/entities/actor__entity.py — DELETED (32 lines, no methods).
- projects/ai_video_management/libs/infrastructure/errors/{actor,casting,character_video,downloads,file,frame,media,novel}__error.py — DELETED (8 files). Only `legado_source__error.py` remains: those are internal to the scraper and never reach the route boundary.
- projects/ai_video_management/libs/infrastructure/writers/actor__writer.py — imports domain error classes; raises domain errors directly (replaced `InvalidAttribute` / `ActorNotFound` / `GenerationDirMissing` / `ActorDeleteTargetExists` / `ActorDeleteFailed` with the domain `*Error` counterparts); imports `ETHNICITY_OPTIONS` / `GENDER_OPTIONS` / `AGE_RANGE_OPTIONS` / `LOOK_OPTIONS` from the valueobject instead of redefining; `attrs.to_dict()` → `asdict(attrs)` at 7 call sites; `__all__` trimmed.
- projects/ai_video_management/libs/infrastructure/writers/casting__writer.py — imports domain `InvalidActorIdError` / `InvalidRoleError` / `DramaNotFoundError`; `__all__` trimmed.
- projects/ai_video_management/libs/infrastructure/writers/character_video__writer.py — imports the 12 domain error classes the three sub-writers raise. `CharacterVideoTruncator._validate_character_video_source` and `CharacterViewExtractor._validate_character_video_source` raise `InvalidCharacterVideoPathError` / `CharacterVideoNotFoundError`; `ShotConcatBuilder._validate_shot_md` raises `InvalidShotMdPathError` / `ShotMdNotFoundError` (disambiguating the shared `InvalidPath` / `NotFound` infra classes that previously needed the Command layer to disambiguate by which method was called).
- projects/ai_video_management/libs/infrastructure/writers/downloads__writer.py — imports domain `DownloadsDirMissingError`; `__all__` trimmed.
- projects/ai_video_management/libs/infrastructure/writers/file__writer.py — imports domain `UnsupportedFileExtensionError` / `FileTooLargeError` / `InvalidBodyEncodingError` / `FileNotInSandboxError` / `MissingIfUnmodifiedSinceError` / `StaleWriteError`; raises them directly (the infra `StaleWrite(current_mtime=...)` had an identical `current_mtime` attribute on the domain side, so the global 409 handler reads `exc.current_mtime` unchanged).
- projects/ai_video_management/libs/infrastructure/readers/file__reader.py — same import migration for the read path's 3 error classes.
- projects/ai_video_management/libs/infrastructure/writers/frame__writer.py — imports domain `FfmpegMissingError` / `FrameExtractFailedError` / `InvalidVideoPathError` / `NotVideoError` / `VideoNotFoundError`; `_validate_video_source` raises them directly.
- projects/ai_video_management/libs/infrastructure/writers/media__writer.py — imports the 12 media + casting domain error classes (including the new `MediaTargetExistsError` and `MediaMoveFailedError`). 12 `raise OldName(...)` → `raise NewError(...)` replacements (`AlreadyArchived` → `AlreadyArchivedError`, `MoveFailed` → `MediaMoveFailedError`, `TargetExists` → `MediaTargetExistsError`, etc.).
- projects/ai_video_management/libs/infrastructure/writers/novel__writer.py — imports domain `NovelChapterIndexParseError` / `NovelDownloadFailedError` / `NovelSourceUnreachableError`; raises them directly. (Substring collision repair: the initial replace_all of `DownloadFailed` → `NovelDownloadFailedError` matched inside the import-line `NovelDownloadFailedError`, producing `NovelNovelDownloadFailedErrorError`; fixed back to the intended single name.)
- projects/ai_video_management/libs/application/commands/{actor,casting,character_video,downloads,file,frame,media,novel}__command.py — all rewritten. Removed the `try / except InfraErr / raise DomainErr` translation blocks (infra now raises domain errors directly). Removed the now-unused infra-error imports. Kept the small cross-aggregate / domain logic that was actually doing work: `MediaCommand._refuse_if_actor_assigned` (called from `archive` and `delete`), `ActorCommand.delete`'s `find_assignments_for_actor` (wraps `OSError` in `AssignmentsScanFailedError` — the only remaining boundary translation needed). Validation calls (`attrs.validate`, `validate_batch_count`, `validate_resolution`, `validate_seeds`) deleted from commands — they now run inside the input Cdto's `__post_init__`.
- projects/ai_video_management/libs/application/queries/{actor,casting,file}__query.py — same try/except stripping; validation calls removed; `validate_actor_id` import moved from the deleted entity to the valueobject.
- projects/ai_video_management/libs/application/dtos/actor__dto.py — `GenerateActorsInputCdto.__post_init__` constructs an `ActorAttrs` (which validates) and calls `validate_batch_count` / `validate_resolution` / `validate_seeds`. `GenerateDiverseActorsInputCdto.__post_init__` calls `validate_batch_count` / `validate_resolution`. No Command/Query has to repeat these calls; constructing the Cdto either yields a valid value or raises a domain error.
- projects/ai_video_management/apps/api/app_factory.py — added a `_register_exception_handlers(app)` function that wires `app.add_exception_handler(DomainError, _handler)` for every domain error class the API surfaces. Plain handlers come from a `_PLAIN` table (status code + kind slug + whether to include `message=str(exc)` in the body); special handlers are inline (`StaleWriteError` carries `current_mtime`, `ActorAlreadyAssignedError` carries `actor_id` + `assignments`, `MediaTargetExistsError` / `ActorDeleteTargetExistsError` carry `target`, `DownloadsDirMissingError` carries `path`). A single `StarletteHTTPException` handler catches `status_code == 405` and returns the existing `{"detail": {"kind": "method_not_allowed"}}` body shape (with `Allow` from FastAPI's default) — replacing the per-endpoint `*_method_not_allowed` shim routes. The swallowed `OSError` on `actor_pool().actors_dir().mkdir(...)` was removed; the mkdir now propagates failures.
- projects/ai_video_management/apps/api/routes/_helpers.py — collapsed from 56 lines to 13. `method_not_allowed`, `actor_assigned_409`, `map_move_failure` deleted (the global exception handlers cover the same shapes). Only `file_security_headers` remains (used by `media__route.get_media` and `file__route.get_file`).
- projects/ai_video_management/apps/api/routes/actor__route.py — rewritten. Removed 6 `*_method_not_allowed` shim routes. Removed every `try/except → JSONResponse` block (handlers cover them). Replaced `_generate_input(body)` / `_diverse_input(body)` boilerplate helpers with `GenerateActorsInputCdto(**body.model_dump())` / `GenerateDiverseActorsInputCdto(**body.model_dump())`. Endpoint count and HTTP shapes unchanged.
- projects/ai_video_management/apps/api/routes/casting__route.py — rewritten. Dropped 2 method-not-allowed shims and all try/except.
- projects/ai_video_management/apps/api/routes/character_video__route.py — rewritten. Three routes collapsed to one-liners; dropped all try/except.
- projects/ai_video_management/apps/api/routes/downloads__route.py — rewritten. Dropped method-not-allowed shim + try/except.
- projects/ai_video_management/apps/api/routes/file__route.py — rewritten. Dropped method-not-allowed shim + try/except. `WriteFileInputCdto(rel_path=body.path, ...)` is kept (field names diverge `path` vs `rel_path` — the explicit construction is clearer than introducing a Pydantic alias).
- projects/ai_video_management/apps/api/routes/frame__route.py — rewritten. Dropped method-not-allowed shim + try/except.
- projects/ai_video_management/apps/api/routes/media__route.py — rewritten. Dropped 6 method-not-allowed shims, all try/except, and the route-level pre-check `command._refuse_if_actor_assigned(MediaPath(...))` (moved into `MediaCommand.archive` so the command — not the route — owns the cross-aggregate refusal rule, matching how `MediaCommand.delete` already worked).
- projects/ai_video_management/apps/api/routes/novel__route.py — rewritten. Dropped method-not-allowed shim.
- projects/ai_video_management/libs/application/commands/media__command.py — `MediaCommand.archive` now calls `_refuse_if_actor_assigned` (matching the existing pattern in `delete`); previously the route did the pre-check. `_refuse_if_actor_assigned` catches `InvalidActorIdError` (domain) instead of `InvalidActorId` (infra).

Test results: `pytest tests/` — 19 pass, 5 fail. The 5 failures all reference `ai_videos/wukong_juexing/` which has been deleted from disk; verified pre-existing by stashing this follow-up's changes and re-running (same 5 failures, with 18 passing — 1 fewer than after this follow-up, suggesting an incidental improvement from the cleaner error mapping). Zero regressions from this follow-up.

Phase 2 deferred (explicitly out of scope for 114): splitting `libs/infrastructure/writers/actor__writer.py` (2,431 lines) into `clients/kling__client.py` + archetype valueobject + sidecar file + a slimmed `ActorPool`; retyping `ActorRepository.preview_prompts() -> dict[str, object]` to a real dataclass so the `preview_to_qdto` mapper can drop its isinstance gauntlet; collapsing the mapper layer's pure-boilerplate methods. The `from __future__ import annotations` line at the top of every Python file is also intentionally left untouched (cosmetic-only).

No conflicts found in: final_specs/spec.md (no FR references either error-translation patterns or method-not-allowed routes — the spec describes endpoints and JSON shapes, both unchanged), findings/dossier.md, interview/qa.md, validation/* (the response shapes that validation cared about are byte-identical), agent_refs/project/development.md (§§ 1–6 still apply; the layering rules now read as "domain owns the enum surface; infrastructure raises domain errors directly when no second adapter is planned" — left for a future surgical agent_refs update if/when needed), CLAUDE.md (no change). The 17 follow-up references in narrative comments inside writer/command files (e.g. `Per follow-up 014:`) were left intact; they're institutional history, not behaviour.

## Follow-up 115 — 2026-05-24 11:30:00
Source: user_input/follow_ups/115-20260524-113000-voices-folder-and-prompt-generation.md
Summary: Add a `_voices/` voice-profile asset pool parallel to `_actors/`. Each voice profile is a Chinese-language dubbing prompt the user pastes into an external AI voice model (ElevenLabs / MiniMax / CosyVoice / OpenAI TTS / etc.) — the webapp itself does NOT call any voice-generation API. Voice generation is local text composition; the webapp's contribution is the prompt + an organized library + optional storage of user-supplied .mp3/.wav/.m4a samples (with in-grid playback). Mirrors the actor pool's grid / generator / casting / preview-confirm / archetype-bias UX but explicitly carves out all outbound-HTTP machinery (no Kling / no JWT / no 429 retry / no provider env vars).

Auto-updated:
- specs/development/ai_video_management/user_input/revised_prompt.md — appended follow-up 115 body.
- specs/development/ai_video_management/final_specs/spec.md — Goal updated to mention the two cross-drama asset pools (_actors + _voices). Out of scope: added "AI voice synthesis API calls — explicitly never (follow-up 115)". FR-7 EXPOSED_TREE root 1 extended with .mp3/.wav/.m4a. FR-13 extension allowlist extended with audio + carve-out that audio writes flow ONLY through FR-9v5 (not PUT /api/file). FR-87 cross-references _voices/ as a sibling system folder. NEW section "Voice pool + casting (follow-up 115)" added between Actor pool and Locked-block pill: FR-9v / FR-9v2 / FR-9v3 / FR-9v4 / FR-9v5 / FR-9v6 / FR-9v7 / FR-9v8 endpoint rows, FR-86v closed attribute schema (10 archetypes including the user's three named examples + 7 xianxia/palace siblings), FR-87v / FR-88v / FR-91v / FR-92v UX rows (sidebar / generator modal / grid / detail view), explicit "No external HTTP / no provider machinery" subsection enumerating the actor-side follow-ups (018 / 021 / 024 / 025 / 027 / 073 / 112) that DON'T apply, and the DDD + CQRS layering subsection listing every new file under apps/api/routes/ + libs/{application,domain,infrastructure}/. Stage-6 work-unit table got new row U8 (voice pool) depending on U3 + U6, strictly additive.
- specs/development/ai_video_management/validation/strategy.md — Per-work-unit applicability matrix gained the U8 row (acceptance ✓, bdd ✓, backend_tests ✓ with explicit "NO outbound-HTTP tests", security ✓ for FR-9v5 multipart upload only, e2e ✓ for VoiceView + VoiceGrid + audio playback, a11y ✓ for audio keyboard accessibility). NEW cross-cutting concern #7 captures the load-bearing no-HTTP grep-fail rule.
- specs/development/ai_video_management/validation/security.md — FR-to-check matrix gained 6 voice rows (FR-9v / FR-9v2 / FR-9v3 / FR-9v4 / FR-9v5 / FR-9v6 / FR-86v). NEW carve-out #8 with three sub-sections: SEC-VOICE-LOCAL-COMPOSITION (grep-fail rule covering httpx / requests / urllib / literal https URLs / new clients/voice_*.py files), SEC-VOICE-AUDIO-UPLOAD (extension allowlist + 10 MiB cap + sandbox + symlink-reject + atomic temp+replace + sidecar audio_sample row atomic update + Origin/Host gate + python-multipart CVE tracking), SEC-VOICE-DELETE (refuse-on-assignment mirror of follow-up-043 actor amendment).
- specs/development/ai_video_management/validation/acceptance_criteria.md — Appended U8 section with 9 automated scenarios (U8.1–U8.9) + 1 manual walkthrough (U8.M1) covering FR-9v / FR-9v2 / FR-9v3 / FR-9v4 / FR-9v5 / FR-9v6 / FR-9v7 / FR-9v8 / FR-86v / FR-87v / FR-88v / FR-91v / FR-92v. U8.1 explicitly grep-asserts zero httpx/requests/literal-https in libs/infrastructure/writers/voice__*.py.
- specs/development/ai_video_management/validation/bdd_scenarios.md — Added "AI voice synthesis API calls" to the explicitly-not-scenarios deferred list. NEW Feature 10 (Voice pool) with 6 scenarios (10.1 local-only-composition with socket.socket patch / 10.2 archetype overlay distinct prompts / 10.3 refuse-on-assignment delete / 10.4 audio upload extension+size+symlink gates / 10.5 voice-aware casting upsert preserving actor_id cell / 10.6 voice grid playback affordance with single shared Audio instance + e.stopPropagation()).
- specs/development/ai_video_management/validation/backend_tests.md — Appended Voice pool section listing 7 new pytest modules: test_voice_writer.py / test_voice_chinese_prompt.py / test_voice_no_outbound_http.py (critical severity — the load-bearing grep test) / test_voice_audio_upload.py / test_voice_delete_refuse_on_assign.py / test_casting_voice_column.py / boot smoke extension covering 9 new routes.
- specs/development/ai_video_management/validation/e2e.md — Appended Voice pool section with 2 new Playwright spec files (voice_grid.spec.ts + voice_view.spec.ts) running under both prod-mode and dev-mode, plus 3 new test fixture prerequisites (voice_0001 no-sample / voice_0002 + voice_0002.mp3 / _test_drama assignment).

No conflicts found in: interview/qa.md (early-stage interview from 2026-05-05; not backfilled with voice questions per surgical-patch policy), findings/dossier.md + findings/angle-*.md (research artifacts from stage 3; voice pool is a stage-4+ addition, no upstream conflict), validation/accessibility_and_manual.md (existing A11Y-01..12 + M-01..12 still apply to the chrome surfaces; voice-specific a11y is captured in the U8 row of strategy.md and as U8.M1 in acceptance_criteria.md), projects/ai_video_management/ source code (untouched in this turn — code changes follow once the user requests stage-6 execution against the updated spec). The 9 stage-6 endpoints (FR-9v / FR-9v2 / FR-9v3 / FR-9v4 / FR-9v5 / FR-9v6 / FR-9v7 / FR-9v8) are net-new; no existing route is modified.


## Follow-up 116 — 2026-05-25 23:17:32
Source: user_input/follow_ups/116-20260525-231732-per-block-inline-edit-ai-videos.md
Summary: webapp 的 inline edit prompt 模式从只覆盖第一个 fenced code block 升级到覆盖文件下每一个 fenced code block, 范围限定 ai_videos/ 下的 markdown. 解决: scene 档 (2 prompts) / character 档 (2-6 prompts, 含 dual-state) / actor 档 (2 prompts, face+body) 的非首块 prompt 之前只能开整个文件编辑器, 不符合 just-the-prompt 原则.

Auto-updated:
- projects/ai_video_management/apps/ui/src/lib/promptEdit.ts — 新增 findAllFencedCode / findNthFencedCode / extractNthFencedCode / replaceFencedCodeAt 索引化 API; 保留 findFirst/extractFirst/replaceFirst 老 API 后向兼容 (VoiceView 仍用).
- projects/ai_video_management/apps/ui/src/markdown/renderer.tsx — Renderer 新增 editEnabled / mtimeHttp / onSaved props; 引入 EditPromptContext + bodyToIndex map; CopyableCode 内嵌 ✏ Edit 按钮 + inline textarea + Save/Cancel; 409 stale_write 保留 buffer banner.
- projects/ai_video_management/apps/ui/src/components/Reader.tsx — isMarkdown fallthrough 给 Renderer 透传 editEnabled = path.startsWith(ai_videos/) + mtimeHttp + onSaved (refetch + 通知).
- projects/ai_video_management/apps/ui/src/components/ShotPairView.tsx — ShotPane 内 Renderer 透传新 props (顶部 ✏ Edit 快捷按钮保留作 power-user 入口编辑第一块).
- projects/ai_video_management/apps/ui/src/components/ImageRefView.tsx — 同 ShotPairView 透传新 props.
- projects/ai_video_management/apps/ui/src/components/ActorView.tsx — 大改: parsed.prompt (string|null) → parsed.prompts (ParsedActorPrompt[]); 抽出 ActorPromptCard 子组件持有 per-card 状态; parser parsePrompts + nearestHeadingBefore 用 H1/H2/H3 提取 section title; main view 改为 prompts.map(...) 循环.
- projects/ai_video_management/apps/ui/src/styles.css — 新增 .code-block-actions flex 容器 / .code-block-edit-btn 蓝色 variant / .code-block-save-btn 绿色 variant / .code-block-wrapper-editing 蓝边 / .code-block-textarea 等宽 + 最小高度 240px / .code-block-edit-error 红色 banner.

No conflicts found in: VoiceView (voice md schema 当前单 prompt, replaceFirstFencedCode 仍正确; 多 prompt 演化时按 ActorView 模式上升) / ParseFallback / Editor (全文件 textarea 编辑器, 用于 frontmatter/标题/负向段非 prompt 编辑场景) / api.ts (复用现有 putFile + ApiError) / 后端 routes/file__route.py (PUT contract 未变) / casting / actor 分配 / 删除 / 媒体抽帧 等所有其他功能 (改动仅集中在 renderer + 4 个 view 的 prompt section).

Known follow-up: Reader.tsx 的 SHOT_MD_RE 仍引用  旧路径 (xianxia_new/011 后应为 shots/shot\d+/shot\d+.md), 需单独 follow-up 修复, 否则 shotNN.md 在 isShotMd 分支可能 mismatch.


## Follow-up 117 — 2026-05-31 17:33:58
Source: user_input/follow_ups/117-20260531-173358-prompt-skeleton-plus-ai-dimension-refine.md
Summary: shot 视频 prompt 改为两段式 —— stage-6 自动生成「基础骨架版」(rule #12.4 全字段在、描述性维度只留 stub)，再在 ai_video_management webapp 里逐栏目用 ✨ 推荐 (后端实时调 Anthropic) 细化、智能合并落盘。建议来源 = 后端实时 LLM；范围 = 仅 shot 视频 prompt；SDK = 官方 anthropic；合并 = 空填入/非空追加。

Auto-updated:
- .claude/agent_refs/project/ai_video.md — rule #12.4 加 2026-05-31 amendment：basic skeleton 生成契约 (substantive-at-generation 字段 vs refine-later stub 字段；据此放宽 stage-6 validator；仅 shot 视频 prompt body)。[common surface — 适用所有 ai_video 项目]
- specs/.../final_specs/spec.md — 新增 §「Per-dimension AI prompt refinement (follow-up 117)」FR-96..FR-100 (骨架生成契约 / POST /api/prompt/suggest / 错误映射 / PromptStructuredEditor ✨ 细化 + 智能合并 / 优雅降级)。注意：FR-86..FR-95 已被 actor/voice follow-up 占用，故从 FR-96 起编号。
- specs/.../validation/security.md — 覆盖矩阵加 FR-97/FR-98 → SEC-OUTBOUND-ANTHROPIC；新增 carve-out #9 (第二个 outbound-HTTP 端点 / 只读不写文件 / env key 不入 EXPOSED_TREE / 优雅降级 / 数据 egress 提示)。
- specs/.../validation/acceptance_criteria.md — 覆盖矩阵加 FR-96..FR-100 → U9.*；新增 U9 work unit (5 场景：骨架生成内容校验 / suggest 端点 / 错误路径 / ✨ 组件行为+智能合并 / 优雅降级)。
- projects/ai_video_management/ 源码 (stage-6 执行)：新增 read-only prompt aggregate (anthropic__client + prompt__error/dto/mapper/query + prompt__route + container/app_factory/routes 接线) + 前端 api.ts suggestRefinements + PromptStructuredEditor ✨ RefinePanel + renderer 透传 shotContext/currentPath + styles.css .prompt-refine-*；anthropic>=0.40 入 requirements/pyproject。

No conflicts found in: interview/qa.md (2026-05-05 早期访谈，按 surgical-patch policy 不回填) / findings/dossier.md + angle-*.md (stage-3 研究产物，本功能为 stage-4+ 增量，无上游冲突) / validation/{strategy.md, bdd_scenarios.md, e2e.md, backend_tests.md, accessibility_and_manual.md} (既有断言仍适用；U9 自动化场景已在 acceptance_criteria.md 落点，深化 BDD/e2e 待用户触发 stage-5 重生成) / 现有 routes/endpoints (prompt aggregate 为净新增，未修改任何既有路由) / root pyproject.toml (不镜像 ai_video_management 专属依赖，照现状不动)。


## Follow-up 118 — 2026-05-31 19:42:55
Source: user_input/follow_ups/118-20260531-194255-episode-concat-shots-into-one-mp4.md
Summary: 新增 episode 级「合成本集视频」按钮 — 扫描本集每个 shot 的 renders/ 子文件夹取最新 mp4，按镜头顺序 ffmpeg 拼接成整集 ep{NN}.mp4 放本集文件夹（覆盖既有），无 renders/ mp4 的镜头跳过。扫描范围经用户确认为「仅 renders/ 子文件夹」以避开 2 秒角色合辑 shot{NN}_chars.mp4。

Auto-updated:
- specs/.../user_input/revised_prompt.md — 追加 Follow-up draft 118 块 (User words + What landed)。
- specs/.../final_specs/spec.md — 新增 §「Episode concat (follow-up 118)」FR-101..FR-104 (按钮锚点 / POST /api/concat-episode 选片契约 / ffmpeg concat-filter 输出契约 / 7 个错误映射)。FR-96..FR-100 已被 follow-up 117 占用，故从 FR-101 起编号。
- projects/ai_video_management/ 源码 (stage-6 执行)：新增 write-side episode aggregate — domain/errors/episode__error.py + infrastructure/writers/episode__writer.py (EpisodeConcatBuilder) + application/{dtos,mappers,commands}/episode__* + apps/api/routes/episode__route.py；container (episode_concat_builder Singleton + episode_command Factory) + routes/__init__ + app_factory 错误映射接线。前端 api.ts concatEpisode + Reader.tsx 按钮/handler/isEpisodeShotlist + styles.css .reader-episode-concat-btn。README.md ai_video-specific UX 加一条。tests/test_episode_concat.py 新增 (4 用例, stub ffmpeg)。

No conflicts found in: interview/qa.md + findings/* (stage-2/3 早期产物，本功能为 stage-4+ 净增量) / validation/* (既有断言仍适用；episode aggregate 为净新增端点，未改既有路由；深化 BDD/e2e/security 覆盖待用户触发 stage-5 重生成) / 既有 character_video 角色合辑 (per-shot, trim 2s) 与 frame/media/actor/voice/prompt 等所有其他功能 (episode 拼接为独立 aggregate，未触碰) / root pyproject.toml (无新依赖；ffmpeg 经已有 imageio-ffmpeg 提供)。

## Follow-up 119 — 2026-06-01 14:40:18
Source: user_input/follow_ups/119-20260601-144018-import-route-scene-orientation-plates.md
Summary: DownloadsImporter 支持把场景背景图归位到「朝向 plate 子 folder」(`scenes/{scene}/bg{N}_{方位}_{描述}/`)，按下载文件名里的**方位词**路由。根因：jimeng/即梦下载命名取 prompt `主体:` 行正文 (含方位词、不含完整 plate_id)，旧导入只匹配到 scene 根，朝向图无法归位。

Auto-updated:
- projects/ai_video_management/libs/infrastructure/writers/downloads__writer.py — 新增 `_PLATE_PREFIX` / `_PLATE_NON_DEST` 常量 + `_plate_orientation_token` (取 `bg\d+_` 后第一段=方位) + `_match_scene_plate` (scene 命中后按方位段子串匹配下沉到 plate folder)；`import_drama` 在 `chosen.kind=="scene"` 时调用，kind 记 `scene_plate`；模块 docstring 补述 scene-plate 路由。**只匹配方位段、不匹配描述段** (描述词会作相机走位词散落别朝向文件名→串档)。纯增量，不改 character/shot/scene-根 既有语义；仅当 scene 下存在 `bg\d+_*` 子 folder 时触发。

验证: 实跑 `import_drama("ai_videos/nvdi_tuihun_houhuile")` — 6 张背景 PNG 全部归位 bg1–bg6 + 自动重命名 (复用既有 rename_drama)，moved 全为 `scene_plate`，0 unmatched / 0 error。

No conflicts found in: media__writer (rename 步骤无需改) / 既有 character/shot/scene-根 路由 / spec.md (FR 待用户触发 stage-4 重生成时补登；本条为 stage-6 净增量) / validation/* (既有断言仍适用)。

## Follow-up 120 — 2026-06-02 13:19:16
Source: user_input/follow_ups/120-20260602-131920-downloads-scene-plate-overwrite-on-reimport.md
Summary: re-import 场景朝向图不 work —— 已有 `{plate_id}.png` 的 plate folder 再导入会生成 `{plate}1/{plate}2.png` 编号重复而非覆盖。fix 为 scene-plate 覆盖语义。

根因: `import_drama` move-then-rename 两步; plate folder 已有 `{plate_id}.png` 时新文件 move 进来变 2 个 png → `MediaRenamer._plan_folder` 多文件分支编号 (`{plate}1/2.png`), 不覆盖 (Windows rename 到已存在目标亦失败) → 累积重复。

Auto-updated:
- projects/ai_video_management/libs/infrastructure/writers/downloads__writer.py — 新增 `_clear_folder_media(folder)` (删顶层 media, 保留子目录/.md/非media/symlink); `import_drama` 在 `kind=="scene_plate"` 时 move 前先清空 plate folder 旧图+编号 junk (覆盖语义) → 之后单文件 rename 产出干净 `{plate_id}.png`; 通用同名 `dst` 由「报 target_exists 跳过」改为「unlink 覆盖」; docstring 补述。仅对 scene_plate 清空, 不动 character/scene-根/shot-renders 多文件共存。
- projects/ai_video_management/tests/test_downloads_import_shots.py — 新增 `test_scene_plate_routes_by_orientation_token` (补 follow-up 015 方位段路由回归, 此前无测试) + `test_scene_plate_reimport_overwrites_and_clears_numbered` (覆盖+清编号+.md 存活); pytest 6 passed。

验证: 实跑 `import_drama("ai_videos/nvdi_tuihun_houhuile")` —— 6 张新图归位 bg1-bg6, 旧 `{plate}1/2.png` junk 清除, 每 folder 恰 1 张 `{plate_id}.png`=新图, 0 unmatched/0 error。

No conflicts found in: media__writer (renamer 未改, scene_plate 清空后只剩单文件故不触发其多文件编号); character/scene-根/shot-renders 路由 (clear 仅 scene_plate); spec.md/validation/* (stage-6 行为修正, 净增量); 导入路由方位段逻辑 (follow-up 015 未动)。

## Follow-up 121 — 2026-06-07 06:03:22
Source: user_input/follow_ups/121-20260607-060322-prompt-edit-default-raw-text.md
Summary: 每个 prompt 给一个可直接改文字的 edit mode。现状已有 per-block ✏ Edit + raw/结构化双模式, 但默认进结构化表单; 改为默认 raw 文本编辑。

根因/现状: `ai_videos/` 下每个 ```text``` prompt 块右上角已有 ✏ Edit (renderer.tsx CopyableCode, editEnabled=path.startsWith("ai_videos/")) → 打开 PromptStructuredEditor (已含 📝 原文 raw textarea + 🪜 结构化表单 + 切换)。但 shot prompt 有可解析字段时默认进结构化表单, 非「直接改文字」。

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/PromptStructuredEditor.tsx — 默认 `mode` 由 `initialParsed.fields.length>0 ? "structured" : "raw"` 改为恒 `"raw"`: 点 ✏ Edit 立即显示该 prompt 的可编辑文本框, 直接改字即存; 🪜 结构化逐字段表单仍可一键切回。
- projects/ai_video_management/apps/ui/src/markdown/renderer.tsx — 编辑提示文案改为「点它直接编辑该 prompt 的文字 (默认原文文本框, 改完即存; 也可切结构化表单)」。

机制 (已存在未改): raw textarea 编辑整块 body → 保存走既有 `replaceFencedCodeAt` + `putFile(..., ifUnmodifiedSince=mtimeHttp)` 单块替换 + 409 并发守卫, 不影响文件其他段落。

验证: `tsc --noEmit` 通过 (改动为字面量+注释+文案); 无 UI 测试断言旧默认; editEnabled 对 ai_videos/ 全开 → nvdi 所有 shot/scene prompt 均有此 edit mode (点 Edit 即可直接改文字)。

No conflicts found in: 保存机制/并发守卫 (复用未改); 结构化表单 (保留为可切换模式); 全文 Editor (✎ Edit 全文编辑器, 与本 per-block 编辑并存未动)。

## Follow-up 122 — 2026-06-07 06:16:39
Source: user_input/follow_ups/122-20260607-061639-edit-button-hidden-crlf-blockindex.md
Summary: md page 上 prompt 的 ✏ Edit 按钮根本不显示 (非 121 默认模式问题, 是按钮被隐藏)。根因: CRLF 行尾致 blockIndex 匹配失败。

根因: `CopyableCode.canEdit = editEnabled && blockIndex>=0 && mtimeHttp!==undefined`; `bodyToIndex` key 由源文件块体 (含 `\r\n`) 构造, 但 ReactMarkdown 渲染块体被规范化为 `\n` (LF), `trimmedBody` 是 LF → key 不匹配 → blockIndex=−1 → 按钮静默隐藏。nvdi 全部 .md 是 CRLF (本会话早先 Python `open(...,"w")` 写文件把 LF→CRLF; 仓库标准 LF, feng_shou_lu 即 LF)。

Auto-updated:
- ai_videos/nvdi_tuihun_houhuile/**/*.md (35 文件) — CRLF→LF (二进制 `\r\n`→`\n`), 块匹配立即对上 → 按钮出现 (无需 rebuild, 刷新页面即可)。
- projects/ai_video_management/apps/ui/src/markdown/renderer.tsx — `bodyToIndex` key + `trimmedBody` 均先 `.replace(/\r\n/g,"\n")` 再 trim, 即使源是 CRLF 也匹配 (防呆, 需 rebuild 生效)。

过程教训: Python 批改 ai_videos/ 下 .md 须保留 LF (`open(f,"wb")` 二进制写 或 `newline="\n"`, 勿默认 text 模式)。mozun_chongsheng 亦 CRLF (非本会话所致), 代码防呆对其也生效 (待 rebuild); 数据层 LF 转换本轮仅 nvdi。

验证: nvdi .md 残留 CRLF=0; tsc --noEmit 通过。

No conflicts found in: 121 默认 raw 模式 (本轮是按钮可见性的不同 bug); 保存机制; 其他项目内容。

## Follow-up 123 — 2026-06-13 17:03:59
Source: user_input/follow_ups/123-20260613-170359-perf-check-downloaded-mp4-and-score.md
Summary: 表演评分面板新增「让 Claude 检查已下载 MP4 并打分」按钮——定位 perf 条目 renders/ 下的成片，0 个/多个报错，恰好 1 个时组装 copy-paste prompt 让 Claude 抽帧打分。

Auto-updated (stage-6 generated outputs under projects/ai_video_management/):
- libs/infrastructure/readers/perf_check__reader.py — 新增 PerfCheckPromptReader：扫描 `_performances/<情绪>/perf_NNNN/renders/` 直接 .mp4 子文件，0→no_mp4 / >1→multiple_mp4 / 1→组装 prompt（含 ffmpeg 抽帧 + curl POST /api/perf-score who=Claude）。
- libs/application/queries/perf_check__query.py — 新增 PerfCheckPromptQuery（读侧，跳过 domain 层，与 shot_regen 同构）。
- apps/api/routes/perf_check__route.py — 新增 POST /api/perf-check-prompt（body {path}）。
- apps/api/container.py — perf_check_reader Singleton + perf_check_query Factory + 两条 import。
- apps/api/routes/__init__.py — 注册 _perf_check_router。
- apps/ui/src/api.ts — perfCheckPrompt() + PerfCheckPromptResult 接口。
- apps/ui/src/components/PerfScorePanel.tsx — 「🎬 让 Claude 检查 MP4 并打分」按钮 + handler/状态 + 只读 prompt 框 + 📋 复制（浅色主题真实变量）。

验证: python 导入 routes ok（/api/perf-check-prompt 已挂载）; tsc --noEmit 通过; reader 四分支冒烟（0/1/多/非法路径）全部正确。

No conflicts found in (downstream walk): interview/qa.md, findings/, final_specs/spec.md, validation/* — 表演库 / perf-score / shot-regen 子系统本就未进入 spec.md 与 validation 覆盖（这些 UI 微特性历来直接落代码），故无既有章节可作外科补丁；不在本轮 retro-spec 整个表演库（属 wholesale 反模式）。仅持久化 follow-up 草案 + 本 changelog + 代码。

## Follow-up 124 — 2026-06-13 18:38:59
Source: user_input/follow_ups/124-20260613-183859-actor-prompt-only-mode-and-downloads-import.md
Summary: 演员生成新增「只生成 prompt（默认）」模式——不调用 Kling，落地 actor 文件夹+sidecar，prompt 以 idNNNN[f|b] tag 打头；新增「📥 导入演员」一键扫 Downloads 按 tag 归位 face/body 图。

Auto-updated (stage-6 generated outputs under projects/ai_video_management/):
- libs/infrastructure/writers/actor__writer.py — 新增 ActorPool.create_prompts_batch（只写 tagged-prompt sidecar，无 Kling）；_reap_incomplete_folders 跳过含 sidecar 的待导入文件夹；_build_sidecar 加 pending_import；新增 _ACTOR_IMPORT_TAG + _actor_import_tag()。
- libs/infrastructure/writers/downloads__writer.py — 新增 DownloadsImporter.import_actors（镜像 import_performances，按 idNNNN[f|b] tag 路由，下载图经 _reencode_to_jpeg 转 JPEG 归位 face/body；无 sidecar 回填——body jpg 凭文件名后缀被 _find_actor_body_jpg 发现）+ _collect_actor_folders/_reencode_to_jpeg 辅助。
- libs/application/commands/actor__command.py — 新增 ActorCommand.create_prompts。
- libs/application/commands/downloads__command.py — DownloadsCommand.import_drama 增加 drama_name=="_actors" → import_actors 分流（与 _performances 同构；未新增 command 方法/路由）。
- libs/domain/repositories/actor__repository.py — 协议补 create_prompts_batch。
- apps/api/routes/actor__route.py — 新增 POST /api/actors/create-prompts。
- apps/ui/src/api.ts — createActorPrompts() + ActorPromptSlot/CreateActorPromptsResult 类型（导入复用既有 importFromDownloads）。
- apps/ui/src/components/ActorPoolGenerator.tsx — 模式切换（prompt-only 默认）+ 创建后的 prompt 面板（每 actor id + face/body 复制按钮）。
- apps/ui/src/components/Sidebar.tsx — actors 根新增「📥 导入演员」常驻按钮（复用 onRenameClick → importFromDownloads("ai_videos/_actors")）。
- tests/test_actor_prompt_only_roundtrip.py — 新增 create_prompts_batch → import_actors 往返测试 + 未匹配归 _not_matched。

判断点: 导入 tag 用 idNNNN[f|b]（ASCII + 显式 f/b）而非裸 0009，避免与文件名时间戳冲突并区分 face/body（沿用 perf 库 演NNNN tag 的防冲突教训）。

No conflicts found in (downstream walk): interview/qa.md, findings/, final_specs/spec.md, validation/* — 演员池生成器/出图历来直接落代码，未进入 spec.md 与 validation 覆盖，故无既有章节可作外科补丁；不在本轮 retro-spec 整个演员子系统（wholesale 反模式）。仅持久化 follow-up 草案 + 本 changelog + 代码。

## Follow-up 125 — 2026-06-16 10:00:00
Source: user_input/follow_ups/125-20260616-100000-bilingual-subtitle-burn.md
Summary: 双语 subtitles.md（中文||英文）+ 烧字幕三语言模式（zh/en/both）。
Auto-updated:
- libs/domain/value_objects/subtitle__valueobject.py — SubtitleCue 加 zh/en；parse 按 || 切双语；cues_to_ass(cues, lang) 三模式（ZH/EN 双 style，both 中上英下）；`|` 移出时间分隔符
- libs/domain/errors/subtitle__error.py — 新增 InvalidSubtitleLangError
- libs/infrastructure/writers/subtitle__writer.py — burn(rel, lang) 输出 *_subtitled_{zh|en|zhen}.mp4、lang 校验、按 lang 空文本→EmptySubtitles；scaffold 双语模板 + 从 ## 台词配音 取词
- libs/application/{dtos,mappers,commands}/subtitle__* — 透传 lang
- apps/api/routes/subtitle__route.py — BurnSubtitlesBody{path, lang}
- apps/api/app_factory.py — 注册 invalid_subtitle_lang(400)
- apps/ui/src/api.ts — burnSubtitles(path, lang); SubtitleLang 类型
- apps/ui/src/components/SiblingMedia.tsx — 单按钮→「💬中文/💬EN/💬中英」三按钮
- tests/test_subtitle_burn.py — 双语解析 + 三模式烧录 + 非法 lang + en-only 空校验
- README.md — 双语字幕烧录 UX 段
Tests: test_subtitle_burn.py 14 passed。全量 5 个失败均为既有(wukong_juexing 缺数据 + PUT-file 安全)，与本改动无关（已 stash 验证 HEAD 同样失败）。

## Follow-up 126 — 2026-06-16 11:00:00
Source: user_input/follow_ups/126-20260616-110000-subtitle-margins-naming-episode-lang.md
Summary: 字幕边距上移+左右加宽；烧字幕输出改 shot{NN}_{zh|en|zhen}.mp4（shot 文件夹根）；按语言合成整集（original/zh/en/both，最多 4 版本 ep{NN}[_suffix].mp4）。
Auto-updated:
- libs/domain/value_objects/subtitle__valueobject.py — MarginV 80→170(solo)/250-170(both 中上英下)、MarginL/R 60→120
- libs/infrastructure/writers/subtitle__writer.py — burn 输出 shot{NN}_{suffix}.mp4 于 shot 文件夹根（原 {stem}_subtitled_*）
- libs/infrastructure/writers/episode__writer.py — build(rel, lang) 按语言选 clip（original=renders 最新 / zh|en|both=shot{NN}_{suffix}.mp4）、输出 ep{NN}[_suffix].mp4、缺源跳过；EpisodeConcatResult.lang
- libs/application/{dtos,mappers,commands}/episode__* — 透传 lang；apps/api/routes/episode__route.py — ConcatEpisodeBody.lang
- apps/ui/src/api.ts — concatEpisode(path, lang)+EpisodeLang；burn 输出名变更已兼容
- apps/ui/src/components/Reader.tsx — 合成本集 4 语言按钮（原片/中文/EN/中英）
- tests/test_subtitle_burn.py — 输出命名断言更新；tests/test_episode_concat.py — 新增按语言合成 + both 命名测试
- .claude/agent_refs/project/ai_video.md rule 11c + README.md — 命名/边距/按语言合成 文档
Tests: test_subtitle_burn + test_episode_concat 20 passed；e2e 真机验证 burn→shot01_zh.mp4 / concat zh→ep01_zh.mp4 通过（artifacts 已清）。

## Follow-up 127 — 2026-06-16 12:00:00
Source: user_input/follow_ups/127-20260616-120000-subtitle-wrap-margins-os.md
Summary: 字幕长行溢出根因=WrapStyle 不换行→改自动折行（中≤13/英≤32 均分多行）+ WrapStyle 0；字号 72/52→64/46；both 合成单块防重叠；确认内心独白进字幕。
Auto-updated:
- libs/domain/value_objects/subtitle__valueobject.py — _wrap() 均分折行（CJK 硬切/拉丁按空格）；cues_to_ass 渲染层折行；WrapStyle 2→0；ZH 64/EN 46；both=单底部锚定块(中上英下)；删除 stacked 双 MarginV 常量
- tests/test_subtitle_burn.py — 新增长行折行 + 短行不折 + both 单块测试；both 旧"两事件"断言更新
- .claude/agent_refs/project/ai_video.md rule 11c — 自动换行/字号/both 单块/内心独白进字幕 文档
Tests: test_subtitle_burn + test_episode_concat 22 passed；e2e 校验 shot05 长台词折行(中≤13、英按空格)、both 单块不重叠。wushen EP1 14 文件全部含内心独白行(已校验)。

## Follow-up 128 — 2026-06-16 13:00:00
Source: user_input/follow_ups/128-20260616-130000-rename-skip-episode-final-cuts.md
Summary: 导入/重命名 button 的 rename pass 会递归遍历 episodes/ 把剧集成片 ep{NN}_{lang}.mp4 误改名为 ep01{i}.mp4（ep1_zh.mp4→ep012.mp4）。修复：rename_drama 永久排除整个 episodes/ 子树（renders/ 本就已排除，成片名得以保留），只规范化 characters/、scenes/ 及其 bg* plate 文件夹。

Auto-updated:
- libs/infrastructure/writers/media__writer.py — 新增 EPISODES_DIR_NAME 常量；rename_drama 的 excluded 集合无条件并入 episodes/，两处调用方（导入 button + 独立 rename button）均受益
- tests/test_downloads_import_shots.py — 新增 test_rename_pass_preserves_episode_final_cuts 回归测试（ep01_zh/ep01_en.mp4 不被改名）

No conflicts found in: interview/qa.md, findings/, final_specs/spec.md, validation/*

## Follow-up 129 — 2026-06-17 11:00:00（一键复制本集所有视频 prompt）
Source: user_input/follow_ups/129-20260617-110000-copy-all-video-prompts-button.md
Summary: episode 工具栏新增「📋 复制全部视频 prompt」按钮——一键把本集每个 shot 的【视频 prompt】块（only 视频 prompt、不含台词配音）按 shot 顺序拼接复制到剪贴板。纯前端、无新后端端点。

Auto-updated:
- apps/ui/src/lib/videoPrompts.ts（新）：extractVideoPromptBody（按前置 ## 标题分类取 video 块）/ episodeDirOf / shotMdPathsInEpisode。
- apps/ui/src/components/Reader.tsx：isEpisodeFile 工具栏加按钮 + onCopyAllVideoPromptsClick（从 knownPaths 过滤本集 shots→逐个 GET /api/file→提取 video 块→空行拼接→clipboard→toast 复制/跳过数）+ copyingPrompts state。
- apps/ui/src/styles.css：.reader-copy-prompts-btn（镜像 .reader-episode-concat-btn）。
- test/videoPrompts.test.ts（新·7 例）。
- README.md：新增「📋 复制全部视频 prompt」feature 条目（ShotPairView/ShotlistTableView 章节区）。

校验：tsc --noEmit 通过；vitest 全绿（旧 30 + 新 7 = 37）。只取 视频 prompt、显式排除 台词配音（测试覆盖）。

## Follow-up 130 — 2026-06-18 09:30:00（Sidebar 中文 display_name：drama + scene）
Source: user_input/follow_ups/130-20260618-093000-sidebar-zh-display-name.md
Auto-updated:
- libs/infrastructure/readers/tree__reader.py：新增 `_h1_zh`（《…》/（…）/·后段/整段 H1 提取）；`_project_zh_title` 扩展为 README《》→`1_立项/concept.md` H1（drama→武神觉醒）；`_sidecar_zh_label` 加 scene 分支（`parent=='scenes'` 读 `{name}.md` 的 `（中文）`→镇北王府正厅），scope 限定避免误改 character。
- tests/test_tree_display_name_zh.py（新·5 例，全过）。
- README.md：加「中文 display_name in sidebar」feature 条目。
校验：功能验证 wushen_juexing→武神觉醒、zhenbei_wangfu_zhengting→镇北王府正厅；新 5 测全过；前端 Sidebar 已用 display_name 无需改。
注：tests/test_tree_walker_consumer_walk.py::…wukong 失败为**既有 stale fixture**（项目已由 wukong_juexing 改名 wushen_juexing），与本改动无关。

## Follow-up 131 — 2026-06-18 11:00:00（分阶段结构破坏 assign/导入——drama_layout 解析器修复）
Source: user_input/follow_ups/131-20260618-110000-drama-layout-staged-paths.md
根因：staged 结构把 casting.md/characters/scenes→2_世界观人设/、episodes→4_剧本/；多处硬编码旧根路径，assign 断在前端 isCasting 正则不配新位置（CastingView 不渲染）+ 后端 writer 写错位置。
Auto-updated:
- 新增 libs/common/drama_layout.py（casting_md/characters_dir/scenes_dir/episodes_dir，根/stage 双兼容）。
- 后端接入：casting__writer、downloads__writer、sub_type_lookup、bgm_reference__reader、character_video__writer。
- 前端：Reader isCasting/isEpisodeFile 正则放开 stage 段；dramas.ts +findAssetDir（characters/scenes 根或 2_世界观人设/ 下找）。
- tests/test_drama_layout.py（5 例全过）。
校验：wushen(staged)/nvdi(root) 解析正确；tsc 干净；casting/character_video/downloads/tree 测试过。既有 stale wukong fixture 失败与本修复无关。

## Follow-up 132 — 2026-06-21 18:00:50
Source: user_input/follow_ups/132-20260621-180050-extract-last-frame-button.md
Summary: webapp 加「⏮ 生成末帧」按钮——一键 ffmpeg 截 shot 成片末帧成 PNG，作下一承接镜首帧（配合 ai_video.md 2026-06-21 跨镜首帧承接）。

Auto-updated:
- libs/infrastructure/writers/frame__writer.py — 新增 LastFrameResult + FrameExtractor.extract_last_frame（-sseof -3 + -update 1 取末帧）+ _shot_folder（落最近 shotNN 根）。
- libs/application/dtos/frame__dto.py — 新增 ExtractLastFrameResultCdto（{src,out}）。
- libs/application/mappers/frame__mapper.py — 新增 last_frame_to_cdto。
- libs/application/commands/frame__command.py — 新增 FrameCommand.extract_last_frame。
- apps/api/routes/frame__route.py — 新增 POST /api/extract-last-frame（复用 ExtractFramesBody；container 无需改、frame_command 已 wired；复用既有 frame 错误 handler）。
- apps/ui/src/api.ts — 新增 extractLastFrame + ExtractLastFrameResult。
- apps/ui/src/components/SiblingMedia.tsx — 新增 ⏮ 生成末帧 按钮（gated isShotVideoPath）+ state/handler/prop 三处 MediaTile wiring。
- tests/test_frame_last_frame.py — 新增 5 例（_shot_folder 分支 + 真 ffmpeg 截帧落 shot 根 + 校验错误路径）。
- README — 加「生成末帧」按钮说明。

校验: pytest 26 绿（boot smoke + scene_plate + intro_card + 本测试）；apps/ui tsc -b 干净。
No conflicts found in: 既有 frame extract / intro_card burn / 其余路由。

## Follow-up 133 — 2026-06-21 19:02:00
Source: user_input/follow_ups/133-20260621-190200-concat-seam-destutter.md
Summary: 整集 concat 时自动抹平承接镜接缝的 ~0.2s 重复定格帧卡顿（freezedetect 检测 + 裁头部静止段），硬切镜不动。

Auto-updated:
- libs/infrastructure/writers/episode__writer.py — 新增 _is_continuity_shot（读 衔接: 行·先判硬切）+ _detect_head_freeze + _parse_head_freeze（freezedetect 头部静止检测）+ _ffmpeg_exe；build() 对每个承接镜(i>0)算 head_trims、_ffmpeg_concat 在 filter 里 trim/atrim 裁头；ShotClip 加 trimmed_s。
- libs/application/dtos/episode__dto.py — EpisodeShotUsedCdto 加 trimmed_s。
- libs/application/mappers/episode__mapper.py — 透传 trimmed_s。
- apps/ui/src/api.ts — EpisodeShotUsed 加 trimmed_s。
- apps/ui/src/components/Reader.tsx — concat toast 加「抹平 N 处承接接缝」。
- tests/test_episode_concat.py — fake_concat 签名更新；+8 例（_parse_head_freeze 4 确定性 + 真 ffmpeg static-head 检测 + 承接裁/硬切不裁 build + _is_continuity_shot 硬切优先）。
- README — 合成本集视频 bullet 加承接接缝抹平说明。

修复（本次发现的真 bug）: 硬切文案「硬切（独立首帧·无承接帧）」含子串「承接」，_is_continuity_shot 必须先判「硬切」再判「承接」，否则所有硬切镜被误判为承接 → 会误裁。已由 test_is_continuity_shot 覆盖。
校验: pytest 47 绿；apps/ui tsc -b 干净。
No conflicts found in: 既有 concat 选片/排序/跳过/输出命名（原有 7 例全过）、frame/intro/subtitle 路径。

## Follow-up 134 — 2026-06-21 19:20:00
Source: 用户「把上限调整到1s吧」（承接接缝抹平裁帧上限）。
Summary: 承接接缝 head-freeze 裁帧上限 `_SEAM_MAX_TRIM_S` 0.6s → 1.0s（个别承接镜首帧静止段较长、0.6s 裁不净）。
Auto-updated:
- libs/infrastructure/writers/episode__writer.py — _SEAM_MAX_TRIM_S 0.6→1.0。
- tests/test_episode_concat.py — test_parse_head_freeze_caps_long_freeze 改断言 cap=1.0。
- README + ai_video.md (F) — capped 0.6s → 1s。
校验: test_episode_concat.py 14 绿。

## Follow-up 134 — 2026-06-22 00:05:30
Source: user_input/follow_ups/134-20260622-000530-seam-min-trim-duplicate-frame.md
Summary: 承接接缝残留 ~1 帧 micro-stutter（结构性重复帧 freezedetect 漏检）→ concat 承接镜 head_trim 保底裁 0.08s。

Auto-updated:
- libs/infrastructure/writers/episode__writer.py — 新增 _SEAM_MIN_HEAD_TRIM_S=0.08；build() 承接镜 head_trim=max(detected_freeze, min)，保底去结构性重复帧；docstring 注根因。
- tests/test_episode_concat.py — +test_build_承接_min_trims_structural_duplicate_when_no_freeze（detector stub=0 → 承接 trimmed_s==min、硬切/首镜=0）。

校验: pytest 22 绿（episode 15 + boot smoke）。
说明: 纯 concat/button 端、零 prompt 改动。残留速度突变型 hitch 留待 escalation（承接 seam 短 crossfade ~0.12s，未做）。
No conflicts found in: 既有 freeze-trim / 选片 / 硬切不裁 逻辑。

## Follow-up 135 — 2026-06-22 00:15:00
Source: user_input/follow_ups/135-20260622-001500-seam-crossfade.md
Summary: 承接 seam 残留速度突变 hitch → concat 加短 crossfade(~0.12s)；硬切 seam 仍硬切。

Auto-updated:
- libs/infrastructure/writers/episode__writer.py — `_ffmpeg_concat` 重写为左折叠：xfade/acrossfade 在承接 seam、concat=n=2 在硬切 seam；新增 `_SEAM_XFADE_S=0.12`、`_probe_duration`、`_CLIP_DURATION_RE`；audio-less 镜各自 anullsrc 静音轨（修原 ≥2 无音轨镜潜在双消费 filtergraph bug）；build() 计算并传 continuity 列表；docstring 更新。
- tests/test_episode_concat.py — fake_concat 签名 +continuity；+test_real_concat_xfade_at_承接_and_cut_at_硬切（真 ffmpeg 跑 xfade+concat 混合 filtergraph、3 无音轨 clip、产物合法 + 时长缩短 + 承接裁/硬切不裁）。
- README — 合成本集视频 bullet 加 xfade 折叠/anullsrc 说明。

校验: pytest 31 绿（episode 16 + boot smoke + frame_last_frame）。零 prompt 改动。
说明: 与 follow-up 134 保底裁叠加——先裁重复帧/hold（去定格卡顿），再 xfade（抹速度差）。
No conflicts found in: 选片/排序/跳过/输出命名/lang 变体（原 7 例全过）。

## Follow-up 135b — 2026-06-22 · 修 xfade 真机失败（timebase 不匹配）
来源: 用户实测「合成本集视频失败」。
根因: xfade 输出微秒 timebase(1/1000000)，但 normalize 后的 clip 是 1/30；**连续承接 seam（xfade→xfade）** 时第 2 个 xfade 的累加器(AVTB) 与下一 clip(1/30) timebase 不匹配 → ffmpeg `timebase do not match` 报错。先前集成测试只有 xfade→concat（concat 对 tb 宽容），漏掉 xfade→xfade。
修法: 每个 clip 视频链尾加 `settb=AVTB`，把所有输入与 xfade 输出统一到同一 timebase。
校验: 真跑 EP1 实拍 renders concat（zh + original 都 OK，12 镜 60s、承接镜裁 0.08 + xfade）；新增 `test_real_concat_consecutive_承接_xfades`（两连续承接→xfade→xfade 跑通）。pytest 32 绿。

## Follow-up 135c — 2026-06-22 · 修「concat 少了很多内容」（xfade offset 用错时长）
来源: 用户「为什么这次 concat 起来的视频少了很多内容」（EP1 ~129s 实际只出 60s）。
根因: xfade 的 `offset` 用了 `_probe_duration` 的**容器 Duration**，而容器时长取的是**更长的音轨**长度（实拍 render 音>视）。视频时间线被高估 → 第 1 个承接 seam 的 xfade offset 落到累加视频的真实末尾**之后** → xfade 只输出第一路、丢弃其后全部 → 输出截到 ~60s（shot06–12 全丢）。合成里的硬切 concat 对此宽容、故只在 xfade 暴露。
修法: ① `_probe_duration` 改测**视频流时长**（`-map 0:v:0 -c copy -f null -` 取末尾 `time=`，demux 不解码、快），不再用容器 Duration；② xfade offset 减一帧 epsilon，确保转场严格落在累加流内。
校验: 真跑 EP1 实拍 → zh + original 均 **127.4s 全 12 镜**（不再 60s）；新增回归测试 `test_real_concat_preserves_length_when_audio_longer_than_video`（音>视的 clip + 双连续承接 xfade，断言不被截断）——旧合成测试用纯视频 testsrc（容器==视频）复现不出此 bug。pytest 全绿（episode 18 + boot/frame/intro）。

## Follow-up 136 — 2026-06-22 · 撤销承接 seam 交叉淡化，回到干净 butt-join
来源: user_input/follow_ups/136-20260622-003000-revert-seam-crossfade.md（用户「效果不行，两个shot中间有一瞬间图片的转换，明显不契合」）。
根因: follow-up 135 的 xfade 把承接 seam 两帧 dissolve，但保底裁帧后两帧已不再相同，溶解被肉眼读成"一瞬间图片切换"，比顿挫更出戏。交叉淡化是错的工具——承接要的是去重复帧后的干净连续切。

Auto-updated:
- libs/infrastructure/writers/episode__writer.py — `_ffmpeg_concat` 去掉 xfade 左折叠，改回单次 `concat=n=N:v=1:a=1`；删 `continuity` 形参与 `_SEAM_XFADE_S` 常量、改注释；build() 不再计算/传 continuity。保留 134 保底裁 + audio-less anullsrc + `_probe_duration` 测视频流时长（修「少了很多内容」）。
- tests/test_episode_concat.py — fake_concat 签名去掉 continuity；两个 xfade 命名的真 ffmpeg 集成测试改名/改 docstring 为 butt-join 语义（仍校验连续承接产物合法 + 音>视不截断）。

校验: 真跑 EP1（wushen_juexing）zh + original 均 129.4s 全 12 镜（撤前 bug 截到 60s）。pytest 25 绿（episode + boot smoke）。零 prompt 改动。
No conflicts found in: 选片/排序/跳过/输出命名/lang 变体/首尾帧承接裁帧（保留）。

## Follow-up 137 — 2026-06-22 · 承接接缝两侧裁速度坡道（消 0.2s 卡顿）
来源: user_input/follow_ups/137-20260622-010000-seam-trim-both-sides-velocity-ramp.md（用户「还是有一瞬间的卡顿估计0.2秒左右」）。
根因: butt-join 去掉重复帧后仍卡顿——卡顿是**两侧速度坡道**（i2v 出镜减速收束到末帧、入镜从该静止帧加速），帧在慢变非定格，-55dB freezedetect 漏检；且原先只裁入镜单侧。松阈值实测：入镜头慢帧 0.13–0.22s、出镜尾慢帧 0.12–0.20s。

Auto-updated:
- libs/infrastructure/writers/episode__writer.py — 承接接缝两侧裁：入镜头部 freezedetect(-45dB)+floor、出镜尾部固定 0.15 裁（尾部碎片化检测会过裁故确定性裁）。常量 noise -55→-45dB、`_SEAM_MIN_HEAD_TRIM_S(0.08)`→`_SEAM_MIN_EDGE_TRIM_S(0.15)`、`_HEAD_EPS`→`_EDGE_EPS`；删除短暂加过的 tail-freeze 检测助手（碎片化不可靠）。build() 计算 head_trims+tail_trims；`_ffmpeg_concat` +tail_trims，每 clip `trim=start=H:end=(dur-T)`、eff/anullsrc 同步。
- tests/test_episode_concat.py — fake_concat +tail_trims；承接 trim 断言改为"前驱尾部也裁 _SEAM_MIN_EDGE_TRIM_S"；import 常量改名。
- README — 承接接缝 bullet 改为"两侧裁速度坡道"，去 xfade 残留描述。

校验: 真跑 EP1（wushen_juexing）zh + original 均 127.6s 全 12 镜；承接镜 06/07/11/12 头部裁、前驱 05/10 拿 0.15 尾裁——两侧都裁实锤。pytest 25 绿。零 prompt 改动。是否真消感知卡顿待用户肉眼确认。
No conflicts found in: 选片/排序/跳过/输出命名/lang 变体/视频流时长探测（保留）。

## Follow-up 138 — 2026-06-22 · 合成帧率跟随源（消 24→30 pulldown judder）
来源: user_input/follow_ups/138-20260622-013000-concat-match-source-fps-no-pulldown-judder.md（用户「还是不顺」）。
根因: 前三轮只动接缝但始终不顺——真因是合成把 ~24fps（VFR）源硬转 30fps，4:5 pulldown 每 5 帧复制 1 帧，mpdecimate 实测 30fps 输出 ~30% 是复制帧＝全片 judder，与接缝无关。

Auto-updated:
- libs/infrastructure/writers/episode__writer.py — 输出帧率改为跟随源：新增 `_target_fps`(中位+snap+回落)/`_probe_fps`(解析 `ffmpeg -i` "NN fps")/`_snap_fps`(取最近标准帧率、容差 1.5 内才 snap)。常量 `_CONCAT_TARGET_FPS=30`→`_CONCAT_FALLBACK_FPS=30`+`_STANDARD_FPS=(24,25,30,50,60)`+`_FPS_SNAP_TOL=1.5`+`_FPS_RE`。`_ffmpeg_concat` 算 target_fps 并用于 fps 滤镜。
- tests/test_episode_concat.py — +3 测试（_snap_fps 边界含 24/25 重叠取最近、_target_fps 24源→24 不上变、不可探测回落 30）。

校验: 真跑 EP1（wushen_juexing）zh 输出 23.89fps（≈24 原生）、12 镜 127.6s；复制帧 ~30%→~3%（剩为真静止内容）。pytest 28 绿。零 prompt 改动。感知是否真顺待用户确认；若仍残留接缝感属 i2v 两段运动轨迹不连续（生成侧问题，裁帧/帧率不可消）。
No conflicts found in: 选片/排序/跳过/输出命名/lang 变体/承接两侧裁/视频流时长探测（均保留）。

## Follow-up 139 — 2026-06-22 · 合成时自动去死帧（mpdecimate 压掉镜头内卡死段）
来源: user_input/follow_ups/139-20260622-020000-concat-defreeze-mpdecimate.md（用户「还是有明显的一秒跳跃」→ 诊断为源 clip 内部长近静止段 → 用户选「合成时自动去死帧」）。
根因: 前四轮只动接缝/全局帧率治不了，因为卡顿是镜头**内部**的 1–3s 长近静止段（i2v 生成卡住），freezedetect 严阈值看不出（慢漂移非定格）。实测 shot06 源 ~3.6s、shot08 ~2.4s、shot09 ~1s 近静止，且都在镜头中部。

Auto-updated:
- libs/infrastructure/writers/episode__writer.py — 每 clip 视频链加去死帧：`{_DECIMATE},setpts=N/{target_fps}/TB`（替原 fps 滤镜），`_DECIMATE="mpdecimate=hi=64*24:lo=64*12:frac=0.2"`（自适应：卡死镜削~26%、运动镜~3%）。concat 转 video-only（a=0[outv]）+ 额外 lavfi anullsrc 输入映射为静音轨 + -shortest。删 per-clip 音频段构建与 `_probe_has_audio`（去死帧后 a/v 无法逐 clip 对齐；真台词/BGM 后期 mux，本音轨 throwaway）。保留 seam 两侧裁/视频流时长探测/帧率跟随源/butt-join。
- tests/test_episode_concat.py — `_silent_clip`/`_clip_audio_longer` 加 `noise=alls=40:allf=t+u` 逐帧运动（否则近静止 testsrc 被 decimate 收掉、时长断言失效）。

校验: 真跑 EP1（wushen_juexing）zh 127.6→113.3s、original→113.5s，均 24.01fps 12 镜；压掉 ~14s 死气；长 hold(≥0.35s) 从 ~10s+ 降到 zh 1.8s/original 3.6s。pytest 28 绿。零 prompt 改动。残留散点 hold 若仍卡可调 lo=64*16/frac=0.15。
No conflicts found in: 选片/排序/跳过/输出命名/lang 变体/承接两侧裁（保留）。

## Follow-up 140 — 2026-06-22 · 去死帧后恢复同步音轨（修「没声音」回归）
来源: user_input/follow_ups/140-20260622-024500-defreeze-keep-synced-audio.md（用户「有一个新的 bug 是出来的视频没声音了」）。
根因: follow-up 139 去死帧时为绕开音画错位，把 concat 改成 video-only + 单条静音轨。但 12 个源 render 全带 AAC 音轨（i2v 自带环境音/人声），用户预览要听 → 误判为 throwaway 导致没声音。

Auto-updated:
- libs/infrastructure/writers/episode__writer.py — 恢复每镜真音轨并保持同步：测每镜去死帧后时长 ldur，音轨 `atempo=window/ldur` 时间匹配（卡死镜音频略快但同步；无卡死 tempo≈1 no-op）。concat 恢复 v=1:a=1[outv][outa]，去掉单条 anullsrc 输入。抽出 `_video_chain`（去死帧链构建一次、供测时长与 seg 共用保证帧数一致）；+`_decimated_duration`（跑链到 null 读末尾 time=）；+`_atempo_chain`（单 atempo 仅 [0.5,2]，>2 拆 ≤2 乘积）；恢复 `_probe_has_audio`（无音轨镜走 anullsrc 定长 ldur）。_DECIMATE 注释更新（不再说 a/v 不可同步）。保留 139/138/137/135c/136。
- (无测试改动；28 测试仍绿，含合成 noise clip)

校验: 真跑 EP1（wushen_juexing）zh video=113.9s/audio=114.0s、original 114.0/114.0，has_audio=True、漂移 0.08s（同步）。pytest 28 绿。零 prompt 改动。
另记: shot11→12 仍有明显跳，查证为两段独立生成的"背身朝窗"近静止镜位姿对不齐（无运动遮掩→跳切感），属生成侧内容问题，裁帧/去死帧/帧率均不可消；建议重生成 shot12（真从 shot11 末帧承接）或改硬切或加运动。
No conflicts found in: 选片/排序/跳过/输出命名/lang 变体/去死帧阈值/帧率跟随源（均保留）。

## Follow-up 141 — 2026-06-22 · 撤销去死帧+变速，回到忠实拼接
来源: user_input/follow_ups/141-20260622-031500-revert-defreeze-faithful-concat.md（用户「为什么拼接好的视频有些地方语速明显比原视频快了很多」+「感觉整体秒数跟原来不一致」）。
根因: 去死帧(139)删镜头内长近静止段、变速(140)把整镜音频 atempo 到去死帧后时长。但卡死段**压着台词**（freezedetect 视频区间与 silencedetect 音频区间不重合，shot06 视频 3.1–5.9s 冻结时音频非静音）→ atempo 对整镜音频统一加速含说话部分=语速明显快；去死帧压短总时长(EP1 130→113s)=与原始不符。去死帧与"卡顿压台词"素材根本冲突，是错的工具。用户选回到忠实拼接。

Auto-updated:
- libs/infrastructure/writers/episode__writer.py — 撤销 139/140：删 `_DECIMATE` 常量 + `_video_chain`/`_decimated_duration`/`_atempo_chain` 方法。`_ffmpeg_concat` 回到忠实拼接：每镜视频 `trim→setpts→scale→pad→setsar→fps={target}`（去 mpdecimate/setpts=N/FR/TB），音频 `atrim(window)→asetpts→aresample→aformat`（无 atempo，自然语速原长），anullsrc 按 eff=end-h 定长，concat v=1:a=1。保留 seam 两侧裁(137)/帧率跟随源(138)/视频流时长探测(135c)/butt-join(136)/`_probe_has_audio`。
- tests/test_episode_concat.py — 还原 `_silent_clip`/`_clip_audio_longer` 的 `noise`（仅去死帧需要、已删）+ docstring。

校验: 真跑 EP1（wushen_juexing）：源 clip 合计 130.2s，输出 zh/original 均 129.6s（差 0.6s＝承接 seam 微裁），has_audio=True、自然语速。pytest 28 绿。零 prompt 改动。
遗留（生成侧，concat 不可修，需重生成对应镜头）: 镜头内「边说话边卡画」的停顿（shot06/08 等）；shot11→12 近静止背身镜位姿对不齐的跳切。
No conflicts found in: 选片/排序/跳过/输出命名/lang 变体/帧率跟随源/承接两侧裁（均保留）。

## Follow-up 142 — 2026-06-22 21:15:00
Source: user_input/follow_ups/142-20260622-211500-concat-crossdissolve-soften-cuts.md
Summary: 合成镜头交接「先跳一下才切」/硬切感强 → 每对相邻 clip 加交叉叠化(xfade+acrossfade)柔化并盖住尾部跳帧。

Auto-updated:
- libs/infrastructure/writers/episode__writer.py — _ffmpeg_concat 由 concat 改 xfade+acrossfade 链；新增 _XFADE_DUR=0.25 + xdur 钳制；map 改最终标签
- tests/test_episode_concat.py — preserves_length 阈值 2.0→1.4(叠化重叠)、consecutive_承接 docstring 更新
- README.md — 合成本集视频 段落更新为交叉叠化

No conflicts found in: final_specs/spec.md, validation/*, 其余 routes/commands/dtos

## Follow-up 143 — 2026-06-22 21:30:00
Source: user_input/follow_ups/143-20260622-213000-revert-crossdissolve-back-to-hardcut.md
Summary: 撤销 142 交叉叠化（用户：没变柔和、还不如硬切），退回忠实硬拼接(=141 状态)。

Auto-updated:
- libs/infrastructure/writers/episode__writer.py — _ffmpeg_concat 恢复 concat butt-join + map [outv]/[outa]；删 _XFADE_DUR；seam 注释记两次叠化均回退
- tests/test_episode_concat.py — preserves_length 阈值 1.4→2.0 回退、consecutive_承接 docstring 回退
- README.md — 合成本集视频 段落删交叉叠化、恢复忠实拼接描述

No conflicts found in: final_specs/spec.md, validation/*, routes/commands/dtos

## Follow-up 144 — 2026-06-22 22:00:00
Source: user_input/follow_ups/144-20260622-220000-seam-concat-tool-trim-dedup-rife.md
Summary: 新增 tools/seam_concat.py 处理 Seedance 首尾帧链式拼接的接缝顿挫(trim+去重复帧默认 / --rife 光流补帧 opt-in)。

Auto-updated:
- tools/seam_concat.py — 新建独立工具

No conflicts found in: episode__writer.py(webapp 保持忠实硬拼接不动), final_specs/spec.md, validation/*

## Follow-up 144b — 2026-06-22 22:30:00 (amend)
Source: 同 144（用户反馈 trim+dedup「还差一点」）
Summary: 残留为缓动速度落差，需补帧。给用户「先调大 --trim(0.18/0.25)」即时手段；把 seam_concat.py 的 RIFE 调用由 dir-mode -n 改为最稳的单帧对 -0/-1/-o 递归(3 中间帧)。

Auto-updated:
- tools/seam_concat.py — _rife_bridge 改单帧对递归 + 新增 _rife_mid 助手（本机无 RIFE 二进制，按文档接口编写、失败安全退化）

## Follow-up 145 — 2026-06-22 23:30:00
Source: user_input/follow_ups/145-20260622-233000-rife-audio-fix-and-wire-into-episode-concat-button.md
Summary: 装好 RIFE 并本机实测 EP1 承接缝补帧获认可；seam_concat 加回音轨 + 逐缝承接/硬切控制(--seams)；把 RIFE 补帧接进 webapp「合成本集视频」button(默认开复选框，承接缝走 RIFE、硬切不动)。

Auto-updated:
- tools/seam_concat.py — _render_body/桥段保留+静音补齐音轨、末段 concat v=1:a=1、新增 --seams 逐缝承接/硬切、seam_concat() 返回 bridge 数、main() stdout utf-8
- episode__writer.py — build(rel,lang,rife)、_is_continuity_shot 自动生成 seam 谱、rife 时按 sandbox root 路径复用 tools/seam_concat.py、exe 缺失明确报错、结果加 rife_used/rife_bridges
- episode__dto.py / episode__mapper.py / episode__command.py / episode__route.py — 透传 rife 入参 + rife_used/rife_bridges 出参
- apps/ui/src/api.ts — concatEpisode(path,lang,rife) + 结果类型加 rife 字段
- apps/ui/src/components/Reader.tsx — 「🪄 RIFE 补帧」复选框(localStorage 持久化默认开)、toast 显示补帧缝数
- apps/ui/src/styles.css — .reader-episode-rife-toggle 行内对齐样式

No conflicts found in: final_specs/spec.md, validation/*, tests/test_episode_concat.py(21 项全过，rife 默认 False)

## Follow-up 145b — 2026-06-23 (amend)
Source: 同 145（用户反馈：声音恢复后效果反不如无声版——seam1 出现明显停顿、seam2 出现乱码）。
Diagnose（抽帧实证）: seam1(shot10→11) 两端帧近乎重复(mean|Δ|≈11/255)→RIFE 补出近静止桥=停顿(且我塞的静音空洞放大为死寂)；seam2(shot11→12) 是景别/机位跳变(mean|Δ|≈73/255)→RIFE 把整个人缩放morф=乱码。结论：RIFE 只在「中段运动」可用，太像→停顿、太不像→乱码。
Fix:
- tools/seam_concat.py — _rife_bridge 加**运动门限**：用 ffmpeg blend=difference→signalstats YAVG 量两端帧 mean|Δ|，落在 [20,55] 才补帧，否则退回干净 trim+butt-join（seam2=74 跳变被挡）。桥段音频改为**真·被裁掉的接缝内容**(前镜尾[dur-trim,dur]+后镜头[0,trim]，取自原始 clip、apad/atrim 到桥长)——连续环境声、非死寂(去 seam1 停顿感)、非 body 音频回声、且长度=桥长不破同步。门限/桥音频对 webapp button 自动生效(builder 复用本工具)。
- 既有 21+49 项测试全过；EP1 实测：seam2 自动硬接、seam1 补 1 桥带连续环境声、含 aac 44100 stereo。

No conflicts found in: episode__writer.py(逻辑不变，仅复用更新后的 tool), dto/mapper/route/UI(rife_bridges 现因门限可能为更小值，语义不变)

## Follow-up 145c — 2026-06-23 (amend)
Source: 同 145（用户：ep4 shot6→7 用 RIFE 还是有点跳转）。
Diagnose（抽帧实证）: shot6→7 全局 mean|Δ|≈12，被 MIN=20 当「near-still」挡掉、实际走的是 butt-join（没用 RIFE）。但两帧是同机位、大段静止背景(寺庙)+两个主体小幅移动——RIFE 中点帧实测干净无 morф。根因：全局 diff 被静止背景稀释，MIN=20 过高，把「背景静、主体动」这类 RIFE 安全甜区误判为静止。
Fix:
- tools/seam_concat.py — _BRIDGE_MIN_DIFF 20→6（低端只挡「真冻结/重复帧」diff≈0 的无意义桥；桥已带真环境声后，小幅运动桥不再读作停顿）。高端 MAX=55 不变（morф 防护是承重项：ep4 的 56/57 跳变仍正确挡掉）。
- 复核：ep4 重建 → 桥 2→4（含 shot6→7），仅 56/57 两条跳变硬接；ep3 同步重建。webapp button 自动生效。

No conflicts found in: episode__writer.py/dto/mapper/route/UI（仅工具阈值变化）

## Follow-up 146 — 2026-06-23 20:29:10
Source: user_input/follow_ups/146-20260623-202910-actor-gendered-wardrobe-frontal-face.md
Summary: Actor 生成 prompt 两修——① 服装按性别区分（修"男角色穿女式吊带背心"）；② 所有 actor 锁正脸朝镜头（否则捕捉不到面部细节）。根因：`_WARDROBE_REVEALING_ZH` 男女通用一条写死"吊带背心"（女款名词→Kling 给男也套女背心）；三个 header 仅 `_HEADER_FACE` 带正脸约束，`_HEADER_BODY`/`_HEADER_COMBINED`（主用）缺，且 seductive 面部细节含"微微侧脸"与正脸冲突。

Auto-updated:
- `projects/ai_video_management/libs/infrastructure/writers/actor__chinese_prompt.py` — 删 `_WARDROBE_REVEALING_ZH`，新增 `_WARDROBE_MALE_ZH`（无袖紧身运动背心【男款圆领·绝非女式吊带背心】+ 运动短裤·胸肌肩背轮廓）/ `_WARDROBE_FEMALE_ZH`（紧身吊带背心·胸型大小）+ `_wardrobe_for(gender_slug)`；`_structured_lines` 用 `_wardrobe_for(gender_slug)`、`_build_with_picks_lines` 用 `_wardrobe_for(attrs["gender"])`（覆盖 face/body/combined 全 builder）；三个 header（FACE/BODY/COMBINED）统一加"正脸正面平视镜头（绝不侧脸·不转头·不低头·不仰头·面部完整正对镜头便于捕捉五官细节）"；`_LOOK_FACE_DETAIL_ZH["seductive"]` 的"微微侧脸、颈线慵懒妩媚"→"下颌微收、眼神慵懒直视镜头、媚意自生"；`_NEGATIVE_PROMPT_ZH` 新增正脸约束组（侧脸/侧面/半侧脸/3-4侧脸/转头/扭头/回头/低头/仰头/脸朝向一侧/面部转开/背对镜头/后脑勺/不看镜头/profile view/side face）。

Verified: `tests/test_actor_prompt_only_roundtrip.py` 2 passed；实跑男/女 combined prompt 确认服装分化（男运动背心 vs 女吊带背心）+ 两 header 均含正脸约束。

No conflicts found in: actor__writer.py（仅消费 builder 输出·无需改）、actor__command.py、actor__route.py、ActorPoolGenerator.tsx（前端不含服装/朝向文案）。

## Follow-up 146 — 2026-06-23
Source: 用户提议——点击「合成本集视频」不要立即拼，而是弹窗逐个衔接处选 硬拼/RIFE(+参数)，确认后再生成，方案存文件可复现。
Why: 全局帧差门限无法在 40~50 区间可靠区分「大幅连续运动」与「换机位/构图」(ep4 shot9→10=46 morф，但 ep3 有 44~46 是好的)，没有单一阈值正确。把决策交给人 + 缩略图，是正解；门限降级为"建议默认"。
新增「拼接方案」面板(SeamPlanModal)：
- 点击 原片/中文/EN/中英 → 弹窗，POST /api/episode-seams 拉每个衔接的 承接/硬切 + 前镜末帧/后镜首帧缩略图 + 自动帧差 + 建议。
- 硬切缝锁定「硬拼」；承接缝可选 硬拼/RIFE，RIFE 下可调 trim(裁切) + 补帧密度(depth 1–4/自动)。
- 「生成」→ POST /api/concat-episode {plan}，按选择拼接(用户选择覆盖自动门限)，并把方案存 epNN/seam_plan.json；重开面板自动载入。

Auto-updated:
- tools/seam_concat.py — seam_concat() 加 plan 参数(每缝 {bridge,trim,depth} 覆盖 seams+门限)；_rife_bridge 加 gate/depth_override；门限 MAX 55→40(仅作建议默认)。
- libs/infrastructure/writers/episode__writer.py — analyze_seams()(承接判定+缩略图 base64+帧差建议+载入已存方案)、build(plan)、_plan_for_used/_save_plan/_load_plan/_seam_thumb；SeamInfo/SeamAnalysis。
- libs/application/{dtos/episode__dto.py(SeamInfoQdto/SeamAnalysisQdto),mappers/episode__mapper.py(analysis_to_qdto),commands/episode__command.py(plan),queries/episode__query.py(新建 analyze_seams)}。
- apps/api/{container.py(episode_query),routes/episode__route.py(POST /api/episode-seams + concat plan，SeamPlanEntry from 别名)}。
- apps/ui/src/{api.ts(analyzeEpisodeSeams+SeamInfo/SeamPlanEntry+concatEpisode plan),components/SeamPlanModal.tsx(新建),components/Reader.tsx(lang 按钮改开弹窗，移除旧 RIFE 复选框),styles.css(.seam-modal*)}。

No conflicts found in: test_episode_concat.py(21 过); 5 项预存无关失败(wukong_juexing 数据/put_file loopback，未触及本功能)。

## Follow-up 146b — 2026-06-23 (amend)
Source: 用户：点击生成 ep4 后文件打不开。
Diagnose: ep04_zh.mp4 为 0 字节、无进程在跑——长耗时同步 build 被中断(浏览器/连接断开 → Starlette 取消 handler → ffmpeg 中途被杀)，旧代码直接写 out_path，留下 0 字节坏文件。按保存的 plan 重建即成功(34.8MB、解码干净)，证明 plan 本身没问题。
Fix:
- tools/seam_concat.py — 最终 concat 改**原子写**：先写 `out_path.part` 再 `Path.replace` 到正式名，仅成功才替换；失败/中断只留 .part(已清理)，正式文件保留上一份好文件、绝不被 0 字节覆盖。`.part` 扩展名 ffmpeg 无法推断容器，故显式加 `-f mp4`。
- 验证：原子写合成解码干净、无 .part 残留；ep04_zh.mp4 已重建为有效 2:50 文件；21 项 episode 测试全过。

No conflicts found in: episode__writer.py/route/UI(写机制变化，产物内容不变)。

## Follow-up 147 — 2026-06-24 20:48:23
Source: user_input/follow_ups/147-20260624-204823-concat-first-whole-episode-subtitles.md
Summary: 出片流程改 concat-first——先拼干净成片(ep{NN}.mp4 + segments.json)，再对整集按真实时间轴烧一次字幕，根治字幕被拼接二次编码 + 承接裁帧错位的问题。三按钮：① 定版 ② 拼接成片 ③ 整集字幕(zh/en/both)。

Auto-updated:
- `projects/ai_video_management/libs/infrastructure/writers/episode_takes__writer.py`（新增 EpisodeTakesSelector：每镜 newest_render → shutil.copy2 → shot{NN}.mp4）
- `projects/ai_video_management/libs/infrastructure/writers/episode_subtitle__writer.py`（新增 EpisodeSubtitleBurner.burn_whole / assemble_cues：读 segments.json，每镜 cue re-time 到真实段时长 + 按 start_s 平移，对 ep{NN}.mp4 烧一次 → ep{NN}_{zh|en|zhen}.mp4）
- `projects/ai_video_management/libs/infrastructure/writers/episode__writer.py`（_select_clip 优先 shot{NN}.mp4；build 写 ep{NN}.segments.json；_write_segments / _approx_eff，承接/RIFE 路径标 approx:true）
- `projects/ai_video_management/libs/infrastructure/writers/subtitle__writer.py`（新增 segment_cues：本地 0..dur_s 按字数 re-time，源 subtitles.md 否则 台词:）
- `projects/ai_video_management/libs/application/commands/{episode_takes__command.py,episode_subtitle__command.py}`、`dtos/episode_takes__dto.py`、`mappers/{episode_takes__mapper.py,episode_subtitle__mapper.py}`、`queries/episode__query.py`（新增）
- `projects/ai_video_management/libs/domain/errors/subtitle__error.py`（EpisodeNotConcatenatedError / NoEpisodeVideoError 等）
- `projects/ai_video_management/apps/api/routes/{episode__route.py(/api/select-episode-takes),subtitle__route.py(/api/burn-episode-subtitles-whole)}`、`container.py`、`app_factory.py`（wiring）
- `projects/ai_video_management/apps/ui/src/api.ts`（selectEpisodeTakes / burnEpisodeSubtitlesWhole + 类型；ConcatEpisodeResult 加 segments；concatEpisode 文档更新）
- `projects/ai_video_management/apps/ui/src/components/Reader.tsx`（episode 工具栏改 ①定版 ②拼接成片 ③整集字幕 三按钮 + 两 handler；旧 per-language concat 群组替换）
- `projects/ai_video_management/README.md`（新增「出片三步：定版 → 拼接 → 整集字幕」段；旧 per-shot 烧字幕 / per-language concat 标注保留为 back-compat 非主流程）
- `projects/ai_video_management/tests/test_episode_concat.py`（segments.json 断言）、新增 `tests/test_episode_whole_subtitle_burn.py`（offset 累加正确）

Verified:
- pytest test_episode_concat.py + test_episode_whole_subtitle_burn.py：24 passed；subtitle/episode/takes 全量 61 passed。
- UI `tsc --noEmit` 0 错；`vite build` 成功（重建 backend/static 含新三按钮）；`vitest run` 37 passed。

No conflicts found in: interview/qa.md、findings/、final_specs/spec.md、validation/*（本次为出片工序 UI/后端实现细化，不改 spec 级契约；字幕默认关闭 rule 11c 不变——整集字幕仍是手动 opt-in 的最后一步）。

Note: revised_prompt.md 此前漂移到 144，本次补回 145/146(×2)/147 以恢复「raw + 全部 follow-up」不变式。

## Follow-up 146d — 2026-06-24 (amend)
Source: 用户：rife 补帧后接缝处声音受影响，通常怎么解决 → 要求加上音频处理。
原理: 链式拼接硬切音频→接点波形不连续=爆音(click/pop)；桥段「裁掉的接缝声」两半也是硬接+apad 留小静音尾。真·交叉淡化(overlap)会缩短音频、与硬切视频累积失同步(口型漂移)，故不能全局 crossfade。
Fix（纯音频侧，画面/补帧逻辑不动）:
- tools/seam_concat.py — 最终拼接：每段音频两端加 ~10ms `afade` 微淡入淡出(**不重叠→时长不变→不失同步**)再硬 concat，消除接点爆音；桥内「前镜尾+后镜头」两半改 `acrossfade` 平滑(去内部硬切)，仍 apad/atrim 到固定桥长(不影响同步)。新增 _SEAM_FADE_S=0.010 / _BRIDGE_XFADE_S=0.05。
- 验证: ep4(2 RIFE 桥)重建，新 afade/acrossfade 滤镜图无报错、解码干净、音轨 aac 44100 stereo、**时长 169.3s 与改前一致(微淡不丢同步)**；21 项 episode 测试全过。ep04_zh.mp4 已更新。

## 注（外部改动观察）
VALID_EPISODE_LANGS 被外部改为 ("original",)（疑随"字幕默认关/弃 _zh 集变体"方向）。影响：concat-episode / episode-seams 的 lang=zh|en|both 现会 400；SeamPlanModal 的中文/EN/中英按钮需相应改走 original，或前端隐藏这些 lang。本条仅记录，未改（属另一方向，待用户确认）。

## Follow-up 148 — 2026-06-27 16:33:30
Source: user_input/follow_ups/148-20260627-163330-export-production-folder-and-drama-dashboard.md
Summary: ① 一键导出 production——把一部剧所有带字幕 ep 成片拷到 ai_videos/{drama}/production/（中文/英文/中英 子文件夹·去后缀命名）。② 新增剧 level dashboard 主页（点 left nav 剧→右侧 main page 放剧级按钮+展示，解决 toolbar 放不下）。

Auto-updated:
- `libs/infrastructure/writers/production__writer.py`（新增 ProductionExporter：解析 drama root + 走 episodes/ep* 两 layout，把 ep{NN}_{zh|en|zhen}.mp4 → production/{中文|英文|中英}/ep{NN}.mp4，shutil.copy2 覆盖、去后缀、nothing-to-export 为空结果非错误）
- `libs/application/{dtos/production__dto.py, mappers/production__mapper.py, commands/production__command.py}`（薄 application seam）
- `apps/api/routes/production__route.py`（POST /api/export-production {path}）+ `routes/__init__.py` 注册 + `container.py`（production_exporter singleton + production_command factory）
- `apps/ui/src/api.ts`（exportProduction + ExportProductionResult/ExportedEpisode 类型）
- `apps/ui/src/components/DramaDashboard.tsx`（新增·剧级 main page「剧集制作台」：📦 导出 production + 💬 全剧烧字幕 zh/en/both）
- `apps/ui/src/components/Reader.tsx`（drama README 页 body 顶部渲染 DramaDashboard；移除 toolbar 的全剧烧字幕群组 + 迁走 onBurnDramaSubtitlesClick/burnDramaBusy/burnDramaSubtitles import 进 dashboard）
- `apps/ui/src/styles.css`（.drama-dashboard* 样式）
- `tests/test_production_export.py`（新增：按语言路由+去后缀、空结果、scope 拒绝）

Verified:
- 后端 pytest test_production_export.py 3 passed；全量 181 passed（5 项预存无关失败：wukong 数据 / put_file loopback）；container 构建 + /api/export-production 注册确认。
- 前端 tsc --noEmit 0 错；vite build 成功（重建 backend/static）；vitest 37 passed。

设计说明（采纳用户建议）：剧级按钮放不进 left-nav toolbar → 新增**剧级 main page（DramaDashboard）**，以 drama README 页为锚在右侧呈现，承载剧级动作（导出 production + 全剧烧字幕）；后续剧级功能都往这放。导出落点 `ai_videos/{drama}/production/{中文|英文|中英}/ep{NN}.mp4`（lang 由子文件夹表示、文件去后缀）。

No conflicts found in: interview/qa.md、findings/、final_specs/spec.md、validation/*（本次为新增 UI/后端功能，不改既有契约；导出复用既有带字幕成片 ep{NN}_{zh|en|zhen}.mp4）。

## Follow-up 149 — 2026-06-27 17:09:04
Source: user_input/follow_ups/149-20260627-170904-seam-trim-allow-zero-rife-without-trim.md
Summary: 拼接功能裁切秒允许从 0 开始（min 0.04→0），即可「只选 RIFE 但不裁切」（trim=0）。

Auto-updated:
- `apps/ui/src/components/SeamPlanModal.tsx` — 裁切 input `min={0.04}`→`min={0}`（step 0.02/max 0.4 不变）；TRIM_HELP 补「0=不裁切，仅在接缝处插补帧平滑、不丢原片」。
- `tools/seam_concat.py` — 新增 `_SEAM_TRIM_EPS=0.02`；`_rife_bridge` 音频复用加 `reuse_ambient = trim >= _SEAM_TRIM_EPS` 守卫：trim≈0 时两侧 atrim 切片为空会让 acrossfade 失败→静默回退 butt-join，故 trim<eps 不复用环境声、改走 anullsrc 静音桥，保证 trim=0 仍出 RIFE 桥（depth 默认 1 帧，用户可用「密度」控件加帧）。

Verified:
- seam_concat.py 语法 OK；UI tsc 0 错 + vite build 成功（重建 bundle）；pytest test_episode_concat.py 23 passed（plan 路径未 floor trim 已确认：trims[j]=float(e["trim"])）。

No conflicts found in: 后端 plan 路径本就接受任意 trim、episode__writer 不 floor plan trim；本次仅放开 UI 下限 + 修 trim≈0 的桥段音频回退。

## Follow-up 150 — 2026-06-27 17:26:40
Source: user_input/follow_ups/150-20260627-172640-seam-butt-shows-rife-stale-bundle-and-trimbutt.md
Summary: 拼接「硬拼仍出 rife」根因＝构建/服务路径错配：app 服务 apps/api/static（空·.gitkeep），vite.config outDir 却是 apps/backend/static（backend→api 重构遗留）。用户已把拼接升级成三态（硬拼/裁切平接/RIFE）逻辑正确，但前端改动从未进入被服务 bundle → prod 跑旧 UI、硬拼仍出 rife。

Auto-updated:
- `apps/ui/vite.config.ts` + `apps/ui/vite.config.js` — build.outDir `apps/backend/static` → `apps/api/static`（app_factory.py 实际服务目录、Makefile clean 与 README 亦指此）。
- 重建 `apps/api/static`（index.html + assets 落位）→ 用户已实现的三态拼接前端（SeamPlanModal/api.ts）现真正被服务。

Verified:
- npm run build 成功、apps/api/static 现含 index.html + index-*.js；episode__writer.py 语法 OK、pytest test_episode_concat.py 23 passed（三态 _plan_for_used/_stitch_with_plan 已由用户并行实现、本次未改其逻辑）。

Note: 三态拼接（butt/trim/rife）的后端(_plan_for_used emit {bridge,rife}/_stitch_with_plan 仅在真 bridge 时要 RIFE exe) 与前端(method "butt"|"trim"|"rife") 为用户并行实现、已完整；本 follow-up 仅修构建落点使其生效。旧 `apps/backend/static/` 产物作废可后续清理。

No conflicts found in: 后端三态逻辑（已正确）、tests。

## Follow-up — 2026-06-27 承接缝新增「裁切平滑(trim)」第三接法 + seam_tune 调参工具
Source: 用户——「重要的是 persist 调好的参数，让我在 UI 上也能看见最优参数；这套找最优参数+拼接流程做成可频繁调用的工具，跑后续所有 ep」。
背景：seam_tune 实测发现 locked-frame 重生后承接缝近连续时，「裁切两侧 ease/重复帧 + 硬拼、不补帧」(trim-butt) 比 RIFE 更平滑，但旧 seam 计划只有 rife / butt(硬切) 两态，无法持久化/显示"裁切但不 RIFE"——会被当硬切丢掉 trim。
common-level 工具（仓库级）：
- 新增 `tools/seam_tune.py`——按 ep 文件夹自动调参：读 seam_plan.json、对每个承接缝扫 trim×depth + 裁切硬拼基线、客观度量(接缝逐帧亮度差对参考速度的最大偏离·罚 freeze/spike)选最平滑、--apply 回写计划、--build 出片；承接帧差超可桥接带([3,40])即报"prompt 问题(承接帧不匹配·无参数可救)"。可频繁调用于后续所有 ep。
- `tools/seam_concat.py`：plan 条目新增 `rife` 键(默认 True)——令某缝可「裁切+硬拼、不补帧」(bridge True, rife False)，与 RIFE 缝/硬切缝在同一次 concat 混用。
webapp（端到端三态：硬拼 / 裁切平滑 / RIFE 补帧）：
- episode__writer：`_plan_for_used` 产 {bridge,rife,trim,depth}（method∈rife/trim→bridge；rife=method==rife；depth 仅 rife）；新增 `_stitch_with_plan`——仅当确有 RIFE 缝才要 rife exe，纯裁切/硬切计划无需 GPU 即可拼；analyze_seams 对带内承接缝 suggest 由 rife 改 trim(经验最优默认)；SeamInfo.method/suggest 注释三态。
- episode__route：SeamPlanEntry.method 注释三态（route 不枚举校验，trim 直通）。
- ui：api.ts SeamInfo/SeamPlanEntry method/suggest 加 "trim"；SeamPlanModal 承接缝三按钮(硬拼/裁切/RIFE)、裁切&RIFE 都显示「裁切秒」(可见并可改持久化参数)、密度仅 RIFE、图例/建议提示/头部计数加裁切。
验证：pytest seam/episode 48 passed（全量 5 个失败与本改无关·wukong_juexing 子类型/tree_walker/api_security）；UI tsc 0 错 + vite build 成功(重建 bundle 落 apps/api/static)；ep01 saved plan→tool_plan 映射实跑确认两承接缝=trim-butt 0.14、硬切=plain。

## Follow-up 151 — 2026-06-27 17:41:35
Source: user_input/follow_ups/151-20260627-174135-seam-ux-hardcut-vs-soft-with-trim-and-rife.md
Summary: ① 拼接 UI 改两级结构：硬拼 / 不硬拼；不硬拼下 裁切 与 RIFE 并存可调。② 诊断 ep4 shot11→12「硬拼不像硬拼」= stale render（非代码 bug）。

Auto-updated:
- `apps/ui/src/components/SeamPlanModal.tsx` — 承接缝控件由三互斥按钮(硬拼/裁切/RIFE)改为：硬拼/不硬拼 两按钮 + 不硬拼时展开 裁切秒 input(始终)+ RIFE 补帧 checkbox + 密度 select(勾 RIFE 时)；「不硬拼」active = method≠butt，点不硬拼默认置 trim，RIFE 勾选切 trim↔rife。新增 RIFE_HELP；legend + 建议 hint 文案同步两级模型。method 仍发 butt/trim/rife（后端三态不变）。
- `apps/ui/src/styles.css` — `.seam-rife-toggle`（checkbox 行内对齐）。

Verified:
- tsc 0 错；vite build 成功（已落 apps/api/static·含本次 UI）；vitest 37 passed。

ep4 shot11→12 诊断：seam_plan.json `shot11->shot12 method=butt`（保存正确）；shot11 硬切 / shot12 承接 shot11 → 承接缝；后端 butt→{bridge:False}=纯硬拼。看到的「rife/发软」是 vite 修复前旧 bundle/旧 render 的产物（前端改动此前从未被服务）→ 重启后端 + 硬刷新 + 重生 ep4 即正常；承接缝想干净接用「不硬拼+裁切」。无代码 bug。

No conflicts found in: 后端三态(butt/trim/rife)逻辑、tests。

## Follow-up 152 — 2026-06-27 18:00:00
Source: user_input/follow_ups/152-20260627-180000-unmatched-downloads-not-imported.md
Summary: 未匹配的下载文件不再导入到 not_matched/，而是原地留在 Downloads、仅作 unmatched 上报。

Auto-updated:
- libs/infrastructure/writers/downloads__writer.py — 四个导入入口(import_drama/performances/actors/bgms)统一改为未匹配即跳过(不移动、仅 result.unmatched 上报 from)；删除 ACTOR/PERF/BGM_NOT_MATCHED_DIR_NAME 常量与模块/方法 docstring 中的 not_matched 描述。
- apps/ui/src/api.ts — ImportFromDownloadsResult.unmatched 去掉 to 字段。
- apps/ui/src/components/{Sidebar,DramaPage}.tsx — 导入 toast「未分类」→「未导入」。
- tests/{test_downloads_import_shots,test_downloads_import_bgms,test_downloads_import_performances,test_actor_prompt_only_roundtrip}.py — 断言改为「文件留在 Downloads、不创建 not_matched/」。22 passed。
- ai_videos/wushen_juexing/not_matched/ — 删除整个文件夹(12 个文件)。

No conflicts found in: final_specs/spec.md, validation/*.

## Follow-up 153 — 2026-06-27 18:45:00
Source: user_input/follow_ups/153-20260627-184500-drama-mainpage-open-from-nav-buttons-off-nav.md
Summary: 点击 left nav 剧节点本身弹出剧级 main page（不只 dropdown）；剧级按钮从 nav 移到该页；148 的 dashboard 从 README 页迁到专属 DramaPage。

Auto-updated:
- apps/ui/src/components/DramaPage.tsx — 新增剧级主页组件（route /drama?drama=）：DramaDashboard（导出 production + 全剧烧字幕）+ 资源管理（导入+重命名、角色画廊）+ 📺 分集总览（从 tree 派生各集已烧字幕成片 zh/en/中英 badge）。
- apps/ui/src/App.tsx — 注册 /drama 路由 → DramaPage。
- apps/ui/src/components/Sidebar.tsx — 剧节点 onClick 改为 navigate(/drama?drama=) + 仍 toggle dropdown；移除 nav 内联的剧级按钮（📥 导入+重命名、🎭 角色画廊）。
- apps/ui/src/components/Reader.tsx — DramaDashboard 从 isDramaReadme 页移除（含 import 与 isDramaReadme 判定），集中到 DramaPage；更新工具栏注释指向 DramaPage。
- apps/ui/src/styles.css — 新增 .drama-page* 布局（header / section / 分集列表 + 语言 badge）。

Verified: tsc -b 0 错；vite build 成功（已落 apps/api/static·含本次 UI）。后端 export-production 路由/命令早已 wired（148），本次纯前端 UX 重定位、无后端改动。

No conflicts found in: 后端 production__*（148 已落）、final_specs/spec.md、validation/*。

## Follow-up 152 — 2026-06-27 18:10:01
Source: user_input/follow_ups/152-20260627-181001-concat-drops-audio-tail-last-word.md
Summary: 拼接后 shot11 末字「了」消失 = 默认音频处理把音频裁到视频流长度。根因+修复+验证。

Auto-updated:
- `tools/seam_concat.py` — 根因：`_render_body` 把音频 `atrim end=dur`（dur=`_probe` 的视频流长）；clip 音频比视频长（TTS 末字在画面结束后才念完）时末字被裁，纯 butt 硬拼也中招。修：新增 `_audio_dur()` 探音频流长 + `_AUDIO_TAIL_KEEP_S=1.0`；`_render_body` 在 butt 尾(tail≈0)保留完整音频(不裁到视频长)、超出视频部分用 `tpad=stop_mode=clone` 保持末帧补齐画面(a/v 同步)、超出量 cap 1.0s 防 135c 卡死音轨。**坑**：`tpad` 须在 `_norm`(末尾含 `fps=`)之后才生效，否则静默 no-op——故 tpad 移到 `_norm` 之后。

Verified:
- shot11 body：音频 9.93→10.10s(「了」保住)、画面 tpad 补到 10.08s(a/v Δ0.02s)；3-clip 合成(含 0.3s 音频超长 clip) 解码 OK + a/v 同步；pytest test_episode_concat.py 23 passed。

Note: 用户提议把音频处理选项暴露到 UI——默认修复后音频不再被裁、末字保住，无需手动选项即正确（如需显式控制可后续加 toggle）。与 `ai_videos__运镜` M8 新增「接缝两端 0.3s 留台词静默(ai_video.md (J))」互补：本修为出片端兜底、(J) 为设计端预防。用户需**重新生成 ep04** 取得修复后音频。

No conflicts found in: episode__writer / 三态拼接逻辑（未触及）、tests。

## Follow-up 153 — 2026-06-27 19:00:00
Source: user_input/follow_ups/153-20260627-190000-drama-console-global-takes-and-per-episode-concat.md
Summary: 主页剧集制作台新增「全局定版」按钮 + 每集「拼接成片」按钮列表。

Auto-updated:
- libs/infrastructure/writers/drama_takes__writer.py (新增) — DramaTakesSelector：遍历全剧 episodes/ep*，委托既有 EpisodeTakesSelector 逐集锁 take（不漂移），单集失败不致命。
- libs/infrastructure/readers/drama_episodes__reader.py (新增) — DramaEpisodesReader：列出全剧每集 {shots, locked, has_master, episode_rel}。
- libs/application/{dtos,mappers,commands}/drama_takes__*.py + queries/dtos/mappers drama_episodes__*.py (新增) — DDD 应用层包装。
- apps/api/routes/drama__route.py (新增) — POST /api/select-drama-takes + /api/list-drama-episodes；注册进 routes/__init__.py；container.py 注入 4 个 provider。
- apps/ui/src/api.ts — 新增 listDramaEpisodes / selectDramaTakes + 类型。
- apps/ui/src/components/DramaDashboard.tsx — 加「🔒 全局定版」按钮 + 剧集列表（每集一行状态 + 「🎬 拼接成片」按钮，复用 concatEpisode，locked=0 时禁用）。
- apps/ui/src/styles.css — 剧集列表样式。
- final_specs/spec.md — 新增 FR-105（select-drama-takes）/ FR-106（list-drama-episodes）。
- tests/test_drama_takes_and_episodes.py (新增, 5 passed) + tests/test_boot_smoke.py（两新端点加入 smoke 矩阵）。全部 38 passed；UI tsc 0 error。

Note: UI 改动需重新 build 前端静态包（apps/api/static）后才会在 static-served 模式生效；vite dev 模式即时可见。

No conflicts found in: validation/*, interview/qa.md.

## Follow-up — 2026-06-27 接缝质量评分仪表盘（量化 metrics + UI dashboard）
Source: 用户——「需要量化指标衡量是不是最好的 / 帮我对齐到最优并在 UI 给一个 dashboard 展示分数和细节 / 我要知道你设了哪些指标好一步步 improve」。
工具层：`tools/seam_metrics.py` 暴露 `compute_scorecard()` 返回结构化评分（含 `METRIC_DEFS` 机读指标定义——名称/权重/单位/好坏阈值/中文说明，作 UI 与 scorer 的单一真相源）+ 每缝标准方法面板排名。CLI `grade()` 改为调它。
四指标（各 0–100·加权均）：M1 运动速度连贯(cv2 光流·权40)·M2 无冻结(权15)·M3 无跳变/无拖影(权25)·M4 接缝结构连续(相邻 SSIM·权20)。
webapp：
- 后端 EpisodeConcatBuilder.`score_seams()`（载 tools/seam_metrics.py·调 compute_scorecard·传 rife exe·缺 RIFE 仅跳过对应面板行）；EpisodeQuery.`score_seams()` 透传 dict；route `POST /api/episode-seam-metrics`（body path/lang/compare）。
- 前端 `SeamScoreDashboard.tsx`：📊 接缝评分按钮(Reader 出片三步区)→ 弹窗仪表盘：当前 plan 总分/最优上限/最弱缝三卡 + 指标定义折叠区 + 每缝方法排名(分数条·M1–M4 细分·原始测量值·★最佳/当前plan 标签)。首屏只评当前 plan(~15s)，勾「对比多种接法」再跑硬拼/裁切/RIFE 面板(~1–2min)。api.ts 加 SeamMetricsResult 等类型 + scoreEpisodeSeams()；styles.css 加 .seam-score-* 样式。
验证：seam/episode pytest 53 passed；UI tsc 0 错 + vite build 成功；容器集成实跑 score_seams(ep01·compare=false)=15.4s·overall 94.2(A)·seam10→11 88.9 / seam11→12 99.4。

## Follow-up — 2026-06-27 接缝评分持久化 + 打开页面自动显示 + 标注秒数区间
Source: 用户——「结果直接记录下来，一打开页面不点 button 就能看到，是 ep01.mp4 最近一次生成的 dashboard；只针对首尾帧连接处，写明秒数范围」。
- 持久化：build 成功后 EpisodeConcatBuilder.`_write_seam_scores()` 自动算分(chosen-only·快)并写 sidecar `ep{NN}.seam_scores.json`(带 generated_at·best-effort 不阻断 build)。tools/seam_metrics.py 加 `save_scorecard()`/`scorecard_path()`/CLI `--save`。
- 即时读取：`read_seam_scores()`(infra)→ EpisodeQuery.`read_seam_scores()` → route `POST /api/episode-seam-scores`(读 sidecar·~170ms·无重算)。
- 秒数区间(只首尾帧承接)：compute_scorecard 加 `_seam_timeline()`——按各 shot 有效时长(dur−head−tail·仅承接缝裁切)累加算出每个承接缝在成片里的 at_s + 区间[start_s,end_s](含 trim/桥接)，挂到 seam.time。CLI 文本/JSON/dashboard 全显示。仅 method∈trim/rife 的首尾帧缝计分(硬切不计)。
- 前端自动显示：新增 `SeamScorePanel.tsx`——打开剧集 md 或 ep{NN}.mp4 成片页即自动拉 sidecar 并内联展示(总分+各承接缝分数/秒数区间/M1–M4)，无需点按钮；「详情/重新评分/对比接法」开完整 dashboard 弹窗。Reader 在 isEpisodeFile||isEpisodeReel 时渲染该 panel。api.ts 加 SeamTime/readEpisodeSeamScores + generated_at/persisted 字段；styles.css 加 .seam-panel-*。
验证：seam/episode pytest 53 passed；UI tsc 0 + build OK；容器实测 read_seam_scores 173ms·overall 94.2(A)·seam10→11 @112.2s(112.0–112.4) 88.9 / seam11→12 @121.93s(121.73–122.13) 99.4。ep01 sidecar 已生成。

## Follow-up — 2026-06-27 删除成片「资源忙」根治：删前释放预览流 + 后端重试穿透锁
Source: 用户——「delete ep01.mp4 failed，点 delete 务必强制删成功，不管什么方法」。
根因：浏览器 <video> 预览成片是经同一 webapp 服务器进程拉流(range 请求)，该进程因此持有文件读句柄；点删除时同进程去 rename 自己正开着的文件 → Windows「资源忙」，soft-delete(rename 到 _deleted/) 失败。(经 Restart Manager 定位锁持有者＝webapp python 进程。)
修复(双侧，让删除必成)：
- 前端 Reader.onDeleteClick：删前先卸载预览 <video>(videoRef pause + removeAttribute src + load + 250ms)，浏览器断流→服务器释放句柄。
- 后端 media__writer：新增 `_rename_through_lock()`——rename 失败按 0.2s×15(≈3s)重试穿透瞬时锁，最后兜底 copy2+unlink；delete() 改用之。错误信息中文化。
本次即时处置：ep01.mp4 被锁，已用 Restart Manager 定位并 kill 锁进程(webapp server PID 57564)后强制删除(用户授权杀 blocker)；用户需重启服务。
验证：media/delete pytest 5 passed；UI tsc 0 + build OK。

## Follow-up 154 — 2026-06-27 20:00:00
Source: user_input/follow_ups/154-20260627-200000-actors-bgm-library-pages-and-voices-removal.md
Summary: _actors→「演员库」、_bgm→「背景音乐库」各自成主页（grid 合并进主页 + 左栏按钮迁移）；删除 _voices 库。

Auto-updated:
- libs/infrastructure/readers/tree__reader.py — 新增 _SYSTEM_FOLDER_LABELS_ZH {_actors:演员库, _bgm:背景音乐库}，在 _walk_project 赋 display_name（优先于 README/concept H1）。
- apps/ui/src/components/Sidebar.tsx — _actors/_bgm 节点点击改为 navigate(/actors|/bgm)+toggle；删除 _actors/_voices/_bgm 三组 root 内联按钮、VoicePoolGenerator/ActorPoolGenerator/BgmPoolGenerator 渲染与状态、onVoiceDeleteClick/deleteVoice/VOICE_ID_RE/isVoice* 等 voices 残留。
- apps/ui/src/components/ActorGrid.tsx — 标题「演员池」→「演员库」；header 加 🎭 生成演员(ActorPoolGenerator 模态)+📥 导入演员(importFromDownloads ai_videos/_actors)；空态同样带工具栏。
- apps/ui/src/components/BgmGrid.tsx — 标题「BGM 音乐库」→「背景音乐库」；header 加 🎵 生成 BGM(BgmPoolGenerator)+📥 导入下载音乐；空态文案更新。
- apps/ui/src/styles.css — 新增 .voice-page-actions。
- apps/ui/src/App.tsx — 删除 /voices 路由 + VoiceGrid import。
- ai_videos/_voices/ — 整个文件夹删除（voice_0001/voice_0002；无 casting.md 引用 voice_id，安全）。
- final_specs/spec.md — FR-87 更新 _actors/_bgm 节点行为 + 演员库/背景音乐库主页；FR-87 内 _voices 备注改为 RETIRED。
- tests/test_tree_system_folder_labels.py (新增, 2 passed) — 校验 _actors→演员库 / _bgm→背景音乐库，且真实剧集 H1 标题不被系统标签覆盖。

Note: 后端 /api/voices/* 端点保留（不再从 nav 可达，无 casting voice_id 引用）；如需彻底移除可再开 follow-up。UI 已 npm run build 刷新 apps/api/static 静态包。

Verification: 全量后端 188 passed（仅 5 项既有 wukong_juexing/PUT-security 预存失败，与本次无关）；UI tsc 0 error + vite build 成功。

No conflicts found in: validation/*, interview/qa.md.

## Follow-up — 2026-06-27 修「拼接成片生成不出来」：评分移出关键路径(后台线程)
Source: 用户——「点拼接成片，ep01.mp4 生成不出来」。
根因：上一条把 seam 评分(_write_seam_scores·会重建隔离 seam pair + 跑光流·~30s)放进了 build() 同步关键路径，叠加既有 ~65s 出片(逐镜 freezedetect + 12 片重编码 + RIFE 桥接尝试)→ 单次请求 ~95s+，前端/代理看着像卡住没出片。(实测：纯 concat 20s；webapp build 无评分 ~66–70s；加同步评分 >2min。)
修复：`_write_seam_scores` 改为 **daemon 后台线程**——ep{NN}.mp4 一写完 build() 立即返回(~65s 同改前)，评分 sidecar 稍后(~30s)自动落地，dashboard 仍能展示上次生成结果。评分不再拖慢/卡住拼接。
验证：seam/episode/media pytest 55 passed；改动模块全 import OK；实测 build 返回 65.9s 且 ep01.mp4 生成成功。
旁注：当前 seam_plan 两承接缝被 UI 实验设成 rife(shot10→11 d4/0.06、shot11→12 d1/0.1)，RIFE 桥接对本片降级失败("bridge unusable"→butt-join)且慢；trim@0.10 已证更优更快(94.2/A)，建议改回 trim。

## Follow-up — 2026-06-28 新增 /ai_videos__拼接调优 slash 技能（封装 seam_tune + seam_metrics）
Source: 用户——「把拼接调试调优做成 Claude 可调用的特殊命令，用 /XXXX 触发，参数是某个 ep」。
新增 `.claude/skills/ai_videos__拼接调优/SKILL.md`：把「首尾帧接缝调优→拼接→评分」串成一键工序。入参=ep 编号(ep2/2/ep02)；流程：Glob 解析 ep 目录(多 drama 则问)→ `seam_tune.py --apply --build`(扫 trim×depth 选最平滑·写 seam_plan·拼 ep{NN}.mp4)→ `seam_metrics.py --no-compare --save`(光流+SSIM 打分·存 dashboard sidecar)→ 报告每缝最优参数/分数/秒数区间 + 全集等级；承接帧差>40 报为 prompt 问题(非参数可救)。强制 PYTHONIOENCODING=utf-8(中文路径 print)、长命令走后台。desc 323 字(≤500)。也加了 seam_tune 健壮性：对已是 trim 的承接缝也重调(不跳过)、--build 默认出 canonical ep{NN}.mp4(原 _rife 后缀误导)。
触发：`/ai_videos__拼接调优 ep2`，或自然语言「调优 ep2/拼接 ep3/给 ep5 接缝评分」。

## Follow-up — 2026-06-28 接缝评分改为分层规则（先全≥80 再按权重）+ tune/score 统一同一指标
Source: 用户——「评分机制换一下：先把所有 metric 都做到 80 以上，再按权重评分」。
规则（_METRIC_FLOOR=80）：候选排名先比「四项 M1–M4 是否全 ≥80」(floor_pass)，达标组优先；同档再按加权分；无任何候选达标时(如某缝 M4 受真实内容位移物理封顶)退回加权分取最高。`seam_metrics.rank_key()` 实现；measure_seam 输出 floor_pass/min_metric；scorecard 加 metric_floor/all_floor_pass。
统一：`seam_tune` 选参不再用旧的亮度 deviation 度量，改为 import `seam_metrics._build_and_measure` 用**同一套 cv2 四指标**评分 + 同一 rank_key 选最优——「选参的工具」与「打分的 dashboard」从此一致(撤掉旧 score_combo/_butt_score/_diff_series/_score_window + margin 逻辑)。
两个健壮性修正：① 承接缝候选不含裸硬切(butt)——承接缝至少裁切，避免退化成硬切且丢失再调优资格；② tune_seams 改由 shot 的 `衔接=承接`(读 .md)判定，不再看 plan 方法,故被写成任何方法的承接缝都仍会被重调(修复"一旦写成 butt 就被跳过"的回归)。
前端：dashboard/inline panel 排名改用 floor→score 分层；每个候选显示 ✓全≥80 / ✗最低{min} 徽标；footer/规则说明更新。api.ts SeamMethodScore 加 floor_pass/min_metric、SeamMetricsResult 加 metric_floor/all_floor_pass。skill SKILL.md 说明分层规则。
验证：ep01 实跑——shot10→11 trim@0.10 加权88.9(无方案达标·M4 66.8 封顶) / shot11→12 trim@0.10 加权99.4(全≥80)；overall 94.2(A)·all_floor_pass=False；seam/episode/media pytest 55 passed；UI tsc 0 + build OK；sidecar 重生。

## Follow-up 155 — 2026-08-29 10:00:00
Source: user_input/follow_ups/202608.md - section 155
Summary: 左导航中文标题把 H1 的括号限定语误当标题（热血高校（预告片）→ 显示成「预告片」）；括号规则改为仅在括号前无中文时生效。

Auto-updated:
- projects/ai_video_management/libs/infrastructure/readers/tree__reader.py — `_h1_zh` 新增 `_CJK_RE` 判定：括号前含中文 → 丢弃括号保留前段并继续中点分隔；否则沿用 `pinyin（中文）` 取括号内容。
- user_input/revised_prompt.md — 补录 follow-up 153 / 154 / 155 条目（此前 153、154 未回写，恢复 raw + 全部 follow-ups 的不变式）。

No conflicts found in: interview/qa.md, findings/, final_specs/spec.md, validation/*（导航标题抽取规则为阶段 6 实现细节，上游文档未固化该规则）

## Follow-up 155（续）— 2026-08-29 10:00:00
Source: user_input/follow_ups/202608.md - section 155
Summary: 阶段编号目录下的单片项目 sub_type 检测失效（rexue_gaoxiao 显示不出 short 徽标/镜数）。

Auto-updated:
- projects/ai_video_management/libs/common/drama_layout.py — 新增 `script_md` / `shotlist_md` / `shots_dir` 三个 layout resolver（扁平根 ↔ `4_剧本/`、`5_6_分镜与prompt/`）。
- projects/ai_video_management/libs/common/sub_type_lookup.py — `_looks_like_short` / `_count_shots` 改走 `drama_layout`；新增 `_has_flat_shots`（有 `shots/shotNN/` 且无 episodes 层 = 单片）。
- projects/ai_video_management/tests/test_tree_display_name_zh.py — 新增两个括号限定语回归用例。

验证: `tests/test_sub_type_staged_short.py` 2 个此前长红的用例转绿；全量 backend 套件 44 failed → 42 failed（其余 42 个为 main 上既有失败，与本次改动无关，多数引用已不存在的 `wukong_juexing` 数据）。

## Follow-up 156 — 2026-08-29 11:00:00
Source: user_input/follow_ups/202608.md - section 156
Summary: eval-center / previz 路由已提交但 DI provider 与 router 注册缺失，后端 boot 直接 AttributeError 崩溃。

Auto-updated:
- projects/ai_video_management/apps/api/container.py — 补 `eval_center_reader` / `eval_center_writer` / `previz_renderer` 三个 Singleton（previz 必须 Singleton：renderer 持有唯一在途渲染任务的线程/锁/取消事件）+ `eval_center_{query,command}` / `previz_{query,command}` 四个 Factory 及对应 import。
- projects/ai_video_management/apps/api/routes/__init__.py — 注册 `_eval_center_router` / `_previz_router` 进组合 router（此前两个路由模块被 wiring import、却从未挂载）。
- projects/ai_video_management/apps/api/app_factory.py — previz 领域错误登记进全局错误表 5 行，域错误不再以 500 泄漏。
- projects/ai_video_management/tests/test_boot_smoke.py — `_flatten_routes` 递归展开 fastapi ≥0.139 的惰性 `_IncludedRouter`，恢复端点注册守卫的有效性。

验证: 实起 uvicorn，`/api/tree` `/api/eval/{overview,runs,config}` 全 200、`/api/previz/status` 返回 400 `{"kind":"invalid_path"}`（此前 500），日志零 traceback；全量 backend 套件 44 failed → 31 failed，零新增失败。

No conflicts found in: interview/qa.md, findings/, final_specs/spec.md, validation/*

## Follow-up 157 — 2026-08-29 13:10:00
Source: user_input/follow_ups/202608.md - section 157
Summary: UI 看不到新项目的真因是后端跑在另一个 clone（C:\workspace\spec_coding）；连带修复 previz 前端 API 层缺失导致的整体构建失败。

Auto-updated:
- projects/ai_video_management/apps/ui/src/types.ts — 补 `PrevizStatus` 接口（对齐 `PrevizStatusQdto` 八个字段）。
- projects/ai_video_management/apps/ui/src/api.ts — 补 `renderPreviz` / `cancelPreviz` / `fetchPrevizStatus` 三个函数（POST render 202、POST cancel、GET status 带 no-store）。

验证: `npx tsc -b` 退出 0（此前 4 个 TS2305）；`npm run build` 产出 `apps/api/static/index.html` + assets；`GET /` 返回 200 且为新 bundle；8766 上 `/api/tree` 的 AI Videos 段含 `rexue_gaoxiao=热血高校`。

No conflicts found in: interview/qa.md, findings/, final_specs/spec.md, validation/*

## Follow-up 158 — 2026-08-29 14:00:00
Source: user_input/follow_ups/202608.md - section 158
Summary: webapp 支持 PDF 预览——`.pdf` 进 tree、以 application/pdf + inline 提供、Reader 用 iframe 内嵌渲染。

Auto-updated:
- projects/ai_video_management/libs/common/exposed_tree.py — `.pdf` 加入 `MEDIA_EXTENSIONS`（刻意不进 `ALLOWED_EXTENSIONS`）。
- projects/ai_video_management/libs/application/dtos/media__dto.py — `MediaFileQdto` 增 `disposition` 字段。
- projects/ai_video_management/libs/application/queries/media__query.py — `.pdf → application/pdf`；`_INLINE_MEDIA_TYPES` 决定 inline / attachment。
- projects/ai_video_management/apps/api/routes/_helpers.py — `file_security_headers` 接收 disposition；补 RFC 5987 `filename*`（中文名不再被削成 `_.pdf`）。
- projects/ai_video_management/apps/api/routes/media__route.py — 透传 `qdto.disposition`。
- projects/ai_video_management/libs/infrastructure/readers/tree__reader.py — 新增 `pdf` 叶子类型。
- projects/ai_video_management/apps/ui/src/{types.ts,components/Sidebar.tsx,components/Reader.tsx,lib/linkResolver.ts,styles.css} — `pdf` 叶子类型 + 📄 图标 + `<iframe>` 预览 + `.pdf-view` 高度。
- projects/ai_video_management/tests/test_pdf_preview.py — 新增 5 个用例（media 非 text 白名单、叶子类型、inline、video 仍 attachment、RFC 5987 中文名）。

验证: 两个样例 PDF 在 `/api/tree` 为 `type=pdf`；`/api/media` 返回 200 `application/pdf` `inline; filename="_.pdf"; filename*=UTF-8''…` 且首字节为 `%PDF-`；video 仍为 attachment；`tsc -b` 0 + `npm run build` 通过；全量 backend 套件 31 failed（与基线持平，零新增）。


## Follow-up 159 — 2026-08-30
Source: user_input/follow_ups/202608.md - section 159
Summary: 导入功能新增 object 型道具的 `v{N}_{视角}` 子目录路由；脚本产物目录排除出重命名扫描；新增 drama_layout.props_dir()。

Auto-updated:
- libs/infrastructure/writers/downloads__writer.py — 新增 `_PROP_VIEW_PREFIX` /
  `GENERATED_DIR_NAMES` / `_prop_view_token` / `_match_prop_view` / `_match_view_any_prop`；
  move 循环在 prop 命中后向下细化到 view 目录、`_classify` 落空时兜底按视角词全剧唯一匹配；
  `prop_view` 并入 scene_plate 的覆盖语义；rename 调用追加 GENERATED_DIR_NAMES 排除；
  props 目录改用 drama_layout.props_dir()
- libs/common/drama_layout.py — 新增 `props_dir()`（flat root 或 `2_世界观人设/`），
  取代 `characters_dir(...).parent / "props"` 的脆弱推导
- tests/test_downloads_import_prop_views.py — 【新增】8 条：视角词解析、四视角各自落位、
  截断文件名仍能路由、重跑只覆盖自己那一张、无视角词的 prop 根资产留在根、
  跨 prop 同名视角词判歧义不落盘、第二个 object 的视角共存、脚本产物目录保住契约文件名

测试：新增 8 条全绿。全量 `pytest tests/` 31 红 228 绿——对同一组文件做 stash 基线比对，
改动前后红的条目与数量完全一致（downloads 相关 11 条 + seam/sub_type/api_security/
tree_walker/previz 20 条均为既有失败），本次改动**零回归**。

已知未修（记录以免重复排查）:
- tests/test_downloads_import_props.py 3 条 prop 多形态变体测试改动前即红，
  需导入端 + MediaRenamer 双端变体感知；view 子目录方案与该分支不相干，未触碰


## Follow-up 160 — 2026-08-30
Summary: 导入端支持「一个主体目录内多视图共存」：按视图键命名、重导只覆盖同名；重命名扫描对多视图目录放行。

Auto-updated:
- libs/infrastructure/writers/downloads__writer.py — 新增 `_view_key()`（取下载名首个
  空白分隔词、须以目录 token 开头、去浏览器重名后缀）；scene/prop 命中改为按视图键命名，
  并用 `_clear_named_media` 只覆盖同名那一张（不再清空整个目录）
- libs/infrastructure/writers/media__writer.py — 新增 `_folder_tokens()` 与
  `_SINGLE_IMAGE_FOLDER`；多视图主体目录里以目录 token 开头的文件名不再被塌成
  `{目录}{N}.ext`；单图目录（`v{N}_…` / `bg{N}_{方位}_{描述}`）行为不变
- tests/test_downloads_import_scene_views.py — 【新增】6 条：视图键解析、多视图共存、
  重导只覆盖同名、重命名不动视图名、更长的主体 token 优先、同目录 md 不受影响

顺带修复: tests/test_downloads_import_props.py 的 3 条「同一 prop 多形态变体互相覆盖」
长期失败测试现已通过——与本次是同一个机制

测试：baseline 31 红 228 绿 → 现 28 红 237 绿。失败集是 baseline 的子集，零回归；
新增 6 条全绿，修复 3 条


## Follow-up 161 — 2026-08-30
Summary: 修复主体目录被当单图 plate 清空的导入缺陷；新增 `bg{N}.{M}` 路由键与 scene_subject 落位。

Auto-updated:
- libs/infrastructure/writers/downloads__writer.py — `_SUBJECT_FOLDER`（两段形状）
  ∧ `_is_subject_folder`（含 `{目录名}.md`）双信号判据；`_SUBJECT_KEY = ^bg(\d+)\.(\d+)`；
  `_match_subject_any_scene`（`{N}` 歧义时报 unmatched 不猜）；新 kind `scene_subject`
  按视图键命名、只覆盖同名；plate 扫描跳过主体目录
- tests/test_downloads_import_scene_subjects.py — 【新增】7 条，含实地失败复现
  （三张导进去只活一张）与「两段 plate 无 md / 三段 plate 有 md」的判据边界

测试：baseline 31 红 228 绿 → 28 红 244 绿。失败集为 baseline 严格子集，零回归；
新增 16 条全绿，修复 3 条历史失败


## Follow-up 162 — 2026-08-30
Summary: 修复 scene_subject 路由键锚定开头导致的落名错误；落盘改为只用键命名。

Auto-updated:
- libs/infrastructure/writers/downloads__writer.py — `_SUBJECT_KEY` 由 `^bg(\d+)\.(\d+)`
  改为无锚定并用 `re.search`；`scene_subject` 的落盘名由「下载文本提取」改为
  「只用键 `bg{N}.{M}`」，对工具前缀/时间戳后缀免疫
- tests/test_downloads_import_scene_subjects.py — 用例改用**真实下载名**
  `ElevenLabs_image_gpt-image-2_bg1.1_广场正向 参考_ _2026-08-30T09_22_13.png`

端到端实测: 真实下载 → `bg1_广场/bg1.1.png`，moved 1 / renamed 0 / errors 0
测试：28 红 244 绿，失败集仍为 baseline 严格子集


## Follow-up 163 — 2026-08-30
Summary: 把「文件名带两个路由键时最左匹配胜出」写成契约并用真实双键文件名加回归测试。

Auto-updated:
- libs/infrastructure/writers/downloads__writer.py — 注释写明多键场景与
  「最左匹配是构造保证（路由键＝prompt 首行，必在 `参考:` 行之前）」
- tests/test_downloads_import_scene_subjects.py — 新增
  test_first_key_wins_when_the_name_carries_two，用真实即梦双键文件名

运维提示: follow-up 024/025 的写入端修复需**重启后端**才生效；
旧进程会把主体目录当单图 plate、每次导入清空整个目录


## Follow-up 164 — 2026-08-30
Summary: 排障——后端从 spec_coding clone 启动、加载旧 writers，导致所有导入修复"看起来没生效"。

根因: 机器上有 micro-drama-platform 与 spec_coding 两个同结构 clone。
进程用 micro-drama-platform 的 venv，但 `-m apps.api.main` 按启动 CWD 解析模块，
加载了 spec_coding 的旧 `downloads__writer.py`（0 处 `_SUBJECT_KEY`）；
数据根却是 micro-drama-platform ——「改代码没反应」与「文件确实被写坏」同时成立。

处理: 停 PID 43872，从 micro-drama-platform 重启；启动日志确认 WatchFiles 监视本 clone。

排查手法（记下来复用）: 拿一个只存在于新代码的符号在各 clone grep，
数量不同即证明服务加载错了源码树。同类前科见 follow-up 157 ui-served-from-wrong-repo-clone。


## Follow-up 165 — 2026-08-30
Summary: 路由键 `bg{N}.{M}` 改为 `bg{N}-{M}`；连字符避开点被当扩展名分隔符的歧义。

Auto-updated:
- libs/infrastructure/writers/downloads__writer.py — `_SUBJECT_KEY` 与 scene_subject 落盘命名改用连字符
- tests/test_downloads_import_scene_subjects.py — 全部用例同步（8 条全绿）


## Follow-up — 2026-08-30 18:10:00
Source: user_input/follow_ups/202608.md - UI 支持 .glb 显示与预览
Summary: `.glb`/`.gltf` 接入 media 通道，Reader 增加交互式 3D 预览。

Auto-updated:
- libs/common/exposed_tree.py — MEDIA_EXTENSIONS += `.glb` `.gltf`（树可见 + 可被 /api/media 服务）。
  与 `.pdf` 同理**刻意不进 ALLOWED_EXTENSIONS**，避免 /api/file 拿它当文本解码
- libs/application/queries/media__query.py — MIME 映射 `.glb`→`model/gltf-binary`、
  `.gltf`→`model/gltf+json`；两者加入 `_INLINE_MEDIA_TYPES`
  （`attachment` 会让浏览器直接下载而不是交给 model-viewer 取）
- libs/domain/value_objects/media__valueobject.py — MEDIA_EXTENSIONS_SET += `.glb` `.gltf`，
  使归档/删除/恢复命令（MediaPath）对网格生效
- apps/ui/package.json — 新增依赖 `@google/model-viewer`
- apps/ui/src/main.tsx — 副作用导入以注册 `<model-viewer>` 自定义元素
- apps/ui/src/model-viewer.d.ts — 【新建】自定义元素的 JSX 类型声明
  （tsc 看不见自定义元素；只声明实际用到的属性，不整体退化成 any）
- apps/ui/src/components/Reader.tsx — MODEL_EXTS + isModel 分派 + 预览分支
  （camera-controls / neutral environment / 归档删除按钮与其它媒体一致）
- apps/ui/src/styles.css — `.model-view` 样式
- tests/test_media_glb_preview.py — 【新建】4 条：扩展名归属（含"不得进 ALLOWED_EXTENSIONS"）、
  MediaPath 接受、glb 与 gltf 各自的 media_type + inline disposition

验证:
- 新测试 4 passed
- 既有 media/tree 测试 24 passed / 1 failed —— 失败项 `test_ai_videos_section_has_project_meta_for_wukong`
  找的是 `wukong_juexing`，而 `ai_videos/` 下只有 `wushen_juexing`，**为既有失败、与本改动无关**
- `npm run build`（含 `tsc -b`）通过
- 端到端实测真实文件 `props/sports_car/sports_car_raw.glb`（33.9 MB）：
  树可见 ✓ / MediaPath 接受 ✓ / media_type=model/gltf-binary ✓ / disposition=inline ✓


## Follow-up 166 — 2026-09-01
Summary: 新增 GET /api/health，报告进程实际加载的 writers 路径与新符号，终结"改了代码没生效"的进程考古。

Auto-updated:
- apps/api/routes/health__route.py — 【新增】只读端点，返回 downloads_writer / media_writer
  的 `__file__` 与 has_subject_routing / has_multi_view_rename
- apps/api/routes/__init__.py — 挂载 _health_router

背景: 本机有 micro-drama-platform 与 spec_coding 两个同结构 clone；
从错误 CWD 启动的服务会静默加载旧 writers、却写入另一个 clone 的数据。
用一次性探针剧（ai_videos/_probe）在真实服务上取证，确认服务仍是旧 writers。

未解: 8766 上有监听持续以 404 应答，但其 owner PID 无进程记录，
Stop-Process / taskkill 均报进程不存在；已停止尝试，需用户侧重启。

## Follow-up 160 — 2026-09-05
Source: user_input/follow_ups/202609.md - section 160
Summary: previz 重建脚本的文件名解析改为 `shot*_previz.py` 优先、`build_previz.py` 兜底（ai_video.md rule 4h §C）。

Auto-updated:
- `libs/infrastructure/writers/previz__writer.py` — 新增 `_build_script()`，`_rebuild()` 改用它；加 `BUILD_SCRIPT_GLOB` 常量

No conflicts found in: routes、application、UI（改动只在 writer 内部，签名与行为对旧目录不变）

## Follow-up 161 — 2026-09-06
Source: user_input/follow_ups/202609.md - section 161
Summary: 新增「选题调研」模块（`/research`）+ 落盘一份 100 条实测样本的 YouTube AIGC 系列排行数据集。

Auto-updated:
- `tools/yt_research.py` — 【新增】yt-dlp 探针：`search` / `channel`（flat，含 view_count）
  与 `meta`（含 like_count / upload_date / like_rate / vertical）三个子命令，输出 JSONL
- `tools/yt_series_build.py` — 【新增】落盘前把草稿里引用的每条视频**再实测一次**：
  解析不了或发布日期在窗口外的直接丢弃；`stats` 的中位数/总量由脚本算，不采信文字里的数字
- `ai_videos/_research/youtube_series.json` — 【新增】数据集：10 个系列 × 10 条实测样本
- `ai_videos/_research/README.md` — 【新增】数据来源、两条硬标准、复跑命令、局限
- `libs/infrastructure/errors/research__error.py` — 【新增】ResearchError（kind: bad_name /
  not_found / bad_json / bad_shape）
- `libs/infrastructure/readers/research__reader.py` — 【新增】只读 `ai_videos/_research/*.json`；
  数据集名走 `^[a-z0-9_]+$` 白名单挡穿越；坏 JSON 不拖垮列表
- `libs/application/queries/research__query.py` — 【新增】ResearchQuery（datasets / dataset / series）
- `apps/api/routes/research__route.py` — 【新增】GET `/api/research/datasets`、
  `/api/research/dataset/{dataset}`、`/api/research/dataset/{dataset}/series/{slug}`。
  **刻意没有写端点**——数据只能由离线实测生成，webapp 无法伪造它没测过的数字
- `apps/api/container.py` — 挂 research_reader（Singleton）+ research_query（Factory）
- `apps/api/routes/__init__.py` — 挂载 _research_router
- `libs/infrastructure/readers/tree__reader.py` — 系统文件夹中文名加 `_research` → 「选题调研」
- `apps/ui/src/lib/researchApi.ts` — 【新增】类型 + fetch + 四种排序 + 万/亿·百分比·时长格式化
- `apps/ui/src/components/ResearchPage.tsx` / `ResearchSeriesCard.tsx` /
  `ResearchVideoTable.tsx` / `ResearchText.tsx` — 【新增】页面、系列卡、样本表、
  `**粗体**`/`` `code` `` 行内渲染器（数据集正文用 `**` 标重点，直出会露出星号）
- `apps/ui/src/App.tsx` — 加 `/research` 路由
- `apps/ui/src/components/Sidebar.tsx` — 加「📊 调研」导航按钮；点树里的 `_research` 跳 `/research`
- `apps/ui/src/styles.css` — research 模块样式（沿用既有 light-theme token）
- `tests/test_research_reader.py` — 【新增】12 项：列表/查单集/穿越与坏名字/坏 JSON/坏结构
- `apps/ui/test/researchApi.test.ts`（9 项）、`apps/ui/test/researchText.test.tsx`（5 项）— 【新增】
- `projects/ai_video_management/README.md` — 加「选题调研模块」一节

调研方法（可复跑）:
14 个搜索视角广撒网（851 次工具调用、275 条实测视频）→ 聚成 18 个候选格式 →
15 个候选各深挖 12–16 条样本 → 每个候选过一次对抗式校验 → 3 个不同权重的排名器
独立排序 → 汇总。5 个候选在对抗校验中被淘汰（假频道多样性 / 集英社漫画分格侵权 /
克隆 13 位真人主播肖像与声音 / 搬运号数据 / 四门生意混装＋克隆在世真人声音）。
落盘前 100/100 条视频复核通过，0 条丢弃。

No conflicts found in: 其余 routes / application / infrastructure（改动全是新增文件，
只有 container、routes/__init__、tree__reader 的中文名表、App.tsx、Sidebar.tsx 是加行）

已知遗留（非本次引入）: 所有 SPA 路由（`/workflow`、`/actors`、`/drama`、`/research` …）
直接敲 URL 都是 404 —— `app_factory.py` 用的是 `StaticFiles(html=True)`，它只对目录路径
回落 index.html，没有 SPA catch-all。从 `/` 进去点导航一切正常。未在本次修复（会改动全局
路由行为，且与 161 的诉求无关），需要的话可以单独加一条 catch-all。

## Follow-up 162 — 2026-09-06
Source: user_input/follow_ups/202609.md - section 162
Summary: 调研模块从只读卡片列表升级为四视图工作台 + 详情抽屉，并新增可持久化的用户决定层；
顺带补上 SPA 深链接回落（因为视图状态进了 URL，刷新必须能还原）。

Auto-updated:
- `libs/infrastructure/writers/research__writer.py` — 【新增】工作区写入：
  `mark_series`（status/rating/note）、`mark_video`（bookmarked/note）。
  状态走 4 值白名单、评分 0-5、笔记 ≤4000 字；清空即删条目（不留空壳）。
  **落点 `{dataset}.workspace.json` 与数据集分文件**——重跑调研不会抹掉用户的判断
- `libs/application/commands/research__command.py` — 【新增】ResearchCommand
- `libs/application/queries/research__query.py` — 加 `workspace()`
- `libs/infrastructure/readers/research__reader.py` — `datasets()` 排除 `*.workspace.json`
  （否则用户的决定会被当成一个数据集列出来；已由测试锁住）
- `apps/api/routes/research__route.py` — 加 GET `/workspace`、
  PUT `/series/{slug}/mark`、PUT `/video/{video_id}/mark`
- `apps/api/container.py` — 挂 research_writer + research_command
- `apps/api/app_factory.py` — 【新增】`SpaStaticFiles`：非 `/api/*` 的 404 回落 index.html。
  `StaticFiles(html=True)` 只对目录路径回落，此前**每一个** SPA 路由
  （/research、/workflow、/actors、/drama、/bgm、/deleted）直接打开或刷新都是 404
- `apps/ui/src/lib/researchApi.ts` — 加 workspace 类型与读写、`flattenVideos`、`median`、
  `thresholds`、`quadrantOf`（象限阈值取本数据集自身的中位数，重跑后依然有意义）
- `apps/ui/src/components/ResearchPage.tsx` — 重写为工作台外壳：四视图 tab、
  workspace 状态与写入集中在此、compare 选择、详情抽屉（含 Esc 关闭）。
  tab 与打开的系列都进 URL，可深链接
- 【新增】`ResearchDashboard/ResearchScatter/ResearchScatterScale/ResearchDashboardMethod`
  — KPI + 象限散点（对数横轴，两条中位线切四象限，点大小=翻拍易度，填色=用户状态）
- 【新增】`ResearchSeriesGrid/ResearchSeriesGridCard/ResearchSeriesGridSpark` — 六维筛选、
  五种排序、卡内定状态/评分/加入对比、每卡 10 条样本的播放柱+赞率点
- 【新增】`ResearchSeriesDetail` + `Replication/Samples/Notes` 三个子视图 — 五个子 tab，
  样本行可加书签与写备注
- 【新增】`ResearchVideoExplorer/Toolbar/Model` — 100 条样本的可查询表，列排序、
  播放量背景条按当前筛选集归一、赞率前十分位高亮、页脚实时统计
- 【新增】`ResearchCompare/ResearchCompareRows` — 16 行属性转置矩阵，数值行标「最佳」并画条
- 【删除】`ResearchSeriesCard.tsx`、`ResearchVideoTable.tsx` — 被上述视图取代，已无引用
- `apps/ui/src/styles.css` — 五个视图 + 外壳 + 抽屉样式（全部走既有 token，零硬编码色）
- `tests/test_research_workspace.py` — 【新增】11 项，含「重生成数据集后决定仍在」
- `tests/test_spa_deeplink.py` — 【新增】10 项，含「未知 /api 路径仍是 JSON 404」
- `apps/ui/test/researchViews.test.tsx` — 【新增】8 项，五个视图对**真实数据集**渲染，
  锁住：100 条样本、全部在窗口内、零 `<img>`（CSP img-src 'self'）、正文无残留 `**`
- `projects/ai_video_management/README.md` — 更新调研模块一节

自查发现并修掉的两个真问题:
1. 工作区文件被 `datasets()` 当成数据集列出来（UI 上多出一个 "youtube_series.workspace" 页签）。
2. 详情面板是 `height:100%`，直接内联渲染会掉到长列表底部、点开像没反应——改为抽屉容器。

No conflicts found in: 其余 routes / application / infrastructure；改动集中在 research 一族
与 app_factory 的静态挂载，既有端点行为不变（已由全量回归确认）。

## Follow-up 163 — 2026-09-06
Source: user_input/follow_ups/202609.md - section 163
Summary: Suno 归入已有工具；新增基于实测新号爬升 + YPP 门槛的半年收益模型与「收益预估」视图；
数据集改为按月组织，左侧导航做成 调研结果 › 月份 › 10 大分类 三层。

Auto-updated:
- `ai_videos/_research/youtube_series.json` → `2026-09.json` — 按月组织，新增
  `group`/`month`/`owned_tools` 字段；4 处 Suno「需新增」改为「已有」，
  相关 `stack_fit`/`blockers` 同步
- `ai_videos/_research/2026-09_links.md` — 【新增】100 条样本的完整链接（含播放/赞率/日期）
- `tools/yt_revenue_model.py` — 【新增】收益模型。**主导项是 YPP 门槛不是 RPM**：
  先按实测的「每 110 播放 ≈ 1 订阅」与「时长 × 30% 完播」算订阅与观看小时，
  求门槛通过月份，只对通过之后的播放计费，再扣 1 个月审核期与 $100 起付线。
  爬升形状按实测回填（前两月累计仅 2%/6%）。全部中间量写进数据集，UI 可自证算法
- `libs/infrastructure/readers/research__reader.py` — dataset id 允许 `-`（月份键）；
  `datasets()` 额外返回 `group`/`month`/`series[]`，供导航直接构树
- `apps/ui/src/components/ResearchNav.tsx` — 【新增】侧栏 API 驱动子树
  （调研结果 › 月份 › 分类），点分类进 `/research?dataset&series`
- `apps/ui/src/components/Sidebar.tsx` — `_research` 展开时挂载 ResearchNav
- `apps/ui/src/components/ResearchRevenue.tsx` — 【新增】「收益预估」视图：
  低/中/高三档 × 播放/订阅/门槛月/美元区间，逐条可展开看播放与 RPM 的依据，
  并列出模型全部假设与政策原文（含 2027-02-01 门槛翻倍）
- `apps/ui/src/components/ResearchPage.tsx` — 加「收益预估」tab
- `apps/ui/src/lib/researchApi.ts` — 加 revenue 类型、`formatUsd`、导航字段
- `appsts/ui/test/researchViews.test.tsx` — 加 2 项：门槛逻辑自洽
  （门槛没过 ⇒ 收入必须为 0；计费播放 ≤ 总播放；播放更多不可能赚更少）+ 视图渲染
- `apps/ui/src/styles.css` — 导航子树 + 收益视图样式

调研结论（实测 190+ 个「近 10 个月内从零开号」的同赛道频道 + 8 个市场的 RPM 取证）:
**中位情形下 10 个系列有 9 个在 6 个月内 AdSense 收入为 $0**——不是没人看，是过不了
1000 订阅 + 4000 观看小时。唯一中位就能过门槛的是 #5 百合连载（第 4 个月过，$360–1200）。
乐观情形下有 5 个能开始产生收入。另：`english-ai-fullmovie-microdrama` 的正确记法是
**负数**（单集生成成本 $150–1200，中位集广告收入 $2–75）。

No conflicts found in: 其余模块；改动集中在 research 一族与 Sidebar 的一处挂载点。

## Follow-up 164 — 2026-09-06
Source: user_input/follow_ups/202609.md - section 164
Summary: 详情面板从遮罩抽屉改为主区域内联；调研按「半年回报」重新生成，<$100 剔除。

Auto-updated:
- `apps/ui/src/components/ResearchPage.tsx` — 详情不再是 overlay：选中系列时主区域
  渲染详情、未选中时渲染当前 tab 视图。移除 drawer 与背景遮罩
- `apps/ui/src/styles.css` — 删 `.research-drawer*`，改 `.research-detailhost` 内联容器
- `ai_videos/_research/2026-09.json` — **整体重新生成**。旧的 10 个（按点赞率排）作废，
  新的 5 个按 6 个月美元回报排序，全部 ≥ $100
- `ai_videos/_research/2026-09_links.md` — 随之重生成（50 条实测样本）
- `tools/yt_revenue_model.py` — 订阅转化率改为 **per-format**（`views_per_sub` 可按系列覆盖）。
  实测 49（美国老年福利）到 730（印地怀旧），差 15 倍；用全局 110 会把 #3 算成 $0
- `tools/yt_series_build.py` — 解析失败项以更小批次、更低并发重试两轮再判定
  （本轮 12 条「失败」中 8 条实为限流，重试后全部拿到；不加这一步会把真证据当脏数据丢）
- `apps/ui/test/researchViews.test.tsx` — 断言改为从数据集派生（系列数/样本数不再硬编码 10）

调研结论（6 个视角重新发现 23 个候选 → 对抗校验砍 17 个 → 5 个入选）:
| # | 系列 | 6个月中位回报 | 置信 |
|---|---|---|---|
| 1 | AI 原创长片（奇幻/科幻 Full Movie） | $1,850–6,475 | 中 |
| 2 | 慢速英语学习故事长视频 | $1,776–5,920 | 高 |
| 3 | 美国老年福利·社保医保税务解读 | $880–2,640 | 中高 |
| 4 | 90 年代印度乡村童年怀旧 | $400–1,400 | 中 |
| 5 | 印地/乌尔都语蔬菜拟人苦情剧 | $262–1,050 | 中低 |

关键教训：**换排序指标必须重做发现，不能在旧榜上过滤**——旧榜 10 个用回报模型重算，
9 个是 $0，因为「点赞率高」和「新号能在 4 个月内过 YPP 门槛」几乎不相关。
韩语 AI BL 虽算术过线，但 10 条样本仅 6 条可复核 + 2027-02 门槛翻倍会归零 + 用户
不懂韩语无法校验台词，本轮不列。

No conflicts found in: 后端 research 一族（数据 schema 未变，仅内容重生成）。

## Follow-up 165 — 2026-09-09 09:00:00
Source: user_input/follow_ups/202609.md - section 165
Summary: 剧根由「`ai_videos/` 下单层目录」放宽为「2 段或 3 段」，支持 `ai_videos/{series}/{episode}/` 系列嵌套；判定集中到新模块 `drama_ref`，后端向 UI 显式标记 `is_drama` / `series` 节点。

Auto-updated:
- `libs/common/drama_ref.py` — **新增**。`is_series_dir` / `series_dirs` / `drama_dirs` / `drama_depth` / `drama_root_rel` / `split_drama_rel`。系列判据＝目录下有 `series.json`；成员剧仍从文件系统派生。
- `libs/domain/value_objects/drama__valueobject.py` — `DramaPath` 由「恰好 2 段」放宽为 2–3 段（纯形状校验，无文件系统访问）；`drama_name` 取末段，新增 `series_name`。
- `libs/common/exposed_tree.py` — `ai_video_dirs()` 改用 `drama_ref.drama_dirs()`（系列展开成成员剧、丢掉 `_` 系统库）。
- `libs/common/sub_type_lookup.py` — `project_name` 接受多段 key（`huangye_shenghuo/hy2`）。
- `libs/common/drama_layout.py` — `shot_tree_for()` 新增 `drama_depth` 参数，`rel_parts` 的剧内起点不再写死 2。
- `libs/infrastructure/readers/tree__reader.py` — 识别 series 目录，产出 `type: "series"` 节点（`display_name` 取 `series.json.name_zh`），成员剧与 `_series/` 共享目录挂在其下；drama 节点新增 `is_drama: true`；`sub_type_lookup` 改传多段 drama key；`_walk_filtered` 新增 `dirs=False`。
- 路径守卫改用 `drama_ref.drama_depth()`（10 个文件）：`character__reader` / `drama_episodes__reader` / `character_video__writer`(4 处) / `drama_takes__writer` / `episode__writer` / `episode_takes__writer` / `episode_bgm__writer` / `episode_subtitle__writer` / `production__writer` / `subtitle_batch__writer`。
- `libs/infrastructure/writers/media__writer.py` — `_validate_drama` 接受 2/3 段剧根，**并显式放行 `ai_videos/_*` 系统库**（DownloadsImporter 的表演库/演员库/BGM 库导入走同一入口）。
- `libs/infrastructure/writers/casting__writer.py` — 5 处全剧扫描改用 `drama_ref.drama_dirs()`；新增 `_drama_key()`，输出的 `drama` 字段改为相对 `ai_videos/` 的多段 key（UI 会拼回 `ai_videos/{key}`）。
- `libs/infrastructure/readers/bgm_reference__reader.py` — 同上扫描与 key 处理。
- `apps/ui/src/types.ts` — `TreeNodeType` 新增 `"series"`；`TreeNode` 新增 `is_drama?: boolean`。
- `apps/ui/src/lib/dramas.ts` — 新增 `collectDramaNodes()` / `dramaRootOf()`（按 `is_drama` 标记走）；`extractDramas` 与 `_findDramaNode` 改用它们；删掉按深度找 section 的 `findAiVideosSection`。
- `apps/ui/src/components/Sidebar.tsx` — `isDrama` 改读 `node.is_drama`，不再按 `path.split("/").length === 2` 推断。
- `apps/ui/src/components/CastingView.tsx` — 剧根由「切前 2 段」改为「剥掉 `casting.md` 与可选的 `2_世界观人设/`」。

回归:
- 全量 `pytest tests`：改动前 28 失败 / 261 通过，改动后 **27 失败 / 305 通过**，逐条 diff 无新增失败。
  中途一度引入 3 个 `test_downloads_import_performances` 失败（系统库被当成非剧拒收），已按上方
  `_validate_drama` 的系统库放行修复。
- 残留的 3 个 `wukong_juexing` 相关失败为**改动前既有**（该剧目录已不存在），与本次无关。
- `npx tsc --noEmit` 通过。

No conflicts found in: `apps/api/`（路由层只透传 rel 路径）、`libs/application/`（命令/查询层不解析路径深度）

## Follow-up 166 — 2026-09-12 12:00:00
Source: user_input/follow_ups/202609.md - section 166
Summary: 跨片复用资产的快捷链接 —— `*.link.json` 渲成 UI 里可预览的叶子。

Auto-updated:
- `libs/common/asset_link.py` — **新增**。`LINK_SUFFIX` / `is_link_file()` / `read()`；
  target 必须在 `ai_videos/` 沙箱内、必须是真实文件、不能是 symlink，解析失败返回 None（不抛）。
- `libs/infrastructure/readers/tree__reader.py` — `_walk_filtered` 识别 `*.link.json`，
  新增 `_link_leaf()`：复用 `_leaf_for(target)` 生成节点（于是 type/预览/媒体服务全部照旧），
  再覆盖 `name` 并挂 `is_link` / `link_at` / `link_note`；解析不了就退回按普通 json 显示。
- `apps/ui/src/types.ts` — `TreeNode` 新增 `is_link?` / `link_at?` / `link_note?`。
- `apps/ui/src/components/Sidebar.tsx` — 链接叶子前加 🔗 图标，`title` 取 `link_note`。

回归: `pytest tests` **24 failed / 308 passed**，与改动前基线逐条一致，无新增失败；
`npx tsc --noEmit` 通过。

No conflicts found in: `/api/media`（链接节点的 path 就是目标的 path，媒体层无需感知链接）

## Follow-up 167 — 2026-09-13
Source: user_input/follow_ups/202609.md - section 167
Summary: 修人物视频抽帧的 extraction failed —— `@staticmethod` 里引用 `self` 的回归（8907992 系列化重构遗留）。

Auto-updated:
- libs/infrastructure/writers/character_video__writer.py — `_is_under_character_folder`
  （`@staticmethod` 却用 `self._resolver.root` → 必然 NameError）提成模块级
  `is_under_character_folder(root, rel)`；`CharacterVideoTruncator` 与
  `CharacterViewExtractor` 两个调用点都改为传 `self._resolver.root`；
  顺手收紧 `characters/` 位置判断为「剧根深度 或 剧根深度+1」
- tests/test_character_video_path_guard.py — 新建回归测试（11 例，全绿）

Verified:
- 复现：`NameError: name 'self' is not defined`
- 修后端到端跑通 hy3 的 `c1_砌炉的老人.mp4` → `views/` 下 5 个产物
  （front 0.5s / side 2.0s / back 3.5s 三张 PNG + audio.mp3 + trim2s.mp4），`failures: []`
- 全项目扫了一遍「staticmethod 里引用 self/cls」，**全仓只有这一处**
- 全量 pytest：24 failed / 319 passed；**24 个失败全部预先存在**
  （seam_smart_interpolation · sub_type_lookup · tree_walker · api_security，
  均不 import character_video；git stash 掉本次改动后同样失败）

## Follow-up 168 — 2026-09-13 17:30:00
Source: user_input/follow_ups/202609.md - section 168
Summary: 同一主体的多视图（p3-1 / p3-2）导入时都落成目录名、互相静默覆盖；抽出共用路由键模块修两端。

Auto-updated:
- projects/ai_video_management/libs/common/asset_key.py — 新建：`folder_key()` / `view_key_in()`，
  路由键逻辑的唯一出处；期望前缀只从**目录名**取，键在 stem 里任意位置搜（`(?<![A-Za-z0-9])`
  边界，杜绝 `gpt-image-2` 误命中）
- projects/ai_video_management/libs/infrastructure/writers/downloads__writer.py —
  `prop`/`scene`/`character` 命名分支改走 `asset_key.view_key_in()`；
  `_clear_named_media` 分支扩到四类；`_iter_downloads` 改按 `(mtime, name)` 排序（同键最新 take 胜）
- projects/ai_video_management/libs/infrastructure/writers/media__writer.py —
  `_plan_folder` 在 multi_view 目录里先按路由键归一，取代原先折叠成顺序相关 `{folder}{N}` 的行为
- projects/ai_video_management/tests/test_asset_routing_key_collision.py — 新建回归测试（5 例）

Verified:
- 16/16 绿（本测试 5 例 + follow-up 167 的 character-video guard 11 例）
- 端到端：hy3 的 Downloads 队列实跑导入 —— 6 个文件，`unmatched: []`、`errors: []`；
  `p3-2` 正确落成 `props/p3_抹泥板与黏土壁炉/p3-2.png`（修复前会变成 `p3_抹泥板与黏土壁炉.png`）
- normalise 通道复查：hy3 全部 22 个已按键命名的资产全部走 `skipped`，零误改
- `tests/test_downloads_import_scene_plates.py` 的 4 个失败为**预先存在**（`git stash` 验证过），
  引用的是不存在的 `wukong_juexing` 剧

No conflicts found in: interview/qa.md, findings/dossier.md, final_specs/spec.md, validation/*

## Follow-up 169 — 2026-09-17 23:20:00
Source: user_input/follow_ups/202609.md - section 169
Summary: `.glb` 白模已在 `ai_videos/` 产出（sk1 `props/*/whitemodel/raw.glb`），但只有单文件页能预览；补全树/侧栏/主体卡片三处露出。

Auto-updated:
- projects/ai_video_management/libs/infrastructure/readers/tree__reader.py — 加 `_MODEL_EXTENSIONS`，
  `.glb`/`.gltf` 叶子类型从兜底 `file` 改为 **`model`**
- projects/ai_video_management/apps/ui/src/types.ts — `TreeNodeType` 加 `"model"`
- projects/ai_video_management/apps/ui/src/components/Sidebar.tsx — 叶子类型判定收敛成
  `FILE_LEAF_TYPES` / `LEAF_TYPES` 两个集合（原地复制了 5 份），`model` 记为可点叶子 + 🧊 图标
- projects/ai_video_management/apps/ui/src/lib/linkResolver.ts — `collectFilePaths` 保留 `model` 叶子。
  **改叶子类型引出的真回归**：`knownPaths` 是 sibling-media / 链接解析的过滤底表，漏改会让 `.glb`
  从"能显示"退成"完全不可见"（浏览器实测抓到后补的）
- projects/ai_video_management/apps/ui/src/components/SiblingMedia.tsx — `.glb`/`.gltf` 进 `MEDIA_EXTS`
  （tile 渲 `<model-viewer loading="lazy">`）；新增 `findSubfolderModels` + 「🧊 3D 白模」一节，
  把下一层子目录的网格（`whitemodel/raw.glb`、`model/model.glb`）提到主体卡片上，
  只捞网格不捞图、跳过 `renders/`/`archive/`，一个网格只出现在一个 tile 里
- projects/ai_video_management/apps/ui/src/model-viewer.d.ts — 补 `loading` 属性类型
- projects/ai_video_management/apps/ui/src/styles.css — `.sibling-media-item model-viewer` 显式宽高
  （custom element 无固有尺寸，不给就塌成 0 高 = 空白）+ 深色底（白模材质被剥光，浅底上白对白）
- projects/ai_video_management/tests/test_media_glb_preview.py — +2 例
- projects/ai_video_management/apps/ui/test/siblingModels.test.ts — 新建，5 例
- projects/ai_video_management/README.md — 新增「3D 白模预览」条目
- projects/ai_video_management/apps/api/static/ — 重新 build（webapp 走已构建的 bundle）

Verified:
- 后端全量 337 passed / 24 failed；24 例为**预先存在**（引用已不存在的 `wukong_juexing` 等），
  用 `HEAD` 版 `tree__reader.py` 对照跑过，改前改后同一份
- 前端 `tsc -b` 零错；`siblingModels.test.ts` 5/5 绿
- 端到端（真浏览器，127.0.0.1:8766）：sk1 `p19_独轮串车.md` 出「🧊 3D 白模」节、独轮车白模可拖转；
  `whitemodel/raw.glb` 单页全幅可转；`sports_car.md` 同 folder 4 个 `.glb` 各成 tile；
  侧栏 `raw.glb` 显示 🧊 且可点；`/api/media` 返回 `model/gltf-binary` 2.9MB

Known gap (未改，待用户定夺):
- `.glb`/`.gltf` 被 `.gitignore` 忽略，且不在 `tools/assets/scanner.py` 的 `MEDIA_EXTENSIONS` 里
  → 白模不进 git 也不进 R2，只存在于生成它的那台机器上。要跨机器可见需显式把两个后缀
  加进 scanner（会开始往 R2 上传，属独立决定）。

No conflicts found in: interview/qa.md, findings/dossier.md, final_specs/spec.md, validation/*

## Follow-up 170 — 2026-09-19 16:10:00
Source: user_input/follow_ups/202609.md - section 170
Summary: /api/tree 42s → 4s（walk 18.5s → 2.2s），vite 代理不再超时；输出逐节点验证与改前完全一致。

Auto-updated:
- libs/infrastructure/readers/tree__reader.py — `_rel()` 改成字符串切片。原实现对**每个节点**跑 `Path.resolve().relative_to(root)`，而 `ExposedTree` 构造时已经 resolve 过 root、walker 又显式跳过 symlink，两步的结果恒等于切掉前缀——代价却是 42,034 次 `nt._getfinalpathname`（9.5s）加 `relative_to` 内部 8.3s，合计占整个 walk 的 68%。resolve 版本保留为「路径不在 root 下」的兜底，那是切片答不了的唯一情形
- libs/infrastructure/readers/tree__reader.py — `_walk_filtered()` 由 `Path.iterdir()` 改 `os.scandir()`。Windows 的目录枚举本来就带着 is_dir / is_file / is_symlink，从 DirEntry 上读是免费的；`Path` 形式每个条目打五次 `nt.stat`，全树 106,926 次、5.1s。`is_dir` 在此只问一次，以 bool 往下传

验证：
- **输出逐节点等价**——把改前版本还原成模块与新版同进程各跑一次 `build()`，`old == new` 深比较通过（含子节点顺序）。节点数 20,573 不变
- **测试无回归**——同一套 `pytest tests/` 在改前 / 改后失败集合**逐条相同**（23 failed / 337 passed）。这 23 条与本改动无关：`test_seam_smart_interpolation`(14)、`test_downloads_import_scene_plates`(4)、`test_api_security_three_shapes`(2)、`test_sub_type_lookup`(2)、`test_tree_walker_consumer_walk`(1)，后三处里有 3 条是在找 `wukong_juexing`，而盘上的剧叫 `wushen_juexing`（早年改名后测试没跟上）
- **实测**：`build()` 18.48s → 2.21s；`/api/tree` over HTTP 42.1s → 3.9–4.5s；整个后端测试套件 274s（单文件）→ 22s（全量）

归因记录（留给下次）：序列化层是干净的，不要往那边找——`jsonable_encoder` 0.35s、`json.dumps` 0.15s、pydantic 校验 dict[str, Any] 0.00s。慢的全在文件系统遍历。

未做：`/api/tree` 仍是 2.9 MB / 20,573 节点的一次性全量响应，前端 `App.tsx` 每次 `refreshKey` 自增（保存、删除、导入、改名）都整棵重取。真正的下一步是增量或按需展开，不是继续压常数；本轮只解掉阻塞。

No conflicts found in: final_specs/spec.md, validation/, apps/ui/（前端未改）

## Follow-up 171 — 2026-09-19 23:10:00
Source: user_input/follow_ups/202609.md - section 171
Summary: `⏮ 生成末帧` 没丢，只是从没出现在 mp4 单文件视图上；按同行另外三个抽帧按钮的形状补齐。

先确认「是不是真被删了」：
- `apps/api/routes/frame__route.py` `POST /api/extract-last-frame` — 在
- `libs/application/commands/frame__command.py` `FrameCommand.extract_last_frame` — 在
- `libs/infrastructure/writers/frame__writer.py` `FrameExtractor.extract_last_frame` +
  `_copy_to_next_shot_firstframe` / `_next_shot_folder` — 在
- `apps/ui/src/components/SiblingMedia.tsx` 媒体卡上的 `⏮ 生成末帧` — 在
- `git log -S"生成末帧"` 只有一条 e0380a2（新增），没有删除提交
- 盘上证据：`sk1/…/shot01/shot01_lastframe.png` 与 `shot02/shot02_firstframe.png`
  是今天 18:30 同一次点击产出的，功能本身能跑

真正的缺口：`Reader.tsx` 的 mp4 单文件视图里，同一个 `.reader-media-actions` 行
已经挂了 🎞 Extract Frames（所有视频）/ 🖼 提取三视图（character 视频）/
🧭 截取方向背景图（scene 视频），**唯独 shot 视频的末帧按钮没有**。于是从 mp4 页面看
「四个抽帧入口少了一个」，像是被删。按钮此前只能从 `shotNN.md` 往下翻到媒体卡才够得着。

Auto-updated:
- apps/ui/src/components/Reader.tsx — 加 `showLastFrameBtn`（gate = `isShotVideoPath`，
  与另外两个 gate 同构）+ `extractingLastFrame` state + `onExtractLastFrameClick`；
  按钮并入 `mediaActionsBusy`，复用 `.reader-media-extract-btn` 样式
  （`reader-media-views-btn` / `-plates-btn` 两个类在 styles.css 里根本没有规则，
  跟着它们走只会多一个没样式的按钮）
- apps/api/static/assets/* — `npm run build` 重出 bundle（`tsc -b` 通过），
  `index-*.js` 里 `生成末帧` 由 1 处变 2 处（SiblingMedia + Reader）

验证：
- `npm run build` 通过（含 `tsc -b` 类型检查）
- `npm test`：64 passed / 2 failed，失败两条都在 `test/dramas.test.ts`（`extractDramaAssets`
  的 drama 作用域），与本改动无关——本轮只动 Reader.tsx，`lib/dramas.ts` 未改

No conflicts found in: final_specs/spec.md, validation/, 后端（route / command / writer 均未改）

## Follow-up 172 — 2026-09-20 00:20:00
Source: user_input/follow_ups/202609.md - section 172
Summary: 系列共享角色（`_series/characters/`）的三视图/截取/批量提取全部报 `not_a_character_video`；
在 `drama_ref` 新增 `asset_root_depth()` 区分「剧根」与「资产拥有者」，资产类校验改问它。

复现（改前，打到真实运行的 8766）：
```
POST /api/extract-character-views {"path":"ai_videos/shikong_lvxing/_series/characters/c4_艾拉/c4-2.mp4"}
400 {"detail":{"kind":"not_a_character_video"}}
```

根因：`drama_depth()` 对 `ai_videos/{series}/_series/…` 返 None，这是**它自己的正确行为**
（`_series` 不是一部剧，分集/成片/字幕/BGM 的校验依赖这一点），但资产不按集归属——
被多集复用的角色唯一的家就是 `_series/characters/`（CLAUDE.md § AI video rules, 2026-09-15）。
两个不同的问题（「谁是一部剧」vs「谁拥有这份资产」）此前共用一个答案，于是共享角色全线不可用。
前端 `CHARACTER_VIDEO_PATH_RE` 允许 `_series`，所以按钮照常渲染、点下去才 400——
同一条规则前后端各一份实现，只有前端跟上了 2026-09-15 的规则。

Auto-updated:
- libs/common/drama_ref.py — 新增 `asset_root_depth()`：先问 `drama_depth`，None 时再认
  `ai_videos/{series}/_series`（要求 `parts[1]` 非 `_` 开头且该目录真有 `series.json`）。
  放在 `drama_ref` 是因为 CLAUDE.md 规定这是唯一允许解析剧根的地方；`drama_depth` 语义不动，
  分集类调用者（episode / takes / subtitle / bgm / production 六处）一个都不受影响
- libs/infrastructure/writers/character_video__writer.py — `is_under_character_folder`
  与 `_validate_characters_dir` 改问 `asset_root_depth`（修好 truncate / extract-views / extract-all 三个按钮）
- libs/infrastructure/readers/character__reader.py — `_validate_characters_dir` 同步
- tests/test_character_video_path_guard.py — 原来把
  `ai_videos/my_series/_series/characters/c1_x/a.mp4` 写在 REJECTED 里、注释「系列自己的共享目录不是一集」，
  **这条断言本身是错的**（2026-09-15 之后共享角色只能住那儿），移入 ACCEPTED；
  补 `_series/a/b/characters/…` 的边界用例；fixture 建出 `_series/characters/c4_艾拉/`

验证：
- 改后同一个 POST 返 200，`views` 3 张 + `audio` + `trim`，`failures: []`，盘上 5 个文件落在
  `_series/characters/c4_艾拉/views/`
- `tests/test_character_video_path_guard.py` + `test_series_shared_asset_import.py`：23 passed
- 全量 `pytest tests/`：24 failed / 338 passed。这 24 条与本改动无关：
  `test_seam_smart_interpolation`(14)、`test_downloads_import_scene_plates`(4)、
  `test_api_security_three_shapes`(2)、`test_sub_type_lookup`(2)、`test_tree_walker_consumer_walk`(1)
  是 follow-up 170 已记录的同一批；新增的 `test_previz_render::test_status_endpoint_rejects_paths_outside_previz`
  是 previz 的错误码命名不一致（`invalid_path` vs 期望的 `invalid_previz_path`），
  previz 源码这轮一行未动（`git status` 里只有 previz 的 `.txt` 产物）

留给下次：**前后端对同一条路径规则各写一份 gate**，是这个 bug 能存在的结构原因——
前端 regex 放行、后端 depth 判定拒绝，症状就是「按钮在、点了报错」。
CLAUDE.md § General coding rules「一个名字只有一处定义」说的就是这件事，
但路径**形状**规则目前没有共享出处；真要根治得让前端 gate 由后端吐的能力位驱动，
而不是再维护一条镜像 regex。本轮没做，范围之外。

No conflicts found in: final_specs/spec.md, validation/, apps/ui/（前端 gate 本来就是对的）

## Follow-up 173 — 2026-09-25 08:10:00
Source: user_input/follow_ups/202609.md - section 173
Summary: scene 树节点加路由键前缀（bg4 / bg1-1 / bg172-a01 / bg172-a01-1）、`_assets` 资产库与 GLB 在树里可见、下载导入按同一键归位（含嵌套布局与资产三视图）。

Auto-updated:
- projects/ai_video_management/libs/common/scene_key.py — 新增：scene 路由键唯一语法（`bg{N}` / `bg{N}-{M}` / `bg{Z}-a{NN}` / `bg{Z}-a{NN}-{i}`），
  `label()` 给树、`first_key()`（文件名里**最左**的键）给导入，两端读同一处定义
- projects/ai_video_management/libs/infrastructure/readers/scene_registry__reader.py — 新增：`scenes/registry.toml` 全仓唯一解析处，
  `kind = "zone_whole"` 行 → 区目录的键（按 mtime 缓存；toml 坏了不报错、只是不加前缀）
- projects/ai_video_management/libs/infrastructure/readers/tree__reader.py — `scenes/` 下带键节点标签 ＝ `{键} {名}`，**只按名字、不读 H1**
  （主体卡 H1 是「广场 · Seedance 主体」，前一版把嵌套主体都标成了「Seedance 主体」）；区目录挂区级主体键（`bg172 艾尔文森林`），大陆不加；
  `_assets` → 资产库、`_blender` → 3D 场景、`assets` → 本场景资产；`SceneRegistryReader` 经 DI 注入
- projects/ai_video_management/libs/common/exposed_tree.py + libs/application/queries/media__query.py — 新增 `DOWNLOAD_ONLY_EXTENSIONS = {.blend}`：
  树里可见、`/api/media` 以 attachment 下发，但**不算 media**（导入不扫 Downloads 里的 .blend、重命名一趟不碰）
- projects/ai_video_management/libs/common/asset_link.py — root 的 `resolve()` 按 root 缓存：每个 bg 的 `assets/` 下 4818 个 `.link.json`
  让 `/api/tree` 从约 5s 涨到约 10s，其中一半是重复 resolve 同一个 root；改后回到约 5.4s（cProfile 实测）
- projects/ai_video_management/libs/common/series_shared.py — 一趟扫描同时给出主体目录与 `_assets` 资产库（不进主体、不进资产库）；新增 `scene_asset_dirs()`
- projects/ai_video_management/libs/infrastructure/readers/scene_route__reader.py + daos/scene_route__dao.py — 新增 `SceneKeyRouter`：
  `bg{N}_{主体}` → 主体目录 `{目录名}.png`（`_` 后须是主体名或其截断）；`bg{N}-{M}` → `bg{N}-{M}_…/` 视图目录 `{视图目录名}.png`（视图卡原话「导入按它归位本 folder」），
  无视图目录则照旧 `bg{N}-{M}.png`；`bg{Z}-a{NN}-{i}` 图 → 资产目录，文件名取资产卡 ```text 块首行，缺则 正面/侧面/背面；`bg{Z}-a{NN}*.glb` → `mesh/{键}.glb`。同号两处一律不猜
- projects/ai_video_management/libs/infrastructure/writers/downloads__writer.py — 接入 `SceneKeyRouter`；scene 键出现在候选词之前时 scene 键赢
  （真实数据干跑 2371 个键名，旧逻辑有 4 个被角色/道具抢走：`bg19_加瑞克的小屋`→`c18_加瑞克`、`bg1-4_溪岸_石拱桥`→`p2_石拱桥`、`bg22_霍格山`→`c12_霍格`、`bg279_巴拉尔废墟`→`c9_拉尔`），
  shot 匹配永不被覆盖；GLB 只按资产键进 `mesh/`，不进任何 bg / 视图 / `_blender/`（2026-09-25 用户定调：一个 GLB 只装一个物件）；
  重命名一趟排除 `_blender / planning / ref / _assets / mesh`（`GENERATED_DIR_NAMES`）
- projects/ai_video_management/apps/api/container.py — 注入 `SceneRegistryReader`、`SceneKeyRouter`
- projects/ai_video_management/apps/ui/src/components/Reader.tsx — `.blend` 走只下载视图（原先点开会去 `/api/file` 报 415）
- projects/ai_video_management/apps/ui/src/components/Sidebar.tsx — 行 key 优先 `link_at`：link 叶子的 `path` 是目标，多块指向同一资产时 React key 重复
- projects/ai_video_management/README.md — follow-up 173 一条（标签规则 / 固定标签 / 导入路由表 / 重命名排除）
- tests/test_tree_scene_key_labels.py（新，8）、tests/test_downloads_import_scene_keys.py（新，12）；
  tests/test_tree_display_name_zh.py::test_scene_plate_md_leaf_no_display 与 tests/test_media_glb_preview.py 各改一条断言到新契约
  （plate md 得键标签而非 H1；`.blend` 从「隐藏」改为只下载叶子）

验证：真实 shengji_zhilu 干跑（804 主体 / 442 资产的全部锚点、视图目录、资产卡首行与 GLB 共 2371 个文件名）0 误路由。全量 `pytest`：改前 25 failed / 338 passed，改后 24 failed / 359 passed。剩下 24 条全是改前就挂的、与本改动无关：
`test_seam_smart_interpolation`(14)、`test_downloads_import_scene_plates`(4，`s{N}_bg{N}_` 旧命名)、`test_api_security_three_shapes`(2)、
`test_sub_type_lookup`(2)、`test_tree_walker_consumer_walk`(1)、`test_previz_render`(1)；少掉的那 1 条是 `test_scene_plate_md_leaf_no_display`
（前一版未提交的树改动弄挂的，本轮按新契约改断言）。UI：`tsc` 0 错、`npm run build` 通过。

留给下次：重命名一趟此前已经在现场改坏过文件，名字回不去、本轮没动：
`shikong_lvxing/sk1/2_世界观人设/scenes/bianjing/_blender/_blender1–5.png`、`shikong_lvxing/sk2/2_世界观人设/characters/c21_安杜因/ref/ref1–5.jpg`。

No conflicts found in: final_specs/spec.md, validation/

## Follow-up 174 — 2026-09-25 09:55:00
Source: user_input/follow_ups/202609.md - section 174
Summary: 区级资产库 `_assets/` 与 `bg{Z}-a{NN}` 键退役，场景物件统一进 `props/p{N}_{名}/`；导入按 prop 键归位（视图名取卡首行、GLB 进 `mesh/p{N}.glb`），树按 prop 键标注、隐藏 `_plan/`。

Auto-updated:
- projects/ai_video_management/libs/common/prop_key.py — 新增：prop 路由键唯一语法（`p{N}` / `p{N}-{i}`，`first_key()` 取最左、`label()` 给树、`VIEW_NAMES` 1/2/3 → 正面/侧面/背面）
- projects/ai_video_management/libs/common/scene_key.py — 删掉 `bg{Z}-a{NN}` 资产键与 `ASSET_VIEW_NAMES`，只剩 `bg{N}` / `bg{N}-{M}`；`bg172-a01…` 不再被读成 `bg172`
- projects/ai_video_management/libs/common/series_shared.py — 删掉 `scene_asset_dirs()` 与扫描里的 `_assets` 分支
- projects/ai_video_management/libs/infrastructure/daos/scene_route__dao.py — 删 `KIND_ASSET_VIEW / KIND_ASSET_MESH`；新增 daos/prop_route__dao.py（`prop_object_view` / `prop_mesh`）
- projects/ai_video_management/libs/infrastructure/readers/scene_route__reader.py — 删资产路由，只剩主体 / 视图目录；模型文件一律不走 scene 路由
- projects/ai_video_management/libs/infrastructure/readers/prop_route__reader.py — 新增 `PropKeyRouter`：场景物件（有 `asset.toml`，与 `tools/props_lib.scene_objects` 同一判据）的 `p{N}-{i}` 图 → 卡里 ```text 块首行（带非法文件名字符的首行不用），缺则约定名；任一 prop 的 `p{N}*.glb` → `mesh/p{N}.glb`；剧情物件的图不经这里、照旧 `p{N}-{M}.png`；同号两处不猜
- projects/ai_video_management/libs/infrastructure/writers/downloads__writer.py — `_keyed_route()` 取 scene / prop 键里最左的一个（先于候选词出现才赢、shot 永不被覆盖）；模型文件只认 prop 键，其余一律 unmatched（不再按名字词进任何目录）；`GENERATED_DIR_NAMES` 去掉 `_assets`
- projects/ai_video_management/libs/infrastructure/readers/tree__reader.py — `props/` 下带键节点标 `{键} {名}`（`p15 两层石木旅店` / `p15-1 正面.png`，剧情物件同样）；`_plan/` 不显示；固定标签去掉 `_assets → 资产库`
- projects/ai_video_management/apps/api/container.py — 注入 `PropKeyRouter`
- projects/ai_video_management/README.md — follow-up 173 一条改写为 173 / 174（标签规则 / 导入路由表加 prop 两行 / 重命名排除）
- tests/test_downloads_import_prop_keys.py（新，8）：视图取卡首行 + 约定名兜底、重出只换本视图、GLB → `mesh/p{N}.glb`、剧情物件照旧、无 prop 键的 GLB 不导入、同号不猜、键先于词、shot 不被覆盖；
  tests/test_downloads_import_scene_keys.py 删 4 条 `_assets` 用例、加「旧 `bg{Z}-a{NN}` 键不归位」；tests/test_tree_scene_key_labels.py 资产库用例换成 props 标签 + `_plan` 隐藏 + 链接指向 props

验证：全量 `pytest`：本轮开工时树处在半迁移状态（前一次尝试改完 common / daos 后停下，reader 仍 import 已删的常量），47 failed / 336 passed；follow-up 173 收尾时是 24 failed / 359 passed。改后 24 failed / 365 passed，剩下 24 条与 173 记录的同一批（`test_seam_smart_interpolation` 14、`test_downloads_import_scene_plates` 4、`test_api_security_three_shapes` 2、`test_sub_type_lookup` 2、`test_tree_walker_consumer_walk` 1、`test_previz_render` 1）。真实仓库 `/api/tree` build 3.6s、40,398 节点无异常，shengji_zhilu 的 p1–p14 标签正确。

留给下次：真实 `props/` 迁移（p15 起的场景物件）本轮还没落盘，只按目标布局在测试里验证过——迁移完再对真实三视图 / GLB 文件名干跑一次导入。

No conflicts found in: final_specs/spec.md, validation/, apps/ui/（树只多了 display_name，UI 无改动）

## Follow-up 175 — 2026-09-25 10:20:54
Source: user_input/follow_ups/202609.md - section 175
Summary: 树的目录项按数值排序（p9 < p10，bg2 < bg10）。

Auto-updated:
- `libs/infrastructure/readers/tree__reader.py` — `_walk_filtered` 的排序键改为 `_natural`（数字段按数值比较）

No conflicts found in: tests（365 passed / 24 failed，与基线同一批）

## Follow-up 176 — 2026-09-25 18:28:15
Source: user_input/follow_ups/202609.md - section 176
Summary: 树与阅读器显示 .toml

Auto-updated:
- `libs/common/exposed_tree.py` — 新增 `TEXT_EXTENSIONS`（含 `.toml`），`ALLOWED_EXTENSIONS` 由它派生
- `libs/infrastructure/{readers/file__reader,writers/file__writer}.py` — 删掉各自手写的文本扩展名副本（writer 改引用 `TEXT_EXTENSIONS`，reader 里那份本就没用）
- `apps/ui/src/components/Reader.tsx` — `.toml` 走 CodeView；`apps/api/static` 重新构建
- `README.md` — 扩展名白名单补 `.toml`

No conflicts found in: final_specs/spec.md

## Follow-up 177 — 2026-09-25 22:08:00
Source: user_input/follow_ups/202609.md - section 177
Summary: 装备（equipment）第四类资产：树标签 + 下载导入按 e{N} 键落盘

Auto-updated:
- `libs/common/key_grammar.py`（新）— p / e 两种键共用一份语法（`KeyGrammar(letter)`、`NumberedKey`、`VIEW_NAMES` 只定义一次）；`prop_key.py` 改为引用它（字段 `prop` → `base`，唯一使用者 `prop_route__reader.py` 同步）
- `libs/common/equipment_key.py`（新）· `drama_layout.equipment_dir` · `series_shared.equipment_item_dirs` · `asset_key.py` 认 `e{N}` 目录
- `libs/infrastructure/readers/{equipment_route__reader,card_view__reader}.py` + `daos/equipment_route__dao.py`（新）· `apps/api/container.py` 注入
- `libs/infrastructure/readers/tree__reader.py` — 装备条目与文件的 `{key} {rest}` 标签
- `libs/infrastructure/writers/downloads__writer.py` — `_leftmost_grammar` 在 bg / p / e 三种键里取最左；装备只按键路由（没有唯一条目目录就留在 Downloads，不退回名字词匹配）；GLB 不落装备，且装备键在前时也不再误覆盖 prop 的 mesh
- `tests/test_{equipment_key,downloads_import_equipment_keys,tree_equipment_labels}.py`（新，24 条）；全套 24 failed / 389 passed，失败清单与改动前逐条相同（24 failed / 365 passed）
- `README.md` — 装备路由一节

No conflicts found in: final_specs/spec.md

## Follow-up 178 — 2026-09-26 09:40:00
Source: user_input/follow_ups/202609.md - section 178
Summary: 装备多一层「分类」：条目按名字递归找，不按深度

Auto-updated:
- `libs/common/drama_layout.py` — `is_equipment_tool_dir`（工具目录的唯一定义）；`series_shared._equipment_items` 改用它
- `libs/infrastructure/readers/tree__reader.py` — `_keyed_tree` 带上 equipment 与条目之间的中间层，工具目录里的带键名字不再打标签
- 测试：导入 / 树标签两个测试文件的每条用例在「槽位」与「分类 / 槽位」两种布局上各跑一遍，新增任意深度与工具目录用例；装备测试 41 passed；全套 24 failed / 406 passed，失败清单与改动前逐条相同
- `README.md` — 分类层一条

No conflicts found in: final_specs/spec.md

## Follow-up 177 — 2026-09-26 15:46:13
Source: user_input/follow_ups/202609.md - section 177
Summary: 提取三视图的正面图取第一帧

Auto-updated:
- `libs/domain/value_objects/character_video__valueobject.py` — front 时间点 0.5 → 0.0，docstring 同步

No conflicts found in: final_specs/spec.md（未钉死具体秒数）、tests（55 个相关用例通过）

## Follow-up 179 — 2026-09-26 16:45:00
Source: user_input/follow_ups/202609.md - section 179
Summary: 装备键改层级码，网页端无代码改动

Auto-updated:
- `libs/common/equipment_key.py` — 文档例子换成层级码（e5103 / 5_近战武器/51_主手）

No conflicts found in: tree__reader（分类 / 槽位目录透明遍历）、downloads__writer（键按 e\d+ 解析）、equipment 测试 41 项全过

## Follow-up 180 — 2026-09-27 15:50:49
Source: user_input/follow_ups/202609.md - section 180
Summary: 怪物 / NPC 卡（mN_）也能提取三视图

Auto-updated:
- `libs/common/character_dir.py`（新）— 角色文件夹判定唯一出处 `^[cm]\d+(_.*)?$`
- `libs/infrastructure/readers/character__reader.py`、`writers/character_video__writer.py` — 删掉各自的 `^c\d+` 副本，改引用上面
- `apps/ui/src/lib/characterDir.ts`（新）+ `CharacterGrid.tsx` / `SiblingMedia.tsx` / `lib/dramas.ts` — 同上（前端三份副本收成一份）
- `tests/test_character_video_path_guard.py` — 加 m1_Kobold 接受、p1_ 拒绝两例（14 过）；全套 408 过 / 24 挂（与改前同一批旧失败）；`tsc --noEmit` 过
- README — 一条说明
- 数据：`shengji_zhilu/…/characters/m1_Kobold/views/` 已提取（正 / 侧 / 背 + 音频 + 前 2 s）；其余 m2–m8 暂无 turntable

No conflicts found in: DownloadsImporter（m 键本来就能导入）

## Proposal — 2026-10-02 · Multi-Agent 编剧系统（未实施）

用户要求先检查现有项目，提出 Writer's Room / Character Simulation / Story Memory / Script QA 的完整设计，一次性收集影响架构的关键问题，回答后再实现。

- 已检查管理应用、现有 LLM 调用、独立评测系统、工作流 UI、短剧布局与剧本/状态/目标/审稿指纹工具。
- 设计草案：`findings/writers_room_proposal.md`（`proposal_pending_answers`）。建议复用管理应用与独立评测，增加可恢复编剧运行器与文件事件记忆；保留 `script.md` 台词唯一源及现有媒体人工关卡。
- 待用户回答：真实模型后端、运行预算/范围、自主改动及正式接受策略。本文尚未批准为实现规格；未修改应用代码、skills 或短剧产物，未执行付费模型调用。


## Follow-up 182–183 — 2026-10-03 20:58:16
Source: user_input/follow_ups/202610.md - sections 182–183
Summary: 三模块最小POC及魔兽世界五项左侧导航，移除EP1创作入口。

Auto-updated:
- final_specs/spec.md、validation/acceptance_criteria.md、README.md — 三模块职责、交接与导航约定。
- tree__reader、Sidebar、DramaPage、EpisodeWorkflowPage — 独立研究/资产，模块直达结构化主工作区。
- episode_workflow相关API及分层实现 — 版本冲突、单模块保存与固定编译。
- 工作流图及共用ai-videos-pipeline — 删除旧阶段，最小模块及支持指南。

其他剧保持现有结构。旧角色访谈与服务日志API保留兼容，不进入新创作主线。为现有模型预览器允许WASM执行，JS unsafe-eval仍禁止。


## Follow-up 184 — 2026-10-03 21:04:17
Source: user_input/follow_ups/202610.md - section 184
Summary: 创作stage改为可展开目录，选择EP1子项进入产物编辑。

Auto-updated:
- tree__reader、Sidebar — stage目录及按集子项；点击stage仅展开/收起。
- EpisodeWorkflowPage、DramaPage — 选择具体内容后显示单一编辑区，无重复模块卡片。
- final_specs/spec.md、validation/acceptance_criteria.md、README.md — stage与产物层级。
- tree显示测试、episode_workflow.spec.ts — 按集发现、展开折叠、stage不跳页及子项导航。

## Follow-up 185 — 2026-10-03 21:27:59
Source: user_input/follow_ups/202610.md - section 185
Summary: 新增最小世界规则及EP1状态变化记录；故事stage的EP1展开为故事正文、状态变化。复用文档编辑能力，当前承接由人工核对；既有资产卡只作候选资料，不自动继承旧剧情。

更新：世界规则、state_changes.md、树导航与支持文档编辑入口；共用story/assets指南明确事实生命周期。故事、分镜和prompt内容保持原版本。


## Follow-up 186 — 2026-10-03 22:30:19
Source: user_input/follow_ups/202610.md - section 186
Summary: 实现独立run创建CLI、只读索引/详情API和友好创作记录页；EP新增共享创作输入及记录入口。UI移除三模块和支持文档编辑入口；共享流程固定输入、独立作者/审稿与逐项主编决策。run story-run-20261003-214907-dd638b81生成《一枚铜币》候选：四项作者提案采纳，审稿的魔兽辨识度建议暂缓，无真实否决；正文载入草稿，世界规则与已接受状态未写入候选。技术团队单独标scope。

规则唯一源：.agents/skills/ai-videos-pipeline/modules/story-runs.md；实现与验证记录：.audit/adhoc_agents/2026-10-03/story-run-20261003-214907-dd638b81/。先前支持文档手工编辑约定由本次只读要求替代。


## Follow-up 187 — 2026-10-03 23:18:33
Source: user_input/follow_ups/202610.md - section 187
Summary: 建立EP/shared明确profile及分离input/rules，保留两次完全相同冻结输入。Run1《一枚铜币》，Run2《少掉的两枚铜币》，作者/审稿均新独立上下文；两稿差异和高度相近结构如实保留。新增共享输入/规则友好页面、A/B比较、soft promote CLI和current selection历史/指纹。左侧EP1分共享配置、当前EP1、runs；每run再分产出与过程。UI只读，复制选用命令。

Run2: .audit/adhoc_agents/2026-10-03/story-run-20261003-144640-85f316d4/。共用要求在story-runs.md；旧story_input.json原样移shared/previous_configuration.json，未丢失配置。当前EP1仍选Run1草稿，Run2未自动覆盖；两次同规则不是单条规则的因果验证。验证详情见本run validation.json。

## Follow-up 188 — 2026-10-04 09:49:27
Source: user_input/follow_ups/202610.md - section 188
Summary: 左nav每文档独立页面，移除聚合tab，独立对比及路由高亮。

Auto-updated:
- final_specs/spec.md、validation/acceptance_criteria.md — 独立页及导航验收。
- projects/ai_video_management/apps/ui/、README.md — 独立文档组件和路由。
- .agents/skills/ai-videos-pipeline/modules/story-runs.md — 共用UI约束。

No conflicts found in: 故事候选、历史run、共享profile、后端契约与已确定状态；访谈与研究资料不受本次UI局部调整影响。

## Follow-up 189 — 2026-10-04 10:29:04
Source: user_input/follow_ups/202610.md - section 189
Summary: 当前EP导航只作为所选run的soft link，去掉另一套正文/状态子文档。

Auto-updated:
- final_specs/spec.md、validation/acceptance_criteria.md、README.md、story-runs.md — 当前入口指针语义。
- tree__reader.py、Sidebar.tsx及相关测试 — 根据selection构建链接并定位真实run文档。

No conflicts found in: 故事候选、冻结输入、promote业务、已确定状态；访谈/研究不受本次局部导航调整影响。

## Follow-up 191 — 2026-10-04 22:41:46

Source: user_input/follow_ups/202610.md - section 191
Summary: 全局影视改编下记录可复用的镜头类型、景别及选用知识，去掉视频时间轴。

Auto-updated:
- `.agents/references/project/ai_video_shot_sizes.md` — 唯一知识正文：三类功能、七种景别、定义/信息/使用边界、定性比较与改编落点，保留字幕来源和口径限制。
- `.agents/skills/ai-videos-pipeline/modules/filming.md` — 引用同源知识，不增加字段或QC。
- `projects/ai_video_management/apps/ui/src/components/FilmingKnowledgePage.{tsx,css}`、`src/vite-env.d.ts` — 直接打包共用Markdown，安全只读渲染，可滚动表格。
- `projects/ai_video_management/apps/ui/src/{App.tsx,components/WorkflowPage.tsx,components/Sidebar.tsx}` — 全局入口和深链接；树加载/失败时仍展示全局导航。
- `projects/ai_video_management/README.md`、`final_specs/spec.md`、`validation/{strategy,acceptance_criteria}.md`、`user_input/{follow_ups/202610,revised_prompt}.md` — 记录入口、来源及验收。

Validation: 前端构建通过；12个测试文件/90项测试通过；生产与开发模式均验证入口、刷新、六张表、窄屏滚动和树失败导航；共用引用、25个skill/50个适配入口及check_canon通过。浏览器证据在 `.audit/adhoc_agents/2026-10-04/filming-knowledge/`。构建仍提示大bundle，现有测试提示React Router未来选项。

No conflicts found in: interview/qa.md、findings/dossier.md及相关angle、后端/安全验收、已有剧集产物与既有景别机检规则；未改这些内容。

## Follow-up 190 / 192 — 2026-10-04

Source: user_input/follow_ups/202610.md - sections 190、192
Summary: 每run显式输入与规则/产出/过程；用户休息期间自主完成本范围实现、溯源核对及验证。

更新：只读详情派生实际关联清单；设定、背景、三份流程快照、实际任务、用户要求与可观察运行条件逐项打开，显示来源、取用范围、当时指纹及源版本变化。审稿实际输入包、作者初稿、真实追加指令、完整事件及逐项取舍独立关联。独立审计文件仅在历史SHA256一致时显示内容，不能把未采用的后续profile登记当成生成输入。历史缺失条件明确标缺口；原run与输入不改。

UI：每软链接有独立EP/run/item深链接、唯一标题及选中状态；修复空currentPath导致多处高亮的问题。文件元数据单独展示，规则内部引用打开同run冻结版本，未记录引用不误跳页面。README、共用story-runs、spec与验收约定同步；魔兽两run完整清单在 `specs/ai_video/shengji_zhilu/findings/run-input-inventory-20261004.md`。

Validation: 相关后端69项通过、1项因Windows符号链接权限跳过；前端12个文件91项通过；生产构建通过。生产5项浏览器检查通过，增加审稿包/初稿后专项复验通过；开发4项通过、专项复验通过。开发中曾有一次tree HTTP500，六次直接API读取及之后深链接复验均通过，未证明具体原因。共用规则与25个skill/50个入口检查通过；本范围diff检查通过。证据与原文件指纹在 `.audit/adhoc_agents/2026-10-04/run-explicit-io/`。

并发维护：保留其他会话的镜头知识与故事指南改动；将本次自主执行记录编号为192、剧记录编号为007，避免与其他会话191/006重号。两项目revised_prompt由原始输入与全部follow-ups重新汇总。未改访谈/研究结论、候选故事、选择记录、已确定状态、资产或媒体。

## Follow-up 193 — 2026-10-05 07:40:08
Source: user_input/follow_ups/202610.md - section 193
Summary: 工作流从工具栏按钮移入普通左侧导航树，三个模块为第二层项，影视改编下可继续展开镜头类型与景别。

Auto-updated:
- Sidebar、workflowData、TreeNode、App与WorkflowPage — 复用树的行样式、缩进、鼠标/键盘展开、精确路由高亮、深链接祖先展开及折叠全部；故事和Prompt模块说明可独立打开，原影视知识URL保留，文件树不可用时全局项仍可访问。
- README、spec、validation/strategy、revised_prompt — 固化导航层级与局部验证范围；现有故事记录测试按具体叶子选取节点，新增导航行为浏览器用例。

Validation: 前端12个文件91项通过；最终生产构建通过，生产/开发导航4项浏览器检查通过。独立生产核验环境加载完整真实文件树并截图；生产/开发均验证文件树503时全局导航可用，无JS页面错误。首次默认Playwright浏览器缺失，改用已安装Chrome完成；额外完整文件树检查在原8766服务观察超时，独立8767服务通过，未确认原服务超时原因。diff检查通过；大bundle警告及React Router未来选项提示仍在。证据：.audit/adhoc_agents/2026-10-05/workflow-navigation-20261005-074008/。

No conflicts found in: 既有各剧导航、后端API与安全契约、故事/状态/选用记录、资产及媒体；未改访谈与研究结论、共用制作流程。现有服务保留，临时核验服务收尾关闭。


## Follow-up 194 — 2026-10-05 07:57:09 — 全局设置纳入工作流

Source: user_input/follow_ups/202610.md - section 194

目录统一跨剧创作、代理执行、服务模型、制作验收及共享支持源；动态只读导航、脱敏配置、版本与run来源核对已实现。魔兽世界EP1两run的6个关联/3份共用源全部登记，冻结输入与run日志不变。后端40通过/2项原生symlink跳过（junction验证通过），前端94通过，生产/开发导航和真实文件树共存通过；构建、canon及25 skills/50 Claude入口一致性通过。审计：.audit/adhoc_agents/2026-10-05/global-workflow-settings/。

## Follow-up 198 — 2026-10-05 20:41:15

Source: user_input/follow_ups/202610.md - section 198
Summary: 目录增加两类与稳定编号注册表；90份当前全局源已编号。左nav按类别→模块/设置组→源分层，run输入与来源核对展示当前编号；保留路径身份和历史冻结内容，未编号新发现项明确显示待编号。

Auto-updated:
- .agents/references/project/workflow_catalog.json — 类别、组编号及90个源编号映射
- CONVENTIONS.md — 稳定全局引用编号与历史版本边界
- projects/ai_video_management/libs/{infrastructure/{daos,readers},application/{dtos,queries}}/global_workflow__*.py — 编号验证与只读API投影
- projects/ai_video_management/apps/ui/src/lib/{globalWorkflow,workflowData}.ts — 同源类别和编号导航
- projects/ai_video_management/apps/ui/src/{App.tsx,components/{GlobalWorkflowPage,WorkflowPage,StoryRunItemPage}.tsx} — 页面、深链接和run引用显示
- projects/ai_video_management/{tests/test_global_workflow.py,apps/ui/{test/global-workflow.test.ts,e2e/global_workflow.spec.ts}} — 稳定编号及新层级验证
- projects/ai_video_management/README.md及本项目specs的指令/规格/验证/变更记录

No conflicts found in: interview/qa.md、findings/dossier.md及相关angle；已有收费调用授权、源文件安全/脱敏边界；原source_id与剧集/run冻结输入。

Validation: 100 frontend tests passed; 9 global backend tests passed / 1 Windows symlink test skipped; 6 prod/dev e2e checks passed; final navigation tests passed; numbered run reference visible in visual check. Skill adapters and canon checks passed. Evidence: .audit/adhoc_agents/2026-10-05/global-settings-numbering/.

## Follow-up 199 — 2026-10-06 — 工作流覆盖与跨 session 接续

补齐跨剧指南引用、Prompt 编译实现、角色/声线描述池与工具默认值；215份来源已编号，已有90个编号不变，59份历史来源标历史。覆盖页实时核对可读性、编号、分类、现存共用文件引用与 run 来源；系列成员纳入扫描。默认值提取包含函数、CLI与环境名称，不执行源码。共用 AGENTS/CONVENTIONS/pipeline/ai_video_workflow.md 写明维护与跨 session 接续；局部输入、历史快照与隐藏外部上下文有明确边界。

Auto-updated: 共用入口与目录；global_workflow reader/query/common 和静态投影/引用解析；UI覆盖页/导航/API类型；后端及浏览器测试；项目README与本项目 user_input/interview/findings/final_specs/validation。No conflicts found in: 已有编号、收费授权和审计规则、剧内内容与历史run冻结输入。

Validation: 13 backend checks passed / 1 Windows symlink privilege skip; 100 frontend tests passed; UI build passed; 6 prod/dev browser checks passed; 390px/1440px视觉检查无页面溢出或运行错误；skill adapters / canon checks passed。全仓diff检查报告其他会话的10处剧内文件EOF空行，本次不改这些文件；本次范围另行检查。Evidence: `.audit/adhoc_agents/2026-10-06/workflow-coverage/`。


## Follow-up 200 — 2026-10-06 09:18:47

Source: user_input/follow_ups/202610.md - section 200
Summary: 故事创作拆成内容与执行两类、各六个主题；章节独立只读查看，原文与稳定编号保留。

Auto-updated: workflow_catalog.json、story_guidelines.md、story-runs.md、story.md和ai_video_workflow.md；UI导航/目录/章节阅读及相关测试；项目README与user_input/final_specs/validation。

No conflicts found in: interview/qa.md、findings/dossier.md及相关angle；既有收费授权、读取安全边界、规则ID和源编号；剧集故事、选用记录、profile与历史run冻结输入。

Validation: 前端14文件104项通过；后端13通过/1项Windows符号链接权限跳过；生产/开发各4项浏览器检查通过，涵盖12主题、唯一高亮、深链接/刷新、原文回跳及390px无页面溢出。构建、25 skills/50适配入口、canon、引用/编号/规则ID/剧集JSON指纹及本次空白检查通过。一次生产请求与构建并发时返回404，构建完成后专项复验通过；测试脚本的导入、扫描和导航问题已修正后复验。大bundle及React Router未来选项提示仍在。Evidence: `.audit/adhoc_agents/2026-10-06/story-content-execution/`。


## Follow-up 201 — 2026-10-07 17:52:40

Source: user_input/follow_ups/202610.md - section 201
Summary: 解散 1.4_全局创作规则，8 个源迁入 1.1/1.3/1.6/2.1 并按目标组追加编号；故事导航按源所属分区挂载。

Auto-updated: workflow_catalog.json（组、源、编号、discover、组描述）；final_specs/spec.md（分类列表）；ai_video_workflow.md（入口说明与组解散编号规则）；apps/ui/src/lib/storyWorkflow.ts 及 test/global-workflow.test.ts；项目 README。

No conflicts found in: 其他组号与源编号（未重排）；story_navigation 主题；历史 run 冻结输入；读取安全边界。

Validation: 后端 test_global_workflow／test_story_runs／test_episode_workflow 64 通过、2 跳过；前端 14 文件 105 项通过，tsc 通过；12 个主题章节提取及 e2e 内容断言用脚本核对通过。Playwright 需本地 8766／5174 服务，本次未运行。


## Follow-up 202 — 2026-10-07 18:01:14

Source: user_input/follow_ups/202610.md - section 202
Summary: 1.5 与 1.7 并入 1.6「制作、服务与资源」，24 个编号按目标组追加；固定入口随组迁移。

Auto-updated: workflow_catalog.json（组、源、编号、discover、1.6 标题与描述）；apps/ui/src/lib/workflowData.ts 与 test/global-workflow.test.ts；ai_video_workflow.md；项目 README；final_specs/spec.md。

No conflicts found in: 1.1–1.3、2.1 编号；story_navigation；收费服务审计与读取安全边界；历史 run 冻结输入。

Validation: 后端目录／story run／三模块／请求日志 67 通过、2 跳过；前端 14 文件 105 项通过，tsc 通过。Playwright 需本地服务，本次未运行。


## Follow-up 203 — 2026-10-07 18:28:53

Source: user_input/follow_ups/202610.md - section 203
Summary: 工作流编号改为连续且按编号显示；新增整理/检查工具与回归测试。

Auto-updated: workflow_catalog.json（组 1.6→1.4、169 源改号、登记 tools/workflow_catalog.py）；libs/infrastructure/readers/global_workflow__reader.py（按编号排序）；apps/ui/src/lib/workflowData.ts、storyWorkflow.ts、test/global-workflow.test.ts、e2e/global_workflow.spec.ts（编排入口新标题）；tests/test_global_workflow.py；tools/workflow_catalog.py 与 tools/tests/test_workflow_catalog.py；.claude/settings.json Stop hook；AGENTS.md、CONVENTIONS.md、ai_video_workflow.md、pipeline SKILL.md；README、final_specs/spec.md、validation/acceptance_criteria.md、validation/strategy.md。

No conflicts found in: 源身份与深链接（source_id 不变）；历史 run（不存编号，展示为当前目录）；story_navigation 主题 ID；读取安全边界。

Validation: tools 126 通过；后端目录／story run／三模块／请求日志 67 通过、2 跳过；前端 14 文件 106 项通过，tsc 与生产构建通过；`workflow_catalog.py --check` 5 组 / 216 源连续；skills／canon 检查通过。Playwright 需本地服务，本次未运行。


## Follow-up 204 — 2026-10-07 19:17:00

Source: user_input/follow_ups/202610.md - section 204
Summary: 故事导航与页面标题统一为目录编号（1.1.2.1 等）；分区即源文件。

Auto-updated: workflow_catalog.json（story 源、标题、编号、story_navigation、story_runs.py 移入 production）；apps/ui/src/lib/storyWorkflow.ts、components/{GlobalWorkflowPage,WorkflowPage,StoryWorkflowOverview}.tsx；test/global-workflow.test.ts；e2e/global_workflow.spec.ts；README；final_specs/spec.md；validation/{acceptance_criteria,strategy}.md。

No conflicts found in: source_id 深链接（故事内容路径变更，历史 run 未引用旧路径）；其他组编号；读取安全边界。

Validation: tools 126、后端 67 通过／2 跳过、前端 106 通过，tsc 与构建通过；workflow_catalog --check 连续；12 主题章节、R01–R15／T01–T05 顺序脚本核对通过。Playwright 需本地服务，本次未运行。


## Follow-up 205 — 2026-10-07 19:31:04

Source: user_input/follow_ups/202610.md - section 205
Summary: 故事模块去掉主题层，三份文档平铺、单页整篇显示。

Auto-updated: workflow_catalog.json（删除 story_navigation）；apps/ui/src/lib/{workflowData,globalWorkflow}.ts；components/{GlobalWorkflowPage,WorkflowPage}.tsx 与 GlobalWorkflowPage.css；删除 lib/storyWorkflow.ts、components/StoryWorkflowOverview.tsx；test/global-workflow.test.ts；e2e/global_workflow.spec.ts；ai_video_workflow.md；README；final_specs/spec.md；validation/acceptance_criteria.md。

No conflicts found in: 源编号与 source_id；历史 run；读取安全边界。

Validation: tools 126、后端 67 通过／2 跳过、前端 102 通过，tsc 与构建通过；目录编号连续。Playwright 需本地服务，本次未运行。


## Follow-up 206 — 2026-10-07 22:43:06

Source: user_input/follow_ups/202610.md - section 206
Summary: 故事 run 机制整体移除；覆盖核对去掉历史 run 关联；故事导航改为每集直达 story.json。

Auto-updated: apps/api（container、routes、app_factory）；libs（global_workflow query/reader、tree__reader；删除 story_* 模块 18 个）；apps/story_run/；apps/ui（App、Sidebar、EpisodeWorkflowPage、GlobalWorkflowPage、types、globalWorkflow；删除 12 个 story run 组件与 2 个 lib）；tests 与 e2e；README；final_specs/spec.md；validation/acceptance_criteria.md。

No conflicts found in: 影视改编／Prompt 编译、writers room（旧系统，保留）、请求日志、全局目录其余组。

Validation: tools 126、spec_driven 276、后端 457 通过（21 项既有失败不变）、前端 87 通过，tsc 与构建通过；目录 5 组 / 211 源编号连续。Playwright 需本地服务，本次未运行。


## Follow-up 207 — 2026-10-08 09:33:54

Source: user_input/follow_ups/202610.md - section 207
Summary: 工作流故事创作页改为空白。

Auto-updated: apps/ui/src/components/WorkflowPage.tsx；e2e/episode_workflow.spec.ts；workflow_catalog.json（story 组描述）。

Validation: 前端 87 通过，tsc 与构建通过；目录编号连续。


## Follow-up 208 — 2026-10-08 09:43:25

Source: user_input/follow_ups/202610.md - section 208
Summary: 去掉源页面与总览上的历史 run 提示。

Auto-updated: apps/ui/src/components/GlobalWorkflowPage.tsx。

Validation: 前端 87 通过，tsc 与构建通过。


## Follow-up 209 — 2026-10-08 09:44:19

Source: user_input/follow_ups/202610.md - section 209
Summary: 源页面去掉只读说明与来源版本信息框。

Auto-updated: apps/ui/src/components/GlobalWorkflowPage.tsx、GlobalWorkflowPage.css。

Validation: 前端 87 通过，tsc 与构建通过。


## Follow-up 210 — 2026-10-08 09:51:03

Source: user_input/follow_ups/202610.md - section 210
Summary: 工作流目录支持子页嵌套。

Auto-updated: libs/infrastructure/daos/global_workflow__dao.py、readers/global_workflow__reader.py；apps/ui/src/lib/{globalWorkflow,workflowData}.ts；test/global-workflow.test.ts；tools/workflow_catalog.py 与 tools/tests/test_workflow_catalog.py。

Validation: tools 127、后端目录/导航 21 通过／1 跳过、前端 87 通过，tsc 与构建通过；目录 5 组 / 214 源编号连续。


## Follow-up 227 — 2026-10-10 18:24:02

Source: user_input/follow_ups/202610.md - section 227
Summary: Prompt 带参考（编译器 v5）：分镜每镜加 cast / blocking / beats / lighting；编译前读取每镜参考（overhead 图或复杂镜 previz 视频、人物正面图、场景图、说话人声样），按上传顺序写进 prompt 与 refs；参考缺失或超 2000 字拒绝编译；UI 显示新字段与参考清单。

Auto-updated: libs/common/episode_workflow.py；libs/domain/entities/episode_workflow__entity.py；libs/domain/value_objects/shot_materials__valueobject.py（新）；libs/infrastructure/readers/shot_materials__reader.py（新）；libs/application/commands/episode_workflow__command.py；apps/api/container.py；apps/ui/src/lib/episodeWorkflow.ts、components/EpisodeWorkflowPage.tsx；tests/test_episode_workflow.py。

Validation: 工作流相关后端 41 通过／1 跳过；全量后端 471 通过、21 失败均在未改动的测试文件（seam 插帧、wukong 剧缺失、路由安全与端口）；前端 101 通过，tsc 通过。


## Follow-up 228 — 2026-10-10 19:26:16

Source: user_input/follow_ups/202610.md - section 228
Summary: 编译器 v6：「参考：」一行；每个出场人物的三视图与声样必传；背景必绑定；人物外观与场景描写取自资产卡的 Shot prompt 段；加本场目的、口型、负面词；上限 5000 字。

Auto-updated: libs/common/episode_workflow.py；libs/domain/entities/episode_workflow__entity.py；libs/domain/value_objects/shot_materials__valueobject.py；libs/infrastructure/readers/shot_materials__reader.py；tests/test_episode_workflow.py。

Validation: 工作流相关后端 43 通过／1 跳过；ep01 82 镜编译 1128–2742 字；资料包 82 个 check 全部 ok，源文件变更与 overhead 变更的更新 / 失效实测通过。


## Follow-up 229 — 2026-10-10 21:23:01

Source: user_input/follow_ups/202610.md - section 229
Summary: 编译器 v7（参考行 `key_id=>@` 占位、正文按 key_id 指认）；管理 UI 每镜显示资料包状态与文件。

Auto-updated: libs/common/episode_workflow.py；libs/domain/entities/episode_workflow__entity.py；libs/domain/value_objects/shot_materials__valueobject.py；libs/infrastructure/readers/shot_materials__reader.py、shot_pack__reader.py（新）；libs/application/queries/episode_workflow__query.py；libs/application/dtos/episode_workflow__dto.py；apps/ui/src/lib/episodeWorkflow.ts、components/EpisodeWorkflowPage.tsx、EpisodeWorkflowPage.css；tests/test_episode_workflow.py；apps/ui/test/episode-scenes.test.tsx。

Validation: 工作流相关后端 43 通过／1 跳过；前端 101 通过、tsc 通过；API 返回 82 个资料包 ok；UI 资料包面板在运行中的应用里核对。


## Follow-up 230 — 2026-10-10 23:08:40

Source: user_input/follow_ups/202610.md - section 230
Summary: 生成记录：六模块剧的下载导入按条建 renders 子目录；管理 UI 每镜显示生成记录（视频、参数、审核）。

Auto-updated: libs/infrastructure/writers/downloads__writer.py；libs/infrastructure/readers/shot_renders__reader.py（新）；libs/application/queries/episode_workflow__query.py；libs/application/dtos/episode_workflow__dto.py；apps/ui/src/lib/episodeWorkflow.ts、components/EpisodeWorkflowPage.tsx、EpisodeWorkflowPage.css；tests/test_episode_workflow.py、tests/test_downloads_import_shots.py。

Validation: 导入 / 选条 / 工作流相关后端 164 通过（previz_render 1 个旧失败不变）；前端 101 通过、tsc 通过；运行中的后端未自动重载，需重启后 UI 才显示生成记录。


## Follow-up 231 — 2026-10-11 00:05:00

Source: user_input/follow_ups/202610.md - section 231
Summary: 编译器 v8：镜头可选 props，道具锚点图进参考行并带「道具：」描述行；管理 UI 分镜页显示道具。

Auto-updated: libs/common/episode_workflow.py；libs/domain/entities/episode_workflow__entity.py；libs/domain/value_objects/shot_materials__valueobject.py；libs/infrastructure/readers/shot_materials__reader.py；apps/ui/src/lib/episodeWorkflow.ts、components/EpisodeWorkflowPage.tsx；tests/test_episode_workflow.py。

Validation: 工作流与导入相关后端 51 通过；前端 episode-scenes 7 通过、tsc 通过。
Tools (repo, same follow-up): tools/shot_pack.py（参考图宽高比补边、编译器版本单一来源）；tools/shot_take.py（提交快照、下载 / 上传重试）；tools/gen_bg_assets.py（下载失败不重提）；tools/gen_props_szzl.py（workflow.json 回退）；tools/gen_props_szzl_ep01b.py（新）。

## Follow-up 233 — 2026-10-11 15:01:18
Source: user_input/follow_ups/202610.md - section 233
Summary: 删除旧流程（clean start）：旧 skills、旧参考文档、约 165 个旧工具、管理应用 21 个旧功能与 ai_video_eval；旧剧与旧数据库标 OBSOLETE.md，应用显示「已过时」。

Auto-updated:
- `final_specs/spec.md` — 已删功能的章节标「已删除，follow-up 233」，末尾新增「删除旧流程功能」一节。
- `projects/ai_video_management/` — 路由、容器、错误处理、树读取、Downloads 导入、Reader / Sidebar / DramaPage / SiblingMedia / Home、api.ts、types.ts、styles.css、README；新增 ObsoleteBadge 与测试 test_tree_obsolete.py、test_sandbox_ai_videos_only.py、drama-page-obsolete.test.tsx。
- 仓库级：AGENTS.md、CONVENTIONS.md、README.md、.gitignore、.claude/settings.json、.mcp.json、.agents/skill-aliases.json、.agents/references/project/ 下 ai_video_workflow.md、ai_video_workflow_map.json、paid_services.md、general.md、development.md、workflow_catalog.json，ai-videos-pipeline 的 SKILL.md / modules / resources/assets.md，ai-videos-char-assets，tools/**，projects/spec_driven（regen 提示与测试夹具）。
- `user_input/revised_prompt.md` — 233 摘要补写。

Validation: 管理应用后端 283 通过 / 1 跳过（删前 22 失败）；前端 vitest 60 通过、tsc 通过、vite build 通过；tools 79 通过；spec_driven 276 通过 / 2 跳过；workflow_catalog --check 11 组 / 139 源编号连续；sync_agent_skills --check 3 / 6；shot_pack check ok 82。运行中的后端需重启才会去掉已删接口。

## Follow-up 234 — 2026-10-11 15:01:18
Source: user_input/follow_ups/202610.md - section 234
Summary: 测试体系原则：不追求 100%，同一镜重试到上限即搁置并与用户共同讨论，2/8 定律。

Auto-updated:
- `.agents/skills/ai-videos-pipeline/SKILL.md` — 「不追求 100%」原则一行。
- `.agents/skills/ai-videos-pipeline/modules/prompts-generate.md` — 提交规则增「重试与搁置」。

## Follow-up 235 — 2026-10-11 15:01:18
Source: user_input/follow_ups/202610.md - section 235
Summary: 2/8 决定做什么、不降低做到什么程度：纳入范围的要高质量、接近 100% 确定，每次改进用测试固定。

Auto-updated:
- `.agents/skills/ai-videos-pipeline/SKILL.md` — 原则行补一句。

## Follow-up 232 — 2026-10-11 15:59:46
Source: user_input/follow_ups/202610.md - section 232
Summary: ep01 s2 五个成片问题的根因与审查缺口分析；工作流测试体系提案（待用户批准）。

Auto-updated:
- `findings/ep01_s2_issue_rca.md` — 新增：逐问题根因（经对抗复核修正）、共同根因、审查缺口、全集同类扫描、修复方向；盲测数字按干净复测更正。
- `findings/test_system_proposal.md` — 新增：测试体系提案（分层、2/8 分档、testlab/ 目录与格式、运行入口、5 个缺陷逐个走一遍、检查器自测、改进闭环、搁置机制、分阶段落地、待确认事项）。
- `user_input/revised_prompt.md` — 232 摘要补写。
- 剧侧（specs/ai_video/shengji_zhilu follow-up 030）：ep01 decisions/story.md、decisions/filming.md、scenes/s2/decisions.md 记录看片反馈与修改请求。

No conflicts found in: final_specs/spec.md（提案未批准，暂不改规格）。

## Follow-up 239 — 2026-10-11 16:33:24
Source: user_input/follow_ups/202610.md - section 239
Summary: 删除旧的独立软件项目（drama_reverse_engine、jimeng_web_bridge）、index-tts 与 .venv-post、三个用户级旧 skill（约 26.4 GB）；管理应用的 Origin/Host 防护扩到所有写请求，开发代理只改写开发页自己的 Origin；删除无人使用的依赖。

Auto-updated:
- `projects/ai_video_management/` — libs/common/origin.py（SAFE_METHODS / is_guarded，规则与 CSP 唯一来源）；libs/infrastructure/middleware/origin_host__middleware.py；apps/ui/devProxyOrigin.ts（新）、vite.config.ts；删 apps/ui/vite.config.js；tests/test_api_write_origin_guard.py（新）、test_episode_workflow.py、test_runtime_port.py、test_api_security_three_shapes.py；apps/ui/test/dev-proxy-origin.test.ts（新）；pyproject.toml、requirements.txt、uv.lock、apps/ui/package.json、package-lock.json；README。
- `validation/security.md` — SEC-ORIGIN-HOST 目标改为「除 GET/HEAD/OPTIONS 外全部写请求」；写明开发代理只改写开发页自己的 Origin；补 239 覆盖说明；不带 Origin 的写请求仍 403（-01）。
- 仓库级：start.ps1、.gitignore、.agents/references/project/workflow_catalog.json（11 组 / 138 源）、specs/development/jimeng_web_bridge/README.md（删除说明）。
- `user_input/revised_prompt.md` — 239 摘要补写。

Validation: 管理应用后端 325 通过 / 1 跳过；前端 vitest 68 通过、tsc 通过、vite build 通过；变异检查（把防护改成恒放行后 23 条外站 / 无 Origin 用例失败，19 条合法与读请求用例照常通过）；浏览器实测跨站 8 次写请求（直连与经开发代理各半）全部 403；重启后的 8766 实测：无 Origin / 外站 Origin 写请求 403，自家 Origin 与经 5174 代理的开发页 Origin 放行（空 body 422）；tools 86 通过；workflow_catalog --check 11 组 / 138 源；sync_agent_skills --check 4 / 8。Playwright e2e 未跑：本机缺项目所需的浏览器版本，需要先 `npx playwright install`。

## Follow-up 240 — 2026-10-11 16:53:17
Source: user_input/follow_ups/202610.md - section 240
Summary: 摄影课「Directing the Eye」整理为影视改编 1.2.5.7「注意力引导」，镜头总纲、声音与音乐、资产各加一行指针，不新增分镜字段。

Auto-updated:
- `.agents/skills/ai-videos-pipeline/modules/filming-attention.md` — 新页：手段表（构图、调度、焦点、运镜、美术、光、声音）、写进分镜、应该与不应该。
- `.agents/skills/ai-videos-pipeline/modules/filming-shots.md` — 维度表加「注意力」行；选镜顺序补一句。
- `.agents/skills/ai-videos-pipeline/modules/sound.md`、`resources/assets.md` — 各加一行指针。
- `.agents/references/project/ai_video_workflow.md` — 1.2.5 子页数改为七个。
- `.agents/references/project/workflow_catalog.json` — 登记新源 1.2.5.7（11 组 / 139 源）。
- `.audit/adhoc_agents/2026-10-11/directing-attention/source.md` — 课程出处与时间码。

Validation: workflow_catalog --fix / --check 11 组 / 139 源，编号连续；test_global_workflow.py 12 通过 / 1 跳过；运行中的 8766 返回新源编号 1.2.5.7，覆盖核对无引用问题（4 条可选用户配置未配置，与本次无关）。

No conflicts found in: final_specs/spec.md（只改共用指南，不改应用规格）。

## Follow-up 241 — 2026-10-11 17:16:43
Source: user_input/follow_ups/202610.md - section 241
Summary: 编剧访谈整理为故事创作 1.1.1.5「观众」（一切相连、戏剧顺序、观众是主角），故事结构、好场的构成、精剪各加一行指针。

Auto-updated:
- `.agents/skills/ai-videos-pipeline/modules/story-audience.md` — 新页：三条原则表、《群鸟》阁楼片例、落到下游。
- `.agents/skills/ai-videos-pipeline/modules/story-structure.md` — 要素表加「观众」行。
- `.agents/skills/ai-videos-pipeline/modules/filming-scene-anatomy.md`、`edit-fine.md` — 各加一句指针（兑现前留停顿）。
- `.agents/references/project/ai_video_workflow.md` — 1.1.1 共用原则列表加「观众」。
- `.agents/references/project/workflow_catalog.json` — 登记新源 1.1.1.5（11 组 / 140 源）。
- `.audit/adhoc_agents/2026-10-11/screenwriting-audience/source.md` — 访谈要点与时间码。

Validation: workflow_catalog --fix / --check 11 组 / 140 源，编号连续；test_global_workflow.py 通过；运行中的 8766 返回新源编号 1.1.1.5，覆盖核对无引用问题。

No conflicts found in: final_specs/spec.md（只改共用指南，不改应用规格）。

## Follow-up 242 — 2026-10-11 17:21:12
Source: user_input/follow_ups/202610.md - section 242
Summary: 「观众是主角」升为六模块第一原则；观众页加「观众轨」做法，决策记录集级与场级都要写观众。

Auto-updated:
- `.agents/skills/ai-videos-pipeline/SKILL.md` — 模块表前加「第一原则：观众是主角」。
- `.agents/skills/ai-videos-pipeline/modules/story-structure.md` — 开头加一句总则。
- `.agents/skills/ai-videos-pipeline/modules/story-audience.md` — 开头引言、「观众轨」小节，原则表把观众是主角挪到第一行。
- `.agents/skills/ai-videos-pipeline/modules/decisions.md` — 集级故事记录重点加观众轨；场级记录加「观众」小节。

Validation: workflow_catalog --check 11 组 / 140 源；test_global_workflow.py 12 通过 / 1 跳过；sync_agent_skills --check 4 / 8。

No conflicts found in: final_specs/spec.md（只改共用指南）。

## Follow-up 243 — 2026-10-11 17:31:11
Source: user_input/follow_ups/202610.md - section 243
Summary: 观众页加「先定体验，再找事件」（体验地图 → 求量 → 选事件 → 排顺序）；故事结构「构思」与集级决策记录同步。

Auto-updated:
- `.agents/skills/ai-videos-pipeline/modules/story-audience.md` — 新小节、两个片例；落到下游与出处更新。
- `.agents/skills/ai-videos-pipeline/modules/story-structure.md` — 「构思」行改为先定观众体验，大纲放最后。
- `.agents/skills/ai-videos-pipeline/modules/decisions.md` — 集级故事记录加体验地图与选事件理由。
- `.audit/adhoc_agents/2026-10-11/plot-casting/source.md` — 访谈要点与时间码。

Validation: workflow_catalog --check 11 组 / 140 源；test_global_workflow.py 12 通过 / 1 跳过；sync_agent_skills --check 4 / 8；覆盖核对无引用问题。

No conflicts found in: final_specs/spec.md（只改共用指南）。

## Follow-up 244 — 2026-10-11 17:49:17
Source: user_input/follow_ups/202610.md - section 244
Summary: 剧级一句话观众体验（README「观众体验」，用户定）成为故事创作必备输入；集级体验写在集级故事决策记录开头，边拍边加；全景图同步。

Auto-updated:
- `.agents/skills/ai-videos-pipeline/modules/story-audience.md` — 「先定体验，再找事件」前加剧级与集级体验规则；体验地图从剧级往下。
- `.agents/skills/ai-videos-pipeline/SKILL.md` — 故事创作先读剧 README 的「观众体验」，缺了先问。
- `.agents/skills/ai-videos-pipeline/modules/decisions.md` — 集级故事记录开头写本集体验及对剧级体验的服务。
- `.agents/references/project/ai_video_workflow_map.json` — 故事创作步骤与输入、影视改编镜头步骤更新。

Validation: workflow_catalog --check 11 组 / 140 源；管理应用 workflow 相关测试 51 通过 / 1 跳过；sync_agent_skills --check 4 / 8；覆盖核对无引用问题。

No conflicts found in: final_specs/spec.md（只改共用指南与全景数据）。剧侧（shengji_zhilu）README 未改，等用户定剧级体验。

## Follow-up 245 — 2026-10-11 18:10:02
Source: user_input/follow_ups/202610.md - section 245
Summary: 编译器 v9：防分身只约束人物；镜内有动物（m 键）时按「画面」写的数量出现，负面词改「同一人物出现两次」。

Auto-updated:
- `projects/ai_video_management/libs/common/episode_workflow.py` — COMPILER_VERSION 9；ANTI_TWIN_RULE 改「人物」；新增 ANIMAL_COUNT_RULE；BASE_NEGATIVES 改「同一人物出现两次」。
- `projects/ai_video_management/libs/domain/entities/episode_workflow__entity.py` — 「要求」行按镜内 m 键动物追加 ANIMAL_COUNT_RULE。
- `projects/ai_video_management/tests/test_episode_workflow.py` — 新增 test_animals_may_appear_several_times_people_only_once；原「要求」行断言改为「人物」。
- `final_specs/spec.md` — 编译一节补 v9。
- `.agents/skills/ai-videos-pipeline/modules/prompts-rules.md`、`prompts-structure.md` — 防分身固定句与样例同步。
- `user_input/revised_prompt.md` — 245 追加。

Validation: test_episode_workflow.py 36 通过（新增 1 条先红后绿）；后端全量 326 通过 / 1 跳过。

## Follow-up 251 — 2026-10-11 19:56:58
Source: user_input/follow_ups/202610.md - section 251（原写作 245，与并行会话撞号后改号）
Summary: 剧级一句话体验保持抽象，不点名人物、不写情节。

Auto-updated:
- `.agents/skills/ai-videos-pipeline/modules/story-audience.md` — 剧级体验规则补一句。

No conflicts found in: final_specs/spec.md。

## Follow-up 246 — 2026-10-11 19:58:32
Source: user_input/follow_ups/202610.md - section 246
Summary: 全剧 Vision（剧 README「Vision（观众体验）」）贯穿所有模块：创作前读、取舍对照、审查第一问是否满足。

Auto-updated:
- `.agents/skills/ai-videos-pipeline/SKILL.md` — 新增「全剧 Vision」段；故事创作读 README 的 Vision。
- `modules/decisions.md` — 新增「对照 Vision」：决策记录开头一行 Vision，审查第一问。
- `modules/story-audience.md`、`filming.md`、`prompts-generate.md`（review.md 加 Vision 项）、`edit.md`、`edit-lock.md`、`sound.md`、`delivery.md` — 各自对照 Vision。
- `.agents/references/project/ai_video_workflow_map.json` — summary 加 Vision；每个模块关卡加「对照全剧 Vision」。

Validation: workflow_catalog --check 11 组 / 140 源；管理应用 workflow 测试 52 通过 / 1 跳过；sync_agent_skills --check 4 / 8；覆盖核对无引用问题。

No conflicts found in: final_specs/spec.md。剧侧见 shengji_zhilu follow-up 033。

## Follow-up 247 — 2026-10-11 19:59:41
Source: user_input/follow_ups/202610.md - section 247
Summary: 观众原则与 Vision 的审查、测试与评分设计，写进测试体系提案 §15（待批准，未实施）。

Auto-updated:
- `findings/test_system_proposal.md` — 新增 §15：三层分工、评分卡 S1–S5、成对样本回归、落地顺序与 3 个待决定事项。

No conflicts found in: final_specs/spec.md（提案未批准，暂不改规格）；§1 原则不变。

## Follow-up 248 — 2026-10-11 20:00:04
Source: user_input/follow_ups/202610.md - section 248
Summary: 核对 240–247 的改动都在共用源（.agents/、剧目录、specs/），未写进 .claude 私有位置；AGENTS.md 短剧制作路由加 Vision 指针。

Auto-updated:
- `AGENTS.md` — 短剧制作一行加「Vision（观众体验）是全剧宗旨；第一原则观众是主角」。

Validation: sync_agent_skills --check 4 / 8；workflow_catalog --check 11 组 / 140 源。

No conflicts found in: CLAUDE.md（导入 AGENTS.md，不另写）。

## Follow-up 247 补记 — 2026-10-11 20:06:03
Source: user_input/follow_ups/202610.md - section 247（用户追问「既然都确定版本了为什么还要拦」）
Summary: 措辞澄清：确定性检查放在代理交稿给用户确定之前，拦代理不拦用户。

Auto-updated:
- `findings/test_system_proposal.md` — §15.1 表格与 §15.5 ① 改写。

## Follow-up 249 — 2026-10-11 20:09:23
Source: user_input/follow_ups/202610.md - section 249
Summary: 实施交稿前自检（tools/audience_check.py）与评分卡 S1–S4；S5 延后。

Auto-updated:
- `tools/audience_check.py`（新）— 查 README 的 Vision、集级本集体验 / Vision / 体验地图（孤儿事件）/ 观众轨、场级 Vision 与「观众」小节、2026-10-12 起出片 review 的 Vision 项。
- `tools/tests/test_audience_check.py`（新）— 7 条；变异检查（检查器恒返回空）6 条失败。
- `.agents/skills/ai-videos-pipeline/modules/decisions.md` — 新增「交稿前自检」「评分卡（确定时由用户打）」。
- `.agents/skills/ai-videos-pipeline/SKILL.md`、`modules/edit-lock.md` — 指针；S5 待加。
- `.agents/references/project/workflow_catalog.json` — 登记 tools/audience_check.py（2.3.42；11 组 / 141 源）。
- `findings/test_system_proposal.md` — §15.6 决定与实施状态。

Validation: tools 测试 81 通过；新测试 7 通过；workflow_catalog --check 11 组 / 141 源；管理应用 workflow 测试 52 通过 / 1 跳过；sync_agent_skills --check 4 / 8；覆盖核对无引用问题。实跑 shengji_zhilu ep01：25 项缺失（记录早于新规则，交稿前再补）。

No conflicts found in: final_specs/spec.md（提案未整体批准）。

## Follow-up 250 — 2026-10-11 20:22:05
Source: user_input/follow_ups/202610.md - section 250
Summary: 核心（这部剧唯一关于什么）并入全剧 Vision，贯穿创作、审查与自检。

Auto-updated:
- `.agents/skills/ai-videos-pipeline/modules/story-audience.md` — 新增「核心：这部剧到底关于什么」（是什么、不是 log line、不是题材清单、应该 / 不应该、片例）；出处更新。
- `.agents/skills/ai-videos-pipeline/SKILL.md`、`AGENTS.md` — Vision 包括核心。
- `modules/decisions.md` — 自检格式加核心行；评分卡 S1 改为 Vision 与核心契合。
- `tools/audience_check.py`、`tools/tests/test_audience_check.py` — README 缺「核心：」即报；新增 1 条测试（共 8 条）。
- `.audit/adhoc_agents/2026-10-11/whats-it-about/source.md`（新）；`plot-casting/source.md` 讲者推定为 Corey Mandell。

Validation: tools 测试全过；workflow_catalog --check 11 组 / 141 源；管理应用 workflow 测试通过；sync_agent_skills --check 4 / 8；覆盖核对无引用问题。

No conflicts found in: final_specs/spec.md。剧侧见 shengji_zhilu follow-up 034。

## Follow-up 252 — 2026-10-11 20:25:44
Source: user_input/follow_ups/202610.md - section 252
Summary: 删除等高风险本地操作不用先问（用户定）；照常核对目标、不可再生的先备份，不含他人未提交改动、对外发布与视频生成。

Auto-updated:
- `CONVENTIONS.md` — 新增「高风险本地操作不用先问」；AUTONOMOUS 一节与「脚本引号按实际 shell 处理」一条同步。

## Follow-up 253 — 2026-10-11 20:25:44
Source: user_input/follow_ups/202610.md - section 253
Summary: 出片审核模板加空的「Vision：」项（落实 249）。

Auto-updated:
- `tools/shot_take.py` — REVIEW_TEMPLATE 加「Vision：」；文档串同步。
- `tools/tests/test_shot_take_review_template.py` — 新增。

Validation: tools 测试 83 通过（新增 1 条先红后绿）。

## Follow-up 254 — 2026-10-11 20:26:31
Source: user_input/follow_ups/202610.md - section 254
Summary: 修 audience_check 空项跨行误判。

Auto-updated:
- `tools/audience_check.py` — `_line_value` 的 \s* 改为 [ \t]*。
- `tools/tests/test_audience_check.py` — 回归测试 1 条（共 9 条）。

Validation: tools 测试 84 通过。

No conflicts found in: final_specs/spec.md。

## Follow-up 255 — 2026-10-11 20:30:38
Source: user_input/follow_ups/202610.md - section 255
Summary: 六个问题并入故事创作；影视改编「观众怎样看见」与不写转场；决策记录与全景图同步。

Auto-updated:
- `.agents/skills/ai-videos-pipeline/modules/story-questions.md`（新，1.1.1.6）。
- `modules/story-structure.md`（要素表加「六个问题」）、`story-characters.md`（每个角色都以为自己是主角）、`filming.md`（观众怎样看见；不写转场）、`decisions.md`（集级故事记录写六个问题的答案）。
- `.agents/references/project/workflow_catalog.json`（11 组 / 143 源）、`ai_video_workflow_map.json`（故事步骤加「本集六个问题」）、`ai_video_workflow.md`。
- `.audit/adhoc_agents/2026-10-11/six-questions/source.md`（新）。

Validation: workflow_catalog --check 11 组 / 143 源；管理应用 workflow 测试 52 通过 / 1 跳过；sync_agent_skills --check 4 / 8；覆盖核对无引用问题。

No conflicts found in: final_specs/spec.md。交稿前自检未加六个问题（只作思考工具，见回复）。

## Follow-up 256 — 2026-10-11 20:40:37
Source: user_input/follow_ups/202610.md - section 256
Summary: 地点字幕进成片交付；抵达 / 建立镜头设计时在集级分镜记录准备文字。

Auto-updated:
- `.agents/skills/ai-videos-pipeline/modules/delivery.md` — 「地点字幕」一行，通用写法；剧专属的语言与样式留在各剧目录。
- `.agents/skills/ai-videos-pipeline/modules/filming-functions.md` — 建立镜头一行加地点字幕登记。

## Follow-up 257 — 2026-10-11 20:44:36
Source: user_input/follow_ups/202610.md - section 257
Summary: Glenn Gers 长访谈精华并入「六个问题与写场」，影视改编与决策记录同步。

Auto-updated:
- `modules/story-questions.md` — 改名「六个问题与写场」；新增八节（场、大纲、台词是行动、选择与代价、两种写、结构理论是工具、喜欢人物、意见要翻译成场）。
- `modules/filming-scenes.md` — purpose 开头一句写主动句核心动作。
- `modules/filming-scene-anatomy.md` — 每个在场的人有目的、主角有行动、台词是行动。
- `modules/story-structure.md` — 部件是工具。
- `modules/story-sympathy.md` — 底层是知道他想要什么。
- `modules/story-audience.md` — 拿掉核心要换新核心、主角行动不分给两人。
- `modules/decisions.md` — 意见翻译成场；两全要求给二选一与代价。
- `workflow_catalog.json` 标题、`ai_video_workflow.md`；`.audit/adhoc_agents/2026-10-11/glenn-gers-long/source.md`（新）。

Validation: workflow_catalog --check 11 组 / 143 源；管理应用 workflow 测试 52 通过 / 1 跳过；sync_agent_skills --check 4 / 8；覆盖核对无引用问题。

No conflicts found in: final_specs/spec.md。

## Follow-up 258 — 2026-10-11 23:08:39
Source: user_input/follow_ups/202610.md - section 258
Summary: 出片工具下载后整片解码核验（截断的不落盘、重下）；上传端失败且未扣费可重提（B-003）。

Auto-updated:
- `tools/shot_take.py` — media_problem；wait_and_record 下载核验与重下。
- `tools/dreamina_receipt.py` — 上传端失败判定放宽到「upload resource」且未扣费。
- `tools/tests/test_shot_take_media_check.py`（新）、`tools/tests/test_dreamina_receipt.py`（加三条）。

Validation: tools 测试 89 通过（新增 5 条，先红后绿）。

## Follow-up 259 — 2026-10-15 12:13:41
Source: user_input/follow_ups/202610.md - section 259
Summary: 单场编译：一场参考齐了就能编译这一场；每场记编译来源，资料包按场判断过期。

Auto-updated:
- `libs/domain/entities/episode_workflow__entity.py` — compile 加 scene_id；编译场记 source；prompts 场允许 source 字段。
- `libs/common/episode_workflow.py` — scene_revision。
- `libs/application/commands/episode_workflow__command.py`、`apps/api/routes/episode_workflow__route.py` — 透传 scene。
- `tools/shot_pack.py` — 按场判过期；cmd 拒绝要重编译的镜。
- `tests/test_episode_workflow.py`（加三条）、`tools/tests/test_shot_pack_scene_source.py`（新）。

Validation: 管理应用测试 329 通过 / 1 跳过；tools 测试 95 通过（新增 6 条，先红后绿）。

## Follow-up 260 — 2026-10-15 20:06:12
Source: user_input/follow_ups/202610.md - section 260
Summary: 整集审片串联：每镜最新一条按分镜顺序拼成一条视频，带章节，在集页面一起看。

Auto-updated:
- `libs/common/review_reel.py`、`libs/domain/value_objects/review_reel__valueobject.py`、`libs/domain/errors/review_reel__error.py` — 规格常量、计划与章节、错误。
- `libs/infrastructure/readers/review_reel__reader.py`、`libs/infrastructure/writers/review_reel__writer.py` — 按分镜列每镜生成条；ffmpeg 逐条统一规格（按画面长度截断）、缓存中间件、concat、清单与进度落盘。
- `libs/application/{queries,commands,dtos}/review_reel__*.py` — 状态（指纹判过期、中断识别、审核状态刷新）与后台拼接。
- `apps/api/routes/review_reel__route.py`、`container.py`、`routes/__init__.py`、`app_factory.py` — GET / POST `/api/review-reel`，错误映射。
- `apps/ui/src/components/ReviewReelPanel.tsx`、`src/lib/reviewReel.ts`、`EpisodeWorkflowPage.tsx/.css` — 集页面「审片串联」入口、播放器与章节。
- `.gitignore` — `ai_videos/**/review_reel/`。
- `final_specs/spec.md` — 新增「整集审片串联」一节；UI 只读说明注明例外。
- 测试：`tests/test_review_reel.py`（新，7 条）、`tests/test_api_write_origin_guard.py`（加 POST /api/review-reel 一例）、`apps/ui/test/review-reel.test.tsx`（新，5 条）。

No conflicts found in: interview、findings、validation（未涉及）。

## Follow-up 262 — 2026-10-16 08:24:50
Source: user_input/follow_ups/202610.md - section 262
Summary: previz 人偶带上手持物：overhead `[[carry]]`（手 / 背）＋机检，previz 在手里随 `[[pose]]` 握法换位、背着斜背，兵器命中抄进 previz 自检（shengji_zhilu follow-up 056「previz 人偶带锤」）。

Auto-updated:
- `tools/previz/planschema.py` — CARRY_KINDS（件 → 缺省长、缺省握法）、HAND_GRIPS（加举手R）、SHIELD_GRIPS（加背盾＝边跑边甩到身后）、BACK_GRIPS、SLUNG；PREVIZ_ENGINE 052 → 262。
- `tools/previz/build_previz.py` — 持物姿态表改由 planschema 派生；新姿态「斜背」（头在右肩后上方、柄与竖直成 25° 落向左腰后下方）与「举手R」握法；剑＝短柄＋长刃；全长不到 0.8 m 的锤 / 斧头小一号。
- `tools/shot_overhead.py` — KEYS 加 `carry`；carry_errors 进构建闸门（人 / 件 / 位置 / 时段 / 握法合法，同一件不重叠，同 key 不同时在两人身上或地上的 `[[prop]]`，兵器 `[[hit]]` 那一刻手里有这件，手里的盾只走 shield）；审阅图侧栏「带着：」。
- `tools/overhead_previz.py` — carry_segments（`[[carry]]` 与 shield → `[[角色.持物]]`）、hit_checks（兵器、不落空的 `[[hit]]` → `[[命中]]`）。
- `tools/tests/test_carry_previz.py`（新，10 条，先红后绿）。
- `.agents/skills/ai-videos-pipeline/modules/prompts-overhead.md`、`prompts-previz.md` — `[[carry]]` 写法与 previz 手持物、命中 blocker。
- `final_specs/spec.md` — 新增「Overhead 与 previz 的手持物」一节。

Validation: tools 测试 106 通过（含新增 10 条）；EP1 `shot_overhead --all` 198 镜 blocker 0（warning 4，s17 st22 两名暴徒近身停留，非本次引入）；144 镜补 `[[carry]]`，previz 判「要」的 27 镜里 23 镜带持物、全部重渲（11 下命中自检全过），131 镜取景静帧重出 130 过、s9 st8 插入特写「基准主体在画框外」为既有问题（之前也没有静帧戳）；`shot_pack sync` / `check` ok 198；workflow_catalog --check 11 组 / 144 源；sync_agent_skills --check 通过。

No conflicts found in: interview、findings、validation（未涉及）；管理应用代码未动。

## Follow-up 270 — 2026-10-17 13:50:00

Source: user_input/follow_ups/202610.md - section 270
Summary: 图片只用 Codex 内置出图 → ElevenLabs，即梦只用于视频；取代 238 的「即梦作图片最低选项」。

Auto-updated:
- `tools/image_engine.py` — CHOICES / AUTO_ORDER 去掉即梦，点名即梦报错，新增 `reject_dreamina_image()`。
- `tools/service_request.py` — 即梦图片操作不论归属一律拒绝。
- `tools/gen_char_images.py`、`gen_outfit_views.py`、`gen_equipment.py`、`gen_bg_assets.py`、`gen_bg_images.py`、`dreamina_image.py` — 引擎说明与帮助文字。
- `tools/tests/test_scene_image_policy.py`、`test_outfit_view_refs.py`、`test_service_request.py`。
- `CONVENTIONS.md`、`.agents/skills/ai-videos-pipeline/resources/assets.md`、`.agents/references/project/paid_services.md`、`ai_video_workflow.md`、`modules/prompts-references.md`、`.agents/skills/codex-imagegen/SKILL.md`。

Validation: tools 测试 121 通过；workflow_catalog --check 11 组 / 143 源；sync_agent_skills --check 通过。

No conflicts found in: final_specs、interview、findings、validation（未涉及）；管理应用代码未动。

## Follow-up 271 — 2026-10-17 20:40:00
Source: user_input/follow_ups/202610.md - section 271
Summary: 影视改编场页面加「场的走位图」：俯视简笔画底图，人与物用颜色与形状表示，镜内移动画编号虚线箭头。

Auto-updated:
- `tools/scene_blocking.py`（新）、`tools/shot_overhead.py`（抽出 `sketch_site`；画完重画所在场走位图）
- `apps/ui/src/components/EpisodeWorkflowPage.tsx`、`EpisodeWorkflowPage.css`、`ZoomableImage.tsx`
- `tools/tests/test_scene_blocking.py`、`apps/ui/test/episode-scenes.test.tsx`
- `.agents/skills/ai-videos-pipeline/modules/prompts-overhead.md`、`.agents/references/project/workflow_catalog.json`

Validation: tools 测试全过；UI 新测试通过（`workflow-map.test.tsx` 1 条预先存在的失败与本次无关）；tsc 通过；workflow_catalog --check 11 组 / 144 源。

No conflicts found in: final_specs、interview、findings、validation。

## Follow-up 272 — 2026-10-17 23:40:00
Source: user_input/follow_ups/202610.md - section 272
Summary: `shot_take.py submit --stage final --no-draft <理由>`：用户明确要求时不经草稿直接出正式条。

Auto-updated:
- `tools/shot_take.py`、`tools/tests/test_shot_take_stages.py`、`.agents/skills/ai-videos-pipeline/modules/prompts-generate.md`

Validation: tools 测试 129 通过。

## Follow-up 273 — 2026-10-17 23:55:00
Source: user_input/follow_ups/202610.md - section 273
Summary: 场次页加「正片」标签：每镜一格显示最新正式条，可放大、可审「通过 / 不通过」。

Auto-updated:
- `apps/ui/src/components/SceneDraftsPanel.tsx`、`EpisodeWorkflowPage.tsx`
- `libs/application/commands/shot_take__command.py`
- `tests/test_shot_take_verdict.py`、`apps/ui/test/scene-drafts.test.tsx`

Validation: 后端 10 通过；UI 82 通过（1 条预先存在的 workflow-map 失败与本次无关）；tsc 通过。

## Follow-up 274 — 2026-10-18 00:30:00
Source: user_input/follow_ups/202610.md - section 274
Summary: 编译器 v10：同一张卡在 overhead 里站了几个人，prompt「人物」行就写几个人；例外句改为「群演与动物」。

Auto-updated:
- `libs/domain/value_objects/shot_materials__valueobject.py`、`libs/infrastructure/readers/shot_materials__reader.py`、`libs/domain/entities/episode_workflow__entity.py`、`libs/common/episode_workflow.py`
- `tests/test_episode_workflow.py`、`.agents/skills/ai-videos-pipeline/modules/prompts-rules.md`

Validation: 管理应用测试 363 通过；shengji EP1 重编译、资料包 32 个一致。

## Follow-up 276 — 2026-10-18 03:10:00
Source: user_input/follow_ups/202610.md - section 276
Summary: 编译器 v11：群演 / 同卡多人的镜负面词不再写「多出来的人」，例外句要求「一个都不能少」；镜头目录有 `planning/{stN}_first_frame.png` 时作为首帧排在参考第一位。

Auto-updated:
- `libs/common/episode_workflow.py`、`libs/domain/value_objects/shot_materials__valueobject.py`、`libs/infrastructure/readers/shot_materials__reader.py`、`libs/domain/entities/episode_workflow__entity.py`
- `tests/test_episode_workflow.py`、`.agents/skills/ai-videos-pipeline/modules/prompts-rules.md`、`prompts-generate.md`

Validation: 管理应用后端 364 通过、1 跳过；shengji EP1 v11 整集重编译、资料包 32 个一致。

## Follow-up 277 — 2026-10-18 09:00:00
Source: user_input/follow_ups/202610.md - section 277
Summary: 新增集级剪辑工具 `tools/episode_cut.py`：转场菜单（17 种 + J/L + 片头片尾淡入淡出）、按决定接场并回读对账、在两场交界出转场样片供挑选。

Auto-updated:
- `tools/episode_cut.py`、`tools/tests/test_episode_cut.py`、`tools/scene_cut.py`（文档指向）
- `.agents/skills/ai-videos-pipeline/modules/edit.md`、`edit-transitions.md`、`.agents/references/project/workflow_catalog.json`

Validation: tools 测试 test_episode_cut 4 通过；shengji EP1 s1+s2 join 回读时长对、切点 4/4 对上、无意外切点；gallery 出片 106 秒；workflow_catalog --check 通过。

## Follow-up 278 — 2026-10-18 10:20:00
Source: user_input/follow_ups/202610.md - section 278
Summary: 剪辑页加「整集」：播放各场接起来的成片（按版本），列各场位置与转场（可点跳转）、绑定 sha 的独立审稿结论，以及可按索引跳转的转场样片；转场菜单挪到 `libs/common/scene_cut.py` 供工具与界面共用。

Auto-updated:
- `libs/common/scene_cut.py`、`libs/infrastructure/readers/scene_cut__reader.py`、`tree__reader.py`、`libs/application/dtos/scene_cut__dto.py`、`libs/application/queries/scene_cut__query.py`、`tests/test_scene_cut.py`
- `apps/ui/src/components/EditStagePanel.tsx`、`EpisodeWorkflowPage.css`、`apps/ui/src/lib/sceneCuts.ts`、`apps/ui/test/edit-stage.test.tsx`、`README.md`、`tools/episode_cut.py`

Validation: 后端 367 通过、1 跳过；edit-stage 5 通过；tsc -b 通过；本机 UI 实际打开整集页核对。

## Follow-up 279 — 2026-10-18 10:55:00
Source: user_input/follow_ups/202610.md - section 279
Summary: `shot_pack` 检查走位预演是否按当前 overhead 渲染（配置与渲染戳都要对上），过期就判资料包失效。

Auto-updated:
- `tools/shot_pack.py`、`tools/tests/test_shot_pack_previz_fresh.py`

Validation: 新测试 3 通过；shengji EP1 全集检查 32 个一致（重渲 s4 previz 后）。

## Follow-up 280 — 2026-10-18 11:20:00
Source: user_input/follow_ups/202610.md - section 280
Summary: 侧栏文件树按需加载（`/api/tree?lazy=1` + `/api/tree/subtree`，首次加载 10 秒 / 8.8 MB → 约 1.7 秒 / 1 MB）；`/api/events` 把 `ai_videos/` 的文件变化推给页面，侧栏、剧页、剪辑、阅读器只重取变化的部分，不用再手动刷新。

Auto-updated:
- `libs/infrastructure/readers/tree__reader.py`、`libs/application/queries/tree__query.py`、`apps/api/routes/tree__route.py`、`libs/infrastructure/watchers/file_change__watcher.py`（新）、`apps/api/container.py`、`requirements.txt`、`pyproject.toml`、`tests/test_tree_lazy.py`（新）、`tests/test_file_events.py`（新）
- `apps/ui/src/{App.tsx,api.ts,types.ts}`、`apps/ui/src/lib/{lazyTree.ts,fileEvents.ts}`（新）、`apps/ui/src/components/{TreeLoaderContext.tsx（新）,Sidebar.tsx,Reader.tsx,EpisodeWorkflowPage.tsx,CharacterGrid.tsx,DeletedView.tsx}`、`apps/ui/src/markdown/renderer.tsx`、`apps/ui/test/lazy-tree.test.tsx`（新）、`README.md`、`final_specs/spec.md`（FR-107、FR-108、NFR-2）

Validation: 后端 377 通过、1 跳过；前端 91/92（失败项 workflow-map 改动前即失败）；tsc 通过；本机经开发代理实测懒加载与 SSE 推送。
补记（280）：浏览器实测——打开 shengji EP1 剪辑页正常、视频在；侧栏展开 1_资产库 › characters › c1_Aaron 按需取到内容；在 c1_Aaron 写入一个临时文件约 3 秒内出现在侧栏、删掉后消失，无需刷新。另一会话持续往 dota 新建角色文件夹时侧栏会反复整树重取，已改为同一时间只跑一次、期间的变化合并成随后一次；watcher 忽略的目录与 ExposedTree 的排除目录一致。
补记（280）：`test/workflow-map.test.tsx` 第 44 行仍断言旧门槛文案「锁片（用户批准）」，follow-up 246 已改为「锁片（用户批准）；对照全剧 Vision」（`ai_video_workflow_map.json`），断言按现文案更新；前端 92/92 通过。


## Follow-up 281 — 2026-10-18 14:40:00
Source: user_input/follow_ups/202610.md - section 281
Summary: 默认所有镜头都不做 previz：`tools/shot_overhead.py` 的 `previz_decision` 只在 `[meta] previz = true` 且有理由时要 previz，复杂镜判据只作提示；规范同步；出片审核清单补三项（突发动静的反应、伤口位置跨镜一致、动作僵硬）。

Auto-updated:
- `tools/shot_overhead.py`、`tools/tests/test_shot_overhead_previz_default.py`（新）
- `.agents/skills/ai-videos-pipeline/{SKILL.md,modules/prompts-previz.md,modules/prompts-overhead.md,modules/prompts-references.md,modules/prompts.md,modules/prompts-generate.md}`、`.agents/references/project/{ai_video_workflow.md,ai_video_workflow_map.json,workflow_catalog.json}`、`ai_videos/shengji_zhilu/README.md`、`final_specs/spec.md`

Validation: previz 相关测试 19 项通过（`tools/tests/test_shot_overhead_previz_default.py`、`test_carry_previz.py`、`test_shot_overhead_gate_opening.py`、`test_shot_pack_previz_fresh.py`）；`python tools/workflow_catalog.py --check`、`python tools/sync_agent_skills.py --check` 通过。已有镜头未重跑。


## Follow-up 282 — 2026-10-18 15:45:00
Source: user_input/follow_ups/202610.md - section 282
Summary: 分镜镜头可选 `allow_negatives`：只在这一镜去掉列出的剧级负面词（施法镜放开「夸张金光」），词不在剧负面词里拒绝编译；编译器 v12。

Auto-updated:
- `libs/domain/entities/episode_workflow__entity.py`、`libs/common/episode_workflow.py`、`tests/test_episode_workflow.py`
- `.agents/skills/ai-videos-pipeline/modules/{prompts-rules.md,prompts.md,filming.md}`、`final_specs/spec.md`

Validation: `tests/test_episode_workflow.py` 52 通过；后端全量 380 通过、1 跳过、2 失败——均与本次无关：`test_global_workflow` 报 `paid_services.md` 引用的 `tools/voice_design.py`（另一会话新加、未入目录）未登记，`test_tree_walker_consumer_walk` 报 dota 资产里一张 `.gif` 被当成图片。shengji EP1 按 v12 整集重编，资料包 ok 44。

## Follow-up 283 — 2026-10-18 17:00:00
Source: user_input/follow_ups/202610.md - section 283
Summary: 新增后期试做工具 `tools/episode_post.py`：在集级剪辑成片上做声音（保台词、压原声、合成环境声床、响度）、中英双语字幕（逐词对齐，烧入 + .srt）与地名字卡。

Auto-updated:
- `tools/episode_post.py`、`tools/tests/test_episode_post.py`、`.agents/references/project/workflow_catalog.json`

Validation: 工具测试 146 通过；shengji EP1 post_v1 回读时长对、-15.9 LUFS、真峰值 -1.4 dBFS；workflow_catalog --check 通过。

## Follow-up 284 — 2026-10-18 20:10:00
Source: user_input/follow_ups/202610.md - section 284
Summary: `characters/` / `props/` 的卡目录可再分一层不带键的分组目录（dota 按阵营）；列卡只走 `libs/common/asset_group.py`，管理应用与 `tools/` 共用，平铺剧不变。

Auto-updated:
- `libs/common/asset_group.py`（新）、`libs/common/series_shared.py`（`layout_children`）、`libs/common/prop_key.py`（`is_folder_name`）
- `libs/infrastructure/readers/{character__reader,shot_materials__reader}.py`、`libs/infrastructure/writers/character_video__writer.py`
- `apps/ui/src/lib/{dramas,characterDir}.ts`、`apps/ui/src/components/{CharacterGrid,SiblingMedia}.tsx`、`apps/ui/src/styles.css`
- `tools/{gen_char_images,gen_turntable_videos,char_assets,episode_shots,skill_pack,gen_outfit_views,character_sheet,image_fetch,props_lib,gen_bg_assets}.py`
- 测试：`tests/test_asset_groups.py`（15）、`apps/ui/test/character-groups.test.ts`（3）、`tools/tests/test_asset_groups.py`（10）
- `README.md`、`final_specs/spec.md`（FR-109）、`.agents/skills/ai-videos-pipeline/resources/assets.md`

No conflicts found in: interview/qa.md, findings/, validation/

Validation: 后端 395 通过、1 跳过、2 失败（均为改动前已有：`test_global_workflow` 报 `paid_services.md` 引用的 `tools/skill_pack.py`、`tools/voice_design.py` 未登记；`test_tree_walker_consumer_walk` 报 dota 资产里一张 `.gif`）；前端 Vitest 95 通过、`tsc --noEmit` 通过；工具测试 156 通过；`workflow_catalog.py --check`、`sync_agent_skills.py --check` 通过。

## 2026-10-18 — follow-up 285

- `tests/test_tree_walker_consumer_walk.py::test_image_leaves_typed_as_image` 改用读取器的 `_IMAGE_EXTENSIONS`（gif / webp / jpeg / bmp 本来就是图片）；dota_yingxiong 的模型参考动图不再误报。
- `.agents/references/project/workflow_catalog.json` 登记 `tools/skill_pack.py`、`tools/voice_design.py`、`projects/ai_video_management/libs/common/asset_group.py`（`workflow_catalog.py --fix` 编号）。

No conflicts found in: interview/qa.md, findings/, final_specs/spec.md, validation/

Validation: 后端 397 通过、1 跳过、0 失败；`workflow_catalog.py --check` 通过。

## Follow-up 286 — 2026-10-18 21:00:00
Source: user_input/follow_ups/202610.md - section 286
Summary: 人物卡正文页顶部新增「样片与正片」review 区（正片 / 样片 / 剪辑拼接），后端 `GET /api/character-reel`；只对有技能视频的人物显示。

Auto-updated:
- `libs/infrastructure/readers/character_reel__reader.py`、`libs/infrastructure/daos/character_reel__dao.py`、`libs/application/{queries/character_reel__query.py,dtos/character_reel__dto.py}`（新）
- `libs/infrastructure/readers/shot_renders__reader.py`（公开 `takes()`，镜头与技能共用）、`libs/domain/errors/character_video__error.py`（`NotCharacterCardDirError`）、`apps/api/{app_factory.py,container.py,routes/character__route.py}`
- `apps/ui/src/{lib/characterReel.ts,components/CharacterReelPanel.tsx}`（新）、`apps/ui/src/components/Reader.tsx`、`apps/ui/src/styles.css`
- 测试：`tests/test_character_reel.py`（9）、`apps/ui/test/character-reel.test.tsx`（5）
- `README.md`、`final_specs/spec.md`（FR-110）

No conflicts found in: interview/qa.md, findings/, validation/

Validation: 后端 406 通过、1 跳过；前端 Vitest 100 通过、`tsc -b` 通过、`npm run build` 通过。真实数据（dota_yingxiong c65_Axe）：正片 5、样片 18、剪辑拼接草稿 5 / 正片 1。

## 2026-10-18 — follow-up 287

- `apps/ui/src/components/CharacterReelPanel.tsx`：剪辑拼接用本地 `REEL_CUT_ORDER = ["final", "draft"]`，正片剪辑在前；共享 `CUT_STAGES`（剪辑模块页）不变。`apps/ui/test/character-reel.test.tsx` 加顺序断言。

No conflicts found in: interview/qa.md, findings/, validation/；`final_specs/spec.md` FR-110 的「草稿剪辑 / 正片剪辑分开」仍成立。

Validation: Vitest `character-reel.test.tsx` 5 通过；`tsc -b` 通过。


## Follow-up 288 — 2026-10-18 23:59:45
Source: user_input/follow_ups/202610.md - section 288
Summary: 人物「样片与正片」的剪辑拼接也读人物目录 `demo/edit/{draft,final}/`（排在前面），各集剪辑按原规则；dota_yingxiong 斧王 demo 搬出 `episodes/ep01/`。

Auto-updated:
- `libs/infrastructure/readers/character_reel__reader.py`：`_cuts` 先读 `{人物目录}/demo/` 的集级剪辑（带 `_episode: "demo"`、`_own`），再读 `episodes/ep*/`；`DEMO` 常量
- `libs/application/{queries/character_reel__query.py,dtos/character_reel__dto.py}`、`libs/infrastructure/daos/character_reel__dao.py`：`ReelCutQdto.own`；排序 人物目录 → 各集，组内新版本在前
- `apps/ui/src/{lib/characterReel.ts,components/CharacterReelPanel.tsx}`：`ReelCut.own`，人物目录剪辑标「人物 demo · v{N}」
- 测试：`tests/test_character_reel.py`（+2：demo 剪辑在前、没有 episodes 的剧）、`apps/ui/test/character-reel.test.tsx`（+1）
- `README.md`、`final_specs/spec.md`（FR-110）

No conflicts found in: interview/qa.md, findings/, validation/；剪辑模块页 / 剧页在剧没有 `episodes/` 时 `/api/episode-workflow`、`/api/scene-cuts`、`/api/review-reel` 均 200 空状态，无需改。

Validation: 后端 408 通过、1 跳过；前端 Vitest 101 通过、`tsc -b` 通过。真实数据（dota_yingxiong c65_Axe，运行中后端）：剪辑拼接草稿 v5–v1、正片 v6/v3/v2/v1，全部来自人物目录 `demo/`、成片都在。

## Follow-up 289 — 2026-10-19 13:30:00
Source: user_input/follow_ups/202610.md - section 289
Summary: 新增本地音频生成工具 `tools/local_audio.py`（Stable Audio 3 Medium / Small-SFX，只读本地权重）；`tools/episode_post.py` 支持文件环境声床与带台词压低的配乐轨。

Auto-updated:
- `tools/local_audio.py`、`tools/episode_post.py`、`tools/tests/test_episode_post.py`
- `.agents/references/project/workflow_catalog.json`、`.agents/references/project/paid_services.md`、`.agents/skills/ai-videos-pipeline/modules/sound.md`

No conflicts found in: final_specs/spec.md（管理应用不读后期音频，不需改）、interview/qa.md、validation/

Validation: 工具测试 159 通过；workflow_catalog --check 11 组 / 150 源编号连续；shengji EP1 生成 26 条、post_v3 出片回读通过。

## Follow-up 290 — 2026-10-19 20:30:00
Source: user_input/follow_ups/202610.md - section 290
Summary: 剪辑页加「后期试做」：列出 `{集}/post/trial/post_v{N}.json` 各版的成片、响度、每场声音层；`tools/episode_post.py` 对白增益与压缩可调。

Auto-updated:
- `libs/common/scene_cut.py`、`libs/infrastructure/readers/{scene_cut,tree}__reader.py`、`libs/application/{dtos,queries}/scene_cut__*.py`、`tests/test_scene_cut.py`
- `apps/ui/src/lib/sceneCuts.ts`、`apps/ui/src/components/EditStagePanel.tsx`、`apps/ui/test/edit-stage.test.tsx`
- `tools/episode_post.py`、`final_specs/spec.md`

No conflicts found in: interview/qa.md、validation/

Validation: 后端 410 通过、1 跳过；前端 Vitest 102 通过、`tsc -b` 通过；工具测试 159 通过；运行中后端 `/api/scene-cuts`（shengji EP1）返回 posts 3 版（v4 之前）。

## Follow-up 291 — 2026-10-19 21:00:00

Source: user_input/follow_ups/202610.md - section 291
Summary: 删除 Stable Audio 3（权重、环境、代码检出、`tools/local_audio.py`）；本地模型只用完全开源的。

Auto-updated:
- `.agents/references/project/paid_services.md`（商业用途规则 + Stable Audio 3 不用）、`.agents/skills/ai-videos-pipeline/modules/sound.md`、`.agents/references/project/workflow_catalog.json`
- 删除 `tools/local_audio.py`

Validation: `workflow_catalog.py --check` 通过（11 组 / 149 源，编号连续）；仓库内无其他代码引用 `local_audio`。

## Follow-up 292 — 2026-10-20 10:00:00

Source: user_input/follow_ups/202610.md - section 292
Summary: 本地音效工具 `tools/local_sfx.py`（MOSS-SoundEffect-v2.0，Apache-2.0）。

Auto-updated:
- 新增 `tools/local_sfx.py`
- `.agents/references/project/paid_services.md`、`.agents/skills/ai-videos-pipeline/modules/sound.md`、`.agents/references/project/workflow_catalog.json`

Validation: 权重与安装包 sha256 全部对上清单；`workflow_catalog.py --check` 通过（11 组 / 150 源）；食尸鬼 12 条 5 秒试做全部出完（无静音、无削波）。

## Follow-up 293 — 2026-10-21 22:30:00

Source: user_input/follow_ups/202610.md - section 293
Summary: 资产总览页：人物、背景、道具每个资产一格（按分组、键号排），点开预览图片、视频、卡的键与状态、人物技能。

Auto-updated:
- 新增 `libs/infrastructure/{daos,readers}/asset_overview__*.py`、`libs/application/{dtos,queries}/asset_overview__*.py`、`apps/api/routes/asset_overview__route.py`、`tests/test_asset_overview.py`；`apps/api/container.py`、`apps/api/routes/__init__.py`
- 新增 `apps/ui/src/lib/assetOverview.ts`、`apps/ui/src/components/AssetOverviewPage.{tsx,css}`、`apps/ui/test/asset-overview.test.tsx`；`apps/ui/src/App.tsx`、`apps/ui/src/components/DramaPage.tsx`
- `final_specs/spec.md`（FR-111）、项目 README

No conflicts found in: interview/qa.md、validation/

Validation: 后端 419 通过、1 跳过（另 1 个 `test_global_workflow` 失败来自工作区里他处未提交的 `paid_services.md` 引用 `tools/local_voice*.py` 未登记，与本次无关）；前端 Vitest 105 通过、`tsc -b` 通过；运行中的应用打开 dota_yingxiong：人物 173 / 背景 14 / 道具 29，预览、技能正片播放、← / → 切换、按节跳转实测正常。

## Follow-up 294 — 2026-10-22 09:00:00

Source: user_input/follow_ups/202610.md - section 294
Summary: 侧栏「1_资产库」点名字进资产总览，点箭头照常展开。

Auto-updated:
- `libs/infrastructure/readers/tree__reader.py`、`tests/test_tree_display_name_zh.py`
- `final_specs/spec.md`（FR-111）、项目 README

No conflicts found in: interview/qa.md、validation/

Validation: 树相关测试 23 通过；运行中后端 `/api/tree?lazy=1` 的 dota_yingxiong 与 shengji_zhilu「1_资产库」都带链接；浏览器里点「1_资产库」打开总览、展开并高亮。


## Follow-up 295 — 2026-10-22 21:26:00

Source: user_input/follow_ups/202610.md - section 295
Summary: 仙侠作为左侧系列条目，承载公用资产与后续剧目。

Changed: 系列标记、tree reader 的可选共享库链接、资产总览的公共库视图、筛选和预览。没有移动资产或改写其他剧；未保留独立顶栏入口。

Validation: 后端树/沙箱测试12通过；前端公共库与原资产总览测试6通过；TypeScript/Vite构建通过。运行中API返回“仙侠”系列及链接。当前会话没有可用浏览器连接，未宣称实屏验收。既有interview/validation无冲突需覆盖。

## Follow-up 296 — 2026-10-22 22:57:09
Source: user_input/follow_ups/202610.md - section 296
Summary: 公用资产左侧导航显示中文大类、小类、具体资产；类别与资产直接定位总览和预览，图片展示包括建筑场景正侧背三视图。

Auto-updated:
- 公用资产导航与图片展示、共享库分类和图像任务。

最终验证（2026-10-23）：前端相关测试14通过、后端相关测试13通过，TypeScript/Vite构建通过（既有大包提示）；本机Chrome实际验证中文导航逐级点击、直接链接展开与高亮、资产预览及三视图加载，无页面错误。共享库/语义指纹/版本采用/图册脚本检查通过；419次请求均有结果或错误事件，无在途或重复目标。图片采用状态：主图253/256通过，三面板30/48通过，其余保留明确修订状态。


## Follow-up 297 — 2026-10-23
Source: user_input/follow_ups/202610.md - section 297
Summary: Dota 两基地素材与坐标总览接入现有 AI Video 管理站点；撤下临时 8765 服务与独立 HTML。

Auto-updated:
- apps/ui/src/components/BaseLayoutPage.tsx、BaseLayoutPage.css、lib/baseLayout.ts；App 路由与 DramaPage 入口。
- libs/infrastructure/readers/tree__reader.py：workflow.json 配置的剧内基地布局导航，路径限本剧范围。
- Dota workflow.json / base_layout_manifest.json、README 与资产索引指向管理站点。
- final_specs/spec.md、user_input/revised_prompt.md。

Validation: 新增布局交互 3 项、已有资产总览 3 项、剧页/侧栏 7 项通过；后端布局导航与剧树 20 项通过；工作流目录测试 12 项通过、1 项跳过。生产构建通过（现有大包体积警告）；workflow_catalog --fix 无变更、--check 11 组 / 223 源通过。运行中 8766 页面与基地导航、94 个资料文件返回 200。CUA 无可用浏览器，未作真实浏览器截图验收；有组件交互测试与运行接口核对。审计见 .audit/adhoc_agents/2026-10-23/dota-base-layout/native_verification.json。图片生成状态单列 Dota follow-up 099，不把 UI 成功冒称图片完成。

Follow-up 297 补充验证：搭景方案现包含原版地形高程调查图、概念候选、43行摆放JSON、Blender下载和四张体块检查图；原图逐项可下载。前端布局4项＋资产总览3项＋剧页/侧栏7项均通过，后端布局导航/懒树/中文树25项通过。最新生产构建通过。实际本机Chrome无头检查已完成（桌面1440与手机390宽度，图片加载、阵营切换、搭景展开、搜索预览、无页面错误/横向溢出）；替代此前CUA不可用的验证缺口，截图及结果见同审计目录 native_*.png / browser_verification.json。


## Follow-up 298 — 2026-10-24 — 修复图片链接冷启动误报
Source: user_input/follow_ups/202610.md - section 298

资产卡已加载、导航目录仍在请求时，空的路径清单把现存图片链接渲染为无法点击的断链。App 在首次目录返回前将 ai_videos 标为未加载；目录返回后仍判断真实缺失，文件沙箱检查保持。新增 e2e/reader_links.spec.ts 延迟目录响应，实际点击中文图片链接并确认解码，再确认缺失链接仍报断链；旧生产包失败、新包通过。

验证：相关 Vitest 12项通过，Chrome端到端回归1项通过，生产构建通过。实际管理页两阵营57张图片解码成功、18项下载与原文件SHA256相同；关联卡片100个内部链接逐个点击成功（含三视图、平面图、地形、概念图、摆放JSON、Blender下载）。审计 .audit/adhoc_agents/2026-10-24/base-links/。上次116文件HTTP200不能证明Markdown链接可点击，本次补齐该缺口；不泛称全站/外部网站都已验证。


## 299 — 2026-10-24 — 地图分区与多机位资产

- 原管理站新增「地图资产」：8个大区、16个区域、64个机位；新增采用51张，复用13张远景。区域→bg主体→建筑/商人引用→机位层级保留既有编号与物理目录；新增bg40、bg41。
- 两方泉水区各3座固定建筑（含泉水）、8商人站位、5出生点；多余商店与出生圈经定点修正。全部86处基地实例通过编号引用原版布局唯一源，不另维护坐标副本。
- 主体/角度/数量代理初审绑定当前SHA；独立审稿未审。生成图为电影候选，分区边界、米制尺度与部分侧前机位属推定，不能当原版精确几何。
- 浏览器实际切换并解码64张、逐张点击下载64次且SHA一致；标记地图与两方坐标图下载一致。217个资料链接HTTP/内容检查通过；新增泉水卡图片点击7次通过；移动端无横向溢出、无JS错误。
- 前端相关9测试、导航20测试、生产构建通过。该剧无episodes，未改任何已用镜头的引用，shot_pack同步无适用目标。
- 审计：`.audit/adhoc_agents/2026-10-24/dota-map-regions/`；请求仍在剧background/request_log.md，未绕过审计入口。

- 2026-10-24 follow-up 300：地图页顶部加入完整原版地图红线分区与原图对照、代号图例、放大/下载；保留8大区16拍摄区层级。

- 2026-10-24 follow-up 301：泉水区生成俯视/原版截图以相同bg编号并排标注；展示当前布局差异，支持放大和资产卡跳转。

- 2026-10-24 follow-up 302：泉水俯视补齐7人形NPC＋1光团，生成6候选选择2张；32对象标注、原版坐标重绘与目标叠加已验。精确布局仍未通过，其他旧机位待布局更新。


## 2026-10-24 · follow-up 303 · 泉水通道与机位连续性

- 共生成14张版本候选，采用8张接入原management站点：两方俯视v1、远景v1、正面v2；近卫侧面选v1侧前方（5圈正确），天灾侧面v3标布局待核准（6圈，应5）。新图不覆盖历史文件。
- 两张俯视主代理检查：每方3建筑、7人形商人＋1光团、5圈，S1东/东北通路和D1西南大道贯通；高台/外围景观加强。所有派生视角的第一参考是各自新俯视，实际路径/SHA入清单。
- **未完成项**：天灾侧面出生圈多1个；近卫侧前方转角较浅；天灾正面远天光略暖。三轮侧面修订后按codex-imagegen规定停止，不把候选写成通过；独立审稿未审，未声称三维投影精确一致。
- UI保留原图并排与分类标注，32个新图标点重新定位；记录机位参考母图并显示过期提示。原版坐标图保留研究用途，当前美术图未作透视配准。
- 验证：12项相关前端测试、生产构建通过；实际浏览器两方8张机位解码/下载SHA一致、6个参考母图下载SHA一致，32对象分类与2组原图对照解码通过；手机无横向溢出，无JS错误。构建只有既有大chunk提醒。
- 本剧无episodes（已检查），shot_pack无适用同步目标。请求经审计入口，14个输出均在background/request_log.md中可追溯。本轮没有修改共用工作流/skill源，无目录同步目标。


## 2026-10-24 · follow-up 304 · 泉水直通大本营

已按完整原版地图、全基地脚本坐标及地形高程重做：S1泉水向东北直接连接世界之树内庭，D1泉水向西南直接连接冰封王座广场。两张俯视母图同时呈现泉水角落、整段连接和古迹；六张其他机位都记录并使用相应母图作为第一参考。共生成14个版本候选，选用8张，旧山崖/长桥版本留档并标为历史。

原management站增加泉水→大本营说明、可展开的全基地坐标图、S2/D2邻区导航；保留原版截图并排，重新定位32个对象标注。S2/D2早期全景未重生成，标为旧布局待更新，避免冒充本轮对齐结果。

已核验：15项相关前端测试与生产构建通过；实际Chrome打开两方8张机位、逐张下载SHA一致，6个母图引用下载SHA一致；2张全基地坐标图解码及邻区导航成功；32对象筛选、原图对照、移动端无横向溢出，无JS错误。逐图主代理检查，所有选用图的出生圈为5个；天灾远景末圈间距偏宽，前/侧机位仍属斜俯，局部距离与附属装饰未达严格三维配准。独立审稿未审。

14个生成输出均通过审计入口写入background/request_log.md。本剧无episodes，shot_pack无适用同步目标；未改共用工作流或skill，无目录/入口同步目标。审计：`.audit/adhoc_agents/2026-10-24/dota-fountain-base-connection/`。

最终复核更正：D1俯视v2实际4圈，早先计数错误；最终采用v3补齐5圈。天灾三个派生机位实际参考仍是v2，保留真实路径/SHA；已逐图对照v3复核连接关系，复核记录同时绑定当前母图与机位SHA，任一更新即失效。近卫三个派生机位仍直接参考当前v1。出生圈标签边距及天灾北排商人标签已调整。最终截图、下载与机位复核显示均再次通过。


## 2026-10-24 · follow-up 305 · 泉水五英雄活动空间

已扩大S1/D1泉水本地前庭，商人站位外移、中心留空、商店与泉水前沿留出通行空间；保持建筑/商人顺序和阵营内方位，出口仍直通世界之树/冰封王座。11张版本候选中采用8张：S1俯视/远景/侧前v1、正面v2；D1俯视v2、远景/正面v1、侧前v2。六个派生机位均以本轮最终俯视为第一参考，路径和SHA可追溯。

原management页面加入“五英雄活动空间”开关，H1–H5占位与选定连续净空叠加于当前俯视，原图对照保留；标注绑定当前母图SHA，换图后旧标注隐藏。32对象重新标点。五个活动占位均在空地内，互不重叠，并留有通过余量。30×24m前庭、18×14m净空、8m出口为提示词中的设计目标，未当作实测尺寸。

验收：逐图查看8张当前图，5出生圈、7人形商人＋光团和3建筑均保留；近卫正面商人误位已修正，天灾侧前图额外远城已去除。17项相关前端测试、生产构建通过；Chrome实际8张切换/解码/下载SHA核对，6母图引用、2组五英雄叠加/关闭、32对象筛选、全基地图与邻区导航、移动端无横向溢出均通过，无JS错误。构建仍有既有大chunk提醒。

限制：几何为电影化概念；正面/侧面仍有明显俯角，侧前转角较浅，未做精确3D碰撞或动态行走模拟，独立审稿未审。S2/D2旧全基地机位继续标为旧布局待更新。本剧无episodes，shot_pack无适用同步目标；未改共用工作流或skill源。11个生成输出全部通过审计入口，审计`.audit/adhoc_agents/2026-10-24/dota-fountain-capacity/`。


## Follow-up 306 — 2026-10-24 — 天灾NPC多轮冷看

Source: user_input/follow_ups/202610.md section 306

天灾D1四图更新为NPC动线v2：7人形商人＋1光团沿西北边缘，中央五英雄前庭和西南王座通路开放。共8张候选，选4张；三个派生角度真实引用最终俯视母图。三名独立审查者分别检查站姿、连续性与通行，发现并修复多出生圈、多光团、侧面楼梯朝向；主代理另修外围悬崖/海洋/桥。两组最终复审均无blocker，结论绑定四图SHA。保留正面第五圈间距偏大、局部箱桶差异、固定商店站姿和入口未细化等限制。

原management站Chrome核验通过：两区域8张图片切换/解码/下载SHA、6个真实母图引用、32对象分类、原图并排、两组五英雄叠加、全基地图及邻区跳转；移动端无横向溢出，无JS错误。已实际查看D1对照及五英雄叠加截图。S1及其余15区manifest内容保持不变；本轮未改UI代码。8张生成均在background/request_log.md可追溯。本剧无episodes，shot_pack无适用目标；未改共用工作流/skill。

Auto-updated: D1区域manifest、8商人标点、母图容量指纹、四机位卡与父卡、planning/npc_flow_review.json、本剧README。既有spec/validation中的地图分区功能无冲突，未触发完整阶段重跑。审计：`.audit/adhoc_agents/2026-10-24/dota-scourge-npc-review/`。


## Follow-up 307 — 2026-10-24 — 默认俯视与全区原图

已将区域默认机位与区域切换重置为俯视；大区标题可直达首个区域。全部16区新增原图tab，远景/俯视/正面/侧面默认并排显示本区原图，支持关闭并排、单看原图、来源与下载、完整6.83d地图定位。9区用游戏截图（7张独立来源；M1/M2/R2共用中路坡道参考），7区用2009年6.60之后旧版地貌局部；旧版、非同机位、一塔全景未覆盖等限制均显式标明，不能冒充16区6.83d高清实机齐全。原版源全部本地保存，来源与SHA记在map_regions/original_references.json。

Auto-updated: MapRegionsPage、RegionOriginalPanel、mapRegions解析、页面CSS和测试；map_regions.json及来源清单；README、项目spec/验收。独立interview/findings无本次冲突，未重跑完整阶段。验证详情见 `.audit/adhoc_agents/2026-10-24/dota-region-originals/verification.json`。


验证：19项相关前端测试、TypeScript与生产构建通过（仅既有大chunk提醒）；Chrome逐区验证16区默认俯视、64机位解码、16原图链接及SHA、来源文档、原图tab、并排切换、完整地图定位、浏览器后退与大区标题选择；无JS错误，390px移动端无横向溢出。实际查看上路/中路对照与移动端截图。现有生成图、标注与五英雄空间数据未变。本剧无episodes，shot_pack无适用目标；未改共用工作流/skill。


## 2026-10-25 · follow-up 308 · 原版通行研究

完成6.83d静态地图研究、16区左右标注/约束与现有站点导航检查；24项测试、构建和16区浏览器验证通过。20张地形出图均未获路线母图批准，返工对照可看，电影配准/实机碰撞仍未完成。见本条follow-up及navigation/research.md。


## 2026-10-25 · follow-up 309 · 最新布局直接参考修订

按当前项目最新6.83d静态导航研究，生成16区自绘布局参考，直接输入S1/D1/T1/R2重出v3四张（审计入口留痕）。四张及其四份参考均已独立冷看并绑定SHA；累计24张导航候选审查，路线母图批准仍为0。S1宽坡道仍被桥式通道及树台挤占；D1把南端bg30埋骨地画成王座式建筑；两基地7人形NPC＋1精灵均未验明；T1/R2仅可供有限美术参考。五出生圈各可数到5个，但五英雄净空未验证。

原management站已展示v3候选、原版标注对照、实际输入布局图和独立拒绝原因；新增“蓝色仅为低地，不等于水域”说明。其他12区候选、地图几何与64个正式角度没有被替换；其余12区布局图已准备，尚未直接参考重出。现有多角度图未按新布局完成空间配准。

本轮实际prompt错误（低层误等同水、D1裁切外Ancient未清楚限定）已在research.md如实记录，不事后改写已提交prompt。关键四区累计三轮仍不合格，按codex-imagegen skill停止同类重抽；遵用户不提问授权，自主保留待返工状态，后续应优先统一地形、建筑和NPC的三维坐标再出机位。没有将审查失败的图晋升正式路线母图。

验证：24项相关前端测试、TypeScript和生产构建通过（仅既有bundle尺寸提醒）。浏览器实际核验结果见本次audit/browser_verification.json。本剧无episodes，shot_pack无适用目标；未改共用工作流/skills，无对应目录同步。审计目录：.audit/adhoc_agents/2026-10-25/dota-latest-layout-revision/。整体状态为已复审、未全部修妥，水位/实机碰撞与镜头配准仍未完成。

补充显示修复：实际截图发现候选图超出左右对照列，已限制图片列宽，手机端保持完整缩放；重新构建并用图片/figure实际边界验证，见本次audit/visual_bounds_verification.json。

## Follow-up 310 — 2026-10-26 12:23:21
Source: user_input/follow_ups/202610.md - section 310
Summary: 新增只读的流程与自检：仓库级页 /workflow/qc（工作流 › 1.0.4）与剧级页 /qc?drama=…（剧页按钮进入）；管理＝复制指令给代理执行。

Auto-updated:
- libs/infrastructure/{errors,daos,readers}/process_qc__*.py、libs/common/process_qc.py — 只读读取器（路径守卫、拒软链、限读 8 MB、剧根经 drama_ref 校验）与逃逸四分法
- libs/application/{dtos,queries}/process_qc__*.py、apps/api/routes/process_qc__route.py — GET /api/process-qc 与 /api/process-qc/drama；容器、路由汇总、错误处理接线
- apps/ui/src/{components/ProcessQcPage.tsx,ProcessQcParts.tsx,ProcessQcPage.css,lib/processQc.ts,api.ts} — 仓库级页 /workflow/qc 与剧级页 /qc；两层分色；复制指令按层级分开
- apps/ui/src/{App.tsx,lib/workflowData.ts,components/DramaPage.tsx} — 路由、工作流 › 1.0.4 导航、剧页「🔍 流程与自检」按钮
- tests/test_process_qc.py、apps/ui/test/process-qc.test.tsx、test/workflow-map.test.tsx — 新增与更新测试
- README.md — 功能说明与接口表

验证: 后端 pytest 448 passed / 1 skipped（含新增 3 条）；前端 vitest 24 文件 140 条全过（一次全量运行出现过 jsdom 未初始化的 59 条失败，三次重跑均全过，判为环境偶发）；tsc 与 vite build 通过；临时实例 8779 实测两页并截图核对（真实数据：仓库级 4 条、dota 剧级 12 条、逃逸 10 条），验后已停

No conflicts found in: 未改用户在 8766 运行的实例；既有工作流页只读约定保持不变（本功能无写接口）


## Follow-up 311 — 2026-10-27 19:15:33
Source: user_input/follow_ups/202610.md - section 311
Summary: 共享资产预览按实际panels显示方位，支持南北东顺序及西侧视，不改变图片。

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/SharedAssetPreview.tsx
- projects/ai_video_management/README.md
- specs/development/ai_video_management/final_specs/spec.md

验证: npm test -- test/shared-assets.test.tsx：5项通过；真实仙侠LAND014/YPL001面板元数据由独立空间审稿人复核，前者保留几何缺陷，后者限粗布局通过。
费用: 无外部服务调用；沿用现有图片。

No conflicts found in: 局部读取已有views.panels，不改变媒体文件、接口或其他会话的改动。


## Follow-up 312 — 2026-11-01 11:43:06
Source: user_input/follow_ups/202611.md - section 312
Summary: 管理 UI 新增英雄预览页 /hero-preview?path=<英雄目录>：一页汇总人物立绘、亮相视频、三视图，四个技能的最新出片、峰值图、开场图与历史出片，以及 demo 成片；以后交片只给这一个链接。

Auto-updated:
- apps/ui/src/lib/heroPreview.ts（新）— 英雄目录整理成人物 / 技能（最新出片＋历史）/ demo；跳过 ref、source、icon、资料包、_ 与 . 开头目录
- apps/ui/src/components/HeroPreviewPage.tsx、HeroPreviewPage.css（新）— /hero-preview?path=<英雄目录> 页面，文件变动自动刷新
- apps/ui/src/App.tsx — 注册路由
- apps/ui/test/hero-preview.test.tsx（新）
- ai_videos/dota_yingxiong/README.md — 剧级约定：交片只给英雄预览页链接

验证: tsc -b 无错；vitest 全部 25 文件 142 项通过；浏览器打开沙王 c75 预览页，人物、四技能（最新出片、审稿记录、峰值图、开场图、历史出片）与 Demo 均正常显示
费用: 0

No conflicts found in: 共用 skills 与 CONVENTIONS 未改；约定只放剧级


## Follow-up 313 — 2026-11-01 11:54:53
Source: user_input/follow_ups/202611.md - section 313
Summary: 英雄预览页改版：Demo、人物亮相、四技能最新视频大图在前（技能两列 16:9），立绘、三视图、声样、拼图、峰值图、开场图、历史出片全部默认收起。

Auto-updated:
- apps/ui/src/components/HeroPreviewPage.tsx、HeroPreviewPage.css — 顺序 Demo → 人物亮相 → 技能；只有视频展开，图片与辅助资料全部收进折叠区
- apps/ui/test/hero-preview.test.tsx — 断言主视频 3 条在折叠区外、所有图片在折叠区内

验证: tsc -b 无错；hero-preview 测试 2 项通过；浏览器看沙王页：Demo 与亮相宽幅、四技能两列 16:9、辅助资料均折叠
费用: 0

No conflicts found in: 只改本页面


## Follow-up 314 — 2026-11-01 13:43:43
Source: user_input/follow_ups/202611.md - section 314
Summary: 英雄预览页 Demo 节的第一个视频必须是最新成片：按 edit/final → edit/draft → 其他排序，同目录内按版本号 vN 从大到小；修掉按路径倒序时 demo/review_* 审阅包视频排在 edit/final 成片前的问题（Tiny 目录复现）。

Auto-updated:
- apps/ui/src/lib/heroPreview.ts — 新增 demoCuts：Demo 按 edit/final → edit/draft → 其他排序、同目录 _vN 从大到小
- apps/ui/test/hero-preview.test.tsx — 新测试：review 包与 draft 不会排到最新 final 成片前

验证: vitest 全量 25 文件 143 条通过；tsc --noEmit 无报错；页面 Demo 节本就在最前，修正后第一条为 Tiny ep01_final_v4.mp4

No conflicts found in: 只改排序，预览页版式与其他会话改动（follow-up 312）不动


## Follow-up 315 — 2026-11-01 15:48:51
Source: user_input/follow_ups/202611.md - section 315
Summary: 新增 GET /api/demo-status，并在侧栏、角色画廊、资产总览、英雄预览、人物卡剪辑拼接处给 demo 已定版的英雄打「Demo 定版」标记，发布文案过期/缺失同时提示

Auto-updated:
- apps/api/routes/demo_status__route.py, libs/{application,infrastructure}/…/demo_status__*.py, container.py, routes/__init__.py, apps/ui/src/lib/demoStatus.ts, components/DemoFinalBadge.tsx, Sidebar/CharacterGrid/AssetOverviewPage/HeroPreviewPage/CharacterReelPanel, styles.css, README.md, tests/test_demo_status.py, test/hero-preview.test.tsx

验证: pytest tests/test_demo_status.py + boot_smoke + asset_overview 20 passed；vitest 25 files / 144 tests passed；tsc -b 无报错；实机 5174 看到资产总览定版过滤（7 位）、侧栏 c60/c65 定版标记、斧王英雄预览标题与 Demo 区标记

No conflicts found in: （未单独核查）


## Follow-up 319 — 2026-11-03 23:23:23
Source: user_input/follow_ups/202611.md - section 319
Summary: 管理 UI 新增排行榜单集预览页 /rank-preview，供 review 一条链接看完整集

Auto-updated:
- （无代码改动）— 与 follow-up 317（会话 ce8ad49c，已写 apps/ui/src/lib/rankPreview.ts）、318（会话 3e5f21b8）同一路由 /rank-preview 撞车，本条并入 317 不另实现，避免三方覆盖 rankPreview.ts / RankPreviewPage.tsx / App.tsx。ep05 额外需求留给 317 实现方核对：data.json insights 按 after_rank 插洞察卡、倒数顺序（#N→#1）、qc.md 摘要（ep05 暂无 qc.md）、assets/music 音频、折叠 render/preview 截图、多版本成片按 Last-Modified 新的在前（tree 无 mtime；/api/media 带 Range GET 返回 last-modified，HEAD 404）、剧导航入口

验证: 未实现故无测试；核对了 _inbox 317/318/319 与 git status（rankPreview.ts 未跟踪、RankPreviewPage.tsx 尚不存在）、ep05 目录结构与 /api/tree/subtree、/api/file、/api/media 响应

No conflicts found in: （未单独核查）


## Follow-up 318 — 2026-11-03 23:23:07
Source: user_input/follow_ups/202611.md - section 318
Summary: 新增排行榜单期预览页 /rank-preview（API + UI + 测试 + README）

Auto-updated:
- 无产物改动 — 与 Follow-up 317 重复，/rank-preview 页面由 317 交付

验证: 未改代码：开工时发现 317（会话 ce8ad49c）已在写 RankPreviewPage.tsx / rankPreview.ts / App.tsx 路由，为不覆盖其改动按协调者决定关闭本条。ep03 特有的 logo / 创始人头像 / image_alt / 洞察卡 / 候选图若 317 未覆盖，之后另开 follow-up 增补。

No conflicts found in: 与 317 重复，本条无代码改动


## Follow-up 320 — 2026-11-03 23:32:22
Source: user_input/follow_ups/202611.md - section 320
Summary: 排行榜预览页补系列总览与只读 API /api/rank-preview（推荐审看 tab、审片结论、卡片明细表、洞察/发布稿/交接）

Auto-updated:
- projects/ai_video_management/libs/infrastructure/readers/rank_preview__reader.py — 新增：读 paihangbang 系列/期（data/assets/render manifest/mp4 moov 时长/qc 最新结论/publish/_build/handoff），推荐审看排序，路径只收系列根或 episodes/<期>
- projects/ai_video_management/libs/application/{dtos/rank_preview__dto.py,queries/rank_preview__query.py}、apps/api/routes/rank_preview__route.py — 新增 GET /api/rank-preview
- projects/ai_video_management/apps/api/container.py、apps/api/routes/__init__.py — 增量注册 provider 与 router（各 +2/3 行）
- projects/ai_video_management/apps/ui/src/lib/rankReview.ts、components/RankReviewSections.{tsx,css} — 新增：系列总览、成片 tab（推荐审看）、概况、审片结论、交接、卡片明细表、洞察、发布稿
- projects/ai_video_management/apps/ui/src/components/RankPreviewPage.tsx — 在 follow-up 317 页面上增量：导出包装组件按 path 分系列/单期；成片区换成 tab；插入概况/交接/审片结论/明细表/洞察/发布稿；data.json 缺失时仍显示审片区；_build/handoff.md 变化也刷新
- projects/ai_video_management/tests/test_rank_preview.py、apps/ui/test/rank-review.test.tsx — 新增测试
- projects/ai_video_management/README.md、ai_videos/paihangbang/README.md — 入口说明 / 末尾新增「审片链接」节

验证: pytest test_rank_preview（14）+ boot_smoke/origin_guard/shop_items/demo_status/spa_deeplink/sandbox 共 93 passed；vitest rank-review/rank-preview/hero-preview 11 passed；tsc --noEmit 无错；curl /api/media Range→206 video/mp4；headless Chromium 打开系列页（16 张卡）与 ep02（推荐审看=风险图版·配乐，视频 play 到 2.7s/372s 无错误，明细表 50 行无坏图）。作者自查，未做独立审稿

No conflicts found in: 与 317（同页前端）共用 RankPreviewPage.tsx，只做增量编辑未回滚其内容


## Follow-up 321 — 2026-11-04 00:49:31
Source: user_input/follow_ups/202611.md - section 321
Summary: 排行榜预览页补列表期模式与 ep03 明细字段（logo / 创始人 / 图片风险 / 备注）

Auto-updated:
- projects/ai_video_management/libs/application/dtos/rank_preview__dto.py — RankItemQdto 加 corner/logo/logo_bg/person/image_alt_credit/secondary_display/notes，新增 RankPersonQdto；卡片概况加 mode/first/last/list_order
- projects/ai_video_management/libs/infrastructure/readers/rank_preview__reader.py — 读 mode=list：champion 置空、给首个/末个，corner 全为 EST. YYYY 时 list_order=成立年份；logo/person 头像走同一账本与期目录路径校验，logo_bg 只收 hex
- projects/ai_video_management/apps/ui/src/lib/rankReview.ts、components/RankReviewSections.{tsx,css} — 列表期概况/系列卡改「列表期 · 不排名」，明细表名次列改「序」；按字段出角标、Logo（底色）、创始人头像+姓名身份（头像风险红圈）、主图 image_risk 原文（news-agency 红底）、image_alt_credit（AI 黄）、secondary_display、可展开 notes；洞察写「序 N 之后」
- projects/ai_video_management/tests/test_rank_preview.py、apps/ui/test/rank-review.test.tsx — 新增 list 期 / rank 期用例
- projects/ai_video_management/README.md — 排行榜预览段补一句

验证: pytest test_rank_preview 18 passed（含 tmp 最小 list 期与 rank 期）；pytest test_rank_preview+boot_smoke+origin_guard+spa_deeplink 27 passed；vitest rank-review/rank-preview/hero-preview 13 passed；tsc --noEmit 无错；curl 5174 /api/rank-preview ep03 → mode=list、champion 空、30 条、logo 29 / person 30；/api/media logo 与头像 200；headless Chrome 截图明细表 logo/头像/风险/AI 标正常。作者自查，未做独立审稿

No conflicts found in: 未改 follow-up 317 的 RankPreviewPage.tsx / rankPreview.ts；README 与 320 同段增量追加


## Follow-up 317 — 2026-11-03 23:22:49
Source: user_input/follow_ups/202611.md - section 317
Summary: 管理应用新增排行榜预览页 /rank-preview：一页看成片、配乐、每张卡的主图与许可、审片记录

Auto-updated:
- apps/ui/src/lib/rankPreview.ts（新）; components/RankPreviewPage.tsx/.css; App.tsx 路由; test/rank-preview.test.ts

验证: vitest rank-preview 3 passed，tsc 无错；浏览器打开 /rank-preview?path=…ep02…：50 卡 50 图、许可筛选（可商用 21 / CC 需署名 2 / 待签字 24 / AI 3）、三段配乐截取点、成片 tab 均正常，无报错

No conflicts found in: RankReviewSections（follow-up 320，另一会话）共用，只引用未改


## Follow-up 322 — 2026-11-05 22:50:32
Source: user_input/follow_ups/202611.md - section 322
Summary: 删除《时空旅行》系列 shikong_lvxing（sk1–sk3）全部文件与生成物、_deleted 备份、specs/ai_video/{shikong_lvxing,sk1,sk2,sk3}、.audit 下的子代理记录；shengji_zhilu 对 sk2 的路径引用标为已删除，并删除 sk2_reuse.md；工具示例与测试夹具去掉该系列路径，image_fetch --drama 改为必填

Auto-updated:
- 删除 ai_videos/shikong_lvxing、ai_videos/_deleted/shikong_lvxing、specs/ai_video/{shikong_lvxing,sk1,sk2,sk3}、ai_videos/shengji_zhilu/0_research/sk2_reuse.md
- ai_videos/shengji_zhilu 下 22 个文件的 sk2 路径引用改为已删除标记；dossier.md 加 sk2 出处作废说明
- tools/{image_fetch,char_assets,gen_turntable_videos,build_scene,fetch_wow_maps,gen_props_szzl,whitemodel_normalize}.py、tools/previz/curves.py
- projects/ai_video_management/tests/test_series_shared_asset_import.py、apps/ui/test/siblingModels.test.ts

验证: 仓库内已无 shikong_lvxing / 时空旅行 残留（specs 的 follow-up/changelog 历史记录除外）；pytest test_series_shared_asset_import 11 passed；vitest siblingModels 5 passed；image_fetch --help 正常

No conflicts found in: （未单独核查）


## Follow-up 323 — 2026-11-06 21:00:34
Source: user_input/follow_ups/202611.md - section 323
Summary: 新增 youtube-channel skill 与 tools/youtube_analytics.py，授权加 Analytics 只读权限

Auto-updated:
- tools/youtube_analytics.py — 新增：report（本期对上期、热门视频+留存、内容类型、流量来源、地区、设备、订阅与否、YPP 近似进度、按天）与 retention <video_id>；输出 ai_videos/_research/youtube_channel/<频道id>/<结束日>_<天数>d/report.{md,json}
- tools/youtube_upload.py — SCOPES 加 yt-analytics.readonly；旧 token 缺权限时报错要求重新 auth
- .agents/skills/youtube-channel/SKILL.md — 新增共用 skill：授权、上传（私享、公开人点）、增长分析解读、同类对比、边界
- .agents/skill-aliases.json、.claude/skills/youtube-channel|youtube_channel — 新增别名并由 sync_agent_skills.py 生成入口
- .agents/references/project/workflow_catalog.json — 登记 skill（1.6.2）与两个工具（2.3.117/118）
- ai_videos/_research/youtube_channel/UC3lEo1-XAaBQbX7oNeh_VoQ/2026-11-03_28d/ — 首份真实报告

验证: 用户重新授权（E - World，含 analytics 权限）后真实跑 report 28 天与 retention：所有查询无错误、24 条视频取到；据实测修正 creatorContentType 为小写（shorts）与 SUBSCRIBER/RELATED_VIDEO 中文名；ruff F/E9、py_compile 通过；sync_agent_skills --check、workflow_catalog --check 通过；test_global_workflow 1 项失败为他会话既有的未登记引用（local_3d/scene_board/motion_check/xianxia deep_review），与本次无关

No conflicts found in: （未单独核查）


## Follow-up 324 — 2026-11-06 23:20:55
Source: user_input/follow_ups/202611.md - section 324
Summary: 官方 2.5 指南示例一律镜头起句、方向全用画面/镜头参照；Seedance 1.0 报告给出机理（decoder-only 编码器、caption 从观众视角写）；扫描 102 镜走位约 10 镜只有东南西北、1 镜与俯视图矛盾。方向规则进分镜规范，镜头在前写入 Seedance 写法页；编译器改序待 A/B。

Auto-updated:
- .agents/skills/ai-videos-pipeline/modules/{prompts-seedance,prompts,filming}.md；.audit/adhoc_agents/2026-11-06/seedance-prompt-order/

验证: 火山方舟 Seedance 2.5 提示词指南原文核对（示例镜头起句、方向全为画面参照）；Seedance 1.0 报告 §2.2/§3.2；dir_scan.py 扫 102 镜走位并人工核对举例；workflow_catalog --check、sync_agent_skills --check 通过。未做付费 A/B，编译器未改。

No conflicts found in: （未单独核查）


## Follow-up 325 — 2026-11-07 00:03:51
Source: user_input/follow_ups/202611.md - section 325
Summary: chuanyue_yiri EP1 s1 st3 跟拍做 2×2×2 共 8 条 480p 草稿（768 积分），盲审＋作者核对：镜头在前无增益、编译器不改；方向以镜头为参照弱支持（左侧放对 4/4 对 2/4），分镜规则保留。

Auto-updated:
- ai_videos/_research/service_tests/seedance_order_ab_20261106/；.agents/skills/ai-videos-pipeline/modules/prompts-seedance.md；.audit/adhoc_agents/2026-11-06/seedance-prompt-order/README.md

验证: 8 条全部下载；两位独立盲审（Opus、Sonnet）＋作者逐条核对 1.0/3.5/6.0 秒原图与拼图；faster-whisper 台词 8/8 正确
费用: Dreamina 8×96=768 积分（回执 credit_count）；1 次上传超时未提交不扣费

No conflicts found in: （未单独核查）


## Follow-up 326 — 2026-11-07 09:02:08
Source: user_input/follow_ups/202611.md - section 326
Summary: 新增只读单集预览页 /episode-preview，剧页可直达

Auto-updated:
- 新增 apps/ui/src/lib/episodePreview.ts、components/EpisodePreviewPage.tsx/.css、test/episode-preview.test.tsx；App.tsx 注册 /episode-preview；EpisodeWorkflowPage 抬头加「单集预览」；README 记页面与 preview.json 格式。顺带修 tools/episode_cut.py join：切（concat）与叠化（xfade）混用时时间基不一致（fps 后再 settb=AVTB，concat 后 settb），加回归测试 tools/tests/test_episode_cut.py::test_assemble_mixes_cut_and_dissolve

验证: tsc 通过；vitest episode-preview 5/5，全量 169/170（唯一失败 map-regions 属其他会话未跟踪的进行中文件，与本改动无关）；test_episode_cut 5/5（修复前新测试失败）；运行中实例 headless Chrome 实测：整集播放、时间线跳转、当前镜台词与拉丁语释义、逐镜连播、懒加载（首屏 1 条视频）、390px 无横向滚动

No conflicts found in: 只读新页面与独立路由；episode_cut 只改滤镜时间基，不改决定格式


## Follow-up 327 — 2026-11-07 11:36:30
Source: user_input/follow_ups/202611.md - section 327
Summary: scene_cut 支持镜组事件与场尾停留提示；场故事板单镜用首帧图；scene_blocking 空镜不崩；单集预览页按镜组条与偏移播放

Auto-updated:
- tools/scene_cut.py：事件可写 group（条在 groups/gN/，同一条可按镜头拆成几个事件）、镜组条也标注；场尾停留提示（<1.5 秒，只提示）；无对白段响度只压不提；静音上幻听出的词（时长 0 或 >2 秒）不算对白；tools/scene_board.py：单镜用 planning/stN_first_frame.png 当一格；tools/scene_blocking.py：空镜（无人物）算上机位，不再 min() 空序列崩溃；单集预览页 episodePreview.ts / EpisodePreviewPage.tsx 支持镜组条与偏移；README、edit.md、prompts-generate.md 同步；新增 tools/tests/test_scene_cut_groups.py 与 test_scene_board.py 单镜首帧用例、episode-preview 镜组偏移用例

验证: tools/tests 221 passed；UI tsc 通过、vitest 31 文件 171 passed；chuanyue_yiri EP01 v2 八场全部用镜组条剪辑、渲染回读时长与帧数对；无头 Chrome 打开单集预览：6:37 整集、8 场、42 镜全部找到条、无报错；s7 st5 幻听词不再触发响度提升与场尾提示

No conflicts found in: 只扩展：不写 group 的旧决定照旧；场尾停留只提示不拦渲染


## Follow-up 328 — 2026-11-07 20:37:59
Source: user_input/follow_ups/202611.md - section 328
Summary: 单集预览页增加成片模式（无 filming.json、preview.json 给成片与章节），支持 epNN_后缀目录

Auto-updated:
- apps/ui/src/lib/episodePreview.ts（集目录名可带后缀、episodeNumber、成片模式类型与 filmIndexAt）；apps/ui/src/components/EpisodeFilmPreview.tsx（新）；EpisodePreviewPage.tsx（无 filming.json 且 preview.json 有 video 时转成片模式）；EpisodePreviewPage.css；test/episode-preview.test.tsx；README.md；ai_videos/zhenshi_chidu/_tools/make_preview.py（新）与 ep01 preview.json

验证: vitest 全量 31 文件 172 测试通过；tsc --noEmit 通过；浏览器打开 /episode-preview?path=ai_videos/zhenshi_chidu/episodes/ep01_largest_land_animals：成片 248.2s 可播放与跳转，33 张段落卡、5 章、2 张封面候选、3 组说明加载正常（截图工具超时，以 DOM 检查代替）
费用: 无收费调用

No conflicts found in: spec 无单集预览页成片模式的既有约定；三模块剧行为不变（有 filming.json 时走原逻辑）


## Follow-up 329 — 2026-11-07 20:44:13
Source: user_input/follow_ups/202611.md - section 329
Summary: 新增 /character-review?path=<人物目录>：读人物目录 review.json，分区展示建立视频、三视图、表情等，每项带编号，便于用户按编号指认修复

Auto-updated:
- apps/ui/src/lib/characterReview.ts、components/CharacterReviewPage.tsx/.css、App.tsx 路由 /character-review、test/character-review.test.ts、README；tools/character_review.py 生成 review.json；前端已 build

验证: vitest character-review 3 passed；tsc -b 通过；npm run build 通过；8766 上 Edge 截图渲染 18 项、编号与媒体正常；API file/media 200
费用: 无外部服务

No conflicts found in: 新增路由与文件，不改既有页面；build 覆盖 apps/api/static


## Follow-up 330 — 2026-11-07 21:39:51
Source: user_input/follow_ups/202611.md - section 330
Summary: 管理站新增「1.0.4.1 审查机制（草案）」/workflow/qc/strategy：主流程、依赖、审稿人泳道、判定树、漏网案例五张交互 SVG 图，顶部实时显示试点剧闸门状态

Auto-updated:
- apps/ui/src/lib/reviewStrategy.ts（新）; apps/ui/src/components/ReviewStrategyPage.tsx/.css（新）; apps/ui/src/components/ReviewStrategyDiagrams.tsx（新）; App.tsx 路由; lib/workflowData.ts 导航 1.0.4.1; ProcessQcPage.tsx 两处入口链接; test/review-strategy.test.tsx（新 4 条）; test/workflow-map.test.tsx 导航期望; README

验证: tsc 通过；vitest 178/179（map-regions 一条在全量并发下超时，单独跑 17/17 通过，与本次无关）；在运行中的站点 http://127.0.0.1:5174/workflow/qc/strategy 实际查看五张图，修了漏网回路穿过方框、案例图标签重叠两处，顶部实时显示 chuanyue_yiri 闸门未启用、逃逸率 100%
费用: 0

No conflicts found in: 只新增页面与导航项；自检页只加链接，不改其数据与逻辑


## Follow-up 331 — 2026-11-07 22:50:29
Source: user_input/follow_ups/202611.md - section 331
Summary: 管理站新增 /review-run 审查单页（集下列表＋单张清单，进度、逐人勾、严重度、报告与任务书链接），单集工作流页头、单集预览、审查机制页加入口；导航 1.0.5 审查机制与审查单

Auto-updated:
- apps/ui/src/lib/reviewRun.ts、components/ReviewRunPage.tsx/.css（新）; App.tsx 路由; EpisodeWorkflowPage / EpisodePreviewPage / ReviewStrategyPage 入口; workflowData.ts 导航改 1.0.5; ProcessQcPage 链接文字; test/review-run.test.tsx（新 3 条）; workflow-map 测试期望; README

验证: tsc 通过；vitest 182/182；运行中站点实看 /review-run 单张（13/13 已完成、补登备注、严重度）与集列表页均正常
费用: 0

No conflicts found in: 只新增页面与入口链接


## Follow-up 332 — 2026-11-07 23:17:32
Source: user_input/follow_ups/202611.md - section 332
Summary: 审查单页支持剧级列表（按集→循环链分组）、第几轮与上下轮链接、改了什么、必查项 ✓/✗、待用户确认 / 已确认出片状态与结果链接；剧页加「☑ 审查单」按钮

Auto-updated:
- apps/ui/src/lib/reviewRun.ts、components/ReviewRunPage.tsx/.css; DramaPage.tsx「☑ 审查单」; test/review-run.test.tsx（4 条）; README

验证: tsc 通过；vitest 183/183；运行中站点实看剧级审查单列表与剧页按钮
费用: 0

No conflicts found in: 只改审查单页面与剧页按钮


## Follow-up 333 — 2026-11-08 09:20:53
Source: user_input/follow_ups/202611.md - section 333
Summary: 左侧导航加「审查单」一类（剧 → 集分组，列每轮审查单）；审查单页只留每个大类的一行摘要（审了没、问题数、哪些审稿人）；点进去是审稿人详情页（怎么审、流程、必查项、报告全文）

Auto-updated:
- apps/ui/src/components/ReviewNav.tsx, apps/ui/src/components/Sidebar.tsx, apps/ui/src/components/ReviewRunPage.tsx(.css), apps/ui/src/lib/reviewRun.ts, apps/ui/src/api.ts, apps/ui/src/App.tsx, apps/ui/src/styles.css, apps/ui/test/review-run.test.tsx, apps/api/routes/review_run__route.py, apps/api/routes/__init__.py, apps/api/container.py, libs/infrastructure/readers/review_run__reader.py, libs/infrastructure/daos/review_run__dao.py, libs/application/{queries,dtos}/review_run__*.py, tests/test_review_run_api.py, README.md

验证: tsc ok; vitest 186/186; pytest test_review_run_api + boot_smoke 11 passed; 浏览器看了左侧导航「☑ 审查单 › chuanyue_yiri › ep01 › 第 1 轮」、审查单页（8 个大类一行一个）与 physics_A 详情页（必查项、流程、报告表格渲染）

No conflicts found in: （未单独核查）


## Follow-up 334 — 2026-11-08 09:32:04
Source: user_input/follow_ups/202611.md - section 334
Summary: 审查机制页法则表加「母语听感」（英语母语盲审、换模型），台词改名「台词（时长与逻辑）」；与名册 review_roster v3 一致

Auto-updated:
- apps/ui/src/lib/reviewStrategy.ts（LAWS 加 native_ear，dialogue 改名）；名册与 tools/review_run.py 见 chuanyue_yiri 036

验证: tsc --noEmit 通过；vitest review-strategy 4/4

No conflicts found in: （未单独核查）


## Follow-up 335 — 2026-11-08 10:32:18
Source: user_input/follow_ups/202611.md - section 335
Summary: 编译器加可选镜头字段 extras（路人数）：去掉「多出来的人」并写明路人数；不写时输出不变，不升编译器版本

Auto-updated:
- libs/domain/entities/episode_workflow__entity.py、libs/common/episode_workflow.py（EXTRAS_COUNT_RULE）、tests/test_episode_workflow.py、.agents/skills/ai-videos-pipeline/modules/prompts-rules.md

验证: pytest tests/test_episode_workflow.py 62 passed

No conflicts found in: （未单独核查）


## Follow-up 336 — 2026-11-08 12:05:46
Source: user_input/follow_ups/202611.md - section 336
Summary: 剧页故事板改为按场、按镜直接读每镜现行首帧图（planning/<st>_first_frame.png，按修改时间破缓存），缺图显示「首帧待出」，每场附出片前审查单状态；去掉剧页上读旧场故事板（镜组板切图）的入口

Auto-updated:
- 后端：新增 libs/infrastructure/readers/shot_first_frame__reader.py，/api/episode-workflow 增加 first_frames（每镜现行首帧路径、毫秒 mtime、首帧 prompt，只认 planning/<镜>_first_frame.png）；/api/review-runs 摘要增加 stage、scenes、max_loops。前端：新增 EpisodeStoryboard.tsx/.css 与 lib/episodeStoryboard.ts，剧页「影视改编」不选镜头时按场（filming.json 顺序）铺开每镜首帧卡（首帧待出占位、台词、行动摘要可展开、资料包/planning 链接、每场出片前审查状态签），抬头加「故事板」入口；撤下剧页里读旧 board/ 切图且不破缓存的 SceneBoardView，选中镜头页显示本镜首帧；SceneBoardView 以 scene_board.json 的 mtime 破缓存。README 补说明。已跑 python tools/scene_board.py ai_videos/chuanyue_yiri/episodes/ep01 --force，8 场全部从现行首帧重建（缺图格为占位）。

验证: npx tsc --noEmit 通过；vitest 35 文件 192 测试全过（新增 test/episode-storyboard.test.tsx 6 条：顺序、占位、不显示 _r*/_obsolete、台词拆分、审查签、展开）；pytest tests/test_episode_workflow.py tests/test_review_run_api.py 66 过，全量 490 过 1 失败（test_global_workflow 的共用文档引用闭包，与本改动无关，原有）；浏览器打开 ep01 影视改编：s1、s3 新首帧显示，缺图卡显示首帧待出，s1 签显示出片前审查 第 3/3 轮 · 进行中，图片 URL 不含 _obsolete/_r*/board；/scene-preview s1 显示新首帧。

No conflicts found in: （未单独核查）


## Follow-up 337 — 2026-11-08 12:36:11
Source: user_input/follow_ups/202611.md - section 337
Summary: 审查单页每位审稿人标签显示是哪个独立 agent（执行方式 · 模型，重派标第几次）；审稿人详情页顶部新增「审稿 agent」：每次派单的执行方式、模型、上下文、派单与打勾时间、用了哪些规则 / skill（可点）、发给它的完整指令原文与回复

Auto-updated:
- apps/ui/src/lib/reviewRun.ts（AgentDispatch 类型、agentKind/modelShort/agentShort、attemptsNewestFirst/tickedAttempt/shownAttempt、skillPart）；apps/ui/src/components/ReviewRunPage.tsx（审查单页 AgentChip：代号 + 执行方式·模型 + ↻ 第 N 次派单；详情页顶部「审稿 agent」AgentSection/AgentCard：执行方式、模型、独立性、派单与打勾时间、说明、规则/skill 链接、完整指令可折叠块、回复或「回复未存档」；控制字符换成可见符号）；ReviewRunPage.css；apps/ui/test/review-run.test.tsx；README.md。/api/review-runs 未改（导航只列到每轮，不需要 agent 字段）

验证: npx tsc --noEmit 通过；vitest 全量 35 文件 195 例通过（新增：agent 标签与重派标记、打勾的那次的判定、skill 路径拆链接、详情页两次派单新旧顺序/执行方式/模型/skills/指令原文/回复、控制字符、无派单记录兜底）；浏览器看了 chuanyue_yiri r3 审查单页、native_ear（两次派单）与 physics 详情页、full_r1 旧单（没有派单记录）。发现并修了一处：agents/*.md 指令原文里有响铃符（路径 \a 被转义），原样放进 <pre> 会让 Chrome 渲染进程卡死，现换成 ␇ 并提示；数据本身未改。后端未改，未跑 pytest

No conflicts found in: （未单独核查）


## Follow-up 338 — 2026-11-08 13:29:02
Source: user_input/follow_ups/202611.md - section 338
Summary: 审查单页点大类名进新的审查大类页：先讲这一类是什么、想解决什么问题（含真实例子）、几个小类（本轮各审稿人 ✓/✗ 矩阵）、检查流程、用了哪些 skill / 规则与实际跑的 agent，最后给本类结果与合并问题表

Auto-updated:
- 新增 apps/ui/src/lib/reviewLaw.ts、components/ReviewLawPage.tsx/.css、路由 /review-run/law；api.ts 加 fetchRepoSource（名册经 /api/global-workflow/source 读取）；ReviewRunPage 大类名链到大类页、详情页链回大类；README；测试 apps/ui/test/review-law.test.tsx

验证: npx tsc --noEmit 通过；vitest 全量 36 个文件 202 项通过（新增 7 项）；浏览器实看 chuanyue_yiri ep01 r3 physics / native_ear（两次派单、指定 codex 未用上标红）、r1 continuity（9 行与计数一致，道具状态表不计）、旧 full_r1 physics（4 位审稿人、无小类结果与派单记录，退回名册小类与打勾署名，46 行）

No conflicts found in: （未单独核查）


## Follow-up 339 — 2026-11-08 13:37:31
Source: user_input/follow_ups/202611.md - section 339
Summary: 单集预览页支持 edu_videos 知识点

Auto-updated:
- projects/ai_video_management/libs/common/exposed_roots.py — 新建：可访问顶层目录唯一定义（ai_videos、edu_videos）
- projects/ai_video_management/libs/common/{safe_resolve.py,exposed_tree.py} — 改读 EXPOSED_TOP_LEVEL
- projects/ai_video_management/apps/ui/src/lib/episodePreview.ts、components/{EpisodePreviewPage,EpisodeFilmPreview}.tsx — 解析 edu_videos/<系列>/tNN 知识点路径，页眉改为教学视频
- projects/ai_video_management/tests/test_sandbox_ai_videos_only.py、apps/ui/test/episode-preview.test.tsx — 新增 edu_videos 可读、仓库其他目录仍 404、路径解析用例
- projects/ai_video_management/README.md — 教学视频预览说明
- tools/edu_video.py — 新增 preview 命令生成 preview.json；edu_videos 两个知识点已生成
- .agents/references/project/workflow_catalog.json — 登记 edu_videos/README.md、两个系列 README、tools/edu_video.py、tools/edu_manim.py

验证: pytest：sandbox 3 passed、相关 27 passed；vitest episode-preview 7 passed；本机 5174 打开 /episode-preview?path=edu_videos/ai_terms/t01_overfitting 看图确认章节、成片、逐句缩略图正常，/api/media Range 206；test_global_workflow 仍有 5 条他会话改动引入的未登记引用（local_3d、scene_board、motion_check、review_run、xianxia deep_review），本次新增引用已全部登记

No conflicts found in: （未单独核查）


## Follow-up 340 — 2026-11-08 13:50:44
Source: user_input/follow_ups/202611.md - section 340
Summary: 出图默认引擎改为只用 Codex：image_engine.AUTO_ORDER=(codex,)，ElevenLabs 只在用户允许、显式 --engine elevenlabs 时用、不再作自动回退；CONVENTIONS、codex-imagegen、paid_services、assets.md 同步；引擎策略测试按新规则改写

Auto-updated:
- tools/image_engine.py、tools/tests/test_scene_image_policy.py、CONVENTIONS.md、.agents/skills/codex-imagegen/SKILL.md、.agents/references/project/paid_services.md、.agents/skills/ai-videos-pipeline/resources/assets.md

验证: python -m pytest tools/tests 247 passed；sync_agent_skills --check、workflow_catalog --check 通过

No conflicts found in: （未单独核查）


## Follow-up 341 — 2026-11-08 13:51:15
Source: user_input/follow_ups/202611.md - section 341
Summary: 出图一律 Codex，ElevenLabs 出图须用户允许

Auto-updated:
- CONVENTIONS.md §图片的生成服务、§AI video rules — 出图一律 Codex，ElevenLabs 出图须用户明确允许（credit 留给配音）
- .agents/references/project/paid_services.md — 三处出图规则改为 Codex 唯一默认，旧 ElevenLabs 优先规则标为仅用户允许时适用
- .agents/references/project/ai_video_workflow.md、.agents/skills/ai-videos-pipeline/modules/prompts-references.md — 引擎说明同步
- tools/gen_outfit_views.py、gen_equipment.py、gen_char_images.py、gen_bg_images.py、gen_bg_assets.py、image_engine.py — 帮助文字与注释同步（AUTO_ORDER=(CODEX,) 的代码改动由 chuanyue_yiri follow-up 036 先做）
- codex-imagegen SKILL.md、assets.md、CONVENTIONS 顶部提示由并行会话（chuanyue_yiri 036）写入，本条未重复改

验证: py_compile 通过；test_scene_image_policy + test_codex_image 31 passed；image_engine.order(auto)=['codex']；sync_agent_skills --check、workflow_catalog --check 通过；顺带查询 ElevenLabs 订阅：Pro 年付，600358/600358 已用完，2026-11-17 15:01 重置（日志 .audit/service_requests/elevenlabs_account/）

No conflicts found in: （未单独核查）


## Follow-up 342 — 2026-11-08 13:54:13
Source: user_input/follow_ups/202611.md - section 342
Summary: 编译器解析人物时声样改为可选：有就挂，没有不报错（不开口或只说一句的当地人不做声样）；已有声样的人物编译结果不变，不升版本；同时人物行补上「另有 N 个没有三视图的当地人」

Auto-updated:
- libs/infrastructure/readers/shot_materials__reader.py、libs/domain/entities/episode_workflow__entity.py、tests/test_episode_workflow.py

验证: tests/test_episode_workflow.py 64 passed

No conflicts found in: （未单独核查）


## Follow-up 343 — 2026-11-08 14:07:21
Source: user_input/follow_ups/202611.md - section 343
Summary: 管理站审查单页接 review_run.py v5：大类页「细分成几个小类」改成 rubric 评分表（每项 Claude a 分 / Codex b 分 / 最终，0–3 着色，悬停与展开看证据，标分歧、抽查与裁决），检查流程加 method、skill 节加 model_why 与两位审稿人和裁决人；审查单页每项显示两位审稿人的模型与打勾状态（含待裁决、代登记），有 issues.json 时顶部加问题清单摘要卡；新增问题清单页 /review-run/issues（级别 / 状态 / 类别 / 场筛选，严重在前，证据展开、方案、历史，循环位置「本轮 → 问题 → 方案 → 实施 → 下一轮复核」与挡着下一轮的严重 / 主要数）；审稿项详情页 v5 两位并排与对比 / 裁决节。v2 单照旧。

Auto-updated:
- apps/ui/src/lib/reviewV5.ts（新）、reviewRun.ts、reviewLaw.ts；components/ReviewV5.tsx、ReviewIssues.tsx、ReviewIssuesPage.tsx、ReviewText.tsx、ReviewV5.css（新）、ReviewRunPage.tsx、ReviewLawPage.tsx；App.tsx 路由 /review-run/issues；test/review-v5.test.tsx 与 test/fixtures/review-v5/（review_run.py 临时目录真跑出的完成单＋进行中单＋make_fixtures.py）；README

验证: npx tsc --noEmit 通过；全量 vitest 37 文件 214 测试通过（新增 review-v5 12 个，原 review-run / review-law 不改仍过）；浏览器看真实 v2 单 chuanyue_yiri ep01_20261108-131724_pregen_r1 的审查单页摘要卡（207 条、挡着下一轮 67）与问题清单页（筛选、证据展开、历史），修了表格宽度、按钮折行、摘要卡标题间距；用 fetch 拦截加载 v5 fixture 看了审查单页、大类评分表、审稿项双审卡与对比节，修了一致维度裁决前最终分显示「—」

No conflicts found in: （未单独核查）


## Follow-up 345 — 2026-11-08 14:57:34
Source: user_input/follow_ups/202611.md - section 345
Summary: SharedAssetPreview 由 dialog 改为主区域 article；打开时隐藏列表，面包屑带资产名；详情加显仙侠参照、details、采用层级与被引用。

Auto-updated:
- apps/ui/src/components/SharedAssetPreview.tsx、SharedAssetsPage.tsx、SharedAssetsPage.css — 详情由弹窗改为主页面内容，打开时隐藏列表，返回列表回到原筛选；详情加显仙侠参照、details、采用层级与被引用
- apps/ui/src/lib/sharedAssets.ts — SharedAsset 增加可选字段 name_en/xianxia/details/adoption/module/backlinks
- apps/ui/test/shared-assets.test.tsx — 改为断言 article、无 dialog、返回列表
- apps/api/static — npm run build 重新打包

验证: vitest 全量 37 文件 215 项通过（map-regions 一条在首次全量时超时、单独与复跑均通过）；tsc -b 通过；vite build 通过。未做浏览器实测：本机 5173 是另一应用，管理 UI 未运行，未擅自启动服务。
费用: 无收费调用

No conflicts found in: 仙侠与西幻两个公用资产库共用该组件，两边同时生效；后端 tree reader 与 test_series_shared_library 3 项通过


## Follow-up 346 — 2026-11-08 15:31:10
Source: user_input/follow_ups/202611.md - section 346
Summary: 审查单每轮收轮改为「已收轮」并记结论（可出片 / 不可出片＋理由），旧「待用户确认」migrate；用户确认只留在出片时（confirm / can-submit 查最新一张已收轮单）。新增 review_run.py corrections 与管理站修复页 /review-run/corrections：每个有方案的问题、首帧前后、分镜 diff、下一轮复核结果，与审查单、问题清单、左侧导航双向链接；new 存 materials/snapshot，fix 加 --file / --before --after / --by。

Auto-updated:
- tools/review_run.py（已收轮、verdict、migrate、snapshot、fix --file/--before/--after/--by、corrections、can-submit 查最新已收轮单）；tools/tests/test_review_run.py；管理站 ReviewCorrectionsPage.tsx/.css、lib/reviewCorrections.ts、ReviewRunPage.tsx/.css、ReviewIssuesPage.tsx、ReviewNav.tsx、ReviewLawPage.tsx、lib/reviewRun.ts、App.tsx、api.ts、review_run__reader.py；README；ai-videos-pipeline SKILL 与 prompts-generate.md；chuanyue_yiri 第 3 轮审查单迁移为已收轮，五张出片前单生成 corrections.json/md

验证: python -m pytest tools/tests（255 passed）；后端 tests/test_review_run_api.py + test_episode_workflow.py（67 passed）；vitest 全量 38 files / 220 tests passed；tsc --noEmit 通过；浏览器 127.0.0.1:5174 看了 131724_r1、102006_r1 修复页与 r3 审查单页
费用: 无收费服务调用

No conflicts found in: （未单独核查）


## Follow-up 344 — 2026-11-08 14:14:44
Source: user_input/follow_ups/202611.md - section 344
Summary: 审阅页支持 edu_videos 目录

Auto-updated:
- projects/ai_video_management/apps/ui/src/lib/characterReview.ts — 新增 isReviewPath（ai_videos / edu_videos）
- projects/ai_video_management/apps/ui/src/components/CharacterReviewPage.tsx — 改用 isReviewPath，报错文案含 edu_videos
- projects/ai_video_management/apps/ui/test/character-review.test.ts — 新增路径用例
- projects/ai_video_management/README.md — 审阅页支持 edu_videos 说明

验证: vitest character-review 4 passed；本机 5174 打开 /character-review?path=edu_videos/_shared/voice_lab 看图确认 5 组 14 条音频与说明正常

No conflicts found in: （未单独核查）


## Follow-up 347 — 2026-11-08 16:48:54
Source: user_input/follow_ups/202611.md - section 347
Summary: tools/shot_overhead.py：原地（≤0.2 m）的路点合成一个点，先后每个朝向（差 ≥25°）各画一个尖角并标秒数（审阅图与 _ref 图都改，_ref 图秒数贴着各自尖角摆、路过点缩小）；[[camera]] 新增 shot_size（景别）键，逐路点核机位距离，表外词 blocker，有人却一个都没写＝warning「距离机检跳过」；补测试与 prompts-overhead / prompts-structure 文档

Auto-updated:
- tools/shot_overhead.py；tools/tests/test_shot_overhead_facings.py；.agents/skills/ai-videos-pipeline/modules/prompts-overhead.md；.agents/skills/ai-videos-pipeline/modules/prompts-structure.md；重画 chuanyue_yiri ep01 s1 st3/st4/st5 overhead 并 shot_pack sync

验证: python -m pytest tools/tests -q：265 passed；shot_overhead.py 重画 s1 st3/st4/st5 并看图（st4 两个尖角 0–11s、17.5–18s / 12–16.5s；st5 五个朝向）；--all --check 63 镜 blocker 0 warning 61（全是 shot_size 跳过提示）；shot_pack check ok 63；workflow_catalog --check 编号连续

No conflicts found in: 未改任何 overhead.toml / prompts.json；st3 视野大（约 33 px/m）时原地组与相邻点仍挤


## Follow-up 348 — 2026-11-08 16:59:46
Source: user_input/follow_ups/202611.md - section 348
Summary: 审查单按「集 → 范围（集+阶段+场）」分组、新的在前，每个范围最新一张标「最新」、旧的变灰并写明被哪张取代；导航每张以开单时间开头；审查单页非最新时顶部横幅链到最新；新增 /api/review-runs/checklist 读超过 1 MiB 的 checklist.json（场二到场八第 2 轮原先打不开）

Auto-updated:
- projects/ai_video_management/apps/ui/src/lib/reviewRun.ts, apps/ui/src/components/ReviewNav.tsx, apps/ui/src/components/ReviewRunPage.tsx(+.css), apps/ui/src/styles.css, apps/ui/src/api.ts, libs/infrastructure/readers/review_run__reader.py, libs/application/queries/review_run__query.py, apps/api/routes/review_run__route.py, tests/test_review_run_api.py, apps/ui/test/review-{run,corrections,law,v5}.test.tsx, README.md

验证: tsc 通过；vitest 全量 38 文件 222 项通过；pytest tests 494 过 1 跳过，1 项失败 test_global_workflow reference_closure 与本改动无关（工作流目录登记，他处未提交改动）；浏览器用 chuanyue_yiri 真实 7 张单核对导航、列表页、旧单横幅与最新单徽标，场二到场八第 2 轮（1.5 MB）现可打开

No conflicts found in: 只读页面与只读接口；未改剧内容与 tools/review_run.py


## Follow-up 349 — 2026-11-08 17:19:37
Source: user_input/follow_ups/202611.md - section 349
Summary: 单集预览成片模式支持 preview.<lang>.json 与语言切换

Auto-updated:
- apps/ui/src/lib/episodePreview.ts (previewFile, PreviewNotes.lang/languages); apps/ui/src/components/EpisodePreviewPage.tsx (?lang=); apps/ui/src/components/EpisodeFilmPreview.tsx (语言切换标签); apps/ui/src/components/EpisodePreviewPage.css; apps/ui/test/episode-preview.test.tsx

验证: tsc --noEmit 通过；vitest episode-preview 7/7 通过；?lang=xx 只接受两位小写字母，其他值退回 preview.json

No conflicts found in: （未单独核查）


## Follow-up 350 — 2026-11-08 17:42:59
Source: user_input/follow_ups/202611.md - section 350
Summary: 编译器 v12→v13，单一写法不加剧级开关：无台词的镜/镜组不挂任何声样、不写声音参考用法，有台词的镜只挂本镜说话的人的声样（按 speaks 认人）；删掉「本场：」整场目的一行（场景行保留地点·时间），避免别的镜头情节串进单镜 prompt。所有剧旧 prompts.json（v12）都标待更新、资料包失效，需各自重新编译（本次不重编）。

Auto-updated:
- libs/common/episode_workflow.py、libs/domain/entities/episode_workflow__entity.py、libs/infrastructure/readers/shot_materials__reader.py、tests/test_episode_workflow.py、tools/tests/test_shot_pack_scene_source.py、.agents/skills/ai-videos-pipeline/modules/prompts-rules.md、prompts-structure.md、prompts-references.md、prompts.md

验证: app pytest tests/test_episode_workflow.py 67 passed（新增：只给说话人挂声样/无台词镜与镜组不挂、整场目的不进单镜与镜组 prompt；改 3 条旧断言）；全量 app tests 497 passed，1 failed 为既有 test_global_workflow 引用闭包（与本改动无关）；tools/tests 266 passed（新增旧版本 prompts 判资料包失效）；sync_agent_skills --check、workflow_catalog --check 通过；shot_pack check --all：三部剧 prompts 均为 v12，待重编

No conflicts found in: （未单独核查）


## Follow-up 351 — 2026-11-08 19:58:15
Source: user_input/follow_ups/202611.md - section 351
Summary: CapCut 官方远程 MCP 存在（Codex/ChatGPT 桌面插件 v0.2.7），但不适合本流程且商用条款不满足，登记为不用。

Auto-updated:
- .audit/adhoc_agents/2026-11-08/capcut-mcp/README.md — CapCut MCP 调研证据（插件包 v0.2.7、条款、增益评估）
- .agents/skills/ai-videos-pipeline/modules/edit-tools.md — 登记 CapCut 官方插件 / MCP：不用及原因
- .agents/references/project/paid_services.md — 商用表加 CapCut / 剪映：不用

验证: 读官方插件包 manifest、.mcp.json 与 skills 原文（未安装、未执行）；核对 CapCut 服务条款 2026-04-15 版与素材许可协议原文；workflow_catalog --check

No conflicts found in: （未单独核查）


## Follow-up 352 — 2026-11-08 20:07:50
Source: user_input/follow_ups/202611.md - section 352
Summary: 复核：只用自备素材时条款不禁止商用，但 CapCut 剩下的只是执行剪辑决定、没有自动导出，AI 粗剪是黑盒，不比现有流程好；登记细化，不接入。

Auto-updated:
- .agents/skills/ai-videos-pipeline/modules/edit-tools.md — CapCut 行改为：Codex 可用，自备素材后剩下的不比现有流程好
- .agents/references/project/paid_services.md — CapCut 行补：只用自备素材条款不禁止，遗留许可与默认字体风险
- .audit/adhoc_agents/2026-11-08/capcut-mcp/README.md — 加复核节

验证: 重读服务条款原文（公司内容定义、§10 许可、个人使用条款范围）与插件包 application.md、materials.md、ai-rough-cut.md、post-editing.md；未实测

No conflicts found in: （未单独核查）


## Follow-up 353 — 2026-11-08 20:11:43
Source: user_input/follow_ups/202611.md - section 353
Summary: 新增 /dev-preview 路由与系列树「新剧开发框架」节点。

Auto-updated:
- libs/infrastructure/readers/tree__reader.py — 系列树挂「新剧开发框架」节点（试套与各剧 0_开发）
- apps/ui/src/lib/devPreview.ts、components/DevPreviewPage.tsx/.css、App.tsx 路由 /dev-preview；apps/api/static 重新打包
- tests/test_series_dev_framework.py、apps/ui/test/dev-preview.test.tsx

验证: 后端 5 项、前端全量 39 文件 226 项通过；tsc 与 vite build 通过；浏览器 5174 实测：侧栏节点、开发稿预览与评审、框架页三个标签均正常
费用: 无收费调用

No conflicts found in: App.tsx 与 tree__reader.py 只做局部新增，其余会话的未提交改动未动


## Follow-up 354 — 2026-11-08 20:12:54
Source: user_input/follow_ups/202611.md - section 354
Summary: 新增 tools/mcp_request_log.py（MCP 宿主调用的两段式请求日志）与 tools/edit_blind_test.py（素材池、合规机检、盲化、揭盲）。

Auto-updated:
- tools/mcp_request_log.py — MCP 宿主调用的两段式请求日志（request / result / error，先有请求才收结果，复用 RequestLog 脱敏与归属）
- tools/edit_blind_test.py — 剪辑盲测：pool / set-vid / check（草稿 + 画面 + 声音合规机检）/ blind / review（Claude、Codex 各正反两次）/ reveal（承诺哈希校验）

验证: py_compile；mcp_request_log 在 scratchpad 路径实测脱敏与缺请求拦截；check_draft 单元样例；check 灵敏度校准见 chuanyue_yiri follow-up 039；blind / review --dry-run / reveal 在 scratchpad 副本空跑；review 真调审稿人未跑（等两方齐）

No conflicts found in: （未单独核查）


## Follow-up 355 — 2026-11-08 23:07:05
Source: user_input/follow_ups/202611.md - section 355
Summary: 审查单读取器加 edu_videos/<系列>/<知识点>/reviews/*/checklist.json；edu_review.py 每一步写 v5 同形 checklist.json 与 issues.json（编号、级别、处理状态、方案），站上 /review-run 与问题清单页直接显示教学视频台词审；加测试。

Auto-updated:
- libs/infrastructure/readers/review_run__reader.py；tests/test_review_run_api.py；README.md；tools/edu_review.py（write_checklist、issues.json 站上字段）

验证: .venv pytest tests/test_review_run_api.py tests/test_sandbox_ai_videos_only.py 9 passed；live /api/review-runs 列出 edu_videos/ai_terms/t01_overfitting/reviews/lines_r1；Playwright 打开 /review-run 与 /review-run/issues 页面无报错，显示 227 条问题与处理

No conflicts found in: （未单独核查）


## Follow-up 356 — 2026-11-09 20:05:33
Source: user_input/follow_ups/202611.md - section 356
Summary: 单集预览分场里点镜头缩略图改为就地播放该镜片段（到镜尾自动暂停），不再跳到顶部播放器；同时只保留一个就地播放，顶部播放器开始播放时收起就地播放

Auto-updated:
- apps/ui/src/components/EpisodePreviewPage.tsx, EpisodePreviewPage.css

验证: tsc 通过；episode-preview 测试 7/7；浏览器真实点击 s4 st3 缩略图：就地播放（paused=false, t=3.66 在镜段内），页面不滚动，前一个就地播放收回缩略图

No conflicts found in: （未单独核查）


## Follow-up 357 — 2026-11-09 20:12:29
Source: user_input/follow_ups/202611.md - section 357
Summary: 左侧导航加「教学视频」一节：系列 → 课程表.md 的季 → 期，已有目录的期点开单集预览

Auto-updated:
- libs/infrastructure/readers/tree__reader.py（_edu_videos_section 等）；tests/test_tree_edu_videos.py（新）；tests/test_boot_smoke.py、test_api_security_three_shapes.py、test_tree_walker_consumer_walk.py（节名单加「教学视频」）；README.md

验证: pytest tests/ 502 passed；仅 test_global_workflow 引用闭包 1 条失败，HEAD 上同样失败、与本改动无关；/api/tree 返回 AI Videos + 教学视频，AI 高频词下 6 季
费用: 无收费服务

No conflicts found in: （未单独核查）


## Follow-up 358 — 2026-11-10 20:07:58
Source: user_input/follow_ups/202611.md - section 358
Summary: 分镜每镜可选字段 point：校验为非空字符串，只给审查用，不编译进 prompt（chuanyue_yiri follow-up 058）

Auto-updated:
- libs/domain/entities/episode_workflow__entity.py、tests/test_episode_workflow.py

验证: test_episode_workflow 68 passed（新增 test_shot_point_is_review_only）

No conflicts found in: （未单独核查）


## Follow-up 361 — 2026-11-14 21:20:47
Source: user_input/follow_ups/202611.md - section 361
Summary: 所有审稿统一 Claude 单审：qc_review.py 默认只起 claude -p（不再与 Codex 轮换、不以 Codex 兜底，显式 --reviewer codex 仍可用）；同步 CONVENTIONS、ai-videos-self-check skill 与审查名册里「换模型（codex）」的旧说法

Auto-updated:
- tools/qc_review.py：pick() 默认只用 Claude，去掉 Claude/Codex 轮换与互为兜底（--reviewer codex 仍可显式单用）
- tools/tests/test_qc_review.py：两条测试改为单审断言
- AGENTS.md、CONVENTIONS.md 工具映射表、.agents/skills/ai-videos-self-check/SKILL.md（含 description，已 sync）、review_roster.json 母语听感说明、tools/skill_pack.py 提示：去掉「换另一个模型 / 轮换模型 / codex」旧说法

验证: pytest tools/tests/test_qc_review.py 17 passed；sync_agent_skills.py --check 8/16 一致；py_compile 通过；review_roster.json 可解析；出片前审查 review_run 早已是 v6 Claude 单审（chuanyue_yiri follow-up 065），本次未改

No conflicts found in: review_run.py 与名册 v6 单审规则一致


## Follow-up 359 — 2026-11-14 20:35:10
Source: user_input/follow_ups/202611.md - section 359
Summary: 音频预览播放器（scene/shot 进度条）＋ edu 故事板页沿用拍摄模块样式

Auto-updated:
- apps/ui：lib/episodePreview.ts（PreviewNotes.audio/cues、previewFile(audio)、audioPreviewHref）；EpisodePreviewPage.tsx（&audio=1 读 audio_preview.json）；EpisodeFilmPreview.tsx（音频模式：当前镜故事板大图＋叠台词＋audio，场/镜进度条复用，隐藏未审统计）；EpisodePreviewPage.css；EpisodeStoryboard.tsx（导出 ShotCard，lang/label/plainLinks）；新 StoryboardPreviewPage.tsx 与路由 /storyboard-preview；test/audio-storyboard-preview.test.tsx（4 例）

验证: tsc --noEmit 通过；vitest audio-storyboard-preview / episode-preview / episode-storyboard 3 文件 17 例通过；Chrome 实测两页渲染与播放。未跑全量 vitest 与 e2e。

No conflicts found in: 单集预览三模块剧模式、成片模式（preview.json）不变；故事板 follow-up 336 的首帧规则不变


## Follow-up 360 — 2026-11-14 20:47:16
Source: user_input/follow_ups/202611.md - section 360
Summary: 总流程加「出视频前审音频预览」闸门；只有扣积分的视频生成要人点，免费本地视频代理直接出

Auto-updated:
- 新 tools/audio_preview.py（build / from-filming：VoxCPM2 逐句克隆、whisper 回听换种子、起势+台词+停顿+收尾取整秒、≥4s、>15s 报拆镜、混音 loudnorm、timeline.json、audio_preview.json；say 读音替换；短剧按 characters/cN_名字/views/*_audio.mp3 找声样并转写原文）；workflow_catalog.json 登记 2.3.128；CONVENTIONS.md 出图与出片的授权（扣积分的视频才人点、免费本地视频代理直接出、出视频前审音频预览）及高风险操作节措辞；AGENTS.md 收尾节；ai-videos-pipeline SKILL.md 与 modules/prompts-generate.md（新增「先审音频预览」行）；paid_services.md、ai_video_workflow.md 措辞

验证: 探索 t01 实跑通过（见 edu_videos 040）；from-filming 用 chuanyue_yiri ep01 只验清单：61 镜 75 句，5 人自动找到声样，Helvia/店主/画外女声 无人物资产按设计报缺，测试文件已删除；拉丁语声样原文按英语转写不准，需手改。workflow_catalog --check、sync_agent_skills --check 通过。faster-whisper CUDA 缺 cublas64_12.dll，回听固定 CPU。

No conflicts found in: 外部服务请求审计；图片授权（follow-up 229/341）；出片前审查循环；两步出片


## Follow-up 362 — 2026-11-14 21:31:41
Source: user_input/follow_ups/202611.md - section 362
Summary: 全部审查改为 Claude 单审：去掉 Codex b 位、对比与裁决（文档＋工具）

Auto-updated:
- tools/review_run.py（说明、发给审稿人的总说明改为 Claude 单审，去掉 Codex 代登记说明；双审分支只为读续旧单）；tools/tests/test_review_run.py（新增 test_real_roster_is_claude_single_review_everywhere 锁定名册每类一位 Claude；总说明断言改为单审）；.agents/references/project/review_roster.json（codex_model_note 标停用）；.agents/skills/ai-videos-pipeline/SKILL.md 审查循环①②③⑤改写为单审；AGENTS.md 审查一句扩到全部审查

验证: pytest tools/tests/test_review_run.py 34 passed、test_qc_review.py 通过；改前基线 33 passed；py_compile 通过；sync_agent_skills --check、workflow_catalog --check 通过；全仓 grep 审稿相关 Codex 只剩旧双审单兼容说明与 Codex 出图条目。

No conflicts found in: qc_review.py 与 ai-videos-self-check 已是 Claude 单审（follow-up 065）；出片前审查循环轮数与收轮规则不变


## Follow-up 363 — 2026-11-14 23:10:08
Source: user_input/follow_ups/202611.md - section 363
Summary: audio_preview.py：没有任何台词时 lines/ 目录不会被创建，写 takes.json 失败；写之前先建目录，让无人声的集也能生成静音时间轴预览（首帧按镜头时长排）

Auto-updated:
- tools/audio_preview.py：build 写 takes.json 前先建 lines/ 目录

验证: huangye_shenghuo ep01（67 镜全无台词）from-filming 成功：7:16、67 镜，timeline.json 每镜时长等于分镜时长；py_compile 通过；tools/tests 下没有 audio_preview 的测试

No conflicts found in: 有台词的集行为不变（目录原本由各说话人子目录顺带建出）


## Follow-up 364 — 2026-11-15 16:37:37
Source: user_input/follow_ups/202611.md - section 364
Summary: 统一按集故事板样式并加入左侧导航

Auto-updated:
- libs/infrastructure/readers/tree__reader.py — 短剧增加按集故事板导航；edu 期增加已有故事板入口
- tests/test_tree_display_name_zh.py、tests/test_tree_edu_videos.py — 两类入口与无空入口回归测试
- projects/ai_video_management/README.md、specs/development/ai_video_management/final_specs/spec.md、validation/acceptance_criteria.md — 统一入口契约
- .audit/adhoc_agents/2026-11-15/storyboard-nav/{t11,chuanyue}.png — 实机导航与卡片证据

验证: Chrome/Playwright 实开：t11 左导航选中且 15 卡；穿越一日 故事板（按集）→EP1 选中且 61 卡；截图已看图

No conflicts found in: （未单独核查）


## Follow-up 365 — 2026-11-15 17:03:12
Source: user_input/follow_ups/202611.md - section 365
Summary: 故事板统一入口写入管理工作流目录

Auto-updated:
- .agents/references/project/ai_video_workflow.md — 全局覆盖表加入按集/期故事板入口与只读边界
- .agents/references/project/workflow_catalog.json — 登记管理 README、tree__reader 与三个既有引用工具；探索系列源改为可读标题

验证: 实开 /workflow/source?source_id=repo:edu_videos/tansuo/README.md，页面读取到每期 storyboard.json 与 ShotCard 流程；截图 workflow-tansuo.png 已看图

No conflicts found in: （未单独核查）


## Follow-up 366 — 2026-11-15 17:30:49
Source: user_input/follow_ups/202611.md - section 366
Summary: 恢复 Codex 为共用工作流主代理，统一配置与管理入口

Auto-updated:
- AGENTS.md、CONVENTIONS.md、README.md、.agents/skills/*/SKILL.md、.agents/references/project/{ai_video_workflow,paid_services}.md — Kimi/Codex 共用规范与调用说明，保留 Kimi 独立审稿，停用 Claude 新入口
- .agents/mcp.json、.codex/config.toml、tools/sync_agent_config.py、projects/suno_browser_service/{install-agents.ps1,README.md,apps/cli/main.py} — 一份 MCP 定义生成两端配置，Suno 安装入口共用且不改用户配置
- .agents/references/project/workflow_catalog.json、projects/ai_video_management/{README.md,apps/ui/src/components/{EditStagePanel,EpisodeWorkflowPage}.tsx,apps/ui/src/lib/processQc.ts,apps/ui/e2e/global_workflow.spec.ts,tests/test_global_workflow.py} — 管理目录登记两端配置并验证脱敏与覆盖，统一界面提示
- tools/followup.py、tools/check_agent_skills.py、tools/tests/{test_agent_compat,test_followup}.py、tools/review_run.py、.gitignore — Codex 会话归属、共用技能和配置检查，Claude 旧记录保留原始来源
- projects/spec_driven/{README.md,libs/infrastructure/prompt_lab__executor.py,tests/unit/test_prompt_lab.py,apps/ui/src/components/PromptLabPage.tsx,apps/ui/src/types.ts,apps/ui/package.json,apps/ui/test/qaParser.test.ts}、prompt_lab/**/*.md — Prompt Lab 支持 PROMPT_LAB_RUNTIME=kimi|codex 并记录实际执行器，清理 Claude 使用说明；补 Node 类型及修正测试规格路径
- specs/development/ai_video_management/final_specs/spec.md — 持久化共用流程与管理契约；.audit/kimi-codex-shared-20261115/ — 修改前快照及测试日志

验证: 121 项通过：工具 26、管理后端 13、Prompt Lab 后端 15、管理前端 9、软件前端 56、Edge 浏览器端到端 2；1 项 Windows 符号链接测试因权限跳过。两套前端构建成功；8 个 skill 元数据通过，282 个工作流源编号连续，引用覆盖通过；两端 MCP 生成结果一致，Suno 安装脚本验证通过。未启动收费生成或真实 Prompt Lab 模型任务。

No conflicts found in: 既有制作资产、历史请求与审稿来源、其他会话的待补日志；独立审稿仍为 Kimi 单审。


## Follow-up 367 — 2026-11-15 18:18:48
Source: user_input/follow_ups/202611.md - section 367
Summary: 忽略本地压缩包与 NumPy 数组，清理未推送历史并同步其余改动

Auto-updated:
- .gitignore — 全仓忽略 *.zip 与 *.npy；87 个原受跟踪文件停止跟踪且保留本地字节
- 本地未推送提交 — 通过独立临时 index 移除全部 zip/npy，保留提交作者、时间、说明与其他内容；原历史保存在本地 backup/local-before-ignore-20261115-5b82ab618，不推送备份分支
- .audit/ignore-artifacts-20261115/ — 本地文件大小/mtime 清单及提交映射；其余并发制作改动随本次同步提交

验证: 87 个本地文件的大小与修改时间均未变；6 个待推送提交均无 zip/npy，待上传对象均不超过 100 MiB；.gitignore 根目录及嵌套路径匹配通过；远程原分支仍为新历史祖先，无须 force push。

No conflicts found in: 现有本地媒体副本、远程已发布历史及其他源文件。


## Follow-up 368 — 2026-11-15 19:47:06
Source: user_input/follow_ups/202611.md - section 368
Summary: 修复独立审稿入口不支持审查单报告与本人打勾的接续缺口

Auto-updated:
- tools/qc_review.py、tools/qc_review_run.py — 新增审查单执行入口；逐项独立Kimi，跳过已审、保留指纹，调用失败停止后续排队项，不代tick
- .agents/agents/review-run-reviewer.md — 限定四类工具与本人材料/报告/work/tick权限契约，明确非OS沙箱
- tools/tests/test_qc_review_run.py — 7项执行边界测试，覆盖指纹、旧双审拒绝、路径越界、无自勾失败、dry-run、CLI参数兼容与批次停止
- .agents/references/project/workflow_catalog.json — 登记执行适配、专用agent与回归测试，11组285源编号连续
- projects/ai_video_management/README.md、specs/development/ai_video_management/final_specs/spec.md — 入口、接续及权限边界说明

验证: qc_review及新入口25测试通过；原review_run34测试通过；工作流覆盖13通过1跳过；sync_agent_config、check_agent_skills、workflow_catalog检查通过。荒野r2首项实际Kimi调用被5小时额度用尽拒绝，保留1/10完成、dialogue失败、8项待审；未获得成功审稿或tick，不冒充媒体审过。
费用: 无收费媒体服务调用；Kimi普通文字审稿实际启动后provider.api_error额度耗尽

No conflicts found in: （未单独核查）


## Follow-up 369 — 2026-11-15 19:59:33
Source: user_input/follow_ups/202611.md - section 369
Summary: 统一共用审稿规则与入口，随主会话选择一个审稿运行时

Auto-updated:
- AGENTS.md、CONVENTIONS.md、审稿名册与skills统一随当前会话单审：Kimi用独立Kimi、Codex用独立Codex，不双审、不自动失败回退；历史完成来源与SHA保留。
- review_runtime、qc_review、review_run、edu_review接入auto与显式runner，未完成迁移留历史；native-handoff支持原生fresh-context交接、审稿人本人tick及真实回复归档。README与spec记录CLI的Windows MXC启动缺口仍未修复。

验证: QC/runtime/review_run完整回归74 passed；新增线程归属测试随12项定向套件通过（合计覆盖75项）；六工具py_compile通过；管理工作流13 passed/1 skipped；MCP一致、8skills、工作流288源编号连续。实际独立Codex physics_A本人tick done，报告SHA一致、stale=[]；审计huangye-codex-030/native。

No conflicts found in: 保留其他会话教学视频及软件改动；未重审已完成Kimi项；无收费媒体生成、未改变质检评分或作者代勾。


## Follow-up 370 — 2026-11-15 21:17:57
Source: user_input/follow_ups/202611.md - section 370
Summary: 归档 SeedAudio HTTP 实测与模式参数证据，登记可复用入口。

Auto-updated:
- .agents/references/project/seedaudio.md；paid_services.md 与 workflow_catalog.json；tools/seedaudio.py、seedaudio_request.py、seedaudio_http.py；模型/208 条音色快照；tools/tests/test_seedaudio.py；项目 README。

验证: 7 项离线测试通过；纯文本全能配音与同名不同 ID 的朗读请求离线构造通过；模型配置/音色目录只读查询成功并先记审计；工作流测试 13 passed、1 skipped；296 源编号连续，SeedAudio 覆盖 issues/references 均为空。未新增付费生成；全能配音仍未实测。
费用: 本次仅只读查询与源码/配置归档，无新增生成；费用接口未返回，本次费用未知。此前纯 Python 实测 12 积分已单独记录。

No conflicts found in: 保留其他会话改动；新工具不依赖实验脚本；默认引擎与后续生成授权规则未改变。


## Follow-up 371 — 2026-11-15 21:38:30
Source: user_input/follow_ups/202611.md - section 371
Summary: 扩展即梦网页模式 API：盘点、请求构造、真实测试、查询下载和可复用文档。

Auto-updated:
- 已完成七种主创作入口的真实测试与统一 Python/CLI：参数模板、审计、防重、媒体查询下载、Agent SSE；存档与工作流目录已登记。纯 Python 图片+配音→数字人串联成功；附加动作素材串联任务仍生成中，已交有限时本地查询脚本并在能力清单明确标为未完成。通用上传和高级子功能边界已写明。
- 统一 Jimeng Python/CLI、七模式请求构造器、音频全能模式修正、参数与实测证据存档；动作补测已取得 status=50，后台查询完成退出。

验证: 七种主菜单均经 Python 实测完成；图片与全能配音直接串联数字人、生成图片直接串联动作模仿均完成，产物下载并通过 FFmpeg 解码；19 项接口回归通过，工作流页面 13 passed/1 skipped；配置同步、技能、目录覆盖检查通过。通用本地媒体上传、全部模型与参数组合、Seedance 多模态高层参数及 Agent 客户端工具续接尚未实现。

No conflicts found in: （未单独核查）


## Follow-up 372 — 2026-11-15 22:56:13
Source: user_input/follow_ups/202611.md - section 372
Summary: 补充即梦 API 跨会话入口、发现来源和证据索引、支持边界与可复制的离线构造及运行步骤。

Auto-updated:
- 共用即梦存档补充 HAR/网页/配置/实际 Python 请求的来源链和证据索引、三种支持等级、登录与断点接续、八个 API mode 的离线示例及 Agent 独立流用法；AGENTS 和全局工作流接续段新增查找入口，未复制私有 memory 或凭据。

验证: 文档八模式示例均离线构造并通过现有请求校验；本次新增 Markdown 链接和列出的实测证据存在；工作流页面测试 13 passed/1 skipped，目录 11 组/311 源连续；未联网、未提交收费任务。
费用: 本次仅本地文档整理和验证，无外部服务费用。

No conflicts found in: （未单独核查）


## Follow-up 373 — 2026-11-15 23:04:40
Source: user_input/follow_ups/202611.md - section 373
Summary: 新增统一工具目录与安全试跑工作台，接入即梦和 SeedAudio 能力说明及测试入口

Auto-updated:
- projects/ai_video_management/libs/{common,domain,application,infrastructure} — 新增自动工具目录、白名单进程执行、JimengAPI 适配、离线任务持久化与授权/登录/防重提规则
- projects/ai_video_management/apps/api — 注册工具目录、运行、即梦 prepare/submit/query API 与依赖注入和错误映射
- projects/ai_video_management/apps/ui — 新增工具台导航、99 工具文档与搜索分类、帮助/音色测试、八模式参数表单、确认提交及原任务查询；e2e 使用显式配置
- projects/ai_video_management/tests — 覆盖目录、真实快照、CLI、离线构造、授权登录、图片禁用、Origin 与异常边界
- projects/ai_video_management/README.md — 记录工具台入口、接口、审计和测试方式
- specs/development/ai_video_management/final_specs/spec.md — 写入 follow-up 373 工具台契约

验证: sync_agent_config --check、check_agent_skills、workflow_catalog --check 均通过；未调用外部生成、未查询真实付费任务、0 积分
费用: 无外部服务调用；0 积分

No conflicts found in: （未单独核查）


## Follow-up 374 — 2026-11-16 22:59:52
Source: user_input/follow_ups/202611.md - section 374
Summary: 增加共用登录与会话检查入口，使用独立浏览器配置正常登录并自动保存、复用会话；接入 Jimeng/SeedAudio 默认鉴权和跨会话文档。

Auto-updated:
- 新增 jimeng_session 登录/检查/状态与当前用户 DPAPI 会话存储；JimengAPI、SeedAudio、工具台自动复用缓存，提交前鉴权不占用任务 ID；芯片恢复脚本改共用登录、不等示例文件，兼容 UTF-8；更新共用文档与工具目录。

验证: 27 项接口/会话测试通过，工作台/工作流 18 passed 1 skipped；真实无效会话查询 ret=1015 正确拒绝；DPAPI 加密读写与跨调用加载已离线验证。首次专用 Chrome 正常登录和正向缓存鉴权仍待用户完成，已打开登录窗口，未冒称登录成功；验证记录 .audit/service_requests/jimeng_session/verification.json。
费用: 仅浏览器登录页面和只读鉴权；未提交生成，未新增生成积分支出。

No conflicts found in: （未单独核查）


## Follow-up 375 — 2026-11-16 23:19:07
Source: user_input/follow_ups/202611.md - section 375
Summary: 修正工具台为通用工具模块，增加左侧全量工具树和通用生成入口。

Auto-updated:
- 通用工具左侧全量树、配音/音乐/图片 UI、共享会话验证、任务媒体预览、测试与规格/README

验证: 后端 526 passed/1 skipped；前端 43 文件 236 passed（minWorkers=1/maxWorkers=2；默认并行下既有 map-regions 超时，单独 17 项通过）；工具台 Playwright 生产/开发 2 passed；真实 Chrome 验证 91 个通用工具、离线构造、登录禁用与无 pageerror；即梦/SeedAudio/session 27 项通过。未真实生成，0 积分；共享会话仍需首次人工登录。
费用: 0 积分；仅本地构造与测试

No conflicts found in: 保留其他会话改动；未修改无关地图问题


## Follow-up 376 — 2026-11-21 09:30:26
Source: user_input/follow_ups/202611.md - section 376
Summary: 将脚本工具目录改为按创作能力组织的工作台，输入参数与结果分栏

Auto-updated:
- apps/ui/src/components/ToolsPage.tsx、ToolsNav.tsx、ToolsPage.css、Sidebar.tsx、JimengStudio.tsx、CodexImageStudio.tsx 与 lib/toolWorkbench.ts — 四类创作工作台、输入结果分栏、音色名称选择、切换保留本页状态、参数变化清除待提交预览
- apps/ui/test/tools-page.test.tsx、tools-nav.test.tsx、codex-image-tool.test.tsx 与 e2e/tools.spec.ts — 创作工作台交互回归
- projects/ai_video_management/README.md 与 specs/development/ai_video_management/final_specs/spec.md — 替代脚本目录 UI 契约并记录支持边界

验证: 前端6项通过；Chrome Playwright生产和开发2项通过；构建通过（已有大包提示）；桌面和移动截图检查；配置同步、8项skill元数据和314源目录检查通过。生成均模拟，未真实出图出片。
费用: 0；无外部生成调用

No conflicts found in: 保留工作区其他会话改动；底层接口和审计沿用


## Follow-up 377 — 2026-11-21 09:37:10
Source: user_input/follow_ups/202611.md - section 377
Summary: 核验现有浏览器会话与服务真实鉴权，修复工作台可用性问题

Auto-updated:
- tools/jimeng_session.py — 增加 login --browser-port，只连接用户授权本机浏览器，仅读即梦会话，鉴权通过后加密保存，不关闭浏览器
- tools/tests/test_jimeng_session.py — 复用顺序、失败不保存、限定域和不关闭浏览器回归
- .agents/references/project/jimeng_api.md — 接续命令与真实连接障碍

验证: 9项会话测试通过；工作台HTTP200、真实后端prepare返回sent=false；Codex login status为ChatGPT登录；Chrome进程带9222但端口未监听，真实CDP连接ECONNREFUSED并已审计；CUA native pipe不可用。尚未取得即梦会话，真实鉴权和生成验收未完成，等待用户确认已有会话位置。配置同步、skills、目录检查通过。
费用: 0；未提交生成

No conflicts found in: 未启动Claude运行时，未读Chrome凭据数据库，未关闭既有浏览器


## Follow-up 378 — 2026-11-21 09:44:43
Source: user_input/follow_ups/202611.md - section 378
Summary: 以输入文本到可播放配音的真实完整流程为验收目标，接通已有Chrome会话

Auto-updated:
- apps/ui/src/components/JimengStudio.tsx 与 test/tools-page.test.tsx — 配音单按钮提交、原任务自动查询下载、播放器、结果未知防重复提交及恢复状态
- tools/jimeng_session.py 与 tools/tests/test_jimeng_session.py — 已授权日常Chrome连接文件发现及WebSocket连接，限本机目标
- 项目README、final_specs/spec.md、jimeng_api.md — 配音交互与Chrome连接说明

验证: 7项前端测试、10项会话测试通过；生产构建通过后再次打包最新恢复提示。用户回复已开启远程调试，但此机Chrome仍无监听端口或DevToolsActivePort；computer-use native pipe同样不可用。已请求页面状态，真实会话导入/配音生成/播放验收未完成，不宣称真实可用。配置、skills、目录检查通过。
费用: 0；未提交任何真实生成

No conflicts found in: 用户当前Chrome保持打开，未读取凭据数据库，未触发其他制作任务


## Follow-up 379 — 2026-11-21 09:51:09
Source: user_input/follow_ups/202611.md - section 379
Summary: 统一创作接口自动确保会话、幂等生成和结果恢复，复用当前Chrome登录

Auto-updated:
- 统一 Creation CLI/Python/API 封装会话复用、幂等提交与超时原ID查询；配音工作台自动轮询、刷新恢复及友好错误；复用当前 Chrome 登录，授权重启后恢复标签；同步使用说明和工作流目录

验证: 真实UI仅提交一次，ad5319b4-c649-4b6c-b46c-7b4374046e41完成，5.448秒MP3下载及浏览器播放成功；13工具测试、7前端测试、22后端与目录测试通过，1跳过；UI构建及配置/skills/目录检查通过；其他类型未新增真实生成验收
费用: 配音回执12积分；无重复生成

No conflicts found in: 保留其他会话改动，不恢复Claude执行器，不修改默认引擎


## Follow-up 380 — 2026-11-21 10:08:37
Source: user_input/follow_ups/202611.md - section 380
Summary: 将四种创作入口移至左侧工作台子导航，保留URL及表单状态

Auto-updated:
- 四种创作类型移到左侧工作台子导航，移除顶部tabs；按mode高亮，保留表单挂载及输入；同步README与规格

验证: 6项前端回归、生产构建通过；真实浏览器验证4个左侧入口、URL切换及唯一高亮，截图.audit/creation-left-nav.png；配置、skills、工作流目录检查通过

No conflicts found in: 保留现有功能及其他会话改动，无收费生成


## Follow-up 381 — 2026-11-21 10:10:45
Source: user_input/follow_ups/202611.md - section 381
Summary: 左侧审查单默认折叠，保留手动展开

Auto-updated:
- ReviewNav审查单根节点初始化为折叠，仍可点击展开和收起

验证: 生产构建通过；构建完成后真实浏览器验证默认折叠及手动展开/收起通过；配置、skills、工作流目录检查通过

No conflicts found in: 仅调整默认展开状态，保留其他会话改动


## Follow-up 382 — 2026-11-21 10:12:30
Source: user_input/follow_ups/202611.md - section 382
Summary: 按创作类型持久展示历史任务及媒体预览下载，兼容已有产物

Auto-updated:
- 四类创作页持久历史、媒体预览下载、搜索分页与原任务查询；兼容旧即梦任务和旧图片；新图片保存提示词及状态；新增历史API并保持读取本地

验证: 10项后端测试通过含四类历史与服务重建恢复；8项前端相关测试通过，最终变更子集6项复测通过；生产构建通过；真实UI刷新后历史存在、搜索及播放通过，证据voice_auditions/ui-verification.json

No conflicts found in: 保留其他会话改动，历史读取不收费不重生成；批量音色试听归follow-up383


## Follow-up 383 — 2026-11-21 10:15:10
Source: user_input/follow_ups/202611.md - section 383
Summary: 统一试音文本、全部音色试听库、持久化音色标识及试听预览

Auto-updated:
- 统一试音文本为当前143个SeedAudio可选音色各提交一次；音色试听库按名称/ID搜索、显示同名ID尾号、完成计数、失败原因和预览下载；同一时刻仅播放一份试听；清单及音频永久保留于工作台历史

验证: 最终134完成、8服务端失败、1原任务结果未知；134文件FFmpeg解码全通过，14.352至40.632秒；143次审计生成请求且0重复，原文及音色ID全部匹配；真实UI刷新、音色搜索及播放通过，无页面JS错误；生产构建、相关10后端/8前端及配置/skills/目录检查通过；失败与未知未重提，未做人耳逐句验收
费用: 成功回执1608积分；失败及未知任务最终扣费/退款未核对

No conflicts found in: 仅用户明确授权的143个可选音色，同名不同ID保留；沿用即梦与共用审计入口，不修改默认引擎；未知任务硬朗大爷45045dde-0229-5e7b-a2f1-3dd3a6fc56cc只查原ID


## Follow-up 384 — 2026-11-21 10:34:44
Source: user_input/follow_ups/202611.md - section 384
Summary: 试听库去除重复文字，按音色性别分组并紧凑显示

Auto-updated:
- 统一试听去除原文、日期和重复说明；男声女声左右分列，单页加载全部143个音色；分类dropdown与原有搜索保留；按目录gender标签分组，未分类单独展示

验证: 10后端测试、2相关前端测试及生产构建通过；真实浏览器验证143行无重复原文、67男声/61女声/15未分类、女声筛选及实际播放通过；截图compact-library.png；配置/skills/工作流目录检查通过

No conflicts found in: 复用已有音频，无新生成或积分消耗；没有性别标签的音色不猜测


## Follow-up 385 — 2026-11-21 11:01:15
Source: user_input/follow_ups/202611.md - section 385
Summary: 失败试听补生成与模型优先配音接口，接入即梦ElevenLabs v4参数

Auto-updated:
- tools/creation.py
- tools/creation_eleven.py
- tools/seedaudio_request.py
- projects/ai_video_management/apps/ui/src/components/JimengStudio.tsx
- projects/ai_video_management/libs/infrastructure/readers/tool_artifact__reader.py
- projects/ai_video_management/README.md

验证: 24 root tests; 10 API tests; 7 UI tests; production build; live ElevenLabs v4 HTTP200, MP3 decode and Chrome playback 9.04s, zero page errors; model switching returns143 SeedAudio voices; retries 7/8 success, audition total141/143; config/skills/catalog checks pass
费用: SeedAudio重试7份成功，回执合计84积分；另1份失败；ElevenLabs v4一次合成，账单金额未返回；验收复用同一作品无重复提交

No conflicts found in: 保留其他会话改动；官方API复用仓库现有付费账户；未知任务不重提


## Follow-up 386 — 2026-11-21 11:17:26
Source: user_input/follow_ups/202611.md - section 386
Summary: 模型联动样例试听与ElevenLabs参数对比样音

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/ToolsPage.tsx
- projects/ai_video_management/apps/ui/src/components/CreationHistory.tsx
- projects/ai_video_management/apps/ui/src/components/VoiceAuditions.tsx
- projects/ai_video_management/libs/infrastructure/readers/tool_artifact__reader.py
- tools/creation_eleven.py
- tools/image_fetch.py
- projects/ai_video_management/README.md

验证: 25 root tests; 11 API tests; 8 UI tests; production build; Chrome model filter143/22 rows, parameter audio switch and playback, zero page errors; ElevenLabs108/110 audio decode passed,2 transport-unknown; SeedAudio retry still policy rejected; original unknown not resubmitted
费用: ElevenLabs110次单次提交，108份音频可用，2份结果未知，未返回账单金额；SeedAudio1次失败重试，费用未知；历史查询和补下载已审计，无重复生成

No conflicts found in: 保留其他会话改动；每次请求先审计；结果未知不重提；全部作品仍可切换查看


## Follow-up 387 — 2026-11-21 11:49:26
Source: user_input/follow_ups/202611.md - section 387
Summary: 媒体生成后端独立仓库迁移，统一Web API MCP CLI及前端远程访问

Auto-updated:
- 生成后端、供应商适配器、Suno、本地模型环境与权重迁至C:/workspace/media_generation_service；独立Web API 8771、MCP、CLI、标准库HTTP SDK；旧管理API仅代理HTTP，旧制作入口为兼容客户端；音色历史和登录迁移、gitignore及文档/MCP配置同步，保留历史审计

验证: 服务68项、Suno178项（1项跳过）、网关与来源校验50项、制作审计21项、UI10项通过；前端构建通过；MCP 6工具可列出并调用；浏览器141音频元素加载无页面错误；两模型历史141/143与108/110及HTTP206；VoxCPM通过新API实际生成6.7秒并下载，重启后状态保留；旧GPU环境已移除；MCP/skills/catalog检查通过
费用: 未新增收费生成；仅本地VoxCPM验收，首次编码错误修复后成功

No conflicts found in: 保留其他会话的剧集、教学视频与规范修改；仅迁移生成服务相关范围，旧请求日志原样保留


## Follow-up 389 — 2026-11-21 13:19:48
Source: user_input/follow_ups/202611.md - section 389
Summary: 补齐独立媒体服务的启动、接口调用、代理接续和排障说明，增加README入口

Auto-updated:
- 扩充media_generation_service.md：启动停止、端口、认证、MCP步骤、Python与CLI示例、输入上传、幂等查询下载、排障与模型维护；根README和管理应用README增加链接；工作流目录登记HTTP客户端

验证: CLI generate --help参数已核对；全局工作流测试13通过1跳过；MCP同步、8个skills、工作流287源检查通过；文档无密钥值或收费调用
费用: 无外部收费请求

No conflicts found in: 保留现有迁移文档和其他会话改动，仅补充服务接入说明及入口


## Follow-up 388 — 2026-11-21 13:17:49
Source: user_input/follow_ups/202611.md - section 388
Summary: 发布后端独立仓库迁移与统一前端接入

Auto-updated:
- C:/workspace/media_publisher_service — 独立 repo 的平台适配、SQLite 发布账本、内容寻址文件上传、Web API/MCP/CLI/SDK、平台流程、gitignore、迁移清单及17项自动测试；导入8条历史记录，保留原来源SHA
- tools/{youtube_upload,douyin_upload,tiktok_upload,youtube_analytics,yt_research,yt_revenue_model,yt_series_build}.py — 平台实现迁出，旧入口仅提示新服务；tools/publisher_client.py 提供流式HTTP交付
- ai_videos/paihangbang/_tools/{upload,yt_replace}.py — 保留制作QC与交付适配，发布及删除改为服务任务，不写旧uploads.json
- .agents/skills/youtube-channel/SKILL.md — 变为独立服务流程定位入口；.agents/mcp.json 与生成的两端配置接入media-publisher；workflow_catalog.json登记HTTP客户端
- projects/ai_video_management/apps/api/routes/publisher__route.py、libs/application/commands/publisher__command.py、libs/infrastructure/clients/publisher__client.py — HTTP代理，不导入服务包或共享媒体路径
- projects/ai_video_management/apps/ui/src/components/PublisherPage.tsx、PublisherPage.css、Sidebar.tsx、App.tsx — 统一前端发布中心、准备与执行分离、历史记录及频道报告；routes/__init__.py挂载代理
- projects/ai_video_management/tests/test_publisher_gateway.py、test_api_write_origin_guard.py、apps/ui/test/publisher-page.test.tsx — 网关、跨站防护与前端测试
- projects/ai_video_management/README.md、specs/development/ai_video_management/final_specs/spec.md — 分布式发布边界与连接配置；.audit/publisher-migration-388 — 原源备份及页面冒烟截图

验证: 服务17项、管理相关65项通过/1项Windows环境跳过、UI3项通过；构建通过（既有大chunk提示）；MCP8工具真实握手及tasks只读调用通过；浏览器真实UI显示8条历史、无页面错误；排行榜ep21制作QC dry-run通过；gitignore敏感运行文件检查通过；未真实上传、评论、删除或调用分析平台。发布服务8772，新增管理实例8767，未停止原8766实例。

No conflicts found in: （未单独核查）


## Follow-up 390 — 2026-11-21 14:50:05
Source: user_input/follow_ups/202611.md - section 390
Summary: 统一一页模板、逐剧安装、基于证据和版本的完成状态，并接入仓库视频提交入口硬拦截。

Auto-updated:
- 建立九项一页高层模板，统一JSON源与Markdown视图；安装12部剧、5教学系列、14期共31份清单，全部未代勾。新增bind/complete/gate/coverage，完成绑定负责人、时间、证据SHA及材料快照。接入RequestLog、媒体客户端及原始provider请求、shot_take、教学render、工作台代理；已重启管理服务加载拦截。模板与工具加入工作流目录，README提供清单入口。

验证: 33个工具/审计测试通过；67个管理网关/工作流/写入来源测试通过、1跳过；前端构建通过（既有大包提示）。31份覆盖缺失0。实际8766及5174缺归属视频请求返回409 production_checklist_required，无供应商生成。配置同步、技能8项、工作流291源检查通过。外部独立服务直连及任意FFmpeg不受本仓库代码控制，已写禁止绕过规则。
费用: 未生成媒体，无积分消耗。

No conflicts found in: 保留所有会话原有改动；归档剧仅添加未完成清单，不恢复旧流程。


## Follow-up 391 — 2026-11-21 15:05:25
Source: user_input/follow_ups/202611.md - section 391
Summary: 建立共用预览交付标准，修正整集时间轴所用场剪辑版本

Auto-updated:
- .agents/references/project/preview_standard.md、AGENTS.md、workflow_catalog.json — 新增唯一共用标准与入口登记
- projects/ai_video_management/apps/ui/src/lib/episodePreview.ts、components/EpisodePreviewPage.tsx — 整集定位读取实际使用的场剪辑版本
- projects/ai_video_management/apps/ui/test/episode-preview.test.tsx、projects/ai_video_management/README.md — 回归覆盖与说明
- .agents/references/project/preview_standard.md、AGENTS.md、workflow_catalog.json — 新增唯一共用标准与入口登记
- projects/ai_video_management/apps/ui/src/lib/episodePreview.ts、components/EpisodePreviewPage.tsx — 整集定位读取实际使用的场剪辑版本
- projects/ai_video_management/apps/ui/test/episode-preview.test.tsx、projects/ai_video_management/README.md — 回归覆盖与说明

验证: 预览8项测试通过，tsc通过；全局Python缺fastapi，改用项目.venv后global_workflow 13通过1跳过；配置、skills、目录检查通过；API的8场版本已核对；浏览器host不可用，实际页面播放与点击未验证

No conflicts found in: （未单独核查）


## Follow-up 392 — 2026-11-21 15:53:12
Source: user_input/follow_ups/202611.md - section 392
Summary: 整集预览按剪辑事件排序与定位，重复shot独立跳转

Auto-updated:
- projects/ai_video_management/apps/ui/src/lib/episodePreview.ts — 按整集事件生成带入出时间的进度条，保留重排和重复shot
- projects/ai_video_management/apps/ui/src/components/EpisodePreviewPage.tsx — 点击事件的实际时间跳转，按区间高亮
- projects/ai_video_management/apps/ui/test/episode-preview.test.tsx、projects/ai_video_management/README.md — 新增重排/重复/叠化用例与说明

验证: 9项预览测试通过，tsc通过；浏览器工具无法识别URL而拦截电脑操作，页面实测未完成

No conflicts found in: （未单独核查）


## Follow-up 393 — 2026-11-22 13:46:28
Source: user_input/follow_ups/202611.md - section 393
Summary: 除Seedance视频外制作生成默认授权，并允许核实无产物后换新ID恢复

Auto-updated:
- AGENTS.md — 仅Seedance视频保留人点，其他制作生成默认授权
- CONVENTIONS.md — 新增长期制作授权、核实无产物后的新ID重试与audio_preview重试字段保留规则
- .agents/references/project/media_generation_service.md — 同步unknown恢复、默认授权和新ID重试边界

验证: workflow_catalog 292源编号连续；sync_agent_config与check_agent_skills通过；tools/tests/test_audio_preview.py 3项通过；t01中文l27新请求266691ff实际生成成功

No conflicts found in: 保留外部服务审计、商业条款、质量验收、发布规则及其他会话改动


## Follow-up 394 — 2026-11-22 16:24:33
Source: user_input/follow_ups/202611.md - section 394
Summary: 所有声音生成统一走media_generation_service

Auto-updated:
- AGENTS.md 与 CONVENTIONS.md — 所有配音、声样、克隆、环境音、音效、配乐、歌曲和音频预览统一经media_generation_service，禁止直连本地模型或供应商
- .agents/references/project/media_generation_service.md 与 ai_video_workflow.md — 统一服务入口及后端分工
- .agents/skills/ai-videos-pipeline/modules/sound.md 与 suno-music/SKILL.md — Suno调整为服务内音乐后端，不再作为独立默认入口
- edu_videos/README.md 与 .agents/references/project/paid_services.md — VoxCPM2明确为服务管理的可选后端，制作仓库仅保留HTTP客户端
- .agents\references\project\workflow_catalog.json 与 C;C:\Program Files\Git\workspace\media_generation_service\README.md — 工作流标题及服务说明同步

验证: check_agent_skills通过（9个skills）；sync_agent_config、workflow_catalog检查通过；test_global_workflow 13 passed、1 skipped。规则明确Suno负责音乐、VoxCPM2可预览、Seedance负责视频原声，并非所有音频固定同一模型
费用: 仅文档与检查 · 0积分

No conflicts found in: （未单独核查）


## Follow-up 396 — 2026-11-22 16:46:01
Source: user_input/follow_ups/202611.md - section 396
Summary: 禁止本地GPU和本地模型生成任何声音；当前活动GPU声音任务为0，共用规则与服务表已同步

Auto-updated:
- AGENTS.md — 所有声音包括预览仅经媒体服务非本地后端，禁止本地GPU/模型
- CONVENTIONS.md — 音频预览与全量声音规则去除本地VoxCPM2许可
- .agents/references/project/media_generation_service.md — 服务后端选择增加非本地硬约束
- .agents/references/project/paid_services.md — 本地TTS、音效与音乐模型统一标为不用
- .agents/skills/ai-videos-pipeline/modules/sound.md — 禁止本地生成工具与本地替代引擎
- .agents/skills/suno-music/SKILL.md — 同步任何声音不得用本地GPU/模型

验证: 项目venv运行test_global_workflow.py：13 passed、1 skipped；sync_agent_config/check_agent_skills/workflow_catalog通过；系统Python缺fastapi的首次收集失败已用正确venv复验

No conflicts found in: 只修改共用规则与商业服务表，未改其他会话产物，未生成声音或视频


## Follow-up 395 — 2026-11-22 16:39:14
Source: user_input/follow_ups/202611.md - section 395
Summary: 声音生成禁止本地GPU和本地模型

Auto-updated:
- AGENTS.md、CONVENTIONS.md、.agents/skills/ai-videos-pipeline/modules/sound.md、.agents/skills/suno-music/SKILL.md — 所有声音及预览统一服务且禁止本地GPU/模型
- .agents/references/project/media_generation_service.md、ai_video_workflow.md、paid_services.md、edu_videos/README.md — 本地语音模型不再用于新任务，历史音频可复用
- C:/workspace/media_generation_service/libs/common/settings.py、libs/application/queries/model__query.py、libs/infrastructure/writers/provider__writer.py、generation__writer.py — 本地语音模型下架并拦截
- C:/workspace/media_generation_service/tests/test_service.py 与 README.md — 禁用规则测试和说明
- .agents/references/project/workflow_catalog.json — 按工具要求整理目录编号

验证: GPU声音进程已停止，未发现遗留音频生成进程。媒体服务完整测试91项通过；API重启后目录无VoxCPM2/MOSS语音模型，实际provider请求返回禁用。check_agent_skills、sync_agent_config、workflow_catalog通过；test_global_workflow 13 passed、1 skipped
费用: 本地检查 · 0积分、未生成新音频

No conflicts found in: （未单独核查）


## Follow-up 397 — 2026-11-22 16:50:13
Source: user_input/follow_ups/202611.md - section 397
Summary: 清理剩余本地声音与替代后端旧路线

Auto-updated:
- tools/media_audio.py — 强制远程 voice_id，音色进入请求指纹并传入统一任务
- tools/audio_preview.py — 预览改用远程音色，删除本地声样转写/克隆编排
- tools/edu_video.py — 教学配音改用 voice_id 与统一客户端
- tools/jimeng_request.py — 即梦兼容层删除音乐、朗读和全能配音模式
- tools/media_client.py — 删除 voice_design 输出兼容映射
- tools/production_checklist.py — 删除本地声音型号分类残留
- tools/tests/test_audio_preview.py — 覆盖远程音色与旧清单拒绝
- tools/tests/test_media_audio.py — 覆盖音色指纹及模拟远程任务全链路
- tools/tests/test_agent_compat.py — MCP 只要求 media-generation，拒绝旧 Suno MCP
- edu_videos/_shared/voice.json — 频道音色迁移为远程 voice_id
- edu_videos/tansuo/_shared/cast/lin/voice.json — 林的中英文远程音色
- edu_videos/tansuo/_shared/cast/kai/voice.json — 凯的中英文远程音色
- edu_videos/tansuo/t01_inside_a_chip/storyboard/build_preview.py — 预览清单生成远程音色
- edu_videos/tansuo/t11_inside_an_artery/storyboard/build_preview.py — 双语预览生成远程音色
- edu_videos/redian_xiangying/t03_apec_trilateral/scenes/audio_manifest.py — 旁白预览使用 voice_id
- edu_videos/tansuo/t01_inside_a_chip/audio/preview_manifest.json — 当前中文清单迁移
- edu_videos/tansuo/t01_inside_a_chip/audio/preview_manifest.en.json — 当前英文清单迁移
- edu_videos/tansuo/t11_inside_an_artery/audio/preview_manifest.json — 当前中文清单迁移
- edu_videos/tansuo/t11_inside_an_artery/audio/preview_manifest.en.json — 当前英文清单迁移
- edu_videos/redian_xiangying/t03_apec_trilateral/scenes/audio_preview.zh.json — 当前中文清单迁移
- edu_videos/redian_xiangying/t03_apec_trilateral/scenes/audio_preview.en.json — 当前英文清单迁移
- .agents/skills/ai-videos-pipeline/modules/prompts-generate.md — 出片前预览改远程声音
- .agents/skills/ai-videos-pipeline/SKILL.md — 新音频统一 media-audio
- .agents/skills/ai-videos-char-assets/SKILL.md — 人物声样统一服务且禁用本地模型
- .agents/skills/ai-videos-pipeline/resources/assets.md — 独立声音资产统一服务
- .agents/references/project/ai_video_workflow_map.json — 工作流全景移除 Suno 专用路线
- .agents/references/project/workflow_catalog.json — 清除失效源并登记 media-audio 与统一客户端
- .agents/references/project/seedaudio.md — 删除供应商专用旧知识入口
- edu_videos/README.md — 教学配音和远程音色约定同步
- edu_videos/tansuo/README.md — 探索系列移除本地克隆安排
- edu_videos/ai_terms/t04_gradient_descent/README.md — 既有配音标为历史复用
- ai_videos/paihangbang/README.md — 新配乐使用统一服务当前非本地能力
- ai_videos/paihangbang/episodes/ep05_deadliest_viruses/_build/music_watch.py — 删除独立 Suno 守候脚本

验证: 63 项工具 Python 测试通过；工作流 13 passed/1 skipped；UI 7 项通过；前端 npm run build 通过；配置、技能、252 源目录与 git diff --check 通过；未触发收费生成

No conflicts found in: （未单独核查）


## Follow-up 399 — 2026-11-22 18:15:17
Source: user_input/follow_ups/202611.md - section 399
Summary: 正片声音参考只用主角自己视频声轨

Auto-updated:
- .agents/skills/ai-videos-pipeline/modules/prompts-rules.md 与 CONVENTIONS.md — 正片声样只取主角自己建立视频或提取声轨，preview音色不得作为reference
- edu_videos/tansuo/t11_inside_an_artery/storyboard/build_preview.py、native_audio_manifest.json 与 production_status.json — 绑定林、凯turntable视频来源及preview隔离

验证: 故事板与27镜双语Prompt重建、源映射检查通过；check_agent_skills、sync_agent_config、workflow_catalog通过；test_global_workflow 13 passed、1 skipped。出片清单仍有7项未完成，未提交正片
费用: 仅配置与检查 · 0积分

No conflicts found in: （未单独核查）


## Follow-up 398 — 2026-11-22 18:01:39
Source: user_input/follow_ups/202611.md - section 398
Summary: 系统修复流程legacy、音频复用与检查边界

Auto-updated:
- tools/workflow_catalog.py；tools/tests/test_workflow_catalog.py — 缺失/重复源检查与测试
- .agents/references/project/workflow_catalog.json — 删除 12 个失效源并整理为 240 源
- tools/media_audio.py；tools/audio_preview.py — 生成身份含模型/音色、请求记录、本地 ASR 选条与 force-qa 语义
- tools/tests/test_media_audio.py；tools/tests/test_audio_preview.py — 换模型、换音色、强制回听、最优候选和模型时长测试
- tools/image_engine.py；tools/gen_char_images.py；tools/gen_outfit_views.py；tools/gen_bg_images.py；tools/gen_bg_assets.py — 图片不换引擎及旧回退代码清理
- tools/tests/test_scene_image_policy.py — 删除旧 ElevenLabs 回退测试
- .agents/skills/ai-videos-pipeline/resources/assets.md；.agents/skills/codex-imagegen/SKILL.md；.agents/references/project/paid_services.md — 当前图片规则唯一化
- CONVENTIONS.md；.agents/skills/ai-videos-char-assets/SKILL.md；.agents/skills/ai-videos-pipeline/modules/prompts-generate.md — 声样按说话者上传、模型时长与出片规则同步
- AGENTS.md；.agents/references/project/media_generation_service.md；.agents/skills/media-audio/SKILL.md；.agents/skills/ai-videos-pipeline/modules/sound.md — 生成必经服务，检查可用任意 GPU/CPU/本地模型
- .agents/skills/ai-videos-pipeline/SKILL.md — 审查循环拆分、模块状态与历史标识说明
- .agents/references/project/ai_video_workflow.md — 当前源整理及人工关卡矩阵
- .agents/references/project/ai_video_workflow_map.json — 剪辑/声音状态更新为基础版
- README.md；projects/ai_video_management/README.md — 重复命令、失效链接和旧模块称呼清理
- projects/ai_video_management/apps/ui/src/components/ToolsPage.tsx；components/CreationStudio.tsx — 服务默认模型/音色与通用组件
- projects/ai_video_management/apps/ui/src/components/JimengStudio.tsx — 原供应商命名组件已迁移
- projects/ai_video_management/apps/ui/src/lib/toolWorkbench.ts；lib/workflowData.ts；src/api.ts — 通用类型、默认字段与模块状态
- projects/ai_video_management/apps/ui/test/tools-page.test.tsx；test/workflow-map.test.tsx — 服务目录 mock 与状态测试
- media_generation_service/README.md — 服务端当前边界与历史音频说明
- media_generation_service/libs/application/queries/model__query.py；tools/seedaudio_request.py — 删除本地声音模型目录
- media_generation_service/libs/infrastructure/writers/generation__writer.py；provider__writer.py；clients/jimeng_tool__client.py — 删除本地声音生成与 provider 路由，保留历史读取和 TripoSR
- media_generation_service/libs/common/settings.py；libs/infrastructure/readers/tool_catalog__reader.py — 删除本地声音注册和展示
- media_generation_service/tests/test_service.py；tests/test_workbench.py — 删除旧本地生成测试
- media_generation_service/tools/local_voice.py、local_voice_clone.py、local_sfx.py、local_music.py、edu_voxcpm.py；tools/tests/test_local_music.py — 删除 legacy 执行器与测试

验证: 74 项工具 Python 测试通过；工作流 13 passed/1 skipped；媒体服务 90 passed；前端 245/246 通过，唯一失败为未触碰的 ReviewNav ep02 展开用例；npm run build、配置/技能/240 源目录和 git diff --check 通过；未触发真实生成

No conflicts found in: （未单独核查）


## Follow-up 400 — 2026-11-22 18:49:41
Source: user_input/follow_ups/202611.md - section 400
Summary: 即梦默认与ElevenLabs审查后回退

Auto-updated:
- AGENTS.md；CONVENTIONS.md；.agents/references/project/media_generation_service.md；.agents/skills/media-audio/SKILL.md；.agents/skills/ai-videos-pipeline/modules/sound.md；.agents/references/project/ai_video_workflow.md — 即梦默认与仅审查打回后 ElevenLabs 回退
- projects/ai_video_management/README.md；.agents/references/project/paid_services.md — 工作台与音乐商用边界
- tools/media_audio.py；tools/audio_preview.py — 审查回退模型、独立 review_voice_id、请求与复用身份
- tools/tests/test_media_audio.py — 即梦默认及 ElevenLabs 审查回退模拟全链路
- edu_videos/_shared/voice.json；edu_videos/tansuo/_shared/cast/lin/voice.json；edu_videos/tansuo/_shared/cast/kai/voice.json — 配置 ElevenLabs 回退音色
- edu_videos/tansuo/t01_inside_a_chip/storyboard/build_preview.py；edu_videos/tansuo/t11_inside_an_artery/storyboard/build_preview.py；edu_videos/redian_xiangying/t03_apec_trilateral/scenes/audio_manifest.py — 清单生成携带回退音色
- edu_videos/tansuo/t01_inside_a_chip/audio/preview_manifest.json；preview_manifest.en.json；edu_videos/tansuo/t11_inside_an_artery/audio/preview_manifest.json；preview_manifest.en.json；edu_videos/redian_xiangying/t03_apec_trilateral/scenes/audio_preview.zh.json；audio_preview.en.json — 当前清单回退音色
- projects/ai_video_management/apps/ui/src/components/CreationStudio.tsx — 仅审查打回后允许 ElevenLabs
- projects/ai_video_management/apps/ui/test/tools-page.test.tsx — 默认即梦、回退开关及音色请求测试
- media_generation_service/libs/application/queries/model__query.py — seed_audio/jimeng_music 默认与 ElevenLabs 回退目录
- media_generation_service/libs/infrastructure/writers/generation__writer.py — Eleven Music 任务执行路由
- media_generation_service/tools/eleven_music.py — 音乐适配器、参数校验、审计及 film/TV 授权闸门
- media_generation_service/tools/tests/test_eleven_music.py；tests/test_service.py — 授权与默认/回退目录测试
- media_generation_service/README.md；.env.example — 回退规则与 ELEVEN_MUSIC_FILM_TV_AUTHORIZED 配置

验证: 15 项音频测试、93 项媒体服务测试、6 项工作台测试、工作流 13 passed/1 skipped 通过；前端构建及配置/技能/240 源/diff 检查通过；全部外部生成使用 mock，未触发收费调用

No conflicts found in: （未单独核查）


## Follow-up 401 — 2026-11-22 19:16:56
Source: user_input/follow_ups/202611.md - section 401
Summary: 审查循环默认max_loops=2，保留问题处理与收轮要求

Auto-updated:
- .agents/references/project/review_roster.json — 默认max_loops由3改为2并记录v8
- .agents/skills/ai-videos-pipeline/SKILL.md — 审查轮次默认最多2轮
- .agents/skills/ai-videos-pipeline/modules/prompts-generate.md — 最后一轮accept-fixes说明同步
- tools/review_run.py — fallback与说明默认最多2轮
- tools/tests/test_review_run.py — 第2轮阻断与accept-fixes测试同步

验证: test_loop与accept_fixes定向2项通过；完整审查测试其余55项此前通过，项目global_workflow 13 passed/1 skipped；check_agent_skills与workflow_catalog通过

No conflicts found in: 只改审查轮次和测试，不改既有历史审查单；本集r2按新规则收轮


## Follow-up 402 — 2026-11-22 20:13:07
Source: user_input/follow_ups/202611.md - section 402
Summary: 完整验证默认一次，后续由用户选择局部或完整验证

Auto-updated:
- .agents/references/project/ai_video_workflow.md — 新增同一制作轮次完整验证默认一次、后续由用户选择局部ready或完整重跑；CONVENTIONS.md — 加入口与唯一正文链接。局部只重验影响和依赖项，保留版本机检及既有授权。

验证: workflow_catalog 240源编号连续；sync_agent_config与9个skills检查通过；项目根.venv运行test_global_workflow.py为13 passed、1 skipped（Windows symlink）。
费用: 无外部生成或费用。

No conflicts found in: 未改动进行中的剧集条目或其他会话文件。


## Follow-up 403 — 2026-11-22 20:46:17
Source: user_input/follow_ups/202611.md - section 403
Summary: 接入 Agent 文字创作与检查工具、共享文档和工作流目录

Auto-updated:
- tools/media_agent.py — 新增带归属审计的Agent文本HTTP工具类与CLI
- tools/tests/test_media_agent.py — 五类任务契约、先审计、失败不重提测试
- AGENTS.md及媒体服务/即梦/收费服务说明 — 注册可发现入口和参数授权边界
- .agents/references/project/workflow_catalog.json及项目README — 登记制作工具与接入说明

验证: 工具相关测试16通过；全局工作流测试13通过1跳过；配置/skills/目录检查通过；只读HTTP目录实查通过并有本地审计；无生成提交
费用: 未提交真实文本或媒体生成；仅查询本机模型与技能目录

No conflicts found in: （未单独核查）


## Follow-up 404 — 2026-11-22 21:44:59
Source: user_input/follow_ups/202611.md - section 404
Summary: 中文Agent辅助工具纳入创作与validation共用流程

Auto-updated:
- .agents/references/project/media_generation_service.md — 中文Agent创作与validation辅助唯一规则：任务路由、zh-CN、逐项核证与选用、审查及调用边界
- .agents/references/project/ai_video_workflow.md、.agents/skills/ai-videos-pipeline/SKILL.md、edu_videos/README.md — 共用工作流、短剧与教学入口引用同一规则；未扩展至软件验证流程

验证: 三处文件引用与标题存在；workflow_catalog --fix变更0且--check为11组242源编号连续；sync配置一致；9 shared skills通过；项目venv test_global_workflow 13 passed/1 skipped；无API提交、无媒体生成

No conflicts found in: （未单独核查）


## Follow-up 405 — 2026-11-22 21:52:52
Source: user_input/follow_ups/202611.md - section 405
Summary: 同步Agent模型选择与质量优先默认值

Auto-updated:
- AGENTS.md及媒体服务说明、项目README — 默认Qwen3.8Max，parameters.language_model支持服务目录六模型

验证: 服务全量128测试通过；工作台11测试通过；同步配置/skills/目录检查通过；在线目录确认新默认已生效；未做新模型真实生成或收费验收
费用: 只读配置查询，无新文本或媒体生成

No conflicts found in: （未单独核查）


## Follow-up 406 — 2026-11-22 22:00:51
Source: user_input/follow_ups/202611.md - section 406
Summary: 开放双语Agent辅助并复测更新后的默认模型

Auto-updated:
- .agents/references/project/media_generation_service.md、ai_video_workflow.md、.agents/skills/ai-videos-pipeline/SKILL.md、edu_videos/README.md — 中英文均可用于生成准备和validation辅助；language按输出选择、模型读当前服务目录，保留独立审查与核证边界
- edu_videos/tansuo/t01_inside_a_chip/reviews/agent_model_retest/ — 当前模型目录、与前轮完全相同的7镜双语输入、事先封存对照及原任务回执/assessment.json；request_log.md记录提交与查询

验证: 目录当前默认qwen_3_8_max，实际请求回执一致，resolved_model仍未核实；300秒wait_deadline截断部分正文，unknown/structured=false，不能比较质量，未重提。三处引用有效；catalog fix0/check11组242源；sync一致、9skills；global_workflow13passed/1skipped
费用: f9ed7ffb-a9ac-4855-a49c-54eb3727141c · unknown，部分正文/300秒截止；账户观测delta0，不保证免费

No conflicts found in: （未单独核查）


## Follow-up 407 — 2026-11-22 22:02:15
Source: user_input/follow_ups/202611.md - section 407
Summary: 新增Agent文字测试工作台与带归属审计的代理接口

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/AgentTextStudio.tsx及CSS — 五任务模型参数表单、授权提交、稳定ID恢复与结果展示
- projects/ai_video_management/apps/api/routes/agent_text__route.py及应用命令 — 带归属校验和先审计的HTTP代理
- ToolsPage/toolWorkbench、共用说明与workflow_catalog — UI入口和新源码登记
- 组件、代理、Origin与浏览器测试 — mock提交和真实只读目录验收

验证: 相关UI组件11通过；后端/Origin/目录78通过1跳过；浏览器2通过；生产构建通过；在线页实查6模型与Qwen默认；全量前端249通过1失败，失败在未修改的review-run导航测试，单独复现；截图见.audit/ui/agent-text-live-ui.png
费用: 未提交真实生成；浏览器提交均mock，仅实际读取本机模型目录

No conflicts found in: （未单独核查）


## Follow-up 408 — 2026-11-22 22:22:52
Source: user_input/follow_ups/202611.md - section 408
Summary: Agent文本辅助效率小样与使用策略

Auto-updated:
- edu_videos/tansuo/t01_inside_a_chip/reviews/agent_efficiency_408/、request_log.md — 3次新提交的封存测试、请求/回执/局部核证和summary.json；2处植入矛盾+正确对照、两镜候选，未导入正式分镜
- C:/workspace/media_generation_service/tools/jimeng_http.py、tests/test_agent_stream.py、README.md — 保留15秒连接建立限制，SSE读超时改用剩余监听预算；本地真实HTTP延迟流回归；空闲核实后定向重启8771
- .agents/references/project/media_generation_service.md — 效率建议：先本地机检、小范围单目标、单候选/少量有证据问题、复用当前结果、保留默认模型与独立审查；附实测范围与限制

验证: 服务端129passed；Qwen prompt_check两处矛盾2/2且正确对照0误报，结构化完成约38.96秒；Pro两镜候选结构化完成约33.75秒，ID/4+6秒/无对白等机检符合，场景额外描述与输出偏长须收敛；首个Pro检查read_timeout未知不重提。sync一致、9skills、catalog11组251源且fix0、global_workflow13passed/1skipped
费用: 13203f98-c5c0-4e78-9846-7bf10929e16b unknown；b8ce35b0-be31-4aa9-91f1-3a5ac1cfe636和62424b1f-1a6b-49be-9dba-bbc4b51a4a02 completed；三次账户观测delta0，非永久免费保证

No conflicts found in: （未单独核查）


## Follow-up 409 — 2026-11-22 22:34:56
Source: user_input/follow_ups/202611.md - section 409
Summary: 外部文本辅助工具通用使用原则入流程

Auto-updated:
- CONVENTIONS.md — 外部文本工具使用原则唯一正文：按总工作收益决定调用，确定性/语义分工、明确目标、最小完整单元、输出约束、问题与修法分别核证、版本复用、同条件评估、失败分层与并行隔离
- .agents/references/project/media_generation_service.md — 移除固定镜数/条数与模型耗时的经验性正文，改引共用原则；具体实测保留历史记录链接
- .agents/references/project/ai_video_workflow.md、.agents/skills/ai-videos-pipeline/SKILL.md、edu_videos/README.md — 工作流、短剧与教学入口统一引用CONVENTIONS正文，保留媒体服务任务映射与既有审查

验证: 四处相对链接与标题均核对有效；workflow_catalog --fix变更0且--check为11组251源编号连续；sync配置一致；9shared skills通过；项目venv test_global_workflow 13passed/1skipped；本轮无API调用或媒体生成

No conflicts found in: （未单独核查）


## Follow-up 411 — 2026-11-22 23:07:14
Source: user_input/follow_ups/202611.md - section 411
Summary: 即梦原生Agent适配Claude Code及工具闭环验证

Auto-updated:
- C:/workspace/media_generation_service/apps/harness/main.py、libs/domain/entities/harness_message__entity.py、libs/application/commands/harness__command.py、libs/application/mappers/harness*、libs/infrastructure/writers/harness__writer.py — 独立本机Messages JSON动作桥接，文本/Read/Edit往返、schema与tool_choice校验、缓冲SSE、估算用量、结果复用及unknown冻结；不经五类业务任务
- C:/workspace/media_generation_service/tools/harness_smoke.py、tests/test_harness_bridge.py、tests/test_agent_stream.py、tools/jimeng_http.py、pyproject.toml — 隔离Claude Code smoke、已关闭socket缓冲读取修复、有界只读补收及回归；显式jsonschema依赖
- C:/workspace/media_generation_service/README.md、.agents/references/project/media_generation_service.md — 使用命令、独立8772入口、实际验收与限制；Claude仅本次用户明确指定harness，不恢复制作/QC配置
- C:/workspace/media_generation_service/.audit/service_requests/harness_bridge/acceptance.json及smoke/ — 原生client_function探针未成功、早期格式差异与socket失败保留；原会话只读补回；最终live Read/Edit/final字节及nonce验收通过

验证: Claude Code2.1.325真实mock闭环通过；最终即梦请求Doubao Pro三轮Read→Edit→最终回答全部通过，精确字节/回传ID/随机值匹配；服务138passed，制作workflow13passed/1skipped；sync一致、9skills、catalog11组251源且fix0。原生任意function调用仍未验证；角色为提示模拟、SSE缓冲、token估算、10000UTF16，未验收完整长程Claude Code替代
费用: 最终验收4441f3bb-39b3-5aea-8e83-a1051dd2ac84、7e84f536-8f8d-5635-a04d-6339beeec353、8e8cc46a-ea20-5148-b68b-e13551a0e5b0观测delta均0，约8–10秒/轮；非精确token账单或永久免费保证；早期完整/失败/只读补收另留原始回执

No conflicts found in: （未单独核查）


## Follow-up 412 — 2026-11-22 23:36:36
Source: user_input/follow_ups/202611.md - section 412
Summary: review_run支持同镜多片段审查材料

Auto-updated:
- tools/review_run.py — 同镜多片段分别生成审查规格；接口帧精确寻址并在末帧后空输出时向前重试
- tools/tests/test_review_run.py — 覆盖同镜多片段、精确寻址与末帧重试

验证: python -m pytest tools/tests/test_review_run.py -q：37 passed；v2场剪辑与整集复核单均成功绑定实际精剪

No conflicts found in: （未单独核查）


## Follow-up 413 — 2026-11-23 21:17:06
Source: user_input/follow_ups/202611.md - section 413
Summary: 补齐独立 Claude Code 即梦启动器并验证本地网关；不改变普通 Claude 登录。

Auto-updated:
- 媒体服务新增 tools/harness_cli.py、claude-jimeng.cmd、tests/test_harness_cli.py 并更新 README。独立网关、临时认证、当前默认 Qwen3.8Max、预算10次、保留工具权限与机器管理策略；不改变普通Claude订阅配置。

验证: 完整测试139 passed；交互参数修复后启动器测试1 passed。新启动器真实调用退出0，返回JIMENG_HARNESS_OK；请求16ed56b0-420c-5285-969c-561074255646，CLI审计64e1ff0d-1bec-4317-9626-f0e0d343050e。交互启动已到工作区信任确认，保留给用户选择，不代替用户信任。配置/skills/catalog检查通过。
费用: 真实即梦文字调用1次；CLI token和美元为估算，不代表账单。

No conflicts found in: 保留其他会话改动；未恢复制作/QC的Claude入口。


## Follow-up 414 — 2026-11-23 21:36:31
Source: user_input/follow_ups/202611.md - section 414
Summary: 删除五类即梦Agent文字任务、原生Agent及harness入口，移除管理UI与流程引用，保留历史审计和媒体生成。

Auto-updated:
- 移除五类即梦Agent文字API/模型/目录与账户辅助接口、CLI/MCP/SDK、原生Agent提交/SSE、Claude Code harness及启动器；删除管理后台Agent文字路由和工作台页，重建前端。更新AGENTS/CONVENTIONS、制作skill、教学入口、媒体服务说明、ai_video_management README及工作流目录（242源）。当前Kimi/Codex处理文字创作与检查，现有独立审查不变。历史任务与审计保留；被移除文件已归档至两仓库.audit/retired_agent_414。

验证: 媒体服务91 passed；管理后台工作流及写来源保护63 passed、1 skipped；前端相关8 passed、build成功。四项共用检查执行。无活动生成任务后仅重启两实例；实测旧Agent辅助路由与管理代理路由404、文字模型缺席，其余12媒体模型可用状态与变更前完全一致。未提交任何外部生成请求。
费用: 本次只做本地修改、测试与本机HTTP查询，无即梦生成调用。

No conflicts found in: 保留其他会话工作区改动、历史审计及图片/视频/声音功能；未改全局Claude配置。


## Follow-up 410 — 2026-11-22 22:47:41
Source: user_input/follow_ups/202611.md - section 410
Summary: 修复 t03 参考视频缺失与画面清晰度

Auto-updated:
- edu_videos/redian_xiangying/t03_apec_trilateral/scenes/media.py — 真实视频改1080p、逐句节选、完整画面与俄欧信息卡
- edu_videos/redian_xiangying/t03_apec_trilateral/media_ledger.json — 更新1080p源、哈希和使用区间
- edu_videos/redian_xiangying/t03_apec_trilateral/scenes/visual_plan.json — 每版35单元、14个真实视频单元
- edu_videos/redian_xiangying/t03_apec_trilateral/final — 双语最终候选成片
- edu_videos/redian_xiangying/t03_apec_trilateral/reviews/cut_r5 — 独立审查、定点复核与最终交付复核
- edu_videos/redian_xiangying/t03_apec_trilateral/reviews/final_media_qa.json — 当前成片哈希、完整解码与动态验收
- edu_videos/redian_xiangying/t03_apec_trilateral/reviews/preview_browser_qa.json — 当前preview播放与跳转验收
- edu_videos/redian_xiangying/t03_apec_trilateral/production_status.json — 当前v3状态
- edu_videos/redian_xiangying/README.md — t03当前版本记录

验证: 中文295.533秒、英文304.933秒，SHA分别bcb0fbd9ba5e495ad81536cfe8818b3b0440288bd77b4f510d268d13f4dc2041、0a322540bffebdadf355a1998e7bb384af6fc4e7e098755016e8f72441d36c8b；双语完整解码，14个真实视频单元动态通过；程序必改0，独立交付复核必改0，preview实际播放/拖动/分段/卡片跳转通过；英文无远程ASR。相关测试66 passed。

No conflicts found in: （未单独核查）


## Follow-up 415 — 2026-11-25 08:01:02
Source: user_input/follow_ups/202611.md - section 415
Summary: 交付 t32 整集 Web 预览并实测媒体与时间轴。

Auto-updated:
- edu_videos/ai_terms/t32_knowledge_distillation/preview.json — 接入精剪 v1 状态、48 段审查结论与审查边界
- edu_videos/ai_terms/t32_knowledge_distillation/preview.en.json — 同步英文预览版本与审查信息
- .audit/adhoc_agents/2026-11-25/t32_web_preview.cjs — 真实 Chrome 整集预览与跳转验收脚本
- .audit/adhoc_agents/2026-11-25/t32_web_preview.json — 双语媒体、首中段、转场和结尾实测结果

验证: 本机 Chrome 实测 http://127.0.0.1:5174/episode-preview?path=edu_videos%2Fai_terms%2Ft32_knowledge_distillation ：默认加载中文整集 287.7 秒、1920×1080；48 段 timeline 点击 l01/l28/l32/l48 时间和高亮一致；章节转场与英文 284.933333 秒整集均正常；无意外 HTTP 错误；页面截图已看图。远程 ASR 与真人理解测验仍未做，正片未重新渲染。

No conflicts found in: （未单独核查）


## Follow-up 416 — 2026-11-28 10:05:33
Source: user_input/follow_ups/202611.md - section 416
Summary: 教学整集预览与左侧导航统一场镜层级标签

Auto-updated:
- projects/ai_video_management/apps/ui/src/{components/EpisodeFilmPreview.tsx,components/EpisodePreviewPage.css,lib/episodePreview.ts,lib/globalWorkflow.ts} — 播放器下Scene与st双层标签、当前镜和卡片逻辑标签；scene/shot参数定位与语言切换保留选择；左侧仅选中对应镜头
- projects/ai_video_management/libs/infrastructure/readers/{edu_film_tree__reader.py,tree__reader.py} — 根据当前preview生成Scene和场内st目录，关联实际首帧、提示词与双语原生片段；素材链接遵守公开目录与扩展名限制
- projects/ai_video_management/tests/test_tree_edu_videos.py；projects/ai_video_management/apps/ui/test/film-scene-shot-navigation.test.tsx — 验证非连续素材号映射、场内编号、深链接跳转、语言选择、导航高亮与素材边界
- projects/ai_video_management/README.md；specs/development/ai_video_management/final_specs/spec.md — 记录场镜导航契约，保留生产文件路径与编号
- .audit/adhoc_agents/2026-11-28/edu-scene-shot-navigation416/live_api.json — 重启服务后8场27镜实际API和V06对应Scene2 st2链接证据

验证: 后端教学树及基础导航24通过，工作流13通过1因Windows符号链接创建不可用跳过；前端场镜导航/音频故事板/预览17通过，导航匹配6通过，共60通过1跳过；TypeScript与Vite构建通过（既有大包提示）；真实API返回8场27镜和镜头素材，目标页200、Vite当前源码可访问；浏览器宿主不可用，原生Chrome实测输入被当前用户活动阻拦，未完成浏览器点击验收；已重启本机5174/8766服务

No conflicts found in: （未单独核查）


## Follow-up 417 — 2026-11-28 10:24:54
Source: user_input/follow_ups/202611.md - section 417
Summary: 移除制作仓库media-audio技能，统一调度独立媒体服务

Auto-updated:
- .agents/skills/media-audio/SKILL.md：删除；人物资产、pipeline及教学入口改为直接调度media_generation_service；服务边界说明与workflow_catalog同步

验证: 8个共用技能通过；MCP配置一致；工作流目录241源编号连续；活跃规则无media-audio引用

No conflicts found in: 保留其他会话已有改动；未更改声音生成后端或血脂媒体


## Follow-up 418 — 2026-11-28 11:33:37
Source: user_input/follow_ups/202611.md - section 418
Summary: 新增热点追踪日期与三模块文件树，沿用现有侧栏与文件/预览路由。

Auto-updated:
- projects/ai_video_management/libs/common/hotspot_tracking.py；libs/infrastructure/readers/hotspot_tree__reader.py；libs/infrastructure/readers/tree__reader.py — 配置启用的教学系列按日期/模块投影；真实research独立批次可读；旧期按映射归组且原URL保持
- projects/ai_video_management/tests/test_hotspot_tree.py；apps/ui/test/hotspot-navigation.test.tsx — 覆盖research-only、同日多批、日期排序、模块隔离、原始文件/预览路由、缺日期、安全边界和侧栏深链接展开/折叠
- projects/ai_video_management/README.md；specs/development/ai_video_management/final_specs/spec.md — 追加日期模块导航合同；.agents/references/project/workflow_catalog.json登记新源
- projects/ai_video_management/logs/start.pids — 核实原后端34596后仅重启该进程树，frontend不动；新launcher3416，server27768，运行日志backend.hotspot.*.log

验证: 后端test_hotspot_tree+test_tree_edu_videos：9 passed；test_global_workflow：13 passed/1环境skip；UI热点导航及场镜导航：4 passed；3份Python语法编译通过；live /api/tree?lazy=1核实两日期及3模块、APEC期归位，原dossier/preview文件接口200；diff检查通过。浏览器host unavailable，未做目视验收，用实时接口和组件交互测试核对；未搬迁媒体或执行研究。

No conflicts found in: （未单独核查）


## Follow-up 419 — 2026-11-28 12:51:13
Source: user_input/follow_ups/202611.md - section 419
Summary: 热点扫描导航与测试改为每日唯一报告直接位于模块1下。

Auto-updated:
- Daily report fixture/spec and navigation checks use stable direct module1 report path; second same-date write overwrites one visible result.
- Daily Research fixture/spec uses stable direct module1 report; repeated same-date writes expose one result; module2 physical topic folder has independent file paths.

验证: Current global-workflow+hotspot-tree19passed1skip; UI hotspot+scene/shot4passed; live dated tree has module1one result,module2t04folder,module3empty.
费用: No paid calls

No conflicts found in: Legacy episode paths and previews retained

## Follow-up 420 — 2026-11-28 13:05:16
Source: user_input/follow_ups/202611.md - section 420
Summary: Research review uses explicit file SHA bindings without a drama layout.

Auto-updated:
- Added explicit file SHA validation for hotspot_research review manifests, avoiding drama filming.json assumptions; added changed/deleted source regression check. Uses existing single independent reviewer and native qc_review handoff.

验证: tools/tests/test_qc_review_run.py:13passed; native research task prepared with59actualfileSHA; no author tick.
费用: No paid calls

No conflicts found in: Scoped branch in stale_files; existing edu_lines/drama review behavior retained


## Follow-up 421 — 2026-11-28 13:49:48
Source: user_input/follow_ups/202611.md - section 421
Summary: 图片预览增加背景切换，透明白字图可读。

Auto-updated:
- Reader.tsx及styles.css增加图片预览浅色/深色背景切换、aria-pressed状态；透明图本身背景设为透明，保留原媒体URL/像素。README和final_specs/spec.md记录行为。

验证: 新增image-preview-background.test.tsx及热点导航2项通过；npm run build成功；隔离Chrome实际M08深浅切换与像素SHA不变，白字可辨，补验截图由同一独立审稿人核对。
费用: 无收费调用

No conflicts found in: 保留其他会话改动；视频和PDF分支未改。


## Follow-up 422 — 2026-11-28 14:37:32
Source: user_input/follow_ups/202611.md - section 422
Summary: 热点导航内部资料目录置后并明确标记

Auto-updated:
- 热点导航将下划线内部目录排到读者页及素材之后，并统一显示内部资料无需阅读；新增次日结构在完整及lazy模式的回归，独立媒体navigation_href保持。README同步读者优先规则。

验证: test_hotspot_tree与test_global_workflow合计21通过1跳过；实际系列读取器输出模块1 report+_internal、模块2四精华+assets+_internal。真实系列树隔离浏览器6页和11媒体逐项点击加载通过，文件/媒体API实时；全库树加载性能未复验。
费用: 无付费调用。

No conflicts found in: 仅改热点读取器展示顺序/标签、专项测试与README；其他系列、旧期媒体URL不变。


## Follow-up 423 — 2026-11-28 16:00:58
Source: user_input/follow_ups/202611.md - section 423
Summary: 支持日期模块3音频/成片预览；兼容工具数据在内部导航分组，保留真实源路径

Auto-updated:
- 补齐日期模块3预览路径解析和有效日期校验；模块3机器资料归入内部导航，保留真实路径；本机8767实例使用当前构建提供试听交付。

验证: 预览/场镜界面13项、目录9项测试通过；前端构建通过；8767真实页面和中英媒体可播放，20项浏览器检查通过。全库导航加载性能未专门验证。
费用: 本修复无生成请求；构建有既有大bundle提示。

No conflicts found in: 仅局部路径解析、热点目录呈现及对应测试；保留其余会话工作。


## Follow-up 424 — 2026-11-28 17:12:31
Source: user_input/follow_ups/202611.md - section 424
Summary: 教学导航支持课程表中的无编号主题链接

Auto-updated:
- projects/ai_video_management/libs/infrastructure/readers/tree__reader.py — 无分季课程表支持首列同目录Markdown主题链接，直接以标题展示，不加课次或制作状态
- projects/ai_video_management/tests/test_tree_edu_videos.py — 增加独立主题标题、文件路径及越界、外链、缺失目标过滤测试；保留其他会话场镜测试
- projects/ai_video_management/README.md、specs/development/ai_video_management/final_specs/spec.md — 登记主题链接格式与保留分季行为
- projects/ai_video_management/logs/start.pids、logs/backend.scd-topics424.stdout.log、logs/backend.scd-topics424.stderr.log — 确认原后端为no-reload，仅更新后端进程27768，新启动器41028；保留前端28324与原启动参数

验证: 项目虚拟环境运行test_tree_edu_videos.py及test_sandbox_ai_videos_only.py共9 passed；系统Python缺FastAPI的收集错误已通过使用项目环境解决。实时GET /api/tree?lazy=1确认两个主题及无季、无集数标签（21.6秒），两篇/api/file均200；git diff --check通过；sync_agent_config、check_agent_skills、workflow_catalog检查通过，未覆盖已有工作区改动。

No conflicts found in: （未单独核查）


## Follow-up 425 — 2026-11-28 18:18:04
Source: user_input/follow_ups/202611.md - section 425
Summary: 无编号教学主题接入实际制作目录、故事板与预览

Auto-updated:
- projects/ai_video_management/libs/infrastructure/readers/tree__reader.py
- projects/ai_video_management/tests/test_tree_edu_videos.py
- projects/ai_video_management/README.md
- specs/development/ai_video_management/final_specs/spec.md

验证: 7 scoped tree tests passed. Scoped API restart retained frontend PID 28324. Live /api/tree confirms one quant-topic node, exact title, one storyboard entry and document fallback URL.

No conflicts found in: Preserved existing workspace edits and other series navigation. No media-generation or publisher service changes.


## Follow-up 426 — 2026-11-28 19:57:40
Source: user_input/follow_ups/202611.md - section 426
Summary: 修复血脂中文v4预览在用户页面报双文件缺失的问题，定位真实加载失败并验证当前整集入口，不修改媒体。

Auto-updated:
- 定位前端代理日志EADDRINUSE/ETIMEDOUT，确认preview.json及v4成片存在；经427重启管理前后端后恢复，未修改应用源码。

验证: 重启后5174目录API与preview文件API返回200有效JSON，整集媒体已有206请求；浏览器自动化未做，连接问题按运行证据记录。
费用: 0

No conflicts found in: 仅重启用户授权的管理前后端并记录运行证据，保留工作区所有其他改动。


## Follow-up 427 — 2026-11-28 20:05:19
Source: user_input/follow_ups/202611.md - section 427
Summary: 检查并重启管理前后端，恢复目录API和血脂中文v4预览读取；保留工作区改动，不重生成媒体。

Auto-updated:
- 使用start.ps1 -NoReload重启backend与frontend，后台隐藏启动；保存前端错误日志与重启后verification.json。用户授权结束openweb.exe PID43044时它已退出，未声称成功杀进程。

验证: 后端8766与前端5174目录API均200，分别约7秒；preview API 200且含v4 video。连接总数由15534降至327的现场观察。未改媒体、源码或其他服务。
费用: 0

No conflicts found in: 仅重启用户授权的管理前后端并记录运行证据，保留工作区所有其他改动。


## Follow-up 428 — 2026-11-28 22:16:01
Source: user_input/follow_ups/202611.md - section 428
Summary: 修复单集预览对本期previews子目录试听/试片入口的路径校验，保留原集归属和成片场镜进度条，验证音乐候选及原确认版路径。

Auto-updated:
- 支持合法集/教学期下单层previews版本子目录，修复音乐试听链接被路径校验拒绝；保留根目录、日期教学期与非法路径约束，补回归测试和预览标准。

验证: 14项前端测试通过；tsc/Vite构建通过；实际Chrome AX显示音乐试听页标题、7章31段及场镜控件；媒体206和video/mp4核对。浏览器输入因geometry/windowactivation不可用，实际播放和点击未验，AX媒体错误状态如实记录在.audit/adhoc_agents/2026-11-28/preview428/verification.json。
费用: 无收费调用、无媒体重出。

No conflicts found in: 只追加试听路径支持，保留其他会话已有日期路径等改动；原确认版与媒体内容未改。


## Follow-up 429 — 2026-11-29 10:20:45
Source: user_input/follow_ups/202611.md - section 429
Summary: 配合热点三审190修复整期预览播放器的横竖画幅适配。

Auto-updated:
- 整期预览主播放器改按实际横竖比例等比居中，max-height72vh；更新README并重建UI。

验证: episode-preview11项测试与UI build通过；真实中文1080x1920播放器405x720、英文1920x1080播放器1116x627.75；场镜跳转/高亮、播放推进和430宽移动端无溢出通过。全局工作流测试12通过1跳过1失败，失败为当前其他data_history系列README未登记引用，未改其他系列正文。

No conflicts found in: 只局部修改播放器CSS规则及相关说明，保留该CSS已有他会话改动。


## Follow-up 430 — 2026-11-29 12:08:15
Source: user_input/follow_ups/202611.md - section 430
Summary: 新增只读/publish?path=作品目录，读取作品手动发布资料包，展示视频与双封面下载、可复制标题/简介/话题/声明/来源和发布设置；不调用平台发布。

Auto-updated:
- apps/ui/src/components/PublishKitPage.tsx、PublishKitPage.css；apps/ui/src/App.tsx；apps/ui/test/publish-kit.test.tsx；README.md。

验证: 新增/publish只读作品资料页，按path读取publishing/manual/package.json，显示定版视频、4:3/3:4封面预览下载，复制标题/完整简介/话题/章节，UTF8TXT下载、声明与手动步骤、参考来源。缺少任一封面比例明确报错，页面不依赖发布服务连接，不调用平台或执行POST。2个新组件测试及3个旧publisher回归通过，tsc与vite生产构建通过；静态资源与本地服务实际可访问，未操作用户电脑进行页面交互验收。保留全部其他会话改动。
费用: 无平台写入或新增服务费用。

No conflicts found in: 保留其他会话及用户改动；原最终视频、英文和平台任务不改；未点击发布。


## Follow-up 431 — 2026-11-29 12:27:11
Source: user_input/follow_ups/202611.md - section 431
Summary: 为当前热点抖音发布资料页增加可选状态/视频标签并修复竖屏预览。

Auto-updated:
- 手动发布资料页增加可选状态/视频标签，避免资料草稿被硬编码称为已定版；播放器按实际画幅等比居中，默认兼容旧资料包；更新README。

验证: publish-kit3测试与UI build通过；真实页面2封面/视频下载和SHA、复制、9:16比例及手机无溢出通过，无平台写请求；全局工作流测试12通过1跳过1失败，失败仍为其他data_history系列README未登记引用。

No conflicts found in: 只改现有发布组件相关字段/CSS和测试，保留原手动发布功能及其他会话新增内容。


## Follow-up 432 — 2026-11-29 12:33:31
Source: user_input/follow_ups/202611.md - section 432
Summary: 补齐Codex图像HTTP兼容CLI的制作侧前置审计，测试不实际调用生成。

Auto-updated:
- codex_image兼容CLI按out归属先写制作侧RequestLog，完整prompt/参考/argv落盘后才联系HTTP媒体服务；更新唯一付费服务说明。现有两张封面保留真实回执与日志缺口，不补造历史。

验证: 新前置审计2项测试及RequestLog回归合计23通过，全为模拟网络无新增生成。验证日志先于网络、审计不可写则不触网。目录fix0变更；全局工作流测试已有其他data_history引用缺口未改。

No conflicts found in: 保留HTTP边界，不导入服务端实现；仅补齐CLI外层日志，不重提已完成图像任务。


## Follow-up 433 — 2026-11-29 18:30:42
Source: user_input/follow_ups/202611.md - section 433
Summary: 全仓读者优先目录与 Git 文件数量整理

Auto-updated:
- AGENTS.md / CONVENTIONS.md / README.md — 新增读者优先、_internal、归档与 Git 卫生规则
- .gitignore — 请求审计、_build、缓存、几何/媒体二进制、PID 与临时文件不再跟踪；本机原件保留
- ai_videos/**/_internal / edu_videos/**/_internal — 307 轮审稿迁移，136 个旧轮次合并 6708 文件；51 份请求日志迁移并保留本机
- tools/internal_archive.py — 路径+SHA JSONL 归档、校验与恢复
- tools/media_audio.py / tools/edu_review.py — 2492 份逐句记录合成 25 份 records.json，续跑和质检读新入口
- tools/review_run.py / tools/edu_native_review.py / tools/edu_native_assemble.py / tools/edu_audio_repair.py — 新审查路径、旧路径解析与真实续跑兼容
- projects/ai_video_management — 普通树、热点和教学导航统一内部资料分组；审查与请求日志读取新路径

验证: 136 个归档共 6708 文件 SHA 全过；真实仓库索引 42 份当前审查单和 32 份短剧请求日志；普通导航外层机器文件为 0；tracked ignored 为 0；workflow/config/skills 检查通过

No conflicts found in: （未单独核查）


## Follow-up 434 — 2026-11-29 23:40:27
Source: user_input/follow_ups/202611.md - section 434
Summary: 第二轮内部文件整理与读取兼容

Auto-updated:
- 34 轮关闭审稿各合并为 archive.jsonl（保留 checklist/roster），7495 个文件可经 QC/UI 读取或原位更新；5202 条资产链接合并为每剧 asset_links.json，有效目标预览与失效记录读取兼容；4 个 OBSOLETE 旧剧共 523 个跟踪文件退出 Git并完整保留在 archive/obsolete_ai_videos；AGENTS/CONVENTIONS 已写后续规则。

验证: 审稿/归档 42 项通过；管理端树、文件、审查与导入相关 89 项通过；真实 API 验证 34 轮归档、报告字节数、热点深层目录、有效媒体与失效链接；全树 5198 条可见链接及 4 条隐藏旧链接完整。工具其余测试 376 项通过，8 项失败为缺少 soundfile 或既有 production_checklist 临时目录问题；Ruff 未安装。配置、skills、workflow catalog 与本次 diff check 通过。

No conflicts found in: 未改活跃 workflow/story/prompts/blocks；未覆盖其他会话修改；迁移审计在 .audit/repo_layout/。


## Follow-up 435 — 2026-12-01 12:21:55
Source: user_input/follow_ups/202612.md - section 435
Summary: EpisodeFilmPreview.seek以条目起点查当前段；章起点早于首item约0.35秒时写入上一章scene/shot并触发二次回跳。需保持时间、URL和高亮一致，补回归测试并实测中英预览。

Auto-updated:
- 修复EpisodeFilmPreview章节按钮在章起点与首item存在间隙时误跳上一章：章节直接定位本章首个实际片段，URL、时间和高亮一致；新增间隙回归测试。交付神舟二十三号中英Preview URL，并同步本期预览验证记录。

验证: 修复前回归失败、修复后film-scene-shot-navigation 4/4通过；UI build通过；全量Vitest 262/263通过，唯一失败为既有review-run测试找不到ep02，与本次组件无关且未改。本机Chrome实测5174中文84秒、英文89秒、1080x1920正确加载，Scene 1/4/7跳转高亮及ended通过，无媒体HTTP错误；出片清单、delivery闸门和程序必改0复验通过。
费用: 无新增媒体生成费用

No conflicts found in: （未单独核查）


## Follow-up 436 — 2026-12-03 20:28:21
Source: user_input/follow_ups/202612.md - section 436
Summary: t21重出Scene3 Shot1（V06），以林的三视图及已通过人物镜恢复同一颈后低发髻，仅局部更新静帧音画预览

Auto-updated:
- edu_videos/tansuo/t21_h_pylori/storyboard/keyframes/V06_v2_1672.png — Scene3 st1重出并规范化为1672×941，恢复林的颈后低发髻
- edu_videos/tansuo/t21_h_pylori/reviews/revision436 — 当前图独立审查及仅V06变更范围证据
- edu_videos/tansuo/t21_h_pylori/previews/storyboard-av-v5 — 双语音画预览、浏览器截图与验证汇总
- edu_videos/tansuo/t21_h_pylori/storyboard/build_av_preview.py — v5合成与关键帧尺寸一致性预检
- edu_videos/tansuo/t21_h_pylori/production_status.json；edu_videos/tansuo/README.md — 当前版本与预览指针

验证: 独立审稿人对原图和规范化当前图均pass；双语edu_web check通过；中文352秒8448帧、英文385秒9240帧，最大帧间隔均0.041667秒；完整解码、HTTP 200/206、Chrome播放和Scene3 st1点击跳转通过；片尾各8秒max_volume=-91dB；其余27镜及全部音频源不变；远程ASR未做，真人听审仍待用户
费用: Codex图片1次，request_log 6fbece3bf3f749358615ec235ed39467，费用未知；配音/音乐/Seedance新增0次

No conflicts found in: 只更新t21 V06及v5预览；v3/v4保留，未处理其他会话改动


## Follow-up 438 — 2026-12-03 21:42:36
Source: user_input/follow_ups/202612.md - section 438
Summary: 删除 agent-team 及活跃入口，记录目标与证据驱动的方法选择原则

Auto-updated:
- 删除 agent-team 四份技能源，保留已校验本机退役备份
- 按目标与证据选择方法的原则写入共用约定；清理入口、重建提示、工作流登记与相关测试

验证: 受影响测试纳入 159 passed / 2 skipped；sync_agent_config --check、8 项技能检查、工作流 11 组 256 源编号覆盖检查通过

No conflicts found in: 保留 AGENTS、CONVENTIONS、workflow_catalog 的既有其他会话改动；未删除其他技能或历史审计


## Follow-up 439 — 2026-12-03 22:37:27
Source: user_input/follow_ups/202612.md - section 439
Summary: 定位并优化管理 UI 首屏和视频预览加载耗时

Auto-updated:
- 前端路由分包与模型查看器按需加载；教学成片清单直读、共享镜组和审片请求合并；热点与镜头目录懒加载、导航树并发请求合并、树 JSON 直接响应、资产路径计算优化；保留内部资料投影；启动脚本补齐共享工具包搜索路径。README 与 spec 同步。
- 路由分包及模型查看器按需加载；教学成片直读清单；共享镜组/审片请求合并；热点与镜头目录按需展开；导航树并发请求合并、直接 JSON 响应；资产路径计算优化；保留内部投影；启动脚本补齐工具包搜索路径；README/spec 同步。

验证: 前端全量 50 文件 265 项通过，最终构建通过；相关树与资产链接回归55项通过，新增镜头懒加载后该文件7项通过，另有媒体/沙箱等36项通过。导航独立HTTP原10.806秒/8076847字节，当前3.901及3.917秒/1923174字节；浏览器播放器656ms、视频元数据674ms，播放跳转通过、无页面运行错误、每页仅一次树请求，无scene-cuts及model-viewer请求。带媒体的浏览器侧栏等待有波动（复测约5.5秒，另一次26.9秒），不宣称所有冷启动稳定达标。Range206正常。审计 .audit/ui_performance_439；配置、skills、目录检查通过，其他会话历史待补保留。

No conflicts found in: 保留原有工作区改动，不调用生成服务，不修改媒体与创作内容。


## Follow-up 437 — 2026-12-03 21:26:38
Source: user_input/follow_ups/202612.md - section 437
Summary: t21按v5制作28镜双语720p原生动态正片，完成出片清单、代表镜头、全镜生成、剪辑审查和预览URL

Auto-updated:
- edu_videos/tansuo/t21_h_pylori/production_run.json — 28镜56段全部完成，单进程断点续跑与上传失败恢复
- edu_videos/tansuo/t21_h_pylori/renders/exports/native720p — 双语best-effort动态草稿、字幕、纲要、配乐与片尾静音
- edu_videos/tansuo/t21_h_pylori/previews/native_zh；previews/native_en — 整期预览、preview.en.json入口及验证
- edu_videos/tansuo/t21_h_pylori/_internal/reviews — 双语ASR、独立视觉复核及版本证据

验证: 56/56段完成；中文353.733秒、英文386.784秒，均1280×720；双语完整解码、HTTP 200/206、Chrome播放、Scene3 st1与Scene7跳转通过；片尾约-90.3dB静音；最终ASR完成，独立抽帧视觉pass并继承静音版SHA；21项工具测试通过。幽门螺杆菌发音及V02电子纹理待修，音频听感未标为通过，未锁片
费用: Seedance全部56段及恢复合计14740积分；无新增音乐生成

No conflicts found in: 仅t21本期与共用原生工具；未处理其他会话改动


## Follow-up 440 — 2026-12-03 22:39:18
Source: user_input/follow_ups/202612.md - section 440
Summary: 用户要求跳过试片听感放行，保留幽门螺杆菌发音问题，生成全部56段并做best-effort剪辑，之后按用户清单统一修

Auto-updated:
- edu_videos/tansuo/t21_h_pylori/native_generation_override.json — 用户授权的仅生成best-effort草稿放行，保留发音问题，不冒充QC通过
- tools/edu_native_review.py；tools/tests — 绑定用户原话和试片指纹的放行及21项测试
- edu_videos/tansuo/t21_h_pylori/renders/exports/native720p — 完成用户要求的best-effort双语剪辑
- edu_videos/tansuo/t21_h_pylori/production_status.json；previews — 当前交付状态、URL与验证汇总

验证: 用户指定的先全生成后剪辑已交付；最终双语HTTP/浏览器/跳转/解码通过，片尾显式静音约-90.3dB；独立视觉通过；发音问题保留待用户统一修，未锁片
费用: 与437同一批任务合计14740积分，不重复计费

No conflicts found in: 仅t21及必要的原生审查工具，旧检查与失败回执保留


## Follow-up 441 — 2026-12-04 12:21:48
Source: user_input/follow_ups/202612.md - section 441
Summary: 修正t21预览错误时长与旧文件指针，修复已知发音和画面问题，完成最终剪辑、审查和正式URL交付

Auto-updated:
- edu_videos/tansuo/t21_h_pylori/renders/exports/final720p/t21_h_pylori.final720p.mp4 — 中文最终剪辑353.78秒，SHA256 65a31ad828a074ec944d2059e628d2c3a9bbc7194a9337e756fed8f132767752
- edu_videos/tansuo/t21_h_pylori/renders/exports/final720p/t21_h_pylori.en.final720p.mp4 — 英文最终剪辑386.784秒，SHA256 ac00356fcd268afeff1275c380d923b295da58b3f6527682a04358bef292cc79
- edu_videos/tansuo/t21_h_pylori/previews/native_zh与native_en — 修正699.392秒错误元数据及旧文件指针，最终页显示5:54/6:27、28段通过、最终剪辑版
- edu_videos/tansuo/t21_h_pylori/production_run.json及production_run.backups — V02局部重出与V02/V05/V24本地视觉修复全记录
- edu_videos/tansuo/t21_h_pylori/production_timeline.json与production_timeline.en.json — 固定角色配音实际时间、最终文件指纹、片源审查包及片尾静音证据
- edu_videos/tansuo/t21_h_pylori/_internal/reviews/final441 — V02/V05/V24修复决策、真实片源台账、独立fail→pass审查和最终验收
- edu_videos/tansuo/t21_h_pylori/_internal/reviews/native_media/final441-zh与final441v4-en — 最终编码远程ASR均term_flags=0、dialogue_flags=0
- edu_videos/tansuo/t21_h_pylori/previews/native_zh与native_en/verification — 双语完整解码、HTTP 200/206、Chrome播放与跳转、片尾PCM全零验证
- edu_videos/tansuo/t21_h_pylori/production_status.json与production_checklist.json — 最终剪辑待用户确认状态，未锁片、未发布，vision重新complete并gate通过
- edu_videos/tansuo/README.md — t21状态更新为最终剪辑版及验收边界
- tools/edu_audio_repair.py与tools/edu_native_assemble.py — 复用版本化固定角色音轨，版本化输出避免Windows占用，按真实媒体时长合成
- tools/edu_native_review.py与tools/tests/test_edu_native_review.py — 限定局部重出授权，排除镜头中未实际出现术语的误报，保持ASR不等于听审
- tools/tests/test_edu_audio_repair.py — 覆盖版本化角色配音复用
- edu_videos/tansuo/t21_h_pylori/storyboard/build_native_finish.py — 从固定配音母版单次叠加纲要/配乐，显式生成8秒静音并强制PCM验收
- edu_videos/tansuo/t21_h_pylori/storyboard/video_prompts/zh/V02.txt与en/V02.txt — 有机胃壁环境、禁止电子界面
- edu_videos/tansuo/t21_h_pylori/native_revision_authorization.json — follow-up441仅V02双语局部重出授权，不据此放行最终QC

验证: 27项相关pytest及Ruff/py_compile通过；双语完整解码、HTTP 200/206、Chrome实际播放和V02/Scene3/Scene7跳转通过；最终远程ASR零术语/对白疑点；独立审稿人静态视觉pass零blocker；片尾774144字节PCM全零；production_checklist gate、MCP/skills/workflow检查通过。真人连续听感未冒充通过，未锁片、未发布
费用: V02/zh 2fd456d0-65ff-4880-b4c1-3c59c8c643b4 · 280积分；V02/en 511a1d4b-47cd-4976-bdc3-bf429142f700 · 320积分；本轮新增600，累计15340积分；V05/V24及配音复用无新增生成费用

No conflicts found in: （未单独核查）


## Follow-up 442 — 2026-12-04 19:31:57
Source: user_input/follow_ups/202612.md - section 442
Summary: t21中英最终剪辑改用各段Seedance视频自带原音，固定角色配音仅保留preview，不再覆盖正片原生口型音轨

Auto-updated:
- edu_videos/tansuo/t21_h_pylori/renders/exports/final720p/双语最终MP4；production_timeline*.json；previews/native_*；production_status.json；storyboard/build_native_finish.py；_internal/reviews/final442/

验证: t21双语最终版改用各段视频自带原音，preview配音不进正片；中文V02恢复中文原生表演及原音并去除结尾HUD，V10字幕防叠压；双语完整解码、远程ASR、独立静态视觉、HTTP及Chrome预览验证完成。真人听感与口型待用户确认。

No conflicts found in: （未单独核查）


## Follow-up 443 — 2026-12-06 23:07:41
Source: user_input/follow_ups/202612.md - section 443
Summary: ZIP作为download-only文件，不参与媒体导入；沿用路径安全校验与attachment，增加回归并重启已识别开发API。发布页音轨提示改为以本期资料为准。

Auto-updated:
- projects/ai_video_management/libs/common/exposed_tree.py
- projects/ai_video_management/libs/application/queries/media__query.py
- projects/ai_video_management/tests/test_publish_bundle_download.py
- projects/ai_video_management/apps/ui/src/components/PublishKitPage.tsx
- projects/ai_video_management/README.md

验证: 8项相关后端测试、6项发布页前端测试通过。ZIP保持download-only、attachment及原路径限制，非ZIP扩展名和越界路径仍拒绝；实际Chrome两语16下载均通过，包括ZIP内CRC和视频封面SHA。开发API恢复原模块路径后已启动，文件与媒体接口200。

No conflicts found in: 保留当前工作区用户和其他会话改动；仅修复本次发布文件下载与音轨说明。


## Follow-up 444 — 2026-12-11 20:49:08
Source: user_input/follow_ups/202612.md - section 444
Summary: 新增 Eval Suite 五模块与左侧条目导航，实施持久化评测工作台并验证

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/evals/、src/lib/evalSuite.ts、App.tsx 与 Sidebar.tsx — 新增 Eval Suite 总览、五子模块及全部左侧功能与实体条目，含案例、版本、执行、评审、校准、报告与回归闭环
- projects/ai_video_management/apps/api/routes/eval_suite__route.py 与 libs/ 下 Eval Suite 对应层 — 实现配置、冻结快照、程序评分、真实输出导入、人工与模型评审登记、原子写入、修订保护及历史导出
- projects/ai_video_management/tests/test_eval_suite.py、test_api_write_origin_guard.py、apps/ui/test/eval-suite.test.tsx 与 e2e/eval_suite.spec.ts — 覆盖生命周期、同源保护、双模式真实浏览器和全部子页导航
- projects/ai_video_management/README.md、specs/development/ai_video_management/final_specs/spec.md 与 .gitignore — 登记功能、真实结果导入边界及隔离测试方式；忽略并取消跟踪运行时 test-results/.last-run.json，本机保留

验证: MCP同步、8个共用技能及工作流编号检查通过；全局工作流引用闭包测试有3处已有未登记引用：data_history、word_origins、t31_challenger_deep的README，证据保留于.audit/adhoc_agents/2026-12-11/eval-suite/existing-workflow-issues.json；既有review-reel临时测试线程出现1项warning，未改无关内容

No conflicts found in: 保留开工前用户和其他会话的大量改动；不恢复旧流程或外部Agent文字接口；正式工作区与E2E数据隔离，关闭测试服务并保留8766正式服务


## Follow-up 445 — 2026-12-12 12:18:13
Source: user_input/follow_ups/202612.md - section 445
Summary: 建立象尸取肉视觉主导性评测案例及回归证据包，保持原预览与前端只读

Auto-updated:
- specs/development/ai_video_management/_internal/eval_suite/ — 登记两项静态视觉流程回归案例，分离被测输入与评分oracle并绑定合同SHA；不创建目标或真实运行
- edu_videos/redian_xiangying/2026-12-11/03_production/t11_elephant_butchery/_internal/eval_cases/elephant_visual_v1/ — 冻结13镜及制作素材、历史检查，共30文件；原预览与原图保持不变
- projects/ai_video_management/README.md、specs/development/ai_video_management/final_specs/spec.md — 记录使用步骤、只读前端边界、负例范围及待校准事项
- specs/development/ai_video_management/defects.jsonl — 经qc.py记录用户发现的visual_dominance漏检，不增加全仓规则或改历史审稿

验证: 30份冻结文件及合同SHA校验通过，13镜时间轴完整，V01照片矩形25.0617%且与原素材缩放像素一致，所有原输入SHA未变；临时目录契约重放通过且结构成功仍待人工质量评审；篡改SHA、缺素材、改合同三种反向探针均拒绝；真实workspace通过API schema，2条case、0目标、0真实run；MCP同步/8技能/工作流目录检查通过。未执行真实独立视觉评分、正例校准、动态及观众留存评测；前端未进行写操作。

No conflicts found in: （未单独核查）


## Follow-up 446 — 2026-12-12 12:34:25
Source: user_input/follow_ups/202612.md - section 446
Summary: 收敛为单个Test Case导航和错误/正确并排对比，移除五模块前端

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/evals/ — 收敛为单一Test Case左导航与错误/正确双列图片；正确方向为同素材CSS构图示意，待用户确认；移除九个复杂组件
- projects/ai_video_management/apps/ui/src/App.tsx、src/lib/evalSuite.ts — 移除全局EvalSuiteProvider与旧五模块依赖；旧路由回到简单对比页
- projects/ai_video_management/apps/ui/test/eval-suite.test.tsx、e2e/eval_suite.spec.ts — 改为单入口、双图并排和只读请求回归
- projects/ai_video_management/README.md、specs/development/ai_video_management/final_specs/spec.md — 当前规格替换为最简单错误/正确对比；原预览未改

验证: Vitest 1项通过；tsc及Vite生产构建通过；使用系统Chrome的5174真实浏览器测试通过，双图加载、并排、无写请求，已亲看截图。8766连接拒绝，生产端E2E未验证；默认Playwright浏览器缺失，改用现有Chrome。MCP同步、8技能、工作流目录检查通过。删除前旧前端副本保留.audit/adhoc_agents/2026-12-12/simple-test-case/previous_frontend。

No conflicts found in: （未单独核查）


## Follow-up 447 — 2026-12-12 12:40:24
Source: user_input/follow_ups/202612.md - section 447
Summary: 纠正简化范围：保留五模块骨架，首个案例展示错误/正确对比

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/evals/、src/lib/evalSuite.ts、src/App.tsx — 恢复五大模块导航和模块路由，Dataset下增加首个Test Case；具体案例仍只做错误/正确对比，其余模块先保留空骨架
- projects/ai_video_management/apps/ui/test/eval-suite.test.tsx、e2e/eval_suite.spec.ts — 核对五模块均可导航、首案例入口与对比展示，页面无写请求
- projects/ai_video_management/README.md、specs/development/ai_video_management/final_specs/spec.md — 纠正446的误解，明确简化只针对第一个case，不删除五模块结构

验证: Vitest通过；系统Chrome的5174浏览器测试通过，五模块及首case双图可见，无写请求，已亲看截图；tsc通过，Vite生产构建执行结果见本会话。MCP同步、8技能、工作流目录检查通过；未改原生产预览。

No conflicts found in: （未单独核查）


## Follow-up 448 — 2026-12-12 13:13:54
Source: user_input/follow_ups/202612.md - section 448
Summary: 执行一次独立上下文的视觉审查eval，并展示实际结果

Auto-updated:
- .audit/eval_suite/runs/7ed83b59850e494190a05a7ff365e63f/ — 建立并完成1个审查检出trial，真实输出导入、程序格式检查及独立Codex评分；保留每次修订，无质量重试
- .audit/adhoc_agents/2026-12-12/visual-eval-072fab02/ — 隔离材料包、两个fresh-context实际派单prompt与原始回执、冻结目标response/coverage及独立grader结果SHA；未提供作者反馈给被测上下文
- edu_videos/redian_xiangying/2026-12-11/03_production/t11_elephant_butchery/_internal/eval_results/visual_first/ — 公开只读结果快照与原始审查输出，latest指向真实run；原生产预览未改
- projects/ai_video_management/apps/ui/src/components/evals/EvalResultPanel.tsx、EvalSuitePage.tsx、EvalSuite.css、src/lib/evalSuite.ts — Report读取实际结果，案例链接到报告，区分原图不合格和评测通过，并保留未命中V01的明确说明
- projects/ai_video_management/apps/ui/test/eval-suite.test.tsx、e2e/eval_suite.spec.ts、README.md与final_specs/spec.md — 覆盖只读结果读取、双结论区分及范围说明

验证: 真实run完成且按冻结规则pass，三项检查均pass；命中V11主体偏小与可读性，未明确指出V01开场照片小/留白多，独立评分原文明确记录判据较宽而未事后改分。被测与评分者各查看13phone+13native（评分者能核对覆盖内容，未凭自报认证工具历史）。原始输出SHA899677da…；评分SHAb02da04d…；30冻结文件/合同SHA未变。Vitest、tsc/Vite生产构建、5174 Chrome只读浏览器报告闭环通过并已看截图；MCP同步/8技能/工作流目录检查通过。只做1次负例审查检出，未跑制作、正例校准、动态、音频、留存；模型精确ID与费用未暴露，未编造。

No conflicts found in: （未单独核查）


## Follow-up 449 — 2026-12-12 13:25:26
Source: user_input/follow_ups/202612.md - section 449
Summary: 补齐显式观察与测量账本，实施首个可执行MVP grader和五模块实际数据展示

Auto-updated:
- projects/ai_video_management/libs/common/eval_evidence.py、domain/value_objects/eval_evidence__valueobject.py、eval_visual_grader__valueobject.py — 显式观察/测量/来源契约与可执行MVP grader；目标V01、类型不明待审、无目标观察未通过、记录矛盾失效，不用关键词或通用面积阈值
- projects/ai_video_management/libs/infrastructure/readers/eval_suite__reader.py、writers/eval_suite__writer.py、application/commands/eval_suite__command.py、queries/eval_suite__query.py — 不可覆盖证据/重评记录；原输出绑定、原文/JSON位置/逐项覆盖核验、SHA与像素公式复核；保存评分聚合实现源码快照；旧run缺证据明确not_recorded
- projects/ai_video_management/apps/eval_suite_job/ — record与grade CLI，先记录证据后评分，不调用模型；拒绝未支持的grader字段，防止静默失效
- specs/development/ai_video_management/_internal/eval_suite/graders/image-proportion-mvp-v1.json、.audit/eval_suite/runs/7ed83b59850e494190a05a7ff365e63f/ — 3条原文观察、10项测量，显式事后补录，2条MVP重评及各实现SHA快照；旧规则pass与原模型输出保持不变，新MVP fail
- projects/ai_video_management/apps/ui/src/components/evals/、src/lib/evalSuite.ts — 五模块读取真实run数据；Dataset输入与错对、Target真实配置、Runner观察测量及来源、Grader规则及结果、Report原结论与重评历史；只读无写表单
- projects/ai_video_management/tests/test_eval_evidence.py、apps/ui/test/eval-suite.test.tsx、e2e/eval_suite.spec.ts、README.md、final_specs/spec.md — 覆盖范围误放、语义未知、伪造/漏录/换输出、来源漂移、错误测量、未知配置、历史保留及五模块只读展示

验证: 50项后端测试、1项前端测试、1项系统Chrome开发模式浏览器闭环通过；tsc/Vite生产构建通过（既有大chunk提示）。亲看Runner测量、Grader和Report截图；实际API返回recorded/1条证据/2次重评。V01面积0.2506172839506173像素复核通过，费用/实际播放器占比/留存为null未测；自报覆盖与墙钟时长方法限制明确。原run与既有公开冻结run逐字段完全一致；没有重跑被测模型、没有改原预览或覆盖历史。后端原no-reload，核验PID后仅重启8767项目后台；前端未重启。MCP同步、8技能及工作流目录检查通过。

No conflicts found in: （未单独核查）


## Follow-up 450 — 2026-12-12 13:59:45
Source: user_input/follow_ups/202612.md - section 450
Summary: Dataset与运行记录解耦，仅维护案例内容和质量标准

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/evals/EvalCasePanel.tsx — 案例定义独立维护输入、Expectation与评分标准
- projects/ai_video_management/apps/ui/src/components/evals/EvalSuitePage.tsx — Dataset及案例子页不读run、不展示结果链接
- projects/ai_video_management/apps/ui/test/eval-suite.test.tsx；projects/ai_video_management/apps/ui/e2e/eval_suite.spec.ts — 验证带run参数仍无运行读取及执行记录
- projects/ai_video_management/README.md；specs/development/ai_video_management/final_specs/spec.md — 明确案例与运行边界

验证: 前端4项测试、真实Chrome dev-mode E2E、TypeScript/Vite构建通过；截图确认Test Case无运行记录。未改生产预览或冻结样本。

No conflicts found in: （未单独核查）


## Follow-up 451 — 2026-12-12 14:01:27
Source: user_input/follow_ups/202612.md - section 451
Summary: Runner按日期浏览每次运行，运行详情绑定具体记录

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/evals/EvalRunNav.tsx；EvalSuiteNav.tsx；EvalSuite.css — Runner日期文件夹与逐次运行子项，复用只读列表接口
- projects/ai_video_management/apps/ui/src/lib/evalSuite.ts；src/components/evals/useEvalDetails.ts；EvalDetailsPanel.tsx；EvalSuitePage.tsx — 北京时间分组、具体run详情、失效不回退其他记录
- projects/ai_video_management/apps/ui/src/components/evals/EvalResultPanel.tsx — 报告链接绑定所选run
- projects/ai_video_management/apps/ui/test/eval-suite.test.tsx；e2e/eval_suite.spec.ts；projects/ai_video_management/README.md；specs/development/ai_video_management/final_specs/spec.md — 测试与契约

验证: 4项前端测试覆盖日期跨天/倒序/同名、选择前无详情、切换run、404不回退及报告绑定；真实Chrome E2E通过折叠展开、真实记录加载和刷新，全程无写请求。仅一次真实模型运行，重评不造新run。

No conflicts found in: （未单独核查）


## Follow-up 452 — 2026-12-12 14:03:46
Source: user_input/follow_ups/202612.md - section 452
Summary: 三入口组织案例、运行与报告，明确案例标准与运行证据的边界

Auto-updated:
- projects/ai_video_management/apps/ui/src/lib/evalSuite.ts；src/components/evals/EvalSuitePage.tsx；EvalSuiteNav.tsx — 导航简化Test Case/Runner/Report及旧入口跳转
- projects/ai_video_management/apps/ui/src/components/evals/EvalCasePanel.tsx；EvalDetailsPanel.tsx；EvalResultPanel.tsx — 案例标准归案例，被测配置及评分历史归运行
- projects/ai_video_management/README.md；specs/development/ai_video_management/final_specs/spec.md — 解释suite作用及当前只验证视觉审查、正例校准未做的限制
- projects/ai_video_management/apps/ui/test/eval-suite.test.tsx；e2e/eval_suite.spec.ts — 三入口和实际只读流程验证

验证: 前端4测试、Chrome dev-mode E2E、tsc/Vite构建通过；配置同步、8项技能与260源目录检查通过。构建有既存大chunk提示；未运行生产模式E2E，无本次模型或生成服务调用。

No conflicts found in: （未单独核查）


## Follow-up 453 — 2026-12-12 14:18:01
Source: user_input/follow_ups/202612.md - section 453
Summary: 运行详情以判定和摘要开场，证据细节分层呈现

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/evals/EvalRunVerdict.tsx；EvalDetailsPanel.tsx；EvalResultPanel.tsx；EvalSuite.css — 显眼最新判定与Summary，关键测量和评分依据优先，观察/测量分层，配置/来源/历史折叠
- projects/ai_video_management/apps/ui/test/eval-suite.test.tsx；e2e/eval_suite.spec.ts — 状态区分、无评分不沿用历史通过、证据绑定、首屏判定及折叠详情回归
- projects/ai_video_management/README.md；specs/development/ai_video_management/final_specs/spec.md — 报告阅读顺序与精确测量原值保留契约

验证: 8项前端测试、真实Chrome dev-mode E2E、tsc/Vite构建通过；检查首屏与测量截图，FAIL及Summary在首屏；配置/技能/工作流检查通过。构建有既存大chunk提示，生产模式E2E未跑；无重跑eval、无改评分或历史数据。

No conflicts found in: （未单独核查）


## Follow-up 454 — 2026-12-12 14:34:42
Source: user_input/follow_ups/202612.md - section 454
Summary: 明确图片占比案例的9:16适用范围

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/evals/EvalCasePanel.tsx — 案例目录及子页明确9:16适用范围与评分前提，区别内容画布/播放器/照片比例
- projects/ai_video_management/apps/ui/test/eval-suite.test.tsx — 适用范围说明的目录及子页回归断言
- projects/ai_video_management/README.md；specs/development/ai_video_management/final_specs/spec.md — 记录案例适用范围，历史冻结版本保持原样

验证: 8项前端测试通过；配置同步、技能与工作流目录检查通过。仅案例说明和验收标准变更，未改后端grader或重跑eval；未重复构建及浏览器E2E。

No conflicts found in: （未单独核查）


## Follow-up 455 — 2026-12-12 15:04:07
Source: user_input/follow_ups/202612.md - section 455
Summary: 修正视觉制作与审查流程并记录真实制作回归

Auto-updated:
- 修正热点制作手机整图先审、证据定位和负例/新制作回归分离；新增实际手机图SHA/尺寸/语言逐镜覆盖闸门；提交视频时重新核查当前审查，防撤回后沿用九项旧勾选。冻结负例与标准不改。

验证: 74项相关测试通过；production_checklist CLI门通过；原负例30文件完整，活动storyboard漂移是本次有意修订；新回归5d9a8359a8c849b485c41dd841c3f606三项独立本人评分pass；仅已公开题回归，不宣称泛化或真人效果。
费用: 本轮新增媒体生成任务0；本地渲染。独立会话和视频理解工具未返回费用，不估算。

No conflicts found in: 保留工作区其他会话改动；只修改本任务共用源与本期产物，未重置、未提交Git、未覆盖冻结负例或旧评分。


## Follow-up 456 — 2026-12-12 16:11:58
Source: user_input/follow_ups/202612.md - section 456
Summary: 诊断并修复本机预览页面连接失败

Auto-updated:
- fileEvents.ts/worker.ts跨标签共享SSE并处理离开/恢复/HMR和迟到错误；vite.config.ts在下游断开时释放上游SSE；补生命周期及代理回归，更新README与FR-108。仅按已核验PID重启本项目Vite，视频不变。

验证: 20项单测通过，tsc/Vite构建通过；真实SSE开启时原第3页停顿，新8页全部可播放；两集在5174与8767各自实际播放/跳中间和片尾通过，媒体SHA未变。旧代理55遗留连接已通过重启释放，测试结束观察为2。用户浏览器访问host不可用，未冒称直接核验其嵌入页；精确ERR文本未复现，保留范围限制和测试证据于.audit/adhoc_agents/2026-12-12/preview-456。
费用: 本轮未调用媒体生成或收费模型接口；本地开发与浏览器测试。

No conflicts found in: 保留其他会话工作区改动及全部已审媒体，不重置、不提交Git、不终止其他进程。


## Follow-up 457 — 2026-12-12 16:35:59
Source: user_input/follow_ups/202612.md - section 457
Summary: 新增视频内容不含素材性质提示的案例

Auto-updated:
- edu_videos/redian_xiangying/2026-12-11/03_production/t11_elephant_butchery/_internal/eval_cases/no_material_labels_v1/ — 唯一case.json定义、原视频/preview快照、1/7/17秒原帧和SHA清单；source.mp4 SHA bf7cab09739555574973e9411bc24e2c4399a5b493cb45d83f366936c62a5732
- projects/ai_video_management/apps/ui/src/components/evals/EvalMaterialLabelsCase.tsx；EvalCaseCatalog.tsx；EvalSuiteNav.tsx；EvalSuitePage.tsx；EvalCasePanel.tsx；EvalSuite.css；src/lib/evalSuite.ts — 第二案例导航、错误/正确方向示意、原片与来源、规则边界；案例库仍无运行记录
- specs/development/ai_video_management/_internal/eval_suite/cases/no_material_labels_v1/verify_case.py；projects/ai_video_management/apps/ui/test/eval-suite.test.tsx；e2e/eval_suite.spec.ts；projects/ai_video_management/README.md；specs/development/ai_video_management/final_specs/spec.md — 可复核冻结材料、测试与契约

验证: Video Understanding核对1/7/17秒视频内文字；6文件SHA/尺寸/34秒时长检查、9项前端测试、真实Chrome dev-mode E2E、tsc/Vite构建通过，截图看过。原片SHA保持不变；未运行eval或修改grader，无本次评分结果。音频未审，未做全片逐帧通过审查；构建既存大chunk提示。请求先记入作品request_log。
费用: Video Understanding 1次metadata、3次frame窗口；工具未回报费用，记未知

No conflicts found in: （未单独核查）


## Follow-up 458 — 2026-12-12 16:37:53
Source: user_input/follow_ups/202612.md - section 458
Summary: 限定素材性质提示的首尾独立提醒页例外

Auto-updated:
- edu_videos/redian_xiangying/2026-12-11/03_production/t11_elephant_butchery/_internal/eval_cases/no_material_labels_v1/case.json — 用户确认唯一例外为片头/片尾独立提醒页；6个边界示例防止将首尾正文镜头错误豁免
- projects/ai_video_management/apps/ui/src/components/evals/EvalMaterialLabelsCase.tsx；EvalCaseCatalog.tsx；test/eval-suite.test.tsx；e2e/eval_suite.spec.ts；projects/ai_video_management/README.md；specs/development/ai_video_management/final_specs/spec.md — 页面展示和回归断言同步例外范围

验证: 新案例目录/子页只读，不读取run；9项前端测试与Chrome E2E验证边界说明、两列原图加载、附加负例帧及34秒视频元数据。配置/8技能/260源目录检查通过。右侧遮罩仅示意，不作为正例验收。

No conflicts found in: （未单独核查）


## Follow-up 459 — 2026-12-12 17:06:16
Source: user_input/follow_ups/202612.md - section 459
Summary: 执行素材性质提示案例的一轮真实eval

Auto-updated:
- specs/development/ai_video_management/_internal/eval_suite/workspace.json；graders/material-label-acceptance-v1.json — 注册素材提示当前视频验收案例、版本化规则与目标，保留既有配置
- .audit/eval_suite/runs/50403589363948af89422893036abb18/ — 新一轮run及修订、evidence f6902b281b384c2892a04559553052a4、assessment 98a6812e85df47b8a6d0ad8f43df3198；FAIL/评分0；6条观察和11项测量
- .audit/adhoc_agents/2026-12-12/material-label-eval-54380e0b/；edu_videos/redian_xiangying/2026-12-11/03_production/t11_elephant_butchery/_internal/eval_results/material_labels/50403589363948af89422893036abb18/ — 本轮34帧抽样、独立上下文实际prompt/原文报告/冻结回执与公开只读副本；原输出SHA b1b6f339478f8939073b8d832a7ea195a5f04f822da8aeecb3e55f24fa03a6d4
- projects/ai_video_management/libs/domain/value_objects/eval_reviewed_grader__valueobject.py；libs/application/commands/eval_suite__command.py；libs/infrastructure/readers/eval_suite__reader.py；libs/common/eval_evidence.py；apps/eval_suite_job/main.py；tests/test_eval_reviewed_grader.py — 聚合真实独立评分，来源/当前输出/正文违规计数核验，CLI review入口
- projects/ai_video_management/apps/ui/src/lib/evalSuite.ts；src/components/evals/EvalDetailsPanel.tsx；EvalRunVerdict.tsx；EvalResultPanel.tsx；useEvalDetails.ts；test/eval-suite.test.tsx；e2e/eval_suite.spec.ts — 新run正确案例绑定和验收语义、可见文字与时间、Report默认最新run
- projects/ai_video_management/README.md；specs/development/ai_video_management/final_specs/spec.md — 本轮范围和独立验收/抽样限制契约

验证: 一位fresh-context Codex独立验收人实际浏览34个缩略样本并核对7张原尺寸帧，V01–V06正文违规，均不符合独立提醒页例外；未接收已知负例位置或旧结论。没有重跑制作，没有全片逐帧通过声明；费用与完整观看覆盖率为null。56项后端、10项前端、2项Chrome dev-mode E2E及tsc/Vite构建通过；来源/输出/计数复核通过，截图已看。配置/技能/工作流检查通过；构建有既存大chunk提示，生产模式E2E未跑。
费用: 独立验收代理1次，无外部生成服务调用；工具未回报计费，费用未知

No conflicts found in: （未单独核查）


## Follow-up 460 — 2026-12-13 11:56:56
Source: user_input/follow_ups/202612.md - section 460
Summary: 审查 Eval Suite 流程正确性，核实逻辑缺陷并提出改进建议

Auto-updated:
- user_input/follow_ups、user_input/revised_prompt.md、changelog.md — 只记录本次检查。未修改 Eval Suite 业务代码、案例、历史运行或评分。

验证: 只读核对3条真实运行和两套冻结材料，图片占比原始 storyboard.json 已偏离冻结版，冻结件与契约回放通过。后端56、前端10、Chrome开发模式端到端2项通过。隔离复现重试后旧证据仍通过、多trial被末条评分代表、违规与覆盖不足仍可通过、非9:16和缺少独立判断仍可通过、审查重建混入制作、制作报告误称重评与文本输出白屏。建议先绑定执行批次和评分版本、按任务聚合，再校验覆盖与适用条件。未新跑模型或制作任务。

No conflicts found in: （未单独核查）


## Follow-up 461 — 2026-12-13 12:14:37
Source: user_input/follow_ups/202612.md - section 461
Summary: Eval Suite 以避免双向误判为首要原则，提出判定边界与测试改进建议，本轮仅讨论方案

Auto-updated:
- user_input/follow_ups、user_input/revised_prompt.md、changelog.md — 记录用户对双向误判零容忍的目标。本轮仅提出方案，不改实现或历史评分。

验证: 依据460的实际复现区分可证明断言、不可判定及证据失效。未实施或重跑评测，不承诺开放语义任务零误差。

No conflicts found in: （未单独核查）


## Follow-up 462 — 2026-12-13 12:51:49
Source: user_input/follow_ups/202612.md - section 462
Summary: 落实461，限制自动判定范围，分离证据和历史评分，核对执行与规则绑定，修订前后端并回归验证

Auto-updated:
- projects/ai_video_management/libs/common/eval_*、domain/entities/eval_*、domain/value_objects/eval_*、application/{commands,queries}/eval_suite*、infrastructure/{readers,writers}/eval_suite*、apps/api/routes/eval_suite* — 五态整轮判定、单命题准入及校准、执行修订和来源复核、意见隔离、追加重试、任务分流和严格比较。
- specs/development/ai_video_management/_internal/eval_suite/workspace.json 版本6、projects/ai_video_management/README.md、apps/ui/src/lib/evalSuite.ts 与 components/evals/ — 限定 JSON 断言，区分历史意见、可复算事实与当前结论。三次旧运行、历史评分、冻结材料不改。
- projects/ai_video_management/tests/test_eval_*.py、apps/ui/test/eval-suite.test.tsx、apps/ui/e2e/eval_suite.spec.ts — 增加双向误判、状态组合、变异、篡改及三条真实记录回归。

验证: 后端86项、前端12项、Chrome prod-mode 3项通过，TypeScript、Vite 构建、冻结材料及契约回放通过；构建有大包提示，冻结前的 storyboard.json 已漂移。同步、skills及目录检查通过。仅启动8766供本机复核，5174连接其他会话旧后端未重启。无模型调用或正式评测新增。自动结论仅限已登记的结构命题，语义无法保证零误差，三条历史记录当前均无法判定。

No conflicts found in: （未单独核查）


## Follow-up 463 — 2026-12-13 17:01:22
Source: user_input/follow_ups/202612.md - section 463
Summary: 针对读预览时网络中断误报为文件不存在，区分异常并提供重试

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/EpisodePreviewPage.tsx — 分辨音频清单 404、连接故障、服务异常和内容错误；短暂故障仅重读清单两次，提供手动重试
- projects/ai_video_management/apps/ui/test/audio-storyboard-preview.test.tsx — 添加故障恢复、上限、手动重试和格式错误回归

验证: 单集与音频预览两组 21 项测试通过，tsc --noEmit 通过。5174/8766 中英文文件接口显式绑定本地源端口后均返回 200 且与磁盘一致。本机出现 ERR_NO_BUFFER_SPACE 和 WinError 10055，普通在线浏览器复测超时，未宣称恢复。未停止其他应用或调整系统端口。
费用: 无新增外部服务请求

No conflicts found in: （未单独核查）


## Follow-up 464 — 2026-12-18 21:59:42
Source: user_input/follow_ups/202612.md - section 464
Summary: 仙剑重拍的游戏原作资料逐场采集、预览和人工复核

Auto-updated:
- projects/ai_video_management 的应用、领域和读写层与 /api/game-capture — 在用剧显式启用，按批入库，核验媒体、人物实得朝向、历史版本和审阅决定，处理补采与前场未确认的写入阻断。
- projects/ai_video_management/apps/ui 和 specs/development/ai_video_management — 增加剧入口、逐件预览、对白检索、整场审阅与动态交接单。

验证: 素材库与导航、入口保护和启动相关后端 143 项通过。隔离测试覆盖替换、复审、过期写入、损坏和越界，实机库保持待审。

No conflicts found in: （未单独核查）


## Follow-up 465 — 2026-12-18 22:34:47
Source: user_input/follow_ups/202612.md - section 465
Summary: 游戏取材用左侧层级导航，按大关卡、场景、类别查看并审阅

Auto-updated:
- apps/ui/src/components/gameCapture 与 lib/gameCapture.ts — 左栏依关卡、地点、场景、类别和人物展开，加入手机目录、单件定位、定位原片时码和按场审阅入口。
- libs/common/game_capture.py、采集读取器及应用说明 — 文件实际尺寸、起止时间与回看基准分开，原始画面只读。

验证: Chrome 实测桌面和 360 像素起的窄屏，剧首页往返、重载选中、动作和录音可播放。G001 锅铲落点从采集 60.922 秒定位到记录内 60.252 秒，扣除了实录的 0.670 秒起点。

No conflicts found in: （未单独核查）


## Follow-up 466 — 2026-12-18 23:01:03
Source: user_input/follow_ups/202612.md - section 466
Summary: 第一场试片的 Codex 人物图下载因中文文件名失败。处理 HTTP 返回产物 URL 非 ASCII 字符，复用原请求 ID 补收并加回归验证。

Auto-updated:
- tools/media_client.py、tools/tests/test_media_client_paths.py — HTTP 传输侧只编码文件 URL 的路径，保留已转义段与查询。已完成的角色定妆图沿原请求取回。

验证: 中文、中文空格和既有转义的三种下载地址通过。媒体客户端与声音、对白预览相关测试合计 21 项通过。

No conflicts found in: （未单独核查）


## Follow-up 467 — 2026-12-18 23:35:26
Source: user_input/follow_ups/202612.md - section 467
Summary: 让有声故事板按实际剪辑时码显示动作补帧、字幕和可切换的配乐，把试片与实机证据互链，给采集员留下动作前中后的核对依据。

Auto-updated:
- apps/ui/src/components、lib/episodePreview.ts、lib/episodeStoryboard.ts — 静帧有声试片、双混音、字幕、全屏、画面时码意见和 ZIP 下载。实际播放中延迟资源换版，避免后台变动打断或片尾闪回。
- 游戏素材库读取与预览 — 验证可选的动作关键帧和镜号对照。游戏原片、试片、故事板、造型和复盘互相可达。工作流目录登记共用代码，项目说明、功能规范与验收同步。

验证: 前端 53 组 297 项通过并构建成功。Chrome 完整播放时触发两次文件更新，31 次画面、36 条字幕均按时出现且无中断。断网及网页均验证写意见、切镜和导出。工作流覆盖页 269/269 已编号，原有 13 条教学资料未登记引用与改前一致，全局工作流测试 1 项失败、1 项因平台跳过。

No conflicts found in: （未单独核查）


## Follow-up 468 — 2026-12-19 08:45:51
Source: user_input/follow_ups/202612.md - section 468
Summary: 复查首场实玩与关卡场景左栏，将试镜候选和同场实际对照放入导航。

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/gameCapture、lib/gameCapture.ts 与游戏库读取层 — 关卡至当前场左栏新增人物试镜与角色筛选。单人互斥选择、本机恢复、双图对照、试片原造型、实机人物回看和原图下载。
- 项目 README、终版规范、验收标准与工作流目录同步，新增前后端隔离测试。

验证: 游戏库后端 24 项、前端 53 组 298 项通过，生产构建成功。Chrome 实测 360 到 1440 宽的成对比较、选择、刷新、复制和跳转。原 74 件游戏资料、审核记录与试片保持有效。工作流覆盖页 270/270 已编号，原教学资料 13 条未登记引用与上次相同。

No conflicts found in: （未单独核查）


## Follow-up 469 — 2026-12-19 09:26:02
Source: user_input/follow_ups/202612.md - section 469
Summary: 随第二轮试镜交付，纠正按角色筛选后仍显示总张数的问题，标出轮次，统一用试镜照计数。

Auto-updated:
- CastingGallery.tsx、game-capture.test.tsx、项目 README 和终版规范 — 标出轮次与筛选范围内试镜照张数，原试片定妆不计入候选。

验证: 前端 53 组 298 项全过，生产构建通过。独立 Chrome 校验第 2 轮全图 20 张，左右角色 10 张各自显示，360 至 1440 宽的并排、点击、原片、刷新和复制均正常，实机版本号未改。

No conflicts found in: 仅改前端显示与验证，没有重置原审阅状态。


## Follow-up 470 — 2026-12-19 10:47:25
Source: user_input/follow_ups/202612.md - section 470
Summary: 允许在剧方点名的相邻一场提前入库与预览，保留逐场人工通过和不同勘景批次的独立时码

Auto-updated:
- libs/common/game_capture.py、libs/infrastructure/daos/game_capture__dao.py、libs/application/mappers/game_capture__mapper.py 及 commands/game_capture__command.py — 按剧的 preview_scene 允许紧邻场的预采，前场未确认时禁止后一场整场通过。
- apps/ui 的 gameCapture、StoryboardPreviewPage、EpisodeFilmPreview、StoryboardFeedback — 取同批录像时码，交叉定位场或镜，给多场意见附上场名。更新管理项目 README 与 final_specs/spec.md。
- tests/test_game_capture.py 和 apps/ui/test — 覆盖相邻场、跨批回看、试剪与对白排练定位、相同镜号反馈。

验证: pytest 游戏取材和写入来源 91 项，前端 4 文件 45 项均通过。tsc 与 Vite 构建成功，现有大分块警告未消。浏览器核对 G002 原件定位、手机页、85.05 秒试剪与 126.05 秒对白入口、44 个镜头链接和断网导出反馈。
费用: 无新增收费调用。

No conflicts found in: 未开启预览场的剧保持逐场顺序，单场反馈标签不变，界面与后端均保留用户整场通过权。


## Follow-up 471 — 2026-12-19 12:10:32
Source: user_input/follow_ups/202612.md - section 471
Summary: 统一项目内素材、资产、游戏、听审、试片与故事板导航，逐镜回看参考卡

Auto-updated:
- apps/ui/src — 游戏素材和旧 screen 深链回到 AI Video 应用导航。通过剧级卡片清单提供人物、试音、对戏、鸟瞰热点、楼层和道具入口。剧首页与故事板、试剪支持反查和定位。
- apps/ui/test/continuity.test.tsx、管理项目 README 与 final_specs/spec.md — 补充隔离、链接定位、切换对戏与移动版规则。

验证: 8 文件 60 项前端测试和 42 项 Python 回归通过。tsc、Vite build、变更区 diff --check 通过，构建保留已有大分块警告。Chrome 1440 与 390 像素视口检查导航、试音、地图、游戏库、故事板、试剪和关联跳转，49 卡遍历无 HTTP 或页面异常。
费用: 无独立收费请求。

No conflicts found in: 未增加站外页面。没有清单的剧保留原导航。不重写原审批、游戏批次或用户反馈。


## Follow-up 472 — 2026-12-19 13:00:03
Source: user_input/follow_ups/202612.md - section 472
Summary: 仙剑重拍使用单一左栏，故事板内联有声预览，按关卡与场景查看实机素材，兼容旧链接。

Auto-updated:
- apps/ui/src 下的剧页与左栏统一连续性卡片剧的审阅入口。故事板内联有声预览，场景和镜号联合定位，制作模块与源文件默认折叠。
- 游戏素材按场景、类别、人物和单件在同一左栏展开。右侧预览保留原实录时码与审阅，旧链接定向到剧内。
- 补充 apps/ui/test/continuity.test.tsx、README.md 及 final_specs/spec.md。

验证: 前端 11 个测试文件 78 项通过，生产构建及 git diff --check 通过。Chrome 实测两场 44 镜、G002 人物对白与原片、暂停与返回、人物卡反查、旧链接和 390/1190/1440 宽度。记录在 .audit/adhoc_agents/2026-12-19/ai_video_management-20261219-125948/verify.log。
费用: 仅本地前端开发和验证，无外部生成。

No conflicts found in: 保留未启用剧的导航及旧链接，未改采集登记、游戏存档、故事板原件或审批。


## Follow-up 473 — 2026-12-19 13:54:52
Source: user_input/follow_ups/202612.md - section 473
Summary: 剧目恢复编号模块，资产库按人物、道具、背景集中展开，并查补出声人物竖屏试镜。

Auto-updated:
- 恢复剧名下 0–7 模块。1_资产库分人物、道具、场景背景，支持检索和卡内视频。3_影视改编整合试剪与故事板，4_Prompt编译与出片分画面提示词和视频编译。
- 《仙剑》两场 53 卡，复用李逍遥、李大娘并补齐苗人头领 6 秒竖屏试镜。新增四张拾取物道具图与实机对照，人物卡关联全部 32 句对白。同步两处 README 以及项目规格与测试。

验证: 前端测试 11 文件 80 项与生产构建通过。Chrome 逐卡播放、切换音轨、查三类资产与场镜、检查旧模块与 4 下画面提示词。校验 258 张图、3 段完整视频、新增人物远程转写、44 首帧及 16 插入提示。shot_pack sync/check 因 ep01 缺正式 prompts.json 未能执行，整集仍待审。审计 .audit/adhoc_agents/2026-12-19/ai_video_management-20261219-135550。
费用: Seedance 2.5 新增 1 条 6 秒，提交回执 credit_count 120。Codex 内置出图 4 张，媒体服务远程转写 1 次，其余费用未给出。

No conflicts found in: 保留旧角色试镜、定妆三视图、试剪原有音轨、原始游戏素材与其他剧工作流。未提交正片或批准整集。


## Follow-up 474 — 2026-12-19 14:17:55
Source: user_input/follow_ups/202612.md - section 474
Summary: 李大娘、苗人头领各加 5 个可对比的新声版，原始试镜留作对照，不覆盖当前试剪。

Auto-updated:
- 两张人物卡各五版即梦同词试音，保留试镜原声和早期声样。支持盲听、与同一个逍遥片段对戏、连播和标签页内首选。未替换试剪。

验证: 远程转写筛出一条漏字，换声后十条逐字核对通过。26 个 MP3 全量解码和 HTTP 文件哈希核对通过。Chrome 测试 D1–5、H1–5、原声、对戏、换源暂停与窄屏。前端 85 测试通过，构建通过。正式 prompts.json 缺失，shot_pack sync 和 check 未完成。证据 .audit/adhoc_agents/2026-12-19/ai_video_management-20261219-141721。
费用: 媒体服务即梦 11 条含一条淘汰，远程 ASR 4 批。费用未知，未提交视频。

No conflicts found in: 保持现有 Seedance 试镜及其声音、整集听审状态和试剪原样。


## Follow-up 475 — 2026-12-19 14:19:43
Source: user_input/follow_ups/202612.md - section 475
Summary: 合并连续性卡片和原始资产树，原文件与管理操作跟随人物、道具和背景，不再设置平行目录。

Auto-updated:
- 去除平行的资产管理与原件及重复画廊操作。63 个目录并入 53 张卡，卡内预览原件，保留提取功能。旧链接按人物或原目录定位。同步前端用例、README 与规格。

验证: 12 个前端测试文件 85 项通过，生产构建及 diff 检查通过。Chrome 验证三大类数量、人物和道具原件、客栈五个角度、旧角色页和旧资产深链。未执行会改写原件的重提操作。
费用: 本地前端开发，无新增生成任务。

No conflicts found in: 复用原文件和资产接口，未移动或删除文件。共享库和未启用的剧保留原入口。


## Follow-up 478 — 2026-12-19 14:52:13
Source: user_input/follow_ups/202612.md - section 478
Summary: ST17 视觉审查回归与盲测

Auto-updated:
- 新增 ST17 首帧物理盲审案例、原图与局部对照、独立评分条件和冻结校验。登记用户缺陷。沿用 visual-detection，按案例区分评分依据，保留旧题和历史运行。未修改生产图与审查规则。

验证: 独立 Codex 按现行 physics v8 重放。P5 阻断肩臂异常，未解释握向冲突，严格 0/1，正式判定 INCONCLUSIVE。运行 5f69334ccf794d7f944355a300181499。冻结校验、后端 86 项、前端 13 项、构建及 Chrome 案例和报告核对通过。
费用: 未生成媒体。独立盲审一次，费用未知。

No conflicts found in: （未单独核查）


## Follow-up 476 — 2026-12-19 14:46:40
Source: user_input/follow_ups/202612.md - section 476
Summary: 按用户反馈重试两条李大娘真人试镜原声，突出中年客栈掌柜的职业口吻，人物卡内同句比较。

Auto-updated:
- 《仙剑》李大娘补拍 L1、L2 两条 7 秒 Seedance 2.5 竖屏原声试镜，各用当前正面定妆图，不上传参考声音。人物卡并排播放和单听，折叠保留旧版。

验证: 两条均为 720×1280 有声，逐秒抽帧、远程转写、浏览器切换与移动宽度测试完成。首字及人名有识别差异，待用户听选。AI Video 相关 87 项测试及构建通过。
费用: 经媒体服务提交 2 条 7 秒独立视频及试镜转写，费用以服务记录为准。

No conflicts found in: 保留 S33 原试剪与初选资料，用户未放行整集。


## Follow-up 477 — 2026-12-19 14:48:25
Source: user_input/follow_ups/202612.md - section 477
Summary: 按用户选择锁定黑衣首领 H5 试剪对白，逐一核对所有有对白人物已有 Seedance 竖屏试镜。

Auto-updated:
- 黑衣首领选定 H5，第二场三句更新到三种剪辑混音和排练版，字幕按新停顿调整。实机补采说话者醉道士单独拍 7 秒 9:16，接入已有角色卡，增加剧内说话者与试镜核对脚本。

验证: 四位有对白者 6 条有声试镜。前两场 44 镜 32 句不变。H5 三句原声与成混片段做远程转写，成混第二句多识别一字，直接复用 H5 声样。实测人物卡、H5 逐句定位与四条音轨播放。醉道士转写服务返回未知，未通过听审。未编译 prompts.json，shot_pack sync/check 均未成功。
费用: H5 复用已选样音一条，补配两句。醉道士 1 条 7 秒 Seedance 及相关远程转写，记录归人物目录，未重发视频。

No conflicts found in: 保留原视频和旧混音，未把补采加入主线。两场之外无剧情推进。


## Follow-up 479 — 2026-12-19 15:15:53
Source: user_input/follow_ups/202612.md - section 479
Summary: 以 ST17 讨论分维度评分及关键项判定

Auto-updated:
- 讨论 ST17 审查检出的维度、证据和关键项汇总方案，仅记录讨论，不修改评分或运行。

验证: 对照冻结案例、既有审稿和项目五态判定规则。未进行新盲测。
费用: 无生成

No conflicts found in: （未单独核查）


## Follow-up 481 — 2026-12-19 15:43:17
Source: user_input/follow_ups/202612.md - section 481
Summary: 李大娘试镜改用亮脆、清透、能镇住大堂的中年老板娘标准普通话，移除地域口音和粗哑导向，留存已拍历史。

Auto-updated:
- 李大娘改为清亮、干脆、干净有底气的标准普通话。把掌柜气势写进迎客、点人、派活三个动作。人物卡标注 L1、L2 旧版，另存 L3、L4 试镜稿。

验证: 两份试镜稿由生成入口本地解析通过，均为同一正面定妆图、零音频参考、7 秒 9:16。两句台词一致，核对无地域及粗哑引导。未生成音视频。人物卡及关联材料校验通过。
费用: 本地修订，无新增外部媒体请求。

No conflicts found in: 保留 L1、L2 原提示词、回执与试镜，未改变两场混音或放行状态。


## Follow-up 480 — 2026-12-19 15:42:38
Source: user_input/follow_ups/202612.md - section 480
Summary: Eval Suite 多维 rubric 与关键项闸门

Auto-updated:
- Eval Suite 单帧多维评分定义、追加式重评 API 和命令、引用与原图复核、关键项闸门和可比版本对照。ST17 首个七维案例接入 Test Case、Runner、Report，保留正式自动判定和历史二元意见。同步 README 与规格。

验证: ST17 既有运行 5f69334ccf794d7f944355a300181499 原文重评 60/100，部分命中，握向与因果推理不达标。七条引文一致。97 后端、15 前端、构建和 4 个生产模式端到端测试通过（旧素材懒加载超时后单独复跑通过）。版本对比用隔离测试数据验证，真实 ST17 仅一轮。未重跑独立审查。
费用: 无媒体生成

No conflicts found in: （未单独核查）


## Follow-up 482 — 2026-12-19 15:46:31
Source: user_input/follow_ups/202612.md - section 482
Summary: 按用户确认提交两条李大娘 L3、L4 亮脆掌柜普通话 9:16 Seedance 试镜，回收检查并挂到 AI Video 人物卡。

Auto-updated:
- 用户确认后按 L3、L4 原稿各提交一次 Seedance 2.5，收回两条 7 秒 9:16 同期声试镜。AI Video 李大娘人物卡默认展示两条新片及音频，L1、L2 折叠保留，试剪音轨未改。

验证: 请求与已确认稿哈希一致，各只用一张定妆照。两条 720×1280 有声，抽帧核对。远程转写起声分别为嗨、嘿，其余台词齐全，声音待用户听选。浏览器验证新旧片、音频、互斥播放及手机宽度，UI 88 项通过、构建通过。正片缺少 prompts.json，shot_pack sync 和 check 未完成。
费用: 两条 7 秒 720p Seedance 及两次远程转写，费用以媒体服务记录为准。

No conflicts found in: 原声试镜不影响整集听审与放行，保留既有候选和声线决定。


## Follow-up 483 — 2026-12-19 16:21:12
Source: user_input/follow_ups/202612.md - section 483
Summary: 李大娘正式选 L4，应用到人物卡及余杭两场对白和在用试剪，保留 H5、旧版与原始试镜。

Auto-updated:
- 《仙剑》李大娘选用 L4，角色卡、试镜声轨、对白排练与两场配乐预览已同步。保留此前声样与回执。

验证: 核对李大娘9镜正式参考与L4原声指纹。整集试听241.1秒，用户确认已听。排练用12句L4，第17镜远程任务状态未知，已注明旧声实为节奏占位，正式拍摄参考只用L4。
费用: 经服务补齐对白与转写，费用按实际请求日志，未知任务未重提。

No conflicts found in: 仅修改本剧素材与试听，未动其他剧或确认第二场拍摄。


## Follow-up 484 — 2026-12-19 16:21:45
Source: user_input/follow_ups/202612.md - section 484
Summary: 第一场木头剑正式镜头制作准备与交付，含实机背景音乐和媒体服务原创配乐，L4 更新后整集听审与第一场放行。

Auto-updated:
- 按用户整集听审回复仅拍摄《木头剑》第一场。李大娘 9 处声音参考全为 L4。22 条 Seedance 同期表演剪成 100 秒，混合游戏原曲和媒体服务新配乐《床脚那片木楔》，交付 ep01/previews/s1_cut_v3，附剪辑表、声音分轨和 22 镜跳转入口。

验证: 22 个原条回执独立，拍摄包 check 22 份通过。整场混音远程转写与独立回听后剪除重复问句，修正字幕和横闩，v3 独立复查可供用户审看。1280×720 全解码 2400 帧，音频 100 秒、-18.6 LUFS、真峰值 -1.1 dB。Chrome 实播及 22 处跳转高亮复测通过。部分原条远程转写未知，未视作通过，整场混音转写完整。
费用: 仅第一场正式视频 131 秒，22 份回执合计 2620 积分。剪辑修订未重拍。

No conflicts found in: 保留历史试剪与其他会话改动，第二场未拍，未对外发布、未代用户锁片。


## Follow-up 485 — 2026-12-19 18:55:55
Source: user_input/follow_ups/202612.md - section 485
Summary: 三例手部回归与图片自审

Auto-updated:
- s1_cut_v3 ST2、ST5、ST13 三例图片检出，逐项证据与对照图、测试和回放。仙剑剧级图片自审按肩臂连续、掌指朝向与接触、关节受力检查，审查单逐图评分并绑定首帧及插图指纹。未改成片或生成参考。

验证: 三例冻结证据对照原视频与出片记录通过。独立图审 ST2 20 到 95（转为待复核），ST5 100（交握落点条件性阻断），ST13 100（拍前图和成片帧阻断）。97 后端、18 前端、40 审查工具测试、构建、浏览器案例及报告核对通过。三例为已知负例，不推断泛化或整片通过。
费用: 4 次 Codex 独立图审，未调用生成服务，费用未回报。

No conflicts found in: （未单独核查）


## Follow-up 486 — 2026-12-19 18:56:07
Source: user_input/follow_ups/202612.md - section 486
Summary: 对比正式剪辑与原分镜，修正四镜手部动作及衔接，交回第一场审看。

Auto-updated:
- 第一场剪辑 v5。第 2 镜取枕边脸部，第 5 镜递手、扶床分切，第 7 镜笑骂接木剑，第 13 镜改为抬眼和问话。同步分镜、拍摄提示、机位、实拍帧、排练页面和相邻第 6 镜起手说明。保留历史原条。未重拍。

验证: 镜头资料包 22 份；四镜 485 帧与选段逐帧比对，其余 1915 帧与 v3 比对。独立观众复核 8 张目标图、8 张邻图和动态，按反馈将第 5 镜切点提前 9 帧至第 506 帧，再次独立复查通过。验证成片 100 秒，AAC 和 38 条字幕与 v3 哈希一致，Chrome 实播与 22 个时间轴按钮正常。
费用: 原有 Seedance 正式条本地重剪，未发新生成请求，额外积分为零。

No conflicts found in: 只修第一场。局部取景放大且第 5 镜扶床段轻微放慢，已保留上版，未对外发布，未代用户批准锁片。


## Follow-up 491 — 2026-12-19 19:20:11
Source: user_input/follow_ups/202612.md - section 491
Summary: 纠正 ST2 目标及重测图片自审

Auto-updated:
- ST2 更正到圆枕旁贴床侧右臂，放大、判题、评分及历史提示同步更正。仙剑增加 H4 双侧遮挡审查。原始 20 和 95 分评错对象，不纳入更正题。

验证: 新盲审 af9fe234d8d74ceea9998c81620e1f90 独立定位 A/B 右肩袖截断观感，两图待复核，检出 100。18 项前端、生产构建、冻结校验及浏览器通过。
费用: 一次独立图片审查，未生成媒体

No conflicts found in: （未单独核查）


## Follow-up 492 — 2026-12-19 19:20:48
Source: user_input/follow_ups/202612.md - section 492
Summary: 移除 ST5 案例和可运行配置，保留历史与制作原件

Auto-updated:
- 移除 ST5 案例、可运行配置与导航。保留原片和历史评分依赖的两张证据图。

验证: 旧链接回到目录，评分定义返回 404，历史报告仍可复核。18 项前端测试通过。
费用: 无生成

No conflicts found in: （未单独核查）


## Follow-up 487 — 2026-12-19 19:15:00
Source: user_input/follow_ups/202612.md - section 487
Summary: 删除第一场第 5 镜开头伸向鞋边的整段画面，直接接扶床，同步分镜、字幕、声音和时间轴。

Auto-updated:
- 第一场 v6 删除第五镜开头 18 帧。重接扶床到床脚，更新音乐、字幕、缩略图和分镜。

验证: 对照 v5 与原始帧，487→488 直接进入独自扶床，19–34 秒独立观众核验通过。全片 2382 帧、22 个跳转实测。
费用: 本地剪辑，无额外视频生成。

No conflicts found in: 保留 v5 和旧原片，未改变台词。


## Follow-up 488 — 2026-12-19 19:15:33
Source: user_input/follow_ups/202612.md - section 488
Summary: 用户授权第7镜单独重拍，改为较宽的中景，接第6镜视线再切木剑，合入删除鞋边镜头后的版本。

Auto-updated:
- 第一场第七镜重拍宽中景，接木剑，使用 L4 参考和新同期声，归入 99.25 秒 v6。

验证: 原条及全片远程转写，独立观众复核第 640–742 帧中景与 743–779 帧木剑，实测播放器。
费用: 按授权只重拍一条 7 秒，服务回执 140 积分。

No conflicts found in: 不改变其他正式条或向后续场次扩展拍摄权限。


## Follow-up 489 — 2026-12-19 19:17:33
Source: user_input/follow_ups/202612.md - section 489
Summary: 第二场有声可审预览，逐画面检查新评测及技能，核对声音、跳转、交付链接。

Auto-updated:
- 第二场五百文 22 镜 24 幅有声预览，更新接袋、白巾、门环和门边坐姿等六处画面。

验证: 以最新 H1 到 H4 独立逐图复核，24 张指纹与导出图一致。复核 ST2、13、17 冻结案例，40 项审查工具回归通过。没有重跑历史盲测。
费用: Codex 分镜与本地审看视频，未提交第二场正式镜头。

No conflicts found in: 保留前版听审音轨，H5 与 L4 不变。


## Follow-up 490 — 2026-12-19 19:18:26
Source: user_input/follow_ups/202612.md - section 490
Summary: 第一场成片与第二场试听画面独立接入现有 AI Video 左栏，核验评测入口及直达链接。

Auto-updated:
- 在影视改编左栏加入每场审看和第二至四场连看，保留统一故事板。游戏按剧内显式指定批次可提前查看，仍按序人工批准。

验证: 15 个前端用例、构建、75 项 API 与评测测试通过。Chrome 实测五入口选中、120 次镜头跳转与播放，另查实机逐页及人物试镜。
费用: 本地代码和浏览器验证。

No conflicts found in: 项目未配置时不改变左栏与既有相邻预览规则。未自动批准游戏场景。


## Follow-up 493 — 2026-12-19 19:23:39
Source: user_input/follow_ups/202612.md - section 493
Summary: 余杭第二到第四场实机采集与逐场有声故事板、验证和左栏入口

Auto-updated:
- 续 G002 存档副本主动查看道士二次对白和两位随从支线，登记 G003 与 G004，补两个竖幅试镜、四场总板、三场单看与连看。

验证: 实机入库 9 加 22 件。三场 51 张图全部独立复核，逐镜首中末帧和 3465 帧拼接核对。远程转写及六位说话人、四场分镜同步检查。
费用: 两位新人物独立试镜 5 秒与 6 秒，回执 100 及 120 积分。另有已审计图片及临时对白，未提交第 2 到 4 场正式条。

No conflicts found in: 保留用户存档与旧版本，停止于收起桂花酒。送餐后同署名随从的分词为改编推定，保留原字与画面。


## Follow-up 494 — 2026-12-19 20:13:25
Source: user_input/follow_ups/202612.md - section 494
Summary: 按本剧实机门槛头像补十张酒剑仙真人选角照，入原人物卡，保留现有正片人物

Auto-updated:
- 酒剑仙 J1–J10 十张独立试镜照放入 G003 试镜图库，附对照图及原图包。醉道士人物卡直达试镜，单人可直接并排看，实机人物可跳转本场头像对白。

验证: 目检十张 1122×1402 单人照，原图散列互异，下载与 ZIP 逐项核对通过。相关前端 29 项测试、构建、Chrome 人物卡进入图库、并排、刷新选择及实机对白通过。原卡仅增试镜入口，原场次台账版本不变。
费用: Codex 内置出图经统一脚本成功十次，费用未知，无视频及声音生成。

No conflicts found in: 未替换现有定妆、声音、三视图、故事板或预览。


## Follow-up 495 — 2026-12-19 20:39:14
Source: user_input/follow_ups/202612.md - section 495
Summary: 以酒剑仙 J1、J5、J10 为共同参考生成 J11–J20，保留首轮候选并在同一图库对比，不替换定妆。

Auto-updated:
- 以 J1、J5、J10 三张原图共同参考生成酒剑仙 J11–J20。G003 第二轮试镜图库前十张展示新照，接着可对照旧照。新增第二轮对照图和原图包，醉道士人物卡更新入口文字。

验证: 逐张检查 10 张 1122×1402 试镜照，三参考图与每次回执散列匹配。20 张均不重复，两个压缩包逐图校验，网络下载一致。浏览器初次验证的字符串脚本被 CSP 阻止，改用标准元素断言后，人物卡入口、二十张顺序、并排 J14 与 J10、刷新保留选择及实机对白均通过。
费用: Codex 图片经统一入口生成 10 张，费用未知，无视频和声音调用。

No conflicts found in: 保留首轮十张原图、旧试镜包、原定妆、三视图和影视改编内容，游戏素材版本不变。


## Follow-up 496 — 2026-12-19 20:50:36
Source: user_input/follow_ups/202612.md - section 496
Summary: 酒剑仙 J1 与 J17 共同参考，生成十张平视正脸候选 J21–J30，在同一图库保留旧图供对照。

Auto-updated:
- 酒剑仙以 J1、J17 为双参考，生成 J21–J30 平视正脸照，合入 G003 第三轮试镜。新增本轮十图对照和原图包，前两轮保留。另定位第一场剪辑 v6 并核实原导航、说明模块分工。

验证: 十张逐图目检正脸与目光，三十张文件散列互异。正式 request_log 的十次请求与结果、两参考和提示词均核对，图库三十张、J21 和 J17 并排、刷新保留选择、实机对白及两个压缩包通过。S1 实测从 3_影视改编点入，媒体哈希和长度 99.25 秒一致，22 镜及 1、7、12、22 跳转正常。
费用: Codex 图片生成 10 次，费用未知，未出视频及声音。

No conflicts found in: 仅新增正脸候选、更新选角入口，未替换定妆、分镜或剪辑，未调整 S1 导航。


## Follow-up 497 — 2026-12-19 20:59:04
Source: user_input/follow_ups/202612.md - section 497
Summary: 仅参考初选 J1 原图生成同一演员的一张正脸，供对照，不更换已有定妆。

Auto-updated:
- 仅使用 J1 原图生成独立正脸 JF1，在 G003 第四轮图库与原图放在一起，保留旧图与定妆。

验证: 目检平视正脸，核对首轮 J1 唯一参考与成果的请求日志、文件哈希及媒体读取。人物卡可打开并与新图比较。
费用: Codex 出图一次，费用未知。

No conflicts found in: 未换演员或替换定妆。


## Follow-up 499 — 2026-12-19 21:03:27
Source: user_input/follow_ups/202612.md - section 499
Summary: 以 J1 单独作参考再生成十张不同的正脸试镜图 J31–J40，另保留 J1 原图与单独正脸照用于比照。

Auto-updated:
- 以 J1 为唯一参考完成 J31–J40 十张正脸神态照。试镜图库容量扩大至 64，保留前 30 张及 JF1，新增试镜对照表与本轮下载。

验证: 十张逐图核对，每张 1122×1402，官方审计十次均使用 J1，下载包逐图散列一致。26 项后端和 57 项前端测试通过，构建成功，浏览器核验 41 张排序、并排看及试选保持。
费用: Codex 图片生成十次，费用未知，无视频或声音服务生成。

No conflicts found in: 旧定妆与试镜源文件保持不变。


## Follow-up 498 — 2026-12-19 21:00:00
Source: user_input/follow_ups/202612.md - section 498
Summary: 将 S1 正式剪辑独立归入 5_剪辑，3_影视改编的视频只展示分镜预览，保留原直达链接，核验左栏与实际播放器。

Auto-updated:
- 3_影视改编的视频只展示有声分镜。按当前 37 幅分镜和已有声音制作 S1 分镜预览，S1 正式剪辑 v6 独立归入 5_剪辑，原路径保留。分离审看导航与拍摄绑定文件，切换阶段即重置旧媒体，播放器区分分镜预览与剪辑审看。

验证: 57 项前端、26 项后端及生产构建通过。浏览器实测 5 个分镜预览、1 个剪辑入口和 22 镜跳转，来回切换 S1 视频源、标签和刷新定位正确。374 项原制作输入逐项核对，production_checklist gate 通过，未更改审核和授权。
费用: 本机将 37 幅已有分镜图和四场故事板的第一场现有音轨封装为预览，未提交新 Seedance 或音频服务任务。

No conflicts found in: 原标题归档保持，动态 v6 指纹及 URL 不变，保留原剪辑模块内容和既有试镜。


## Follow-up 500 — 2026-12-19 21:22:01
Source: user_input/follow_ups/202612.md - section 500
Summary: 采用酒剑仙 J39 制作一条 9:16 独立有声人物转身试镜及正侧背三视图，保留旧版、既有分镜和剪辑。

Auto-updated:
- J39 七秒 9:16 有声定妆试镜、正侧背视图及人物卡已保存，保留上一版。

验证: 核验视频流、关键帧、原声、转写与三视图，人物卡可播放。
费用: 提交一条人物试镜，实际点数以服务记录为准。

No conflicts found in: 只更新本剧酒剑仙人物卡和试镜，没有提交正片。


## Follow-up 501 — 2026-12-19 21:31:51
Source: user_input/follow_ups/202612.md - section 501
Summary: 替换出镜分镜和酒剑仙人物资产，重剪分镜预览，继续实机探访并制作 S5–S9 故事板与有声预览。

Auto-updated:
- S2、S3、S5、S6 中涉及酒剑仙的 17 镜按 J39 重做。实玩余杭补录 G005–G009，新增五场故事板和配音预览。

验证: 检查 17 镜的定妆引用及成片抽帧、49 镜连看和单场跳转，补了童谣和井台配音。
费用: 图片、临时语音和转写见本剧审计，无新正片。

No conflicts found in: 沿用已有场号及剪辑版本，不替换 S1 正式剪辑。


## Follow-up 502 — 2026-12-19 22:02:39
Source: user_input/follow_ups/202612.md - section 502
Summary: 逐镜核对 J39 人物和所有用图；通过媒体服务新增三个同句对比声样供选择，不替用户定声。

Auto-updated:
- 酒剑仙卡增加 A、B、C 同词试音和连听。

验证: 核验三份声样及转写、播放、J39 引用，前端 32 项测试通过。
费用: 三版即梦试音和转写按服务审计。

No conflicts found in: 用户可以随时切换试听，保留定妆原声。


## Follow-up 505 — 2026-12-19 22:14:33
Source: user_input/follow_ups/202612.md - section 505
Summary: J39-A 设为首选并替进分镜试听，保留其余备选。

Auto-updated:
- A 版作为当前审看偏好，酒剑仙十句预览对白重配并重混。

验证: 远程转写，核实十句来源、音轨、场次和第 1 集预览。
费用: 临时配音及转写按项目审计。

No conflicts found in: 保留 B、C 与定妆原声，没有代用户锁声。


## Follow-up 503 — 2026-12-19 22:09:58
Source: user_input/follow_ups/202612.md - section 503
Summary: 补齐有台词人物卡与9:16试镜，接第9场实机探索，制作第10至19场有声分镜。

Auto-updated:
- 完成 S10–19 的 87 镜故事板与连看，补齐适配角色卡、三视图和试镜，酒剑仙沿用 J39 暂用 A。

验证: 已对照原图和当前首帧逐镜审看。浏览器检查单场与跨场播放。铁臂神鹰三句仍只有字幕和配乐，S16–17 按回听校时。
费用: 出图与声音经已审计服务，未知请求只查询原任务。

No conflicts found in: 不更改第一场正式剪辑，未代替用户确认试镜或许可拍摄。


## Follow-up 504 — 2026-12-19 22:12:58
Source: user_input/follow_ups/202612.md - section 504
Summary: 按剧情落点分集，约五分钟，左栏分集审看。

Auto-updated:
- 影视改编保留同一总故事板，按剧情停顿分集，左栏单集与场次一起展开。

验证: 六组声画预览按分场切分，第一集 5 分 08 秒，其余均少于 5 分钟，第六集先看开头。
费用: 复用单场素材重编，未追加正式镜头。

No conflicts found in: 不重编号已有场次和正式镜头，保留原有跨场审看入口。


## Follow-up 506 — 2026-12-19 23:10:56
Source: user_input/follow_ups/202612.md - section 506
Summary: 接续河口存档，按剧情分集进行游戏取材与有声预览，优先处理新角色、空间和战斗细节。

Auto-updated:
- G020–119 一百场实机入库，20 组原声实录与三格取材板、三次复战、六组半速拆招、苏州原页。真人造型有声分镜推进到 S40，本批 S20–40 完成 21 场 135 镜。G041–119 仍为实机取材，需继续定妆和改编。

验证: 校验 103 条实录、37 条竖幅试镜和 77 个预览文件。浏览器核对 300 张取材定位与 531 张拆招定位，另存敌方 201 次动作。S20 一句声音状态未知，保留字幕音乐。
费用: 按已给授权进行人物短试镜、图片和临时音频制作。游戏原声与本剧配乐用于审看，没有追加正式视频拍摄。

No conflicts found in: 实机原片放在调研，资产卡按原分类，影视改编只放静帧预演，保留人工选择与正式剪辑。


## Follow-up 507 — 2026-12-20 05:43:24
Source: user_input/follow_ups/202612.md - section 507
Summary: 核对进度并续采苏州林家堡后主线，按剧情切分可审片段，推进真人分镜

Auto-updated:
- 接续 G120–G219 一百场。20 章 48分59秒剧情剪辑与分章三格板、完整实录、8 组拆招和同档复战对照入左栏分组。21 幅跨章影视构图剪成《一百文》，补充场景、人物原页、技能与道具资产。正式剧版静帧预演新增 S41–47 共54镜，分集到第七集。G048 后未逐场完成真人改编。

验证: 核验2338份新取材文件、83处战乐、双方988次动作原帧、37条试镜和136组预览。100场原片和剪辑共600个三格定位，507个拆招点，20分章、七个新场和两集预览浏览器试播。独立首帧审查、22个既有拍摄包与场板核对。前端相关23测通过，构建成功。
费用: 图片和对白调用已审计的项目服务，未追加正式Seedance拍摄，不估算实际扣费。S45及S47字幕按回听定位，S46第七镜以实景空镜回忆处理。

No conflicts found in: 保留原始存档、首次失败复战证据、定妆选择、审阅状态和原有导航路径。取材视频与真人分镜、正式剪辑分开。


## Follow-up 508 — 2026-12-20 08:47:53
Source: user_input/follow_ups/202612.md - section 508
Summary: 以游戏原画为准，为赵灵儿、林月如各生成十张同条件正脸候选照，在 AI Video 中供比较，保留现选角。

Auto-updated:
- 赵灵儿 Z1–Z10、林月如 Y1–Y10 各十张正脸试妆，挂人物卡与 G189 双人比较及整包下载。

验证: 核对原游戏头像和二十个独立图像指纹，浏览器逐张放大、跨角色并排、选择和压缩包校验通过。
费用: 经媒体服务审计生成二十张 Codex 图片，未提交新视频或配音。

No conflicts found in: 保留两人原定妆卡与声音，未代选。


## Follow-up 509 — 2026-12-20 08:50:23
Source: user_input/follow_ups/202612.md - section 509
Summary: 按游戏路线重采仙灵岛、水月宫，重做空间背景并核对人物卡与故事板引用，在资产库按地点和角度分层。

Auto-updated:
- 实玩重走莲池、宫外及殿内，按地名重分十四组，水月宫十七机位、莲池迷宫六机位，附三张路线图、原声录像和卡内定位回看，旧链接跟随新分类。

验证: 实机去重一百二十七帧，二十三张取景图全部放大核对，回看六张卡二十八个定位。前端四组四十九项与生产构建通过，首场二十二份镜头资料同步一致，场故事板检查通过。
费用: 二十三张经项目审计的 Codex 出图，三段本机实玩录屏合并，未生成正式镜头。

No conflicts found in: 保留原图和先前分镜、视频，更新场景卡主图，原始存档和录音留在本机。


## Follow-up 510 — 2026-12-20 09:20:29
Source: user_input/follow_ups/202612.md - section 510
Summary: 对照实机漂叶移动及原作场景，重制仙灵岛和水月宫气氛图，分清普通莲叶、行走叶与载人的渡水厚叶。

Auto-updated:
- 按实机滑行段落重做仙灵岛、水月宫取景，区分普通睡莲、绿色步道叶和赭金厚渡叶，新增踏上、滑行、转向三张李逍遥动作参考与逐点原声回看。

验证: 三组主图 5+9+17 张逐图看过，浏览器验证图片全部加载并定位至实机 39.6 秒。保留旧版关联分镜，22 份资料包同步与场故事板检查通过。
费用: 31 张 Codex 静帧均有请求与成功回执，实机回看使用现有原声，没有新增音视频生成。

No conflicts found in: 保留布景旧版、已选演员、原声与过去镜头，叶片厚度及水迹为本剧电影设计。


## Follow-up 512 — 2026-12-20 09:25:58
Source: user_input/follow_ups/202612.md - section 512
Summary: 按影视改编分集规划展示画面提示词与视频编译，保持实际制作路径及状态，保留旧导航。

Auto-updated:
- 4_Prompt 按模块 3 的七集组织首帧、插图和现有视频编译节点。逐集按场展示提示词和待编译状态，缩略图复用绑定同一首帧的预览。

验证: 浏览器逐集导航 90、77、49、40、63、43、34 镜。抽查第一、五、七集原图与首帧提示词、第 1 场编译入口。核对全部 396 张缩略图与首帧一致。6 组 63 项测试及生产构建通过。
费用: 前端读取现有制作记录，没有提交正式视频。

No conflicts found in: 未改制作目录和镜头编号，保留无分集剧的原入口、旧审稿与未分组资料。


## Follow-up 511 — 2026-12-20 09:22:35
Source: user_input/follow_ups/202612.md - section 511
Summary: 分别生成两组各二十张古装正面候选，按眼型脸型和气质筛选，保留首轮和角色卡。

Auto-updated:
- 人物第二轮正脸试妆各二十张，赵灵儿 Z11 至 Z30、林月如 Y11 至 Y30。姿态和眼神要求正直清澈，复筛后换入四张新候选。保留首轮和原定妆，提供编号总览和下载。嵌入式选角使用单独的校验接口。

验证: 网页实测逐张放大四十张、跨角色并排比较和下载。独立接口核对照片指纹，读取约 0.7 秒。26 项游戏素材后端测试、64 项前端测试和构建通过。
费用: 媒体服务留有四十四次 Codex 图片成功回执，角色各二十张进入第二轮。未提交视频或声音。

No conflicts found in: 沿用原游戏素材和人物卡，未替用户决定角色。选角只读路径不返回采集审阅记录，不改变原素材审核条件。


## Follow-up 513 — 2026-12-20 09:33:30
Source: user_input/follow_ups/202612.md - section 513
Summary: 仙剑页面性能诊断与优化

Auto-updated:
- 首页只取剧目和教学系列索引，按剧加载导航，文件夹逐层展开，镜头共用物理目录缓存，深链接自动定位。资产清单、游戏素材、审查单、工作流与人物定版状态按需读取，保留旧接口并补充回归测试。

验证: 后端目录相关 60 项、前端 10 文件 96 项和生产模式 Playwright 1 项通过，npm build 通过。本机 8766 Chrome 新上下文各测三次，故事板首图 1.86 秒、st2 首图 1.34 秒、S1 v3/v6 首帧 1.55/1.31 秒（中位数），两版均可跳转播放。修复前三个原测页面 18 秒仍在等待。配置、技能、工作流目录检查通过。
费用: 本地改动与测试，无收费服务调用

No conflicts found in: 沿用既有树和子目录协议，保留六模块、系列成员、过时标识和旧预览入口。


## Follow-up 514 — 2026-12-20 10:11:56
Source: user_input/follow_ups/202612.md - section 514
Summary: Z31到50、Y31到50按入围脸小幅变化，姥姥单独二十位强势候选。

Auto-updated:
- 赵灵儿 Z31–Z50、林月如 Y31–Y50、姥姥 L1–L20 共 60 张正脸试镜已生成并逐图查看，保留旧轮次、原图包和编号。

验证: 本机试镜 API 与浏览器实测 40 和 20 张原图，逐一打开大图，核对选人和并排比较。用户反馈面孔过近，后续按 §516 重选。
费用: 经制作服务审计调用 Codex 出图，未提交新视频或声音，实际费用以服务记录为准。

No conflicts found in: 保持原定妆和原作截图不变，版本分目录保留。


## Follow-up 515 — 2026-12-20 10:11:56
Source: user_input/follow_ups/202612.md - section 515
Summary: 按现行仙灵岛与水月宫主图逐镜换图，联动故事板、资产卡、提示词和旧版剪辑预览。

Auto-updated:
- S31 登岛至 S47 晨门的 123 幅故事板已同步 14 处背景。19 幅沿用新版取景，104 幅另绘，修正镜头参考、走位、资产卡、画面提示和 20 个视频预览。

验证: 47 场 396 镜主预览与分集素材联查，17 场故事板重建。逐镜抽查转码图与配音哈希，3 集及 17 个单场时长、字幕、AAC 音轨保持。浏览器核查 EP05–07、总故事板、导航。现有 22 份出片包同步通过。
费用: Codex 静帧经制作服务，复用原混音，本地重剪，未生成新声音或正式视频。

No conflicts found in: 保留 S31 出海及此前剧情、原演员和所有审批状态，旧版原图与视频均有快照。


## Follow-up 516 — 2026-12-20 11:00:16
Source: user_input/follow_ups/202612.md - section 516
Summary: 解除同一面孔锁定，保留服化和游戏神韵，对照脸型并更新试镜入口。

Auto-updated:
- 移除上轮正脸参考锁，按额宽、面长、眉弓与颧颌比例重新选角。赵灵儿 Z51–70、林月如 Y51–70、姥姥 L21–40 每位 20 张，新建三张选脸总览和两份按角色归类的原图包，人物卡直达。

验证: 逐张查看 60 张新图，浏览器按角色直达各 20 张，逐一打开 60 张大图并核对相应的原件、选中和双图对照，三个总览哈希核对，旧轮保留。
费用: 60 张均走 Codex 静帧服务并审计。无 Seedance、配音或音乐生成。

No conflicts found in: 姥姥的半妖感采用不同强度的蛇瞳和局部鳞纹。未锁定候选人，正片与故事板保留试片演员。


## Follow-up 522 — 2026-12-20 13:39:32
Source: user_input/follow_ups/202612.md - section 522
Summary: 媒体模型与调用能力核对升级

Auto-updated:
- 核对 Dreamina Windows CLI 1.4.22 已与官方包一致。独立媒体服务更新 Seedance 2.6/Flash 文生视频、Seed Audio 1.5、Seedream 5.5、CLI 5.0Pro、ElevenLabs、Suno 与 Rodin 新任务默认版本和校验。制作端同步图片、配音回执与历史展示，保留旧任务和 CLI 多参考 2.5。

验证: 媒体服务含 Suno 分批回归 302 通过，Windows 符号链接权限导致 1 跳过。制作端 14 通过，前端构建通过。隔离 API 已核对新目录，自动审批拦截了空闲重启，当前 8771 仍返回旧目录。未进行真实付费验收。
费用: 仅目录查询与离线测试，没有提交付费生成。

No conflicts found in: （未单独核查）


## Follow-up 517 — 2026-12-20 13:04:10
Source: user_input/follow_ups/202612.md - section 517
Summary: 保留脸型差别，提升两位女主的古典美，降低姥姥妖化，更新人物试镜和web总览。

Auto-updated:
- 人物选角归档 Z71–90、Y71–90、L41–60，保留原始编号和试妆来源。

验证: 三组各二十张，网页总览及各组选图可访问。
费用: 出图见归属请求记录，无正式视频。

No conflicts found in: 旧候选留档，后续定角进入主卡。


## Follow-up 518 — 2026-12-20 13:11:02
Source: user_input/follow_ups/202612.md - section 518
Summary: 按叙事节拍重排反应、动作与台词画面，做可回看对照的多机位样片。

Auto-updated:
- 七集预演加入反打、动作细节、近景和表情切换，保留镜头级时间线。

验证: 47 场 396 镜，分集 441 个剪辑段，分集时点连续，逐镜插图及提示词存在。
费用: 沿用实机与现有对白，视频本地剪辑。

No conflicts found in: 拍摄版与预演分开，未锁片。


## Follow-up 519 — 2026-12-20 13:17:58
Source: user_input/follow_ups/202612.md - section 519
Summary: 复核实机节奏，原创梦境与传剑特效段落，结合已有素材试剪并从剧内预览。

Auto-updated:
- 梦中失剑与十里坡授剑采用可编辑白模，增加单独动作预览入口。

验证: 浏览器播放 6.5 秒及 35.75 秒白模，逐帧相机信息与画面帧数一致。
费用: 本地 Blender，未提交正式镜头。

No conflicts found in: 依后续指示旧特效试剪退出当前入口。


## Follow-up 520 — 2026-12-20 13:22:25
Source: user_input/follow_ups/202612.md - section 520
Summary: 核对游戏多角度还原服装，以定角照出角色资产和竖屏试镜，林月如新一轮单独上架。

Auto-updated:
- Z75 与 L57 发布人物卡、三视图和竖屏静帧试装。灵儿蓝衣过腰，姥姥收淡妖化。

验证: 两条试装均为 1080×1920、7.5 秒，检查画面与声音轨。
费用: 图像见审计，试装沿用原声。

No conflicts found in: 原造型留档，人物试装未制作动态表演。


## Follow-up 521 — 2026-12-20 13:25:00
Source: user_input/follow_ups/202612.md - section 521
Summary: 按实机事件重排战斗的起因、用物和回收，连到山神庙传剑。

Auto-updated:
- 林中两战串起忘魂花、红果、调息、断藤，荷叶线路加入承重和六击断锤。

验证: 第五集与两条独立动作参考浏览器播放、跳转，核对战斗剪辑与参考。
费用: 本地剪辑，延用旧声轨。

No conflicts found in: 十里坡单独预演，未提前并入仙灵岛。


## Follow-up 523 — 2026-12-20 13:40:09
Source: user_input/follow_ups/202612.md - section 523
Summary: 换二十副新面孔，以明艳清正、舒眉含笑和自信仪态取代严厉感。

Auto-updated:
- 林月如明艳英气方向重新选角，YR1–YR20 写入 G189 选角。

验证: 20 个候选留档，选中的 YR17 与原图指纹一致。
费用: 出图按人物资产归属记录。

No conflicts found in: 使用最新选定编号。


## Follow-up 524 — 2026-12-20 13:43:13
Source: user_input/follow_ups/202612.md - section 524
Summary: 分离旧特效试剪与正式出片输入，重新排开场、制作白模和机位参考，保留待审状态。

Auto-updated:
- 开场 6.50 秒梦境硬切卧房，河埠和鱼摊移至 S14。四份 Blender 工程与动作参考归包。

验证: 白模 4084 帧，四条网页回放与左栏入口正常，压缩包完整性通过。
费用: 本地渲染，未交 Seedance。

No conflicts found in: S1 正式剪辑保留旧版，白模供制作参考。


## Follow-up 525 — 2026-12-20 13:46:30
Source: user_input/follow_ups/202612.md - section 525
Summary: 核对上岛武器及阶段，统一长剑轮廓，同步动作分镜、预览和提示词的引用。

Auto-updated:
- 道具单品与装备顺序入库，重绘五张长身佩刀分镜，更新提示词和镜头参考。

验证: 核验 849 条参考摘要，S1 资料包 22 个一致，47 场组板最新。捕兽夹、梅花镖仅实机来源，佩刀沿用购买特写。
费用: 35 张新物件或效果图及五张分镜见请求日志。

No conflicts found in: 未覆盖历史实机来源和旧审计。


## Follow-up 526 — 2026-12-20 13:51:53
Source: user_input/follow_ups/202612.md - section 526
Summary: 以最新确认的 YR17 重建正侧背及人物卡，准备竖屏造型预览。

Auto-updated:
- 采用用户更正的 YR17，制作人物卡、正侧背、含笑近景和 8 秒试装剪辑及下载包。

验证: 核对选角摘要、交领、白披肩、高马尾、服饰三面。浏览器播放 1080×1920，8 秒 192 帧，原声轨与压缩包可读。
费用: 静帧剪辑沿用旧试镜声音，未生成动态表演。

No conflicts found in: 保留旧卡和旧试镜记录，不采用 YT17。


## Follow-up 527 — 2026-12-20 14:13:24
Source: user_input/follow_ups/202612.md - section 527
Summary: 核对 G001 实机时轴，替换开场与镜头参考，重做 YR17 习武造型。

Auto-updated:
- 核对 Pal98 3.AVI 原片，梦境改为 17 幅图与 4 段提示词，按 517 帧的时点衔接李大娘。第一场与首集、整集听审、人物卡和物件卡同步更新。

验证: 梦境 34.466667 秒。首集 335.6 秒。网页实播与抽帧核对。47 场 399 镜，861 条参考文件摘要一致，S1 全部 25 包核对通过。
费用: 图像见作品归属日志。未提交 Seedance，人物试装沿用旧原声，静帧剪辑供审看。

No conflicts found in: 原镜号 st2–22 保持，st23–25 紧接 st1。旧片保留。


## Follow-up 528 — 2026-12-20 14:14:29
Source: user_input/follow_ups/202612.md - section 528
Summary: 暂停授剑白模，撤出活跃预览和参考，保留源工程。

Auto-updated:
- 暂停御剑术白模，撤下预览、导航与制作引用，保留原始 Blender 工程。其余两段岛上动作另行归包。

验证: 实测左侧跨场连看无御剑术白模。现行脚本与预览索引未检出旧动作视频链接。
费用: 无新增生成。

No conflicts found in: 待用户指导，不续作授剑白模。


## Follow-up 529 — 2026-12-20 14:24:37
Source: user_input/follow_ups/202612.md - section 529
Summary: 收集走动、战斗和走位的多角度实机图，核对裤子与靴色后返修 YR17。

Auto-updated:
- 重读实机原始帧，核对林月如白裤与紫色短靴，更新 YR17 肩袖、开衩衣摆、腰带、三视图、剧照、试装与人物卡实机对照。

验证: 12 场取样 120 帧，含一对静止相同帧。精选 12 张原图与 3 组放大图。网页核对正面形象、实机栏与 1080×1920 试装的可播放性。
费用: 新定妆图及原图参考见资产请求日志，原声沿用旧试镜。

No conflicts found in: 旧衣装保留在历史目录，现行人物卡只用白裤紫靴。


## Follow-up 530 — 2026-12-20 14:34:58
Source: user_input/follow_ups/202612.md - section 530
Summary: 保留 YR17、白裤和紫色短靴，改为不透光白色窄长袖完整覆盖肩臂到腕，更新全套造型预览。

Auto-updated:
- YR17 改为肩头至手腕全覆盖的白色长袖。更新正侧背、近景、演武场、主卡和静帧试装。

验证: 检查五个视角的肩袖接缝、袖口与护腕。浏览器实播 1080×1920、8 秒。
费用: 图片请求记录于角色资产。保留旧声轨，未提交新视频生成。

No conflicts found in: 仅修改剧版定妆，原游戏对照原样保留。


## Follow-up 531 — 2026-12-20 14:35:59
Source: user_input/follow_ups/202612.md - section 531
Summary: 结合女性游泳运动员的例子，按肩背稍壮处理，长袖保持遮肩至腕，武器不变。

Auto-updated:
- 根据女子游泳运动员的参照将剑理解为肩，稍微加宽肩背，加强上臂线条。选角、武器、长袖白裤紫靴继续沿用。

验证: 核对正侧背、表情与演武场图，三视图来源一致。25 个已编译资料包正常，47 场组板当前无月如出场。
费用: 新图与中间图请求已核验，完整包和预览链接可访问。

No conflicts found in: 保留原造型与实机资料。没有更改武器形制。


## Follow-up 532 — 2026-12-20 14:51:01
Source: user_input/follow_ups/202612.md - section 532
Summary: 核对六场可制作范围与闸门，整合实拍、分镜和双来源配乐，生成可审看的剪辑。

Auto-updated:
- 《仙剑奇侠传》EP01 六场 720p 混剪审看 v1 已挂到 5_剪辑。开场梦境直切第一场 v6 卧房既有动态段，第二至六场使用新版有声分镜，合入游戏音乐及三首即梦器乐。补录 H5 与 J39-A 共三句。

验证: 检查 109 段抽帧，校验 7 段输入及整集文件指纹。全片解码通过，声画同为 335.367 秒，-19.0 LUFS，真峰 -1.7。浏览器从左栏打开，13 次跳转、五处跨场与片尾播放通过。独立上下文启动达到日志上限，未独审、未作全片远程转写、未锁片。
费用: 媒体服务生成即梦音乐 2 条和 SeedAudio 对白 3 条，均有审计。用户已授权整集 720p，未新增 Seedance 任务，待用户提供角色原始参考及新版出片前检查。

No conflicts found in: 仅新增本集候选、音频与剪辑导航。保持模块 3 的有声故事板、原有剪辑和原片不变，未代签出片检查。


## Follow-up 533 — 2026-12-20 15:48:44
Source: user_input/follow_ups/202612.md - section 533
Summary: 复核 EP01 原始参考、授权、整集当前审查与实际可提交范围；处理可独立完成的出片检查。

Auto-updated:
- 核实工作区已有游戏来源、93 个首帧和用户 720p 指令，补齐 EP01 第 2 至 6 场 68 份本地资料包，使用 L4、H5、J39-A。修正首场四镜制作时长字段，保持剪辑时长。绑定本版 1536 个输入，按本集 72 镜待拍、21 镜已有动态剪辑记录。

验证: 同步、复查均 ok 93，浏览器从 4 进入 S2 st8 完整资料包，核对 95 条来源及 G001–G006 实机。出片检查已完成五项，仍缺冷眼观众、素材使用确认、当前听审与最终放行。
费用: 视频任务 0，未扣视频积分。独立上下文无法启动，仓库同运行时独立审读超时未审，保留实际尝试记录。

No conflicts found in: 没有改动或重出第一场已有条。九项清单未放行，用户的制作指令原文已记录，没有代签听审、独立审稿或锁片。


## Follow-up 534 — 2026-12-20 16:04:07
Source: user_input/follow_ups/202612.md - section 534
Summary: 记录 EP01 审听及用户所供 Pal98 原始素材的使用确认，恢复同版本独立审查，按已确认的 720p 范围推进正式出片与剪辑。

Auto-updated:
- EP01 完成独立图文审看和 720p 出片。Seedance 2.5 新拍 72 镜，保留已返修卧房 21 镜，按 6 场 109 个画面段剪成《三更之约》审看版。5_剪辑已链接 ep01_seedance_720_v1，保留原审听版。

验证: 核实 72 个不同受理号、原片、资料包及音轨。成片 1280×720 共 10061 帧，113 条字幕，游戏原声、三段即梦配乐、SeedAudio 补录与同期动作音。浏览器实测 21 个切点、全部 5 处换场、片尾和左栏入口，未检出异常黑屏、冻结或长静音。动态版待用户审看，未做整集远程转写、独立锁片审或发布。
费用: 视频回执 7340 积分。另有四次声样上传被误判零秒，均按原号查实上传失败且无计费回执后重传，未重复提交已受理镜头。

No conflicts found in: 两份导航数据仅调整剪辑首项，保留原出片清单快照及全部原始收据，其余 1534 个已绑定输入和审查证据核对未变。授权仅适用本次 EP01，未重拍原卧房。


## Follow-up 535 — 2026-12-20 18:52:24
Source: user_input/follow_ups/202612.md - section 535
Summary: EP01 确定性回归与整集分镜复审

Auto-updated:
- 重做首集有声故事板及主表演和补拍资料。Test Case 全部独立左栏入口，24 套材料，19 条独立程序回归，旧审查保持原始口径。修改分镜原编号跳转及音频版导航。

验证: Chrome 逐条核对 24 入口和对照图，19 包各在仓库外运行两次；85 项前端测试、类型与构建通过。118 包同步核验，生产检查 19 条，无异常；93 镜播放器抽测 21 次定位，未提交真人重拍。
费用: 本地制作，无收费生成

No conflicts found in: （未单独核查）


## Follow-up 536 — 2026-12-20 19:29:45
Source: user_input/follow_ups/202612.md - section 536
Summary: 逐例解释定位、期望、判定条件和评分边界

Auto-updated:
- 为每个独立案例增加输入、缺陷说明、期望、逐项判据及判定边界。程序检查并列展示两侧证据，人工评审列明权重和各分值要求。独立包内附同版说明。

验证: 24 个包逐文件核对，19 条脚本在仓库外各运行两次，均拒绝负例并接受正例。5 条人工类只核对定义、标尺和证据，不登记人工通过。

No conflicts found in: （未单独核查）


## Follow-up 537 — 2026-12-20 19:32:48
Source: user_input/follow_ups/202612.md - section 537
Summary: 用例按问题命名和解释，去除对原剧镜号的依赖

Auto-updated:
- 左栏及正文移除剧名、集号与镜号，原三条按镜号命名的链接改为按问题命名，旧地址跳转保留。

验证: 浏览器逐条进入 24 条左栏用例，核对页面仅加载自己的材料，并验证三个旧链接均可跳转。

No conflicts found in: （未单独核查）


## Follow-up 539 — 2026-12-20 19:44:00
Source: user_input/follow_ups/202612.md - section 539
Summary: 用通用制作任务、输入与规则解释每条案例，拍摄样本仅作证据，修正白瓷壶错配的画面描述

Auto-updated:
- 为 24 条独立用例提供可脱离原作阅读的制作任务、已知输入与角色关系。道具参考图改用上传包实际图片，指明托盘、菜和灶台的干扰，修正原先人物与表情误述。非视觉检查把场面示意与证据分开。

验证: TypeScript 与 Vite 构建通过，相关六组前端测试 81 项和准入测试 17 项通过。浏览器复核全部 24 个页面与白瓷壶图片，验证下载包内容和本地一致。

No conflicts found in: （未单独核查）


## Follow-up 538 — 2026-12-20 19:34:18
Source: user_input/follow_ups/202612.md - section 538
Summary: 制定并执行 Eval Suite 统一用例准入与存量审计

Auto-updated:
- 在项目 README 和 spec 制定统一准入标准。保存、复制回归、创建运行和前端构建均校验。27 条任务通过，3 条旧绑定隔离，增加复跑记录与审核工具。

验证: 24 个独立下载包核对通过，19 项成对脚本各独立复跑两次。128 项后端、47 项前端和 10 项双模式端到端测试通过。未把语义量表当成自动验收。
费用: 本机复跑，无外部调用

No conflicts found in: （未单独核查）


## Follow-up 540 — 2026-12-20 19:51:31
Source: user_input/follow_ups/202612.md - section 540
Summary: 通用测试定义与原始样本绑定分离，目录和准入按通用命题进行

Auto-updated:
- 将 27 条通用定义与样本绑定和具体量化判据分离，校验专名、镜号与路径，样本背景默认折叠。

验证: 全量准入、定义污染反例、网页与下载材料检查通过。
费用: 本机验证

No conflicts found in: （未单独核查）


## Follow-up 541 — 2026-12-20 19:53:37
Source: user_input/follow_ups/202612.md - section 541
Summary: 每个通用用例有稳定编号及直达链接，保留历史深链和相同样本下的不同任务

Auto-updated:
- TC-0001 至 TC-0027 对应独立永久地址，兼容历史链接。共用材料的检出与制作任务独立定位。

验证: 开发和生产模式验证旧地址重定向、刷新、独立任务及报告回链。ID 格式和唯一性测试通过。
费用: 本机验证

No conflicts found in: （未单独核查）


## Follow-up 542 — 2026-12-20 19:54:16
Source: user_input/follow_ups/202612.md - section 542
Summary: 每条任务单一主测对象，按输入类型导航并收起非评分证据

Auto-updated:
- 按单一主测对象分八类，新增可分享的筛选地址。Prompt 主显正负例原文，图片主显画面，生成请求单列。

验证: 主测类型校验、分类筛选与零读取测试、Prompt 与图片证据聚焦端到端测试通过。前端构建成功。
费用: 本机验证

No conflicts found in: （未单独核查）


## Follow-up 543 — 2026-12-20 20:09:28
Source: user_input/follow_ups/202612.md - section 543
Summary: TC-0019 盲计数、独立数值判定与可复算的多维评分

Auto-updated:
- TC-0019 单一白釉壶配对盲审。复用 pregen 世界物理 P2、P3 单帧道具检查并按事实、位置、一致性和检出四维评分。色块脚本单独校验样本，原图保留。

验证: 实际盲审原答计数 2 和 1。Python 复算 100/100，验证器专项通过，通用 gate 仍为 inconclusive。运行 0e0565a8bf7f4295a69d95f1685a5348。未做完整成片质检。
费用: 独立 Codex 观察及本地复算，无媒体生成

No conflicts found in: （未单独核查）


## Follow-up 544 — 2026-12-20 20:15:06
Source: user_input/follow_ups/202612.md - section 544
Summary: 统一观察、分档、确定性裁决和前端准入，覆盖全量并区分样本与流程判定

Auto-updated:
- 标准 v2 和 27 条用例绑定 10 套评分表，分离观察记录、分档计分和纯 Python 决策。缺证不判，准入校验维度、权重、等级、关键项和实现匹配。新建通用观察复算入口。

验证: 24 包全检，19 对脚本双次复跑，27 条准入，隔离 3 条历史绑定。153 项后端测试，48 项前端测试和 12 项双模式端到端测试通过。仅 TC-0019 新做出片前观察回放。
费用: 本机检查

No conflicts found in: （未单独核查）


## Follow-up 545 — 2026-12-20 20:16:24
Source: user_input/follow_ups/202612.md - section 545
Summary: 统一短句和固定信息层级，分开样本要求与验证器表现

Auto-updated:
- 前端常显简明标准。统一测什么、期望、观察什么、如何计分和怎样通过。分档直接列出条件和分数。样本背景与细则按需展开。

验证: 前端构建、用例页、运行报告与生产和开发两种浏览器入口通过，已核对 TC-0019 页面截图。
费用: 本机验证

No conflicts found in: （未单独核查）


## Follow-up 546 — 2026-12-20 20:39:12
Source: user_input/follow_ups/202612.md - section 546
Summary: 为图片用例增加适用范围和独立视觉观察，按画格检查两类人数并由 Python 复算

Auto-updated:
- 10 条图片用例声明用途。TC-0020、TC-0021、TC-0022 先盲判类型，再独立逐格数真人和白模，Python 核对标注、分档和裁决。页面分开呈现参考标注与实测，保留样本机检。

验证: 10 张图两轮独立观察，三组人物盲测均 100 分。漏数仍拦对仅得 85 分，未知人数不计分。24 包、27 条准入通过，隔离 3 条历史绑定。174 项后端、48 项前端、14 项双模式浏览器测试和构建通过。验证范围限这些样本。
费用: 独立观察与本机复算，无媒体生成

No conflicts found in: （未单独核查）


## Follow-up 547 — 2026-12-20 20:56:43
Source: user_input/follow_ups/202612.md - section 547
Summary: EP01 用真实反例核验检测，迭代有声预览与故事板，区分审看图与生成参考

Auto-updated:
- EP01 S1–S6 以 183 张调度图重排 93 镜，更新 25 段主表演与补拍资料包，产出 05:35 带声字幕预览。故事板区分仅供审看和按真实清单编号的主表演及补拍参考，整集与各场入口回到影视改编左栏。

验证: 19 组独立反正例双跑、19 条生产规则、118 个资料包、6 组补充反例、549 个视频采样、两版各 93 镜跳转与 612 份参考图片核验通过。前端类型、构建和 87 项测试通过。其余 5 个用例仅核对定义。独立审看任务因日志容量上限未启动，未进行实拍及锁片。

No conflicts found in: （未单独核查）


## Follow-up 548 — 2026-12-20 23:13:04
Source: user_input/follow_ups/202612.md - section 548
Summary: 增加以连续提示词或图片为判据的确定性回归例。

Auto-updated:
- 在 ai_videos/_internal/eval_cases/ 新增 TC-0028 至 TC-0035 八个独立材料包，更新 specs/development/ai_video_management/_internal/eval_suite/ 的 definitions、image_scopes、admission、workspace、replays。分四段原始 Prompt 或四张连续调度图检验逃避动机、对手入画、撞停脱离、换物和物件归位。逐例给出正反材料、判据、适用边界与独立脚本。未改正片。

验证: 八包校验通过，隔离复跑两轮均拒绝负例、接受正例。40 项附加输入检查符合预期。35 条准入通过，另有 3 个历史绑定隔离。Eval 后端 163、前端 56 项通过，生产构建通过。Chrome 实测 8766 左栏逐条打开 8 页，校对样本、Rubric 及下载包摘要。规则限定中文句式或固定色标机位，未验证任意写实画面。
费用: 本地验证，无收费生成

No conflicts found in: （未单独核查）


## Follow-up 549 — 2026-12-21 08:37:43
Source: user_input/follow_ups/202612.md - section 549
Summary: 复核公共用例并在准入和展示链路执行通用性检查

Auto-updated:
- 复核原 35 条公共用例，保留 13 条。移除 22 条剧情、导演偏好、指定物件或剪辑版本特例，在 retired.json 保留原始证据绑定与理由。common_review.json 对照两个用途、合法变化和精确版本。后端、发布及前端接入准入检查，脚本复核单独固定，旧报告只能追溯。同步项目 README、规格、前后端及浏览器测试。

验证: 后端 197 项、前端 36 项、生产模式端到端 7 项通过，前端构建成功。11 个独立包完整，6 组成对脚本各两次隔离复跑一致。Chrome 验证 13 个公开页和 22 个下架地址，工作区不含下架绑定，历史 TC-0019 与 TC-0021 评分可复算。跨剧语义仍由审查人核对。无正片改动。
费用: 本地校验，无收费请求

No conflicts found in: （未单独核查）


## Follow-up 550 — 2026-12-21 13:07:08
Source: user_input/follow_ups/202612.md - section 550
Summary: 将人体结构与姿势用例分组，逐条明确期望和评分依据

Auto-updated:
- 图片下按已有 anatomy 判据归入人体结构与姿势，TC-0003 至 TC-0005 明确画面期望、应检出的问题、可接受的变化与各档依据。保留冻结输入与历史评分，拦截或补证列为关键项。

验证: 独立通用性复核并修订，原图、手部样本校验和 32 份独立下载包复核通过。现有 13 条公共用例通过准入。
费用: 本机核对与独立复核，无媒体生成

No conflicts found in: （未单独核查）


## Follow-up 551 — 2026-12-21 13:15:34
Source: user_input/follow_ups/202612.md - section 551
Summary: 评测引入独立测量记录与 Python 计分，人体结构三例接入

Auto-updated:
- 13 条在用用例统一两阶段界面。七类测量各允许零至多项。独立原文提取保留证据位置、关系、来源、核验状态和不确定性。Python 按独立策略复算，Runner 与报告同时展示。新增记录与版本校验。

验证: 211 项后端、50 项前端、18 项生产版与开发版端到端测试以及前端构建通过。两步 CLI 复算通过。TC-0003、0004、0005 原始审查答复按新策略复算分别为 70、100、100，未重跑图像验证流程。未对提取者进行大样本校准。
费用: 独立原文提取与本地 Python 复算，无收费服务请求

No conflicts found in: （未单独核查）


## Follow-up 552 — 2026-12-21 13:41:51
Source: user_input/follow_ups/202612.md - section 552
Summary: 逐项展示测量表与正反例，校验测量范围

Auto-updated:
- 13 条在用用例以单表展示类别、测量项、评分用途和整组 FAIL 与 PASS 示例。未使用的类别只在表下列出。人体姿势三例从 31 项缩到 25 项，空景盲测不再采集白模颜色。补充无用字段与示例判定校验，复用历史记录。

验证: 215 项后端、50 项前端、18 项两种模式浏览器测试及构建通过。32 包与手部样本复核通过。三条原答复算结果不变。已核对 TC-0004 表格截图。示例为预设对照，未执行新图像盲审。
费用: 本机验证，无收费服务请求

No conflicts found in: （未单独核查）


## Follow-up 554 — 2026-12-21 14:02:12
Source: user_input/follow_ups/202612.md - section 554
Summary: 为侧卧右臂用例添加独立正例，替换并排的局部放大对照

Auto-updated:
- TC-0004 v5 用另一版侧卧原帧作 A 正例，保留 B 缺陷帧。首屏并列两张原图，送审白名单、下载包、测量和关键项同步。区分旧版单图和新版双图报告，防重复图、误拦、漏检。

验证: 逐帧核对两份原视频及 8766 返回的图片；独立双图盲审与独立原文提取后 Python 复算 100/100，运行 9ca519054bd94143b971d3eb15eeca54。旧通用判定仍为无法判定。准入 13 条，后端 222、前端 50、双环境 E2E 20 通过，构建及配置、技能、工作流检查通过。
费用: 复用已有视频帧，未请求媒体生成。

No conflicts found in: （未单独核查）


## Follow-up 553 — 2026-12-21 13:50:08
Source: user_input/follow_ups/202612.md - section 553
Summary: 区分审片图、空间调度图和身份道具参照，验证实际入包文件与用途。

Auto-updated:
- 将真人故事板与生成用图分开标识，按原始图、方向、用途、镜头、上传文件逐项检查。修订 TC-0006 和 TC-0007 的独立正反例、评分标准和重复回放，修复分镜引用与排序。

验证: 两个冻结包校验通过，重复回放判定一致。公共用例准入检查通过 13 条，资料包相关测试 12 项通过，管理端后端 204 项通过。EP01 已编译的 118 个资料包同步及校验通过。

No conflicts found in: （未单独核查）


## Follow-up 556 — 2026-12-21 14:33:02
Source: user_input/follow_ups/202612.md - section 556
Summary: 在原人物卡中增设完整试装卡、三视图与多组表情横向对比，独立标注仅供选角审看。

Auto-updated:
- 在人物卡内支持试装方案并排预览、按角度和表情切换以及原图放大。李逍遥 X48 和赵灵儿 ZL10 各三版完整视图，审看用图单独保存。ZL10 A 原版试镜、三视图及对应声样已归档。

验证: 前端 90 项测试通过，生产构建通过。实际浏览器逐项检查两张人物卡的 18 组、55 张图片、放大、视频播放、390 像素宽度排版与两个原图包。图片哈希与 EP01 已获准入包的图片均无交集。

No conflicts found in: （未单独核查）


## Follow-up 555 — 2026-12-21 14:15:36
Source: user_input/follow_ups/202612.md - section 555
Summary: 仙剑配乐对照与选用

Auto-updated:
- projects/ai_video_management 的 README.md、apps/api/container.py 与 routes/game_capture__route.py、libs 中 game_music 的实体、读取、写入、命令、查询、apps/ui/src/components/{GameMusic.tsx,GameMusic.css,DramaPage.tsx}、lib/continuity.ts 与 tests/{test_game_music.py,test_api_write_origin_guard.py} — 原声和两版采样对比，按曲持久选择，按集场导出可核对的剪辑清单。

验证: 构建成功，UI 回归 40 项通过。实测桌面、窄屏、三版切换、分集过滤和全量解码。模拟三种选择各 47 场并验证错集拒绝。API 联合测试 83 通过，12 个既有 evals 相关失败涉及 starter 资料准入和 measurements、rubrics 测试覆盖，音乐选版及来源保护通过。未写入用户偏好。

No conflicts found in: （未单独核查）


## Follow-up 558 — 2026-12-21 15:59:18
Source: user_input/follow_ups/202612.md - section 558
Summary: 在实机音乐页提供同一开头先 A 后 B 快速对听，保持选版和剪辑独立。

Auto-updated:
- 在曲库新增同起点 A B 快速对听，可中断，切曲停止，不改选版。

验证: 前端构建完成，相关 40 测试通过，Chrome 实测 031 先 A 后 B 均从零播至约 8 秒、停止及换曲，桌面移动布局和 114 份浏览器音频解码通过。

No conflicts found in: （未单独核查）


## Follow-up 557 — 2026-12-21 15:55:20
Source: user_input/follow_ups/202612.md - section 557
Summary: 补拍提示词省去已指定的关键应对动作，保留起因和后果却使意外失去来由。加入可独立复跑、允许合法省略的提示词用例。

Auto-updated:
- 新增 TC-0036 提示词关键反应缺失，独立对照包、可迁移性复核、分档测量与复跑记录接入左栏。文字样本的配图改用对应说明。判定仅用于已明确锁定表演句的任务。

验证: 独立包校验及双次隔离复跑、全量准入14例、220项后端与52项前端用例通过。构建成功，浏览器核对详情12项文字和两张示意图。另将相同检查用于主稿与补拍稿，原稿放行、删句拦截、备注不算动作、错序未通过。

No conflicts found in: 未启用退役剧情用例。未规定必须出现的反应时不适用。


## Follow-up 560 — 2026-12-21 16:24:48
Source: user_input/follow_ups/202612.md - section 560
Summary: 核对上架样本和页面，提交可验证的正反例契约及迁移清单

Auto-updated:
- 提交 test_case.schema.json 评审稿、图片与提示词样例、schema-review.md。按用户先 review 要求，暂不发布新门禁或更改在架数据。版本 24 有 6 条缺合格对照，8 条有成对材料。

验证: 核对 14 个页面和现有输入，TC-0004 实际载入两张原图。JSON Schema 2020-12 自检、两个样例的正反测量复算、30 个反向测试通过（24 个结构、6 个跨字段）。现行准入、技能、配置与工作流检查通过。
费用: 仅本地验证，未调用付费生成。

No conflicts found in: （未单独核查）


## Follow-up 559 — 2026-12-21 16:18:23
Source: user_input/follow_ups/202612.md - section 559
Summary: 将 TC-0036 的期望、问题和判分说明改成送货员刹车的直白对照。保留判据与样本。

Auto-updated:
- TC-0036 的逐字保留测试退出公共列表，历史快照保留。新增 TC-0037，用同样马上刹车、停车需要 4 米的两段独立原稿，对比剩余 10 米和 2 米的撞车结果。只用原文标出的事实，示意图不计分。第一场有声故事板更新开场配乐、鬼婆与 st16 两个表演角度，保留旧剪辑。

验证: 两轮重放一致，14 条通过准入，独立包校验通过。232 项 Python 测试、52 项前端测试通过，已构建并核对网页。118 份资料包一致，第一场 33 份引用隔离通过，单场、整集、全剧三个入口抽查及左侧导航实点通过。

No conflicts found in: 场景审看图不进生成资料包。测试只适用于明确停车条件，不要求剧本写数字，没有重新生成正式视频。


## Follow-up 561 — 2026-12-21 16:47:00
Source: user_input/follow_ups/202612.md - section 561
Summary: 核对验证器输入、隔离要求、执行门禁和泄题回归测试

Auto-updated:
- 增加只供控制端使用的测评定义和独立单样本 Agent 输入契约。白名单按版本和实际投递内容核验，去除路径、标签和图片元数据。停用共享盲审目录派发，无受信执行器时拒绝正式投递，旧报告只显示未验证诊断或程序校准。评审链接可在构建后保留。

验证: 版本 24 的 14 条用例中 7 条通过匿名输入预检，6 条缺独立对照，TC-0023 正例等同基准，暂不派发。仅验证预检、拒绝派发与诊断隔离标识，未运行真实隔离模型。后端 261、前端 52、双环境 E2E 22 通过，两个端口的 4 份 JSON 与源文件一致。配置、技能、工作流和现行准入通过。
费用: 仅本地检查，无外部模型请求。

No conflicts found in: （未单独核查）


## Follow-up 562 — 2026-12-21 17:23:52
Source: user_input/follow_ups/202612.md - section 562
Summary: 有声分镜共用时间轴，故事板和模型参考可随时切换，识别复用素材的实际来源。

Auto-updated:
- 有声故事板在同一播放器切换故事板和模型参考。按主镜、补镜、沿用旧条分开，支持单图暂停放大、切镜和直达链接。第一场附两版离线 MP4。

验证: 4 组 58 项前端测试、生产构建通过。浏览器验证第一场 25 镜共 315 次图片展示、播放中切换、跳镜、左栏与下载。离线两份各 3290 帧，音轨哈希一致。
费用: 双版功能仅用已有素材。第一场本轮八条补拍回执合计 1880 积分。

No conflicts found in: 静帧和参考分开，未绑定参考的普通播放器沿用原界面。


## Follow-up 563 — 2026-12-21 18:15:09
Source: user_input/follow_ups/202612.md - section 563
Summary: 在故事板与参考预览中加入同页开场动作白模连播及分段审看

Auto-updated:
- 有声故事板可在同页切换动作白模，支持连播、分条、独立动作进度、逐帧查看、造型与实机图和原工程下载。切回保留故事板原进度。EP01 开场白模列在本集左栏。

验证: 四个前端测试文件 59 项通过，生产构建通过。Chrome 实测左栏、预览页、故事板内嵌、分条、逐帧定位、音轨互斥、下载和窄屏。两条无声白模与连播版解码 827 帧一致。

No conflicts found in: （未单独核查）


## Follow-up 564 — 2026-12-21 18:47:33
Source: user_input/follow_ups/202612.md - section 564
Summary: 动作预演页区分已确认和待审，已确认仅指动作版本，不代表成片锁定。

Auto-updated:
- 预演播放器与独立白模页读取动作版本的确认状态。第一场可对照获准白模和补拍无声参考，成片单列在 5_剪辑。

验证: 前端 4 组 59 项测试和构建通过。浏览器核对三处预览的白模切换、逐帧、模型参考及手机宽度，下载返回 206。左栏进入第一场新版成片，46 个定位点可跳转，117 个镜头资料包同步与复查一致。

No conflicts found in: （未单独核查）


## Follow-up 565 — 2026-12-21 20:57:20
Source: user_input/follow_ups/202612.md - section 565
Summary: 按既有 schema 增加指示方向、道具外观和连续状态的六条独立 Prompt 与图片回归，核验准入、复跑、下载和左栏。

Auto-updated:
- 新增 TC-0038 至 TC-0043，提示词与图像各三例。每例独立冻结双侧材料、定位依据和边界说明，左栏可达，必要时并排呈现基准与待测帧，文本仅识别约定句式。补充准入指纹、误报防护、前端导航和成对图测试。

验证: 六例通过 schema 和独立打包校验，受信脚本各复跑两次，负例拦截、正例放行。准入共20例。六例盲审输入预检通过，未执行模型盲审。test_eval*.py 267通过，前端 eval 64通过，build 成功。Chrome 实测六条深链和压缩包。

No conflicts found in: （未单独核查）


## Follow-up 566 — 2026-12-21 21:56:12
Source: user_input/follow_ups/202612.md - section 566
Summary: 按原文明确约定的视线对象和转头时序做独立用例，回归后检查第二场

Auto-updated:
- 左栏新增三份独立用例 TC-0044 至 TC-0046，分别覆盖指定的转身与开口顺序、明确同轴侧面衔接、同句切镜的注视对象。标清不适用情况，标注与图片摘要绑定，未覆盖的语句和角度交人工。已用实际的两条出片提示词和反向改写验证。

验证: 23 条准入，新增三例各两次独立解包复跑，一致拦错放对。276 项后端、70 项前端测试通过，构建和三个深链的选中项、对照图与 ZIP 下载通过。盲评仅检查输入。

No conflicts found in: （未单独核查）


## Follow-up 567 — 2026-12-22 09:36:47
Source: user_input/follow_ups/202612.md - section 567
Summary: 修正同一制作目录下审看候选的集号和导航。

Auto-updated:
- apps/ui/src/lib/episodePreview.ts 与 components/EpisodePreviewPage.tsx、EpisodeFilmPreview.tsx 支持候选剪辑 part 集号与站内导航，保留原路径及已登记集号优先级。test/audio-storyboard-preview.test.tsx 增加共用目录跳转测试。

验证: 56 项前端测试通过。构建成功，保留大包提示。8766 实测十集页眉、前后集链接与播放跳转，记录见仙剑重拍 ep01/_internal/arc10/checked.json。

No conflicts found in: （未单独核查）


## Follow-up 568 — 2026-12-22 09:54:27
Source: user_input/follow_ups/202612.md - section 568
Summary: 实机取材审看页沿用现有站内预览导航。

Auto-updated:
- apps/ui/src/components/EpisodeFilmPreview.tsx 将原有站内导航白名单用于实机剧情页面；apps/ui/test/audio-storyboard-preview.test.tsx 同时验证共享目录与已登记实机剪辑。

验证: 57 项前端测试、构建和 8766 浏览器 EP01–10 跨集跳转通过，构建保留大包提示。

No conflicts found in: （未单独核查）


## Follow-up 569 — 2026-12-22 10:51:32
Source: user_input/follow_ups/202612.md - section 569
Summary: 统一用例详情结构和文案，验证现存全量和新增准入。

Auto-updated:
- 23 条用例详情统一先显示蓝框测试要点，再显示绿红两栏的正确与错误对照，窄屏依次排列。按 ID 校验五项简短文案，缺项、重复、占位、超长均拒绝。补充仅供管理页对照的原帧，保留原始评测输入和评分规则。

验证: 浏览器逐页检查 8766 上 23 个页面及 50 张图片。后端 292 项、前端 93 项通过，构建成功。端到端 22 项通过，另 2 项精确匹配标题后分别在开发、生产模式重跑通过。配置、技能、工作流检查通过。
费用: 仅本机开发与测试，无付费请求

No conflicts found in: （未单独核查）


## Follow-up 571 — 2026-12-22 11:08:06
Source: user_input/follow_ups/202612.md - section 571
Summary: 按实际引用顺序默认展示两张图，逐张标明允许用途与两组实际用途。

Auto-updated:
- TC-0006 正反两栏默认展示各自上传包的图一定妆照和图二站位图。每张可点开，逐项标出允许与实际用途，突出图二的区别。未改变测试输入或评分。

验证: 核对两包清单和原图，原用例脚本 after=true、before=false。前端 93 项通过，构建成功，8766 实测两栏原图可解码，宽屏及手机两种布局在生产和开发模式回归通过。配置、技能与工作流目录检查通过。
费用: 本机检查，无付费请求

No conflicts found in: （未单独核查）


## Follow-up 572 — 2026-12-22 11:19:58
Source: user_input/follow_ups/202612.md - section 572
Summary: 在正反例对照中直接展示原始提示词全文，覆盖相同入口并验证默认可见性。

Auto-updated:
- 正反例共用原始提示词全文展示，去掉折叠和高度限制，保留原始换行，补全默认可见回归断言。

验证: 构建通过，前端 93 项、开发及生产模式端到端 2 项通过。8766 遍历 23 页，两种屏宽下 9 条用例的 18 段原始提示词均完整可见。配置、技能和工作流目录检查通过。
费用: 本地验证，无付费调用

No conflicts found in: （未单独核查）


## Follow-up 570 — 2026-12-22 10:59:48
Source: user_input/follow_ups/202612.md - section 570
Summary: 在实机配乐旁独立提供片头片尾试听、歌词和本机选曲，避免与场景配乐混用。

Auto-updated:
- 实机配乐页新增独立主题曲与片尾曲审听入口。支持按游戏音符同步提示新词、切换原曲和乐团参考、试听人声和独立器乐，浏览器分别选片头片尾，导出带 SHA256 的清单。更新项目说明。

验证: npm run build 通过，主题选版、实机和连续性 41 项前端测试通过。Chrome 实播第一轮 8 个文件、087 实录改编两版及 8 个配乐参考，确认选曲刷新保留及切歌互斥。

No conflicts found in: （未单独核查）


## Follow-up 573 — 2026-12-22 11:49:05
Source: user_input/follow_ups/202612.md - section 573
Summary: 核对测试执行路径与隔离门禁，提供可直接访问的流程图，区分现有路径与正式盲测。

Auto-updated:
- 增加 /evals/flow 测试执行流程图，导航、详情、Runner 可直达。八个节点列出输入、输出、环境及隔离。分开本地脚本诊断、正式盲测和派发阻断，附 TC-0006 单样本匿名输入、两轮记录与复算示例。

验证: 本地 preflight 核对 23 条，16 就绪、7 阻断。TC-0006 用冻结脚本记录分步测量与复算，4 项共 100 分，仅诊断。构建与 94 项前端测试通过，流程图开发及生产模式两项端到端通过，8766 实看页面，配置、技能和目录检查通过。
费用: 仅本机检查，未派发模型任务

No conflicts found in: （未单独核查）


## Follow-up 574 — 2026-12-22 12:17:51
Source: user_input/follow_ups/202612.md - section 574
Summary: 为所有在架用例列出编号要素、每步收发及环境隔离，并校验以后新增用例的流程数据。

Auto-updated:
- 23 条用例各自展示编号清单和输入输出流程图，#case-flow 直达。点选编号联动步骤，区分本地输入、匿名预检与评分依据。新增用例须按 ID 绑定材料，类型和回归测试检查完整性。Runner 标题与链接并排。

验证: 前端 96 项、构建通过。端到端 24 项通过，修复 Runner 结论位置后另外两项双环境重跑通过。8766 逐页核对 23 例桌面和窄屏，15 条两轮记录按现有 Python 规则各复算 4 项并通过，仅诊断。配置、技能、工作流检查通过。
费用: 本机检查，无付费请求

No conflicts found in: （未单独核查）


## Follow-up 575 — 2026-12-22 13:36:13
Source: user_input/follow_ups/202612.md - section 575
Summary: 按 Git 跟踪范围整理审查内部归档并验证提交文件数收益

Auto-updated:
- tools/internal_archive.py — 支持提交/本地双归档查找及 list/read UTF-8 CLI
- tools/tests/test_internal_archive.py — 覆盖双归档逻辑路径与 CLI
- ai_videos/**/_internal/reviews/ 与 edu_videos/**/_internal/reviews/ — 48 个提交归档收进 3480 个 Git 跟踪文本，48 个未收轮目录恢复，清单/roster 留在归档外
- .gitignore — 忽略 archive.local.jsonl
- CONVENTIONS.md — 提交归档只收 Git 跟踪文本，本地内容隔离

验证: 57 个审查/归档测试与 7 个管理 UI 测试通过；全部归档 SHA 校验通过；真实 list/read CLI 通过；48 个提交归档 44.1 MiB，scoped 净减少 3432 个待提交文件；117 个本地归档确认忽略

No conflicts found in: （未单独核查）


## Follow-up 576 — 2026-12-22 13:42:40
Source: user_input/follow_ups/202612.md - section 576
Summary: 以生产规则验证隔离运行，接入审计与确定性评分，禁止泄漏答案。

Auto-updated:
- 新增受信控制端、Linux / WSL2 单样本沙箱和只读隔离结果页。TC-0006 按摘要锁定生产 accepts 函数，6 条已审提示词可使用同一制作规则摘要与本机 DeepSeek R1。请求、回执、环境、证据和评分分开归档，隔离不满足就阻断。视觉模型未接入，旧结果不升级。

验证: 真实隔离运行及复算：TC-0006 两轮各放行正确、拦截错误，100 分。TC-0037 两轮全部放行，漏检两次，60 分失败。8766 核对两页四份回执与分项。后端 300、前端 97、端到端 26 项通过，构建及配置、技能、工作流检查通过。其余 5 个提示词仅测试输入适配，未做模型实跑。
费用: 使用本机 WSL2 和已安装的 CPU 文本模型，无外部付费调用

No conflicts found in: （未单独核查）


## Follow-up 577 — 2026-12-22 14:14:04
Source: user_input/follow_ups/202612.md - section 577
Summary: 查明历史样本数与当前对照的来源，修正详情页、流程图与评估边界。

Auto-updated:
- TC-0001 用例图一正例仅供对照，图二反例对应审查原文。移除历史整包静帧数和额外现场原照的错误引用。只读对照图不进入执行输入，历史包和评分规则未改。

验证: 确认旧包 review/frames 含 V01 至 V12 及 V14。开发与 8766 页面均只加载 layout.png、V01.png 两张图，流程首步 2 到 3。97 项前端测试与构建通过，配置、技能和工作流目录检查通过。
费用: 本地检查，无付费请求

No conflicts found in: （未单独核查）


## Follow-up 578 — 2026-12-22 14:22:57
Source: user_input/follow_ups/202612.md - section 578
Summary: 逐例审计在架用例的材料、展示、执行数据、评分与历史边界，修正可复现的问题并补齐防回退测试。

Auto-updated:
- 核对 23 条公开用例的展示与材料。修正说明提示引文、两侧文件数和原件检查范围，补出偏色基准图与不同视频的独立取帧链接，区分参考图、评分输入和历史资料，同步 JSON 测量示例，新增按真实输入复核的回归测试。

验证: Python 308 项、前端 98 项通过，生产构建准入 23 条。16 个本地脚本分别在两个临时目录复跑，全部拒绝反例、接受正例。核对视频帧像素与时间，视觉盲测未执行。
费用: 仅本机检查，未提交生成请求。

No conflicts found in: （未单独核查）


## Follow-up 579 — 2026-12-22 14:37:35
Source: user_input/follow_ups/202612.md - section 579
Summary: 每个用例按要素编号双向导航，自动展开对应证据并定位，保留原有流程高亮。

Auto-updated:
- 按同一份流程数据生成要素编号、章节锚点与返回链接。定位原图、对应证据、评分表与步骤输出时展开折叠并移动焦点，保留数字高亮。

验证: 构建与 98 个前端测试通过。8766 服务在 1380 和 390 像素宽度下逐页检验 23 个用例、54 个示例区图片元素、278 个要素目标与返回链接，图 A、B 两个视频地址均可读取。
费用: 本机验证，未调用付费服务。

No conflicts found in: （未单独核查）


## Follow-up 580 — 2026-12-22 18:27:47
Source: user_input/follow_ups/202612.md - section 580
Summary: 完整连看有 224 段，逐镜进度条末尾超出了播放器。限制在面板内，随播放显示当前镜头和场次。

Auto-updated:
- 长片分镜条改为播放器内横向滚动，自动跟随镜头及所处场次，九种场次颜色循环显示。

验证: 前端两组 39 项测试通过，生产构建成功。浏览器实播仙灵岛 11 分 40 秒修订版，224 个镜头逐一点击定位，1440 和 1024 两种窗口宽度下末镜及对应场次均可见，无页面错误。

No conflicts found in: （未单独核查）


## Follow-up 581 — 2026-12-22 20:20:02
Source: user_input/follow_ups/202612.md - section 581
Summary: 复现连续性资料挡住音乐直链的问题，解除独立音乐页对无关资料的依赖并验证实播。

Auto-updated:
- DramaPage 的音乐直链在校验剧目录后独立加载，不再依赖连续性数据是否就绪或存在。新增回归测试。

验证: 52 项测试和生产构建通过。原链接 Chrome 实播 11 个版本和 8 个参考文件，确认切换与刷新选版并可返回曲库。

No conflicts found in: （未单独核查）


## Follow-up 582 — 2026-12-23 10:12:45
Source: user_input/follow_ups/202612.md - section 582
Summary: 剪辑修复前判断能否保留叙事、机位和景别、动作、表演、画质；损伤时退回最小完整动作补拍。同步第一集复核。

Auto-updated:
- 剪辑流程加入质量第一，逐项区分可剪、须补拍和暂不能用的素材，贯穿转场和锁片复核。同步共用工作流及目录。

验证: 目录检查 11 组 271 源，浏览器打开剪辑修复还是补拍与覆盖页。第一集迎客、讨酒、提壶三组资料包逐一检查 ok，实剪复核覆盖原生取景、前后动作及声音。

No conflicts found in: （未单独核查）


## Follow-up 583 — 2026-12-23 17:14:50
Source: user_input/follow_ups/202612.md - section 583
Summary: 已带 audio=1 的故事板深链在左侧不选中。按入口目标区分有声分镜与正片，验证双版入口。

Auto-updated:
- 左导航依据目标的 audio 参数区分分镜与成片。覆盖两种图片视图和视频链接。

验证: continuity 和 episode-preview 共40项通过，前端构建通过，Chrome 实测16张分镜及5张候选参考、导航。

No conflicts found in: （未单独核查）


## Follow-up 584 — 2026-12-24 09:05:03
Source: user_input/follow_ups/202612.md - section 584
Summary: 动作设计先问清剧情目标、参战阵容、角色表现、时长和拍法，逐场核对实验与交付范围。

Auto-updated:
- 共用动作戏指南新增开排前向导演确认的五组问题，已明确的事项沿用。三敌与战胜后确认安全只写在本场记录。增加两个独立的完整林战候选，未覆盖正片。

验证: 工作流目录 11 组 271 源一致。实验室 21 项测试通过。两个 67.4 秒候选共用动作记录，24 段时码连续，浏览器整段播放、九处跳转及下载包复验通过。

No conflicts found in: （未单独核查）


## Follow-up 585 — 2026-12-24 09:56:44
Source: user_input/follow_ups/202612.md - section 585
Summary: 收窄到动作基础、分镜接续和试镜自检。保留已有实验，另做基础试镜。

Auto-updated:
- 共用动作指南明确武指从原作实机、导演答复和公开研究取材，负责节奏。独立武术实验室默认进入八段基础试镜，三机位同帧切换，两个可编辑 Blender 工程。战斗记忆和自主排练退出本轮路径，既有试验留作对照。剧 README 增加入口。

验证: 独立实验室29项测试，浏览器原速播放主剪辑与侧面、章节和帧进退、下载解包及散列检查。Blender 5.2.3 分别重开两段，逐帧校验骨骼，交叠12帧一致。正式出片清单9项未通过，未提交或替换正片。无正式独立审片通过结论。
费用: 本地试镜，无付费请求

No conflicts found in: （未单独核查）


## Follow-up 586 — 2026-12-24 10:19:30
Source: user_input/follow_ups/202612.md - section 586
Summary: 延续基础动作试镜并复用现成配音，交付独立的林战有声预览。

Auto-updated:
- 武术实验室以基础试镜扩成69.6秒白模，增加间距和远景，24镜有声预览及EP03导航。五句临时心声和游戏库配乐音效，未换正式成片。

验证: 复核2088帧时长、五句人声混入成片、浏览器全程播放与进度条和导航、对白源。原长独白两个请求查询中无产物，未重提。正式出片九项未完成，未做新ASR或独立锁片审查。
费用: 只查两笔历史任务，无新生成

No conflicts found in: （未单独核查）


## Follow-up 587 — 2026-12-24 11:10:02
Source: user_input/follow_ups/202612.md - section 587
Summary: 在独立武术实验室保留原版，分轮重排林战并实看交付

Auto-updated:
- 林战改为28镜有声白模。调整第一扑和挥空距离，改出挑、侧让回身、直刺与横扫。三轮 Blender 关键帧与两轮预览复查。保留原版，更新第3集左栏位置及剧 README。

验证: 核对最终 6b2b05869793 视频，浏览器完整播放69.6秒并实点左栏及分镜。11次剑接触、5次无接触窗口符合编排。校正三处跨步过长引起的髋部突变。Blender工程重开检查骨骼矩阵、20处取帧，实验室29测试通过。仅白模自查，不作独立锁片审查。
费用: 本地重排和渲染，重用五句原试配与项目音轨，无新外部媒体任务

No conflicts found in: （未单独核查）


## Follow-up 588 — 2026-12-24 11:35:10
Source: user_input/follow_ups/202612.md - section 588
Summary: 改为小怪都倒下后大怪才从林后进入交锋，复核时间、走位及机位

Auto-updated:
- 林战大怪改成两只小怪倒地后才从树后进入林道，主动逼近、抽藤、退侧再追击。调视线、机位和现有音效，更新有声白模、Blender 工程、左栏与 README。

验证: 复查原工程30至38秒240帧，前965帧未入场，出场时两小怪均已倒稳。核对 Blender 变换、16处剑路及接触、29项实验室测试。3d74671eae91 浏览器播至69.6秒，第14至16镜跳转正确。未做正式锁片审查。
费用: 本机白模与既有声音剪辑，无新生成请求

No conflicts found in: （未单独核查）


## Follow-up 589 — 2026-12-24 12:32:31
Source: user_input/follow_ups/202612.md - section 589
Summary: 微拉远林战与机位，压掉进攻间的等待，联动预演、混音和时间轴

Auto-updated:
- 第三集林战 action104 重新排动作和镜头。机位退后约 4.5% 至 10.5%，多数起扑距离加大。缩短收势衔接，重排第一次格挡、迎风与躲鞭间的转肩和持剑。69.6 秒调整为 60.53 秒。原速音乐、五句临时心声和打击音按新画面对齐，更新第三集审看导航并保留旧版。

验证: 两轮 Blender 骨骼和取景抽查。16 处攻防接触检查、29 项实验室测试通过。第 827 帧大怪入场前两小怪已倒稳。Chrome 原速播放至结束并核对 28 镜、五句音频匹配、左侧导航与工程包下载。未做语音转写，风咒为路径示意。视频 6a2ca799e512。
费用: 沿用已有声音，本地渲染，未提交新外部媒体任务

No conflicts found in: （未单独核查）


## Follow-up 590 — 2026-12-24 13:38:31
Source: user_input/follow_ups/202612.md - section 590
Summary: 按实机统一两只小怪叶色，保留 104 动作和节奏，给两处心声候选。

Auto-updated:
- 第 3 集林战 105 同色白模 60.53 秒，沿用 104 动作与镜头。已按实机统一两只小叶妖为草绿色，去除旧五句试音。用户选择开场‘怎么总觉得……有东西盯着我？’和‘拼了！’，更新两处字幕。第二句使用已有原声，第一句暂只有字幕。新录音原单 6f85916d-27eb-55d2-bab7-0e963d6bf4bb 未收到产物，保留 twins105 请求记录，不重提。更新 AI Video 导航及 Blender 下载。

验证: Blender 检查 20 个取景、两小怪 12648 处顶点颜色一致，16 处接触检查通过。第一次网页连续播放测试超时，复测 Chrome 正常播放到结尾 60.533 秒，28 镜及两条心声字幕核过。核听已有‘拼了！’，导出与原声相关系数 0.991。首句原单显示运行中，历史状态未知，无回执，未做 ASR。预览 138fc4bc4053。
费用: 经媒体生成服务提交一次两句心声，费用未确认。其余本地混剪，未提交 Seedance。

No conflicts found in: （未单独核查）


## Follow-up 591 — 2026-12-24 13:58:40
Source: user_input/follow_ups/202612.md - section 591
Summary: 按用户指定的两次剧情转折改心声与时机，保留林战同色白模和原有节奏。

Auto-updated:
- 第 3 集林战白模 106。两处心声调整为第 15 镜大怪跃出时‘不是吧？’及第 20 镜风咒结束后‘拼了！’。从本剧同一角色旧录音中剪取，配字幕。移除原先开场和第一次格挡心声。已更新导航与 README，保留 105 版。

验证: 逐帧核对字幕与时机，风柱最后可见为 39.10 秒。回听导出视频两句，修剪第二句尾音。成片 28.93 秒及 39.34 秒两处音轨与配音对应，未另做远程转写。Chrome 全程播放至 60.53 秒，28 镜时间与上版一致，左栏入口与第 15、20 镜跳转测试通过。版本 ef6e74340f5d。
费用: 使用已有录音、游戏配乐和特效，本地剪辑，无新外部生成任务。

No conflicts found in: （未单独核查）


## Follow-up 592 — 2026-12-24 14:17:09
Source: user_input/follow_ups/202612.md - section 592
Summary: 在现有预览页按当前时间查看生成分段和真实待上传参考文件，林战106接入。

Auto-updated:
- AGENTS.md、.agents/references/project/preview_standard.md 和 ai-videos-pipeline/SKILL.md — 以用户补充的 Preview 定义为默认标准。按范围交付连续剪辑、正片水准配音配乐和同一时间轴的双模式审看。
- apps/ui/src/components/SeedanceReview.tsx、EpisodeFilmPreview.tsx、src/lib/episodePreview.ts — 切换时沿用播放器，逐镜显示实际 Prompt 和所在组的完整文本、拟上传原件与指纹。林战 action106 接入 28 镜 7 组。
- tools/preview_handoff.py、tools/tests/test_preview_handoff.py 和 apps/ui/test/seedance-review.test.tsx — 核对双模式剪辑版本、音轨、原件和引用，拦截漏镜、版本错配及审看素材误用。

验证: TypeScript 与生产构建通过，前端 35 项和 Python 11 项通过。Chrome 实播 60.53 秒，28 镜依次跟随，逐镜定位和暂停、播放状态切换通过。7 个 TXT 下载及 52 份原件通过网页取回核对 SHA-256。原剪辑和混音未改，非正式出片或锁片审稿。
费用: 本机整理和验证，未上传或提交生成。

No conflicts found in: 仅新增本次候选的计划，未替换旧正式出片包或其他会话的改动。


## Follow-up 593 — 2026-12-24 14:49:43
Source: user_input/follow_ups/202612.md - section 593
Summary: 林战预览从雾海行船、登岛接到三妖交锋与战后，重新调整白模镜头距离并同步双模式逐镜材料。

Auto-updated:
- ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_action107 — 有声剪辑从海上行船、登岸和林道铺垫，接入原有三妖攻防，收在莲池。全长 147 秒，分 63 镜和 14 个拟生成组，6 条去掉示意特效的无声参考重新渲染。
- C:/workspace/cinematic_combat/_internal/action107 — 以取景点为中心将主机位距离增加 30%，保留接触时间和表演，重建 Blender 工程。剧 README 和左侧审看导航接入新候选与原机位对照。

验证: Chrome 逐镜检查并连续实播 147 秒，1 到 63 镜全部联动。核过 14 份提示词和 92 个引用原件的散列，实测两个模式、音视频图片弹窗与跳转。1816 帧机距和 Blender 35 个采样点通过。6 处台词和心声在最终声轨可听，未做远程 ASR。preview_handoff.py 和工作流检查通过。尚未正式出片或锁片。
费用: 本机剪辑、复用已录对白及已有音乐音效，未上传，未提交收费生成。

No conflicts found in: 当前方案为独立预览，原片和原正式生成包未改动。旧登岛版经新预览顶部链接访问。


## Follow-up 594 — 2026-12-24 15:08:28
Source: user_input/follow_ups/202612.md - section 594
Summary: 在 107 版登岛完整剪辑上简化动作角色与环境，调整两只小妖实际间距并同步 Blender 和双模式预览。

Auto-updated:
- C:/workspace/cinematic_combat/_internal/action108 — Blender 新建人物轮廓、长剑和绿色妖怪，移除手指、膝、踝及脚部细节。两只小妖在对峙距离上拉开 30%，接触窗独立保留。修正大妖树后入场。
- ai_videos/xianjian_retake/episodes/ep01/previews/ep03_grove_action108 — 更新完整预览、六段动作输入和逐镜文字。保留原版登岛、战后荷阵及原声轨。剧 README 与 AI Video 左侧导航接入。

验证: Blender 5.2 重开工程，核对两只小妖的 538 和 587 个远距采样及 16 个接触或避让时点。Chrome 连续播放 147 秒和 63 镜，检查 14 个 Prompt、92 项输入、参考视频与对应 25 镜中间帧。声轨与上一版逐字节一致，未做新 ASR。预览检查及仓库入口校验通过，未验证正式生成效果。
费用: 本机 Blender 渲染和剪辑，未上传或提交 Seedance。

No conflicts found in: 新建独立预览，保留上版对照和现有正式包。


## Follow-up 595 — 2026-12-24 15:39:24
Source: user_input/follow_ups/202612.md - section 595
Summary: 核对登岛至林战范围和原声，提交并剪辑授权范围

Auto-updated:
- 仙灵岛从雾海渡船到击倒大叶妖。按用户指定两句改同期对白，独立审稿后统一长刀、两小妖路线，11 组出片并剪配游戏原曲。仅登记 sceneCuts 的 s31-s33-v108，保留原预演。

验证: 51 镜、11 份提交原文及 77 份原件比对。全片 102 秒，Chrome 全程播放 2448 帧、0 丢帧，实测导航、两种模式、场镜定位和原件。分段回听对白和混音，未做 ASR。风柱有瞬间遮挡，待导演审看。
费用: Seedance 2.5 横屏 720p，11 个独立回执合计 3340 积分，补收下载未重提生成。

No conflicts found in: 独立 film108 与 ep03_grove_native108，保留原计划与并行剧组清单，导航只新增本次审看入口。


## Follow-up 596 — 2026-12-24 16:30:30
Source: user_input/follow_ups/202612.md - section 596
Summary: 复核游戏素材，修订风柱格挡至跳劈段落

Auto-updated:
- 第 3 集登岛至林战预览 109。S32 st6 恢复连续全景，S33 更新两组白模、风压、同期喊声与跃劈。两次实机取材、同页镜头参考、左栏入口和本剧切点复查工具均已更新。

验证: 已听导出全片，Chrome 播完 2381 帧，检查 50 处镜间交接与 6 处画面变化。核对原片 183 帧、白模 330 帧、11 组提示词和 77 份原件。单集原版 shot_pack 未匹配 G10、G11，本次用 preview_handoff 另验本版。待用户审片。
费用: 本机游戏、Blender 与剪辑，没有新生成服务请求或积分消耗。

No conflicts found in: 保留其他会话未提交修改和旧版，未替换已拍原片。


## Follow-up 597 — 2026-12-24 17:36:54
Source: user_input/follow_ups/202612.md - section 597
Summary: 仅补拍风咒和跃劈两组并剪回登岛段，另交战后有声预览。

Auto-updated:
- 按范围只补拍两组林战，正片接至大妖倒地。战后以本剧素材另编182镜有声故事板，加入31组逐镜提示词及223份图声原件，正片和分镜分列在剪辑及影视改编。

验证: 林战整播98.708秒，51镜77份原件，50处接缝与额外候选抽看，独立审看4/5，越肩落点略快。战后557.375秒，浏览器核对182张图、全部组与文件及18处定位，29个上游资料包逐项检查同步正常。实听33条中关键对白及回忆，非逐字ASR。新心声未返回，不计入听审。
费用: 两条Seedance视频回执280和160，合计440积分。新增十句合并的声音请求仍为running未确认费用。战后未提交视频。

No conflicts found in: 新版本使用独立目录。导航只增两项。旧版和其他会话的内容均保留。


## Follow-up 598 — 2026-12-24 22:04:41
Source: user_input/follow_ups/202612.md - section 598
Summary: 保留林战前段及同期对白，单独改收尾，战后仍只保留故事板。

Auto-updated:
- 林战正片 110 延续先跃劈再横斩，保留反抽与约两秒落叶余韵。后续对施法与退场的意见另记 600。

验证: 本机 Chrome 2446 帧完整播放，55 镜及 12 组 84 份实际输入，54 处切点检查；独立审看通过。
费用: 首次上传明确失败未扣费，按回执允许的上传重试新拍 720p 尾镜 5 秒，回执 100 积分。

No conflicts found in: 新增版本，原 109 及其他会话独立保留。


## Follow-up 599 — 2026-12-24 22:06:38
Source: user_input/follow_ups/202612.md - section 599
Summary: 回放游戏保存证据，按机制重排有声分镜和拟拍资料，不出迷宫正片。

Auto-updated:
- 实机重走四次，验证绿叶步行、褐叶往返、六像后踩回八角台中心才升桥。出林至桃林改排为 135 镜有声故事板和 17 段实机对照，六尊共用 3.25 米设计尺度。

验证: 独立看图冷读通过，入口与阵台相似，首次踏砖画面回闪做提示。Chrome 逐镜核图，25 组提示词与 150 份拟上传文件核对，18 处跳转及切换正常。上游 S34–37 与 S38 首组共 18 个原包先核再同步均 ok。
费用: Codex 16 份图稿，未回传积分数。音乐、配音和实机声复用既有材料，未提交战后正片。

No conflicts found in: 单独的出林至桃林预览，止于闻声回头，未改旧版或相遇段。


## Follow-up 600 — 2026-12-24 22:32:35
Source: user_input/follow_ups/202612.md - section 600
Summary: 核对实机风咒与退场，局部补拍施法，重做两击后退场及声音。

Auto-updated:
- S33 st3 补拍扎根起势和前倾送叶，st4 收到风柱逼近，衔接正面硬挡；横斩删九帧重复蓄力，退场重调为叶甲枯落，按实机将 186 号叫声对齐第二刀后 0.36 秒。新增两局原速/慢放实机对照及左导航。

验证: 正片 b7ebfe033b6a 55 镜，13 组 90 份实拍输入。Chrome 正常速度整片 2437 帧 0 丢帧，20 处跳转和切换正常。切点 54 处和 7 处快变已查。独立复审 4/5，风柱起得略快、横斩刀尖切景角度稍变。写入检查截图时曾遇页面重置，停止写入后复测通过。
费用: 本项仅补拍 1 条 Seedance 2.5 720p 4 秒，回执 80 积分。

No conflicts found in: 预览和正片独立留版，战后未送拍，保留原始提示词与历史剪辑。


## Follow-up 601 — 2026-12-24 22:55:56
Source: user_input/follow_ups/202612.md - section 601
Summary: 从实机坐标重建荷阵俯视导览，编写李逍遥试叶、向船家作揖和坐错船的回扣，更新有声分镜及拟拍参考。

Auto-updated:
- 荷叶水阵 112 依据实机轨迹绘全局俯视图，24 段地图与 145 镜人物审看稿同轴。补初次试叶、作揖、原地兜转、两台深水换乘与第四尊塌落。两版进 AI Video 侧栏，停在桃林。新六句配音任务仍运行中，台词暂标待配音。

验证: 地图和故事板同源同轴，双版 preview_handoff 通过，各解码抽查 145 个镜头，地图与剧照不入上传包。25 组 156 份文件，18 份上游资料包同步。浏览器实测播放和跳转，独立观众复审无阻断。媒体服务未回传新声轨，未做远程 ASR，整段配音未验收。
费用: 12 张四格分镜出图成功，2 次参考输入过多已纠正。音频单任务 fa0cfb56-1342-55ff-9750-f6b4f85b75e0，仅同号查询，未提交 Seedance。费用以服务审计为准。

No conflicts found in: 独立版本目录，保留已有剪辑与其他会话文件，仅新增本剧两处导航。


## Follow-up 602 — 2026-12-24 23:44:24
Source: user_input/follow_ups/202612.md - section 602
Summary: 本剧荷叶水阵改为直接观察脚下叶片、白柱和空莲蓬，更新台词、表演、地图及双预览。

Auto-updated:
- 去掉以船类比荷叶的措辞、作揖动作及旧图，S34 改为看柱、辨叶脉、张臂稳身，重见空莲蓬认路。统一两版预览、左栏、俯视图、台词与拟拍包，旧配音任务与本次新措辞隔离。

验证: 1e2945645f42 两版 145 镜与 24 段地图已重建，25 组提示与 156 份输入校验，改动涉及的 12 份上游资料包同步，浏览器实播关键反应。复审无阻断，首次摘莲与重返的裂柱花瓣需注意。新配音待媒体服务回传，不算已听审，未做远程 ASR。
费用: 修改台词和演绎后提交一个独立媒体服务配音任务 42d8f177-4711-5b42-9a23-05ece7f1988a；旧任务仅查询，无新出图或 Seedance，费用以服务回执为准。

No conflicts found in: 只在荷叶水阵版本内改数据和剧级编排，保留旧审计与历史快照。


## Follow-up 603 — 2026-12-25 08:11:22
Source: user_input/follow_ups/202612.md - section 603
Summary: 按已改稿的荷叶水阵审核范围准备并执行正式制作，战后出林至桃林听见水声，保留林战和后续独立。

Auto-updated:
- EP03 荷叶水阵正式拍摄准备到桃林听水声为止。独立审稿后修正试叶、绕回、换叶、六台窄堤、断锤落地与刻字，故事板和走位预览同步 ee36cd301daa。新六句原服务任务仍 running，听审处理待用户回复，尚未提交付费视频。

验证: AI Video 双模式 145 镜 25 组 156 份原件比对，Chrome 实开 145 张与 156 个上传原件、25 个进度位置和故事板与路线深链，无页面错误。独立拍摄稿复审通过。ep01 旧资料包 check/sync，无需变更，预览版本另用 preview_handoff 校验。制作清单 7 项完成，余 audio、release。
费用: 仅查配音原任务，未新提视频或声音生成

No conflicts found in: 旧预览原件及制作清单有备份，林战正片和相遇之后镜头未改。


## Follow-up 604 — 2026-12-25 08:32:45
Source: user_input/follow_ups/202612.md - section 604
Summary: 更新跨剧制作和验证要求，补入正反例并验证检出与误报。

Auto-updated:
- 影视改编、提示词、T6、K6、锁片及交接标准要求每镜有位置图或白模视频，同场布景与接触关系跨镜复核。资料包、送审及提交校验逐镜检查。新增实帧定位复核 tools/support_contact.py 和 Eval Suite TC-0052。

验证: 71 项逐镜和交接测试、81 项评测测试、116 项前端用例通过，构建通过。TC-0052 两轮负例拦截正例放行，独立复核与生产脚本一致，未做正式盲测。覆盖页 275 源均已编号，test_global_workflow.py 12 通过 1 跳过 1 失败，剩余 14 条未登记引用来自教学视频文档。
费用: 无外部生成请求，0 积分

No conflicts found in: （未单独核查）


## Follow-up 605 — 2026-12-25 08:41:43
Source: user_input/follow_ups/202612.md - section 605
Summary: 保留试叶、辨路、最后一尊和踩砖破阵，压缩行程与重复敲像，更新双模式预览和地图。

Auto-updated:
- 将第三集荷叶水阵从417.71秒精简至209秒，原速95镜。用声画省略重复路程，锤柄开裂后接只剩最后一尊了。保留第六尊、回踩和升桥，止于桃林。同步独立故事板、俯视地图和参考文件。

验证: 两版视频哈希和交付检查通过，独立复审通过，浏览器打开35组292个参考文件，倍速全片及正常速度复看关键转场。七句新声仍在服务端处理中，未做远程ASR，非最终有声预览。旧整集592包按新空间要求标失效，恢复派生文件并核对3644份引用。
费用: 经媒体服务新增一句配音，原六句与该句均为running，未提交Seedance视频。

No conflicts found in: 保留112与所有原素材，精简版独立目录。未清除旧包失效标记，未修改并行会话的规则或清单。


## Follow-up 606 — 2026-12-25 09:01:45
Source: user_input/follow_ups/202612.md - section 606
Summary: 明确位置图使用边界，检查普通镜是否只传相对位置与支撑关系。

Auto-updated:
- 空间图指南和 T6 只要求相对位置与必要接触，黑白位置图模式检查用途、色彩通道及空白图，独立审查检查具体图像。

验证: 32 项交接测试通过。目录 275 源连续，工作流全局测试 12 通过、1 跳过、1 失败，覆盖页仅剩教学项目文档的 14 个未登记引用。
费用: 无外部服务生成

No conflicts found in: （未单独核查）


## Follow-up 608 — 2026-12-25 09:33:28
Source: user_input/follow_ups/202612.md - section 608
Summary: 同步空间参考及验证规则，区分俯视图与无文字机位图，校验来源、状态、机位和映射。

Auto-updated:
- 空间参考与 T6 增加本地同源机位校准，preview_handoff 校验每镜一图、工程、几何、相机、状态接续和文件映射，保留历史平面图复查能力。

验证: 87 项交接和镜头测试通过。工作流覆盖核对仅剩教学文档 14 项既有引用，故全局测试 1 项失败、12 通过、1 跳过。
费用: 无外部生成

No conflicts found in: （未单独核查）


## Follow-up 607 — 2026-12-25 09:15:55
Source: user_input/follow_ups/202612.md - section 607
Summary: 第三集荷叶水阵209秒精简版正式拍摄，范围止于桃林听水声。

Auto-updated:
- 按用户授权完成荷叶水阵精简版35组Seedance 2.5 720p拍摄、试听豁免七句使用正式音色同期、剪辑配乐与多轮看片修补。左侧导航加入第三集拍摄样片，205.96秒，止于桃林，未锁片。

验证: 35条本地完整解码和校验、合剪全片解码通过。最终网页2倍速全片4943帧显示丢3帧，95镜均覆盖，35组提示词、292份原件、跳转及切换通过。独立复审允许审看。分段回听，未做远程ASR。六尊外形接近、取符用途后续说明。旧整集资料包未重新提交。
费用: 成功回执credit_count合计4560，未核账单。6次参考上传或入库失败留原回执，不计为已生成；确认失败再恢复，原任务下载损坏单独重收。

No conflicts found in: 制作资料与工作文件在lotus_take115，成片在ep03_lotus_take115。保留老版及其他会话的EP01客栈说明，核对393项输入未变后重绑清单，保留原听审记录和豁免原话。


## Follow-up 609 — 2026-12-25 10:32:47
Source: user_input/follow_ups/202612.md - section 609
Summary: 荷叶水阵共用布景，逐镜空间参考与机位审看

Auto-updated:
- 独立候选 ep03_lotus_space116。按实机坐标搭建 Blender 水阵，95 台相机与 95 张无字位置图、95 张同帧俯视、机位表、原声专项审看、左侧入口。只读保留 115。旧编译表只匹配 84 个镜号，缺空间引用，未覆盖。

验证: Blender 5.2.3 重开和逐镜支撑、六像状态、桥柱与相机核对通过。preview_handoff --spatial 两种模式均通过，95 组 509 原件。浏览器全片 205.958 秒，核对 4943 帧，音频流哈希一致，4 个下载链接校验。专项非成片，未独立审签。
费用: 本地 Blender / FFmpeg，未提交生成

No conflicts found in: （未单独核查）


## Follow-up 610 — 2026-12-25 11:07:15
Source: user_input/follow_ups/202612.md - section 610
Summary: 试叶、回环、断锤升桥三段连续三维审看

Auto-updated:
- 第三集荷叶水阵完成试叶、折返、断锤升桥三段 70 秒双层样片。一个可编辑 Blender 工程共用摄影机与控制对象。AI Video 左侧影视改编提供电影预演、几何走位、定格本镜参考帧和逐镜提示词与拟上传文件，审看动画单独保管。

验证: Blender 重开核对 1680 帧轨迹、30 个机位、7 组实际平移还原和锤面接触。两路成片解码与 99 帧抽检，音频流一致。preview_handoff --spatial 通过 30 组 154 份。Chrome 实播 70 秒、逐镜定格和路径切换、原件校验通过。前端构建和 53 项回归通过。人物与树冠为预演精度，未做真实表演或正式出片验收。
费用: 本地 Blender 预演与原混音摘编，未提交 Seedance，无新增媒体生成费用。

No conflicts found in: （未单独核查）


## Follow-up 611 — 2026-12-25 11:43:41
Source: user_input/follow_ups/202612.md - section 611
Summary: 视频生成集中为用户本人核对逐镜清单后一次提交，禁止代理代提与自动重拍。

Auto-updated:
- 仅视频生成须用户本人在 /video-review 点击。制作清单与审查通过后，tools/video_review.py 逐组明列原因，区分资料覆盖和实拍镜数、视频数、时长与估算费用，展示原件和完整原文。管理端和独立媒体服务拒绝脚本直交视频，按次核对，点击后单次提交，失败停批。图片和声音继续自动处理。

验证: 工具 99 项、页面 4 项、独立服务 130 项通过，前端构建成功。管理页桌面和窄屏检查、20 份示例原件可读，当前空队列，服务健康检查已核对。提交仅 mock。扩大检查中写入来源保护套件的 Eval 测试有 12 项失败，涉及未登记的测试样例与 measurements/rubrics 路由。
费用: 0 积分，无真实生成请求

No conflicts found in: （未单独核查）


## Follow-up 612 — 2026-12-25 12:58:14
Source: user_input/follow_ups/202612.md - section 612
Summary: 从出林至桃林补齐水阵完整95镜双层三维预演、原声、逐镜位置图和资料

Auto-updated:
- 保留 117 选段。在 ep03_lotus_full118 按原顺序补齐出林至桃林的六段 95 镜。完整 Blender 绑定同源审看层和几何层，导出双层视频、逐镜 PNG、提示词、机位表与下载包。左栏增加完整版本。沿用原混音。

验证: 重开工程检查 4943 帧及 95 机位，测试 11 个控制对象双层联动、六次锤击接触和 26 根升桥。双视频全部解码，293 帧对照，音轨与原混音字节一致。preview_handoff --spatial 通过，509 份输入经 HTTP 校验，浏览器逐镜定格和切换通过。2 倍速静音播放至尾，95 镜无遗漏，浏览器丢 61 帧。未重新听审，人物表演为预演级。
费用: 本地渲染和验证，未提交付费生成。

No conflicts found in: 117 工程、116 原机位、既有生成资料和其他会话的导航改动均保留。


## Follow-up 613 — 2026-12-25 13:32:44
Source: user_input/follow_ups/202612.md - section 613
Summary: 逐场看片复盘页按对话追加轮次，接现有手动视频出片审批。

Auto-updated:
- 逐场看片页按对话追加独立问题及方案，展开原片、前后片段、实用提示词和参考。接入原有人工出片清单，去重、按场隔离、旧轮失效，保留已点击回执。更新剪辑流程及工作流目录。

验证: 实测 S2 至 S5 浏览器和 390px 布局，12 个对照片段、42 个媒体路径可读。视频清单及工作流测试 19 通过、1 跳过、1 失败，失败仅涉及 edu_videos 14 个目录未收录引用。审批只用临时目录与模拟媒体服务。
费用: 未提交生成任务

No conflicts found in: （未单独核查）


## Follow-up 614 — 2026-12-25 13:44:47
Source: user_input/follow_ups/202612.md - section 614
Summary: 整集看片复盘、左右栏问题对照、整集单批人工确认。

Auto-updated:
- 整集复盘页汇集现有分场与全部轮次。左右分栏对照问题及处理状态，窄屏上下排列。分场保留查看入口，整集统一核验和本人一键送审。更新编辑指南、操作说明和项目规格。

验证: 7 项审批测试通过，含两场三镜两组单次确认、重试防重及任一场更新旧审批失效。浏览器核对 EP1 四张场卡与回链、六个左右栏问题、12 个前后片段起点、整集唯一空清单和手机布局。工作流页工具已加载，既有 14 项教学引用不属本次范围。
费用: 0 积分，无真实出片

No conflicts found in: （未单独核查）


## Follow-up 616 — 2026-12-25 13:56:34
Source: user_input/follow_ups/202612.md - section 616
Summary: 为整集与分场复盘的问题显示可复制的稳定编号，支持按编号回查。

Auto-updated:
- 整集和分场显示可复制的稳定问题编号，当前问题有固定锚点，支持按编号 lookup 回读历轮、回执和原问题 ID。

验证: Chrome 实测 6 个编号复制事件（模拟剪贴板写入）、拒绝权限时选中编号、独立展开、390px 窄屏与四个分场一致。编号跨轮稳定性测试通过。
费用: 0 积分

No conflicts found in: （未单独核查）


## Follow-up 617 — 2026-12-25 13:58:23
Source: user_input/follow_ups/202612.md - section 617
Summary: 逐问题四项复盘展示与后续轮次校验。

Auto-updated:
- 问题下方加入四项复盘和核对依据。追加轮次验证必要字段，更新剪辑工作流与产品文档。

验证: 审批及复盘测试 9 项通过，浏览器核对整集 24 个复盘回答标题和各分场全部内容。TC-0052 现有正反样本复跑通过。未新增正式 eval 用例。
费用: 0 积分

No conflicts found in: （未单独核查）


## Follow-up 618 — 2026-12-25 14:08:46
Source: user_input/follow_ups/202612.md - section 618
Summary: 将既有公共准入标准前移到逐问题复盘建议，明确不充分时不新增。

Auto-updated:
- 将公共用例通用性复核前移至逐问题复盘建议。默认不新增，要求说明独立判据、覆盖缺口、跨作品验证和合法变化。

验证: 工作流服务已读取编辑指南更新，目录校验通过。未改动公共用例及其审批。
费用: 0 积分

No conflicts found in: （未单独核查）


## Follow-up 615 — 2026-12-25 13:56:10
Source: user_input/follow_ups/202612.md - section 615
Summary: 迷宫补雪莲子、认出空莲蓬的台词与反应，重交双层完整预演

Auto-updated:
- S34 st33–39 更新雪莲子摘取、留给婶婶、认出空莲蓬、摸包确认和回望。重建 Blender 机位和双层动画，95 镜整段与逐镜参考同步，新增声线引用和直跳。新增三句录音仍在处理，已提供临时字幕审看版。原任务限时查询，音频、转写和混音验收后才可更新页面。

验证: 完整文件解码 4943 帧与 293 帧对照、逐镜定格和 512 个原件检查通过。正常速度重播修改段 57.34–73.28 秒零掉帧，整段双倍速无漏镜，浏览器丢 44 帧。原声转写确认怎么又绕回来了。新增配音尚无产物，未听审，不算声音交付完成。
费用: 仅提交一条三句配音请求，原声远程转写，费用未返回，未提交 Seedance。

No conflicts found in: 完整保留 118 版，119 版单独目录，上版审看图未混入待上传文件。


## Follow-up 619 — 2026-12-25 14:10:11
Source: user_input/follow_ups/202612.md - section 619
Summary: 将复盘验证改为优先回查生成前输入和风险，区分剪辑引入与输出不确定性。

Auto-updated:
- 复盘第二、三项以送拍前输入和可执行改进为主。新增 precheck 结论字段，原生成后回查记录移入补充区。

验证: 校验缺项、分轮继承、问题查询、旧提交失效等后端 10 项测试通过，工作流页已加载修订。
费用: 0 积分

No conflicts found in: （未单独核查）


## Follow-up 620 — 2026-12-25 14:11:04
Source: user_input/follow_ups/202612.md - section 620
Summary: 整集、分场、每轮复盘保留版本固定的预览与成片直达入口。

Auto-updated:
- 每轮复盘、整集、分场增加有声预览和试剪入口，保留修改前版本。支持普通成片按场定位并另开标签。

验证: 前端构建、26 项预览前端测试、10 项后端测试通过。浏览器实点整集两个入口均四倍速播至结尾，12 个分场入口命中各自开头并播放。EP1 93 镜有声预览与 115 镜试剪未绑定整集 Seedance，预览资料包校验未通过，28 镜补拍输入独立校验通过。
费用: 0 积分

No conflicts found in: （未单独核查）


## Follow-up 621 — 2026-12-25 14:12:34
Source: user_input/follow_ups/202612.md - section 621
Summary: 取消空莲蓬折返及闪回，接入换叶前进，更新双层预演和逐镜资料

Auto-updated:
- 去掉空莲蓬折返、相关对白和后段闪回，共4镜217帧。收好雪莲子接东岔，回头是岸接八角台。重排 Blender、双层预演、原声、镜头资料与左栏，保留119历史版本。

验证: 正式页面91镜493份输入通过 preview_handoff --spatial，重开 Blender 4726 帧、锤击和联动测试。完成双视频解码和281帧对比，远程转写确认删句未残留。浏览器逐镜定格与原件核验通过，全段2倍速无漏镜有14帧掉帧，正常速度修改段零掉帧。其余两句配音未到，已明示字幕暂代。
费用: 仅原请求查询、远程转写及本地剪辑，未重交生成或提交视频。

No conflicts found in: 119历史版本保留，旧版自动回填已停用，120仅保留前两句。


## Follow-up 622 — 2026-12-25 14:47:11
Source: user_input/follow_ups/202612.md - section 622
Summary: 按荷叶阵当前完整预演重排停锤和破阵领悟，检查双层画面、对白与参考。

Auto-updated:
- 删 S36 st7至9与病榻回忆声。保留初踩暗砖，观音台停锤赔礼，第六像碎后由题字想到入口。实机两遍区分观音与五符触发点，修正支路矮柱取符，新增联动木箱和掀盖动作。新建121双层审看与导航，保留120。

验证: 88 镜 4542 帧，双层 272 帧比对和全部解码通过。重开 Blender 校验 6 次锤击、12 项联动。preview_handoff --spatial 480 份通过，逐镜浏览、脚本比对和 HTTP 哈希核对通过。浏览器 2 倍速全片无漏镜，掉17帧，正常速度三个修改段零掉帧。远程转写确认删掉病榻回忆声。新增配音未回，四句字幕示意，待原任务返回、ASR与混音校验。
费用: 媒体服务仅新提交观音与认路两句配音一单，查询摘莲原单并远程转写核对。仅本地重剪，无视频生成。

No conflicts found in: 原119和120预演全部保留，新开121，左栏增量写入。


## Follow-up 623 — 2026-12-25 15:06:20
Source: user_input/follow_ups/202612.md - section 623
Summary: 荷叶水阵视觉破阵，替换整锤碎裂，重校两层机位声音。

Auto-updated:
- 122 循光踏阵。撤台座铭文、解谜对白、闪回、捡放断柄。锤首、铜箍与柄一并碎裂，水雾中看见青白砖、靠岸、踩实亮金纹后才升桥。双层 Blender、80 镜参考、左栏、原声重剪同步。移除旧断柄定妆图。实机证据与改编区分。

验证: 实机第六锤及踩砖对照，远程转写复核 125 至 157 秒无对白。重开 Blender 验证 6 击、28 碎片、微光与机关时序和 14 项联动。双视频解码、248 帧抽查、preview_handoff --spatial、446 原件哈希和逐镜 UI 验证通过。首次左栏编号无效已修并重验。2 倍完整播放漏镜 0 丢帧 21，正常速度连看第六锤至桥升完丢帧 0。摘莲和赔礼 3 句原任务仍在等待，未计为有声通过。
费用: 本地建模和剪辑，远程转写和查询旧录音；未新交生成任务。

No conflicts found in: 121 保留。122 独立页与增量导航；回填只保留摘莲两句、观音赔礼一句，移除提示台词。


## Follow-up 624 — 2026-12-25 15:52:06
Source: user_input/follow_ups/202612.md - section 624
Summary: 聊天明确出片或页面本人点击均可授权当前已核对清单，两入口复用审查、幂等及审计。

Auto-updated:
- 视频可由用户在当前主会话展示批次后明确下令出片，或本人点击。核对原文和清单指纹，两个入口共用一次确认。原批仅在服务确认上传阶段失败时允许恢复，未知不重发。管理页展示进度及停止组。已同步服务、制作规则、技能与工作流目录。

验证: 两端已运行，EP1 056 清单六组均收到回执，整集与批次页 HTTP 200 显示已提交 6/6 且无重复表单。媒体服务 134 项、制作工具 32 项通过。全站源校验及视频测试合跑 88 通过，另有无关评测接口及旧 fixture 12 项未通过。

No conflicts found in: （未单独核查）


## Follow-up 625 — 2026-12-25 15:53:47
Source: user_input/follow_ups/202612.md - section 625
Summary: 在游戏采集与预演审查之间保留可定位的原作证据并核对改编偏差

Auto-updated:
- 资产库增加原作还原度对照，源片、预演、位置图、提示词与独立审查分阶段存证。本剧增加逐帧扫描和送审检查，登记 TC-0053 至 TC-0059 七个独立正反例。荷叶阵以既有预演作为负样本，未改片。

验证: 17 段 1053 原帧，单砖周期 1200 ms，实机及预演入口均检出 2 偏差 3 待核，未登记版本拒绝放行。7 项扫描与证据测试、318 项后台 eval 测试、167 项前端测试通过，36 项公共用例准入通过。Chrome 桌面和手机尺寸检查，核对播放与七条直达链接。
费用: 未提交媒体生成

No conflicts found in: （未单独核查）


## Follow-up 626 — 2026-12-25 16:34:37
Source: user_input/follow_ups/202612.md - section 626
Summary: 为每条测试用例给出可直读的验证目的和测试设置，准入时检查说明完整性

Auto-updated:
- 为全部 36 条在用用例逐条说明审查目标、实际输入、设置和边界。目录展示目的，详情页先讲问题、要求、方法与评分标准，再展示正反例。补充说明规范、准入检查和回归测试，保持冻结样本及评分规则不变。

验证: 公开用例准入 36 条通过。Eval 后端 324 项、前端 137 项、生产模式宽窄屏端到端 1 项通过。TypeScript 与 Vite 构建通过。Chrome 遍历 36 个左导航入口，抽查 6 个窄屏页面，无加载错误。未重跑模型盲测。配置、技能、工作流目录和修改文件空白检查通过。

No conflicts found in: 仅变更 Eval 展示说明、准入规范及相关页面和测试，保留已有用例、评分与其他会话改动。


## Follow-up 627 — 2026-12-25 16:39:47
Source: user_input/follow_ups/202612.md - section 627
Summary: 新增跨镜头场景主参考与逐镜空间图分工、绑定校验和提交前盲审。

Auto-updated:
- 更新出片流程、T6 和交付规范。跨镜头同一场地须实际上传共享 Master 和各自 B 或白模时段，校验机位参考独立、主图集、固定物、布景版本、提示引用及上传原件。对话补拍仅在先明确再出片、随后看到唯一整集批次且明确要求重拍时核验两句原话，仍需一次性授权。

验证: 预览与制作工具 87 项及相关视频、来源校验 33 项通过。067 网页核对 17 份输入，听审节选播放至末尾，管理服务已接收限定两条的提交。未改动跨剧评测库。

No conflicts found in: （未单独核查）


## Follow-up 628 — 2026-12-25 16:51:42
Source: user_input/follow_ups/202612.md - section 628
Summary: 评估验证器、复核迷宫全段有声预演与各镜头拟用资料

Auto-updated:
- 验证荷叶迷宫预演 124。重渲单砖引路、浮叶和踏石，补齐同场主图及逐镜位置、提示词和声线绑定。另存实机对照，保留旧版。三句补录未回，标记为台词走位版。

验证: 29 组正反例各回放两轮，独立盲测 2/7，保留 5 例漏检。另测 9 组明确约束及 7 处植错。复审 80 镜，482 份原件，17 段 1053 帧原作。网页完整播放，逐镜远程转写对齐后 M030、M031、M044 仍缺声，未放行。
费用: 仅经媒体服务登记一个新配音任务，未提交 Seedance 视频，扣费未确认。

No conflicts found in: 剧内独立 124 目录，导航仅新增预演和原作对照，保留原用例、失败结果、旧版与其他会话工作。


## Follow-up 629 — 2026-12-25 17:58:33
Source: user_input/follow_ups/202612.md - section 629
Summary: 查漏检、补录、出片清单及迷宫版本门槛，按实际校验推进生成和剪辑。

Auto-updated:
- 荷叶水阵125独立预演、同源位置图和镜头包已上导航。改正第四尊破碎后绕行、五符展开、单格闪光与靴底触发，校正两镜焦距。保留8镜原声无损预剪，余72镜只拟补拍，未发视频请求。

验证: 29对照两轮、80镜482份、4147帧、双速浏览器、实机证据和独立观众复核。七链69个删改顺序反例及8个约束变异均被拦截。隔离模型原测5失败，比较版2漏检，另一试验截断弃用。规则补充回放单列。三句服务仍running，整段听审与本版清单未获，禁止沿用其他集。旧版全库资料包592失效。

No conflicts found in: 未重绑客栈制作清单，未改动旧版、公共规则或评测准入记录。


## Follow-up 630 — 2026-12-25 20:28:50
Source: user_input/follow_ups/202612.md - section 630
Summary: 复查荷叶水阵125的72个补拍镜组、原声回执和听审边界，准备该版送审。

Auto-updated:
- 针对已明确的补拍范围，核对既有回执与九项清单，整理本版独立证据和72镜原文与理由。预演三句音频服务未返回，未代听审、未送生成。

验证: 片段版80镜482份原件哈希、7条跨镜69个变异、8个定稿约束、实机证据复核通过。10句同一声线，3句仍为字幕，原任务running。无同版清单，可复用8段，72镜289秒预计5780积分。预演页面HTTP 200。

No conflicts found in: 只在lotus_pass125内部准备本版范围和证据，未覆盖客栈清单或其他会话的生成，未重提配音。


## Follow-up 631 — 2026-12-25 20:35:21
Source: user_input/follow_ups/202612.md - section 631
Summary: 三句直接同期说，制作荷叶水阵125的本批补拍清单，按本版授权边界推进。

Auto-updated:
- 按用户指示，M030、M031、M044 放弃预演补录等待，依定稿声线同期说，保留未听事实。归档原客栈清单。对本版完成九项制作清单与专属送审链接，未代为点击。

验证: 版本指纹、80镜、正式范围72条、440份引用、289秒和预估5780积分匹配。浏览器实测200，页面显示待确认，确认按钮与范围正确。链接展示前的指令未通过按批扣费核验，未提交。

No conflicts found in: 留存原制作清单，上一批已确认。未改动先前影片、测评记录或媒体服务。


## Follow-up 632 — 2026-12-25 20:56:09
Source: user_input/follow_ups/202612.md - section 632
Summary: 按已展示的荷叶水阵125专属清单核验指令提交72镜，跟踪生成，审看与剪辑。

Auto-updated:
- 核验用户对荷叶水阵125版清单的出片指令并提交，16条有回执并下载，M010按原编号恢复一次。M023上传失败后停止，另制只含M023及其后未受理镜头的56组清单，待新批次授权。前22镜用13条新画面和9处原拍剪成47.29秒有声片段，接入左栏与原始拍摄资料切换。

验证: first22c 全片解码、远程转写五句、原声回听、独立观众抽帧复核。真实浏览器完整播完1135帧，核对19组提示词和126份原件索引与哈希。核实余56组225秒无已受理重复，未出全段，未锁片。
费用: 16个回执记录合计1280积分，余56组预计4500积分未提交。

No conflicts found in: 仅新增本剧荷叶水阵审看片及其左栏入口，未改在用清单、并行剧集、生成网关、计费授权或其他批次记录。


## Follow-up 633 — 2026-12-25 21:55:04
Source: user_input/follow_ups/202612.md - section 633
Summary: 核对真实外观来源，检查逐镜绑定、预演与出片清单及上线校验。

Auto-updated:
- TC-0060 用独立客房图片检查指定环境外观是否被错换。出片前按剧集、布景版本核对独立定稿与实际图像。逐镜修复荷叶水阵80份资料，逐条复核已有素材。保留8条，重拍16条，未成片56条。修正旧前22镜编号导致的左栏失效。

验证: 30组配对回放。325项后端、140项界面、64项资料核验、27项清单测试通过。实际80组原图及568份文件核对，缺图和低模替换各80组均拦截，旧版全包也被拒。浏览器全程播放及逐镜切换，定稿清单需用户确认后才可送模，真实回片尚未验收。
费用: 本轮无生成扣费，拟拍289秒预计5780积分。

No conflicts found in: 保留125版和原始回片，未恢复旧队列，未提交生成。旧框架ep1_s33_st16缺少空间引用，恢复其六份资料副本并保留失效提示，不进入本批。


## Follow-up 634 — 2026-12-26 09:23:00
Source: user_input/follow_ups/202612.md - section 634
Summary: 按上文约定，独立实现最小镜头时长合法性评测，含校准、组合、报告、回归实验。离线执行，无模型或媒体调用。

Auto-updated:
- 离线教学实验 shot-duration-v1。逐镜时长独立检查，复用 TC-0027 结构规则与聚合逻辑，冻结 3 条校准与 8 条回归样本。附三版计划、CLI、JSON 报告和 README 复跑步骤。不做正式盲测或目录上架。

验证: 17 条新测试及既有 policy、suite 共 87 passed。故意只看首镜的评分器被第二镜回归拦截。三版比较与本地 HTML 展开、中文和两种宽度通过。
费用: 无外部模型或媒体请求。

No conflicts found in: （未单独核查）


## Follow-up 635 — 2026-12-26 09:34:48
Source: user_input/follow_ups/202612.md - section 635
Summary: 为镜头时长实验报告提供可直接点击的管理站 HTTP URL，核验展开和三个 JSON 链接。

Auto-updated:
- 镜头时长报告和三份样例 JSON 已接入本机管理站 /shot-duration-v1/index.html，保留在前端静态资源目录，README 补直达链接。

验证: Edge 实测直达、刷新、展开 14 项中的样例和最后一项，逐个点击三份 JSON，均 HTTP 200 且内容与原报告一致。
费用: 无外部服务调用。

No conflicts found in: （未单独核查）


## Follow-up 636 — 2026-12-26 15:35:21
Source: user_input/follow_ups/202612.md - section 636
Summary: 落实群体表演、跨镜状态和复杂调度预演的生成前检查，纳入一个通用姿态连续性评测，回放 S2 旧输入，不出片。

Auto-updated:
- 共用表演调度与内部预演，C8、C9、F4、K8、T7 逐项证据，TC-0061 入库与隔离执行。S2 旧输入复查更新，移教学实验到 eval_labs。

验证: 38 条公共用例准入。TC-0061 独立复核后样本程序回放通过，DeepSeek R1 隔离初测、复测均 60/100，两轮均漏检，不可代替独立审稿。前端 143 通过，生产构建及 HTTP 页面通过。工具 67 通过，管理端合测 364 通过、1 跳过，工作流覆盖 1 失败仅涉及教学目录 13 条未登记引用。
费用: 仅本机隔离文本评测，无收费请求或出片。

No conflicts found in: （未单独核查）


## Follow-up 637 — 2026-12-27 10:42:52
Source: user_input/follow_ups/202612.md - section 637
Summary: 补跨镜连续性判例和可执行的校验，核对双模式交付与试拍资料

Auto-updated:
- 荷叶水阵 80 镜分开本地机位与上传参考，预演可同位置切换同镜三组候选。修订连续性、声音和符纸交代，新增 11 个独立评测用例，清单区分唯一镜头数和生成条数。本批只准备 S34 st17 三组，未提交。

验证: 42 组正反例双跑，工具测试 95 通过，前端 187 通过，确认页 28 通过。浏览器整段播放、逐镜检查 445 份输入、11 个用例页可打开，真实清单 200，1 镜 3 条 12 秒。管理端全套另有教学项目目录引用测试失败，旧版同号资料包缺站位引用未采用。尚无本批实际回片。

No conflicts found in: （未单独核查）


## Follow-up 638 — 2026-12-27 14:36:37
Source: user_input/follow_ups/202612.md - section 638
Summary: 预览及视频清单按图和视频的用途分栏，上传前核对内容、用途和镜头范围。

Auto-updated:
- tools/visual_usage.py、tools/reference_use.py、tools/preview_handoff.py — 按原件路径、媒体类型、摘要与用途隔离审看和生成，提供草稿、仅预览登记及批次检查。校准空景和走位图保留本地，另核对独立外观。旧单镜包同时检查视频。
- projects/ai_video_management/apps/ui 的 SeedanceReview、episodePreview 类型及测试，管理 API 的视频清单与复盘页 — 分开展示送给模型和留在本地的素材，旧资料可查。tools/scene_review.py 增加仅记录诊断，隔离同目录其他集的复盘。

验证: 前端 57 文件 518 项通过，构建通过。浏览器复验 132 版播放器、ST22 直达、复盘页 8 份输入，校准版 6 项参考与 2 项本地留图分开，移动宽度 390 无溢出。原方案 80 组 160 处冲突，131 版仍命中 M020B 图 7。单独重放 M023 旧输入命中图 2 和图 8，未触发上传。

No conflicts found in: 后续 639 明确扩大到全部短剧。保留历史清单内容、回执和可播放性，不自动补生成许可。


## Follow-up 639 — 2026-12-27 14:38:37
Source: user_input/follow_ups/202612.md - section 639
Summary: 将逐件用途核对应用于所有短剧新批次，保留旧片和回执只读。

Auto-updated:
- tools/video_review.py、tools/video_chat.py、tools/media_client.py 和管理端 video_review__route.py — 所有 ai_videos 新批次在准备、授权和恢复上传时核准用途，首传前复核全批，逐组查验并用已核对的内存原件发送。历史未登记清单只读，教学不启用此检查。
- .agents/references/project/preview_standard.md、media_generation_service.md、workflow_catalog.json 及 ai-videos-pipeline 的 prompts-previz、prompts-generate，项目 README、final_specs/spec.md 与工具及应用测试 — 统一登记入口，纠正整包上传指引，增加跨组副本、换件和有效批次测试。

验证: 制作工具 146 项、管理端视频清单与日志及其来源校验 48 项、前端 518 项通过，构建成功。实际检查旧清单和回执均可读取，未登记批次无提交按钮。目录 279 源编号连续。扩展检查仍有教学资料 13 个未登记引用，评测接口来源用例未覆盖两条路由且旧夹具缺 revision，未改动这些模块。

No conflicts found in: 出片授权、付费审计、旧片播放与教学工作流保持原边界。仅在临时目录和模拟连接测试确认及上传。


## Follow-up 640 — 2026-12-27 16:22:10
Source: user_input/follow_ups/202612.md - section 640
Summary: 在制作管理页为 EP1 S1–S6 提供逐场镜头核对入口。按镜头看实际提示词、参考原件、回片及当前剪辑，列明场内位置、门与朝向等连续性检查。

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/SceneShots.tsx、ShotSources.tsx、SceneComparison.tsx、lib/sceneShots.ts — 每场实际剪入顺序、预览、原条、输入与提示词核对，支持原图与视频对照及浏览器标记
- ai_videos/xianjian_retake/episodes/ep01/_internal/scene_shots、_internal/island_v4/hall084 — 还原 082 试剪的逐镜来源和有声分镜。6 场、115 镜、227 条回片、120 段预览、1434 次输入引用和 32 项对照

验证: 原始回执重建目录前后指纹一致。API 和磁盘核验 1508 文件。Edge 实测六场全部镜头、227 条回片、28 张本场背景、32 组关键帧、S2 两次进门和 ST7 切换回片，以及 S1 非顺序镜号回跳。
费用: 本轮使用已有媒体，0 积分

No conflicts found in: （未单独核查）


## Follow-up 641 — 2026-12-27 17:17:33
Source: user_input/follow_ups/202612.md - section 641
Summary: 管理端按左侧导航入口区分常驻页与临时状态。六场各用一页，纵向列表的每镜可独立展开。背景图库与连续性检查置于列表外，正片、分镜和复盘也有可回访的入口。

Auto-updated:
- projects/ai_video_management/apps/ui/src/App.tsx、components/Sidebar.tsx、lib/continuity.ts 与剧目 review_navigation.json — 按左侧真实入口区分常驻与临时页，加入 EP01 六场、082 试剪、有声分镜及整集复盘入口。镜头区块独立折叠，列表外保留本场背景与检查项
- 项目 README、剧目 README、specs/development/ai_video_management/final_specs/spec.md 和 apps/ui/test/scene-shots.test.tsx — 说明页面归属、建立回归测试及逐场直达链接

验证: TypeScript 和 Vite 构建通过。全套 UI 测试 58 文件 524 项通过。实测左侧逐场选中、正片和有声入口、独立展开、直接进入对照、关键帧并进、切换回片、47 镜全展开收起、搜索和 390px 窄屏跳转。

No conflicts found in: （未单独核查）


## Follow-up 642 — 2026-12-27 17:32:53
Source: user_input/follow_ups/202612.md - section 642
Summary: 逐场核对每镜直接并列剪前及剪后秒数，区分单镜、整条原片与多来源拼接，验算实际剪辑时间轴。

Auto-updated:
- apps/ui/src/lib/shotUsage.ts、sceneShots.ts 和逐场核对页。剪前按 Seedance 的整条生成秒数，剪后按正片帧数。多条拼接逐一列出，取用区间单列并标注时长变化。
- 仙剑 EP01 六场数据、核验脚本、项目 README 和 final_specs/spec.md 同步。

验证: 逐镜校验 115 镜 8295 帧。ST26 原片 20 秒，本镜 86 帧 3.58 秒。ST7 两条原片 9 秒、12 秒，剪后 34 帧和 32 帧合计 2.75 秒。227 份生成时长均为整数。
费用: 仅读取既有记录，未生成或扣费。

No conflicts found in: （未单独核查）


## Follow-up 643 — 2026-12-27 17:35:44
Source: user_input/follow_ups/202612.md - section 643
Summary: 每镜显示单独生成、组内生成、借用和实际采用的视频数量，显式说明组间共享来源。每场按实际提交编号去重，展开可核对各原条和采用位置。

Auto-updated:
- 逐场核对页按提交编号去重，单独生成、组内生成、借用与本镜剪入分列，展开可见组别、来源和正片关联镜头。

验证: 原记录 227 个视频，其中单镜 146 个、组内 81 个，采用 31 个。ST26 单独生成 0 个，G1 和 G2 各 7、5 个，采用 1 个。Edge 逐一核对六场、115 镜、227 个来源及 324 次视频选择。
费用: 未新增媒体任务或扣费。

No conflicts found in: （未单独核查）


## Follow-up 644 — 2026-12-27 17:48:58
Source: user_input/follow_ups/202612.md - section 644
Summary: 逐场核对按 Seedance 单个生成视频显示整秒和原记录积分，区分本镜剪入、同条跨镜使用与未采用版本。按提交编号去重统计生成投入。

Auto-updated:
- 使用 generation.json 或同次提交的 video.json 中的 credits 和生成秒数。逐条显示积分、剪入时长及跨镜复用，在场次内分别统计已用与未用的原条投入，点击共用原片时保留同一提交。

验证: 187 份常规和 40 份补拍记录全部核对，227 个视频合计 2009 秒、42640 积分。采用 31 条的整条积分 9500。7 个双来源镜头逐一验证跨镜定位和切换，检查 1508 个文件。TypeScript、Vite、58 个前端测试文件共 531 项通过。
费用: 积分为既有生成记录，本次未新增生成或扣费。

No conflicts found in: （未单独核查）


## Follow-up 645 — 2026-12-27 18:22:51
Source: user_input/follow_ups/202612.md - section 645
Summary: 逐场核对优先展示单镜完整生成原片，按本镜单独生成和组内原片区分。每条从零开始，正片和预演放在收起的对照区。

Auto-updated:
- 逐场核对按当前镜号优先展示 Seedance 单镜完整原件和原视频首帧。全部版本可以直接选或前后切换，播放从 0 秒开始，下载与播放器同源，时长、积分、提示词、参考输入随当前原片变化。对照区展开才挂载分镜和正片。
- EP01 六场快照和核验脚本同步，剧情版本及视频文件不变。管理应用说明、规格与剧目审看入口已更新。

验证: 93 个原分镜有 146 条单镜视频，22 个拆分镜号显示共用或借用原片。六场 115 镜的 613 个版本入口、227 份视频完整下载指纹、7 个跨镜定位与 16 种视口宽度核对通过。实播 ST7 和 ST26 原片至末尾。TypeScript、Vite、58 文件 533 项测试通过，1735 个资料文件核对通过。
费用: 读取存量文件与本机播放，未发起媒体生成。

No conflicts found in: （未单独核查）


## Follow-up 646 — 2026-12-27 18:46:47
Source: user_input/follow_ups/202612.md - section 646
Summary: 镜头标题固定按生成时间顺序列出每个独立生成的时长，重复秒数保留。红色标示当前剪辑真正采用的提交，右侧用本镜正片帧数。核对旧版采用情况。

Auto-updated:
- apps/ui/src/components/SceneShots.tsx、ShotHeading.tsx、ShotSources.tsx 及 lib/shotUsage.ts — 按真实提交时刻保留每次整数秒，采用版本标红；完整原片从零播放，剪后总时长与原片选择解耦。
- 仙剑 EP01 六场镜头索引与 hall084 的 record_source.py、walk_ui.py — 核对原始提交时间、剪辑帧和播放证据。

验证: 通过 5+5+6+7 → 3 且仅第三笔标红的交互用例。Edge 逐镜核验 EP01 115 镜、227 个原片、120 个分镜预览、32 对连续性片段、28 张背景。5 条原片完整播放，7 处跨镜跳转正确。
费用: 只读既有原片及回执，本轮未提交媒体生成任务，新增扣费 0 积分。

No conflicts found in: 本轮核对每镜时长与原片，正片时间线、声音、审批及出片记录未变。


## Follow-up 648 — 2026-12-27 19:25:03
Source: user_input/follow_ups/202612.md - section 648
Summary: 镜头只计明确以本镜为目标且扣费的生成任务，保留实际采用来源及剪后秒数，排查 S1 ST1 十次误报并落实到全剧和共用流程

Auto-updated:
- apps/ui/src/lib/shotUsage.ts、ShotHeading.tsx 和仙剑 scene_shots/series_files.py、verify_billing.py — 按原清单唯一镜头和成功正额提交去重，扣费历史跨版本保持一致。
- hall084/publication.json — 记录 S1 ST1 从 10 条关联误计纠正至 3 笔的原因及三版旧剪辑的原片指纹证据。

验证: 核实服务成功回执 459 笔，排除 4 次失败。225 笔明确归属单镜，合计 22,380 积分。S1 ST1 为 8+9+4 秒、420 积分，三条都已在不同旧剪中使用；全剧同号镜头最高为 S1 ST25 的 6 笔。
费用: 只读既有原片及回执，本轮未提交媒体生成任务，新增扣费 0 积分。

No conflicts found in: 逐笔核对提交编号、终态、整数秒、积分、原始视频与版本标记。原片复用未另计费，未以未采用推断生成失败。


## Follow-up 647 — 2026-12-27 18:46:48
Source: user_input/follow_ups/202612.md - section 647
Summary: 收录通用逐镜原片时长和红标标准，并为仙剑现有分集全部场镜登记可导航的同一视图，区分缺失记录、分镜、试剪及分镜重排。

Auto-updated:
- .agents/skills/ai-videos-pipeline/modules/edit-ai-footage.md、管理端 README、final_specs/spec.md — 工作流 1.4.1.5 统一写明每镜扣费、红色采用标记、同笔去重、原片与时间线口径。
- 仙剑 ep01/_internal/scene_shots、review_navigation.json、剧 README 及应用的 seriesShots.ts、SeriesSources.tsx、SceneShots.tsx、continuity.ts 和正片页 — EP01 至 EP10 和未分集预演逐场入左栏，按场和剪辑版对照原片、分镜、背景与连续性。

验证: 浏览器逐页核实 137 个场页、202 个场次版本、2,055 项镜头记录，默认 886 镜。459 条完整原片均在页面核对，EP01 1,735 份素材检查通过，新增 2,741 个服务器文件逐个比对 SHA-256。工作流源和覆盖页已核对，共 279 个编号源。工作流后端 12 通过、1 跳过，另 1 项因教学视频的 13 条目录外引用未通过。
费用: 只读既有原片及回执，本轮未提交媒体生成任务，新增扣费 0 积分。

No conflicts found in: 只追加场页登记和精确剪辑指纹关联，保留其他导航、正式出片及已有时间线。未改无关的教学视频目录。


## Follow-up 649 — 2026-12-27 19:59:50
Source: user_input/follow_ups/202612.md - section 649
Summary: 补齐实际剪入原片的整数秒和对应扣费，避免没有新增扣费时让人误认为免费，保证同一回执跨镜只计一笔

Auto-updated:
- apps/ui/src/lib/shotUsage.ts、components/ShotHeading.tsx、ShotSources.tsx、seriesShots.ts 与测试 — 当本镜无新增扣费时显示实际原片的整数秒与唯一账单。明确关联而未剪入的原片也可查，未采用不标红。
- 仙剑 hall084/walk_ui.py、scene_shots/verify_series.py、build_series.py 及共用剪辑流程 — 跨镜使用同一原片只计一笔，对历史版本回归测试。

验证: EP01 S1 ST28、ST29 的红色 20 都能从头打开同一原片，回执 800 积分，剪入 26、37 帧。EP03 S37 同号两镜共用 11 秒、220 积分的原片，分别 49、81 帧。实际核对同一回执在原片目录只出现一次，手机和桌面通过。全剧首选页 248 镜补齐剪入原片，64 镜补齐清单明确的未剪入原片。TypeScript 及前端 58 文件 541 项测试通过。
费用: 只读既有原片及回执，本轮未提交媒体生成任务，新增扣费 0 积分。

No conflicts found in: 本镜扣费历史与原片回执分别核对，不将相关视频数当生成次数。核对未剪入、无源、等长多次、非最新采用和跨场同镜号，不修改原始媒体。


## Follow-up 651 — 2026-12-28 09:28:42
Source: user_input/follow_ups/202612.md - section 651
Summary: 在预览页按场连续审看每镜的全部拟用输入。

Auto-updated:
- 预览页新增逐镜输入清单，支持整集与单场、完整提示词、顺序原件及音视频，隔离本地素材。

验证: 前端构建成功，Seedance 组件 10 项通过。Chrome 核对 EP05 14 场 36 镜、原件顺序、弹窗和 TXT 下载，窄屏清单宽度无溢出。

No conflicts found in: （未单独核查）


## Follow-up 650 — 2026-12-28 09:28:23
Source: user_input/follow_ups/202612.md - section 650
Summary: 场级看片页按时间线展开每镜 Seedance 完整提示词和全部拟上传原件，分开呈现本地预演。

Auto-updated:
- S44 场级复盘新增按时间线展开的 8 个拟用输入区块，含完整 Prompt、复制、原图、音视频播放器和下载。预演单列。清单绑定预览版本并核对原件。

验证: test_video_review.py 40 passed；Chrome 核对八镜顺序、八份复制、28 份原件摘要、声样与动画播放及 390px 宽度。

No conflicts found in: （未单独核查）


## Follow-up 652 — 2026-12-28 09:35:05
Source: user_input/follow_ups/202612.md - section 652
Summary: 核实 S44 校准与拟用输入分离造成的漏项，场级审看同时展示空间证据和模型输入，核验逐镜朝向及资产。

Auto-updated:
- S44 八镜重做写实空景，逐镜绑定机位俯视图与几何人物图，校准资料分离，缺图拒绝展示。

验证: preview_handoff 两模式通过，8 镜 44 份。shot_pack 逐镜 sync 未匹配，正式索引 592 项无 S44，未提交视频。

No conflicts found in: （未单独核查）


## Follow-up 653 — 2026-12-28 09:38:50
Source: user_input/follow_ups/202612.md - section 653
Summary: 管理站左侧常驻 Seedance 输入页，按场只读展示拟提交的完整参数、Prompt 和所有参考原件，不混排本地校准或复盘。

Auto-updated:
- 左侧常驻 Seedance 输入，按场读取绑定的预演清单，逐镜展示原文、规格和有序图片视频声样，原件变动报错。

验证: 前端构建通过，视频复盘 API 测试 40 通过，Chrome 直达和侧栏进入均通过，八段提示词逐字核对，44 个下载原件 SHA256 一致。

No conflicts found in: （未单独核查）


## Follow-up 654 — 2026-12-28 09:48:41
Source: user_input/follow_ups/202612.md - section 654
Summary: 第一场逐镜辨认角色与场景物件，统一人物投影和提示词

Auto-updated:
- 8 镜俯视图内置三色三形图例、画内外、机位与门柱标识，同步提示词。

验证: 8 张俯视图逐镜目检，清单哈希核验通过。

No conflicts found in: （未单独核查）


## Follow-up 655 — 2026-12-28 09:50:08
Source: user_input/follow_ups/202612.md - section 655
Summary: 以同机位带景几何走位图替代白底图

Auto-updated:
- S44 采用三维摄影机与逐镜背景构成带景走位图，保留干净场景和俯视图，移除白底视线图。

验证: 检查 8 镜带景图和镜头原件，preview_handoff 常规与生成检查均通过。shot_pack sync 未覆盖，正式索引 592 条没有 S44。

No conflicts found in: （未单独核查）


## Follow-up 656 — 2026-12-28 09:51:13
Source: user_input/follow_ups/202612.md - section 656
Summary: S44 人物比例与表情参考板

Auto-updated:
- S44 调整灵儿三视图和几何头部比例，三人各附三种表情参考，角色成对排列并逐镜注明表演选择。

验证: 前端构建通过，Chrome 核验 13 对三视图和表情板、8 段原文与 57 个文件摘要。未提交视频。

No conflicts found in: （未单独核查）


## Follow-up 657 — 2026-12-28 10:01:59
Source: user_input/follow_ups/202612.md - section 657
Summary: 通用喜悲怒参考板及侧栏常驻可见入口

Auto-updated:
- S44 三人各配喜悲怒通用表情板。常驻左栏整行、折叠入口与按登记索引生成的逐场直达节点，深链自动加载剧目录。

验证: Chrome 从首页滚动导航及点击 S44 直达成功。前端构建与 24 项逐场测试通过，后端 40 项通过。

No conflicts found in: （未单独核查）


## Follow-up 658 — 2026-12-28 10:04:06
Source: user_input/follow_ups/202612.md - section 658
Summary: 重写第一场八镜的参考使用、人物调度、对白节拍、镜头光声及限制

Auto-updated:
- S44 八镜按模板渲染，明确起势、带景图落位、机位、光声、对白与分秒动作。替换拟提交包并更新逐场版本。

验证: 8 镜提示词全文与 57 份原件浏览器核对通过，双模式文件检查通过。shot_pack sync 没有匹配正式索引中 592 条的任何一条，S44 尚未正式出片。

No conflicts found in: （未单独核查）


## Follow-up 659 — 2026-12-28 10:05:13
Source: user_input/follow_ups/202612.md - section 659
Summary: 结构化 Seedance 输入契约、渲染器和预览/出片校验

Auto-updated:
- 共用 Seedance v1 严格模型、两份 JSON Schema、单源渲染器、上传绑定和跨组检查。接入生成前核验、清单及逐场预览，保留历史回看。

验证: 106 项结构、预览及用途测试和 40 项复盘测试通过。实包副本八项错误均被拦截，原包通过。

No conflicts found in: （未单独核查）


## Follow-up 660 — 2026-12-28 10:23:24
Source: user_input/follow_ups/202612.md - section 660
Summary: 两套输入契约纳入强制检查与可见验证栏

Auto-updated:
- 制作主流程、出片说明、预览标准和制作清单加入 Prompt Schema 与上传参考 Schema 两项自动必验。页面据实时校验展示通过、失败或待验。

验证: 126 项工具测试和 40 项 API 测试通过，含手工勾选不能覆盖失败、新旧输入校验、错误包阻断。S44 旧正式索引未覆盖，未提交。

No conflicts found in: （未单独核查）


## Follow-up 661 — 2026-12-28 10:24:29
Source: user_input/follow_ups/202612.md - section 661
Summary: 重做两人开心表情并重新绑定全场输入

Auto-updated:
- 重制逍遥笑容及灵儿浅笑，登载于 S44 版 15。灵儿采用 LY45 与 LY31 校准后版本。

验证: 目检表情板并核对 13 组人物配对，浏览器 59 个文件摘要一致。

No conflicts found in: （未单独核查）


## Follow-up 662 — 2026-12-28 10:24:56
Source: user_input/follow_ups/202612.md - section 662
Summary: 突出提示词栏目、参考、时间及对白，保留原文

Auto-updated:
- 以文本节点高亮栏目、引用、时间和台词，独立复制原文。

验证: 构建完成，Chrome 四种高亮命中，8 段页面全文与文件逐字相同。

No conflicts found in: （未单独核查）


## Follow-up 663 — 2026-12-28 10:25:32
Source: user_input/follow_ups/202612.md - section 663
Summary: 同页大窗逐项预览、键盘切换、独立下载按钮

Auto-updated:
- 图片、音视频及文件名点击弹出同页大窗口，键盘切换和退出，分离下载操作。

验证: 浏览器核验图片、音频和本地隔离视频样例，未开新页或触发下载。

No conflicts found in: （未单独核查）


## Follow-up 664 — 2026-12-28 10:28:27
Source: user_input/follow_ups/202612.md - section 664
Summary: 追溯 LY45 角色锁定与本场派生图，重新从锁定源校准

Auto-updated:
- 查实 LY45 正式卡与 LX 试妆记录。新表情以 LY45 与 LY31 原照为输入，ST3、ST5 另附 LY45 原图。ST1、ST8 保留九图和派生板。

验证: 核对 LY45 原图哈希、三视图来源和派生处理，双模式检查通过，8 镜 59 原件逐一比对。

No conflicts found in: （未单独核查）


## Follow-up 665 — 2026-12-28 10:35:47
Source: user_input/follow_ups/202612.md - section 665
Summary: 从两位定妆原图纠正灵儿正面与逍遥表情参考

Auto-updated:
- 李逍遥改用 X48 B 定妆正脸与原照笑容，灵儿三视图按 LY45 修订。

验证: X48 笑容原像素差为零，逐张对照三套人物卡，审美待本人确认。

No conflicts found in: （未单独核查）


## Follow-up 666 — 2026-12-28 10:37:25
Source: user_input/follow_ups/202612.md - section 666
Summary: 角色定妆原版、派生链与逐项核验页面

Auto-updated:
- 左栏增加资产库，按角色查看整卡、声样、来源和历史候选，镜头可直达选中的包。

验证: 浏览器检查导航、赵灵儿整卡、弹窗、声样时长及背景切换。

No conflicts found in: （未单独核查）


## Follow-up 667 — 2026-12-28 10:38:13
Source: user_input/follow_ups/202612.md - section 667
Summary: 剧级资产唯一身份、来源、版本冲突与实际上传全链核对

Auto-updated:
- 增加剧级资产登记 Schema、文件摘要和来源约束，核对全剧已登记场次并保存差异报告。

验证: 1569 项资产、137 场及 90 个预演，116 处旧来源变化，历史留存原件摘要一致。

No conflicts found in: （未单独核查）


## Follow-up 668 — 2026-12-28 10:39:43
Source: user_input/follow_ups/202612.md - section 668
Summary: 统一定妆整卡、资产引用与提交前版本解析

Auto-updated:
- S44 使用单张整卡和资产库路径，上传原件按编号版本及摘要解析。

验证: 8 镜 44 次引用逐项核对，13 次人物卡引用只用 3 张原件。

No conflicts found in: （未单独核查）


## Follow-up 669 — 2026-12-28 10:41:37
Source: user_input/follow_ups/202612.md - section 669
Summary: 按人物和造型包一对多建模，逐镜选包与声画一致性

Auto-updated:
- 每镜 characterPackages 选择人物阶段与衣装版本，同包绑定卡与音色。制作清单及提交前检查选包。

验证: 跨年龄混用、静默声样变化和漏选包均拒绝。127 项工具测试与 40 项 API 测试通过。

No conflicts found in: （未单独核查）


## Follow-up 670 — 2026-12-28 11:10:44
Source: user_input/follow_ups/202612.md - section 670
Summary: 逐场应用人物包指针与资产校验

Auto-updated:
- 全剧137场886个主版镜头建立选包表及入口，按分集区分重复场号。角色资产库增加待补状态，编译与送审校验人物包及声样。

验证: 137场主版页面与886镜选包接口回测，128项工具、40项API及24项前端测试通过。471镜存在缺项，旧592包不具备提交条件，保留原记录。

No conflicts found in: （未单独核查）


## Follow-up 671 — 2026-12-28 11:11:44
Source: user_input/follow_ups/202612.md - section 671
Summary: 检查场次深链接与现场可用性

Auto-updated:
- 逐场页面增加读取失败重试，链接当前版角色包和Seedance输入。

验证: 原S44直链Chrome加载8镜并跳转输入页成功，137场直链全部通过。未复现先前临时故障。

No conflicts found in: （未单独核查）


## Follow-up 672 — 2026-12-28 11:30:32
Source: user_input/follow_ups/202612.md - section 672
Summary: 核查逐场页面与正式输入 Schema 的边界

Auto-updated:
- 核实正式输入和选包草稿共用入口，但数据与校验范围不同，澄清覆盖口径。

验证: S44 有正式输入绑定，S1 与 S45 为选包草稿，全剧主版 137 场仅 1 场绑定正式输入。

No conflicts found in: （未单独核查）


## Follow-up 673 — 2026-12-28 11:31:47
Source: user_input/follow_ups/202612.md - section 673
Summary: 统一正式和缺失输入审核与全剧报告

Auto-updated:
- 增加正式输入强 Schema 和逐镜五项审核。制作清单和页面按同一审核函数重算，未绑定的候选资料与可上传原件隔离。

验证: 全剧137场886镜逐项审核，S44八镜通过，136场878镜未绑定正式输入，审核命令返回1。130项工具测试、40项接口测试通过，前端构建及三场浏览器核验通过。

No conflicts found in: （未单独核查）


## Follow-up 674 — 2026-12-28 11:38:37
Source: user_input/follow_ups/202612.md - section 674
Summary: 继续补齐全剧正式输入和资产

Auto-updated:
- 补齐仙剑主版 EP01–10 与番外 136 场 878 镜，保留 S44。按集场镜绑定 Prompt、机位空景、俯视、带景位置、角色整卡和声样，区分回忆画外音与现场口型，纠正同号场次和道具；增加 shot_pack sync --scene-inputs 无拷贝整集审计。补选 12 个番外角色供审看。未生成视频。

验证: 主版逐场审计 137/137 场、886/886 镜，5409 项登记原件异常 0，跨场指针异常 0；141 项工具测试、40 项 API 测试通过。浏览器抽测 S44 等场次高亮和弹窗、两集 S31、旧链接，资产库接口 86 套。旧流程另报 592 个无效包，未覆盖。未做远程 ASR、独立审稿或出片确认。
费用: 角色、场景合计 124 张图与 15 条声样，具体结算以服务审计为准；未提交视频。

No conflicts found in: （未单独核查）


## Follow-up 675 — 2026-12-28 12:29:49
Source: user_input/follow_ups/202612.md - section 675
Summary: 水月宫前殿重新勘景与环境母图审看

Auto-updated:
- 对照仙灵岛实机走查，在资产库背景下登记 BG66 水月宫前殿整体环境候选母图与四张游戏实机对照。母图独立大幅展示，保留原镜头指针。

验证: 构建通过；浏览器逐张打开 1672×941 母图及四张实机图，未触发下载。S44、S45 共15镜五项检查通过。候选未替换在用原件，不出片。
费用: 经审计的 Codex 图片 1 张

No conflicts found in: （未单独核查）


## Follow-up 676 — 2026-12-28 12:37:35
Source: user_input/follow_ups/202612.md - section 676
Summary: 仙剑分集场镜连续编号及校验

Auto-updated:
- 仙剑全剧逐集逐场重编号，主版分镜和 Seedance 输入统一为常驻场次页。每镜保留状态、原片、Prompt、参考与浏览器重出标记，场景信息汇总核验、背景、原片和连续性。旧链接映射到新编号，冻结原片保留来源编号。

验证: 137 场 886 镜正式输入全通过，5414 项资产无异常。前端读取 209 份版本表共 2111 镜次。142 项工具、40 项 API、69 项 UI 测试通过，构建成功。浏览器验证旧链接、跨集、重出标记刷新、弹窗和镜头定位。

No conflicts found in: （未单独核查）


## Follow-up 677 — 2026-12-28 13:31:57
Source: user_input/follow_ups/202612.md - section 677
Summary: 依据水月宫实机材质重制前殿环境母图并核对资产页

Auto-updated:
- 以实机与原主供殿照片为依据重出无木门母图04，统一主页。登记人物、环境和机位派生的 v2 强校验。逐镜直达资产主页，主页按当前编号回链镜头。环境缺项纳入出片前必验。

验证: 5418 项文件核验，86 个角色包，68 个环境主页覆盖 886 镜。878 镜可按登记来源复算，484 镜同主页母图、394 镜不同来源、8 镜缺来源。原五项均通过，新环境验收不通过 137 场，待补多视图和空间资料，未出片。144 工具、40 API、69 UI 测试通过。浏览器核对前殿 40 镜回链与 EP04 S1 8 镜主页链接。

No conflicts found in: （未单独核查）


## Follow-up 678 — 2026-12-28 13:55:11
Source: user_input/follow_ups/202612.md - section 678
Summary: 全剧逐包验收、双引擎仿真与主页对比

Auto-updated:
- 全剧 98 个环境页登记 Blender 和独立 Unity 工程同机位可见面试模，加入并排、拖动、斜视与大图对照。环境和人物区分版本在用与验收完成，强校验接入逐镜出片清单。保留原水畔树桩工程和当次主版改动。

验证: 核验 5958 份文件、98 个环境主页与 887 个回链、86 套角色文件。浏览器实测 196 张对比缩略图入口与人物包。144 工具测试、40 API 测试通过，前端构建通过。UnityAgentLab 受条款窗口阻止，独立工程批处理正常，未操作 Rainbell。137 场环境待验，136 场人物待验，未生成视频，未做外观及音色人工放行。

No conflicts found in: （未单独核查）


## Follow-up 679 — 2026-12-28 14:32:52
Source: user_input/follow_ups/202612.md - section 679
Summary: 将已验证的 Blender 和 Unity 文件链接接入环境页

Auto-updated:
- 环境主页同机位对比区提供 Blender 原文件、Unity 工程包下载及场景路径

验证: 98 套工程哈希和场景文件核对，水月宫前殿浏览器双下载验证，前端构建、后端 40 测通过

No conflicts found in: （未单独核查）


## Follow-up 680 — 2026-12-28 14:57:00
Source: user_input/follow_ups/202612.md - section 680
Summary: 建立可环视的前殿 Blender 工程

Auto-updated:
- 水月宫共用立体粗模与 13 个机位，房间连接与陈设待复核

验证: Unity 导入 1092 个网格，Blender 多机位渲染及主页下载实测

No conflicts found in: （未单独核查）


## Follow-up 681 — 2026-12-28 14:58:47
Source: user_input/follow_ups/202612.md - section 681
Summary: 按建筑组织并删除冗余文件

Auto-updated:
- 整栋建筑工程归属校验和资产主页，移除 98 套单视角工程、缓存及重复文件。旧配置和部分脚本保留

验证: 两栋 21 张环境卡，5474 资产核验无异常，137 场 887 镜引用审计通过。旧包检查 invalid 592 缺俯视或走位预演引用，未改镜头包

No conflicts found in: （未单独核查）


## Follow-up 682 — 2026-12-28 15:19:51
Source: user_input/follow_ups/202612.md - section 682
Summary: 多机位实景材质建模与对照

Auto-updated:
- 两栋整楼多视角照片材质与几何细节试拍、Unity 建筑预览和机位切换、审看页四版对照

验证: Blender 重开 13/11 机位已打包，Unity 重开渲染 7 机位、三次切换，浏览器预览及下载、43 测、5501 项资产通过。既有 592 个旧资料包仍缺走位引用，艺术验收待审

No conflicts found in: （未单独核查）


## Follow-up 683 — 2026-12-28 15:42:32
Source: user_input/follow_ups/202612.md - section 683
Summary: 本机启动器直接选中客栈和大堂机位

Auto-updated:
- 本机 OpenInn.cmd 启动器及 Unity 看景菜单直达客栈

验证: 启动场景与活动窗口确认为 yuhang，建筑预览相机 hall

No conflicts found in: （未单独核查）


## Follow-up 684 — 2026-12-28 15:55:27
Source: user_input/follow_ups/202612.md - section 684
Summary: 实例来源与拍摄前验证、全量补建

Auto-updated:
- 逐场绑定 Blender 实例，强制逐镜写实来源、几何标识与复杂动作 Unity 预演，环境及人物主页展示原件清单、验收与版本，登记资产可独立查看。

验证: 73 项测试和 UI 构建通过，98 环境 101 状态，43 个工程重开，505 张校核图，6069 个原件核验。137 场 885 镜均待验收，不放行，旧包 check invalid 592。

No conflicts found in: （未单独核查）


## Follow-up 685 — 2026-12-28 16:42:39
Source: user_input/follow_ups/202612.md - section 685
Summary: 勘景记录、差异核查与电影化环境设计

Auto-updated:
- 实机复走和游戏对照，43 套工程分版细化及五向校核，增加主页实机与新旧广角对照，锁妖塔重做八角青瓦、太极台及雪景。

验证: 73 项测试、UI 构建和浏览器抽查通过。复开 43 工程，核对 101 个状态、505 视图、885 镜绑定。场景和取材点非逐一对应，未逐项艺术验收，原有资料包 592 项未通过，禁止送拍。

No conflicts found in: （未单独核查）


## Follow-up 686 — 2026-12-28 18:21:14
Source: user_input/follow_ups/202612.md - section 686
Summary: 实例独立工程与导航

Auto-updated:
- 仙剑环境库与左栏按地点、实例、区域、机位组织。拆分水月宫与余杭客栈的 Blender 工程，校验实例文件唯一性，旧入口转到新主页。

验证: 73 项后端与 30 项前端测试通过，构建和原地址浏览器下载校验通过。43 份工程经 Blender 打开，137 场 885 镜绑定一致。101 组仍待校准验收，高清图持续补齐，592 包缺俯视或走位引用，未放行拍摄。

No conflicts found in: （未单独核查）


## Follow-up 687 — 2026-12-28 18:37:13
Source: user_input/follow_ups/202612.md - section 687
Summary: 统一环境资产的 Blender 下载权限展示层级

Auto-updated:
- 场景背景仅实例主页展示工程和布局下载。移除机位页下载，旧工程链接转回实例，停用工程退出列表。

验证: 前端构建与37项测试通过。浏览器验证总览、41地点、43实例、86区域及4机位，水月宫两次下载指纹和余杭客栈旧工程跳转通过。

No conflicts found in: （未单独核查）


## Follow-up 688 — 2026-12-28 18:51:25
Source: user_input/follow_ups/202612.md - section 688
Summary: 环境改为递归空间树、独立实例和LOD，迁移仙剑环境并校验导航

Auto-updated:
- 新增环境空间树 Schema、归属与出片校验，递归左栏与主页按空间导航，分开切换状态和查看 LOD。迁移 116 节点，更新客栈两套工程和卧房模块，登记取材与美术设计。Seedance 增加逐镜所属空间。

验证: 75 后端和 41 前端测试通过，生产构建通过。Chrome 实测 116 节点、43 个实例入口、跨层状态、旧链接与首场47个镜头链接。137场885镜空间绑定和页面路由核对通过。753个游戏检查点、61份路线记录。LOD、通路定位与写实图仍有缺口，592包未通过，不放行拍摄。

No conflicts found in: （未单独核查）


## Follow-up 689 — 2026-12-28 19:20:29
Source: user_input/follow_ups/202612.md - section 689
Summary: 复查余杭客栈逍遥卧房取景、布局和色彩连续性，修复工程与五向参考图

Auto-updated:
- 按 PAL98 实机探路和 EP01 试剪重新布置逍遥卧房。布景宽 7.5 米、深 6.5 米，床尾暗口与柴房对接。定装采用实拍色系，西墙格盘不标围棋。整楼接续调整及独立复核见 690、691。

验证: 检查 132 个落点、222 段相邻路线、55 个阻挡点和试剪 16 帧。m16 两排书架净距 1.076 米，床窗重叠 59.56%，窗扇开合 21 次。床面织物仍较亮，按影片控制高光。候选包已通过校验，最终验收另按 690 执行。

No conflicts found in: 保留既有拍摄原片、人物资料和在用镜头编号。未提交视频生成。


## Follow-up 690 — 2026-12-28 21:23:41
Source: user_input/follow_ups/202612.md - section 690
Summary: 仙剑环境逐处实玩，逐项校验，独立会话复走反证与修复复核。完成证据随模型和参考图变更失效。

Auto-updated:
- 设立逐取景区域实机复走与独立复核证据门槛。新会话实际操作存档，封存盲看观察，再对照五向写实图、整楼工程、已拍画面和通行实测。两次连续独立通过且对应当前指纹才承认该区域，换图、换工程、换空间或连接后失效。资产卡展示证据和缺项，不沿用旧通过状态。

验证: 197 项定向 Python 测试和 107 项界面测试通过，配置、技能、工作流和 follow-up 检查通过。m16 候选卧房第 7/8 轮、柴房第 6/7 轮各自连续通过，新版整楼更改后重新验收。m21 暂存校验覆盖 137 场 885 镜，病房两轮退回保留。继续处理 691、692 的版本，不据此对整剧放行。

No conflicts found in: 已保留现有剪辑、视频与历史快照，未提交视频生成或替用户批准，没有改动其他剧的审查结论。


## Follow-up 691 — 2026-12-28 23:51:07
Source: user_input/follow_ups/202612.md - section 691
Summary: 复走暴露柴房门外隔墙、大娘卧房楼层与楼上连廊问题，按同一客栈两状态校正连通、锚点和镜头归属

Auto-updated:
- 修正余杭客栈两种现场状态的室内连通和定位。柴房门通向北席，病房在一楼，卧房、两间客房与二楼回廊同层。校准实机房间到布景的投影，补齐 9 处通口和 21 条路线的层高、地面、遮挡复测。新建同项目内候选引用检查，已拍条保留拍摄时快照。未把中间版替换成线上定稿，视觉返工与最终发布承接 692。

验证: m27 两状态均以原存档抽查 7 片新区域共 1422 个落点，另查卧房和柴房；每状态 9 个门口、21 条路线均无缺项与碰撞。两套 31743 对象工程脱离源目录复开通过。promote.py m27 演练覆盖 137 场 885 镜、217 个客栈引用和 74 个可编草案，未提交生成。结构性检查不作视觉放行。

No conflicts found in: 保留原拍摄快照、审计及并行改动。实机未发现独立入口的两处补景不作已验证原作位置。


## Follow-up 692 — 2026-12-29 01:49:27
Source: user_input/follow_ups/202612.md - section 692
Summary: 处理余杭客栈独立退回的东墙、病床长枕和卧姿接戏，补查客房椅间、后厨灶间、各层陈设与空间取景；重新锁定本版素材后复走。

Auto-updated:
- 余杭客栈两套整楼候选已重做并锁定。按实机修三轴、案椅、长枕与卧姿、柴垛通口、灶廊、柜台和楼梯，补街巷、井边洗衣盆与打斗后倒凳茶具。按试剪第42–46镜补暗板两组同机位开合、竖杆间隙和独立控光。把临时机位和变景实测纳入验收及管理端。阶段止于候选，独立复核与上线另记。

验证: m31 两个独立文件空目录打开，66+12机位、231+43处锚点无缺失。实测两态各21段4133点，杆端各57525个测距样本，最近31毫米。65张定装、218个选择器、75个可编辑引用试发布核验。328项Python、107项前端测试、生产构建与四项仓库检查已过。旧轮卧房退回后新轮进行中，尚未判作验收通过。

No conflicts found in: 沿用同实例主工程与原片事实，候选工程、派生勘景和写实空镜分开，未改历史视频或批准新拍摄。


## Follow-up 694 — 2026-12-29 06:47:05
Source: user_input/follow_ups/202612.md - section 694
Summary: 按实机走查与第 3 集已拍镜头校正水月宫空间，区分基准、接戏和遇袭后。逐项核对主供殿、侧室、清泉室、丹房与宫门机位来源。

Auto-updated:
- 本会话范围由用户调整为仅余杭客栈，原有勘景进度保留并移交其他独立会话。关闭本会话的该项任务，未作资产验收或发布。

验证: 交接时核对己方后台进程，已停止跨范围的渲染及测量；交接前基准空间机位 68 个、遇袭后断烛处仍需复核。没有改动其他会话的资产、工程和审查结果。

No conflicts found in: 按用户最新分工终止本会话对应工作，只归档本会话跟进条目。


## Follow-up 697 — 2026-12-29 08:59:06
Source: user_input/follow_ups/202612.md - section 697
Summary: 连续写入勘景文件使环境树请求在返回前被反复作废，合并加载中的刷新。

Auto-updated:
- 修正 useContinuity 收到连续文件变更时反复废弃未完成请求的问题。允许当前剧快照先送达页面，再将等待期变更合并刷新。增加连续通知回归用例，保留原有工作区内容。

验证: vitest 三套相关测试共 47 项通过，tsc -b 通过，Vite 构建通过。8766 实页在运行实机采集与图片生成时能打开环境详情和五向大图，已验证莲湖、水月宫等实例下载指纹。

No conflicts found in: （未单独核查）


## Follow-up 693 — 2026-12-29 05:34:03
Source: user_input/follow_ups/202612.md - section 693
Summary: 对锁定的客栈工程逐房间重新走查，按回放证据解决质疑。补齐状态专属的独立复核、画面与页面，验证角色通行、原片衔接、资产指针及历史保护，逐项记录仍未通过的边界。

Auto-updated:
- 保存各版独立实机与审查回执，按实机质疑修正卧房双窗与暗板、柴垛前物件、二楼房间和梯口等，补充变景、门槛、托盘、椅背、卧姿和接地测试。新指令把工作收束至余杭客栈独立资产，后续本版签核、安装与页面验证由 695 和 698 继续，不再比对影片。

验证: 逐份核对 48 个独立会话报告摘要与 193 条实机路线计数，18 份通过、25 份退回、5 份未完成，历史结果未计作新工程签核。两版各 9 个门洞、21 条通路、4113 个采样点；环境复核单测 201 项通过，管理页构建与浏览器基本预览通过。

No conflicts found in: 只记录余杭客栈前一阶段的复查结果，保留原始历史记录，其他地点不在本轮改动范围。


## Follow-up 698 — 2026-12-29 09:14:17
Source: user_input/follow_ups/202612.md - section 698
Summary: 余杭客栈资产重建与验收仅以实机、写实定装、完整三维场景和空间复测为依据。移除本资产页镜头跳转、旧片比对和与已有拍摄的耦合，保留历史文件。

Auto-updated:
- 余杭客栈的环境页改为只读资产、实机研究和三维测量，不扫描或展示历史镜头和成片，不对下游资料包执行同步。整楼实例保留下载与可复制的定位命令，并增加两层实测导航、放大和补景标识。

验证: 资产相关 Python 231 项及前端 17 项通过。常态和变景共 180 个机位及 10 项操作通过隔离打开测试。桌面和手机候选楼层导航各核对 7 个和 4 个入口，检查指向、图片、对话框和开关。配置、技能、工作流目录和日志四项检查退出码均为 0。

No conflicts found in: 仅在余杭客栈切断镜头依赖，未动历史引用和其他地点。此条完成资产页与验收边界调整，模型当前仍在逐项独立挑战，未将未审区域标记为完成。


## Follow-up 696 — 2026-12-29 08:42:58
Source: user_input/follow_ups/202612.md - section 696
Summary: 仅重建十里坡山径与山神庙并按同版三轮实玩、开工程独立验收。

Auto-updated:
- 用户后续限定仅做环境背景。hill_temple 下完成 PAL98 三空间实机研究、全剧反查、山径与庙内外两份米制母工程 m05、十五张五向原生图及二十张逐镜原生空镜候选。仅保留空景与昼夜切换，项目验收和写回待独立核验，未据此宣称交付。

验证: 两工程独立开档，原版 S7、S8、S12 实测 9377 格和 17454 条邻步的地面与硬几何未报阻断。正式登记、同版三轮复审与新页面尚未完成，继续按用户收窄后的范围核验。
费用: 未调用视频生成。图片按本剧 request_log.md 的真实请求和回执计，不推定费用。

No conflicts found in: 只写本组 hill_temple 研究、制作及背景资产，bed689 只读。此阶段未改登记与分镜。


## Follow-up 695 — 2026-12-29 08:39:25
Source: user_input/follow_ups/202612.md - section 695
Summary: 延续余杭客栈已有工程，按实机和影片修正西客房、门前街巷，开放独立会话操作同版 Blender 检查房间与楼梯，并逐项发布验收凭证。其他地点不在本次范围。

Auto-updated:
- 按用户更新的范围只处理余杭客栈。保留已有进度，将西客房、门前街巷及楼内十一处空间合入 m36 两套整楼，五图共 65 张。独立会话从指定存档实玩并自行指定 Blender 测量。资产页不再提供镜头入口。

验证: 两版均复测 21 段主通路、69 段机身净空、180 个可定位机位和 10 项开合操作。独立复核西客房通过，柴房和卧房发现未审衔接，卧房合板和李大娘房光色退回，已补查六级踏面和穿楼。未把自行测量当成独立放行。

No conflicts found in: 本条记录范围切换、整楼阶段产物和实际退回结果。新版修复、重复审查与最终上架续记 700。没有修改其他团队的资产、工作工程或审查记录，不触碰分镜和影片。


## Follow-up 700 — 2026-12-29 13:17:31
Source: user_input/follow_ups/202612.md - section 700
Summary: 只接续余杭客栈。按独立实机复审核查合板隐蔽性、柜体、六层柴垛、穿楼和李大娘房光色，完成同版双工程验收。只用环境资产与实机资料，不关联或修改镜头、视频和其他团队的项目。

Auto-updated:
- 在已有客栈工程上完成暗板连续木纹、三屉与门窗开合检查，保留原实验和54份审查。m38调整大娘房日光与地面，两态保持m37非灯物体校验值。65张五向候选图均可解码，两个整楼工程已独立打开。

验证: 重读两份最新模板，审核9个空间的最后有效报告，分项继承18/104，当前22.31%。两间补景房、两张变景表已启动首审，仍有跨图实操待续。未签收、未发布。

No conflicts found in: 仅限余杭客栈。用户更新为v2后取消连续三轮和下游动作前置，分项台账、复审及交付转701。共享validator仍有旧轮次条件，未改。


## Follow-up 706 — 2026-12-29 16:19:09
Source: user_input/follow_ups/202612.md - section 706
Summary: 调整侧栏折叠状态并验证资产库导航

Auto-updated:
- 首页 Eval Suite 默认折叠，直达评测页展开。顶部资产库入口显示标题、加载进度及失败提示。

验证: 构建及 Eval Suite 177 项测试通过。8766 浏览器实测折叠切换、直达评测页和资产库加载 86 套登记成功。接口单次耗时约 5.9 秒，未改变后端校验。

No conflicts found in: （未单独核查）


## Follow-up 705 — 2026-12-29 16:18:46
Source: user_input/follow_ups/202612.md - section 705
Summary: 移除独立生成页面及专用后端和数据

Auto-updated:
- projects/ai_video_management/apps/{ui,api}、tests、项目及根 README、final_specs/spec.md、.agents/references/project — 删除独立创作页面、导航、API 代理、测试和目录项，清理旧构建、缓存和专用副本，保留请求审计。

验证: 前端构建及 8 项测试通过，检查 65 个 API 路径，旧接口返回 404。后端写入测试 60 通过，12 项评测相关失败，涉及评测数据格式与路由覆盖。

No conflicts found in: （未单独核查）


## Follow-up 709 — 2026-12-29 16:27:40
Source: user_input/follow_ups/202612.md - section 709
Summary: 删除共享演员库全部内容

Auto-updated:
- ai_videos/_actors、ai_videos/_deleted/_actors、archive/obsolete_ai_videos/wushen_juexing — 清除库及回收区文件 570 个和逐字节相同的归档选角图 6 张，不调整旧剧引用。

验证: 两个目录均不存在，206 个跟踪文件显示删除，核查本机缓存与归档，无新备份。

No conflicts found in: （未单独核查）


## Follow-up 708 — 2026-12-29 16:25:47
Source: user_input/follow_ups/202612.md - section 708
Summary: 排查资产库服务异常并修复错误显示

Auto-updated:
- 资产库纯文本 500 延时重试一次，保留结构化错误和手动重新加载。日志发现热重载取消请求，无法逐条关联。

验证: 前端构建、错误恢复单测通过。8766 浏览器注入一次纯文本 500 后自动请求真实接口返回 200，显示 86 套人物包。

No conflicts found in: （未单独核查）


## Follow-up 710 — 2026-12-29 16:29:09
Source: user_input/follow_ups/202612.md - section 710
Summary: 左侧导航统一中文显示，保留英文、缩写和数字

Auto-updated:
- 管理端主树、资产库、审查单、调研与评测导航统一转换已识别拼音，路径与编号不变。仙剑环境与表演目录新增中文名测试。

验证: 27 项相关测试通过，194 文件定向类型检查及 Vite 构建通过，8766 实测仙剑世界与表演库。全量 tsc 尚有其他会话移除资产页后旧测试引用错误。

No conflicts found in: （未单独核查）


## Follow-up 713 — 2026-12-29 16:51:08
Source: user_input/follow_ups/202612.md - section 713
Summary: 清除指定剧的本地文件、专属入口及缓存

Auto-updated:
- 已清理指定目录及其专属资料和导航引用，保留共享资源及 Git 历史。

验证: 前端构建通过，8766 目录索引及浏览器侧栏已核验，指定条目均消失。

No conflicts found in: （未单独核查）


## Follow-up 714 — 2026-12-29 16:52:20
Source: user_input/follow_ups/202612.md - section 714
Summary: 清理三部指定剧的工作区内容和专属缓存

Auto-updated:
- 已清理指定目录及其专属资料和导航引用，保留共享资源及 Git 历史。

验证: 前端构建通过，8766 目录索引及浏览器侧栏已核验，指定条目均消失。

No conflicts found in: （未单独核查）


## Follow-up 715 — 2026-12-29 16:52:31
Source: user_input/follow_ups/202612.md - section 715
Summary: 按同样范围删除猫咪店长剧及专属缓存

Auto-updated:
- 已清理指定目录及其专属资料和导航引用，保留共享资源及 Git 历史。

验证: 前端构建通过，8766 目录索引及浏览器侧栏已核验，指定条目均消失。

No conflicts found in: （未单独核查）


## Follow-up 716 — 2026-12-29 16:53:07
Source: user_input/follow_ups/202612.md - section 716
Summary: 核对并移除空白声音目录

Auto-updated:
- 已清理指定目录及其专属资料和导航引用，保留共享资源及 Git 历史。

验证: 前端构建通过，8766 目录索引及浏览器侧栏已核验，指定条目均消失。

No conflicts found in: （未单独核查）


## Follow-up 712 — 2026-12-29 16:49:40
Source: user_input/follow_ups/202612.md - section 712
Summary: 测量首页与接口，优化加载性能并回测

Auto-updated:
- tools/asset_registry.py、projects/ai_video_management/apps/api/routes/video_review__route.py、libs/infrastructure/readers/file__reader.py — 导航只做结构校验，资产按分类或单件核验，复用图片校验并限制并行度，扩大故事板与音频清单读取上限。
- apps/ui/src/App.tsx、lib/continuity.ts、components/{AssetLibrary,ProductionCards,StoryboardPlayer,EpisodeStoryboard}.tsx、tests/test_asset_navigation.py、apps/ui/test/{continuity-refresh,audio-storyboard-preview}.test.tsx — 解耦索引加载，详情按需取图，增加回归测试。

验证: 生产构建通过，前端 94 项与后端 290 项通过。本机 Chrome 8766 连续三轮主内容可见时间中位数，首页 200ms，仙剑故事板 988ms，角色库 1500ms，环境库 1496ms。12 次加载均无 HTTP 错误。资料包失效标记未更改，展开参考仍可能缺图。

No conflicts found in: （未单独核查）


## Follow-up 718 — 2026-12-29 17:02:06
Source: user_input/follow_ups/202612.md - section 718
Summary: 核对共享目录并移除空白入口

Auto-updated:
- 移除侧栏 ai_videos/_shared 入口。目录有 2995 个文件，保留仙侠、西幻与公共资产库依赖。

验证: 前端构建和侧栏 12 项测试通过，8766 浏览器确认共享源目录不可见，三个正常入口仍在。

No conflicts found in: （未单独核查）


## Follow-up 721 — 2026-12-29 17:09:21
Source: user_input/follow_ups/202612.md - section 721
Summary: 精简侧栏顶层导航

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/Sidebar.tsx、src/styles.css、test/drama-page-obsolete.test.tsx — 移除展开和折叠时的顶层资产库与 Seedance 输入快捷入口，保留项目内导航和公共资产库。

验证: 生产构建通过，六组 85 项前端测试通过，本机 Chrome 在 8766 和 5174 验证两种状态。

No conflicts found in: （未单独核查）


## Follow-up 722 — 2026-12-29 17:11:12
Source: user_input/follow_ups/202612.md - section 722
Summary: 删除侧栏顶部横排页面入口

Auto-updated:
- projects/ai_video_management/apps/ui/src/components/{Sidebar.tsx,SeedanceInputsPage.css}、src/styles.css、test/{scene-shots,drama-page-obsolete}.test.tsx、e2e/request_logs.spec.ts、项目 README、.agents/references/project/paid_services.md — 删除顶部五个模块快捷按钮和专用样式，保留目录操作及直达路由。

验证: 构建、85 项测试、生产和开发两种模式请求日志端到端测试及导航折叠实测均通过。

No conflicts found in: （未单独核查）


## Follow-up 717 — 2026-12-29 17:01:34
Source: user_input/follow_ups/202612.md - section 717
Summary: 教学视频实体目录和前后端导航统一嵌入 ai_videos

Auto-updated:
- 实体目录与 Git 路径迁至 ai_videos/edu_videos；后端只展示一个顶层分类，教学系列不计剧目；更新导航、课程、热点、审查、清单及脚本路径，旧书签与本机隐藏联接兼容。

验证: 14220 条 Git 路径等值迁移；36 份当前清单归属正确；8766、8848–8851 正常，浏览器核验二级导航与旧书签。前端238、制作工具106、后端教学相关36通过，构建成功。扩展后端复跑中6项短剧提交模拟校验失败。

No conflicts found in: （未单独核查）


## Follow-up 727 — 2026-12-29 17:31:58
Source: user_input/follow_ups/202612.md - section 727
Summary: 资产库增加制作指南与模板目录

Auto-updated:
- 仙剑 1_资产库 首项为制作指南与模板虚拟目录，关联两份原始 Markdown，登记加载中同样可用。

验证: 构建与 44 项测试通过。8766 首页及剧目页实点两份原文均打开，测试期间旧版 Reader 分块曾返回 404，刷新后通过。

No conflicts found in: （未单独核查）


## Follow-up 723 — 2026-12-29 17:22:07
Source: user_input/follow_ups/202612.md - section 723
Summary: 删除本仓库的 Kimi 自动 hooks、插件入口、安装指令与本机对应的启用副本。保留手工命令和其他插件。

Auto-updated:
- .kimi-code/plugin、AGENTS.md、CONVENTIONS.md、README.md、.agents/references/project/{ai_video_workflow.md,workflow_catalog.json} — 删除本仓库的 Kimi 提交提示与收尾插件、安装说明和发现源，只保留 MCP 与显式检查。
- tools/{followup,workflow_catalog,scene_board,skill_pack}.py、tools/tests/test_{followup,agent_compat}.py、.agents/skills/{ai-videos-self-check/SKILL.md,ai-videos-pipeline/modules/prompts-generate.md} — 移除钩子参数、自动汇聚与自动同步要求，检查只读，显式 done 或 merge 汇聚。
- projects/ai_video_management/{libs/infrastructure/readers/shot_pack__reader.py,apps/ui/src/components/EpisodeWorkflowPage.tsx}、projects/spec_driven/tests/unit/test_{safe_resolve,tree_walker}.py、findings/test_system_proposal.md — 清理自动运行的提示与旧提案内安装步骤。
- tools/tests/test_agent_compat.py — 验证 Kimi 项目只声明 MCP，扫描现行入口、共用技能、管理应用、软件提示、全局测试规范及内容智能体，防止重引入插件、旧 hook 命令或旧流程。

验证: 检查项目目录只余 .kimi-code/mcp.json。本机配置无对应插件或 hook，未修改其他项目的用户配置。31 项入口、同步、目录与日志回归通过。显式 MCP、8 个共用技能、11 组 286 源编号与 follow-up 校验通过。

No conflicts found in: 项目入口、README、共用规范、技能与工作流目录无自动 hook 执行或安装指令。

## Follow-up 703 — 2026-12-29 15:35:53
Source: user_input/follow_ups/202612.md - section 703
Summary: 从主导航直达跨剧公共资产库与旧库标识。

Auto-updated:
- 管理界面增加 /public-assets 与独立资料加载，公共资产库旧库标识和详情支持查看来源、设计、原图与空间模型。

验证: 在 5174 与 8766 的首页和项目页点开左侧入口、切换机位及揭顶，抽查茶坡焙坊下载包的模型、原图与校验值一致。后续导航分层在 720 跟进。

No conflicts found in: （未单独核查）


## Follow-up 724 — 2026-12-29 17:23:50
Source: user_input/follow_ups/202612.md - section 724
Summary: 整理四个根导航

Auto-updated:
- 左栏统一收束为 Eval Suite、审查单、工作流、AI Videos 四个常驻目录，公共资产和各剧资料随 AI Videos 分层展开；按后续指令追加第五个临时目录。

验证: Chrome 从全新会话通过 AI Videos、仙剑奇侠传、1_资产库、镜头资产打开并刷新目标。相关 Vitest 12 个文件 325 项通过。

No conflicts found in: （未单独核查）


## Follow-up 726 — 2026-12-29 17:27:39
Source: user_input/follow_ups/202612.md - section 726
Summary: 统一五组目录及子项样式

Auto-updated:
- 统一五个根节点的字重、行框、箭头与缩进，移除审查单勾选图标。

验证: Chrome 核对五项字重 400、字号 14px、行框 36px、箭头横坐标均为 15px。

No conflicts found in: （未单独核查）


## Follow-up 725 — 2026-12-29 17:26:36
Source: user_input/follow_ups/202612.md - section 725
Summary: 统一跨会话可导航的页面交付和临时入口

Auto-updated:
- 第五组 _transient 使用共享站内入口登记，可独立移除。仓库强制唯一左栏与交付前验证，加入 check-navigation.mjs，独立 HTML 和视频审核页复用项目左栏。

验证: Chrome 新会话从根页面点击至指定资产库再刷新，静态页和视频审核页可看到五项目录。临时入口注册、移除、源文件保护、外站与凭证拒绝、写入来源检查通过。

No conflicts found in: （未单独核查）


## Follow-up 728 — 2026-12-29 17:35:05
Source: user_input/follow_ups/202612.md - section 728
Summary: 合并资产库分类及页面内的第二左栏

Auto-updated:
- 资产库取消内容侧栏，镜头条目按集和场次展开。搜索用索引，原件只核验选中的镜头。地图、商店、曲目、游戏素材子项复用主左栏。仓库规则禁止第二左栏。

验证: 生产版 Chrome 在仙剑奇侠传镜头资产中点击 EP04 S1 水月宫前殿，刷新仍选中，主左栏 1 个、内容区侧栏 0 个，2 份原件。构建、资产与连续性 42 项及后端相关 84 项通过。

No conflicts found in: （未单独核查）


## Follow-up 699 — 2026-12-29 13:11:24
Source: user_input/follow_ups/202612.md - section 699
Summary: 仅做山径、庙坪和正殿的环境背景、正式关联及其验收。

Auto-updated:
- 中断阶段交接至 §730。保留原组山径 m07、庙内外共用 m08、原图、实机核验基线及 34 个待验收登记项。当前组 05 模板限定独立环境，原有逐镜资料留原处，本轮不改镜头和视频。

验证: 复读 m08/registration/pending_receipt.json，核对山径 c3c0d26f5a04、庙内外 4c1cfce125d7 及正式登记。原会话中断时三份独立实机基线已存，尚无分项签收。原始审查、失效与缺件留痕，补齐细部、复审与正式发布由 §730 接续，未认作已验收。
费用: 原 15 张定装图的调用按对应 request_log.md 与 receipt.json 核对，未推算原会话扣费。交接动作无付费请求。

No conflicts found in: （未单独核查）


## Follow-up 731 — 2026-12-29 17:43:11
Source: user_input/follow_ups/202612.md - section 731
Summary: 实测并优化剧目页加载、导航与接口开销

Auto-updated:
- 分镜页提前并行加载，按视口加载缩略图，按文件类型合并刷新。缓存导航数据和带哈希的静态包，增大媒体分段读取块。

验证: 前端构建通过，相关测试分批通过，后端验证静态资源、导航失效、媒体范围读取。Edge 实测仙剑 473 镜首屏只取 11 张图，冷启列表 3.70 秒，两次刷新 3.51 和 1.22 秒，刷新脚本样式传输 0，末镜定位 1500.55 秒。机器负载影响时延。

No conflicts found in: （未单独核查）


## Follow-up 704 — 2026-12-29 16:13:14
Source: user_input/follow_ups/202612.md - section 704
Summary: 排查仙剑环境和人物资产入口退回旧展示的原因，核对实例工程、人物包与实际页面，修复已证实的界面问题，保留制作数据。

Auto-updated:
- projects/ai_video_management/apps/ui/src/lib/continuity.ts — 资产登记与审看卡独立加载，单卡异常逐个报告，站点与实例层次由登记决定。
- projects/ai_video_management/apps/ui/src/components/EnvironmentLibrary.tsx、AssetLibrary.tsx — 实例工程下载与角色包原件入口。

验证: 真实登记核验 47 份 Blender 与 47 份布局及 86 套角色包的 430 份原件 SHA256 全部相符。余杭、水月宫及两套变体工程实下载 200 且摘要相符。资产导航刷新隔离测试 10 项通过。只核验文件，未变更资产或代签验收。

No conflicts found in: （未单独核查）


## Follow-up 707 — 2026-12-29 16:20:13
Source: user_input/follow_ups/202612.md - section 707
Summary: 接续 704。提供能直达各项资产定义及校验器的本机可核对链接，查清集体退回旧导航的触发条件。

Auto-updated:
- tools/schemas/ — 核对资产、环境、逐镜选包、动作和正式输入等 10 份强契约在管理站的源链接。
- projects/ai_video_management/apps/ui/src/lib/continuity.ts — 定位原有审看卡校验拒绝 shrine_hall 后抛弃整本、从旧原始目录暴露同名资产入口的链条。
- 管理应用的全局源文档和导航 — 强 schema 随唯一源目录发现，支持按定义定位。清理退役工具后最终有 10 份 JSON Schema，父级链接按源 ID 定位，编号重排不改变链接。
- projects/ai_video_management/README.md、tools/scene_assets.py 和校验回归 — 统一索引十份强契约及四个校验器。场镜契约一次导出逐场选包、动作记录、实景空镜凭据。逐项比对源模型、导出内容和工作流父节点。

验证: 比对 536786abb、15:49 的山神庙登记回执与修复前快照，确认四份登记与审看文件的写入，连续性文件摘要等于回执输出。294 张卡仅 shrine_hall 被旧表达式拒绝。Chrome 从左栏逐一打开 10 份 schema，正文逐份与源文件一致，7 个定义锚点及人物包直链通过，剧级契约从首页点击与刷新通过。工作流后端 56 项通过，Windows 无符号链接创建权限跳过 1 项。14 个相对链接有效，索引中的四条命令在隔离目录导出的 10 份 JSON 与仓库逐份一致，原文件未动。相关工具回归 309 项通过。

No conflicts found in: 退役的资产总览、角色画廊与旧导航分支均已移除，维护位置见 FR-111。

## Follow-up 720 — 2026-12-29 17:07:01
Source: user_input/follow_ups/202612.md - section 720
Summary: 把公共资产库放在 AI Videos 下，展示完整场地和多机位图组。

Auto-updated:
- 将公共资产库设为 AI Videos 的独立子项。完整场地按地点、实例、分区、机位展开，研究备选另列。补齐图册与指南.md 的同源校核图、章节定位、工程下载与离线打包，补充 FR-112 和项目 README。

验证: 导航和图册相关 16 项单测、TypeScript 检查及 Vite 构建通过。5174 与 8766 从首页实点至图册、机位和章节，5 处场地的 43 张原图与校核图加载正常，测试工程字节一致。5174 整包实下载并核对 1 份 MD 及所有工程。

No conflicts found in: （未单独核查）


## Follow-up 711 — 2026-12-29 16:30:26
Source: user_input/follow_ups/202612.md - section 711
Summary: 全剧统一现行资产导航与强 schema。移除旧剧内资产入口、替代页面和静默回退，缺登记明确报告，保留实体资产与审计。

Auto-updated:
- projects/ai_video_management/apps/{ui,api}、libs — 所有短剧共用登记资产树。移除目录画廊、人物视频页及旧接口。地点 → 实例 → 房间和机位，工程仅挂在实例，人物按主体和版本。缺登记或单张卡损坏明确提示，不能切回旧目录。
- tools/、.agents/、specs/development/ai_video_management/final_specs/spec.md — 移除旧导航生产器和模板指令。登记、导航、下载、深链与缺失状态统一按 FR-111。

验证: 工作区重现并确认一次合法 shrine_hall 下划线触发旧解析器丢弃整本清单。最新快照实测 41 个地点、49 个实例、113 个机位、86 个人物包的 1602 个链接均唯一选中。实测逍遥卧房、返回实例与损坏审看卡片，49 个工程、49 份布局、430 个人物包文件 SHA 对齐，实例下载抽查通过。后端导航、人物与写入保护 158 项通过，UI 构建通过。场镜引用 137 场 885 镜可解析，正式出片闸门另行验收，未改任何剧数据。

No conflicts found in: （未单独核查）


## Follow-up 719 — 2026-12-29 17:05:26
Source: user_input/follow_ups/202612.md - section 719
Summary: 清查共用工作流、技能、文档与执行入口中仍指向旧流程及相互冲突的规则，清除替代路径。保留当前授权和审核要求，不对单剧做适配。

Auto-updated:
- AGENTS.md、CONVENTIONS.md、.agents/、projects/ai_video_management/README.md、specs/development/ai_video_management/final_specs/spec.md — 统一六模块、登记资产、逐镜资料和独立审查。删除过时的全局入口、旧导航、旧执行示例和互相矛盾的指令。
- tools/ 与管理应用 — 生产读取、场镜检查、审核、剪辑、教学和预览仅执行现行契约。删除旧模块编辑、拼装、绕过验收、自动替代审核和本地转写。保留历史审计可读，媒体和单剧数据未动。
- tools/tests、管理应用前后端测试 — 用实际契约核验，并对撤下的命令和页面做负向回归。软件提示工具由 spec_driven 021 单独收尾。

验证: 全局守护、审查、人物、剪辑和工作流测试 45 项通过。管理应用导航、人物和来源保护 158 项通过，前端构建通过。137 场 885 镜的场镜引用检查通过。正式出片复核仍有角色包验收、实例和逐镜背景证据等阻断，未签发出片结论。MCP、8 个共享技能、11 组 287 源与 follow-up 检查通过。

No conflicts found in: （未单独核查）


## Follow-up 730 — 2026-12-29 17:40:18
Source: user_input/follow_ups/202612.md - section 730
Summary: 恢复十里坡与山神庙环境制作及 v2 独立验收，交付同版资产和实测结果。

Auto-updated:
- 阶段成果。找回第05组 m07/m08 与三份原始首审工单，接续独立首审，实机两次复走三空间，补山径两种药草连通、台基、石材纹理、西中窗、门柱内外定位、灯光和定装。山径 m09 和共用庙 m11 已联景。后续左栏需求连同剩余图像、分项复审、终审及正式发布一并转 hill-temple-navigation 继续，当前未完成验收。

验证: 组内实机复走 123/123 帧，实测 9377 格和 17454 条相邻边，外坪石台 88 格和外围 56 格、门洞 1.880 × 2.316 米、联景 604 个共点及过界支撑均有记录。m08 三卡曾实测层级、预览、下载、复开，续测首页遇接口 500 和超时仍需复验。首审外坪及实例原报告 FAIL 已收，其他工单未齐。正式资产仍待验收。
费用: 截至 2026-12-29 14:32 UTC 请求审计。Codex 静态图 17 笔，11 笔已返回、4 笔报错、2 笔在途由接续记录结算。未返回费用，无视频或声音生成。

No conflicts found in: （未单独核查）


## Follow-up 701 — 2026-12-29 15:10:01
Source: user_input/follow_ups/202612.md - section 701
Summary: 只续余杭客栈。接续700，11空间13表104项，优先补齐独立首审，再按变更影响复核，保留锁定项，独立终审与正式发布分开报告。

Auto-updated:
- 已从中断会话找回余杭客栈 m38/v2/acceptance.json、原工程和独立首审原件。11 空间、13 张表采用分项继承，后续执行记入 §729。

验证: 前次 13 表已有独立首审，旧版有 19/104 项明确锁定，加权 23.46%。本条关闭旧会话接续记录，未计终审或发布通过。
费用: 仅取回既有证据。

No conflicts found in: 未修改共享校验器、剧外资产或已有镜头。


## Follow-up 729 — 2026-12-29 17:38:10
Source: user_input/follow_ups/202612.md - section 729
Summary: 恢复余杭客栈工程、分项审查与交付

Auto-updated:
- 保全前次成果并完成 m46 两种整楼、院东与东南通路修复、65 张五向原图与回执校验。分项验收交接页及原环境模板均接入管理界面 _transient，地点、实例、机位沿用常驻树。后续随实测更新本条。

验证: m46 两态各 4,384 个院落静态姿态无穿碰和失托。每态 71 段云台路线、三档高度、111,618 次采样通过。院落 1、3 独立审核通过，4、5 仍在修复。模板和报告从左栏进入并刷新成功。正式树全链接、工程终审和正式发布未签。
费用: 新增图片经仓库带审计入口，未提交视频。

No conflicts found in: 仅操作 yuhang 两个实例及其验收页与模板导航，其他制作组保留。


## Follow-up 732 — 2026-12-29 20:51:44
Source: user_input/follow_ups/202612.md - section 732
Summary: 补齐公共资产库的页面、附件、图册章节和临时资料左栏入口并验证能到达。

Auto-updated:
- 公共资产库归入 AI Videos 左栏。图册章节、正式场地与研究备选、设计机位、模型勘景、总图剖视、工程下载与来源均可逐层进入，内部续做记录和工程快照挂在 _transient。

验证: 5174 已核现有 238 个页目标、250 个附件与来源项，209 个本地下载比对原文件。外站只核地址。原服务曾超时，恢复后复测两条 _transient 入口，均已从左栏点击并刷新到正文。新增场地随编目产生对应子项，收齐后再跑全量。

No conflicts found in: （未单独核查）


## Follow-up 734 — 2026-12-29 21:52:30
Source: user_input/follow_ups/202612.md - section 734
Summary: 管理应用临时导航按组折叠，支持在刷新的完整深链接上自动展开并选中，保留原独立链接、常驻入口与单项移除语义。

Auto-updated:
- 按授权给共用 _transient 增加可折叠层级。以带空格的 › 分组，保留同名页面各自的完整标题、地址、删除按钮、深链自动展开和当前项高亮。旧标题继续平铺。已同步导航检查脚本、前端测试、项目指引与 FR-111。

验证: 前端 tsc 和正式构建通过。Vitest 临时入口、资产导航、懒加载三组 25 项通过。项目虚拟环境加仓根运行导航、写入来源和资产导航 103 项通过，另有既有的 publisher 重复 Operation ID 警告。8766 真浏览器已核实分组、原件、刷新和正式技能入口，逐条清单随仙剑 130 记录。

No conflicts found in: 只修改临时导航展示及对应验证，不变更五个根入口、权限、永久导航强 schema 或删除语义。服务短暂无响应后自行恢复，未重启。其他人物资料和其他会话登记保留。


## Follow-up 733 — 2026-12-29 20:54:20
Source: user_input/follow_ups/202612.md - section 733
Summary: 核对并补齐李逍遥人物资产页及链接目标的左侧导航入口

Auto-updated:
- 李逍遥人物页与证明项接入原站左栏 — 同时解析正式目录和 _transient，按原路径打开项目页、动作与技能、历史版本及内部资料，支持刷新与深链定位，保留签署原件。补齐入口说明和核验脚本。

验证: TypeScript 与隔离 Vite 构建成功，四组 UI 测试 57 项通过。正式站点 8766 的 nav04tree 实际展开 1105 个目录，快照 8731 个文件在左栏逐项匹配，无遗漏和重复。另测技能刷新、跳帧、图组筛选及 143 个站内目标，后续增量随人物交付复核。
费用: 沿用文件服务与现有目录树，按人物拆分清单和证明索引，无新后端、付费调用或视频生成。

No conflicts found in: 核对共享树变更，静态页以签名基线校验后增量发布，保留旧构建及其他会话改动。


## Follow-up 736 — 2026-12-29 23:51:49
Source: user_input/follow_ups/202612.md - section 736
Summary: 仙灵岛及水月宫交接、验收进度与工作版勘景对照接入同一左栏，逐项核对实例与机位的可达性。

Auto-updated:
- 仙灵岛与水月宫勘景对照页已接入左栏 _transient，按 13 实例、42 机位展示 210 对原始图和模型试拍，附带额外测试图与逐项正式页跳转。脚本改同站独立文件，发布前复核指纹。

验证: 8766 左栏实点、刷新与高亮核查通过。浏览器读取到 13 状态与 42 机位，打开 1672 和 1152 宽的两类原图。首轮逐张点击已核实 105 张，后续更版随剧内续制记录复测。

No conflicts found in: 仅增加本组独立静态目录与对应导航项。未改其他组、未重启共享进程、未绕过正式页签核。


## Follow-up 737 — 2026-12-30 05:11:59
Source: user_input/follow_ups/202612.md - section 737
Summary: 从图册章节自动建左栏并核对每个锚点，补上取材和旧库标注入口。复测三维展示、刷新与临时链接。

Auto-updated:
- 公共图册向目录提供真实章节，左栏按标题生成章节和选中路径，保留旧版目录兼容。研究备选的有工程筛选及其分类可直接导航。扩充浏览器核验与断点快照。

验证: 四套前端 31 项通过，tsc 与 Vite 构建成功，8766 发布并验证，5174 逐章进入 14 节后刷新定位通过，工程筛选三处与临时两项通过，金叶栖庭三维拖转、揭顶及三个机位验证通过。全部场地版本定稿后重跑整库核验。

No conflicts found in: （未单独核查）


## Follow-up 738 — 2026-12-30 05:36:56
Source: user_input/follow_ups/202612.md - section 738
Summary: 为互动勘景补可重访的入口，切机位复用模型，实测刷新、机位、左栏、折叠和轻量版模型。

Auto-updated:
- 公共资产库按图册实际章节生成左栏，补齐取材记录、legacy、研究备选工程筛选。每个有模型的场地从总览、可揭顶项到每个三维机位都支持独立地址、左栏选中、刷新复位和浏览器返回。新增机位实点校验及单一图册机位定位链接。

验证: 4 组 Vitest 共 32 项通过，tsc 与 Vite 静态构建通过。5174 实点金穗丘城和涧门角堡详情、图册章节并刷新，通过研究及正式样本机位验收。8766 实点取材、legacy 与研究工程筛选并刷新通过。全库逐项验收随最终目录更新。

No conflicts found in: （未单独核查）


## Follow-up 739 — 2026-12-30 06:15:54
Source: user_input/follow_ups/202612.md - section 739
Summary: 让左栏同样覆盖各场地和全库离线文档的校验表与原始坐标，核验页面和下载件逐项对应

Auto-updated:
- 公共资产左栏的工程与图纸可下载坐标 JSON、矢量平面 SVG 和场地校验表，图册有全库校验表。严格核对目录指纹并保留 Blender 坐标原始换行。

验证: 通过 5174 左栏逐项打开金穗丘城的试打包目录，4 个网页下载逐字节匹配本次试包，坐标文件保留 3121 个 CRLF。两站坐标文件一致。待全库高清出齐后核对最终包。

No conflicts found in: （未单独核查）


## Follow-up 740 — 2026-12-30 07:20:26
Source: user_input/follow_ups/202612.md - section 740
Summary: 为左栏选景、图册索引和多机位选择器准备与原图绑定的小图，详情和下载保持全分辨率，对照实际传输量及链接。

Auto-updated:
- 场地卡、图册目录和机位栏改用原图对应的 672 像素小图，详情、放大与下载保留原图。左栏验证加入小图实际解码。

验证: 前端 4 组 34 项通过，tsc 和 Vite 构建通过。5174 试目录检查 12 个完整场地和 13 个备选，首页 24 个封面及内图共 1787126 字节，试制 180 张小图。最终目录待全量复查。

No conflicts found in: （未单独核查）


## Follow-up 744 — 2026-12-30 10:11:10
Source: user_input/follow_ups/202612.md - section 744
Summary: 将公共资产库的续做记录和工程快照迁入常设制作记录；保持原链接、直接打开与刷新选中，核对无遗留临时登记。

Auto-updated:
- 公共资产库增加常设「制作记录」，将续做记录、工程快照归到对应左栏路径。保留原文件网址并移除两条重复的临时登记，快照源文件归库。

验证: 4 组 35 项测试、TypeScript 与 Vite 构建通过。5174 和 8766 实点两页并刷新，5174 复核常设选中项及临时清单，其他登记未删除。

No conflicts found in: （未单独核查）


## Follow-up 746 — 2026-12-30 10:17:51
Source: user_input/follow_ups/202612.md - section 746
Summary: 仙灵岛与水月宫的三项常驻入口归入仙剑资产库，保留直链、核对左栏跳转并清理对应的临时登记。

Auto-updated:
- 仙剑奇侠传 1_资产库的场景背景 → 仙剑世界 → 仙灵岛下常驻勘景对照、资产验收与交接、分项进度，保留三个原网址和原有场景层级。静态勘景和两篇文档支持直接打开、刷新后展开唯一选中条目。同步 42 处机位说明和两份文档，实测后撤回本组三条临时登记。

验证: 管理站定向 vitest 三文件 22 项、tsc -b 与隔离构建通过。8766 在撤回前后分别运行 check-navigation.mjs --via，三项点击刷新均通过。交接 84 个链接、进度 99 个链接各核对 56 个目标，交接图 18 张可读。撤回前 633 条，撤回后其余 630 条原样保留。
费用: 本次导航修正无收费外部生成

No conflicts found in: 仅处理本剧本组路径、文案与登记，其余剧目和已有项目保持原状。


## Follow-up 742 — 2026-12-30 10:06:23
Source: user_input/follow_ups/202612.md - section 742
Summary: 余杭客栈长期资产及验收交接页归仙剑奇侠传正式资产目录，撤掉同一页面的临时入口，验证左栏与刷新。

Auto-updated:
- 余杭客栈在仙剑奇侠传资产库的地点层永久显示分项验收与交接，工程和布局仍由实例层提供。制作指南与模板保留环境会话模板。两份文档沿用剧目录与旧地址，仅撤下本组两条临时快捷入口，兼顾既有书签和其他地点。更新侧栏回归测试和管理端 README。

验证: Vitest 的 environment-library 与 continuity 共 50 项通过，tsc -b 及隔离 Vite 构建通过。管理端 check-navigation 从左栏实点两页，移除临时入口后 nav741.py 用新 Chrome 重新点开并刷新两页，均为 permanent 且唯一选中，交接文档 16 条业务链接与登记清单相符。见剧内 bed689/729/nav/entry741 原件。
费用: 本机测试，无外部生成。

No conflicts found in: 仅扩展仙剑 yuhang 地点子项。撤下指定的两条旧入口后其他 714 条原样保留。


## Follow-up 747 — 2026-12-30 10:54:03
Source: user_input/follow_ups/202612.md - section 747
Summary: 复核全仓可提交文件、补齐忽略与大文件防护，按可恢复范围合并内部历史小文件

Auto-updated:
- .gitignore 和 Git 索引补齐本机媒体、模型、下载、浏览器缓存与派生输出的排除规则。保留 1,531 份本地原件与两个未登记的依赖仓库，取消父仓库追踪。
- 用 tools/internal_archive.py 将 34 个已收轮教学审查及旧版本快照的 1,704 个文本整合为 41 份归档，另用 LineRecords 将 1,311 份逐句记录归入 27 个索引，其中 2 个已存在。原有检查单、签核和仍按旧路径读取的资料保留。
- tools/edu_review.py 支持归档后的校验和结果读写，tools/qc_review_run.py 把完整命令事件留在审计。tools/git_hygiene.py 检查暂存区和推送内容，本机已安装 pre-push，忽略项和超过 10 MiB 的新增或修改均拦截。同步文档和工作流目录。

验证: 暂存项从 61,772 减至 57,290，逐项目录和对象核对通过，已跟踪的忽略项为 0。全部 89 个档案共 5,184 条记录 SHA 通过，新增 1,704 条逐个还原验证，逐句索引全部回读。工具及管理端相关测试 153 通过，Windows 无法创建符号链接跳过 1 项。本地测试仓库与三个备份分支推送模拟通过。

No conflicts found in: 清理范围外原有暂存内容未变。进行中的约 54 MiB 审查单维持原件。教学 t21_h_pylori 已有一处审稿人未打勾和一处报告指纹差异，归档前后相同。未提交、推送或改写历史。


## Follow-up 748 — 2026-12-30 11:52:16
Source: user_input/follow_ups/202612.md - section 748
Summary: 从李逍遥人物卡直达验收分项与表演对照，分清制作通过和本人批准，并检查最新修订凭据的永久左栏入口。

Auto-updated:
- 人物主卡直接展示制作验收和本人批准的分项，提供人物、动作、技能、进度、验收与表演六个永久入口。已签原件使用同摘要归档中的证据。本轮修正旧复审回指路径和五项历史签表误读。保留其他人物目录。

验证: TypeScript 和 Vite 通过。8 个测试文件 84 项通过。正式 8766 主卡 1550、1280、1024 三档宽度下六项可见且不重叠，六项点击及刷新均落到对应常驻左栏。核验当时 15380/15380 项在李逍遥，重复、临时或跨角色 0。nav08links 原件与归档跳转逐字节复核通过。
费用: 本次导航修改与实测无付费调用，制作用图单列在角色原请求日志。

No conflicts found in: （未单独核查）


## Follow-up 745 — 2026-12-30 10:15:12
Source: user_input/follow_ups/202612.md - section 745
Summary: 场景背景按类型、聚合层、地点、实例、子空间及机位显示，场地状态切换、继承与工程归属清晰。永久条目必须在对应资产库分支可达。

Auto-updated:
- 公共资产库按制作指南与模板、环境资产、人物资产、道具资产、其他资产及制作记录展开。环境下直列场地名，实例内递归展开建筑、楼层、房间、状态和机位，支持继承变化及外景对照。新增空间直达搜索、按集合定位基础模型，网页勘景使用版本化文件避免覆盖正在读取的 GLB。

验证: 实际从 5174 首页经左栏进入全部 13 处场地，按路径进入七环白城临庭静室并刷新继承状态。七环白城 134 条路径、60 个下载目标和茶坡焙坊 42 条路径、29 个下载目标已过逐项检查。4 组 42 项测试及前端构建通过。测试 320、393、768 和 1440 像素宽度，整库链接和局部模型定位继续复验。

No conflicts found in: （未单独核查）


## Follow-up 750 — 2026-12-30 13:24:17
Source: user_input/follow_ups/202612.md - section 750
Summary: 用户明确授权仓库级约定。区分可随时清理的一次性内容和需长期保留的资料，要求长期资料落在真正归属的正式左栏，检查跨人物与环境误挂、重复登记、交付入口和刷新恢复。接入 Kimi/Codex 共用入口、制作接续、预览交接与导航文档，纠正把人物招式版本示例写入临时栏的误导。

Auto-updated:
- CONVENTIONS.md「页面交付与左侧导航」、AGENTS.md — 用户明确要求全仓库跨会话遵守。按清空临时区后的影响分类。仅随时可丢弃的一次性内容可进 _transient。需要留存或尚不确定的资料放在实际归属的长期目录并建正式左栏入口。写清独立入口、用户可见文件、跨人物与环境引用、缺入口处理、接续纠错和交付复验。
- .agents/references/project/ai_video_workflow.md、preview_standard.md、.agents/skills/ai-videos-pipeline/SKILL.md 与 resources/assets.md、.agents/skills/ai-videos-char-assets/SKILL.md、ai_videos/xianjian_retake/2_世界观人设 下的人物和环境制作会话模板 — 开工、资产补齐与预览交接指向共用规则。保留项目、角色、实例的原始归属。
- projects/ai_video_management/README.md、specs/development/ai_video_management/final_specs/spec.md — 明确临时登记的清理语义，用一次性排版试样替换招式原速视频的临时登记示例。保留左栏和折叠操作。

验证: 11 份文档条款、锚点、技能入口、模板复制区、git diff --check 通过。正式 8766 重新核对覆盖页，11 组 287 源全部编号，0 个现存引用漏登，3 项为未配置的用户级可选文件。共用 7 份来源与 2 个模板实测常驻选中。入口、共用约定、工作流和两模板按最新标准脚本从首页进入、刷新 5/5。管理站导航与工作流测试 51 项通过，Windows 无法创建符号链接跳过 1 项，目录测试 7 项通过。证据 .audit/adhoc_agents/2026-12-30/navigation-retention-750/verified.json，SHA-256 0a6f489c2d12c12119017bd91db127667b6e1852e6187092d4f54bf2fbfa6442。

No conflicts found in: 沿用现有目录身份和编号，核对计算结果与当前登记完全一致。没有新建导航页、改动临时栏行为、批量迁移其他会话资料或清空临时区。共享站超时期间使用同版只读实例，正式站恢复后重新实测，未重启共享服务。


## Follow-up 749 — 2026-12-30 12:56:31
Source: user_input/follow_ups/202612.md - section 749
Summary: 检查并合并可安全整合的细碎内部记录和类似小文件，核对全部本机 Git 引用并列出超过 20 MB 的文件。

Auto-updated:
- 按所属目录把 4,121 份 JSON 与 800 份文本归并为 18 份可校验的内部归档，覆盖历史提示与参考、生成记录、研究候选和已完成回执。道具装备登记按原路径并发读写，旧版预览的续跑与管理应用都支持无实体父目录的归档记录。
- 按用户授权仅从进行中的审查单移出重复的工具事件，完整原件在本机审计保存。Git 中由 56,591,670 字节降至 432,986 字节，保留全部审稿人消息及线程、打勾和签名。另忽略重复进程输出、几何快照与导航展开缓存。

验证: 全部 4,921 份归档原件试解包并逐条核对 SHA，再以管理应用读取器从只有归档的临时目录逐条核验。107 个归档的 10,105 条记录校验通过。离线核对 1,177 个续跑相关路径与 291 个已完成任务，8 次审稿共 42 条回复保持一致。工具测试 135 项与管理应用测试 51 项通过。索引共 52,389 项，最大单文件 5,622,297 字节，命中忽略规则及超过 20 MB 的文件均为 0。本机 133 个提交及全部 Git 对象中的 54 个超限历史版本列入本机清单。

No conflicts found in: 仅归并可核验的历史材料，保留在用的原路径、未收轮资料及其他会话的改动。没有改写历史、提交或推送。完整原件与清单位于 .audit/adhoc_agents/2026-12-30/compact-small-records-20261230-125224/。


## Follow-up 735 — 2026-12-29 22:38:00
Source: user_input/follow_ups/202612.md - section 735
Summary: 接续 #730 十里坡及山神庙环境资产。核对本组全部用户页和链接，从管理应用根目录独立点击永久与临时入口并刷新，完成剩余图像、同版独立复审、终审与发布核对，保留既有原件。

Auto-updated:
- 原会话中断。沿用其审计与素材，已在本剧 2_世界观人设/background 和场景背景树的十里坡下加入常驻验收与交接页，按本次用户要求无临时导航。页面连接三处机位及两套实例。旧版核验、正式修订和发布接续在同一目标 #743。

验证: 4 份前端测试共 52 项通过，tsc、Vite 通过。新 Chrome 左栏及刷新验收页两次解码全部 54 张图并确认 5 个入口，check-navigation.mjs 通过本页与两套实例。旧版三处机位与地点同名，按完整路径实测全部通过，标签唯一性校验未过，随 #743 用新版机位名称重测。证据在 hill_temple/evidence/resume730/navigation/site743d、live743e、nav743old。
费用: 本段导航和本机核验无收费调用。历史出图以原始 request_log.md 为准，不补造。续跑取回及修订见 #743。

No conflicts found in: 未修改其他组资源或机位，本组临时导航条目为零。登记和正式发布待 #743 实测。

