# CONVENTIONS.md — Kimi / Codex 共用工作约定

Hosts a **spec-driven workflow** and the platform that drives it. Development methods are selected for the goal and current model capability; AI dramas use their dedicated pipeline. Existing-project fixes and convention maintenance stay scoped to the requested change. Artifacts are plain files so Kimi can inspect and resume them.

## State surfaces (explicit determinism)

All task state lives in one of these surfaces. No hidden caches, no other locations:

1. **`AGENTS.md` + `CONVENTIONS.md`** — shared entry and rules, loaded directly by Kimi and Codex.
2. **Runtime configuration** — `.agents/mcp.json` owns project MCP definitions; `tools/sync_agent_config.py --fix` generates `.kimi-code/mcp.json` and `.codex/config.toml`. Keep these generated files limited to MCP; personal model, permission and authentication settings stay in user configuration. `.agents/skills/<name>/` owns each skill body and `.agents/agents/` owns custom agents; Both runtimes discover the shared skills directly; `.agents/agents/` contains Kimi-specific agents used by the independent review tools. `tools/check_agent_skills.py` validates skill metadata without generating adapters. Runtime permissions and connected tools come from the active Kimi or Codex session.
3. **`specs/{task_type}/{task_name}/`** — per-task pipeline artifacts.
4. **`.audit/adhoc_agents/{YYYY-MM-DD}/{task_id}/`** — runtime spawn logs (`spawns/{worker_id}/{prompt.md, output.md}`), `events.jsonl`, per-round answer JSONs.
5. **Shared skills + playbooks + refs** under `.agents/skills/` and `.agents/references/` — the only maintained workflow sources; see § Stage playbooks and reference docs.

**全局制作入口（follow-up194/198）**：管理 UI 的工作流统一导航跨剧创作规则、代理配置声明、服务默认值与制作参考，目录源为 `.agents/references/project/workflow_catalog.json`，登记路径、分类、连续引用编号及自动发现范围，正文仍在上述唯一维护位置。分为 `1_AI Video`（创作知识与制作规范；最上面 `1.0_总览` 为工作流全景与术语表）与 `2_系统与代码`（代码、工具脚本、软件运行与代理设置，follow-up 216）；AI Video 下六个模块依次是 `1.1_故事创作`、`1.2_影视改编`、`1.3_Prompt编译与出片`、`1.4_剪辑`、`1.5_声音与音乐`、`1.6_成片交付`（follow-up 218）。具体源用三级编号：组号在类别内连续，源号在组内从 1 连续，界面按编号排序；源身份是 `scope:path`，改标题不改号；增删或迁移源后运行 `python tools/workflow_catalog.py --fix`，`--check`与 `test_global_workflow.py` 拦截缺号、乱序和待编号（follow-up 203）。新增跨剧源须进入目录或已登记发现范围，不补造历史编号或代理设置；用户配置只读脱敏，不读取 memory、凭据文件或执行配置代码。集中展示不改变模块适用范围、授权及收费请求审计。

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
   能力按媒体服务当前模型目录、实际调用证据和商业限制核对。
4. CLI / API / MCP / 插件及新增脚本入口都须先接入相同记录机制；入口未接入就停止，不能直连后补记。工具可用、AUTONOMOUS、旧剧或批量任务均不构成豁免；原有生成与人工剪辑授权继续执行。

委派涉及外部服务调用时，主代理须在任务说明中传递本契约、目标归属及共用文档路径；执行者自行完成调用前记录，不能由主代理事后补造。运行时无法观察 CLI 内部 HTTP 或无法拦截外部已安装工具的边界，按服务文档明确报告。

## 图片的生成服务

所有图片默认用 Codex，`tools/image_engine.py` 的 `auto` 只选 Codex。先经 `tools/codex_image.py` 记录请求，再走[媒体服务](.agents/references/project/paid_services.md)出图。仅在用户明确允许的范围内可显式指定 `--engine elevenlabs`，仍须满足对应资产的来源要求。禁止即梦图片和失败后自动更换引擎。新旧项目今后的调用遵守同一规则，已有原件按授权范围处理。声音的服务选择另见[声音服务](.agents/references/project/media_generation_service.md#所有声音生成的唯一知识入口)。依据为 ai_video_management follow-up 270、341。

指定“GPT 最新模型”时，调用前核对官方文档及实际入口支持的型号，记录实际 model_id；型号不公开的内置工具不能声称已验证最新具体型号。模型不可用时报告，不能静默降级或改用 Dreamina。服务与型号、完整 prompt、参考文件哈希、生成 ID、费用/未知费用继续按上节先记请求；出图后逐张看图并绑定新 SHA 审图，替换资产后更新并核对受影响的逐镜选择与输入报告。执行入口：`tools/gen_bg_images.py` / `tools/image_engine.py`；详见 `.agents/references/project/paid_services.md`。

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
│   └── mcp.json                          # project MCP configuration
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
├── ai_videos/edu_videos/{series}/tNN_{slug}/        # task_type=edu_video outputs（约定见 ai_videos/edu_videos/README.md）
└── .audit/adhoc_agents/{YYYY-MM-DD}/{task_id}/   # gitignored; events.jsonl + spawns/
```

### 读者优先与 Git 卫生

- **先按读者分类。** 用户阅读层只保留 README、精华故事/讲稿、决策与正式交付；代理规则在 `.agents/`，运行审计在 `.audit/`。每部剧、知识点或资产组内的状态、JSON/JSONL、完整审稿、请求日志、研究证据、快照和中间件放最近的 `_internal/`。根 `AGENTS.md` / `CONVENTIONS.md`、包管理器配置及运行框架强制路径是发现/运行入口，不为分类另建副本。
- **活跃输入不破坏寻址。** `workflow.json`、`story.json`、资产 `item.toml` 等现有工具契约可暂留固定路径；管理树必须把它们投影到「内部资料（无需阅读）」，真实 `_internal/` 不在普通内容树展开。今后新设计的机器文件直接进 `_internal/`；迁移旧输入须同时改读写方、测试与指纹，不靠复制第二份维持兼容。
- **历史小文件合并。** 已关闭的审稿等内部文件，用 `tools/internal_archive.py pack <目录> <归档.jsonl>` 合并；归档逐文件记录相对路径、字节 SHA 与内容，`check` 验证后才删原件，`extract` 可完整恢复，`list` 与 `read` 按原逻辑路径查看。进行中及已完成未收轮的审查不动；关闭轮次保留可写的 `checklist.json`（教学审稿另有 `roster.json`），其余报告、快照与修正记录可归档，QC/UI 必须能从归档读取或原位更新。当前续跑输入不打包。提交用 `archive.jsonl` 只收 Git 跟踪文本；未跟踪内容留在已忽略的 `archive.local.jsonl`，不把媒体 Base64 或本机审计带进 commit。逐句配音记录统一为相应 `lines/_internal/records.json`，由 `tools/media_audio.py` 的 `LineRecords` 读写。
- **跨子目录的记录。** 同一版本或资产组的历史记录可存到所属目录的 `_internal/archive.jsonl`，文件头的 `scope` 为 `owner` 时，记录路径相对所属目录。用 `python tools/internal_archive.py read <原路径>` 读取单条，用 `python tools/internal_archive.py extract <归档路径> <空目录>` 还原整组。已归并的道具和装备 `gen_log.json` 由 `Asset.log` 按原路径更新。判断续跑回执是否存在时用 `InternalArchive.exists(path, strict=True)`，损坏的记录须报错。
- **链接与退役内容集中。** 资产复用记录按剧集中到 `_internal/asset_links.json`，键沿用原 `*.link.json` 逻辑路径，只允许从索引读取和更新。UI 投影有效目标，保留失效记录可查。同名散落文件不参与解析，也不得覆盖登记结果。根目录有 `OBSOLETE.md` 的旧剧完整移到已忽略的 `archive/obsolete_ai_videos/<剧>/`，原路径退出 Git，本机内容保留且不续跑。
- **本地运行产物不上传。** 请求审计写归属目录的 `_internal/request_log.md`，本机保留、UI 可查、Git 忽略；缓存、`_build/`、媒体与几何二进制、错误日志、PID、`temp/` 同样处理。新增 ignore 后检查 `git ls-files -ci --exclude-standard`，已跟踪项须取消跟踪，默认不删除本机原件；明确的临时垃圾才删除。
- **推送前检查（follow-up 747）。** `python tools/git_hygiene.py` 按 Git 暂存的实际内容检查。可用 `--install` 为当前仓库安装本地 pre-push，逐个检查待推送提交，拦截命中忽略规则或单文件超过 10 MiB 的新增、修改。包括在后续提交中又被删除的文件。已发布的历史不改写。归档按轮次或版本拆分，避免一个大包反复变化。
- **交付前核对。** 普通内容页不得平铺 JSON/日志；内部归档须可校验，续跑工具和审查闸门须读到新路径。不得为减少文件数丢失审查证据、请求审计或未提交修改。

## task_type enum

Required when starting a production / development pipeline. Choose from the known target; ask if unclear. Common convention maintenance is not a new production task and needs no fabricated task_type / project.

- `development` — software outputs land in `projects/{name}/`. Uses the adaptive execution principle below; no fixed stages are required.
- `ai_video` — AI 短剧产物落在 `ai_videos/{name}/`。按 `ai-videos-pipeline` 的六模块组织（故事创作 → 影视改编 → Prompt 编译与出片 → 剪辑 → 声音与音乐 → 成片交付，后期完整流程逐步设计/试行），Research与资产独立支持；媒体制作按需执行原有人工关卡。见下文「AI 短剧创作」。

- `edu_video` — 代码渲染的教学视频，产物落在 `ai_videos/edu_videos/{系列}/tNN_{知识点}/`；不走短剧六模块。流程与工具在 `ai_videos/edu_videos/README.md`（试行，试点跑通后再升为共用 skill）；意图与 follow-up 记在 `specs/edu_video/edu_videos/`。外部服务审计、商用条款与媒体不进 git 同 ai_video。

**多角色对白跨路由必查**（edu_videos follow-up 066，用户要求 Codex / Kimi 共用）：短剧与教学探索片均执行 `.agents/skills/ai-videos-character-sim/SKILL.md`「逐角色说出口审查」，一位代理只代入一个人物贯穿全片；先根据当下已知、所见所闻与意图开口，再逐句对照。教学路由、一般母语听感审查、旧版通过记录均不豁免；具体方法只维护在该技能，主代理按实际执行证据汇报。

## Goal-driven execution

**方法选择原则（用户 2026-12-03，follow-up 438）**：以用户目标、可验证证据和当前模型能力选择方法；预定义流程与技能是可替换的工具，不得因历史流程限制模型的判断与执行能力。不默认要求固定阶段、固定角色或固定代理团队；按任务需要研究、实现和验证。`agent-team` 已删除，不再调用或恢复。用户明确的授权边界、数据保护、外部请求审计和交付验收仍须遵守。

任务意图与关键决策落在 `specs/`，代码落在 `projects/`，运行证据落在 `.audit/`。保留可追溯的输入、变更与验证结果；不为填满固定阶段而制造文件。`spec_driven` 只为用户明确选择的软件项目产物组装更新提示。

## AI 短剧创作

创作与审查遵守[六模块共用入口](.agents/skills/ai-videos-pipeline/SKILL.md)。`workflow.json` 的 `three-module-v1` 是数据标识，不选择工作流版本。退役剧原件和历史记录保留，不恢复退役流程。

剧情按集、场、镜组织，环境按地点、实例、区域、机位组织。集内场号、场内镜号从 1 连续编号，跨集显式标 `part`。按主版和 `productionKey` 解析，变更编号同步核对引用和版本，历史请求日志不改写。见[逐镜选包](tools/schemas/scene-assets.schema.json)、[影视改编](.agents/skills/ai-videos-pipeline/modules/filming.md)和[编译与出片](.agents/skills/ai-videos-pipeline/modules/prompts.md)。

不擅自重写已确定的上游版本。改动后保留下游并标记待更新。创作结果绑定输入版本，编译只作确定性转换。

## Skill + playbook naming

- Canonical skills live in `.agents/skills/<name>/SKILL.md`, with matching lowercase ASCII hyphenated names (`ai-videos-*`, `hotspot-tracking`). `.agents/references/` holds shared references and `.agents/agents/` holds custom Kimi agents. Kimi discovers all three directly; no generated adapters or alias map.
- Kimi 用 `/skill:<name>` 或未冲突的 `/<name>`，也可用自然语言。参数放在命令后；未写占位符时 Kimi 自动附加原始参数。源文件内的相对路径以源目录为准。
- 委派按 [Tool scoping and team coordination](#tool-scoping-and-team-coordination) 记录实际执行者、交接内容与结果。
- YAML frontmatter `description` field has a hard ceiling of **500 characters**; `tools/check_agent_skills.py` validates it.

## Stage playbooks and reference docs

`.agents/skills/` 保存按需使用的工具知识，`.agents/references/` 保存有来源的共用经验。按当前任务读取相关资料，不强制逐阶段预读、固定团队或阶段事件。项目意图与例外留在 `specs/{type}/{name}/`；不把项目知识写入代理私有 memory。

用户当前指令优先。项目约定只补充项目内容和更具体的约束。全局工作流、导航和数据契约统一按当前共用源执行，项目未达到要求时报告缺项。更新共用规则须有来源，不自动把项目反馈或模型反思升级为仓库规范。

## Project rules (under `projects/`)

- **资产导航统一标准（用户 2026-12-29，follow-up 711）**　所有剧仅执行[管理应用 FR-111](specs/development/ai_video_management/final_specs/spec.md#fr-111)。标准更新时同步替换旧入口、读写约定、模板和验收，旧剧自行更新登记。无登记、数据损坏或加载失败时报告具体问题，不用历史页面、原始目录或其他剧补位。过往需求、审计、备份和一次性迁移脚本只作历史证据，不能作为恢复旧导航的依据。

- One folder per project; no cross-project imports.
- **Solution layout is mandatory** — `apps/{api,ui,…}/` for executables, `libs/{infrastructure,domain,application,common}/` for shared code, each layer sub-bucketed by role (`application/{queries,commands,dtos,mappers}`, `domain/{entities,value_objects,errors,repositories}`, `infrastructure/{readers,writers,clients,daos,middleware}`; `common/` stays flat). Within each role sub-folder, one file per aggregate: `{aggregate}__{role}.py`. For `commands/` + `queries/` the file holds EXACTLY ONE class (`{Aggregate}Command` / `{Aggregate}Query`) with one method per operation — e.g., `ActorCommand.generate(...)`, `.generate_diverse(...)`, `.delete(...)`. For `dtos/` the file holds both Qdtos and Cdtos for that aggregate (the suffix on the class name disambiguates). Routes follow the same pattern: `apps/api/routes/{aggregate}__route.py`, each with its own `APIRouter()`; `routes/__init__.py` combines them into a single `router` that `app_factory.py` mounts. Authoritative spec: `.agents/references/project/development.md` §1. The old `backend/` + `frontend/` shape is retired.
- **Routes / job entries / CLIs do NOT import infrastructure directly.** Every endpoint maps to exactly one application-layer Query or Command method. Empty `libs/application/` while `apps/*` has executables is a stage-5 `blocker` — see `.agents/references/project/development.md` §6b and `.agents/references/validation/development.md` §11b.
- **Commands go through `libs/domain/`** (entities + value objects + repository protocols). Read-side queries may skip the domain layer per development.md §3 carve-out; state changes may not.
- **Single Responsibility Principle** — one concern per file. Exception classes don't live in writer/reader files (extract to `libs/infrastructure/errors/{aggregate}__error.py`); DAO dataclasses go in `libs/infrastructure/daos/{aggregate}__dao.py`; DTOs go in `libs/application/dtos/{aggregate}__dto.py`; Pydantic request bodies stay with the route handler. See `.agents/references/project/development.md` §1.
- **File size guideline** — prefer `< 100 lines`, split by sub-concern (mirroring the layer's role taxonomy) when bigger. Hard cap is around `~1000` lines with no clear sub-concern boundary (`warning`). See `.agents/references/project/development.md` §1.
- Python: own `requirements.txt` (direct deps only); mirrored into root `pyproject.toml`; root `requirements.txt` is the pip fallback. `apps/*` Python uses `dependency_injector` per development.md §5.
- Strong typing on every parameter, return, and attribute. Use `str | None`, not `Optional[str]`. `@dataclass(frozen=True)` for value objects and DTOs; mutable `@dataclass` only for entities with invariant-guarded mutation methods.
- Frontend (`apps/ui/`): standard React; `node_modules/` in `.gitignore`. DDD layering does NOT apply to UI code.
- README required and updated alongside any feature change.
- **Cross-cutting project-output rules** (themes, visual defaults, structural conventions, DDD+CQRS layering details) live in `.agents/references/project/` per § Stage playbooks and reference docs — NOT in this section.

## AI video rules (under `ai_videos/`)

- **外部服务调用必留痕**：遵本文件 § 外部服务请求审计（全局必经）及 `.agents/references/project/paid_services.md`；所有剧与独立调用均适用。
- **出图与出片的授权（2026-10-10 用户定，follow-up 229；2026-11-21 follow-up 393 扩大默认授权）**：**图片**（场景 / 背景变体、人物、物件）成本低，代理在修一致性问题时（例如背景图的时辰、光线与场次不符）可以直接重出或新出，不用先问；照常先写请求日志，引擎按 `tools/image_engine.py`（2026-11-08 起只用 Codex 内置出图，禁止即梦出图，follow-up 270）。**所有新视频生成（含试拍、草稿、正式条、补拍、重试和免费生成）须先展示本批清单，再由用户在当前对话明确下令「出片」或本人点击清单确认。代理仅可按核验后的本批指令提交一次，禁止代点、凭笼统同意或沿用旧授权。图片与声音仍自动处理（follow-up 624）。** [唯一提交路径](.agents/references/project/media_generation_service.md#视频生成清单)。已有任务只查原 ID、下载和恢复。已生成素材的剪辑、转码与导出沿用原审批。外部服务审计、商业条款、质量验收和发布规则继续生效。
- **核实无产物后的恢复**　新视频每次重试都须重新展示清单并取得本批授权。以下自动恢复范围仅限已获授权的图片与声音。请求处于 `unknown` 时先保存原 ID，核对任务状态、服务端审计、产物与回执，确认原请求不在运行且没有完整产物或有效回执后，允许用新请求 ID 重试，无需再次询问；原新 ID、检查证据与结果都留痕。已有完整产物时优先恢复原产物，不重新生成；未核清前不得换 ID 绕过。`audio_preview` 重试时在逐句 `gen.json` 记录 `retry_of`、`retry_reason`、`retry_lines`，重建清单必须保留受影响句的这些字段，不能悄悄回到旧 ID。
- **出视频前先审整集音频预览（2026-11-14 用户定，ai_video_management follow-up 360）**：每集（教学视频每个知识点）在首次提交视频之前，先用 `python tools/audio_preview.py build <清单>`（短剧 `from-filming <集目录>`）经 `media_generation_service` 的非本地声音后端把整集对白按人物声样合成、按镜头排成一条音轨，交用户在 `/episode-preview?path=<集或知识点>&audio=1` 听：播放器上方是当前镜头的故事板或首帧、叠当前台词，下方是场 / 镜进度条。每镜时长 = 起势 + 台词 + 句间停顿 + 收尾（取整秒，不少于 4 秒；超过当前作品模型上限要拆镜），写在 `audio/preview/timeline.json`，就是之后出视频的目标时长与台词起点；代理出片前也用它自检时长与节奏。改台词、分镜或时长后重跑。用户听过并同意之后才送审视频。各批视频须用户在对话中明确下令「出片」或本人点击清单。音频只是听感预览，不进成片。
- **完整验证默认一次，修订后由用户选范围（ai_video_management follow-up 402）**：同一制作轮次后续修订不自动重跑完整 validation；主代理说明影响范围，询问用户选择「局部验证后直接 ready」或「重新完整验证」，未选择不放行。局部验证与既有授权边界见 [AI Video 全局工作流](.agents/references/project/ai_video_workflow.md#完整验证次数与修订选择follow-up-402)。
- **镜头时长（2026-10-10 用户定，follow-up 229）**：overhead、静帧或子代理发现镜头时长不够（走不完、景别到不了、动作塞不下），代理直接改分镜时长并同步分拍、overhead，写进场级决策记录；不用先问。
- **所有声音生成统一走媒体服务（2026-11-22 用户定）**：所有剧、季、集、共享资产及独立任务的配音、声样、声音克隆、环境音、音效、背景音乐、主题曲、歌曲与音频预览，都必须经 `C:/workspace/media_generation_service` 生成。制作仓库只保留 `tools/media_audio.py`、`tools/audio_preview.py` 等统一编排与 HTTP 客户端，不维护替代引擎、后端参数或失败回退；声音生成、转写、回听和质检均不使用本地 GPU 或本地模型；没有远程 ASR 时明确记为未做，不以本地结果冒充通过。配音和音乐默认使用即梦；只有本条被审查打回时才用 ElevenLabs，技术失败、超时或 unknown 不算打回。混音、剪辑、格式转换与响度处理不是生成，仍可用本机后期工具。
- **声音**：Seedance prompt明确保留本镜指定对白、自然环境声和动作声，禁止背景音乐/配乐，无对白镜明确没有人说话，出片后试听核对；由Prompt编译固定写入（见 `.agents/skills/ai-videos-pipeline/modules/prompts-rules.md`），配乐在后期独立设计。**正片声音参考只取主角自己建立视频或其提取声轨；preview 配音音色只用于听稿，不得作为正片 reference（follow-up 399）。**
- **媒体不进 git**：`ai_videos/` 下的图片、视频、音频由 `.gitignore` 排除，只存本机；不再同步到 R2（2026-10-16 起，ai_video_management follow-up 264）。
- 单剧偏离写 `specs/ai_video/{name}/` 的 divergence。

## Event stream

运行记录按实际发生的工作写入 `.audit/adhoc_agents/{date}/{task_id}/`。使用 `events.jsonl` 时逐行追加 JSON，包含 UTC 时间 `ts`、事件 `type` 和 `task_id`。按需记录工作单元、输入指纹、检查、问题、修订、完成或停止原因。缺失的执行证据不能作为通过依据。

### Date-level task index

`.audit/adhoc_agents/{date}/index.jsonl` 按行追加任务索引。开始时记 `ts`、`task_id`、`task_type`、`task_name`、`status: started` 和 `run_dir`，结束时追加时间、任务 ID、`completed` 或 `halted` 及必要的停止原因。按同一任务最后一条判断状态，保留历史记录。

## Prompt triage gate (every prompt)

**跨剧字幕字号（用户2026-12-06，edu_videos follow-up279/280）**：后期对白字幕默认读取[共用字号配置](.agents/references/project/subtitle_style.json)，以短边1080为基准中文96、英文88，底部锚点距边260像素，其他分辨率同比缩放；这是279版再缩小20%、整体上移120像素后的最新值，后续各剧及教学视频自动沿用，不再逐剧要求用户提醒。超宽时重分短句／换行并调整来源标注，保持安全区，不静默缩字；实际原生渲染检查边界与遮挡。用户本次明确指定可覆盖，不自动重渲历史作品。

视频制作统一前置条件：每部剧、教学每期的 `production_checklist.json` 九项必须有当前版本证据并标记 complete，才可提交／渲染新视频；缺项、过期或暂停时不生成。唯一模板与操作规则见 [.agents/references/project/ai_video_workflow.md](.agents/references/project/ai_video_workflow.md)。此为用户2026-11-21明确要求的全仓规则（follow-up 390），不得通过直连外部服务绕过；静帧／对白音频预览及已有视频查询下载仍可进行。

Before doing any work, triage how the current prompt relates to the spec-driven ecosystem. This runs on **every** prompt — including casual ones — and produces exactly one of three outcomes:

1. **Common-level rule** — the prompt establishes a rule, convention, or contract that affects all spec-driven projects, the workflow itself, or the harness. Extract the abstracted rule (NOT the prompt's wording or its non-spec-driven framing) and update the right common surface:
   - Workflow contracts, state surfaces, cross-cutting conventions → `CONVENTIONS.md`.
   - 方法选择或执行约束 → 本文件；具体工具能力知识 → 对应仍有效的 skill。
   - Accumulated institutional memory (stage-scoped or output-scoped) → `.agents/references/{interview,research,validation,project}/{general.md,<task_type>.md}` per § Stage playbooks and reference docs.
   - AI 短剧跨剧流程规则 → `.agents/skills/ai-videos-pipeline/`（`SKILL.md`、`modules/`、`resources/`），并登记 `workflow_catalog.json`；不再写 `.agents/references/project/ai_video.md` 或 stage refs 下的 `ai_video.md`。
   - Harness config → `.agents/mcp.json`（生成两端 MCP 配置）；用户级权限与模型设置留在当前电脑的 Kimi / Codex 配置，不写入仓库。Claude 不再作为活跃运行时；历史审计与产物不改写来源。
2. **Project-scoped instruction** — the prompt adds intent to one existing spec-driven project. Run § Follow-up prompt handling below.
3. **Neither** — casual chat, general question, or task with no spec-driven impact (e.g., "hello", a one-off shell question). No persistence. Answer normally.

Rules for outcome 1 (common-level updates):

- **Extract the rule, not the prompt.** Strip examples that don't generalize, personal framing, and any non-spec-driven preamble. The committed text should read as a project convention, not a quoted instruction.
- **Surgical edits only.** Add the smallest unit that captures the rule (one section / one bullet / one ref row). Don't restructure surrounding text.
- 按下文「用户报问题」区分项目经验和全局规则。涉及新的全局要求时须有明确依据，不根据局部偏好自行推广。
- **"Nothing to update" is a valid conclusion** — but only after the triage is actually run. Skipping the triage is the failure mode.

The triage is itself a state-surface discipline: every rule the user gives must land in one of the surfaces named in § State surfaces, or be deliberately classified as non-persistent.

## Follow-up prompt handling

已有项目收到实质性新要求时，先判断归属。复用本会话已登记的同一条要求，单纯答疑不登记。归属无法从目标与现有资料判定时，按下文提问契约处理。

1. 先运行 `python tools/followup.py new <项目> --slug … --instruction … --summary …`，取得编号后再在文档和代码中引用。可用 `--artifact` 指明相关文件，用 `--severity low|medium|high` 描述修改影响。
2. 工具分配编号，写入本会话的 `user_input/follow_ups/_inbox/`，并将原始需求和已登记的补充要求合成 `revised_prompt.md`。归属依次按 `--owner`、`FOLLOWUP_OWNER`、`KIMI_CODE_SESSION_ID`、`CODEX_THREAD_ID` 识别。保留其他会话的记录，禁止手填编号或手改收件箱、月度文件和变更记录。
3. 按实际依赖检查受影响的规格、实现、共用源和验收项目，局部修正并复验。整批重生需要用户明确指定。单剧变更不自动改写其他作品。
4. 运行 `python tools/followup.py done <项目> <NNN> --updated "<路径> — <改了什么>" … --verified "<怎么验的，未审写原因>"`，付费工作附 `--cost "<任务号 · 积分>"`。记录实际文件、媒体版本与散列、验证范围及未解决项。工具将已完成条目按编号汇入月度文件和 `changelog.md`。显式运行 `python tools/followup.py check --all`，处理本会话的问题，其他会话的提示单列。

## Regeneration prompts & autonomous mode

软件项目在 `spec_driven` 中按用户选定的产物组装可复制的更新提示。两种执行模式都遵守下方「更新与数据保护」和当前授权范围，项目输入里的旧记录仅用来核对历史。

**Header contract:**

- **`# EXECUTION MODE: AUTONOMOUS`** —
  - Do NOT ask the user or call any user-input tool. Not for clarification, not for "A or B," not for confirmation. The user is not at the keyboard.
  - For ambiguity, use best judgment AND record it inline in the produced artifact (e.g., `*(judgment call — chose X because Y)*`) so the user has a self-explaining trail.
  - Complete the authorized scope, verify the result and record any real blocker. Required human decisions remain pending until the user makes them.
  - State surfaces, current tool permissions and follow-up handling still apply. Autonomous removes intermediate questioning; it does not supply approvals required for generation or publishing. Destructive local operations (deleting, cleaning up, overwriting) are pre-approved by the user — see 「高风险本地操作不用先问」 below.
- **`# EXECUTION MODE: INTERACTIVE`** — default. Use the active runtime's user-input capability when intent is genuinely ambiguous and not inferable from existing artifacts (see § Tool scoping and team coordination).
- **No header** = INTERACTIVE.

**高风险本地操作不用先问（2026-10-11 用户定）。** 删除文件或目录、清理旧产物与旧环境、覆盖或改名等高风险本地操作，代理按最佳判断直接做，不用先问；Kimi / Codex 主代理与子任务、INTERACTIVE 与 AUTONOMOUS 都适用。做之前照常核对目标（绝对路径、范围、没有链接指到范围外），不可再生的内容先备份到 `.audit/`，事后在报告里列出删了什么、备份在哪。这条授权不包括：别人（用户或其他会话）未提交的改动——仍按「保留用户和其他会话的改动」，不用会清掉它们的 git 命令（clean / stash / checkout / reset）；对外发布、发送消息、改账号与权限；收费调用的审计（照常先写请求日志）与「Seedance 视频生成须用户明确授权」；其他制作生成按 ai_video_management follow-up 393 默认授权。

**软件项目的重生成提示**只由 `projects/spec_driven` 的 `POST /api/regen-prompt` 组装，附当前项目的 `revised_prompt.md`（缺失时用 `raw_prompt.md`）及 follow-up 输入。AI Video 管理应用不提供这个接口。

**Defaults.** The webapp's autonomous-mode toggle defaults to **off** (interactive); accidental autonomous runs should not be the path of least resistance. The toggle persists in browser `localStorage` under `spec_driven.autonomous_mode.v1` (no server-side persistence — autonomous is per-prompt, not global).

### 更新与数据保护

按用户明确的修改范围更新实现及受影响的派生产物。不得从历史分阶段说明推导删除范围。保留用户输入、手工增补、`promoted.md` 中的固定内容、共享源、原件、变更记录与审计。若目标位置已变，仍保留固定内容并说明归属。项目本身的操作以当前规格为准。

## 人物参考资产

所有短剧遵守[资产规则](.agents/skills/ai-videos-pipeline/resources/assets.md#人物)和[人物包契约](tools/schemas/drama-assets.schema.json)。人物有稳定主体，可按阶段、造型和音色登记多套版本。定妆、三视图、表情、整卡和声样五项分别核验。保留正面、侧面与背面源图的方向和摘要，合成三视图时按顺序等宽居中，不拉伸或裁切。源图变化后重核相关派生件和验收指纹。

每镜通过 `characterPackages` 选择包号。实际上传从所选包取入画者整卡和发言人声样，画外音同样选包。不得凭文件名、目录顺序或最新时间选取版本。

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
| 收尾与交付 | 显式执行 `python tools/followup.py check --all`，交付前执行 `python tools/qc.py gate` | 与 Kimi 相同 |

**提问契约**：由主代理向用户提问，优先支持选项的工具。按本环境的题数、选项数、异步和模式限制分批。异步调用返回不代表已回答；答案到达前可做独立工作，依赖答案的步骤等待。已有答案和授权继续有效。默认选项、超时、自主模式都不等于人工审批；必须的剪辑审批或人点生成仍保留。没有提问工具时用对话问，不能伪造用户选择。AUTONOMOUS 不提问，记录判断依据；无法满足人工审批的环节保持待人工。

**协调契约**：主代理读 playbook + refs、分工、综合。并行仅用于独立工作，不并发写同一文件；以当前环境许可和限额为准。普通研究 / 验证在子代理缺失时可由主代理执行，审计记 `execution_mode: parent-direct`，不伪造 spawn。fresh-context 观众 / 审稿检查是例外：需要没有作者上下文的独立审稿人；支持隔离时使用隔离，否则交独立会话或人工，记录 `未审`，不得盖独立审稿通过章。子代理只收到所需材料及最小共用工具约定，不能给「只看屏幕」审稿人额外剧本或作者解释。

**审稿运行时（用户 2026-11-15，follow-up 369）**：全部审查每项只用一位，随当前主会话选 Kimi 或 Codex；Kimi 会话用独立 Kimi，Codex 会话用独立 Codex，不双审、不自动失败回退。工具不能识别当前会话时由协调者显式传入运行时，不猜默认。已完成报告保留原运行时、模型与指纹；跨会话续跑只切换未完成项并留派单历史，不改写旧报告来源，不重审已完成项。独立上下文、材料权限、评分证据、审稿人本人打勾及失败记未审继续执行。

**worker 产物与审计**：真实委派写 canonical artifact 和 `.audit/adhoc_agents/{date}/{task_id}/spawns/{worker_id}/{prompt.md,output.md}`。若运行时不提供子代理文件写入，主代理可保存实际发出的 prompt 和原样收到的结果，并记录写入者；不得补造不存在的调用。

审稿证据须在worker最终完成或明确确认文件冻结后取SHA并提交；进度消息不代替冻结回执。冻结后需纠正来源措辞或结论时保留原版、另建修订证据，先核实际输入是否改变再重绑指纹；已经发生的付费任务不因文档修订盲目重提。来源：shengji_zhilu follow-up106 round05审稿来源措辞在提交后修订。

任务另有结构化交付格式时使用该格式。审计保留任务标识、实际输入与原始回复，区分完成、未完成及原因。核实证据与交付物后再采用结果。

主代理按任务需要综合结果，记录关键依据、执行方式与验证结果；不要求固定阶段文件或事件。

**能力缺失**：明确记录缺少什么、受影响范围及可继续部分。研究工具缺失不凭训练记忆冒充已查证，不编引用；必要 QC / 独立审稿缺失标 blocker / 未审，不能宣称通过。工具调用名不同不是能力缺失。

**共用配置同步**：修改 `.agents/mcp.json` 后运行 `python tools/sync_agent_config.py --fix`，收尾运行 `--check`；生成文件不手改，未知服务字段必须先补适配与验证。配置声明不证明 MCP 已连接。

**显式收尾**　改分镜、overhead 或参考资产后运行 `python tools/shot_pack.py sync <集目录> [productionKey]`，更新整集输入核验报告。`check` 只读。核对范围、错误和未审项，核验不通过时不得出片。工作流目录或共用源增删迁移后运行 `python tools/workflow_catalog.py --fix` 再 `--check`。改 skill 名称或描述后运行 `python tools/check_agent_skills.py`。完整收尾命令见 [AGENTS.md](AGENTS.md)。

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
- **结论落文件、绑 sha**：`python tools/qc.py record <出片目录> --check id=pass|fail|审不了|未审 --by machine|review --evidence … [--reason 材料缺|看不清]` 写 `qc.json`，产物一改结论作废；`review.md` 照写理由。审稿类项必须独立上下文审稿（`--by review`），作者自判的 pass 不收；做不了就记「未审」写原因，放行但计入统计。**有剧级登记表的剧**，交付或进成片前必过 `python tools/qc.py gate <出片目录>`；不过就把便宜的改动做在上游再重出，每镜最多重出两次，仍不过就搁置交用户（见[重试与搁置](.agents/skills/ai-videos-pipeline/modules/prompts-generate.md)）。
- **审查不随流程版本变（2026-11-14，用户定，dota_yingxiong follow-up 354）**：登记表每条标 `layer`。`quality` 通用质量：只看产物本身有没有观众看得出的错，与规格写法、流程版本无关，对所有剧、所有时间的产物都生效，不按出片日期豁免。`spec` 对照规格：拿产物和它**自己提交时**的规格比，不要求精确到秒，大范围时间偏差、比例明显不对仍判不过（容差写在 `tolerance`，默认见 `qc.py` 的 `SPEC_TOLERANCE`）。结论三种：过 / 不过 / 审不了；审不了分「材料缺」（通用项挡住，补材料或修工具再审；对照规格项只记录）与「看不清」（放行、列为待人看）；不许「拿不准就判不过」，旧规则下审稿给的不通过一律重审。**放行**（`qc.py override --kind accept|false_positive`）分「检查判对了、用户接受这次的瑕疵」与「检查判错了」，只有后者提示放松检查；放行绑定产物与检查定义，检查一改即作废，不沿用；一句用户原话只管一类检查。
- **用户每抓到一个问题就记缺陷**：`python tools/qc.py defect <剧> --category <检查id|new:短名> --caught-by user --followup NNN`；`qc.py escapes` 给出「为什么没抓到」与对应动作（新增 / 收紧 / 改成闸门 / 补机检工具），`qc.py stats` 给逃逸率（用户抓到 ÷ 全部，目标趋近 0）。新增检查默认加在剧级；改登记表随 follow-up 记 changelog；长期零命中的检查定期复审。

自主模式下暂时无法确认的规则提案留在本项目，记录适用范围和理由，待用户明确同意后再升级。

## 给用户的文件路径一律写完整绝对路径（2026-11-01，用户定）

回复里提到要用户打开、查看或复制的文件或目录，一律给**完整绝对路径**（Windows 盘符起，如 `C:\workspace\micro-drama-platform\ai_videos\…\x.blend`），单独成行放进代码块，方便直接点开或整行复制；不能只给文件名、相对路径或“同目录下”。表格、说明里提到的次要文件可以写简称，但用户要打开的文件必须另给完整路径。
理由：用户要在 Blender、资源管理器等处直接打开，相对路径还得自己拼，麻烦。

## 授权范围与重试

按「高风险本地操作不用先问」和「更新与数据保护」处理本地文件。用户明确授权自主修复时，在对应 follow-up 记清范围、费用边界及结束条件。按实际证据调整方案，记录每次新输入、结果和费用。缺少必要审批、核验或审稿时如实报告，不能降级判定通过。

出片遵守[逐批视频授权](.agents/references/project/media_generation_service.md#视频生成清单)和[重试与搁置](.agents/skills/ai-videos-pipeline/modules/prompts-generate.md)。自主修复不替代用户对当批视频的明确授权。结果未知时按原 ID 核查。

## Task ID convention

`task_id = "{task_name}-{YYYYMMDD-HHmmss}"`, built once at run start. Use for `.audit/adhoc_agents/{date}/{task_id}/`.

For `task_type=ai_video`, `task_name` is pinyin or English even when the project's natural identifier is a Chinese title. The Chinese title is captured in `ai_videos/{name}/README.md`, not in the path.

## 页面交付与左侧导航

全仓库、所有项目和会话都适用，包括制作、开发、预览、评测、报告、独立 HTML、带参数的对照页和工具生成的站内链接。用户会定期清空 `_transient`。**登记前先判断，如果现在清空临时区，以后还需要找回、引用、复用、复核或交接这份内容吗？**

| 保留需求 | 交付位置 |
|---|---|
| 需要，或暂时拿不准 | 文件保存在实际归属的长期目录。每个独立交付目标都要有对应的常驻左栏项，禁止放进 `_transient`，也不在那里重复登记。 |
| 确认随时可丢弃，清空后不影响任何工作 | 一次性展示、用完即弃的试验页或临时文件可以进 `_transient`。需要交给用户查看的临时目标也要逐项登记。 |

- **按用途判断。** 草稿、预览、对照、候选和旧版只要还要留存，就走常驻入口。可编辑工程、复用素材、实机证据和验收记录不能因数量多、尚未定稿、没有现成栏目或检查失败而临时挂靠。真正的一次性演示可以引用常驻资料，常驻内容不得依赖临时区。
- **按实际归属建入口。** 常驻内容分别进入 Eval Suite、审查单、工作流或 AI Videos。人物资料只挂到所属人物，环境资料挂到所属地点或实例。跨角色、跨项目共用的原件保留权威归属，使用方引用原入口。同一画面出现的人物或场景不改变资产归属。缺少合适入口就补建，权限不足时明确报告缺口。
- **一个左栏。** 上述四项之后是第五项 `_transient`。统一常规字重、缩进和展开箭头。页面子项进入相应分支，批量入口可折叠，每个独立页面、版本、媒体或下载目标仍能逐项到达。指向同一原件的缩略图与下载可共用该原件入口。未对用户展示的缓存、机器日志和第三方原站无需建页。内容区保留筛选与操作，禁止第二左栏或只能靠直链打开的页面。独立 HTML 接入同一左栏并保留原访问控制。
- **接续与纠错。** 发现需留存的内容挂在临时区，先保全原件、引用和历史地址，补齐归属正确的常驻入口并实测。再只移除本次对应的临时登记，不删原件、审查记录或其他会话的条目。一次性演示决定留用时同样处理。
- **交付前实测。** 从全新浏览器的根页面沿左栏点到目标，核对实际内容、归属、唯一选中项和刷新恢复。按本次交付清单逐一比对，确认即使清空临时区也能完整找回全部保留项。用清单核对，不实际清空。新增页面补导航回归测试，交付时附左栏路径。验证失败先修复，禁止交付裸 HTML、临时服务地址或已移除的入口。
- 在仓库根运行 `node projects/ai_video_management/apps/ui/scripts/check-navigation.mjs "<完整管理页地址>" --via "AI Videos > 剧名 > 页面名"`，路径换成实际层级。同名项按完整父子路径逐层实测。**只有确认可随时丢弃的目标**才用 `--transient "页面名"`，该参数会写入临时登记。临时标题应唯一易读，使用可恢复的站内地址，不得包含凭证或审批动作。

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
