# 模块3制作交接 · 神舟二十三号返回（follow-up 237 / 239 / 243）

当前为 **r07 用户反馈修复版双语竖屏候选**：真实视频、训练照片和 Seedance 主画面已放大，中文 l04 已换用更慢、干净的新配音，拼接造成的声画错位已修复。概念、视觉终审及中文定点听审均已通过，必改清零。未锁片、未终混；中文私享发布由用户另行授权，旧候选及旧审查保留作历史版本，不继承为新版通过。

## 本次修订

- 真实视频、训练照片与 Seedance 主画面统一由 **952×1080 放大到 1040×1160**（约 9%），位置由 `(64,140)` 改为 `(20,100)`；横屏真实素材完整 fit，不裁掉人物或实验信息。字幕和来源底栏保持独立。
- 中文 l04（38—50 秒）使用同一音色的新媒体服务 take，原始 11.064 秒、去首尾静音后 10.644 秒；不再加速，也不叠加降噪滤镜。s4 从 10 秒延长到 12 秒，后续段统一顺延 2 秒，中文总长 **86 秒**；英文配音及 **89 秒**时间轴不变。
- l04 新任务 ID：`d288672b-4280-506a-b33c-c00d0424b0c4`，回执 **12 credits**。四组中文字幕按新 take 的真实停顿对齐，未使用本地模型或本地 ASR。
- 中途发现 concat demuxer 造成画面拉长和声画错位，已改为逐段 `fps=30, setsar=1, setpts=PTS-STARTPTS` 后拼接。原尺寸定点帧确认 l04 对应 s4、后续段及两版片尾均正确；两版均恢复 **1080×1920、30fps**。
- 此前修订保持不变：中段实际采用 s4a/s5a/s5b 三段 Seedance 科学模拟；s2/s3/s6/s7 使用真实任务或返回视频；s3 只保留前 3 秒训练照片；结尾庆祝官方既定实验任务成功、祝贺中巴合作并欢迎回家，不提前宣布材料结论。

## 当前候选成片

| 版本 | 时长 | 画幅 | SHA256 |
|---|---:|---|---|
| 中文 `final/t07_shenzhou23_return.mp4` | 86 秒 | 1080×1920，30fps | `28e7c836e099c38d9d833c45ce2c02021d4143891e6edb2e5f440ed1a437879f` |
| 英文 `final/t07_shenzhou23_return.en.mp4` | 89 秒 | 1080×1920，30fps | `478ce96228c1fb9cfd4bbead2f751047ddf8da2cd3aeb6b7e3e1e67237654a43` |

两版均 H.264／AAC、48kHz 单声道，完整解码通过；实测综合响度中文约 −16.1 LUFS、英文约 −16.2 LUFS。`preview.json`、`preview.en.json` 与两份 SRT 已更新。预览入口：`/episode-preview?path=edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return`，英文加 `&lang=en`。

## 审查与验证

- 设计阶段三审及事实边界沿用已通过记录；台词文本未改。
- 中文 l04 定点听审 `_internal/reviews/language_zh_audio_r06/report.md`：原中文口语审稿人实际回听新旧干声及成片，确认新 take 更从容，未再听到旧版明显杂音或毛刺，四组字幕同步，必改 0。
- 实际成片概念审 r07 `_internal/reviews/content_final_r07/report.md`：同一独立审稿人重新查看两版，确认 r06 声画错位消除，成功限定、真实素材身份和科学未知边界不变，四维 **3/3/3/2**，必改 0，已登记。
- 视觉动态审 r07 `_internal/reviews/visual_final_r07/report.md`：同一独立视觉审稿人重新完整播放两版，确认七段声画对应、放大无裁切遮挡、s4 全部 780 帧连续、片尾落版正常，五维均 **3/3**，必改 0，已登记。
- 两版完整解码通过；程序验证必改 0；相关测试 **69 passed**。出片清单与交付闸门的最终结果见 `production/state.json` 和 `delivery/manifest.json`。
- `media_generation_service` 未提供远程 ASR，未做逐句转写回听，不以本地模型替代；管理页已实测中英成片加载及 Scene 跳转高亮。

## 音频版本

- 中文新 l04：`audio/repair/l04_r06/lines/l04_s2.wav`，SHA256 `df4b24dc9d79794c6540c2b79de40141685f1c3c36174a8d82bb4dbae339f046`。
- 中文修复整轨：`audio/repair/l04_r06/zh_voice_86.wav`，86 秒；其余六句沿用已听审配音。
- 英文整轨继续使用已听审的 89 秒版本，未重新生成。
- 历史预览和原始音频保留在 `audio/preview/` 与 `_internal/final_audio_raw/`；本次修复参数、静音边界及回执见 `audio/repair/l04_r06/repair.json`。

## 中文手动上传材料

- 用户已明确只需准备手动上传材料，不要求代理执行平台上传。中文正片 SHA256 为 `28e7c836e099c38d9d833c45ce2c02021d4143891e6edb2e5f440ed1a437879f`。
- 本机发布信息网页：`http://127.0.0.1:8768/manual_upload_zh/index.html`，已实测视频播放、标题/完整简介复制、八个文件下载及 ZIP 下载。
- 目录 `delivery/manual_upload_zh/` 含中文 MP4、SRT、可选 `cover.jpg`、`title.txt`、`description.txt`、`tags.txt`、`metadata.json` 和 `upload_notes.md`，标题、简介、标签、私享建议及合成内容声明已备齐。
- 打包文件：`delivery/t07_shenzhou23_return_manual_upload_zh.zip`，SHA256 `4aba47ff9bcb4a5a58ee3acb7c6087f9906f1a1c58dabfb37f26414526ace195`。
- 未执行平台上传，未产生 publish URL；此前准备的任务 `d0c7b2d2d2b247b18a04d2de5e6a02bf` 未产生 video_id，不再执行。

## English publishing kit

- 原生发布资料页：`http://127.0.0.1:5174/publish?path=edu_videos%2Fredian_xiangying%2F2026-11-30%2F03_production%2Ft07_shenzhou23_return&lang=en`，沿用血脂期 `publishing/manual_en/package.json` 的结构与交互。
- `publishing/manual_en/` 含 TikTok / YouTube 双平台标题、简介、标签、章节、合集和手动步骤；`publish.txt` 汇总可复制文案。
- 已分别生成 YouTube 16:9（1280×720）和 TikTok 9:16（1080×1920）英文封面，均使用真实 CCTV 返回素材。平台切换、完整文案复制、视频播放、双封面及全部下载已实测通过；未执行上传。
