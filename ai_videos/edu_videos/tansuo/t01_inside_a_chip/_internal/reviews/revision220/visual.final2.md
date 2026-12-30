# v7 中文视频提示词最终复核 2：B3 同步遗漏

- 审稿人：Kimi（独立视觉审稿人，非作者）
- 范围：`prompt_design_only`；只复核 visual.final 的 v7_17 同步遗漏。v7_31 及 B1、B2、B4 均沿用已通过结论，不重开。
- 总结论：**passed；B3 已关闭，总 blockers＝0。**
- 边界：本审只确认当前提示词与叠加／科学合同一致，**不是实片审，不构成实片放行**。

## 1. 最新指纹

| 输入 | 当前 SHA256 |
|---|---|
| `storyboard/science_overlays.json` | `db571dce659a764de4e4e9f762e01dcc36beeece1bba38f9876128d22438a81c` |
| `storyboard/video_prompts/v7/zh/v7_17.txt` | `59218be7e4128d0f753c468d3612de283ae59c0d65191356359e88d2819b6429` |
| `storyboard/video_prompts/v7/zh/v7_31.txt` | `737a31d0c954927a53b094a2f2dd9c81e9b10fbb96340b68cfa192ba7f15ca21` |
| `storyboard/video_prompts/v7/manifest.json` | `4c406deb0bf0d7e8caae9ef4d00f5fe0fb63516252883f7dd4fcdc598855adaf` |
| `storyboard/overlay_plan_v7.json` | `703268bc1a73d85557da134e17cabed52c416260a9263442d47517fec1cab07b` |
| `script.md` | `357dc2d02b880cccf1618f53e88540e0d058c15ecd5bb5ef934f596d8155f809`；与 science 登记值一致 |
| 19 个 R2 修订提示词包 | `66cc138b633ec5464937fbfccad28ec4a4616b25af2d74479329a9fa97329aa2` |

## 2. B3 复核

### v7_17：同步遗漏已修复——passed

当前 `science_overlays.json` 的 `shot_requirements.v7_17` 与 `zh/v7_17.txt:6` 均明确：

> 四个实体开关单元按从左到右的固定槽位排成一列，位序由空间位置而非数字标识。

两处均不再包含“有编号”，并保留凯逐位改变关、开、开、关状态及镜头显示整组的要求。位序现在由固定空间位置表达，不需要生成数字，也不需要另增 l32 文字叠加。visual.final 的唯一剩余问题已消除。

### v7_31：沿用已通过结论

l59 的“输入80 → 本规则输出120（仅暗部）”及真实夜景更多步骤说明已在两份叠加文件中同步；本轮不重开。

## 3. 总结

| 项目 | 结论 |
|---|---|
| B1 | passed，不重开 |
| B2 | passed，不重开 |
| B3 | **passed，已关闭** |
| B4 | passed，不重开 |
| 总 blockers | **0** |
| 总结论 | **passed** |

确定性校验已确认：目标短语同时存在于 prompt 与 science 要求中，两处均无“有编号”，science 的 script 指纹与当前 script 一致，19 个修订提示词包指纹与报告一致。

后续实片仍须验证固定槽位的位序是否可见、80→120 是否准确后期出现且不遮挡，以及实际生成画面和原生表演是否满足要求。

**提示词与叠加设计审通过；实际视频仍须另行审查。**
