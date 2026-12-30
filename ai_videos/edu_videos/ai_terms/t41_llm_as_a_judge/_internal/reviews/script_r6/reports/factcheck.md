# 事实核查报告（script 第 6 轮）

## 结论

当前稿未发现事实性“必改”。官方原始判决的 SHA256、筛选范围、冷开场、答案交换关系和全部数值均复算一致；三处建议用于进一步消除口径或措辞歧义。任务指定的上一轮 `script_r5/issues.md` 不存在，故 R 项无法逐条判定“已解决 / 未解决 / 改出了新问题”。

## 问题表

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l09 | en | 建议 | “Each pair is judged in both orders, giving 1,500 records”中的 records 容易数成 3,000 次单条评判；这里实际是 1,500 个双顺序评判组（原文件 1,500 行）。中文“一千五百组记录”没有这个问题。 | Each pair is judged in both orders, giving 1,500 pairs of judgments. We checked every pair. The answers are identical both times. Only the positions change. |
| l11 | 双语 | 建议 | 三条 `g2_winner=error` 的记录都有评价文字，但没有可解析的最终胜负标记；其中文字甚至明确偏好 Assistant A。因此“报错 / errors”容易让人以为程序运行失败，实际可确认的是胜负结果未被解析出来。 | 中文：第二种顺序里，有三条记录没有解析出胜负结果，对应的三组不纳入后续计算。排除后，还剩一千四百九十七组完整记录。排除数量单独报告，原始记录保留。 English: In the second order, three judgments have no readable verdict. We’ll leave those three pairs out and list every exclusion. That leaves 1,497 complete pairs. |
| l23 | zh | 建议 | “客服回答没有唯一标准答案”说得略满；部分客服题可以有明确政策答案。英文的 “may have no single right answer” 已有恰当限定。 | 有些客服回答没有唯一标准答案，就留一些开发时没拿去调裁判、又接近真实对话的题，让人检查错放和错拦。数学题能核对答案，代码能跑测试，就再用这些办法核对。 |

## 必查项证据

### 1. `claims.json` 逐条核对

- `cold_open`：通过。直接读取 MT-Bench 官方 `gpt-4_pair.jsonl`，定位 `question_id=159`、`model_1=rwkv-4-raven-14b`、`model_2=gpt-3.5-turbo`：问题是日本商务礼仪；g1、g2 原文均以 `[[A]]` 收尾，映射胜者分别为 `model_1`、`model_2`。两份答案逐字交换，周围提示文字不变。
- `judge_definition`：通过。Zheng 等论文原文确有 “We explore using strong LLMs as judges to evaluate these models on more open-ended questions.”；官方文件确为已发布的历史 GPT-4 判决，本期没有声称重跑模型。
- `experiment_metrics`：通过。原始文件为 4,800 行，SHA256 为 `d662c0b7d1d297f0494fcb4cc09fe8f054fa22d75deb4754a483a921984bc585`，与登记值一致。筛选 `judge=["gpt-4","pair-v2"]`、`turn=1` 后为 1,500 行、50 题；每题恰有 30 个不同模型配对，且各题使用同一组 30 个配对。
- `correctness_boundary`：通过。JudgeBench 原文与登记引文一致，确实区分人工偏好一致性与事实、逻辑正确性；本片数据没有连接人工偏好或客观标签，l15 的边界表述成立。
- `audit_protocol`：通过。FairEval 原文确有 “Balanced Position Calibration, which aggregates results across various orders to determine the final score.”；论文方法也明确在两个位置各评一次。`claims.json` 已把冲突弃判、留痕、分母报告和配置变化后复审标为本期工程协议，没有冒充论文的统一规定。

原文件复算结果：

| 指标 | 复算 | 讲稿 |
|---|---:|---:|
| 完整配对 | 1497 | 1497 |
| g2 error | 3 | 3 |
| 换序冲突 | 234 / 1497 = 15.6312625% | 234；15.6% |
| 一致 | 1263 / 1497 = 84.3687375% | 1263；84.4% |
| 非平局单条判决 | 2844 | 2844 |
| 首位获胜 | 1554 / 2844 = 54.6413502% | 1554；54.6% |
| 后位获胜 | 1290 / 2844 = 45.3586498% | 1290；45.4% |
| 平局 | 150 | 未单独报数，只正确排除出分母 |

另以提示词中的 Assistant A/B 起止标记提取答案，1,500/1,500 行均满足 `g1_A == g2_B`、`g1_B == g2_A`，周围提示文字也一致；l09“全都核对过”可由本次独立复算支持。

### 2. 是否比原文说得更满

除表内 l23 的中文泛指外，未发现把相关说成因果、把一致性说成正确性或把本批结果推广到其他模型。l12–l18 只报告这批历史 GPT-4 判决；l15、l18、l19 明确区分稳定性、首位选择和正确性；l18 还明确保留原因、偶然性和跨模型推广的不确定性。

### 3. 引文与中英翻译

三处英文引文均与论文原句一致，讲稿没有把引文改译成更强的结论。中英数字、分子分母、冲突定义和冷开场胜负映射一致。本期没有 `part…part` 之类比例引文；l09 与 l11 的英文精度建议已列入问题表。

### 4. 专业概念与类比

LLM-as-a-Judge 的定义、固定模型身份后再比较、平局变胜负计冲突、双平局计一致、首位选择率以非平局单条判决为分母，均正确。冲突率不是错误率、一致率不是正确率的解释符合数据与文献。人工留出检查、数学参考答案和代码测试属于合理的正确性核验建议，没有越过事实边界。

### 5. 未登记事实性说法

逐句对照后，l01–l26 的实验事实、文献性概念和工程建议均能归入 `claims.json` 的对应条目；未发现遗漏登记的独立事实断言。l11 的排除纪律、l20–l24 的上线协议属于建议，不是伪装成实验结果的事实。

### 6. R：上一轮问题复核

任务指定的 `edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/script_r5/issues.md` 不存在；在 `script_r5` 内也没有找到同名文件。因此无法得知上一轮逐条问题及作者“不采纳”的理由，不能诚实地标成“已解决 / 未解决 / 改出了新问题”。需补齐该清单后另行复核；本报告不读取其他审稿报告代替它。

## 最重要的 3 条

1. 上轮 `script_r5/issues.md` 缺失，R 项仍是核查缺口，需补清单后逐条复核。
2. l11 宜把“报错 / errors”精确改成“没有解析出胜负 / no readable verdict”，符合三条原始记录的实际情况。
3. l09 英文宜明确为 “1,500 pairs of judgments”，避免与 3,000 次单条评判混淆。

## 做得好的、别改掉的

1. l15、l18、l19 对“稳定不等于正确”的多层限定清楚，避免了本类科普最常见的指标误读。
2. l10 先区分位置与固定模型身份，再解释冲突，正好抓住双顺序复算最容易做错的一步。
3. l16–l18 明确首位选择率的样本范围、分母和不可外推边界；这些限制应保留。

## 核查范围说明

本次只使用任务指定材料及其中登记的论文、官方原始判决出处；未读取其他审稿报告，未调用生成服务。材料未提供独立画面文字文件，因此画面相关核查仅限 `lines.md` 中实际呈现的中英文字。
