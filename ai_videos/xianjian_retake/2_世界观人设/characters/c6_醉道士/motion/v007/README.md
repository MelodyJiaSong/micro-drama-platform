# 酒剑仙 · Unity 工程 v007

这份旧包用于核对原导出。调整手位时，部分动作会在有效时段以外跳变，导出预检也可能丢失手位。编辑和重算请用 [v009](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v009/README.md)。

[下载 C6Motion_J43_v007.zip](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v007/C6Motion_J43_v007.zip)　[当前工程操作说明](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/C6Motion/README.md)　[逐条验收](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/交付核对.md)　[人物主页](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/c6_醉道士.md)

其他版本　[v009](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v009/README.md)　[v008](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v008/README.md)　[v006](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v006/README.md)　[v005](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v005/README.md)

## 打开与核对

将 ZIP 解压到新文件夹，保留目录结构。在解压目录运行以下 PowerShell 命令。历史工程独立打开，避免覆盖工作目录。

```powershell
unity open (Resolve-Path -LiteralPath ".\C6Motion").Path
```

使用 Unity 6000.7.1f1。首开等待 Library 建好后，打开 Assets/Scenes/C6.unity，选中 Motion desk。在 Game 窗口选 16∶9。点 Peak 看关键拍，Frame 每格为 1/30 秒。切换 White 与 Bare 核对姿态和道具，再换正面、侧面、背面、前侧和俯视机位。

这是可编辑的动作替身，含场地和受方占位。人物定妆、实机原片、彩色与白模视频由人物档案单独提供。多人段只核本人的动作和接触点。

## 当前仍使用此版导出的条目

- [k6001　御剑术](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6001_御剑术/k6001_御剑术.md)　山神庙
- [k6005　酒神](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6005_酒神/k6005_酒神.md)　临塔传艺
- [k6006　醉仙望月步](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6006_醉仙望月步/k6006_醉仙望月步.md)　临塔传艺
- [k6007　仙风云体术](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6007_仙风云体术/k6007_仙风云体术.md)　临塔传艺
- [a613　收笑约剑，跨槛离去](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a613/a613.md)　客栈
- [a614　谢绝拜师，拂袖离庙](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a614/a614.md)　山神庙
- [a617　伏案不应](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a617/a617.md)　尚书府
- [a618　近身察看雷灵珠](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a618/a618.md)　林中
- [a620　门前压低声音](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a620/a620.md)　蜀山门外
- [a622　平息争执，劝阻入塔](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a622/a622.md)　临塔劝阻
- [a623　雪地交物，认下师徒](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a623/a623.md)　临塔传艺
- [a624　背身叹别与再问](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a624/a624.md)　雪地告别

## 下载校验

压缩包 80,911 字节，包含 65 个文件。可用下列命令比对 SHA-256。

```powershell
(Get-FileHash -Algorithm SHA256 -LiteralPath ".\C6Motion_J43_v007.zip").Hash
```

`8d12aa72210660dc6b5dd9844314f80c1b4e026b10eb1fd755e8538a38b66c23`
