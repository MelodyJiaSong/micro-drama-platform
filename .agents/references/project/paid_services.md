# 外部服务调用与请求留痕

制作仓库只做编排和审计。[媒体生成服务](media_generation_service.md)管理模型、供应商、凭据和服务端任务。提交前按实际可用的服务目录核对能力与授权，历史计费和型号示例不能决定本次参数。

## 必须执行的调用契约

全局适用范围由根目录 `AGENTS.md` / `CONVENTIONS.md` § 外部服务请求审计（全局必经）规定：Kimi / Codex 主代理与子任务共用；所有新旧剧、季、集、共享资产、续跑、局部修复、独立 skill 和手工调用均适用；后续接入收费服务也先接同一记录入口。本文只维护服务细节、日志字段与分组。

1. 每次调用前读本页，确定服务、操作、剧/集/资产归属、完整请求、参考文件及输出位置。
2. 所有仓库调用经 `tools/service_request.py` 的 `RequestLog`：先追加 request 事件并落盘，再调用服务；日志不能写就停止。结果或异常另追加同 request_id 的事件，不覆盖历史。
3. 正文保留完整 prompt / 台词 / 脚本 / JSON 参数、CLI argv、模型、比例、分辨率、时长、参考顺序、时间、目标路径、PID、超时及请求指纹。文件记录路径、大小、SHA256；base64 记录解码后的大小和 SHA256，不复制媒体本体。
4. API key、Bearer、cookie、secret、签名 URL 的鉴权参数脱敏。不要把凭据写进 prompt / 脚本 / CLI 参数。结果保留服务任务 ID、状态及原样返回的费用字段；没有费用字段即未知，不能把估算当实扣。
5. 超时或结果未知时保留原请求号，核对服务审计、任务、产物与回执。查询、下载和恢复均要留痕。新视频请求包括重试，每次都要重新展示清单并取得本批授权。图片和声音在确认没有产物、有效回执或运行中任务后按共用约定处理。
6. 通过 `/request-logs` 按归属查看完整事件。所有视频生成另走[视频清单与逐批出片授权](media_generation_service.md#视频生成清单)，用户可在本次对话明确下令「出片」或本人点击，禁止代点或绕过清单。图片和声音照常自动处理，仍先写请求日志。保留整集听审与剪辑批准。
7. 外部 MCP/另一份安装插件/用户直接终端命令不能被本仓库自动拦截。代理必须走下面的记录入口；未接入的第三方入口需先接入，不能直接调用后声称已记录。历史请求不补造。

## 商业用途（全局必经）

本仓库的影片用于商业发行。条款不允许商业用途的工具、功能或套餐档，一律不用；条款写得不明确的，取得书面确认或核实原文之前不用于成片，由用户决定。新接入任何 AI 工具，先核条款再登记。**本地模型只用完全开源的**（用户 2026-10-19）：代码与权重都是 OSI 认可的开源许可证（如 MIT、Apache-2.0），商用没有收入门槛、不用登记、不另附使用限制；带收入门槛、须登记或另有使用政策的「社区许可」一律不用。核查日 2026-10-09，依据官方条款原文；不是法律意见，正式发行前建议书面确认或律师审阅。证据见 `.audit/adhoc_agents/2026-10-09/commercial-use-terms/README.md`。

| 工具 / 功能 | 结论 | 条件或原因 |
|---|---|---|
| Dreamina 国际版：视频（Seedance）；图片（Seedream）2026-10-17 起不用（follow-up 270） | **保留（用户决定，2026-10-09）** | 条款不明确：美国版（2026-01-22）写产出归用户，但也写不得把服务「或其中内容」用于商业，且没有条款写付费档即可商用；用户知情后决定继续使用 |
| 即梦（国内版） | **保留（用户决定，2026-10-09）** | 协议原文未能取得；同上 |
| ElevenLabs 图像（第三方模型） | 有条件 | 另受所选底层模型条款约束；ElevenLabs 对图像与视频产出不提供侵权赔偿 |
| OpenAI 图像（API 与内置工具，含 Codex CLI 内置出图） | 有条件 | 产出归使用者，可商用；未经明确同意不得生成真人肖像；个人版无侵权赔偿，API 的赔偿对修改、合成后的产出可能不适用 |
| media_generation_service 声音生成 | 由服务内部核对 | 制作仓库不维护声音后端、模型与条款细节；未经服务确认的能力不进成片。Eleven Music 回退须 Enterprise 合同明确覆盖 film/TV；自助方案不用 |
| TripoSR 本地（单图转 3D，带顶点色网格；`tools/local_3d.py`，代码 `.cache/src/TripoSR`，权重 `.cache/models/triposr/` + DINO 只取 config `.cache/models/dino-vitb16/`，环境 `.cache/venvs/triposr/`，2026-11-06，zhenshi_chidu follow-up 002） | 允许 | 代码与权重 MIT（github.com/VAST-AI-Research/TripoSR README、HF stabilityai/TripoSR license tag）；DINO config Apache-2.0；依赖 rembg 代码 MIT（**去背景模型锁定 `isnet-general-use`，Apache-2.0，放 `.cache/models/rembg/` 校验 sha256；rembg 2.0.87 起默认模型 bria-rmbg = BRIA RMBG 2.0，HF 许可标 other：开放权重仅限非商用、商用须与 BRIA 另签协议，禁用**，2026-11-07 实测发现）、xatlas MIT、trimesh MIT、transformers Apache-2.0；原依赖 torchmcubes（MPL-2.0）本机编译不了，换 scikit-image（BSD-3）。训练数据来源（Objaverse 子集）各条许可不一 ⚠️。本地运行不收费、不走请求日志，生成记录写在产物旁的 `.json`；参考图若由收费服务生成，照常在其归属记请求日志。**TRELLIS / TRELLIS.2 不用**：依赖 diffoctreerast、nvdiffrast、nvdiffrec，均为非商用许可（证据见 `ai_videos/zhenshi_chidu/0_research/toolchain_licenses.md`） |
| Hyper3D / Rodin | 有条件（Creator 档及以上） | 免费档不可 |
| CapCut / 剪映（官方 ChatGPT·Codex 插件与 MCP、编辑器内素材，及 VectCutAPI 等社区草稿工具） | **不用**（2026-11-08，follow-up 351、352） | 条款：公司内容（模板、字体、音效、特效、滤镜、贴纸、文字模板、动画等）能否商用「因产品而异」，只有 Pippit 明确允许；Commercial sounds 只许发到 CapCut、TikTok；商用与非商用素材混用即整片只限非商用；AI 产出未写明可商用；禁止自动化脚本与逆向工程。国际版条款没有把剪辑服务本身限于非商用（韩国条款与 iOS 安装许可写「个人使用」除外），**只用自备素材、只让它剪**在条款上不被禁止，但上传的素材要授予 CapCut 永久、可再授权的许可，并视为非机密；字幕默认字体也是公司内容。插件调用须在 Codex 里先写请求日志，入口 `tools/mcp_request_log.py`（MCP 宿主调用的两段式日志，follow-up 354）。**唯一例外**：chuanyue_yiri EP01 s3 剪辑盲测，只上传三条自备素材、禁用全部公司内容，成片经 `tools/edit_blind_test.py check` 机检（chuanyue_yiri follow-up 039，测试目录 `ai_videos/chuanyue_yiri/episodes/ep01/scenes/s3/edit/blind_capcut/`）。证据见 `.audit/adhoc_agents/2026-11-08/capcut-mcp/` |
| 可灵 Kling | **不用（演员库直连出图功能已删除）** | 未经书面许可不得商用，并要求在产出上标注其品牌；手动用可灵出图同样不行 |

有条件的工具：调用前确认账户确实在允许的套餐档。所有工具都不保证产出可获版权，且多数要求使用者自负侵权责任。

## 日志归属

`_internal/request_log.md` 在首个请求时创建，目录本身是唯一分组依据。没有归属就禁止调用。制作请求日志保留本机并加入 Git 忽略，管理站仍可分页查看。

| 请求目标 | 唯一日志位置 |
|---|---|
| `…/episodes/epNN/scenes/sN/shots/stN/…`、该集配音/后期 | `…/episodes/epNN/_internal/request_log.md` |
| 本剧所有人物、服装变体、建立视频、人物声样 | `…/characters/_internal/request_log.md` |
| 本剧所有环境资产、plate、环境三维资产 | `…/background/_internal/request_log.md` |
| 道具、装备、声音、音乐、技能 | 各自 `props/`、`equipment/`、`voices/`、`music/`、`skills/` 根的 `_internal/request_log.md` |
| 系列共用资产 | `_series/{characters,background,props,…}/_internal/request_log.md`，不复制到成员剧 |
| 音乐库或无资产分类的账户查询 | 对应库/所属剧根的 `_internal/request_log.md` |
| 独立软件服务（不伪造剧归属） | 仓库 `.audit/service_requests/<服务名>/request_log.md`；`RequestLog` 接受该专用根，现有制作 UI 的剧日志列表不展示此位置 |

例：`ai_videos/shengji_zhilu/2_世界观人设/characters/_internal/request_log.md` 与 `ai_videos/shengji_zhilu/episodes/ep01/_internal/request_log.md`。

## 统一入口

| 任务 | 审计与边界 |
|---|---|
| 视频 | 按[视频生成清单](media_generation_service.md#视频生成清单)逐批核对。已提交的任务只按原 ID 查询、补收或恢复 |
| 图片 | [Codex 出图](../../skills/codex-imagegen/SKILL.md)通过 `tools/codex_image.py` 按 `--out` 归属先记完整请求与参考，再经 HTTP 调用媒体服务。`tools/image_engine.py` 的默认与 `auto` 只选 Codex。ElevenLabs 图片需用户明确允许，禁止即梦出图和失败换引擎。环境资产另须满足 Codex 原图溯源 |
| 声音 | 按[声音服务](media_generation_service.md#所有声音生成的唯一知识入口)处理。服务端能力缺失如实记录，禁止制作侧自行补模型 |
| 即梦其他能力 | 见[非声音边界](jimeng_api.md)。不得恢复文字 Agent、使用图片生成或绕过本批视频授权 |
| 三维 | `tools/hyper3d_fetch.py` 通过媒体服务按输出路径核对归属和审计，记录原件、任务与实际费用。归一化尺寸仍须换算与实测 |

图像模型要求指定“最新”时先核对服务和官方说明。无法观察实际型号就不声称已核实。对外服务审计不能代替来源许可、画面验收或发布授权。
