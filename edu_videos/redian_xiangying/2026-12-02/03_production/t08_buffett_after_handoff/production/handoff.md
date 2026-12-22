# 模块3交接 · 等待整期音频听审

## 当前可 review 产物

- 中文音频预览 **v03，89秒、8段**：`audio/preview/v03/preview.m4a`
- 英文音频预览 **v02，68秒、8段**：`audio/preview/v02/en/preview.m4a`
- 中英讲稿：`script.md`、`script.en.md`
- 竖屏分镜：`storyboard.json`；16张双语设计图：`previews/design/`
- 事件映射：`production/event_map.json`；设计参考：`production/design_references.json`
- 音频解码与浏览器验证：`production/audio_preview_validation.json`

## 听审入口

本机管理应用端口 **5174**：

- 中文：`/episode-preview?path=edu_videos/redian_xiangying/2026-12-02/03_production/t08_buffett_after_handoff&audio=1`
- 英文：`/episode-preview?path=edu_videos/redian_xiangying/2026-12-02/03_production/t08_buffett_after_handoff&audio=1&lang=en`

两版均已实测整段解码、浏览器播放和跳转。远程ASR不可用，未做逐句转写，也没有用本地ASR代替；音色、读音、停顿和节奏仍须用户实际听审。

## 已通过的检查

- 用户已确认模块2详细方案 **v3 / R2＋V2主体＋V1收束**。
- 概念表达：r06通过，四维3/3，必改0。
- 中文口语：r04通过；英文口语：r02通过；均覆盖8/8段。
- 视觉设计：r03通过，16张设计图及真实原文裁片复核，必改0；实际动态尚未审查。
- `pre_audio`热点版本闸门通过。
- 出片清单：vision/story/dialogue/audience/truth/filming/assets共7项complete；**audio与release仍pending**。

## 版本与失败处理

- 中文v01为108秒、v02为96秒，均因超过60—90秒目标未交付；v03压缩并重新审查后为89秒。
- 英文v01在第6段任务`285c72bd-85f1-536a-b39b-a54886461c87`明确失败且无产物；中文v02第6段任务`31b62b9e-a33b-5b11-babb-0c07a14889cd`同样失败且无产物。两次均查询原ID后才记录重试，没有换供应商或盲目重发。
- 英文v02为68秒；成功片段复用，未重复生成。

## 当前边界

**尚未渲染视频。** 用户听审并明确确认本次出片前，audio/release保持未完成，不进入候选成片渲染。后续仍需实际成片的内容与视觉复核、机器验证、用户锁片与终混批准。

用户如认可两版音频，可回复“音频通过，开始出片”；如需修改，请指明语言和s1—s8段号。
