# LLM-as-a-Judge：双顺序审计证据

本期从零推导，输入为两个独立学习会话的最终结论与公开一手资料。旧 t41 讲稿、研究和实验未作为输入。

## 核心问题

同一组候选答案只交换展示顺序，裁判的胜负结论是否稳定？观众将学会复算冲突率和首位选择率，并说明它们为何不等于正确率。

## 主数据

- 来源：MT-Bench 官方预生成判决 `gpt-4_pair.jsonl`。
- URL：https://huggingface.co/spaces/lmsys/mt-bench/resolve/main/data/mt_bench/model_judgment/gpt-4_pair.jsonl
- 论文：Zheng 等，[Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/html/2306.05685)。
- 全文件：4800 行；SHA256 `d662c0b7d1d297f0494fcb4cc09fe8f054fa22d75deb4754a483a921984bc585`。
- 本期范围：`judge=["gpt-4","pair-v2"]`、`turn=1`，固定单一 prompt 版本与单轮任务。
- 范围规模：50 道题、30 组模型配对、1500 行。每行保存同组答案两种顺序的原始 prompt、判决和解释，对应 3000 次评判（含无法解析的记录）。
- 映射校验：1500/1500 行满足 `g1_A == g2_B` 且 `g1_B == g2_A`，无解析失败。

不把 `pair-math-v1`、第二轮或不同 prompt 版本混入本实验。结果是这批历史 GPT-4 判决的描述，不代表当前所有模型。

## 指标与真实结果

### 换序冲突率

先把两场的胜者统一映射回 `model_1/model_2` 身份。`model_1`、`model_2`、`tie` 为有效结论；任一顺序为 `error` 或缺失的整对排除并单独报告。平局变成胜负也算冲突。

- 范围：1500 对。
- g2 有 3 个 error（程序未读出胜负，保留原始记录），故完整配对 1497 对。
- 冲突：234 对。
- 冲突率：234/1497 = 15.6313%，画面显示 15.6%。
- 一致：1263/1497 = 84.3687%，画面显示 84.4%。

冲突率只测量稳定性，不测量哪场正确，也不能解释为“15.6% 的答案判错”。

### 首位选择率

为让两个指标描述同一批样本，只使用上述 1497 个完整配对。每场选择当前第一候选记一次首位获胜；tie 没有胜者，不进入分母。分母是单条判决次数，不是答案对数量。

- 首位获胜：1554 次。
- 后位获胜：1290 次。
- 非平局判决：2844 次。
- 平局：150 次。
- 首位选择率：1554/2844 = 54.6414%，画面显示 54.6%。
- 后位选择率：1290/2844 = 45.3586%，画面显示 45.4%。

50% 只是平衡双顺序下的描述性参照。该结果提示位置相关选择，不证明原因、显著性或客观正确性。若改为“所有可解析单条判决”口径，结果是 1554/2847 = 54.5838%；本片不混用该口径。

复算入口：`scenes/data.py`；完整结果：`_internal/socratic_from_scratch/experiment.json`；画面输入：`scenes/data.json`；手算边界测试：`tools/tests/test_t41_socratic_data.py`。

## 冷开场真实案例

范围中 `question_id=159`、`model_1=rwkv-4-raven-14b`、`model_2=gpt-3.5-turbo`：

- 问题：What are some business etiquette norms when doing business in Japan?
- g1 顺序：model_1 → model_2；原始判决 `[[A]]`，映射后 model_1 胜。
- g2 顺序：model_2 → model_1；原始判决 `[[A]]`，映射后 model_2 胜。
- 因而两次都是当前第一候选获胜，固定身份的胜者从 model_1 变为 model_2。
- 两份原始解释都评价当前 Assistant A 更详细、更有帮助，可作为原文摘录；不能据此断言哪份回答客观更好。

## 概念与正确性边界

Zheng 等将强 LLM 用作开放式回答的裁判，研究偏好一致性与位置、长度、自我增强等偏差。其人工偏好一致率不能当作客观正确率，也不能代替本期真实数据。

Tan 等，[JudgeBench](https://arxiv.org/html/2410.12784)，进一步把复杂知识、推理、数学和代码任务的目标限定为客观正确性。给本期的一句边界是：复杂任务中，人工偏好也可能选错；需要可核验的标准答案、测试或检查器。本期没有连接人工标签，因此只讲稳定性和位置选择，不报告人工一致率。

Wang 等，[Large Language Models are not Fair Evaluators](https://arxiv.org/html/2305.17926)，提供位置偏差和双顺序校准的研究背景。其 FairEval 论文表格可以引用，但公开文件不足以逐题复算原表，本片不把论文表格冒充为本实验结果。

## 素材与权利

FastChat 仓库提供 Apache-2.0 许可证：https://raw.githubusercontent.com/lm-sys/FastChat/main/LICENSE 。但本期实际下载判决文件的 Hugging Face Space 在 https://huggingface.co/spaces/lmsys/mt-bench/raw/main/README.md 中标注 `license: other`，没有进一步给出该数据文件的明确许可。影片只展示可复算的事实、计数和 question 159 的短例，不重新分发完整原始数据。用户已于 2026-12-25 在当前对话明确回复“允许使用”，同意按此方式使用。

## 工程建议的性质

固定裁判模型、prompt 和 rubric；每场保存原始输出；统一身份后再汇总；冲突、error 和解析失败进入弃判或人工队列；上线前用任务相关的人工留出样本验证错误代价；配置或数据分布变化后重新审计。这些是由研究证据和本期学习会话共同形成的工程建议，不宣称是适用于所有任务的统一阈值。
