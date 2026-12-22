---
name: youtube-channel
description: YouTube 发布与频道运营已迁至 media_publisher_service；此入口只定位独立服务流程与制作侧交付。
---

# 发布服务入口

平台流程唯一源：`C:/workspace/media_publisher_service/.agents/skills/youtube-channel/SKILL.md`。
服务总入口：`C:/workspace/media_publisher_service/README.md`。
先读上述源；不在本仓库恢复平台实现、凭据或发布账本。

本仓库只负责成片、章节、署名、AI 使用事实和 QC，使用 `tools/publisher_client.py` 经 HTTP 传交付包。
排行榜适配：`python ai_videos/paihangbang/_tools/upload.py youtube <期> --dry-run`；去掉 dry-run 只准备任务，`--execute` 才执行。
旧 `uploads.json` 保留历史；新状态只认发布服务任务。UI「发布中心」与 MCP `media-publisher` 使用同一 Web API。
