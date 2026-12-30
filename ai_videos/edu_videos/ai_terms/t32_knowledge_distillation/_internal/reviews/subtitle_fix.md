# 中文字幕局部修订

- 问题：`edu_review.py validate --lang zh` 报 l04 一屏 23 字，超过 22 字硬上限。
- 处理：仅把显示文本从 `knowledge distillation` 缩为 `distillation`；讲稿用 `{显示|念法}`，实际口播文本不变，不重生成配音。
- 影响范围：仅 `s0` 重渲与中文整片重合成。英文版、其他中文场景、时间轴、事实和独立内容审查均不受影响。
- 清单：修改后重新 bind 并逐项 complete，硬闸门重新通过。
