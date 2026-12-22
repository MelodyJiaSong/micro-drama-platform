# 神舟二十三号中文手动上传说明

## 上传字段

- **标题**：见 `title.txt`
- **简介**：见 `description.txt`
- **标签**：见 `tags.txt`
- **建议可见性**：私享；是否公开由你手动决定
- **语言**：中文（`zh`）
- **类别**：科学 / 教育（YouTube `category_id=27`）
- **面向儿童**：否（`made_for_kids=false`）
- **合成内容声明**：需要声明含合成媒体（`synthetic=true`）

## 文件

- `index.html`：本机发布信息网页，展示视频、封面、标题、简介、标签、发布字段和全部下载入口；当前地址 `http://127.0.0.1:8768/manual_upload_zh/index.html`。
- `t07_shenzhou23_return.mp4`：中文正片，86 秒，1080×1920、30fps、H.264/AAC、48kHz 单声道。
- `t07_shenzhou23_return.srt`：中文字幕，已按新版配音和停顿对齐。
- `cover.jpg`：可选封面，来自已审查的返回舱设计帧，CCTV 返回/出舱现场，不是实验模拟画面。
- `title.txt`、`description.txt`、`tags.txt`：可直接复制到平台。

正片 SHA256：`28e7c836e099c38d9d833c45ce2c02021d4143891e6edb2e5f440ed1a437879f`

## 内容与 AI 使用边界

- 庆祝对象仅为官方确认的既定实验任务完成，不提前宣布近一年暴露后的材料性能结论。
- 中段三段 Seedance 画面均为科学模拟，非样品实拍；真实任务和返回素材来源见片内标识。
- 中文配音由 AI 生成。l04 已换用更慢的新 take，独立听审未再发现明显杂音或毛刺。
- 概念、视觉及中文定点听审均通过，出片清单与 delivery 闸门通过；远程 ASR 未提供，未做逐句转写回听。

这是手动上传材料包，**未执行平台上传，未生成 publish URL**。此前准备的任务 `d0c7b2d2d2b247b18a04d2de5e6a02bf` 未产生 video_id，不需要也不会再次执行。
