# 酒剑仙 · Unity 工程 v009

**要改动作，打开这一份。** 七招和十四段表演都在同一场景。每次先选一条，再调时间、机位和分层。旧版视频按原样保留，当前工作工程为 v009。

[下载 C6Motion_J43_v009.zip](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v009/C6Motion_J43_v009.zip)　[当前工程操作说明](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/C6Motion/README.md)　[逐条验收](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/交付核对.md)　[人物主页](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/c6_醉道士.md)

其他版本　[v008](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v008/README.md)　[v007](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v007/README.md)　[v006](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v006/README.md)　[v005](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/motion/v005/README.md)

## 打开与核对

将 ZIP 解压到新文件夹，保留目录结构。在解压目录运行以下 PowerShell 命令。历史工程独立打开，避免覆盖工作目录。

```powershell
unity open (Resolve-Path -LiteralPath ".\C6Motion").Path
```

使用 Unity 6000.7.1f1。首开等待 Library 建好后，打开 Assets/Scenes/C6.unity，选中 Motion desk。在 Game 窗口选 16∶9。点 Peak 看关键拍，Frame 每格为 1/30 秒。切换 White 与 Bare 核对姿态和道具，再换正面、侧面、背面、前侧和俯视机位。

这是可编辑的动作替身，含场地和受方占位。人物定妆、实机原片、彩色与白模视频由人物档案单独提供。多人段只核本人的动作和接触点。

## 重开实测

在空目录解压下载包，使用 Unity 6000.7.1f1 打开场景，重算 21 条、共 6,252 帧。零偏移、只改视线和有效时段外的双手均保持原位。统一探针单侧满幅约 58.95 毫米，半幅约 29.48 毫米。自定义导出再测醉仙封魔大法、空中落剑救场和饮酒表演，修改只在所选时段内生效。

v009 修复导出后的预览状态。分别在设坛 U520 和林中 U250 播放、饮酒表演 U87 暂停，三次都用四分之一倍速并勾选循环。导出返回后，所在帧、播放或暂停、速度和循环都与导出前一致。21 条的姿势、相机、接触、兵器与画幅记录同 v008 逐帧一致。

林中先留剑，U215 从上沿只露鞋，U228 看到整身，U242 右脚承重。入画时地面投影出现得略快，合成时可把影子单独缓入。

## 逐项选择

这份工程可以打开全部条目。原导出列指彩白双片实际来自哪一版。原包只供核对，修改时统一打开本页的 v009。相机默认全景，动作 U 号从零开始。

| 动作 | 时段 | 帧范围 | 原导出 | 打开双版 |
|---|---|---|---|---|
| [k6001 御剑术](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6001_御剑术/k6001_御剑术.md) | 山神庙 | U0–743 | v007 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6001_御剑术/ref/unity/v007/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6001_御剑术/ref/unity/v007/white.mp4) |
| [k6002 醉仙封魔大法](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6002_醉仙封魔大法/k6002_醉仙封魔大法.md) | 尚书府 | U0–1061 | v008 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6002_醉仙封魔大法/ref/unity/v008/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6002_醉仙封魔大法/ref/unity/v008/white.mp4) |
| [k6003 空中落剑救场](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6003_空中落剑救场/k6003_空中落剑救场.md) | 黑蜘蛛 | U0–353 | v008 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6003_空中落剑救场/ref/unity/v008/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6003_空中落剑救场/ref/unity/v008/white.mp4) |
| [k6004 飞仙术](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6004_飞仙术/k6004_飞仙术.md) | 蜀山途中 | U0–707 | v008 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6004_飞仙术/ref/unity/v008/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6004_飞仙术/ref/unity/v008/white.mp4) |
| [k6005 酒神](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6005_酒神/k6005_酒神.md) | 临塔传艺 | U0–257 | v007 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6005_酒神/ref/unity/v007/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6005_酒神/ref/unity/v007/white.mp4) |
| [k6006 醉仙望月步](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6006_醉仙望月步/k6006_醉仙望月步.md) | 临塔传艺 | U0–191 | v007 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6006_醉仙望月步/ref/unity/v007/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6006_醉仙望月步/ref/unity/v007/white.mp4) |
| [k6007 仙风云体术](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6007_仙风云体术/k6007_仙风云体术.md) | 临塔传艺 | U0–215 | v007 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6007_仙风云体术/ref/unity/v007/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/skills/k6007_仙风云体术/ref/unity/v007/white.mp4) |
| [a611 门柱边讨一口](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a611/a611.md) | 客栈 | U0–173 | v006 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a611/ref/unity/v006/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a611/ref/unity/v006/white.mp4) |
| [a612 接壶饮尽，起身一次](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a612/a612.md) | 客栈 | U0–197 | v006 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a612/ref/unity/v006/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a612/ref/unity/v006/white.mp4) |
| [a613 收笑约剑，跨槛离去](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a613/a613.md) | 客栈 | U0–185 | v007 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a613/ref/unity/v007/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a613/ref/unity/v007/white.mp4) |
| [a614 谢绝拜师，拂袖离庙](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a614/a614.md) | 山神庙 | U0–182 | v007 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a614/ref/unity/v007/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a614/ref/unity/v007/white.mp4) |
| [a615 河上浮睡与上岸醒转](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a615/a615.md) | 京城 | U0–215 | v006 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a615/ref/unity/v006/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a615/ref/unity/v006/white.mp4) |
| [a616 闻香辨气，点齐四物](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a616/a616.md) | 尚书府 | U0–197 | v006 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a616/ref/unity/v006/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a616/ref/unity/v006/white.mp4) |
| [a617 伏案不应](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a617/a617.md) | 尚书府 | U0–131 | v007 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a617/ref/unity/v007/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a617/ref/unity/v007/white.mp4) |
| [a618 近身察看雷灵珠](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a618/a618.md) | 林中 | U0–173 | v007 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a618/ref/unity/v007/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a618/ref/unity/v007/white.mp4) |
| [a619 化蝶后反省旧誓](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a619/a619.md) | 化蝶后 | U0–212 | v006 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a619/ref/unity/v006/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a619/ref/unity/v006/white.mp4) |
| [a620 门前压低声音](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a620/a620.md) | 蜀山门外 | U0–164 | v007 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a620/ref/unity/v007/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a620/ref/unity/v007/white.mp4) |
| [a621 笑荐门人](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a621/a621.md) | 殿中 | U0–143 | v006 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a621/ref/unity/v006/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a621/ref/unity/v006/white.mp4) |
| [a622 平息争执，劝阻入塔](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a622/a622.md) | 临塔劝阻 | U0–221 | v007 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a622/ref/unity/v007/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a622/ref/unity/v007/white.mp4) |
| [a623 雪地交物，认下师徒](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a623/a623.md) | 临塔传艺 | U0–260 | v007 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a623/ref/unity/v007/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a623/ref/unity/v007/white.mp4) |
| [a624 背身叹别与再问](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a624/a624.md) | 雪地告别 | U0–251 | v007 | [彩色](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a624/ref/unity/v007/color.mp4)　·　[白模](http://127.0.0.1:8766/file/ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/actions/a624/ref/unity/v007/white.mp4) |

## 下载校验

压缩包 83,259 字节，包含 65 个文件。可用下列命令比对 SHA-256。

```powershell
(Get-FileHash -Algorithm SHA256 -LiteralPath ".\C6Motion_J43_v009.zip").Hash
```

`752d8de7ffd35da80018b0c08e1fd7bcb9dfe38299510efb5ca6965273152159`
