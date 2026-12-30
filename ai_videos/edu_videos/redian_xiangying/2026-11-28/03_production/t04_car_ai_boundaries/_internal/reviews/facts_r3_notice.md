---
worker_id: /root/module2_fact_review
runtime: codex
stage: 3
role: validator
status: complete
blockers: []
verdict: pass_scoped_l02_notice_summary
---

# l02声明摘要 · 最后局部事实复核

**通过该摘要的事实/双语语义范围，无新问题。** 本人只核l02声明压缩及其来源、静帧和未改输入继承，未重跑全片评分，未读其他屏幕/口播/冷眼评分。

原句枚举“外观、内饰、色彩和功能界面等”，新中文以“画面”统摄；保留“可能”“与最终量产车型存在差异”的核心限制。英文`Depictions may differ from final production vehicles`保持相同的不确定性及量产对照，没有变成实际交付一致或性能成功保证。它是摘要，不再是逐字原引语；当前元数据已如实把`normalized_chinese_notice_complete`设为false。

亲看两张当前l02静帧：中文明确标“原片声明摘要”，英文标`SOURCE NOTICE SUMMARY`；厂商模拟、非实测/非路测标识仍在。其余选配/后续升级、实际销售车型、OTA及实际交付/官方通知限制未被该压缩吞并或删除，仍依原组保留。因此没有把编辑呈现变成独立实测，也没有实质改变原限制。

## SHA与范围

- 对r2实际绑定29项重新计算：**26项同SHA、3项变化**。变化仅为`_internal/source_presentation.json`及两语言`s1_st02.jpg`，正文两稿、claims、script_claims、原M05及原文放大图均同SHA。
- 其余8张原声明静帧及对应parts与本人r2一致；当前10张声明帧SHA均与新source_presentation登记一致。`notice_fix_changes.json`另记其他54帧未变；本审没有重新构造全54帧的修前比较，只独立确认r2已绑定的8张其余声明帧。
- 中文l02帧SHA：`63e96059a02bf18663ecb2bb38f407ccd457e825756f953809ac933f6dafd052`。
- 英文l02帧SHA：`53aa5a4d4d70bdf6c1d4a3901daa719b53c909d3bb7e8e26962be62cf74a93fa`。
- 当前source_presentation SHA：`5c8b772d671bc30e2869b50754942030f832596cc44d802d5e6664bf670b9ada`。
- notice_fix_changes SHA：`fb4d4b2685a5f18c0f3b0baf71b1bf69a9a64acae9d5371df2c71f6641dc6d0d`。

source_presentation所列完整M05原文件及原文放大图入口仍解析为可读本地文件，SHA与r2对应输入相同；M05仍为`cb8b96479edeaa4ea9e3094e0b6e82239bcadce592ffc320cc1803555fce704c`。本次没有重跑浏览器导航，不把“文件入口存在”说成新一次UI点击验收。

当前输入的完整路径和真实SHA、r2逐项差异及静帧继承记录见[facts_r3_notice.json](facts_r3_notice.json)。本回执仅覆盖变化的摘要；r2其他结论只在**未改输入及原声明范围**内继续有效，原冻结报告保持不变。

尚未审录音/音频，也未进行动态成片审查。实际成片采用区间、声明顺序/显示时长、是否漏组以及整体上下文，仍须在动态阶段核对；不因本次静帧和语义通过就宣称声音或成片已验。
