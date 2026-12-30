# t32 第二轮成片审查修订 · 独立内容定点复核

你是全新的独立审稿人，不是作者。只做 cut_r2 必改项及相关事实、双语、口播修订的定点验收，不重开全片改写，不读其他审稿人的新报告。

工作目录：C:/workspace/micro-drama-platform

只读材料：
- edu_videos/ai_terms/t32_knowledge_distillation/reviews/cut_r2/issues.md
- edu_videos/ai_terms/t32_knowledge_distillation/script.md
- edu_videos/ai_terms/t32_knowledge_distillation/script.en.md
- edu_videos/ai_terms/t32_knowledge_distillation/claims.json
- edu_videos/ai_terms/t32_knowledge_distillation/research.md
- edu_videos/ai_terms/t32_knowledge_distillation/audio/lines/gen_final.json
- edu_videos/ai_terms/t32_knowledge_distillation/audio/en/lines/gen_final.json
- edu_videos/ai_terms/t32_knowledge_distillation/scenes/data.json

任务：
1. 在报告开头记录两个 script 文件的 SHA256，确保验收的是当前版本。
2. 逐项复核 cut_r2 的 11 条必改中属于口播、事实、双语的部分：l04、l14 口播、l34、l36 口播、l37、l41、l42。另核对 l37、l48 的证据边界修订，以及 l48 是否仍有没有来源的 MoE 频率断言。
3. l37 必须按当前“可能达不到预期 / can keep distillation from helping”验收，不要求恢复旧的“比标签更差”强断言；确认旧主语与比较对象歧义已经消失。
4. 确认中文 l41/l42 明确 GLUE 九项语言理解测试、开发集成绩的宏观平均对比，英文对应语义忠实且不夸大；l34 英文明明白话解释最高分不再那么突出，并说明训练后通常设回 1。
5. 对照 gen_final.json：中文改动句 l04/l14/l34/l37/l41/l42/l48 与英文改动句 l34/l36/l37/l41/l42/l48 的 text 必须等于讲稿实际念法，不得仍夹带旧句。两个 manifest 均须使用 voice_id 7200262470802346557。没有音频与远程 ASR，不得声称已实际试听或转写。
6. 只报告当前修订中的错误、误导、明显不自然或双语含义冲突；原有未改句的可选风格建议不在本次范围。

输出：写 edu_videos/ai_terms/t32_knowledge_distillation/reviews/cut_r2_fix/reports/content.md。开头写 verdict: PASS 或 verdict: FAIL；逐项给“通过/必改 + 证据”。PASS 只能在没有必改时使用。最后明确文本、事实与双语定点是否通过，音频实际听感未验。这是你唯一可写的文件。
