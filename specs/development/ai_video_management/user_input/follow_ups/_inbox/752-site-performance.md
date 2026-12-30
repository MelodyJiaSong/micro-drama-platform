<!-- followup-entry owner=01a2c12b-b33a-7442-adc7-caf15cce1dd5 month=202612 -->

## 752 — 2026-12-30 14:47:53 — site-performance

> target_artifacts:
>   - projects/ai_video_management/apps/api
>   - projects/ai_video_management/apps/ui
>   - projects/ai_video_management/libs
> severity: high

### 指令

整个前端很多页面现在加载很慢，你看下root cause是什么，怎么样能提速，是不是文件系统也对应着做一些改变能缓解这个问题，还有很懂网页下载其实就是本地下载，也很慢，不知道为什么

### 摘要

分解本机页面加载、接口、文件系统与下载延迟，实测瓶颈，针对共享路径提速并用同一批样本复验。

<!-- changelog -->

## Follow-up 752 — 2026-12-30 14:47:53
Source: user_input/follow_ups/202612.md - section 752
Summary: 分解本机页面加载、接口、文件系统与下载延迟，实测瓶颈，针对共享路径提速并用同一批样本复验。

Auto-updated:
- （待补：执行后用 `python tools/followup.py done` 写入）

验证: （待补）

No conflicts found in: （待补）
