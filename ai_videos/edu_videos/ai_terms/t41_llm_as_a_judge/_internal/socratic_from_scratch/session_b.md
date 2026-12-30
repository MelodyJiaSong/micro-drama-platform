# 独立学习会话 B：LLM-as-a-Judge

- 独立上下文：`agent-1`
- 导师协议：`C:/Users/light/.agents/skills/socratic-tutor/SKILL.md`
- 边界：未读取旧 t41 讲稿、研究或实验；未调用生成服务。

## 学习过程

1. 初始诊断：区分 LLM judge 与 reward model，设计 pairwise 协议、换序审计、人工留出集和代码审查 rubric。
2. 随机与位置偏差：推导独立随机裁判期望 50% 换序翻转，永远选先展示者的裁判为 100%；增加首位胜率识别方向。
3. 真实证据解释：从 FairEval 表 2 识别后位置偏好，同时指出换序汇总是否更接近人工必须另用人工标签验证。
4. 工程迁移：设计结构化输出、双顺序汇总、硬失败、弃判、人工升级和自动放行严重错误率指标。
5. 一手资料核验：确认 FairEval 表格可引用，但公开文件不足以逐题复算原表；提出不能冒充复现的边界。
6. 数据实操：流式读取 MT-Bench 官方 GPT-4 双顺序判决，按 prompt 版本和轮次分组，计算冲突和位置选择，并验证 1500/1500 行答案块确实交换。

## 实操范围与结果

范围：`judge=["gpt-4","pair-v2"]`、`turn=1`。原始文件 4800 行，SHA256 `d662c0b7d1d297f0494fcb4cc09fe8f054fa22d75deb4754a483a921984bc585`。

- 范围 1500 行；排除 g2 的 3 个 error 后，有效配对 1497。
- 换序冲突 234/1497 = 15.6313%。
- 非平局单条判决 2847 次；先展示者胜 1554，后展示者胜 1293。
- 先展示者胜率 54.5838%，后展示者胜率 45.4162%。分母是判决次数，不是独立答案对。
- 1500/1500 行的 g1 Assistant A/B 与 g2 Assistant B/A 答案块完全一致。

这些结果描述稳定性和位置选择，不证明人工一致或客观正确。

## Save state

```text
Topic: LLM-as-a-Judge
概念边界        [████████░░] 4/5
评判协议        [████████░░] 4/5
偏差与可靠性    [████████░░] 4/5
实验设计        [████████░░] 4/5
工程落地        [████████░░] 4/5

已证明：能设计双顺序协议、区分稳定性与正确性、复算真实数据并验证身份映射。
薄弱点：配对 bootstrap 与样本量设计、人工标签连接、多轮和跨模型漂移尚未实操；未达到 5 级。
```

## 一手来源

- https://arxiv.org/html/2306.05685
- https://arxiv.org/html/2305.17926
- https://arxiv.org/html/2410.12784
- https://huggingface.co/spaces/lmsys/mt-bench/resolve/main/data/mt_bench/model_judgment/gpt-4_pair.jsonl
- https://github.com/i-Eval/FairEval
- https://github.com/ScalerLab/JudgeBench
