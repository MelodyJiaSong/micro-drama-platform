# v7 中文视频提示词最终复核：B3

- 审稿人：Kimi（独立视觉审稿人，非作者）
- 范围：`prompt_design_only`；只复核 visual.prompts.r2 仅剩的 B3，**B1、B2、B4 按已通过处理，不重开**。
- 总结论：**failed；B3 尚未完全关闭，总 blockers＝1。** v7_31 已修复，v7_17 的生成提示词已修复，但 `science_overlays.json` 仍保留旧的“有编号”要求。
- 边界：本审只核对当前提示词与叠加合同，**不是实片审，不证明生成画面或后期文字已经兑现**。

## 1. 最新指纹

| 输入 | 当前 SHA256 |
|---|---|
| `storyboard/video_prompts/v7/manifest.json` | `4c406deb0bf0d7e8caae9ef4d00f5fe0fb63516252883f7dd4fcdc598855adaf` |
| `storyboard/video_prompts/v7/zh/v7_17.txt` | `59218be7e4128d0f753c468d3612de283ae59c0d65191356359e88d2819b6429` |
| `storyboard/video_prompts/v7/zh/v7_31.txt` | `737a31d0c954927a53b094a2f2dd9c81e9b10fbb96340b68cfa192ba7f15ca21` |
| `storyboard/overlay_plan_v7.json` | `703268bc1a73d85557da134e17cabed52c416260a9263442d47517fec1cab07b` |
| `storyboard/science_overlays.json` | `26e7e74f985dc1ab5d3f9e6c3411cb4bc521522be18d5b1a822bd5019eccb85c` |
| `script.md` | `357dc2d02b880cccf1618f53e88540e0d058c15ecd5bb5ef934f596d8155f809`；与 science 登记值一致 |
| 19 个 R2 修订提示词包 | `66cc138b633ec5464937fbfccad28ec4a4616b25af2d74479329a9fa97329aa2` |

19 镜包算法沿用前审：按 manifest 顺序筛选 R2 条目，连接 `shot + NUL + 文件SHA256 + NUL + manifest内路径 + LF` 后取 SHA256。

## 2. B3 逐项复核

### v7_17：提示词已修复，但 science 旧要求未同步——**未通过**

当前 `zh/v7_17.txt:6` 已明确：

> 四个实体开关单元按从左到右的固定槽位排成一列，位序由空间位置而非数字标识。

该提示词已不含“有编号”，位序不再依赖生成数字，原先要求编号叠加的问题可按最低修法关闭。

但当前 `science_overlays.json` 的 `shot_requirements.v7_17` 仍写：

> 四个有编号的实体开关单元按固定顺序排成一列……

science 文件没有“固定槽位”或“位序由空间位置而非数字标识”，仍与生成端禁数字及新提示词冲突。由于本轮明确要求同时读取并核对 science 文件，不能把这条旧合同当作不存在。

**最低修法：**只需把 `science_overlays.json` 的 `shot_requirements.v7_17` 同步为当前提示词的“从左到右固定槽位、位序由空间位置而非数字标识”表述，删除“有编号”。无需新增 l32 文字叠加，也不需重开 B1 的空间动作审查。

### v7_31：80→120 数值及仅暗部说明已同步——**通过**

- `overlay_plan_v7.json` 的 l59 已写“输入80 → 本规则输出120（仅暗部）｜真实夜景处理还有更多步骤”，锚定同一暗照片下方，l59 开始、l60 结束，位置不遮数字变化和照片区域。
- `science_overlays.json` 的 l59 中英文均包含输入 80、输出 120、仅暗部及真实夜景更多步骤。
- 两份文件与 `zh/v7_31.txt` 的单暗部、其他区域不变事件一致；生成端继续禁字，数值由后期交付，原先“只看变亮、看不到数值”的缺口已关闭。

## 3. 总结

| 项目 | 结论 |
|---|---|
| B1 | passed，按前轮结果，不重开 |
| B2 | passed，按前轮结果，不重开 |
| B3 | **failed：v7_31 已修，v7_17 尚差 science 旧句同步** |
| B4 | passed，按前轮结果，不重开 |
| 总 blockers | **1** |
| 总结论 | **failed** |

同步 v7_17 的 science shot requirement 后即可复审关闭 B3。实片仍须另验位序是否由画面可辨、80→120 是否准确后期出现且不遮挡，以及其他生成质量与原生表演要求。

**本报告只是提示词与叠加设计复核，不构成实片放行。**
