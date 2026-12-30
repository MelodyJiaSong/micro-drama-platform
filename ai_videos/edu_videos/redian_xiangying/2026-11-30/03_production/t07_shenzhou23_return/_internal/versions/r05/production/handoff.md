# 模块3制作交接 · 神舟二十三号返回（follow-up 237 / 239）

当前为 **r05 原概念／视觉审稿人均通过、必改清零的双语竖屏候选成片**。未锁片、未终混、未发布；旧候选及旧审查保留作历史版本，不继承为新版通过。

## 本次修订与生成

- s4 使用连续 s4a，s5 使用 s5a/s5b，共三段 Seedance 科学模拟：石墨烯／铝辐射与冷热暴露、划痕／无划痕对照与监测扫描。画面明确标注科学模拟，不冒充真实样品、在轨实拍或材料结论。
- 采用的三段均为 720×1280、约 7.042 秒，完整解码通过；四段生成合计 **560 积分**，s4b 因孔洞闪烁被淘汰，后续修复未新增费用。任务 ID、SHA 与使用区间见 `production/seedance_jobs.json` 和 `production/media_ledger.json`。
- l06–l07 已改为庆祝官方确认的既定实验任务成功、祝贺中巴合作并欢迎回家；结尾不再反复强调“人回来不等于实验结束”。成功只指既定任务，不提前宣布近一年暴露后的材料结论。
- 字幕与来源底栏已分离并缩小下移，长字幕不再压正文；合成工具按各源段尺寸输出，不再把竖屏段强制拉成横屏。
- 视觉 r03/r04 必改已处理：s4 整段改用连续 s4a，彻底淘汰有孔洞闪烁的 s4b；s2/s3/s6/s7 改用现有真实任务/返回视频，s3 只保留前 3 秒训练照片；s7 最后 2 秒改为简洁祝贺落版。配音和 84／89 秒时间轴未变。

## 当前候选成片

| 版本 | 时长 | 画幅 | SHA256 |
|---|---:|---|---|
| 中文 `final/t07_shenzhou23_return.mp4` | 84 秒 | 1080×1920，30fps | `54a25c93fb9b6ee927ba420f8d82620115c08e2c9f202619272bf8464b32d7fb` |
| 英文 `final/t07_shenzhou23_return.en.mp4` | 89 秒 | 1080×1920，30fps | `c8fe7383bbdd23d5bf695ea738ae03ba53eb6d765624a2df68024324c53efdf8` |

两版均 H.264／AAC、48kHz 单声道，完整解码通过；实测综合响度中文 −16.09 LUFS、英文 −16.21 LUFS。`preview.json`、`preview.en.json` 与两份 SRT 已更新。预览入口：`/episode-preview?path=edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return`，英文加 `&lang=en`。

## 审查与验证

- 设计阶段三审：概念 `_internal/reviews/concept_r05/report.md` 四维均 3/3；中文口语 `_internal/reviews/language_zh_r03/report.md` 3/3/2；英文口语 `_internal/reviews/language_en_r07/report.md` 3/3/2；视觉设计 `_internal/reviews/visual_design_r05/report.md` 3/3/3/2/3；事实边界 `_internal/reviews/followup237_fact/report.md` 必改 0。
- 新版整期音频预览交付后，用户指示“继续出片”。
- 实际成片概念审 r05 `_internal/reviews/content_final_r05/report.md`：同一独立审稿人重新查看两版，四维 **3/3/3/2**，必改 0；成功限定、真实素材身份和科学未知边界通过。
- 视觉动态审 r05 `_internal/reviews/visual_final_r05/report.md`：同一独立审稿人完整 1x 播放中文 `[0,84]`、英文 `[0,89]`，检查全部 74 条字幕中点及 s4 全部 720 帧；B1 字幕、B2 材料连续性、B3 动态节奏全部通过，五维均 **3/3**，必改 0。
- 两版完整解码通过；程序验证必改 0；相关测试 **69 passed**。出片清单与交付闸门的最终结果见 `production/state.json` 和 `delivery/manifest.json`。
- `media_generation_service` 未提供远程 ASR，未做逐句转写回听，不以本地模型替代；管理页已实测中英成片加载、Scene 1／4／7 跳转高亮和播放至结尾，独立审稿人此前也已完整播放两版实际 MP4。

## 音频版本

- 中文预览：`audio/preview/followup237_r05/preview.m4a`，84 秒，SHA256 `90fe1001e08c21e3a93d0f1049f278e945bf68719524ec325743a4fbe4b72f23`。
- 英文预览：`audio/preview/followup237_r05/en/preview.m4a`，89 秒，SHA256 `72485ff11940c5991b007b9c90b4f6a44d47846003ba4d04cc7587a081f79068`。
- 正片按已听审节奏保持中文 84 秒、英文 89 秒；局部语速调整及原始音频备份见 `_internal/final_audio_conform.json` 与 `_internal/final_audio_raw/`。
