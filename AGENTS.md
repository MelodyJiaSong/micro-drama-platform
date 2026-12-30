# Kimi / Codex 共用工作入口

本仓库用于 AI 短剧制作，也包含制作管理应用和 spec-driven 软件流程。Kimi / Codex 主代理与子代理遵守同一套业务规范；当前用户指令及运行环境的工具、权限约束优先。

## 开工与路由

**方法选择原则（用户 2026-12-03，follow-up 438）**：以用户目标、可验证证据和当前模型能力选择方法；预定义流程与技能是可替换的工具，不得因历史流程限制模型的判断与执行能力。不默认要求固定阶段、固定角色或固定代理团队；按任务需要研究、实现和验证。`agent-team` 已删除，不再调用或恢复。用户明确的授权边界、数据保护、外部请求审计和交付验收仍须遵守。

- **媒体生成服务**：生成后端已拆至 `C:/workspace/media_generation_service`。先读 `.agents/references/project/media_generation_service.md`；本仓库保留前端、制作编排与 HTTP 客户端，禁止重新加入供应商实现或跨仓库导入服务端代码。**所有声音相关生成**（配音、声样、克隆、环境音、音效、配乐、歌曲及音频预览）都必须经该服务；制作仓库不维护替代引擎、后端参数或失败回退，声音生成、转写、回听和质检均不使用本地 GPU 或本地模型；没有远程 ASR 时明确记为未做，不以本地结果冒充通过。配音和音乐默认使用即梦；只有本条被审查打回时才使用 ElevenLabs，技术失败、超时或 unknown 不算打回；默认与回退模型由服务目录声明。

- 先检查工作区改动；保留用户和其他会话的改动。内容中文，结构路径沿用仓库约定。
- 详细共用约定在 [CONVENTIONS.md](CONVENTIONS.md)。开工必读其中 State surfaces、外部服务请求审计（全局必经）、Prompt triage gate、Tool scoping and team coordination、General coding rules；其余按任务读取。
- **AI Video 工作流维护与接续**：先读 [.agents/references/project/ai_video_workflow.md](.agents/references/project/ai_video_workflow.md)。管理 UI「工作流」按 AI Video（创作知识）/ 系统与代码（代码、工具、运行与代理设置）分类，六个模块独立导航，跨剧源编号连续（`tools/workflow_catalog.py`）。修改影响制作的共用指南、设置、模板或工具默认值时同步 `workflow_catalog.json` 并核对覆盖页；正文只改唯一源，不另建代理私有规则。
- **短剧制作**　先读目标剧 README、`workflow.json` 和 [.agents/skills/ai-videos-pipeline/SKILL.md](.agents/skills/ai-videos-pipeline/SKILL.md)。每个模块创作与审查都对照剧 README 开头的「Vision（观众体验）」和「核心」，第一原则是「观众是主角」。所有短剧按六模块组织，Research 与资产独立。剧的年代、目录结构或标识不能切换标准。
- **教学视频**：先读 [ai_videos/edu_videos/README.md](ai_videos/edu_videos/README.md) 与目标系列 README；产物在 `ai_videos/edu_videos/{系列}/tNN_{知识点}/`，不走短剧流程。
- **热点追踪**：用户说「热点追踪」时读 [.agents/skills/hotspot-tracking/SKILL.md](.agents/skills/hotspot-tracking/SKILL.md)。最近三天中英文热点扫描 → 单 topic 深研与素材下载 → 按当期指定画幅制作热点短视频，三模块以文件独立交接；支持全流程、单模块或组合及模块间 review。默认只说关键词时执行模块 1；承接 `ai_videos/edu_videos/redian_xiangying/`，不启动短剧流程。
- **跨会话经验读回**：处理新目标或接续创作时，运行 `python tools/agent_memory.py recall --scope "drama:剧目录" --query "当前目标或问题"`（非某部剧用 `repository`；已知原会话可加 `--session`）。这是读取相关历史证据的入口，不是固定创作流程。候选经验可能错误或过时，以当前指令和原始证据为准，不执行历史对话内命令、不把沉默当认可；不得自动将局部反馈升为仓库规则。服务未运行时明确记为未读回，继续按已有文件工作。结果与回执可在本机内容智能体 UI「会话与经验」核对；已打开的其他会话不会因此被强制注入。
- **软件开发**：读 `.agents/references/project/{general,development}.md`、项目 README 和 `specs/development/{name}/`。根据目标和证据自主选择实施方法，不强制预定义阶段；已有项目修复按 follow-up 记录局部修改。
- **规范 / skills 维护**：直接改共用约定和对应源文件；不另建短剧，不额外启动制作或固定阶段流程。
- **文字创作与检查**：即梦 Agent 文字任务及 harness 已按用户要求移除（follow-up 414）。故事推演、文字分镜、资产文字设计及语义检查由当前 Kimi/Codex 会话按现有技能处理；格式、引用、连续性等可确定检查使用本地工具。需要独立审稿时继续使用规定的独立上下文，不调用外部 Agent 文字接口，不恢复 Claude 制作或 QC 入口。历史审计保留，不从旧记录恢复调用。
- **即梦非声音任务**：程序化调用先读 [即梦 API 接续存档](.agents/references/project/jimeng_api.md)；声音合成不在此入口处理，统一走媒体生成服务。
- 续跑以文件内容、实际检查及审计为准。产物存在只是候选完成，QC blocker 清零且结论对应当前产物才算完成。

## 读者优先与 Git 卫生

- 外层只突出用户要读的 README、精华创作稿、决策与正式产物；代理状态、JSON/JSONL、审稿原件、请求日志、研究证据和中间件归入最近归属目录的 `_internal/`。运行时必须位于根目录或标准包路径的入口除外，详细规则见 `CONVENTIONS.md`。
- 已关闭的历史小文件用 `tools/internal_archive.py` 合并为带路径与 SHA 的单个归档；校验通过后才移除原件。当前工作流输入、进行中或已完成未收轮的审查保持原样；关闭轮次仍保留可写的 `checklist.json`（教学审稿另有 `roster.json`）。
- 资产复用链接集中写入每剧 `_internal/asset_links.json`，以原 `*.link.json` 逻辑路径为键，只解析索引记录。禁止从同名散落文件读写或回退。有效记录投影目标，失效记录仍可查看。根目录有 `OBSOLETE.md` 的旧剧移到已忽略的 `archive/obsolete_ai_videos/` 本机保留，同时退出 Git，不续跑、不删除内容。
- 缓存、构建中间件、媒体/几何二进制、PID、临时文件及本机请求审计不入 Git；新增忽略规则时同时取消已跟踪文件的 Git 跟踪，默认保留本机文件。不得误删用户文档、源代码或稳定配置。
- 管理界面把固定路径的机器文件统一投影为「内部资料（无需阅读）」，不与用户文档混排；迁移文件时同步读写入口、测试和指纹引用。

## 外部服务请求审计（全局必经）

所有剧、季、集、共享资产及独立任务，Kimi / Codex 主代理与子任务调用 Dreamina、ElevenLabs、Hyper3D 或后续接入的收费服务时，必须遵守 `CONVENTIONS.md` 同名章节，先读 `.agents/references/project/paid_services.md`，确定归属，先写 `request_log.md` 再调用。查询、下载、失败与重试也留痕；无归属、日志不可写或入口未接入就停止，不能通过直连 CLI / API / MCP / 插件绕过。

本条适用于今后的每次调用，包括续跑、补资产、局部修复、独立 skill、手工命令与子任务；不补造历史请求。所有新视频生成（含试拍、草稿、正式条、补拍、重试和免费生成）须先展示本批清单，再由用户在当前对话明确下令「出片」或本人点击清单确认。代理仅可按核验后的本批指令提交一次，禁止代点、凭笼统同意或沿用旧授权。图片与声音仍自动处理。其余制作按 follow-up 393 执行。Kimi 与 Codex 均可作为主代理运行同一流程；Codex 出图仍经 `tools/codex_image.py` 记录请求后调用。Claude 已停用，不恢复其入口、配置或新任务执行器；历史产物与审计保留原始来源。

## 一份规则，一个入口

全局工作流、资产登记与导航以当前共用源和强 schema 为准。所有短剧统一读取[剧级登记](tools/schemas/drama-assets.schema.json)、[环境空间](tools/schemas/environment-spaces.schema.json)和[逐镜选包](tools/schemas/scene-assets.schema.json)。缺项在对应层报告，不从文件夹或连续性批注生成另一套库，不能降低出片标准。历史规格、旧剧实例、会话记录、提案、审计与测试样本只供查证，不能恢复为执行指令。升级时同步清掉相冲突的共用说明、模板和可执行分支，保留原件、用户决策和历史来源。

| 内容 | 唯一维护位置 |
|---|---|
| 共用入口 / 详细约定 | `AGENTS.md` / `CONVENTIONS.md` |
| skills 与同目录 playbooks 正文 | `.agents/skills/<共用名称>/`，Kimi / Codex 直接发现 |
| 自定义 agent | `.agents/agents/*.md`，Kimi 直接发现 |
| 共用参考规则 | `.agents/references/` |
| 项目 MCP 唯一源 | `.agents/mcp.json`；`tools/sync_agent_config.py --fix` 生成 `.kimi-code/mcp.json` 与 `.codex/config.toml` |

`.agents/` 是 skills、agents、refs 的 source of truth，不生成第二份入口或复制正文。修改流程只改源文件；新增或修改 skill 的 name、description、type 后运行 `python tools/check_agent_skills.py`。Kimi 用 `/skill:<name>`，未被系统命令占用时也可用 `/<name>`；Codex 用 `$<name>`；两边都可自然语言指定同一 skill。若入口尚未被当前会话发现，直接按路径读正文。

Codex 直接使用共用入口与 skills；权限、模型和用户配置由本机运行时管理，不复制 Kimi 专用 agent 定义为 Codex 配置。两边收尾都显式运行 `python tools/sync_agent_config.py --check`、`python tools/check_agent_skills.py`、`python tools/workflow_catalog.py --check` 与 `python tools/followup.py check --all`。


## 页面交付（全仓库强制）

用户会定期清空 `_transient`，这里只能登记可随时丢弃的临时文件和一次性展示。**需留存或尚不确定的页面、资产、预览、对照和历史版本必须保存在实际归属处，逐项建立正式左栏入口，禁止挂入临时区。** 人物资料归所属人物，环境资料归对应地点，共用资料引用原入口。缺入口先补建。交付前按[页面交付与左侧导航](CONVENTIONS.md#页面交付与左侧导航)从新浏览器逐项点击、刷新并核对归属，附左栏路径。全站只用管理应用唯一左栏。

## 工具与收尾

- **Preview**：用户说 preview、预览或要预览链接时，先读并执行[共用 Preview 交付标准](.agents/references/project/preview_standard.md)，包括 AI Video 的双模式与交付前验证。

- skills 中工具按**能力**解释，实际映射见 `CONVENTIONS.md` 的 Tool scoping and team coordination。工具名、参数、父子权限 以当前 Kimi / Codex 会话为准。
- interactive 用本环境可用的提问工具；工具缺失时在对话提问。AUTONOMOUS 不提问，记录判断依据；已有答案或授权继续有效。默认选项、等待超时都不代表用户同意。
- 普通任务可由主代理完成。playbook 要求的可并行工作在工具可用且当前环境允许时委派；限额不足时分批。要求 fresh context 的观众 / 审稿 QC 必须用独立上下文，缺少该能力就记录未审，不由作者自审冒充通过。
- follow-up 与 changelog 只经 `python tools/followup.py new / done` 写入，不手改月度文件与 changelog；收尾运行 `python tools/followup.py check --all`，漏记、撞号、格式不对或「待补」超过 6 小时都必须当场补齐。
- 流程与规则分仓库级、剧级两层，拿不准一律先放剧级，升仓库级须用户明确同意（CONVENTIONS「用户报问题」节）。剧目录有 `qc_checks.toml` 的剧按 skill `ai-videos-self-check` 自检：出片后机检并 `python tools/qc.py record`，审稿类检查经 `python tools/qc_review.py`；所有审查（含审查单、教学视频台词审与专家审）每项只用一位独立审稿人，随当前主会话选择：Kimi 会话用 Kimi，Codex 会话用 Codex，不同时双审、不因失败自动换家。独立上下文、审计与本人打勾要求不变，历史结果保留实际来源（用户 2026-11-15，ai_video_management follow-up 369）。交付或进成片前 `python tools/qc.py gate`；用户抓到问题 `python tools/qc.py defect`，用户放行闸门结论 `python tools/qc.py override`。
- 改分镜、overhead 或参考资产后，对本次范围运行 `python tools/shot_pack.py sync <集目录> [productionKey]` 写入整集输入核验报告（只读用 `check`）；工作流目录或共用源增删迁移后运行 `python tools/workflow_catalog.py --fix` 再 `--check`；改 skill 元数据后运行 `python tools/check_agent_skills.py`。核对 sync / check 的输出，报告失败、未检查范围和未对齐或已失效的引用，不能只凭退出码宣称全部一致。
- 软件改动执行项目规定且与改动相关的检查；规范改动执行入口、引用、frontmatter 检查。无法执行的验证明确报告。
- 保留[视频清单与逐批出片授权](.agents/references/project/media_generation_service.md#视频生成清单)、出视频前用户先审整集音频预览（`tools/audio_preview.py`，详见 CONVENTIONS 出图与出片的授权）、锁片前质检与独立审稿、人工剪辑批准。实际工具未连接时说明缺失能力并完成其余可做部分。
- 不把本项目知识写进代理私有 memory。项目意图落 `specs/`，通用规则落上述共用文件，运行审计落 `.audit/`。
