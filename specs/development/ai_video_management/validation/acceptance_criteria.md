# 验收标准 — ai_video_management

## Follow-up 464

1. 从启用取材的剧打开首场，刷新后仍能定位。取景参考可放大，不计入清单、不可审阅。复制的交接单只指向本场，包含起止、批次、缺项与上次意见。
2. 在隔离目录按规范提交一批实录。界面能切换类别、查看原始图片、检索对白并核对页序、播放音视频，逐人显示实得和缺失朝向。缺角度的原因和条件项未发生的原因可查。
3. 提出补采后确认被阻止。新批次替换指定旧件后，原件只读、可追溯、现用顺序不变。整场二次确认后刷新仍留在本场，前场通过前禁止接收下一场。
4. 不完整媒体、越界路径、无依据的跳过、同类重复、过期写入和跨源请求均不能写入。确认期间版本变化须重新核对。登记后文件被改动或丢失时提示异常并撤销有效通过状态。

## Follow-up 465–467

1. 宽窄屏都可按关卡、地点、场景、类别及人物筛选。检索、刷新和回退保持所选场景。带非零起点的原片能准确回看，已收素材的尺寸可查。
2. 中文文件名、含空格路径和已转义的下载地址可取回，查询参数保留。不因下载错误重提原生成请求。
3. 从动作关键帧跳到整段实录，从素材跳到指定试片镜头，再从试片回游戏。对照缺失或错误时原件和登记状态保持不变。
4. 有声试片在切镜、倒拖、换配乐及全屏时显示正确画面与字幕。逐镜批注区分同镜的切出与切回，可定位并导出，不能改动游戏审阅。试片包下载限定为本版本内的 ZIP 文件。未声明试片模式的页面保持原行为。

## Follow-up 468

1. 从已提供试镜的场景打开全部图片并按人缩小范围。单张可放大翻页，同角色与跨角色均可并排比，原试片定妆可作参照。窄屏并排时不溢出页面。
2. 一人改选不影响另一人。重载保留同版意向，复制包括场号及所选编号。确认操作不请求写入游戏库。无清单的场景保持原功能。
3. 错场、越界文件名、重复编号或指纹异常时停用试镜，原批次、审阅和场景版本均应保持不变。

## Follow-up 199

- 工作流覆盖页显示当前源总数、可读数、编号数、历史参考数及问题；可选配置缺失与无法安全读取分开，未核验不显示已覆盖。
- 已存在的共用文档引用若未登记则报告；局部剧输入和研究证据不复制为全局源。新增源不改变已有编号。
- 函数、CLI与环境覆盖入口的静态声明可查，源码不执行，秘密值不曝光；模板与编译实现有入口。
- 系列成员与平铺剧的真实 run 引用都参与核对，历史冻结内容不改写。
- 共用入口由 [AGENTS.md](../../../../AGENTS.md)、[CONVENTIONS.md](../../../../CONVENTIONS.md) 和目录登记的技能正文维护。工作流页面的展示与覆盖核验使用同一份登记。

验收以[应用规格](../final_specs/spec.md)及其引用的共用规则为准。下列写入、归档和清除操作只在隔离测试目录中执行。

## Follow-up 181 — 外部请求审计

- 按[外部服务请求审计](../../../../.agents/references/project/paid_services.md)核对调用、受控入口及可观察范围。
- 每次可观测调用先写日志；写失败时调用次数为零；完整正文可审查，敏感字段不泄露。
- ep、characters、scenes 等归属分别共用 request_log.md；结果与错误关联到同一请求，保留任务 ID 和服务返回的费用。
- UI 能选范围、分页审查与打开原始文件；覆盖写入被拒绝，大于普通 Markdown 上限的日志仍可分页查看。
- 检查不产生付费生成，外部插件与 CLI 内部 HTTP 的覆盖边界有明示。

## 入口、文件与写入边界

首页从 `/api/tree/index` 读取索引。展开剧目或刷新深链接后只请求所属分支及必要子目录。跨剧工作流、剧内导航、教学和临时交付分别按[页面归属](../final_specs/spec.md)验收。左栏高亮唯一，页面切换、退回和冷热启动后选中项一致。原件目录只提供材料，不决定资产入口。

用[当前安全用例](security.md)核对所有写入路由以及静态页面与 API。下列端口对应默认配置。
#### Scenario U3.2 — Origin/Host gate 拒绝 8765 与外域
# 来源 FR: FR-11, FR-28
[automated]

```gherkin
Given 后端运行于 127.0.0.1:8766
When PUT /api/file 头 Origin=http://127.0.0.1:8765 → 返回 403
And PUT /api/file 头 Origin=http://example.com → 返回 403
And PUT /api/file 缺失 Origin 头 → 返回 403
And PUT /api/file 头 Origin=http://localhost:8766 → 返回 200/409（视 mtime 而定，不为 403）
And PUT /api/file 头 Origin=http://127.0.0.1:8766 → 返回 200/409（视 mtime 而定）
```

#### Scenario U3.3 — Origin gate 双形态测试（pre-rewrite + post-rewrite + 真实代理）
# 来源 FR: FR-6, FR-11
[automated]

```gherkin
Given Vite dev server 在 5174 上把 Origin 改写为 8766 后转发到后端
When 直发后端 + Origin=http://127.0.0.1:5174 → 返回 403 (pre-rewrite shape)
When 直发后端 + Origin=http://127.0.0.1:8766 → 返回 200/409 (post-rewrite shape)
When 经 5174 代理 + 浏览器侧 Origin=http://127.0.0.1:5174 → 返回 200/409（真实链路）
```
分别记录直连和经过开发代理的结果。

#### Scenario U3.4 — 路径遍历探针全部塌缩为 404
# 来源 FR: FR-12
[automated]

```gherkin
Given 后端运行
When GET /api/file?path=../AGENTS.md
And GET /api/file?path=ai_videos/..%2Fsecrets.txt
And GET /api/file?path=ai_videos\xx\NUL
And GET /api/file?path=ai_videos/foo.md\
And GET /api/file?path=PROGRA~1/x.md   # 8.3 短名
Then 全部返回 404，body 不得透露 "exists" / "outside tree" 等区分性文案
And 指向 symlink / Windows junction 的路径 → 返回 404（不读取目标）
```

#### Scenario U3.5 — 扩展名白名单 + 图片不可写
# 来源 FR: FR-13, FR-28
[automated]

```gherkin
When GET /api/file 请求未允许的扩展名时拒绝读取，不返回文件正文
And GET /api/file?path=ai_videos/x.png → 返回 200 与可还原的 base64 数据
And PUT /api/file body.path=ai_videos/x.png → 返回 400
And PUT /api/file body.path=ai_videos/x.md (合法 mtime) → 返回 200
```

#### Scenario U3.6 — 1 MiB 上限 + If-Unmodified-Since 并发
# 来源 FR: FR-14, FR-15, FR-27, FR-29
[automated]

```gherkin
When PUT /api/file 写入 600 KiB 的合法 UTF-8 正文时返回 200，按 FR-14 检查大小提示
When PUT /api/file body 大小 = 1.5 MiB → 返回 413
When PUT /api/file 修改已有文件时缺失 If-Unmodified-Since → 返回 400
When PUT /api/file 提供过期 mtime → 返回 409
When PUT /api/file 成功 → 响应 body 含 mtime 浮点；磁盘上写入是 "tmp + rename" 原子（验证：写入期间无半文件）
```

#### Scenario U3.7 — CSP 头 + markdown sanitization
# 来源 FR: FR-16, FR-17
[automated]

```gherkin
When 任意 GET 响应
Then 返回的 Content-Security-Policy 与 libs/common/origin.py 声明一致

Given GET /api/file 返回的 markdown 含 "<script>alert(1)</script>" 与 'href="javascript:alert(1)"'
When 前端 MarkdownView 渲染
Then DOM 中无 <script> 节点；href 被 rehype-sanitize 默认 schema 剥离
```

## 媒体与回收站

- 启动应用后文件与媒体接口按公开范围读取。预览要验证实际内容、类型、范围请求及无法读取时的提示。静态包、入口与分块必须一致，刷新深链接可直接进入对应页面。
- `POST /api/rename-media` 只处理指定剧，保留原件语义名、受保护的路径和跨剧引用。用临时目录核对成功、跳过和冲突项。
- `POST /api/import-from-downloads` 按剧内 `2_世界观人设/`、系列 `_series/` 和登记归属验证。用相邻编号验证完整 `productionKey`。无登记、重号、键不全、目标不明和同名冲突都不覆盖原件。导入本身不切换导航。
- 按 FR-94 验证回收站的选中删除和全部清空。两种操作均须独立确认并精确输入 `DELETE`。取消或输入错误时不提交，处理中不可重复提交。选中项逐个调用 `POST /api/hard-delete-media`，仅限回收站内合法媒体，逐项呈现失败并刷新。清空前明示范围含文档和子目录，调用 `POST /api/purge-deleted` 后显示删除数量。越界、链接和伪造路径必须失败。
#### Scenario U3.13 — `POST /api/archive-media` + `POST /api/unarchive-media`（follow-up 008）
# 来源 FR: FR-9c, FR-9d
[automated]

```gherkin
Given fixture media file at `ai_videos/{tmp_drama}/x/foo.mp4`（archive/ 不存在）
When POST /api/archive-media with body {path: "ai_videos/{tmp_drama}/x/foo.mp4"}
Then 响应 200 + body = {from: "ai_videos/{tmp_drama}/x/foo.mp4", to: "ai_videos/{tmp_drama}/x/archive/foo.mp4"}
And 磁盘上 archive/ 已被 mkdir + 文件已 rename 进去
When 二次 POST /api/archive-media 对已 archive 的同一 path → 404 not_found（源已不存在）
When POST /api/archive-media 对 path 已在 archive/ 内 → 400 already_archived
When POST /api/archive-media 对 .md 文件 → 400 extension_not_allowed
When POST /api/archive-media 对 archive/foo.mp4 已存在的 target → 409 target_exists
When POST /api/unarchive-media with body {path: "ai_videos/{tmp_drama}/x/archive/foo.mp4"}
Then 响应 200 + body = {from: "...archive/foo.mp4", to: ".../foo.mp4"}
And 磁盘上 archive/ 已被 rmdir（空了）+ foo.mp4 已 rename 回 parent
When POST /api/unarchive-media 对非 archive/ 内文件 → 400 not_in_archive
When 非 POST → 405
And 两个端点均经过 Origin/Host gate（foreign Origin → 403，与 PUT /api/file 一致）
```

## 六模块与分集

- 验收[六模块与逐镜数据](../final_specs/spec.md#episode-workflow)。调研、资产分别可达。入口不依据剧名、是否开启游戏取材、工作流标识或审看资料判断资产布局。缺项、受损和过时状态分别提示。
- 故事稿确认检查版本和上游状态。保存只修改本次授权的故事内容，并发冲突返回 409。影视改编和正式输入按场镜登记及逐镜选包读取，切换同号镜头不串场。缺件或摘要失配时不得推断另一个输入。
- 故事板、单镜输入和剪辑按集定位。正式输入与审看材料分开。缺少规定的审批时不得提交生成。视频清单、整集音频预览、人工剪辑批准和独立审稿仍按[共用约定](../../../../CONVENTIONS.md)验证。验收时不发起真实生成。
- 教学期有 `storyboard/storyboard.json` 时可从知识点进入故事板。缺稿时不生成空入口。
- 世界规则在调研资料中。故事正文、状态变化和支持文档按所属集查看。验证人工核对的范围，不能把页面可读记成自动合并状态。
- 复用引用只投影所属剧 `_internal/asset_links.json` 的有效登记。物理同名记录不参与解析，失效登记可定位。冻结的创作记录可回看，关联到当时的输入和证据，切换、刷新、比较时不串记录，不覆盖原快照。
## 全局影视改编知识（follow-up 191）

- 侧栏及全局工作流影视改编卡可打开 `/workflow/filming`；刷新深链接仍可读取同一知识页，且不要求选择剧/EP。
- 正文来自共用参考源，含三类功能、七种景别及定义/信息边界/使用边界/统一比较维度，无视频时间轴；定性趋势不伪装成量化实测或新增QC。
- GFM表格完整显示，窄屏可横向滚动；来源链接可打开，页面只读。构建不增加参考库通用API或文件写入。
- 验证：前端构建、生产/开发两种模式的入口与深链接检查、表格溢出检查、共用引用及skill入口一致性检查。

## 全局制作设置（follow-up194）

- 两类工作流下的模块、设置和来源由[共用目录](../../../../.agents/references/project/workflow_catalog.json)决定。可查源的作用域、状态及 SHA256，受控发现新源，核对未登记及不可读项。
- 仓库级和用户级 Kimi、Codex 设置仅脱敏展示，不执行配置，不读取凭据库和私人记忆。非法 `source_id`、越界、链接与超限读取均拒绝。目录失败说明未核验，六个制作模块仍可进入。
- 运行 `test_global_workflow.py`、前端对应测试及构建，在生产和开发入口核对真实目录、直接访问与折叠展开。
# Follow-up195：场次、背景与镜头 key

- 魔兽世界环境资产为 background，实际集分镜为 scenes；导航按集/场/镜定位且只读。
- 编译第一行含完整 ep1_s1_st1，生成目录与导入目标一致；ep1/ep10、s1/s10、st1/st10 不串镜。
- 不完整、未知、重复 key 不移动下载文件；背景/人物参考 key 不改变完整镜头 key 的优先级。
- 调序不重编号，拼接遵循编译顺序；自动首帧接续不跨场。
- 资产数量、媒体 SHA256、历史故事与 run 保持一致；空分镜仍为空，不新增故事审批。

## 全局设置分类与稳定编号（follow-up 198）

核对两类 → 模块或设置组 → 登记源的层级、唯一高亮、深链刷新、真实编号和历史输入的只读关联。新发现项追加编号，标题更名不变号，拒绝重复编号。编号连续性按目录工具核验。

## 故事内容与执行分类（follow-up 200）

- 工作流目录中故事创作的内容、执行和关联材料按登记来源展示。标题、编号、正文和章节跳转与原件一致。直接链接、返回和刷新只高亮当前项。
- 目录或文件树失败明确提示。来源缺失不能替换成其他文章。窄屏表格在内容区滚动。


## Follow-up 298 — 图片链接冷启动回归

- 延迟 `/api/tree/index` 或所属剧分支的响应。阅读器已加载的中文相对图片链接仍可点击，显示可解码的正确图片。
- 导航清单返回后，确实缺失的链接仍标断链；不取消路径边界与后端文件检查。
- Dota基地页到资产卡、三视图、全景、平面图、来源记录及下载按实际操作验收；仅返回HTTP200不足以证明图片或链接可用。


### follow-up 299 — 地图分区与机位

- 导航留在原管理站，层级与地图选择同步，支持区域深链接和资产搜索。
- 地图、生成图与资产卡可打开，原图下载内容一致；缺图不显示下载链接。
- 清单拒绝重复编号、未知父区、越界位置与越出资产库的路径。
- 原版86处实例无漏项，分区推定不冒充官方边界，新增图绑定当前SHA审查。


进入/切换所有区域后选中俯视；选择原图后切区域及浏览器后退仍重置俯视。所有区域原图可读、下载SHA与本地一致，来源可打开，切每种机位保留对照；清单拒绝非法裁切/路径。原版版本和覆盖范围可见，移动端无横向溢出。
## 地图通行研究验收增量 · follow-up 308

- 整图及16区均显示同坐标左右研究图，6图层开关联动，图像与带图例下载可访问。
- 默认俯视和全部机位原图对照保留；切区域、机位不重复生成导航面板。
- 格心世界坐标保持北上东右；直线路段检查命中细障碍、树木、待核占地与边界，覆盖端点及余量。
- 未命中阻挡仅表述为静态未发现，不表示实机可行；所有电影机位明确未配准。
- 每区具有约束文件，候选图有实际审查及SHA；失败图不可成为路线母图。

## 商店货单验收增量 · follow-up 316
- 有货单的剧在地图资产页显示入口；没有货单的剧不显示。
- 出售方件数与 JSON 一致；物品「哪些出售方卖它」与各出售方货单一致；深链接 `?seller=` / `?item=` 恢复选择。
- 图片经现有媒体 API 返回；剧目录外或缺失的路径置空，不产生无效链接。

## 全剧统一资产导航（FR-111，follow-up 711）

- 直接打开、刷新、展开剧集或从管理页进入时，已登记、未登记、非游戏剧及系列成员均只有一个资产入口。空目录、未登记的原图和历史系列配置不得生成另一套入口。
- 同一角色的造型版本分列。角色或包编号错误要明确提示，缺件和未验收状态可见。审看卡含合法的下划线、中文、点号时可读，损坏一张卡、整份资料损坏或加载期间都不得切换资产布局。
- 逐地点核对全部实例、房间和机位。单实例保留实例层，切换实例时高亮唯一且工程归属不变，只有该实例主页可下载其已核验的工程和布局。拒绝错剧、错实例、失效摘要。
- 仅展示当前登记模型，目录式旧页面及相应列表接口不可用。原始文件、制作记录和公共资产原型保持可读。
