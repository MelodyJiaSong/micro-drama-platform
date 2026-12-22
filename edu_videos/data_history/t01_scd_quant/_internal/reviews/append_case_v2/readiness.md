# append_case_v2 · 制作与验证范围

## 当前交付

中文版 6 分 51 秒音频＋静态故事板，8 场、24 镜、48 条单句字幕。正式 `timeline.json` 已绑定 48 条实际语音；音频整集为 411.1 秒编码时长，故事板镜长合计 411 秒。动态 MP4 未生成，本版不是动态成片。

按用户 2026-11-29 的两次范围指令，先递进介绍 append-only 定义、不可变历史、审计和完整重现，再由同一案例的问题引出 SCD1、SCD2、双时态。当前只制作和迭代中文版；英文稿及英文故事板保留草稿，英文音频待中文版定版后生成。

## 贯穿案例

同一公司三员工、五事件、三工时：E001 小林、E002 小陈、E003 小王；三条 01-01 初始完整快照，小陈 01-20 城市变更当天 09:00 记录，小林 02-01 调岗在 02-05 10:00 记录。三笔工时分别为小林 01-10、02-03 各八小时，小陈 02-03 八小时。

模型得到三行 SCD1、五个 SCD2 完整版本和七条双时态记录。源事件画面展示 `event_time`（映射模型 `effective_at`）、`system_time`（映射模型 `recorded_at`），双时态读表展示 `valid_from/valid_to`、`system_from/system_to`，没有用概括短语替代多行教学表。两个系统截点 02-03 23:00、02-06 09:00 下，只有小林 02-03 那笔工时的维度归属从北京销售变为上海研发。

## 独立审查

- 台词审链 `append_case_v2_r1` 至 `r3`：中文、英文口播和屏幕各由一位独立审稿人单审；第三轮四项全部通过。r1/r2 的失败及逐条处理保留。
- 终审后发现并修复 l06 事件 payload 全称定义与 PATCH 的矛盾，以及 l30 字幕长度。`voice_zh_final_v2.md`、`voice_en_final.md` 绑定当前稿件做针对性复核。
- `facts.md`：独立专家实际运行模型，并用内存 SQLite 独立重建全部投影及两个截点归属，blocker 0。
- `facts_final.md`：l06 修复后事实结论仍成立，blocker 0。
- `facts_citations_final_v2.md`：五个公开来源的引文及合成实验边界复核通过，blocker 0。
- `audience.md` 抓到一个事件字段定义 blocker；`audience_final.md` 复核 B1 已关闭，当前 blocker 0。该审查是静态图文理解审，不冒充真人学习实验或配音听审。
- 本轮 `voice_zh_time_columns.md` 绑定当前脚本指纹，复核 12 个变化句及相邻句的中文发声文本，旧英文音译零匹配；它不等于音频听审。
- `facts_time_columns.md`、`audience_time_columns.md` 与 `screen_zh_time_columns.md` 分别复核双时间映射、统一案例理解与首镜实际截图，blocker 均为 0。

## 确定性检查与实际 UI

`preview_verification.json` 核验当前脚本指纹、48 个音频及模型／音色、48 条字幕起止与不重叠、单句长度、镜长合计、整集解码、媒体 Range 和预览 API。中文最大字幕 55 字，不超过本期 60 字上限。当前实际使用的 48 条音频均绑定已完成远程任务；`append_case_v2` 累计日志含 60 个 completed 和 2 个 unknown 无产物任务，已返回积分回执合计 720，unknown 任务费用未知。这些数字不是账户总扣款证明。

`browser/browser_verification.json` 及截图记录本机 Chrome 实测：音频实际播放；逐一检查本轮 12 个变化句的当前字幕、画面和 Scene／Shot 进度状态；Scene 5 st3、Scene 8 等进度控制跳转正确；片尾播放到 411.1 秒并自然 ended；页面无脚本错误。首镜五行六列表、双时间列、SCD1、SCD2、术语总结与片尾截图已逐张复核。English 切换入口已撤下，只保留中文预览。

中英文网页布局自检均通过；英文仅作为草稿画面检查，不表示英文音频已生成。`shot_pack.py sync` 因本期没有短剧 `prompts.json` 而不适用，未伪造资料包。

通用 `edu_review.py validate --lang zh` 的事实台账必改已清零；仍报告 50 条，因为该命令检查正式 `audio/lines`、mux 成片字幕和最终 MP4，而当前交付使用 `audio/preview/append_case_v2` 且尚未生成动态成片。这些结果不能被解释为整期最终 validate 通过。

## 未完成边界

远程 ASR 未提供，记为 `not_run_no_remote_asr`；可解码、哈希一致和浏览器播放不等于实际发音已通过。用户需要完整听过中文版，确认发音、停顿、节奏和内容；后续反馈继续只改中文版。人工整集听审、动态 MP4、锁片、发布及英文版生成均未完成。

一页出片清单由 `bind_checklist.py` 绑定当前中文版输入与证据；有依据的七项 complete，`audio` 和 `release` 保持 pending，出片闸门必须继续阻止视频生成。
