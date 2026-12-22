# t32 cut_r2 · 片尾 FAIL 项独立复检

你是独立美术审稿人。只复核 visual_outro.md 的 l47 FAIL 与原有 l48 预告，不重开其他审查。

工作目录：C:/workspace/micro-drama-platform
只读：reviews/cut_r2_fix/reports/visual_outro.md，以及用 ReadMediaFile 实看当前网页渲染器输出的以下 1920×1080 帧：
- renders/web_check/s6_l45.png、s6_l46.png、s6_l47.png、s6_l48.png
- renders/en/web_check/s6_l45.png、s6_l46.png、s6_l47.png、s6_l48.png
以上相对 edu_videos/ai_terms/t32_knowledge_distillation。可读取 scenes/web/s6.html 核对触发逻辑。

验收：l47 旧主行必须已经退出，不再同时保留“不只学标准答案 / Learn every option's score”；双语只呈现师生条件标题和副行“条件不合适，蒸馏可能更差 / Poor settings can hurt”。l48 只保留混合专家预告。l45 核心结论应成为主标题。检查所有指定帧的完整性、裁切、重叠、安全区和旧内容残留。静帧通过不声称动态或音频听感通过。

输出 reviews/cut_r2_fix/reports/visual_outro_recheck.md（相对本期目录），第一行 verdict: PASS 或 verdict: FAIL，逐项给证据。这是你唯一可写的文件。
