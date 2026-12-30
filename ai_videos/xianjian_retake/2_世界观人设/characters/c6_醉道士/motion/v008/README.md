# 酒剑仙 · Unity 工程 v008

保留三条原导出和手位修正。导出后若要保留预览速度、循环与播放状态，请使用 [v009](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v009/README.md)。

[下载 C6Motion_J43_v008.zip](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v008/C6Motion_J43_v008.zip)　[当前工程操作说明](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/C6Motion/README.md)　[逐条验收](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/交付核对.md)　[人物主页](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/c6_醉道士.md)

其他版本　[v009](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v009/README.md)　[v007](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v007/README.md)　[v006](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v006/README.md)　[v005](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v005/README.md)

## 打开与核对

将 ZIP 解压到新文件夹，保留目录结构。在解压目录运行以下 PowerShell 命令。历史工程独立打开，避免覆盖工作目录。

```powershell
unity open (Resolve-Path -LiteralPath ".\C6Motion").Path
```

使用 Unity 6000.7.1f1。首开等待 Library 建好后，打开 Assets/Scenes/C6.unity，选中 Motion desk。在 Game 窗口选 16∶9。点 Peak 看关键拍，Frame 每格为 1/30 秒。切换 White 与 Bare 核对姿态和道具，再换正面、侧面、背面、前侧和俯视机位。

这是可编辑的动作替身，含场地和受方占位。人物定妆、实机原片、彩色与白模视频由人物档案单独提供。多人段只核本人的动作和接触点。

## 当前仍使用此版导出的条目

- [k6002　醉仙封魔大法](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6002_醉仙封魔大法/k6002_醉仙封魔大法.md)　尚书府
- [k6003　空中落剑救场](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6003_空中落剑救场/k6003_空中落剑救场.md)　黑蜘蛛
- [k6004　飞仙术](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6004_飞仙术/k6004_飞仙术.md)　蜀山途中

## 下载校验

压缩包 83,023 字节，包含 65 个文件。可用下列命令比对 SHA-256。

```powershell
(Get-FileHash -Algorithm SHA256 -LiteralPath ".\C6Motion_J43_v008.zip").Hash
```

`96595ad3caf0726d014f7cc1ae01f70402787a565ee6c22ef6bd39139e8eb88b`
