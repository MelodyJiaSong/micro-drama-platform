# 台词审汇总：field_r3

处理状态：待处理 0 · 已改 0 · 不改 3 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=3 V2=3 V3=3 V4=2 V5=3 V6=3 R=3 | 0 | 通过 |
| voice_en | V1=3 V2=3 V3=3 V4=2 V5=3 V6=3 R=3 | 0 | 通过 |
| screen_zh | P1=3 P2=3 P3=3 P4=3 P5=3 P6=3 R=3 | 0 | 通过 |
| screen_en | P1=3 P2=3 P3=2 P4=3 P5=3 P6=3 R=3 | 0 | 通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | l20 | P3 | 建议 | a | New version | At 1920 × 1080 the lower horizontal line touches the last n. The label is legible but has less clearance than “Baseline.” | Revised |  | 不改：静帧保留，动版调整已记分镜。（理由：词义可辨，动版拟左移标签避免碰线。） |
| I2 | voice_en | l20 | V4 | 记录 | a | Run both versions several times. Until we test it, we don’t know if it helps. | Testing comes up twice, but the separate sentence makes the uncertainty clear. Keep the original. | Run both versions several times. Until we test it, we don’t know if it helps. |  | 不改：保留复核过的两句。（理由：保留模拟限定和效果待测的必要说明。） |
| I3 | voice_zh | l12 | V4 | 记录 | a | 十二份模拟补丁。补丁是模拟的 | 两次「模拟」距离较近。保留强调有理由，可在「测试」前自然停顿。 | 现在给两个助手打分。我们给它们各准备了十二份模拟补丁。补丁是模拟的，测试我们真用 Python 跑了一遍。开头那两张成绩单，就是这么来的。 |  | 不改：保留复核过的两句。（理由：保留模拟限定和效果待测的必要说明。） |
