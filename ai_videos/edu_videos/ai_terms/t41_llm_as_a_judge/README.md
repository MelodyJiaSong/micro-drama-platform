# 大模型当裁判 · LLM as a Judge

**Vision**：工程师看完能给现有的 LLM 裁判加一道双顺序审计，并知道稳定性为什么仍不等于正确性。
核心：用官方保存的真实双顺序判决，让观看者自己看到“答案没变，胜者变了”，再学会复算和落地检查。

## 本期路线

- 中英讲稿：[中文](script.md) · [English](script.en.md)
- 学习目标与迁移题：[learning.json](learning.json)
- 一手证据与指标口径：[research.md](research.md)
- 互动练习：[practice.html](practice.html)
- 真实数据复算：[scenes/data.py](scenes/data.py)
- 两个独立学习会话：[教学拍摄](_internal/socratic_from_scratch/session_a.md) · [LLM-as-a-Judge](_internal/socratic_from_scratch/session_b.md)
- 双语台词与冷眼观众终审：[台词结果](_internal/reviews/socratic_v5_r1/结果.md) · [冷眼复审](_internal/socratic_from_scratch/cold_audience_final.md)

本期从零重新学习和设计。旧版材料保留在 `_internal/legacy_before_socratic_20261225/`，未作为新稿输入。

## 主实验

MT-Bench 官方历史 GPT-4 判决，固定 `pair-v2`、第一轮：50 道题、30 组模型配对、1500 条双顺序记录。

- 排除 3 个含 error 的配对后，234/1497 对换序冲突，约 15.6%。
- 完整配对中，首位获胜 1554/2844，约 54.6%；后位获胜 1290/2844，约 45.4%。
- 这些指标只描述稳定性和位置选择，不证明人工一致率或客观正确率，也不直接代表当前所有模型。

数据许可见 `research.md`「素材与权利」。用户已于 2026-12-25 明确回复“允许使用”。

## 复算

```bash
python edu_videos/ai_terms/t41_llm_as_a_judge/scenes/data.py --download
python -m pytest tools/tests/test_t41_socratic_data.py -q
```

原始下载文件位于本机 `.cache/llm_judge_socratic/`，完整结果在本期 `_internal/socratic_from_scratch/experiment.json`。
