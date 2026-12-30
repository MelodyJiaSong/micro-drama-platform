# 酒剑仙 · Unity 工程 v005

仅供还原初审意见和早期动作。当前条目均已换版，勿将这里的姿态或光效用于新镜头。

[下载 C6Motion_J43_v005.zip](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v005/C6Motion_J43_v005.zip)　[当前工程操作说明](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/C6Motion/README.md)　[逐条验收](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/交付核对.md)　[人物主页](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/c6_醉道士.md)

其他版本　[v009](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v009/README.md)　[v008](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v008/README.md)　[v007](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v007/README.md)　[v006](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v006/README.md)

## 打开与核对

将 ZIP 解压到新文件夹，保留目录结构。在解压目录运行以下 PowerShell 命令。历史工程独立打开，避免覆盖工作目录。

```powershell
unity open (Resolve-Path -LiteralPath ".\C6Motion").Path
```

使用 Unity 6000.7.1f1。首开等待 Library 建好后，打开 Assets/Scenes/C6.unity，选中 Motion desk。在 Game 窗口选 16∶9。点 Peak 看关键拍，Frame 每格为 1/30 秒。切换 White 与 Bare 核对姿态和道具，再换正面、侧面、背面、前侧和俯视机位。

这是可编辑的动作替身，含场地和受方占位。人物定妆、实机原片、彩色与白模视频由人物档案单独提供。多人段只核本人的动作和接触点。

## 当前仍使用此版导出的条目

无。当前动作请见 [v009](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v009/README.md)。

## 下载校验

压缩包 74,549 字节，包含 65 个文件。可用下列命令比对 SHA-256。

```powershell
(Get-FileHash -Algorithm SHA256 -LiteralPath ".\C6Motion_J43_v005.zip").Hash
```

`6b13140fbf6f6de5fbfa1bcff608d3d0f8f5de2b823bf8df84206d7825ce18aa`
