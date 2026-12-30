# 事实核查报告（script 第 5 轮）

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l15 | en | 建议 | “This dataset”可能泛指整个 MT-Bench，而原论文还发布了 MT-Bench 专家投票；本期没有人工或客观标签的是这里选用的 GPT-4 判决记录。英文还未像中文一样直接点明不能把 84.4% 当成正确率。 | But conflict is not an error rate, and consistency is not accuracy. These judgment records include neither human preferences nor objective labels, so we cannot call the 84.4 percent “accuracy.” |
| l23 | 双语 | 必改 | 中文只要求“和实际任务相近”，英文只要求“裁判开发时没见过”，两个条件并不等价；研究材料支持的是任务相关的人工留出样本，两个条件都应在两种语言中保留。 | 中文：再留一些和实际任务相近、开发时没有拿去调裁判的题，让人检查有没有把错的放过去、把对的拦下来。数学、代码这类能核对答案或跑测试的任务，就再用这些办法核对。 English: Set aside task-like cases that were not used to develop the judge, and have people check for bad approvals and rejections. For tasks with a right answer, add reference answers, tests, or automated checkers. |
| l26 | en | 必改 | 英文漏掉“先看两次结果稳不稳定，再另外检查判得对不对”，只留下换序复评；这会丢掉全片区分稳定性与正确性的关键收束。 | If you already evaluate answers this way, run each pair in both orders today. First check whether the verdicts are stable, then separately check whether they are correct. |

## 必查项核查证据

- **`cold_open`：通过。** 直接读取公开 Hugging Face 文件并流式计算，远端文件为 48,043,462 字节，SHA256 为 `d662c0b7d1d297f0494fcb4cc09fe8f054fa22d75deb4754a483a921984bc585`，与本地复算输入及登记值一致。`question_id=159` 的问题确为日本商务礼仪；两份回答文本交换后逐字一致。g1、g2 原始判决均为 `[[A]]`，按固定模型身份映射分别选择 `model_1`、`model_2`，所以 l01–l04 的“只换顺序、赢家改变”准确。
- **`judge_definition`：通过。** [MT-Bench 论文](https://arxiv.org/html/2306.05685)摘要原话与 `claims.json` 完全一致；第 3.1 节列出 pairwise comparison、single answer grading、reference-guided grading，第 3.2 节说明裁判也会给出解释。l05 的评分、判胜负、写评语均有原文依据；l06 没有把人类偏好一致等同于客观正确，l07 明确说明本期只检查历史记录。
- **`experiment_metrics`：数字、单位与口径全部通过。** 用 `scenes/data.py` 对官方缓存复算：全文件 4800 行；限定 `judge=["gpt-4","pair-v2"]`、`turn=1` 后为 1500 行、50 题、30 个模型配对，且逐题均为 30 组。答案交换校验为 1500/1500，通过；g1 有 0 个 error，g2 有 3 个 error；完整配对 1497 组。冲突 `234/1497=15.6312625%`，一致 `1263/1497=84.3687375%`；非平局判决 `1554+1290=2844` 次，另有 150 次平局；首位 `1554/2844=54.6413502%`，后位 `1290/2844=45.3586498%`。l08–l14、l16–l18 的四舍五入、按组/按判决次数的分母及平局处理均正确。
- **`correctness_boundary`：通过，l15 的英文指代建议见表。** [JudgeBench 论文](https://arxiv.org/html/2410.12784)摘要中的登记引文逐字一致，原文明确区分 crowdsourced human preference 与 factual and logical correctness，并以客观标签和验证算法构造正确/错误回答对。MT-Bench 原文也明确提醒“high consistency may not imply high accuracy”，支持 l19 的“两次一致也可能两次都错”。本期选定判决记录没有连接人工偏好或客观答案，中文没有把一致率说成正确率。
- **`audit_protocol`：通过。** [FairEval 论文](https://arxiv.org/html/2305.17926)的 Balanced Position Calibration 引文与登记一致，原文确实在两种顺序下评价并聚合结果，也提出 Human-in-the-Loop Calibration。讲稿把保存原始输出、列出分子分母、冲突弃判、配置变化后复审表述为本期工程协议，没有冒充论文统一阈值或已证明的普遍效果。
- **夸大、因果与概念边界：除表列双语问题外，未发现。** l12–l18 将换序冲突称为稳定性指标，将首位 54.6% 限定为这批历史 GPT-4 记录中的描述；l18 同时保留原因未知、偶然性未排除、不能外推其他模型三层限制。没有把相关说成因果，也没有把位置选择率说成客观正确率。
- **引文翻译与未登记事实：已逐句检查。** 三条英文论文引文均与原文一致，讲稿没有改写 sourced quote 造成的错译。l01–l26 均能落入 `claims.json` 已登记范围；工程建议也已登记为协议或建议，未发现另起炉灶的事实性数字或研究结论。l23、l26 的中英信息不一致已列入表中。

## 最重要的 3 条

1. **l26 英文必须补回“另行检查正确性”**，否则结尾只剩稳定性检查，削弱全片最重要的边界。
2. **l23 中英必须同时保留“任务相近”和“开发留出”**，避免两种语言给出不同的验证方案。
3. **l15 英文宜把 “This dataset” 收窄为 “These judgment records”**，并保留 84.4% 不是正确率的直接提醒。

## 做得好的、别改掉的

1. l11–l17 把报错排除、完整配对、平局和分子分母交代得很清楚，所有数字均可复算。
2. l15 中文与 l19 明确区分“一致”和“判对”，并指出一致也可能一致地判错。
3. l18 对原因、偶然性和跨模型外推的限制完整，应保留这种谨慎表述。
