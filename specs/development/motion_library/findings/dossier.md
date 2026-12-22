# Findings dossier — motion_library

Run: motion_library-20261129-222738

## Angles researched

1. source-scout — 找到能覆盖首批八类动作的真实候选视频，而非只有平台入口。
2. engine-workflow — 核实 RGB MoCap 的模型、CLI、导出、资源与续跑边界。
3. library-schema — 校准动作覆盖、元数据、关系与统一导出设计。
4. qc-compositing — 区分自动硬错误、视觉判断和拼接验收。

## Cross-cutting insights

- 候选来源数量不等于合格动作数量；必须先下载、看画面、按完整动作切分，再运行模型。12 个新 File 页只是候选池，不能未看画面就写成 24 条合格资产。*(source-scout + engine-workflow)*
- HTTP 读取结束不保证文件完整；必须核对 Content-Length / Commons 记录大小，短下载隔离后重试，避免半截视频产生黑帧接触表。*(source-scout)*
- 可组合性依赖统一空间、接触、动作阶段及双人/道具关系，单一 FBX 不足以表达；原始结果与派生版本必须并存。*(library-schema + qc-compositing)*
- 接触修正只能处理已识别支撑，不可修复错误身份、相机或不可见姿态；视觉审查是 approved 的必要条件。*(engine-workflow + qc-compositing)*
- ACCAD/KinemIQ 可补足基础动作和清理基准，但器械与双人仍需视频重建；不能从目录推断具体片段已经合格。*(source-scout + library-schema)*

## Per-angle highlights

### source-scout

- 12 个新 Commons 候选覆盖八类需求，包含 7 秒 tricking、4.1 秒推手、30 秒柔道和多段套路长片。
- 全部画面适应性待实际播放检查；倒地/起身、翻腾是补源重点。
- MediaWiki API 可一次查询 URL、大小、时长、尺寸和扩展元数据，原始响应需留档。
- 门派扩充检索确认：[少林五形拳](https://commons.wikimedia.org/wiki/File:The_Shaolin_Five_Animal_Set.ogv)、[居合 1](https://commons.wikimedia.org/wiki/File:Iaido_1.webm) / [居合 2](https://commons.wikimedia.org/wiki/File:Iaido_2.webm)、[跆拳道](https://commons.wikimedia.org/wiki/File:EVD-taekwondo-008.ogv)、[泰拳](https://commons.wikimedia.org/wiki/File:Muay_Thai_in_Lamai.webm)、[卡拉里帕亚特](https://commons.wikimedia.org/wiki/File:Kettukaripayattu.webm)、[合气道](https://commons.wikimedia.org/wiki/File:Indonesia_and_Malaysia_Aikido_Demonstration_(Block_3.3)_at_WCG_2013.webm) 等候选；武当另用院校公开演示的 [玄武棍](https://www.chinawudang.com/kungfuvideos_en/8152.html) 与 [太乙逍遥掌](https://www.chinawudang.com/kungfuvideos_en/8186.html)，网页内可直接解析 MP4。咏春沿用已有 Weng Chun 来源。下载与播放不等于画面适合重建，全部先保持待审。
- 本轮实际完成 8 个新来源：武当 2、少林 1、居合 2、跆拳道 1、泰拳 2；加上 3 个原有未切片来源，浏览页共 11 个原始素材入口。居合 1 首轮短下载已隔离并重下，接触表同步重建。合气道、巴西战舞、卡拉里帕亚特及其余 3 个失败候选仅保留元数据和待重试状态，共 7 个，未作为可用素材展示。
- 武侠动作片扩充：[《江湖奇兵》动作段](https://v.qq.com/x/page/c3244o2vaph.html)、[《新少林五祖》结尾段](https://v.qq.com/x/page/q3554yfn6dg.html)、[《五毒》解说与动作段](https://www.bilibili.com/video/BV1T34y1x7Xp/)、[《鹰爪铁布衫》完整片](https://www.bilibili.com/video/BV1f5uUzzENS/) 均可下载并登记，单列“武侠电影”流派。腾讯/哔哩哔哩视频使用本机 yt-dlp 元数据与 Referer；只选稳定全身动作段，整部电影不直接送模型。
- 全部失败来源已重试成功。两批新增 18 个武打 clip（首批 7 + 第二批 11）均按明确秒数切分，包含电影短段；长片不整片重建。严重遮挡或无稳定全身段的来源保留不生成原因，raw 3D 与 approved 继续分离。

### engine-workflow

- ExMR 起步，FlowHMR 对照，GVHMR 测非常姿态，PromptHMR 测双人；不把主观模型观察当通用排名。
- 工作片段为 30fps，RIFE 改动需重新发现人物；多人显式 Find person。
- 官方 batch 串行、可按 receipts 续跑；写操作与 GUI/setup 共锁，Automatic 与 Resource Safety 保持默认。

### library-schema

- 最小记录包含稳定 ID、分类/状态、来源时间码、全部产物路径、采集/空间、模型参数、哈希和 QC 引用。
- 双人共享 timeline/world_space；武器使用独立 props/grips，不烘进人体骨骼。无物体识别结果时，可显式采用右手骨骼驱动的估计剑轨迹，但不能表述为独立物体跟踪。
- root-motion 与 in-place 从同一身体曲线派生，JSON sidecar 保存动作阶段和过渡语义。

### qc-compositing

- NaN/Inf、骨架/骨长错误、重导入失败是阻断项；滑步与穿地阈值从已审样本标定。
- 武打意图、重心、双人时序和武器握持必须视觉检查。
- 10 秒拼接在 30fps 下为 300 帧，逐切点审查，不能用静帧或黑帧凑时长。

## Recommendations for the spec

1. 建立 source→clip→motion 三级 ID 和 raw/cleaned/approved 状态机，所有产物绑定哈希与来源。
2. 目录册只把实际检查通过的片段标 approved；现有三组 ExMR 结果先登记 candidate。
3. 素材工具先查询元数据、下载候选、生成接触表，再人工填写精确切点；禁止未看画面自动量产。
4. 重建队列逐 clip 原子落盘、失败可续；模型对照只用于代表样本，避免无意义重复计算。
5. 验收包含 Blender 重导入、双屏预览和 10 秒拼接；视觉未审时显式保留待审，不宣称完成。

## Open questions surviving research

- 候选视频的实际全身可见性、切点、遮挡和帧率，必须下载后检查。
- 本机各类动作的通过率、GPU 耗时、人工修复时长和接触阈值尚无实测。
- 统一骨架以 UE5 Manny 为首选导出，但最终白模的 Blender 播放和比例仍需真实回导验收。
