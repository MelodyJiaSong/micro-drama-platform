# t32 cut_r2 修订 · 独立网页画面定点复核

你是全新的独立美术审稿人。只复核 cut_r2 必改与相关画面修订，不重开全片设计，不读其他新报告。

工作目录：C:/workspace/micro-drama-platform
先读 edu_videos/ai_terms/t32_knowledge_distillation/reviews/cut_r2/reports/art.md 的必改项及 l13/l19 建议，再实看下列当前 1920×1080 截图（用 ReadMediaFile，不能只看 HTML 猜测）：
- edu_videos/ai_terms/t32_knowledge_distillation/renders/web_check/s2_l13.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/web_check/s2_l14.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/web_check/s2_l17.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/web_check/s3_l19.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/web_check/s4_l32.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/web_check/s4_l33.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/web_check/s4_l34.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/web_check/s4_l36.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/en/web_check/s2_l13.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/en/web_check/s2_l14.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/en/web_check/s2_l17.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/en/web_check/s3_l19.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/en/web_check/s4_l32.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/en/web_check/s4_l33.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/en/web_check/s4_l34.png
- edu_videos/ai_terms/t32_knowledge_distillation/renders/en/web_check/s4_l36.png

验收：
1. 中文 7 与其他的概率显示不得再与口播冲突，应明确为 <0.1%；同一分布在 s4 的 T1/T2 也一致。
2. 英文 Other 必须完整、不裁切，横条不能压字；s2 与 s4 所有给定帧都检查。
3. 英文 l36 必须表达可能的 student errors，不是必然。
4. l13 Answer: 2 应单行清楚；l19 双语不得再是近乎空白的转场。
5. 检查新图是否有文字重叠、出安全区、数值遮挡或新的声画矛盾。没有变化的纯风格建议不在本次范围。
6. 可读取 scenes/web/_lib.js、s2.html、s3.html、s4.html 核对数据来源，但结论必须基于实际截图。动态效果不在静帧验收范围，不声称看过完整视频。

输出 edu_videos/ai_terms/t32_knowledge_distillation/reviews/cut_r2_fix/reports/visual_web.md，第一行 verdict: PASS 或 verdict: FAIL；逐项给证据。PASS 只在无必改时使用。这是你唯一可写的文件。
