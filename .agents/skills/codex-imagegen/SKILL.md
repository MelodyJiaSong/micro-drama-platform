---
name: codex-imagegen
description: 通过媒体服务的 Codex 出图入口生成或修改图片，记录归属、请求、参考和结果，按用途验收原件。
---

> Kimi / Codex 共用本 skill，通过统一脚本调用 Codex 出图后端。执行前按根目录 `AGENTS.md` 路由，工具、提问、委派、参数与收尾遵 `CONVENTIONS.md` § Tool scoping and team coordination。路径相对仓库根。

# Codex 出图

按[媒体生成服务](../../references/project/media_generation_service.md)和[外部服务请求审计](../../references/project/paid_services.md)操作。图片默认由 `tools/image_engine.py` 路由到 Codex。制作仓库通过 `tools/codex_image.py` 调用独立服务。

## 步骤

1. 确认任务归属、输出路径、商用条件与参考原件，先核对请求日志可写。对已有资产选新版本，避免覆盖已签核原件。
2. 用 `python tools/codex_image.py --out <输出路径> --prompt-file <提示文件> [--ref <参考原件>]`，多张参考重复 `--ref`。脚本先写请求日志。输出目录、参考与描述应和本批任务一致。
3. 核对实际回执、输出文件、尺寸、摘要和画面。需追溯来源的环境原图按[资产登记](../ai-videos-pipeline/resources/assets.md)保留原始生成凭证。局部修复后重新检查身份、空间、色彩、光线和用途。
4. 结果未知时查原任务并保留记录。不从缓存猜结果，不私接 CLI、供应商接口或替代引擎。缺图或验收失败时报告缺口，不能凭文件存在标完成。
