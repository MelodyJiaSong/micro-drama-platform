# 当前版本制作证据

## 方向与故事

- 受众为需要评估开放式模型输出的工程师；核心体验是亲眼看到同一组答案换序后裁判改变，并学会双顺序审计。
- 真实案例 → 模型裁判定义 → 位置与来源 → 冲突率 → 首位选择率 → 正确性边界 → 工程动作，因果链完整。
- l09 已明确同一对回答跨两次评判不变；A/B 只表示位置，Model 1/2 表示来源；q3 在两语言中都只指向固定 Model 1。

## 审查

- `_internal/reviews/socratic_v5_r1/结果.md`：双语口播和屏幕四项全部通过。
- `_internal/reviews/script_r12/reports/factcheck.md`：全部数值正确；平局到胜负 23 组、胜负到平局 27 组均计冲突，双平局 50 组计一致。
- `_internal/reviews/script_r12/reports/bilingual.md`：双语语义、数字和限定语一致。
- `_internal/reviews/script_r12/reports/teacher.md`：q3 和 g1–g3 支撑完整。
- `_internal/socratic_from_scratch/cold_audience_final.md`：冷眼观众通过，原身份映射和英文 q3 阻断全部关闭。

## 分镜与复算

- 七段网页场景，中英共 52 张当前截图；两种语言 `edu_web.py check` 均无版式问题。
- `scenes/data.py` 与 `tools/tests/test_t41_socratic_data.py` 可复算；三项手算边界测试通过。
- 正式配音与真实时间轴已完成：中文 307.5 秒，英文 325.4 秒；双语各 26 句、7 段。

## 整集听审技术验收

- 2026-12-27：双语 M4A 均为 AAC、48 kHz、单声道；中文实际媒体时长 307.6 秒，英文 325.5 秒。
- Chrome 实测两个 `/episode-preview?...&audio=1` 页面：完整播放到 `ended=true`，首段、中段、末段和章节跳转正确，26 段与 7 章齐全，无页面或控制台错误。截图在 `_internal/socratic_from_scratch/preview_checks/`。
- `preview_handoff.py --boards` 要求 AI Video 的 Seedance 生成清单；当前为纯教学听审页，没有该清单，因此这项通用出片资料检查不适用，不能算作通过。
- 相关测试 `13 passed`。远程 ASR 本轮未做；用户实际听审与认可仍待完成。

真人理解测验、用户整集听审、数据使用方式确认和视频生成确认仍是独立人工关卡。
