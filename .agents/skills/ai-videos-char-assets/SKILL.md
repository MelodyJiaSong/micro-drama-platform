---
name: ai-videos-char-assets
description: 短剧人物资产登记与补齐。按所选角色包核对定妆、三视图、三种表情、整卡、声样和验收证据。
---

> Kimi / Codex 共用执行正文。执行前按根目录 `AGENTS.md` 路由，工具、提问、委派、参数与收尾遵 `CONVENTIONS.md` § Tool scoping and team coordination。路径相对仓库根；同目录资源相对本源文件。

# 人物资产

先读[资产规则](../ai-videos-pipeline/resources/assets.md#人物)和[剧级契约](../../../tools/schemas/drama-assets.schema.json)。以剧级 `_internal/asset_registry.json` 的 `packages` 为准。每次定位到明确人物、阶段、服装和版本，保留既有版本及原件。

## 核对和补齐

1. 运行 `python tools/char_assets.py status <剧目录名> [--only 人物编号或包号]`。核对五项指针、归属、用途、文件摘要与验收。缺包单列，草稿可用 `pending` 记录待补。不得按目录或最新修改时间推定正式包。
2. 定妆锁定身份和造型。完整三视图须正、侧、背一致，表情按开心、悲伤、愤怒排列。整卡核对人物、衣着与表情的同一性。声样按角色音色与表演回听。跨包复用同一声样须显式引用。使用[媒体服务](../../references/project/media_generation_service.md)，先落实[请求审计](../../references/project/paid_services.md)。
3. 如需处理已存在的源材料，可用 `python tools/char_assets.py run <剧目录名> --only <卡号> --steps portrait,views --dry-run` 查看范围。去掉 `--dry-run` 后仅处理相应定妆素材或从已有视频提取视图。整卡、表情、声样和验收证据仍须分别补齐。已有建立视频不代表定妆齐全。生成任何新视频都要先走本批出片清单。
4. 每项原件登记版本和摘要。记录复核人、证据和当前包指纹。身份、表情或回听不通过就保留待处理状态。不得用旧签核覆盖新内容。
5. 运行 `python -m tools.asset_registry <剧目录>` 全量核对。到[逐镜选包](../../../tools/schemas/scene-assets.schema.json)选用通过验收的明确包号，人物入画传 `card`，有台词传 `voice`，画外音也要选包。定妆、三视图和表情原件用于验收，不能单独代替整卡上传。
6. 按[左栏交付规则](../../../CONVENTIONS.md#页面交付与左侧导航)从人物节点逐项打开留存资料，核对人物编号、造型包和版本。其他人物与环境的独立资产留在各自的归属节点。

## 并行和失败

保留剧内任务锁，只处理本次点名的对象。遇到未知结果先查原任务，不重复生成。补齐后如影响分镜引用，重算受影响集的输入核验报告并说明尚未通过的项。
