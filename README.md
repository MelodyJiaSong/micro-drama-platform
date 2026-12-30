# AI 短剧制作平台

个人 AI 短剧制作仓库：多部短剧、共用资产库、制作 skills，以及 FastAPI + React 管理应用。Kimi 与 Codex 共用规范、制作流程、管理界面和审计；Claude 已停用，历史记录保留。

短剧创作走六个模块：故事创作 → 影视改编 → Prompt 编译与出片 → 剪辑 → 声音与音乐 → 成片交付（后期完整流程逐步设计/试行）。Research 与人物、场景等资产独立支持。旧流程已于 2026-10-11 删除，旧剧目录只作数据保留（根目录有 `OBSOLETE.md`）。软件任务按目标、证据和当前模型能力选择方法，不强制预定义阶段。

软件项目的意图与决策保存在 `specs/`，实现保存在 `projects/`，验证与运行审计可追溯。

在这台 Windows 电脑上试 Unity，先看 [Unity 本机环境与会话接力](#unity-local)。独立试验请用 `UnityAgentLab`。

## Repo layout

| Path                                       | What lives there |
|--------------------------------------------|------------------|
| `AGENTS.md` / `CONVENTIONS.md` | Kimi / Codex 共用入口与详细约定。 |
| `.agents/mcp.json` | 项目 MCP 唯一源；生成 `.kimi-code/mcp.json` 与 `.codex/config.toml`。 |
| `.agents/skills/` / `.agents/references/` | 唯一 skill 正文、playbooks 与参考规则，Kimi / Codex 直接读取。 |
| `.agents/agents/` | 自定义 Kimi agents。 |
| `pyproject.toml`                           | Canonical Python deps. `uv sync` reads this. |
| `requirements.txt`                         | Mirror of the above, kept for the pip fallback path. |
| `.agents/references/{interview,research,validation,project}/` | 按任务选用的共用参考。 |
| `specs/`                                   | Persistence layer for the spec-driven workflow (`user_input/`, `interview/`, `findings/`, `final_specs/`, `validation/`). |
| `projects/`                                | All projects, including the platform itself. User code outputs land here. |
| `projects/spec_driven/` | 查看软件项目资料、固定内容，按所选产物组装更新提示。 |
| `ai_videos/`                               | User AI-video task outputs. |
| 各剧/知识点/资产组的 `_internal/` | 代理状态、机器数据、完整审稿与请求日志；普通导航标为「内部资料（无需阅读）」。 |
| `.audit/adhoc_agents/` | 本地运行证据和实际委派记录，不入 Git。 |
| `.venv/`                                   | Local Python virtualenv (gitignored). |

用 `python tools/git_hygiene.py` 检查暂存内容。新克隆可运行一次 `python tools/git_hygiene.py --install`，在本仓库启用推送前检查。文件取舍与归档恢复见[读者优先与 Git 卫生](CONVENTIONS.md#读者优先与-git-卫生)。

## 工作入口

- 在 Kimi 或 Codex 描述目标。按 [AGENTS.md](AGENTS.md) 选择相关规则和工具。共用标准更新后，未完成登记的项目按当前规则补齐。
- 制作资料与工作流通过 [AI Video 管理应用](projects/ai_video_management/README.md) 查看。资产按[剧级登记](tools/schemas/drama-assets.schema.json)、[环境空间](tools/schemas/environment-spaces.schema.json)和[逐镜选包](tools/schemas/scene-assets.schema.json)组织。导航见 [FR-111](specs/development/ai_video_management/final_specs/spec.md#fr-111)。
- 软件开发方式由目标、当前输入和验收证据决定。需要复制更新提示时，可在 [软件项目工作台](projects/spec_driven/README.md) 选择产物和模块。项目历史只提供背景，当前执行范围由用户要求和共用约定确定。

## 共用 skill 命令

在 Kimi 中把下列命令后接剧名和本次任务要求；未被系统命令占用时也可省略 `skill:` 前缀。

| 功能 | Kimi Code | Codex |
|---|---|---|
| 新建 / 继续短剧 | `/skill:ai-videos-pipeline` | `$ai-videos-pipeline` |
| 补人物资产 | `/skill:ai-videos-char-assets` | `$ai-videos-char-assets` |
| ChatGPT 订阅出图，无需 API key | `/skill:codex-imagegen` | `$codex-imagegen` |

软件任务直接描述目标，无需固定流程技能。也可以直接写「用 ai-videos-pipeline 继续 shengji_zhilu 第 1 集的影视改编」。源文件都在 `.agents/skills/`，无需生成入口或别名映射。调用格式见 [Kimi Agent Skills 文档](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills.html)。Codex 同样可执行完整流程；图片生成仍由 `tools/codex_image.py` 记录请求后调用。独立审稿保持现有 Kimi 单审规则。

## Quick start

### 自我进化内容工作台

「生长」提供可查看的知识库、来源图谱、决策依据、用户反馈、检索策略实验与后台调度。入口 [http://127.0.0.1:8790](http://127.0.0.1:8790)，启动与能力范围见 [项目 README](projects/rsi_content_agent/README.md)，研究依据见 [执行设计](specs/development/rsi_content_agent/research.md)。

### 媒体生成服务

生成后端独立维护在 `C:\workspace\media_generation_service`，本仓库保留 HTTP 客户端和制作编排。先运行新仓库 `start.ps1`，再运行本仓库 `start.ps1`。

**启动、API / MCP / CLI / Python 用法及排障见 [媒体生成服务接入说明](.agents/references/project/media_generation_service.md)。** Kimi / Codex 后续调用和新增模型接入也从该说明开始。

### Windows: micro-drama management

From the repository root, use the project virtual environment (no activation or
`make` required):

```powershell
.\start.ps1
```

Each run first stops the previous backend / frontend (processes it started
plus whatever listens on 8766 / 5174), then starts both in the background with
logs in `projects/ai_video_management/logs/`. Open `http://127.0.0.1:5174/`
(Vite dev server) or `http://127.0.0.1:8766/` (built bundle). Options:
`-NoReload` (no uvicorn auto-reload), `-BackendOnly`, `-Stop` (stop only).
The launcher checks the project `.venv` first,
then the root `.venv`, and skips environments whose Python executable no longer
works. If neither works, create a project environment with an installed Python
and install `projects/ai_video_management/requirements.txt` into it.
If port 8766 is held by another program, run `./start.ps1 -Port 8767`; the
frontend proxy follows the same port.
Build the UI first if `apps/api/static/index.html` is missing:

```powershell
cd projects/ai_video_management/apps/ui
npm install
npm run build
```

### 软件项目工作台

按[项目启动说明](projects/spec_driven/README.md)设置独立环境、安装依赖并运行该应用。单进程入口为 [本机 8765](http://127.0.0.1:8765/)，开发服务器入口为 [本机 5173](http://127.0.0.1:5173/)。更新项目时按[补充要求记录](CONVENTIONS.md#follow-up-prompt-handling)处理，选择产物不会自动执行命令、重建目录或更改未选内容。

<a id="unity-local"></a>

## Unity 本机环境与会话接力

2026-12-28 在 Windows x64 用户 `light` 下核对。Unity 安装、插件和两个工程均在本仓库外。共用这台机器的会话可直接使用，单独克隆仓库不会带上这些文件。

### 给新会话的第一条指令

> 请读 C:\workspace\micro-drama-platform\README.md 的「Unity 本机环境与会话接力」。使用本机 Unity CLI，在 C:\workspace\UnityAgentLab 检查编辑器连接、版本和控制台错误数，回报实际结果。不要操作 Rainbell。

| 工程绝对路径 | 用途 |
| --- | --- |
| `C:\workspace\UnityAgentLab` | 独立试验工程。开始前确认没有其他会话正在改同一工程。 |
| `C:\workspace\Rainbell` | 《风起仙灵岛》制作工程。只有明确接续该项目时才操作。脚本在 `Assets\Rainbell\Scripts`，编辑器工具在 `Assets\Rainbell\Editor`。 |

两边的 `ProjectSettings\ProjectVersion.txt` 都指定 **6000.7.1f1**，`Packages\manifest.json` 均包含 Unity Pipeline 1.2.0（`com.unity.pipeline`，连接编辑器命令）、URP 17.7.0、Input System 6.7.0 和 Version Control 2.13.6。

### PowerShell 快速验证

先运行以下只读检查。即使终端的 PATH 尚未刷新，也能用绝对路径找到 CLI。

```powershell
$u = "$env:LOCALAPPDATA\Unity\bin\unity.exe"
$project = 'C:\workspace\UnityAgentLab'
& $u --version
(& $u plugins --format json | ConvertFrom-Json).data.components |
    Format-Table id, installed, resolvedVersion, state
Get-Content "$project\ProjectSettings\ProjectVersion.txt"
Select-String -Path "$project\Packages\manifest.json" -Pattern 'com.unity.pipeline'
```

要实际连编辑器，若试验工程尚未打开，先运行第一行。已打开时从第二行开始。首次导入可能需要几分钟。

```powershell
& $u projects open $project --until-ready --timeout 720 --non-interactive
& $u command --project-path $project console status --json
& $u command --project-path $project script recompile_status --json
```

确认控制台返回了目标工程的状态，记录错误数和游标。没有编译记录时可直接在工程根目录查 `& $u command --project-path $project --json` 的命令列表。若连不上，先检查 Hub 登录、许可证、工程路径和 Pipeline 包，等待编译结束。多开编辑器时每次都传 `--project-path`，避免自动选错。不要强关其他会话的编辑器或删除工程锁。

### 安装位置与插件能力

| 组件 | 本机核对结果 |
| --- | --- |
| Unity Hub 4.0.4 | Windows 应用包安装，从开始菜单启动。安装时已激活 Unity Personal。 |
| Unity Editor 6000.7.1f1 | `C:\Program Files\Unity\Hub\Editor\6000.7.1f1\Editor\Unity.exe` |
| Unity CLI 1.4.0 | `%LOCALAPPDATA%\Unity\bin\unity.exe`。用 `& $u self-update --check --format json` 查版本。 |
| [Unity 官方 Agent 插件](https://github.com/Unity-Technologies/unity-agent-plugin/tree/c2eab5c) | Codex 插件 `unity@unity-agent-plugin` 0.1.12-beta，提交 `c2eab5c`。入口 `unity:using-unity` 索引 38 个专题，其中 `unity-cli` 覆盖命令行。 |
| Unity MCP | 用户级 `unity` 启动命令为 `unity.exe mcp --tool-groups --cli-tools`。安装时已跑通本地编辑器命令。能运行 PowerShell 时优先用 CLI。 |
| Unity Issue Tracker MCP | 用户级 `unity-issue-tracker` 指向 `https://issuetracker-mcp.unity.com/mcp`，用于查询公开问题。 |

Codex 插件入口文件在 `%USERPROFILE%\.codex\plugins\cache\unity-agent-plugin\unity\0.1.12-beta\skills\using-unity\SKILL.md`。用户级配置在 `%USERPROFILE%\.codex\config.toml`，无需向仓库复制配置或凭据。旧会话看不到插件时，新开会话核对工具列表，也可以直接用上述 CLI。

下表是 `unity plugins --format json` 返回的六个已安装组件。全部显示 `resolved`，云服务和商业功能仍有各自的权限要求。

| CLI 组件 | 解析版本 | 用途及限制 |
| --- | --- | --- |
| `plastic` | 11.0.16+10784 | Unity Version Control 客户端，通过 `unity cm` 调用。 |
| `licensingClient` | 1.19.0 | Hub 管理的许可证运行时。 |
| `ugs` | 2.1.0 | Unity Gaming Services 命令行，云端操作取决于项目授权。 |
| `assetlibrary` | 0.1.0-beta.1 | 已获用户同意条款并安装。资产使用范围按对应许可核对。 |
| `ai` | 0.4.0-beta.1 | 安装时账号缺少 Unity AI 订阅。未配置独立 AI MCP。 |
| `transform` | 0.1.0-beta.2 | SDK 已安装，安装时缺少所需商业许可。 |

对应的附加技能为 `unity-assetlibrary`、`unity-ai`、`transform-cli`。本机基础编辑、编译和渲染可独立于后两项付费能力运行。

## Conventions

从 [AGENTS.md](AGENTS.md) 开始，按任务读取 [CONVENTIONS.md](CONVENTIONS.md) 和对应 refs / skills。`.agents/skills/`、`.agents/agents/` 与 `.agents/references/` 是唯一维护位置；MCP 唯一源在 `.agents/mcp.json`，两端配置由 `python tools/sync_agent_config.py --fix` 生成。

修改共用内容后按 [AGENTS.md 的工具与收尾](AGENTS.md#工具与收尾)执行相应的同步与检查。

配置依据：[Kimi Agent Skills](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills.html)、[Agents](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/agents.html)、[MCP](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/mcp.html) 官方文档。Prompt Lab 通过服务端环境变量 `PROMPT_LAB_RUNTIME=kimi|codex` 选择执行器，默认 Kimi；运行记录保存实际执行器，Codex 使用 `workspace-write`。

Codex 配置依据：[项目配置](https://learn.chatgpt.com/docs/config-file/config-basic)、[MCP](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)、[共用 skills 发现](https://learn.chatgpt.com/docs/build-skills)。项目配置仅在受信任的项目中加载；重启会话后核对实际工具。仓库不改写用户级权限、凭据或信任设置。
