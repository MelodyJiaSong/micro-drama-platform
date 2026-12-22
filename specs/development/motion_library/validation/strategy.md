# Validation strategy — motion_library

Run: motion_library-20261129-222738

## Levels chosen

- Acceptance criteria — 验收来源、24 段配额、状态门、真实重建、回导与拼接。
- BDD scenarios — 验证去重、续跑、版本失效、双人/武器等消费者行为。
- Unit tests — 验证 ID、schema、Windows 路径、时间码、状态、CLI 参数和哈希等纯逻辑。
- System / integration tests — 使用真实 Commons、FFmpeg、RGB MoCap 与 Blender 走完边界。
- Performance — 仅采集真实耗时、资源、修复与通过率，不设无依据预算。

UI 与浏览器验证适用于本机动作库：检查三级导航、图谱搜索与切换、图片加载、原册链接及控制台错误；浏览图谱不替代 3D 视觉 QC。安全不作独立等级，但路径越出数据根、外部媒体元数据和进程边界在 unit/system 中验证，越界写为 critical。

## Per-level summary

### Acceptance criteria

- 未实际看画面、未回导或未完成视觉 QC 的动作不得 approved。
- 24 个配额逐项完成或显式阻塞，不能用重复片段凑数。
- 10 秒序列来自当前 approved 动作并逐切点留证据。

### BDD scenarios

- URL/SHA 去重保留溯源，失败与续跑不破坏其他单元。
- 原片/raw 不变，新派生版本令旧 QC 失效。
- 双人共享时空，武器保留独立 props/grips。

### Unit tests

- 严格 schema、未知键拒绝、Windows 根目录约束、稳定 ID 与配额守恒。
- 零基左闭右开区间、状态证据门、CLI 参数数组、来源到产物哈希链。
- 单元测试不冒充真实 GPU、回导或视觉通过。

### System tests

- SYS-01～04 先验证真实下载、画面检查、人工切点、既有候选和官方 dry-run。
- SYS-05～11 验证真实重建、续跑、派生、Blender 回导、双屏与 QC 指纹。
- SYS-12～14 验证 300 帧序列、24 段实测报告和资源/数据保护。
- SYS-15 验证图谱真实下载与续跑、文件 SHA/格式、武谱抽页关联、地区与流派导航及 Chrome 实际浏览；限流失败单独记录，不能计入成功条目。

### Performance

- 最小记录为 clip+attempt+stage，区分排队、worker、人工与缓存复用。
- 记录真实下载/媒体、模型设置、耗时、可取得的资源和失败原因。
- 通过率同时给分子分母；未执行、阻塞和待审不进入通过分子。

## Cross-cutting concerns

- 所有检查绑定 source 哈希、切点、模型/参数、runtime、raw/cleaned/export/preview 和 QC 规则版本。
- 自动 QC 通过不代表视觉通过；未测、阻塞、待审与失败分别报告。
- 写 CLI 与 GUI/setup 不并发，GPU 串行，Automatic 与 Resource Safety 不被验证过程关闭。
- 真实系统验证不可用旧 wuxia 产物替代本轮重建；既有三组只登记候选。
- 本批明确不验收完整浏览器、商业授权、自动武器识别和整片批抓；这些边界与已批准方案一致。

## How runtime validation will use this

- `library_scaffold`：unit + acceptance + BDD，检查目录册、路径、状态与既有候选登记。
- `source_intake`：unit + system + performance，检查真实 API/下载/探测/接触表与人工切点门。
- `reconstruction_export`：acceptance + system + performance，检查官方 dry-run、真实串行重建、raw/派生、FBX 和 Blender 回导。
- `qc_compositing`：acceptance + BDD + system + performance，检查逐条视觉证据、指纹和 300 帧序列。
- 每层发出 validation.started 及 pass/issue；acceptance 或黄金路径失败为 blocker，路径越界为 critical。
- 自动层级完成后仍发 validation.requires_manual_walkthrough；动作与拼接未实际观看不能宣布最终完成。

## Promotion-preservation check

本项目的 user_input、interview、findings、final_specs 与 validation 均无非空 promoted.md，因此当前没有需要逐字保留的 pin；若后续出现，再按对应阶段检查，缺失为 critical。Stage 6 不生成 promotion 检查。
