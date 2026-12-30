# t32 知识蒸馏 Knowledge Distillation（第 5 季第 3 期，播放 5-3）

[出片检查清单](production_checklist.md)

> 一句话：知识蒸馏，就是让大模型当老师，不只告诉小模型答案，还让它学老师怎样分配对每个答案的把握。

**状态**：v1 完成（2026-11-24）。中英两版均为 1920×1080、30fps、台湾男生 AI 配音、本语言字幕与配乐；主实验由 `scenes/data.py` 真实计算，结果与限制见 `research.md`。

- 正片：[中文 4 分 47.7 秒](final/t32_knowledge_distillation.mp4) · [English 4 分 44.9 秒](final/t32_knowledge_distillation.en.mp4)。
- 验收：三轮台词审、两轮教学／事实／双语审、第二轮成片审及 `reviews/cut_r2_fix/` 定点复核；最终程序检验必改 0，双语完整解码通过，中文 −16.3 LUFS、英文 −16.2 LUFS。媒体指纹见 `reviews/final_media.json`。
- 边界：远程 ASR 不存在，未做逐句转写回听；真人理解测验未做。字幕节奏建议保留在 `reviews/validate.md`。
- 前置：大语言模型（课程表 2-1）；不了解也能从本期的分类例子看懂。
- 下一期：混合专家 MoE（5-4）。
- 学习目标与真人测验：`learning.json`；视觉方案：`design.md`；事实台账：`claims.json`。
