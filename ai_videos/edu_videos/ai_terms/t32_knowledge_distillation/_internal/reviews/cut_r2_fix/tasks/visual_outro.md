# t32 cut_r2 修订 · 独立片尾实际视频帧复核

你是独立美术审稿人，只复核 cut_r2 的 l47 必改与 l48 预告收口，不重开其他画面审查。

工作目录：C:/workspace/micro-drama-platform
先读 edu_videos/ai_terms/t32_knowledge_distillation/reviews/cut_r2/reports/art.md 的 l47 必改项，再用 ReadMediaFile 实看四张从当前实际渲染 mp4 抽取的 1920×1080 帧：
- edu_videos/ai_terms/t32_knowledge_distillation/reviews/cut_r2_fix/frames/zh_s6_l47.png
- edu_videos/ai_terms/t32_knowledge_distillation/reviews/cut_r2_fix/frames/zh_s6_l48.png
- edu_videos/ai_terms/t32_knowledge_distillation/reviews/cut_r2_fix/frames/en_s6_l47.png
- edu_videos/ai_terms/t32_knowledge_distillation/reviews/cut_r2_fix/frames/en_s6_l48.png

验收：l47 双语必须出现“老师可靠吗？学生接得住？” / “Reliable teacher? Capable student?”；l48 预告只保留混合专家 / Mixture of experts，不再残留无来源的“常见做法/只请几个专家”断言。文字必须完整、不裁切、不重叠、不出安全区，层级清楚。静帧通过不声称动态或音频听感通过。

输出 edu_videos/ai_terms/t32_knowledge_distillation/reviews/cut_r2_fix/reports/visual_outro.md，第一行 verdict: PASS 或 verdict: FAIL，给逐项证据。这是你唯一可写的文件。
