---
worker_id: researcher-02-engine-workflow
stage: 3
role: researcher
angle: engine-workflow
status: complete
blockers: []
confidence: high
---

## What this angle covers

核实 RGB MoCap 能否作为可续跑动作库的重建、修正与导出引擎，以及模型选择、输入和 CLI 自动化边界。依据本地 `C:/workspace/toyxyz_RGBMocap/` 的 AGENTS、模型指南、CLI/资源文档，并对照[官方 README](https://github.com/toyxyz/toyxyz_RGBMocap)、[官方模型指南](https://github.com/toyxyz/toyxyz_RGBMocap/blob/main/docs/models/README.md)与[官方 CLI 文档](https://github.com/toyxyz/toyxyz_RGBMocap/blob/main/docs/CLI.md)。本次只读，未安装或推理。

## Key findings

- **模型分工**：普通单人默认先试 ExMR（SMPL-X，含手指，通常较快且质量好）；可接受更慢处理、追求整体质量时再试 FlowHMR（SMPL-H，含手指）。翻腾等非常姿态可用 GVHMR 对照，项目主观测试中它有时更擅长后空翻，但整体较不稳定，不能当成基准排名。双人若重视相对位置和交互，优先评估联合重建的 PromptHMR；其整体动作质量在项目主观测试中低于 ExMR，且无手指跟踪。若手指重要，可用 ExMR/FlowHMR 经 Find person 分别重建，但相对 placement 需另审。
- **输入与帧率**：文档化推理面向 64 位 Windows、兼容 NVIDIA GPU 与 OpenGL 4.3。全身流程使用 30 fps 工作片段且保留源视频；低于 30 fps 可启用 RIFE 4.9 插帧，30 fps 及以上仍走标准转换。切换 RIFE 后，ExMR/FlowHMR/GVHMR 必须重新 Find person，检测与动作缓存也随新工作片段分开。FlowHMR 每 take 上限 5,000 帧；PromptHMR 为 4–1,800 帧、最多八人。
- **人物与修正**：不执行 Find person 时，三种基础模型自动跟踪一人，重叠时可能换身份；多人应显式选择，SAM 3.1 可选但增加显存。接触修正默认开启脚部、关闭手部，可手编支撑区间；`contacts set` 使用零基、末帧排除范围，之后必须 `correct`。修正复用推理结果并保留原始动作，不等于修复错误身份、相机或缺失视觉证据。
- **导出与续跑**：已保存 take 可导 FBX、BVH 或便携 Blender 包；多 take 的 FBX/BVH 分文件，Blender 可 `--combined` 共用时间线，且必须写入新目录。`batch` 接收 v1 JSON 参数数组，任务顺序执行，默认首错停止，`--keep-going` 才继续；依赖导出可延后，`--dry-run` 可先核对计划。取消后只能依据已有 worker receipts 复用完成阶段。
- **锁与资源**：写操作与桌面、安装 setup 共用锁，同一安装运行写 CLI 前应关闭 GUI，一个 workspace 只用一个安装写入。默认 Automatic 按操作选择低显存路径并支持一次 OOM 回退；Low Memory 主要省 VRAM，可能更慢且增加 RAM。Resource Safety 默认开启低 RAM/commit 停止及显存分配上限，关闭也不会取消自适应批处理、真实 OOM 处理和停滞保护。
- **现有试验定位**：`projects/wuxia_demo_unarmed/`、`wuxia_demo_weapons/`、`wuxia_demo_weng_chun/` 的 `project.json` 均显示 `active_model: exmr`；`outputs/wuxia_mocap/` 存在 MP4、Blend、BVH/网格等产物。它们只证明有候选数据，未在本次重跑、逐镜头质检或动作入库验收，不能视为正式可复用动作。

## Implications for the spec

动作库规格应采用“源视频/裁剪与 RIFE 配方 → 人物发现 → 指定模型重建 → 接触修正 → 预览审查 → 导出 → 入库”的状态机；每步保存项目、take、receipt、设置与输出指纹。默认串行、失败即停，已完成产物保留；候选与验收通过状态分离，双人交互和翻腾必须设人工复核门。

## Open questions or not researched

未运行真实 CLI、安装、推理或 Blender 回导，故本机吞吐、长片容量、现有武侠产物视觉质量和导出数值完整性仍未验证；模型优劣仅引用项目主观观察，需用目标 footage 做小规模对照。
