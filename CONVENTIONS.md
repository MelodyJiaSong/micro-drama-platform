# CONVENTIONS.md — Kimi / Codex 共用工作约定

Hosts a **spec-driven workflow** and the platform that drives it. Development methods are selected for the goal and current model capability; AI dramas use their dedicated pipeline. Existing-project fixes and convention maintenance stay scoped to the requested change. Artifacts are plain files so Kimi can inspect and resume them.

## State surfaces (explicit determinism)

All task state lives in one of these surfaces. No hidden caches, no other locations:

1. **`AGENTS.md` + `CONVENTIONS.md`** — shared entry and rules, loaded directly by Kimi and Codex.
2. **Runtime configuration** — `.agents/mcp.json` owns project MCP definitions; `tools/sync_agent_config.py --fix` generates `.kimi-code/mcp.json` and `.codex/config.toml`. Keep these generated files limited to MCP; personal model, permission and authentication settings stay in user configuration. `.kimi-code/plugin/` owns the installable Kimi hooks plugin. `.agents/skills/<name>/` owns each skill body and `.agents/agents/` owns custom agents; Both runtimes discover the shared skills directly; `.agents/agents/` contains Kimi-specific agents used by the independent review tools. `tools/check_agent_skills.py` validates skill metadata without generating adapters. Runtime permissions and connected tools come from the active Kimi or Codex session.
3. **`specs/{task_type}/{task_name}/`** — per-task pipeline artifacts.
4. **`.audit/adhoc_agents/{YYYY-MM-DD}/{task_id}/`** — runtime spawn logs (`spawns/{worker_id}/{prompt.md, output.md}`), `events.jsonl`, per-round answer JSONs.
5. **Shared skills + playbooks + refs** under `.agents/skills/` and `.agents/references/` — the only maintained workflow sources; see § Stage playbooks and reference docs.

**全局制作入口（follow-up194/198）**：管理 UI 的工作流统一导航跨剧创作规则、代理配置声明、服务默认值与制作参考，目录源为 `.agents/references/project/workflow_catalog.json`，登记路径、分类、连续引用编号及自动发现范围，正文仍在上述唯一维护位置。分为 `1_AI Video`（创作知识与制作规范；最上面 `1.0_总览` 为工作流全景与术语表）与 `2_系统与代码`（代码、工具脚本、软件运行与代理设置，follow-up 216）；AI Video 下六个模块依次是 `1.1_故事创作`、`1.2_影视改编`、`1.3_Prompt编译与出片`、`1.4_剪辑`、`1.5_声音与音乐`、`1.6_成片交付`（follow-up 218）。具体源用三级编号：组号在类别内连续，源号在组内从 1 连续，界面按编号排序；源身份是 `scope:path`，改标题不改号；增删或迁移源后运行 `python tools/workflow_catalog.py --fix`，`--check`（Kimi Stop hook）与 `test_global_workflow.py` 拦截缺号、乱序和待编号（follow-up 203）。新增跨剧源须进入目录或已登记发现范围，不补造历史编号或代理设置；用户配置只读脱敏，不读取 memory、凭据文件或执行配置代码。集中展示不改变模块适用范围、授权及收费请求审计。

Rules:

- **工作流覆盖与跨会话维护（follow-up199）**：Kimi / Codex 按 [.agents/references/project/ai_video_workflow.md](.agents/references/project/ai_video_workflow.md) 维护同一目录与源。新增影响制作的共用指南、模板、静态默认值、环境覆盖入口或编译实现时登记稳定编号并检查「工作流覆盖核对」；此页核对可读取源、编号与文档引用，不证明所有源实际加载。局部剧/季/集输入继续在剧导航中；隐藏系统上下文、外部插件内部状态及秘密环境值不宣称穷举覆盖。已结束会话的变更从共用文件、项目规格与审计接续，不写私有 memory。

- **Pipeline status is derived from persisted artifacts and checks, not from memory.** Existing expected files are candidates for completion: read them, verify required sections and QC, and ensure review fingerprints match current inputs. Missing, stale, partial or blocked artifacts mean the stage is not done. Resume logic reads the tree and applicable checks.
- **New mechanisms must land in one of the surfaces above.** No sidecars, session-scoped stores, or side-channel caches.
- **Round-trip artifacts** between parent ↔ workers / user (e.g., `round1_answers.json`, aggregated worker outputs) live under `.audit/`, NOT in `specs/` (which is reserved for canonical user-facing output).
- **Code-navigation indexes are derived caches, not state surfaces.** The optional CodeGraph index at `projects/{name}/.codegraph/` (a symbol/call graph over that project's code, exposed to agents via the `codegraph` MCP server declared in `.agents/mcp.json`, scoped to `projects/ai_video_management` for the current trial) is a **per-machine, gitignored, rebuildable cache** — a faster substitute for grep/glob fan-out, nothing more. It MUST NOT be treated as authoritative: pipeline status is still re-derived from the filesystem (rule 1 above), and it never indexes the markdown surfaces (`specs/`, `ai_videos/`). Delete `.codegraph/` and re-run `codegraph index <project>` anytime; never read stale graph data as ground truth.

## 外部服务请求审计（全局必经）

适用于本仓库全部剧/季/集、系列与公共资产、软件任务及独立调用；Kimi / Codex 主代理与子任务使用同一契约。全流程、阶段续跑、补资产、局部修复、独立 skill 或手工命令均不能跳过。本条生效后的每次调用都执行，不补造历史日志。

每次调用 Dreamina CLI、ElevenLabs、Hyper3D，以及后续接入的收费服务前：

1. 先读 `.agents/references/project/paid_services.md`，核对实际接口、授权、完整请求与剧/集/资产归属；并核对「商业用途」表：影片为商业发行，条款不允许或不明确的工具、功能与套餐档不用（不明确的由用户决定）。
2. 经 `tools/service_request.py` 的 `RequestLog` 先追加 request 事件并落盘，再调用；无归属或日志写入失败时停止。生成提交、查询、下载、每次重试及失败都记录；结果/错误用同一 request_id 关联。
3. 保留完整文本参数与参考文件元信息，凭据脱敏；日志按每集及人物/场景/道具/装备等资产集合归档，UI「请求日志」审查。详细字段和分组只在 `paid_services.md` 维护。
   能力限制按 `paid_services.md` 的目标model_version及共用模型表核对，区分官方规格与实际调用证据；不把旧CLI帮助统一套给新模型（2026-10-03 Seedance2.5实测修正）。
4. CLI / API / MCP / 插件及新增脚本入口都须先接入相同记录机制；入口未接入就停止，不能直连后补记。工具可用、AUTONOMOUS、旧剧或批量任务均不构成豁免；原有生成与人工剪辑授权继续执行。

委派涉及外部服务调用时，主代理须在任务说明中传递本契约、目标归属及共用文档路径；执行者自行完成调用前记录，不能由主代理事后补造。运行时无法观察 CLI 内部 HTTP 或无法拦截外部已安装工具的边界，按服务文档明确报告。

## 图片的生成服务

**2026-11-08 用户定：以后出图全部用 Codex（`tools/codex_image.py` / 各出图器 `--engine auto` 现在只用 Codex）；没有用户明确允许不用 ElevenLabs，ElevenLabs 失败也不再是自动回退的一环。** 下面关于 ElevenLabs 的说明只在用户允许时适用。

Kimi / Codex 主代理与子任务为所有剧生成或重生成**任何图片**（人物与换装、怪物、道具与物件、装备、scene/bg 的世界锚点、场景锚点、各方向 plate、时间/天气变体、shot 专用背景与镜头图）时，**一律用 Codex 内置出图（`tools/codex_image.py`；出图器 `--engine auto` 即只用 Codex）**。**ElevenLabs 出图须用户明确允许**，允许后才可点名 `--engine elevenlabs`，ElevenLabs 的 credit 留给配音（2026-11-08 用户定，ai_video_management follow-up 341；取代 follow-up 275 的 ElevenLabs 优先与 dota_yingxiong follow-up 066 的失败换家）；**禁止 Dreamina/Seedream 出图，包括 auto 模式失败后的回退**。**Dreamina 只用于视频（Seedance）**。2026-10-17 用户定（ai_video_management follow-up 270，取代 238 的「即梦作图片最低选项」；scene/bg 自 2026-10-03 起已如此）。新剧全程执行，旧剧今后的调用同样执行；旧即梦图是否重出逐剧决定。

指定“GPT 最新模型”时，调用前核对官方文档及实际入口支持的型号，记录实际 model_id；型号不公开的内置工具不能声称已验证最新具体型号。模型不可用时报告，不能静默降级或改用 Dreamina。服务与型号、完整 prompt、参考文件哈希、生成 ID、费用/未知费用继续按上节先记请求；出图后逐张看图并绑定新 SHA 审图，替换资产后同步、检查受影响资料包。执行入口：`tools/gen_bg_images.py` / `tools/image_engine.py`；详见 `.agents/references/project/paid_services.md`。

## Auto-memory is disabled

Do not use agent-private auto-memory for this repository. Repository facts and lessons belong to the shared state surfaces. Higher-priority runtime instructions still apply.

If you'd save a memory entry, persist to a state surface instead:
- Cross-conversation rules → `CONVENTIONS.md`.
- Per-project intent → `specs/{type}/{name}/`.
- Per-run audit → `.audit/adhoc_agents/{date}/{task_id}/`.
- Harness config → the active Kimi / Codex configuration (see § Tool scoping and team coordination).

The urge to save memory is a signal that one of the surfaces is missing the information. Put it there instead.

## Repo layout

```
micro-drama-platform/
├── AGENTS.md                             # Kimi entry
├── CONVENTIONS.md                        # this detailed contract
├── .agents/                              # shared source of truth
│   ├── agents/<name>.md                  # custom Kimi agents
│   ├── skills/<name>/SKILL.md            # canonical skills; Kimi reads directly
│   │   └── playbooks/                    # supporting runbooks, where needed
│   └── references/{interview,research,validation,project}/
├── .kimi-code/
│   ├── mcp.json                          # project MCP configuration
│   └── plugin/                           # installable Kimi hooks plugin
├── pyproject.toml                        # canonical Python deps; `uv sync` reads this
├── requirements.txt                      # mirror for pip fallback
├── README.md
├── specs/
│   └── {task_type}/{task_name}/
│       ├── user_input/{raw_prompt.md, revised_prompt.md, follow_ups/{YYYYMM}.md}
│       ├── interview/{qa.md, promoted.md}
│       ├── findings/{angle-*.md, dossier.md, promoted.md}
│       ├── final_specs/{spec.md, promoted.md}
│       ├── validation/{strategy.md, acceptance_criteria.md, ..., promoted.md}
│       └── changelog.md                   # append-only follow-up log
├── projects/{name}/                       # task_type=development outputs
├── ai_videos/{name}/                      # task_type=ai_video outputs
├── edu_videos/{series}/tNN_{slug}/        # task_type=edu_video outputs（约定见 edu_videos/README.md）
└── .audit/adhoc_agents/{YYYY-MM-DD}/{task_id}/   # gitignored; events.jsonl + spawns/
```

### 读者优先与 Git 卫生

- **先按读者分类。** 用户阅读层只保留 README、精华故事/讲稿、决策与正式交付；代理规则在 `.agents/`，运行审计在 `.audit/`。每部剧、知识点或资产组内的状态、JSON/JSONL、完整审稿、请求日志、研究证据、快照和中间件放最近的 `_internal/`。根 `AGENTS.md` / `CONVENTIONS.md`、包管理器配置及运行框架强制路径是发现/运行入口，不为分类另建副本。
- **活跃输入不破坏寻址。** `workflow.json`、`story.json`、`filming.json`、`prompts.json`、资产 `item.toml` 等现有工具契约可暂留固定路径；管理树必须把它们投影到「内部资料（无需阅读）」，真实 `_internal/` 不在普通内容树展开。今后新设计的机器文件直接进 `_internal/`；迁移旧输入须同时改读写方、测试与指纹，不靠复制第二份维持兼容。
- **历史小文件合并。** 已关闭的审稿等内部文件，用 `tools/internal_archive.py pack <目录> <归档.jsonl>` 合并；归档逐文件记录相对路径、字节 SHA 与内容，`check` 验证后才删原件，`extract` 可完整恢复，`list` 与 `read` 按原逻辑路径查看。进行中及已完成未收轮的审查不动；关闭轮次保留可写的 `checklist.json`（教学审稿另有 `roster.json`），其余报告、快照与修正记录可归档，QC/UI 必须能从归档读取或原位更新。当前续跑输入不打包。提交用 `archive.jsonl` 只收 Git 跟踪文本；未跟踪内容留在已忽略的 `archive.local.jsonl`，不把媒体 Base64 或本机审计带进 commit。逐句配音记录统一为相应 `lines/_internal/records.json`，由 `tools/media_audio.py` 的 `LineRecords` 读写。
- **链接与退役内容集中。** 资产复用记录按剧集中到 `_internal/asset_links.json`，键沿用原 `*.link.json` 逻辑路径，UI 继续投影目标资产；不再新增每链接一个 sidecar。根目录有 `OBSOLETE.md` 的旧剧完整移到已忽略的 `archive/obsolete_ai_videos/<剧>/`，原路径退出 Git，本机内容保留且不续跑。
- **本地运行产物不上传。** 请求审计写归属目录的 `_internal/request_log.md`，本机保留、UI 可查、Git 忽略；缓存、`_build/`、媒体与几何二进制、错误日志、PID、`temp/` 同样处理。新增 ignore 后检查 `git ls-files -ci --exclude-standard`，已跟踪项须取消跟踪，默认不删除本机原件；明确的临时垃圾才删除。
- **交付前核对。** 普通内容页不得平铺 JSON/日志；内部归档须可校验，续跑工具和审查闸门须读到新路径。不得为减少文件数丢失审查证据、请求审计或未提交修改。

## task_type enum

Required when starting a production / development pipeline. Choose from the known target; ask if unclear. Common convention maintenance is not a new production task and needs no fabricated task_type / project.

- `development` — software outputs land in `projects/{name}/`. Uses the adaptive execution principle below; no fixed stages are required.
- `ai_video` — AI 短剧产物落在 `ai_videos/{name}/`。新流程用 `ai-videos-pipeline` 的六模块（故事创作 → 影视改编 → Prompt 编译与出片 → 剪辑 → 声音与音乐 → 成片交付，后期完整流程逐步设计/试行），Research与资产独立支持；媒体制作按需执行原有人工关卡。见下文「AI 短剧创作」。

- `edu_video` — 代码渲染的教学视频，产物落在 `edu_videos/{系列}/tNN_{知识点}/`；不走短剧六模块。流程与工具在 `edu_videos/README.md`（试行，试点跑通后再升为共用 skill）；意图与 follow-up 记在 `specs/edu_video/edu_videos/`。外部服务审计、商用条款与媒体不进 git 同 ai_video。

**多角色对白跨路由必查**（edu_videos follow-up 066，用户要求 Codex / Kimi 共用）：短剧与教学探索片均执行 `.agents/skills/ai-videos-character-sim/SKILL.md`「逐角色说出口审查」，一位代理只代入一个人物贯穿全片；先根据当下已知、所见所闻与意图开口，再逐句对照。教学路由、一般母语听感审查、旧版通过记录均不豁免；具体方法只维护在该技能，主代理按实际执行证据汇报。

## Goal-driven execution

**方法选择原则（用户 2026-12-03，follow-up 438）**：以用户目标、可验证证据和当前模型能力选择方法；预定义流程与技能是可替换的工具，不得因历史流程限制模型的判断与执行能力。不默认要求固定阶段、固定角色或固定代理团队；按任务需要研究、实现和验证。`agent-team` 已删除，不再调用或恢复。用户明确的授权边界、数据保护、外部请求审计和交付验收仍须遵守。

任务意图与关键决策落在 `specs/`，代码落在 `projects/`，运行证据落在 `.audit/`。保留可追溯的输入、变更与验证结果；不为填满固定阶段而制造文件。旧 spec_driven 界面的分阶段重建仅在用户显式选择时适用，不是新任务入口。

## AI 短剧创作

three-module-v1的影视改编按episode→scene→shot组织。scene表示剧情场次，环境资产称background（《魔兽世界》资产目录已迁为background）。分镜及prompt契约唯一正文在共用pipeline modules/filming.md与prompts.md；稳定key采用ep1_s1_st1，编号不随重排改变。历史日志不回写，媒体迁移保持字节及bg编号并同步实际路径引用。

新流程为六个模块：故事创作 → 影视改编 → Prompt 编译与出片 → 剪辑 → 声音与音乐 → 成片交付（后期完整流程逐步设计/试行）；Research 与资产独立支持。`workflow.json` 声明 `three-module-v1`，本剧输入输出在 `episodes/epNN/{story,filming,prompts}.json`。
唯一编排源是 `.agents/skills/ai-videos-pipeline/SKILL.md` 及其 `modules/`、`resources/`。
一次只改一个模块；下游提出上游修改请求，不擅自重写。上游确定版本后交接，上游改变则下游保留并标记待更新。创作结果绑定输入版本；prompt编译是固定转换。
旧流程（0–7 阶段、规则库、审查 skills 与工具、评测系统）已于 2026-10-11 删除（ai_video_management follow-up 233）；旧剧目录只作数据保留并在根目录放 `OBSOLETE.md`，不再续跑旧流程。新结构先在魔兽世界落地。服务审计、人工生成/剪辑继续有效。

## Skill + playbook naming

- Canonical skills live in `.agents/skills/<name>/SKILL.md`, with matching lowercase ASCII hyphenated names (`ai-videos-*`, `hotspot-tracking`). `.agents/references/` holds shared references and `.agents/agents/` holds custom Kimi agents. Kimi discovers all three directly; no generated adapters or alias map.
- Kimi 用 `/skill:<name>` 或未冲突的 `/<name>`，也可用自然语言。参数放在命令后；未写占位符时 Kimi 自动附加原始参数。源文件内的相对路径以源目录为准。
- Workers, when available and permitted, are general-purpose Kimi subagents driven by playbook prompts, captured under `.audit/adhoc_agents/{date}/{task_id}/spawns/`.
- YAML frontmatter `description` field has a hard ceiling of **500 characters**; `tools/check_agent_skills.py` validates it.

## Stage playbooks and reference docs

`.agents/skills/` 保存按需使用的工具知识，`.agents/references/` 保存有来源的共用经验。按当前任务读取相关资料，不强制逐阶段预读、固定团队或阶段事件。项目意图与例外留在 `specs/{type}/{name}/`；不把项目知识写入代理私有 memory。

优先级：用户当前指令 > 项目专属约定 > 项目类型参考 > 通用参考。更新共用规则须有来源并保持局部修改；不自动把模型反思升级为仓库规范。

## Project rules (under `projects/`)

- One folder per project; no cross-project imports.
- **Solution layout is mandatory** — `apps/{api,ui,…}/` for executables, `libs/{infrastructure,domain,application,common}/` for shared code, each layer sub-bucketed by role (`application/{queries,commands,dtos,mappers}`, `domain/{entities,value_objects,errors,repositories}`, `infrastructure/{readers,writers,clients,daos,middleware}`; `common/` stays flat). Within each role sub-folder, one file per aggregate: `{aggregate}__{role}.py`. For `commands/` + `queries/` the file holds EXACTLY ONE class (`{Aggregate}Command` / `{Aggregate}Query`) with one method per operation — e.g., `ActorCommand.generate(...)`, `.generate_diverse(...)`, `.delete(...)`. For `dtos/` the file holds both Qdtos and Cdtos for that aggregate (the suffix on the class name disambiguates). Routes follow the same pattern: `apps/api/routes/{aggregate}__route.py`, each with its own `APIRouter()`; `routes/__init__.py` combines them into a single `router` that `app_factory.py` mounts. Authoritative spec: `.agents/references/project/development.md` §1. The old `backend/` + `frontend/` shape is retired.
- **Routes / job entries / CLIs do NOT import infrastructure directly.** Every endpoint maps to exactly one application-layer Query or Command method. Empty `libs/application/` while `apps/*` has executables is a stage-5 `blocker` — see `.agents/references/project/development.md` §6b and `.agents/references/validation/development.md` §11b.
- **Commands go through `libs/domain/`** (entities + value objects + repository protocols). Read-side queries may skip the domain layer per development.md §3 carve-out; state changes may not.
- **Single Responsibility Principle** — one concern per file. Exception classes don't live in writer/reader files (extract to `libs/infrastructure/errors/{aggregate}__error.py`); DAO dataclasses go in `libs/infrastructure/daos/{aggregate}__dao.py`; DTOs go in `libs/application/dtos/{aggregate}__dto.py`; Pydantic request bodies stay with the route handler. See `.agents/references/project/development.md` §1.
- **File size guideline** — prefer `< 100 lines`, split by sub-concern (mirroring the layer's role taxonomy) when bigger. Hard cap is around `~1000` lines with no clear sub-concern boundary (stage-5 `warning`). See `.agents/references/project/development.md` §1.
- Python: own `requirements.txt` (direct deps only); mirrored into root `pyproject.toml`; root `requirements.txt` is the pip fallback. `apps/*` Python uses `dependency_injector` per development.md §5.
- Strong typing on every parameter, return, and attribute. Use `str | None`, not `Optional[str]`. `@dataclass(frozen=True)` for value objects and DTOs; mutable `@dataclass` only for entities with invariant-guarded mutation methods.
- Frontend (`apps/ui/`): standard React; `node_modules/` in `.gitignore`. DDD layering does NOT apply to UI code.
- README required and updated alongside any feature change.
- **Cross-cutting project-output rules** (themes, visual defaults, structural conventions, DDD+CQRS layering details) live in `.agents/references/project/` per § Stage playbooks and reference docs — NOT in this section.

## AI video rules (under `ai_videos/`)

- **外部服务调用必留痕**：遵本文件 § 外部服务请求审计（全局必经）及 `.agents/references/project/paid_services.md`；所有剧与独立调用均适用。
- **出图与出片的授权（2026-10-10 用户定，follow-up 229；2026-11-21 follow-up 393 扩大默认授权）**：**图片**（场景 / 背景变体、人物、物件）成本低，代理在修一致性问题时（例如背景图的时辰、光线与场次不符）可以直接重出或新出，不用先问；照常先写请求日志，引擎按 `tools/image_engine.py`（2026-11-08 起只用 Codex 内置出图，图片不用即梦，即梦只用于视频，follow-up 270）。**Seedance 视频生成须用户明确授权，授权后代理可经 Dreamina 提交，不要求网页人点；其他制作生成、查询、下载、恢复与重试默认授权代理执行，不再逐项询问。** 外部服务审计、商业条款、质量验收和发布规则不因此省略；本地 Blender、网页场景、Manim 等不扣积分的视频仍可直接出。
- **核实无产物后的恢复（ai_video_management follow-up 393）**：请求处于 `unknown` 时先保存原 ID，核对任务状态、服务端审计、产物与回执，确认原请求不在运行且没有完整产物或有效回执后，允许用新请求 ID 重试，无需再次询问；原新 ID、检查证据与结果都留痕。已有完整产物时优先恢复原产物，不重新生成；未核清前不得换 ID 绕过。`audio_preview` 重试时在逐句 `gen.json` 记录 `retry_of`、`retry_reason`、`retry_lines`，重建清单必须保留受影响句的这些字段，不能悄悄回到旧 ID。
- **出视频前先审整集音频预览（2026-11-14 用户定，ai_video_management follow-up 360）**：每集（教学视频每个知识点）在提交扣积分的视频之前，先用 `python tools/audio_preview.py build <清单>`（短剧 `from-filming <集目录>`）经 `media_generation_service` 的非本地声音后端把整集对白按人物声样合成、按镜头排成一条音轨，交用户在 `/episode-preview?path=<集或知识点>&audio=1` 听：播放器上方是当前镜头的故事板或首帧、叠当前台词，下方是场 / 镜进度条。每镜时长 = 起势 + 台词 + 句间停顿 + 收尾（取整秒，不少于 4 秒；超过当前作品模型上限要拆镜），写在 `audio/preview/timeline.json`，就是之后出视频的目标时长与台词起点；代理出片前也用它自检时长与节奏。改台词、分镜或时长后重跑。用户听过、同意之后才提交扣积分的视频；不扣积分的本地视频不用等。音频只是听感预览，不进成片。
- **完整验证默认一次，修订后由用户选范围（ai_video_management follow-up 402）**：同一制作轮次后续修订不自动重跑完整 validation；主代理说明影响范围，询问用户选择「局部验证后直接 ready」或「重新完整验证」，未选择不放行。局部验证与既有授权边界见 [AI Video 全局工作流](.agents/references/project/ai_video_workflow.md#完整验证次数与修订选择follow-up-402)。
- **镜头时长（2026-10-10 用户定，follow-up 229）**：overhead、静帧或子代理发现镜头时长不够（走不完、景别到不了、动作塞不下），代理直接改分镜时长并同步分拍、overhead，写进场级决策记录；不用先问。
- **所有声音生成统一走媒体服务（2026-11-22 用户定）**：所有剧、季、集、共享资产及独立任务的配音、声样、声音克隆、环境音、音效、背景音乐、主题曲、歌曲与音频预览，都必须经 `C:/workspace/media_generation_service` 生成。制作仓库只保留 `tools/media_audio.py`、`tools/audio_preview.py` 等统一编排与 HTTP 客户端，不维护替代引擎、后端参数或失败回退；声音生成、转写、回听和质检均不使用本地 GPU 或本地模型；没有远程 ASR 时明确记为未做，不以本地结果冒充通过。配音和音乐默认使用即梦；只有本条被审查打回时才用 ElevenLabs，技术失败、超时或 unknown 不算打回。混音、剪辑、格式转换与响度处理不是生成，仍可用本机后期工具。
- **声音**：Seedance prompt明确保留本镜指定对白、自然环境声和动作声，禁止背景音乐/配乐，无对白镜明确没有人说话，出片后试听核对；由Prompt编译固定写入（见 `.agents/skills/ai-videos-pipeline/modules/prompts-rules.md`），配乐在后期独立设计。**正片声音参考只取主角自己建立视频或其提取声轨；preview 配音音色只用于听稿，不得作为正片 reference（follow-up 399）。**
- **媒体不进 git**：`ai_videos/` 下的图片、视频、音频由 `.gitignore` 排除，只存本机；不再同步到 R2（2026-10-16 起，ai_video_management follow-up 264）。
- 单剧偏离写 `specs/ai_video/{name}/` 的 divergence。

## Event stream

`.audit/adhoc_agents/{date}/{task_id}/events.jsonl` is append-only JSONL. Lines parse independently; atomic line-sized appends are safe. Event types:

`exec.unit.started`, `exec.unit.completed`, `validation.started`, `validation.issue.raised`, `validation.pass`, `validation.requires_manual_walkthrough`, `exec.revision.applied`, `pipeline.halted`, `regen.delete.planned`, `regen.delete.completed`, `regen.write.completed`.

The parent writes during stage 6 runtime validation and at the start of each coordinated stage to record `pre_reading_consulted`.

### Event schema

Every event MUST have the common envelope: `ts` (ISO 8601 UTC string), `type` (one of the event types above), `task_id` (`{task_name}-{YYYYMMDD-HHmmss}`).

Per-type required fields, in addition to the envelope:

- `exec.unit.started` / `exec.unit.completed` / `exec.revision.applied`: `work_unit_id`, `work_unit_kind`.
- `validation.started`: `work_unit_id`, `levels: string[]`, `pre_reading_consulted: {path, sha256}[]`.
- `validation.issue.raised`: `work_unit_id`, `issue_id`, `level`, `severity`, `description`.
- `validation.pass` / `validation.requires_manual_walkthrough`: `work_unit_id`.
- `pipeline.halted`: `reason`, optional `work_unit_id`.
- `regen.delete.planned` / `regen.delete.completed`: `path`, optional `count`.
- `regen.write.completed`: `path`, `size_bytes`.
- Stage-entry events (the synthetic event that opens each coordinated stage): `stage` (int 1–6), `pre_reading_consulted: {path, sha256}[]`.

Unknown fields are allowed (forward-compatible). Missing required fields are a critical failure — the event is treated as if it didn't run, and the stage halts on synthesis.

### Date-level task index

`.audit/adhoc_agents/{date}/index.jsonl` is append-only and gives a one-line summary per task started that day. At task start, append `{ts, task_id, task_type, task_name, status: "started", run_dir}`. At terminal status (clean exit or `pipeline.halted`), append `{ts, task_id, status: "completed" | "halted", terminal_reason?}`. Readers derive current status from the **last** entry per `task_id` — never edit prior lines. The index is the cheap "what ran today / which task halted" lookup; the per-task `events.jsonl` is the full detail.

## Prompt triage gate (every prompt)

**跨剧字幕字号（用户2026-12-06，edu_videos follow-up279/280）**：后期对白字幕默认读取[共用字号配置](.agents/references/project/subtitle_style.json)，以短边1080为基准中文96、英文88，底部锚点距边260像素，其他分辨率同比缩放；这是279版再缩小20%、整体上移120像素后的最新值，后续各剧及教学视频自动沿用，不再逐剧要求用户提醒。超宽时重分短句／换行并调整来源标注，保持安全区，不静默缩字；实际原生渲染检查边界与遮挡。用户本次明确指定可覆盖，不自动重渲历史作品。

视频制作统一前置条件：每部剧、教学每期的 `production_checklist.json` 九项必须有当前版本证据并标记 complete，才可提交／渲染新视频；缺项、过期或暂停时不生成。唯一模板与操作规则见 [.agents/references/project/ai_video_workflow.md](.agents/references/project/ai_video_workflow.md)。此为用户2026-11-21明确要求的全仓规则（follow-up 390），不得通过直连外部服务绕过；静帧／对白音频预览及已有视频查询下载仍可进行。

Before doing any work, triage how the current prompt relates to the spec-driven ecosystem. This runs on **every** prompt — including casual ones — and produces exactly one of three outcomes:

1. **Common-level rule** — the prompt establishes a rule, convention, or contract that affects all spec-driven projects, the workflow itself, or the harness. Extract the abstracted rule (NOT the prompt's wording or its non-spec-driven framing) and update the right common surface:
   - Workflow contracts, state surfaces, cross-cutting conventions → `CONVENTIONS.md`.
   - 方法选择或执行约束 → 本文件；具体工具能力知识 → 对应仍有效的 skill。
   - Accumulated institutional memory (stage-scoped or output-scoped) → `.agents/references/{interview,research,validation,project}/{general.md,<task_type>.md}` per § Stage playbooks and reference docs.
   - AI 短剧跨剧流程规则 → `.agents/skills/ai-videos-pipeline/`（`SKILL.md`、`modules/`、`resources/`），并登记 `workflow_catalog.json`；不再写 `.agents/references/project/ai_video.md` 或 stage refs 下的 `ai_video.md`。
   - Harness config → `.agents/mcp.json`（生成两端 MCP 配置）、`.kimi-code/plugin/`；用户级权限与模型设置留在当前电脑的 Kimi / Codex 配置，不写入仓库。Claude 不再作为活跃运行时；历史审计与产物不改写来源。
2. **Project-scoped instruction** — the prompt adds intent to one existing spec-driven project. Run § Follow-up prompt handling below.
3. **Neither** — casual chat, general question, or task with no spec-driven impact (e.g., "hello", a one-off shell question). No persistence. Answer normally.

Rules for outcome 1 (common-level updates):

- **Extract the rule, not the prompt.** Strip examples that don't generalize, personal framing, and any non-spec-driven preamble. The committed text should read as a project convention, not a quoted instruction.
- **Surgical edits only.** Add the smallest unit that captures the rule (one section / one bullet / one ref row). Don't restructure surrounding text.
- **If the prompt is ambiguous** between common-level and project-scoped, ASK the user — do not silently pick.
- **"Nothing to update" is a valid conclusion** — but only after the triage is actually run. Skipping the triage is the failure mode.

The triage is itself a state-surface discipline: every rule the user gives must land in one of the surfaces named in § State surfaces, or be deliberately classified as non-persistent.

## Follow-up prompt handling

Once a spec-driven project exists, follow-up chat may contain additional intent for it. Triage every new prompt before doing anything else.

1. **Triage.** Casual chat / general question with no spec-driven impact → answer normally, no persistence. Real instruction → classify which project. **If ambiguous (project X, Y, or none), ASK the user** — do not silently pick.
2. **Persist with `python tools/followup.py new <项目> --slug … --instruction … --summary …`** — never hand-append (2026-10-26, dota_yingxiong 7-day review: hand-appending by concurrent sessions lost 25 changelog entries on the two busiest days, collided 7 numbers, and wrote execution results into other entries). The tool locks only to allocate the next number, writes the follow-up section AND the changelog skeleton in one step into the calling session's own entry file `user_input/follow_ups/_inbox/NNN-slug.md` (owner = `--owner`, else `FOLLOWUP_OWNER` / `KIMI_CODE_SESSION_ID` / `CODEX_THREAD_ID`), and regenerates `revised_prompt.md` including inbox entries (step 3). **No single point of blocking (2026-10-27, dota_yingxiong follow-up 280)**: sessions record separately and `python tools/followup.py merge` periodically aggregates finished entries, in number order, into the month file and `changelog.md` (`done` merges its own entry right away; the Stop hook merges on every stop). Never hand-edit `_inbox` files. **Allocate first, cite second**: run `new` before writing the number into any artifact, code comment or registry `sources` — concurrent sessions take numbers in between (2026-10-26: a pre-written 256 landed as 257, a pre-written 259 as 263). It produces the format below — the description stays as the contract the tool implements. The aggregated log is the month file at `specs/{type}/{name}/user_input/follow_ups/{YYYYMM}.md` (e.g. `202608.md`), which only `merge` appends to; per-follow-up files exist only transiently under `_inbox/` until merged, and a new month file is started ONLY when the month rolls over. Append a section headed `## NNN — {YYYY-MM-DD HH:mm:ss} — {slug}` (NNN zero-padded, sequential per project, continuing across months), preceded by a `---` rule. Contents: abstracted instruction (drop chitchat) + a one-line summary. Body headings start at `###` so they nest under the section. An OPTIONAL routing-hint block may follow the header as a blockquote — YAML frontmatter cannot repeat inside a combined file (all fields optional):
   ```
   > target_stage: 1 | 2 | 3 | 4 | 5 | 6        # which stage this instruction primarily affects
   > target_artifacts:                            # specific files the walk should examine first
   >   - validation/security.md
   >   - final_specs/spec.md
   > severity: low | medium | high                # how invasive the patch is allowed to be
   ```
   The routing-hint block is a hint, not a contract — the downstream walk still inspects every artifact. Omit the block entirely if no routing hint is needed.
3. **Regenerate `revised_prompt.md`** = `raw_prompt.md` + every `follow_ups/*.md` in filename (chronological) order, and within each monthly log every `## NNN` section in order. No confirmation needed.
4. **Walk downstream artifacts** in order: `interview/qa.md` → `findings/dossier.md` + per-angle → `final_specs/spec.md` → `validation/strategy.md` + per-level → generated outputs under `projects/` or `ai_videos/`.
5. **Auto-update affected sections in place.** Smallest change that resolves the conflict / fills the gap. Surgical only; no whole-file regen. Inline markers (`<!-- auto-updated by follow-up NNN -->`) are NOT added by default — ask the user if a particular update is invasive enough to warrant one.
6. **Finish the changelog entry with `python tools/followup.py done <项目> <NNN> --updated "<路径> — <改了什么>" … --verified "<怎么验的；未审写原因>" [--cost "<任务号 · 积分>"]`** — it writes into that number's own entry, not the file tail. Log enough to reconstruct the change without the chat: every touched path, version/sha of new media, render task id + cost, and the verification actually done (self-check / independent review / 未审 and why). An entry may carry `待补` while work is in progress; the Kimi Stop hook (`followup.py check --all --hook`) first merges finished entries, then blocks **only on the current session's own** entries — duplicate numbers, non-canonical headings, and `待补` older than 6 hours. Other sessions' entries, pre-2026-10-27 central entries and hand-edited central logs are reported as `·` warnings and never block anyone (follow-up 280: another session's stale 267 / 269 had blocked every session's Stop hook and `skill_pack submit`). 未安装仓库插件时也必须显式运行 `python tools/followup.py check --all --owner <会话>`。 Entry shape at `specs/{type}/{name}/changelog.md`:
   ```markdown
   ## Follow-up NNN — {YYYY-MM-DD HH:mm:ss}
   Source: user_input/follow_ups/{YYYYMM}.md - section NNN
   Summary: {one line}

   Auto-updated:
   - {path} — {one-line description}

   No conflicts found in: {list}
   ```
7. **Never auto-trigger a full stage regeneration.** Surgical patches only. Full regen is user-triggered (the `changelog.md` entries are the user's signal that downstream artifacts were touched).

## Regeneration prompts & autonomous mode

The `spec_driven` webapp emits **copy-paste regeneration prompts** the user pastes into Kimi or Codex to re-run one or more stages. Every such prompt opens with one of two execution-mode headers — The active agent MUST honor them at the top of a turn's input.

**Header contract:**

- **`# EXECUTION MODE: AUTONOMOUS`** —
  - Do NOT ask the user or call any user-input tool. Not for clarification, not for "A or B," not for confirmation. The user is not at the keyboard.
  - For ambiguity, use best judgment AND record it inline in the produced artifact (e.g., `*(judgment call — chose X because Y)*`) so the user has a self-explaining trail.
  - Produce every requested artifact in the same turn before stopping; do not pause for confirmation between stages. Iteration bounds (§ below) still apply — when a bound trips, halt cleanly with a `pipeline.halted` event + summary.
  - Every other rule still applies (state surfaces, agent-spawning contract, follow-up procedure for new instructions arriving mid-run). Autonomous removes intermediate questioning; it does not supply approvals required for generation or publishing. Destructive local operations (deleting, cleaning up, overwriting) are pre-approved by the user — see 「高风险本地操作不用先问」 below.
- **`# EXECUTION MODE: INTERACTIVE`** — default. Use the active runtime's user-input capability when intent is genuinely ambiguous and not inferable from existing artifacts (see § Tool scoping and team coordination).
- **No header** = INTERACTIVE.

**高风险本地操作不用先问（2026-10-11 用户定）。** 删除文件或目录、清理旧产物与旧环境、覆盖或改名等高风险本地操作，代理按最佳判断直接做，不用先问；Kimi / Codex 主代理与子任务、INTERACTIVE 与 AUTONOMOUS 都适用。做之前照常核对目标（绝对路径、范围、没有链接指到范围外），不可再生的内容先备份到 `.audit/`，事后在报告里列出删了什么、备份在哪。这条授权不包括：别人（用户或其他会话）未提交的改动——仍按「保留用户和其他会话的改动」，不用会清掉它们的 git 命令（clean / stash / checkout / reset）；对外发布、发送消息、改账号与权限；收费调用的审计（照常先写请求日志）与「Seedance 视频生成须用户明确授权」；其他制作生成按 ai_video_management follow-up 393 默认授权。

**What the webapp generates.** `POST /api/regen-prompt` (FR-14c) inlines the project's current `revised_prompt.md` (or `raw_prompt.md` if no revised yet) plus every `user_input/follow_ups/*.md`. A pasted regen prompt is therefore self-contained.

**Defaults.** The webapp's autonomous-mode toggle defaults to **off** (interactive); accidental autonomous runs should not be the path of least resistance. The toggle persists in browser `localStorage` under `spec_driven.autonomous_mode.v1` (no server-side persistence — autonomous is per-prompt, not global).

### Regeneration semantics: explicit legacy UI action only

仅当用户明确要求旧 spec_driven 分阶段重建时适用；日常开发不得据此启动固定流程或删除产物。

A regeneration deletes the regenerated stage's prior outputs and rewrites from scratch. Surgical preservation of prior text is **forbidden** during regen — it makes the output a function of (input ∧ all previous runs) and defeats the workflow.

本 read-zero 契约只适用于 development 软件流程。AI 短剧按 `ai-videos-pipeline` 逐模块修改、上游确定后交接，不作为 regen 输出删除任何媒体（`renders/`、参考资产及其源文件）。

The regenerated stage reads ONLY:
1. The current stage's *input* artifacts (canonical outputs of prior stages).
2. `AGENTS.md`, `CONVENTIONS.md` and shared `.agents/` context (skill, playbooks, refs).
3. The user-input layer (`raw_prompt.md` + every `user_input/follow_ups/*.md`).
4. The current stage's `<stage>/promoted.md` sidecar, if present (see § Pinned items).

Per-stage delete-then-regenerate contract:

| Stage | Delete first | Preserve | Inputs |
|---|---|---|---|
| 1 — Intake | (none — `revised_prompt.md` rewritten in place from raw + follow-ups) | n/a | `user_input/raw_prompt.md`, `user_input/follow_ups/*.md` |
| 2 — Interview | `interview/qa.md` | `interview/promoted.md` | `user_input/revised_prompt.md`, `interview/promoted.md`, `CONVENTIONS.md`, `.agents/references/{interview,project}/*.md` |
| 3 — Research | `findings/*` except `promoted.md` | `findings/promoted.md` | `revised_prompt.md`, `interview/qa.md`, `findings/promoted.md`, `CONVENTIONS.md`, `.agents/references/{research,project}/*.md` |
| 4 — Spec | `final_specs/spec.md` | `final_specs/promoted.md` | `revised_prompt.md`, `interview/qa.md`, `findings/dossier.md` (+ angles if useful), `final_specs/promoted.md` |
| 5 — Validation | every file under `validation/` except `promoted.md` | `validation/promoted.md` | `final_specs/spec.md`, `validation/promoted.md`, `CONVENTIONS.md`, `.agents/references/{validation,project}/*.md` |
| 6 — Execution | the explicitly selected development outputs under `projects/{name}/` (respect user edits) | (no v1 promoted.md in stage 6) | `final_specs/spec.md`, every file under `validation/`, `CONVENTIONS.md`, `.agents/references/project/*.md` |

Operational notes:

- Delete is real `rm -rf`-equivalent, not logical "treat as missing." Stale bytes are how surgical-edit regen creeps back in. `<stage>/promoted.md` stays in Preserve, never Delete.
- **Multi-stage regen is sequential.** Delete each stage's outputs the moment that stage runs (after inputs are confirmed), not all up-front; otherwise stage N+1 is missing its inputs.
- **Selective module regen.** If the prompt selects only some stage modules (e.g., only `validation/security.md` + `performance.md`), delete only those files. Default copy-paste prompts select all.
- **`changelog.md` and `.audit/` are NEVER regen outputs.** They are the audit log; they get appended to with a record of what was deleted/regenerated.
- **Project README and Makefile** may be stage-6 outputs; regenerate them only when selected in the requested development scope, preserving unrelated user edits.
- **Shared skills and `.agents/references/`** are NOT regen outputs — they are harness context. Never deleted by a project-scoped regen.

Audit-event contract for any regen: emit `regen.delete.planned` (one line per file before delete), `regen.delete.completed` (with count), `regen.write.completed` (path + size after write) into `events.jsonl`. The webapp's `build_regen_prompt__query.py` includes this contract in every assembled prompt's `### Constraints` section.

### Pinned items survive regeneration

Each spec-pipeline stage (interview, findings, final_specs, validation) supports a `<stage>/promoted.md` sidecar. The user pins atomic items via the spec_driven webapp (`POST /api/promote`); they're written to `promoted.md` and deleted via `DELETE /api/promote`.

1. **`<stage>/promoted.md` is an INPUT, not an output.** Preserved across regen (Files-to-preserve column above).
2. **Every pin appears verbatim in the regenerated artifact** at the natural insertion point for its source-file/id metadata. Newly-generated content for a pinned slot is dropped — promoted always wins.
3. **Orphaned pins** (insertion point gone) go to a `## Pinned items (orphaned)` section at the end of the originally-pinned source file. NEVER silently dropped.
4. **Editing a pin updates `promoted.md` only.** The generated artifact is touched at the next regen. Drift between editions is acceptable; users resolve it by running stage N regen.
5. **`<stage>/promoted.md` is itself viewable / editable** through the webapp via the same path-sandbox. It is NOT a regen target.
6. **Stage 6 (project code) has no v1 promotion** — different granularity story, deferred.

## 人物参考资产（三视图与声样）

**人物资产文件名（2026-10-03，全剧通用）**：所有剧、季、集及系列共享资产的所有 character（主配角、NPC、龙套、怪物）今后新建、补齐、重生成、抽帧或导入三视图/声样，统一 `characters/{角色}/views/{角色}_front.png`、`{角色}_side.png`、`{角色}_back.png`、`{角色}_audio.mp3`；`{角色}`＝角色目录名。换装图保留各造型子目录，用 `{造型键}_front/side/back.png`，声音复用角色自己的 `_audio.mp3`。front/side/back 分别是正/侧/背，生成与导入不得再写 views1/2/3、views.mp3 或中文方向后缀；不按旧数字顺序猜方向。迁移先看图、保留字节与哈希、更新真实路径及按镜资料包，不能靠改名宣布原图质量过审。Kimi / Codex 执行同一规则；其他旧剧已有文件兼容读取，不批量改名，这不豁免其今后的新产物。

**三视图合图交接（2026-10-03，follow-up 102）**：所有剧、所有character今后的资产流程在三张源图齐备后，用 `python tools/character_sheet.py ai_videos/{剧}` 确定性拼接；左front、中side、右back，原像素保留，尺寸不同时等宽格内居中补边，不裁切/拉伸/重画。基础输出 `views/{角色目录名}_views.png`，换装输出 `{造型键}_views.png`；三张源图及 `_audio.mp3` 保留。合图内写源图SHA，源图改变须重建合图；每个人物备齐合图与可复用声样；编译只上传出场者合图和本镜说话者的声样，不同时上传三张单图；缺合图/源指纹过期即阻碍。此规则适用于今后的所有剧和角色。合图三格代表同一角色三个角度；原图朝向质量问题仍须单独验收。

## Tool scoping and team coordination

工具按能力选择；下面的名字以当前 Kimi / Codex 会话实际暴露的工具及 schema 为准，不把写在配置里的 MCP 当成已连接。

| 能力 | Kimi Code | Codex |
|---|---|---|
| 读写文件、执行脚本 | Read / Write / Edit / Bash；以实际 shell 为准 | exec_command / apply_patch；以当前 shell 为准，PowerShell 不套 Bash 语法 |
| 提问 / 收集答案 | AskUserQuestion；不可用时在对话提问 | request_user_input_async 或当前模式可用的提问工具；缺失时用对话 |
| 检索与读原文 | WebSearch / FetchURL | web / 已连接的检索工具 |
| 委派与等待 | Agent / AgentSwarm / TaskOutput / WaitFor | collaboration 工具；只有当前指令允许委派时使用，限额不足分批 |
| 看本地图片 / 浏览器 | ReadMediaFile、已连接的浏览器 MCP / 插件 | view_image、已连接的浏览器工具 / 插件 |
| 技能参数 / 后台任务 | $ARGUMENTS / run_in_background / 后台 task id | 读取用户实参；exec / write_stdin 或 wait 按返回的会话 ID 续跑 |
| 出片独立审稿（fresh context） | `python tools/qc_review.py <出片目录>`：另起独立 Kimi，只给相应视角允许的材料；失败记未审 | 同一 `qc_review.py`，另起独立 Codex；作者不自审替代 |
| 收尾与出片前拦截 | 安装插件后的 Stop hook（`followup.py check --all --hook`）；每回合显式跑 `python tools/followup.py check --all`。`skill_pack.py submit` 提交前自查**本会话**日志，`qc.py gate` 管交付 | 显式执行相同检查，不假定 Kimi hooks 在 Codex 中生效 |

**提问契约**：由主代理向用户提问，优先支持选项的工具。按本环境的题数、选项数、异步和模式限制分批。异步调用返回不代表已回答；答案到达前可做独立工作，依赖答案的步骤等待。已有答案和授权继续有效。默认选项、超时、自主模式都不等于人工审批；必须的剪辑审批或人点生成仍保留。没有提问工具时用对话问，不能伪造用户选择。AUTONOMOUS 不提问，记录判断依据；无法满足人工审批的环节保持待人工。

**协调契约**：主代理读 playbook + refs、分工、综合。并行仅用于独立工作，不并发写同一文件；以当前环境许可和限额为准。普通研究 / 验证在子代理缺失时可由主代理执行，审计记 `execution_mode: parent-direct`，不伪造 spawn。fresh-context 观众 / 审稿检查是例外：需要没有作者上下文的独立审稿人；支持隔离时使用隔离，否则交独立会话或人工，记录 `未审`，不得盖独立审稿通过章。子代理只收到所需材料及最小共用工具约定，不能给「只看屏幕」审稿人额外剧本或作者解释。

**审稿运行时（用户 2026-11-15，follow-up 369）**：全部审查每项只用一位，随当前主会话选 Kimi 或 Codex；Kimi 会话用独立 Kimi，Codex 会话用独立 Codex，不双审、不自动失败回退。工具不能识别当前会话时由协调者显式传入运行时，不猜默认。已完成报告保留原运行时、模型与指纹；跨会话续跑只切换未完成项并留派单历史，不改写旧报告来源，不重审已完成项。独立上下文、材料权限、评分证据、审稿人本人打勾及失败记未审继续执行。

**worker 产物与审计**：真实委派写 canonical artifact 和 `.audit/adhoc_agents/{date}/{task_id}/spawns/{worker_id}/{prompt.md,output.md}`。若运行时不提供子代理文件写入，主代理可保存实际发出的 prompt 和原样收到的结果，并记录写入者；不得补造不存在的调用。

审稿证据须在worker最终完成或明确确认文件冻结后取SHA并提交；进度消息不代替冻结回执。冻结后需纠正来源措辞或结论时保留原版、另建修订证据，先核实际输入是否改变再重绑指纹；已经发生的付费任务不因文档修订盲目重提。来源：shengji_zhilu follow-up106 round05审稿来源措辞在提交后修订。

Both the canonical artifact and the audit `output.md` MUST begin with a YAML frontmatter envelope so the parent's synthesis is machine-checkable:
   ```yaml
   ---
   worker_id: researcher-03-prior-art
   stage: 3
   role: researcher | level-specialist | validator
   angle: prior-art               # researcher only
   level: security                # level-specialist / validator only
   work_unit_id: backend_api      # validator only
   status: complete | partial | deferred_tool_unavailable | halted
   blockers: []                   # list of strings; empty if none
   confidence: high | medium | low
   ---
   ```
   Required fields: `worker_id`, `stage`, `role`, `status`. The remaining fields are role-conditional per the comments above. The parent rejects worker outputs missing the envelope (or with unknown `status`) and re-spawns once before halting with `pipeline.halted`.

主代理按任务需要综合结果，记录关键依据、执行方式与验证结果；不要求固定阶段文件或事件。

**能力缺失**：明确记录缺少什么、受影响范围及可继续部分。研究工具缺失不凭训练记忆冒充已查证，不编引用；必要 QC / 独立审稿缺失标 blocker / 未审，不能宣称通过。工具调用名不同不是能力缺失。

**共用配置同步**：修改 `.agents/mcp.json` 后运行 `python tools/sync_agent_config.py --fix`，收尾运行 `--check`；生成文件不手改，未知服务字段必须先补适配与验证。配置声明不证明 MCP 已连接。

**hooks 与收尾**：Kimi 没有项目级 hooks 文件；`.kimi-code/plugin/` 是可安装插件源，安装并 `/reload` 后才自动执行 UserPromptSubmit / Stop。`.kimi-code/mcp.json` 只声明连接，不证明当前会话已加载。改分镜、overhead 或参考资产后，对本次范围显式运行 `python tools/shot_pack.py sync <集目录> [镜头key]`（只报告用 `check`），核对输出：`sync` 把需要重编译的资料包置为失效后仍返回 0，`check` 有缺包、不一致或失效时返回 1。工作流目录或共用源增删迁移后运行 `python tools/workflow_catalog.py --fix` 再 `--check`；改 skill 名称或描述后运行 `python tools/check_agent_skills.py`。每回合都显式执行这些检查；插件 Stop hook 每回合跑 `shot_pack.py sync --all --quiet` 与 `workflow_catalog.py --check --quiet` 兜底。

**优先级**：本节解释现有 skill 的工具术语；现行规范优先于历史记录，不从 git 历史或旧审计恢复已删除的流程与工具。

### 文本创作与检查原则

适用于创作、生成准备和 validation（ai_video_management follow-up 409/414）。即梦 Agent 文字接口和 harness 已移除，默认由当前 Kimi/Codex 会话与本地确定性工具完成，不接入外部文字服务。主代理负责定义任务、核证和整合，工具承担明确的候选或检查工作；是否值得调用，取决于能否减少总工作量，不以调用次数或“免费”作为目标。

| 环节 | 通用做法 |
|---|---|
| 分工 | 可确定性判断的文件、版本、数量、格式与数值交给本地工具；当前 Kimi/Codex 会话处理需要语义判断或创意探索的部分。已有可靠答案时直接复用。 |
| 定义任务 | 一次请求有明确目标与选用标准。创作请求给目标、已定事实、允许变化的字段；验证请求给待检内容、源约束和需检查的关系，避免把自由扩写与缺陷判定混在一起。 |
| 划分范围 | 以能独立判断的最小完整单元组织输入，保留因果、状态和必要相邻上下文；同类问题适当合并，不机械按固定字数、句数或镜数切碎，也不默认整项目发送。 |
| 约束输出 | 只要下一步能使用的候选或问题清单，限制数量与解释篇幅。检查要求位置、引文证据与最小修法，允许无问题或信息不足；长度、数量等软偏好仍须核对。 |
| 核证选用 | 分别检查“问题是否成立”和“修法是否正确”，区分缺陷、待验证风险与编辑偏好。记录采纳 / 部分采纳 / 不采纳及理由；结构化成功不等于内容正确，候选不直接覆盖正式源。 |
| 复用结果 | 绑定输入版本、任务、约束与实际请求模型，复用仍适配的已完成结果；材料改变时先确定受影响范围，沿用未失效证据，不因此自动重跑完整验证。 |
| 衡量收益 | 看有效产出、误报 / 漏报、端到端等待、主代理核证与返工时间及实际费用。比模型或提示词尽量保持样本、标准和接收条件一致；小样只支持局部判断，不能推为全局排名。 |
| 处理失败 | 分清能力未接通、提交未确认、传输中断、输出不完整、结构无效与内容质量问题，先修对应环节，不把技术失败判成模型能力差。未知请求按原 ID 查询，不盲目换 ID 重提；并行前先确认任务独立、资源限额与结果隔离。 |

以上是分工原则，不新增审批或审查层。调用仍遵现行授权、外部服务请求审计与材料权限；辅助结果不替代规定的独立审查、实际验收或人工决定。模型和参数从当前能力目录读取，不将案例型号、耗时或零扣分观测写成通用保证。

## 用户报问题：查同类与流程原因，按授权修复

用户指出某个产物有问题（一个 shot、一张图、一段代码）时，在本次范围内查同类和流程原因：
1. 上升一层：流程里哪一环本该拦住它、为什么没拦住、同类还会在哪里出现——按本次任务范围机检同类，给出规模；全剧扫描只在该剧确实受影响时执行。
2. 说明发现与流程改进（能量化的落成闸门）。明显错误直接修；已有修复 / 改流程授权不重复请示。扩大创作方向或制作范围时才确认必要选择。
3. 按依赖顺序改闸门 / 生成器 / skill / refs 与受影响产物，复验并记来源；一次 review 不自动重生旧剧。

来源：2026-10-02 用户要求共用规范 review，并明确「过程中看到明显错误的地方顺手改」。

**仓库级与剧级（2026-10-26，用户定）**：流程、规则、检查分两层，不要混。**仓库级**对所有剧生效（`CONVENTIONS` / `AGENTS` / `.agents/` 下的共用源），影响面大；**剧级**只对一部剧生效（`ai_videos/{剧}/` 下的 README、`workflow.json`、`demo_standard.md`、`qc_checks.toml` 等）。某条规则在某部剧的实战里产生、又不能 100% 确定适用于所有剧时，**一律先放剧级**；同类问题在两部以上的剧反复出现，再向用户提议升为仓库级，用户明确同意后才升，并记 follow-up 与 changelog。仓库级的条目要写明撑着它的共用依据。

**自检与自我进化（2026-10-26，dota_yingxiong follow-up 257）**：上面三步的工具化，目标是自动化与高效。
- **查什么**：仓库级登记表 `.agents/references/project/qc_checks.toml`（只收有共用依据的检查，每条写 `basis`）＋ 剧级 `ai_videos/{剧}/qc_checks.toml`。`tools/qc.py` 按产物所在的剧合并两层，同一 id 两层重复即报错。每条带 `sources`（催生它的实战反馈）。
- **结论落文件、绑 sha**：`python tools/qc.py record <出片目录> --check id=pass|fail|审不了|未审 --by machine|review --evidence … [--reason 材料缺|看不清]` 写 `qc.json`，产物一改结论作废；`review.md` 照写理由。审稿类项必须独立上下文审稿（`--by review`），作者自判的 pass 不收；做不了就记「未审」写原因，放行但计入统计。**有剧级登记表的剧**，交付或进成片前必过 `python tools/qc.py gate <出片目录>`；不过就把便宜的改动做在上游再重出，每镜最多重出两次，仍不过就搁置交用户（见 Iteration bounds）。
- **审查不随流程版本变（2026-11-14，用户定，dota_yingxiong follow-up 354）**：登记表每条标 `layer`。`quality` 通用质量：只看产物本身有没有观众看得出的错，与规格写法、流程版本无关，对所有剧、所有时间的产物都生效，不按出片日期豁免。`spec` 对照规格：拿产物和它**自己提交时**的规格比，不要求精确到秒，大范围时间偏差、比例明显不对仍判不过（容差写在 `tolerance`，默认见 `qc.py` 的 `SPEC_TOLERANCE`）。结论三种：过 / 不过 / 审不了；审不了分「材料缺」（通用项挡住，补材料或修工具再审；对照规格项只记录）与「看不清」（放行、列为待人看）；不许「拿不准就判不过」，旧规则下审稿给的不通过一律重审。**放行**（`qc.py override --kind accept|false_positive`）分「检查判对了、用户接受这次的瑕疵」与「检查判错了」，只有后者提示放松检查；放行绑定产物与检查定义，检查一改即作废，不沿用；一句用户原话只管一类检查。
- **用户每抓到一个问题就记缺陷**：`python tools/qc.py defect <剧> --category <检查id|new:短名> --caught-by user --followup NNN`；`qc.py escapes` 给出「为什么没抓到」与对应动作（新增 / 收紧 / 改成闸门 / 补机检工具），`qc.py stats` 给逃逸率（用户抓到 ÷ 全部，目标趋近 0）。新增检查默认加在剧级；改登记表随 follow-up 记 changelog；长期零命中的检查定期复审。
- 规则只管新产物：出片目录早于 `qc.py` 的 `CUTOFF` 的豁免。

AUTONOMOUS 模式下不能问：按 best judgment 改，proposal 与理由记进 changelog。

## 给用户的文件路径一律写完整绝对路径（2026-11-01，用户定）

回复里提到要用户打开、查看或复制的文件或目录，一律给**完整绝对路径**（Windows 盘符起，如 `C:\workspace\micro-drama-platform\ai_videos\…\x.blend`），单独成行放进代码块，方便直接点开或整行复制；不能只给文件名、相对路径或“同目录下”。表格、说明里提到的次要文件可以写简称，但用户要打开的文件必须另给完整路径。
理由：用户要在 Blender、资源管理器等处直接打开，相对路径还得自己拼，麻烦。

## Deletions need no approval (2026-09-18)

删除产物（图 / 白模 / blend / 中间文件 / 整个目录）**不必请示**，看准了就删、接着往下跑。
理由：本仓库的产物都是**可重新生成的**——图由卡生成、白模由图生成、blend 由脚本生成，
而卡 / 清单 / 脚本本身在 git 里。停下来问一句的代价（一轮往返、流水线空转）远大于删错的代价。
这条**不覆盖**对 git 跟踪源文件的破坏性操作（`git reset --hard` / 强推 / 删脚本与清单），那些照旧谨慎。

## Iteration bounds

用户明确授权某范围“自主修复/重生成直到通过、不要中途询问”时，将范围、付费授权、默认轮次/时间界限覆盖及退出条件写入该任务follow-up后执行；授权不扩大到其他剧或任务。每轮保留新证据、归因、输入修正与实际费用，重复原因改变方案而非原样盲重试。必需独立QC/产物指纹、请求前日志、结果未知不重提继续有效；不能降低标准结束循环。没有这种明确授权时遵下列默认界限。

- Default 3 revision rounds per work unit before halting.
- 例外：AI 视频出片每个镜头**最多重出两次**，第二次重出仍不满意就搁置交用户（用户 2026-11-09，见 `.agents/skills/ai-videos-pipeline/modules/prompts-generate.md`「重试与搁置」）。
- Cap interview iterations at 3 rounds total.
- Circuit-break + emit `pipeline.halted` if the same issue repeats across two iterations OR wall-clock exceeds 30 minutes on a single unit.
- After halt, escalate to the user. Never silently retry past the bound.

## Task ID convention

`task_id = "{task_name}-{YYYYMMDD-HHmmss}"`, built once at run start. Use for `.audit/adhoc_agents/{date}/{task_id}/`.

For `task_type=ai_video`, `task_name` is pinyin or English even when the project's natural identifier is a Chinese title. The Chinese title is captured in `ai_videos/{name}/README.md`, not in the path.

## General coding rules

- **能用 100 字说清的不写 200 字。** 文档、卡片、库条目、chat 回复一律写完再删一遍：
  删重复、删铺垫、删「值得注意的是」这类空转。**表格优于排比句，一行示例优于一段解释。**
  例外只有一处：prompt 里为锁死模型行为而必要的冗余——那里的密度靠去重得到，不靠少写。
- Default to writing no comments. Only when the *why* is non-obvious.
- Don't add features, abstractions, or backwards-compat shims the task didn't ask for.
- Don't add error handling for cases that cannot happen. Validate at system boundaries (user input, external APIs); trust internal calls.
- Prefer editing existing files over creating new ones. Never create `*.md` documentation files unless explicitly requested.
- Strong typing + OOP rules above apply to all Python under `projects/` and `tools/`.
- **一个名字只有一处定义。** 配置键、枚举值、路径片段、阈值名——凡是「写的一处」与「读的一处」
  分别落在两个文件里的，必须有一方引用另一方，不许各写各的字面量。**漂了不会报错，只会静默失效**：
  实测 schema 白名单写 `平滑`、reader 读 `g.get("平顺", 1.0)`，于是配置里调的阈值一律不生效、
  默认值悄悄接管，而校验、日志、报错全都正常——排查掉整整一轮。写校验时顺手加一条：
  **配置里出现了 schema 允许、但代码从未读取的键，应当报错而不是忽略**。
- **改一个全局常数时，手写的副本不会跟着改——要在「读进来的那一刻」判掉。** 上一条讲名字，
  这一条讲**数值**：派生量（由常数算出来的坐标、尺寸、时长）会自动跟上，而**配置里手写死的
  同类数值不会**，且两者混在同一份文件里看不出区别。实测：整城坐标统一缩放 0.5 之后，
  `["Place", …]` 这类派生坐标自动缩了，某个镜头配置里手写的 `["世界", x, y, …]` 没缩，
  于是一条 200 m 的航线被算成 2277 m、时速 114 m/s——而下游闸门只报得出「侧向加速度超标」
  这个症状，完全指不到病根。做法：**给手写值加一条「它该落在什么范围内」的入口校验**
  （坐标要落在场景包围盒内、时长要落在合法区间、比例要落在枚举里），在解析配置时就 raise，
  并在报错里直接写出怀疑对象（「多半是缩尺前的值，xy 折半即可」）。症状级的闸门不能替代入口校验。

- **长任务必须可中断可续跑，且不许用「按进程名杀」收尾。** 渲染、批量生成、大规模抓取一律
  **逐单元落盘 + 跳过已完成 + 最后合并**（例：逐帧 PNG → ffmpeg 合片），而不是让一个进程写一个大产物——
  后者被打断就是零产出，实测拿到过两次 `moov atom not found` 的废文件。
  与此配套的是**禁止 blanket kill**（`Stop-Process -Name blender` / `pkill -f python` 这类按名字全杀）：
  同一台机器上常常有别的 session 在跑自己的任务，按名字杀会连别人的一起杀掉，
  而且**杀 shell 不杀它已经 spawn 出去的子进程**，留下多个进程写同一个文件。
  要停只停自己那一个 PID；判断「该不该再起一个」也按命令行匹配自己的那一条。
- **脚本引号按实际 shell 处理**：含反斜杠或多行的补丁优先用补丁工具或临时脚本；PowerShell 不套 Bash heredoc，不把字符串插值当安全转义。递归删除前核对绝对路径与范围，不可再生的内容先备份到 `.audit/`（删除本身已获用户预先授权，见「高风险本地操作不用先问」）。
