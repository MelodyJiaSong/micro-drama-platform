---
worker_id: reviewboard
stage: 4
role: validator
level: screen
work_unit_id: fx_screen
status: complete
blockers: []
confidence: high
---

# 特效静帧定点复核

六张图的标题与两处正文共 18 处，均与第三轮对应屏一致，含义正确，静态可读。四张图少了原页眉。若按整屏逐字保留验收，仍需补齐页码或核实合成层会另加页眉。

| 屏号 | 中文、英文原文核对 | 含义与静态可读性 |
|---|---|---|
| l02 | 别通知任何人 / No notifications · 14:00 → 15:00 · 已发给 A、B / Sent to A and B | 两台手机各显示一个信封，突出改时成功却误发通知。青色时间与橙色发送结果分列，箭头和字均清晰。 |
| l05 | 每轮重置 / Reset each run · 日历快照 / Calendar snapshot · 空日志 / Empty log | 左右日历高亮位置相同，符合恢复同一快照的含义。右侧无文字的横线页配合标签可识别为空日志。中英文均缺原页眉 01 / 05。 |
| l15 | 第 2 次运行 / Run 02 · id=17, hour=15 · 未传 notify / notify omitted | 两个实色参数与虚线空位清楚区分已传、漏传，符合口播。两种语言的运行序号正确，均缺原页眉 03 / 05。 |

**版式建议**　英文 l05 的 snapshot、Empty log 和双语 l15 的 notify 字母下缘到达图层最后一行（1920×1080 静帧中 y=708），文字仍能辨认。可将三屏底部标签统一上移 12–16 像素，给下伸字母留余量。

**范围**　只核对本期 renders/fx-boards 中以下六张 PNG 与 engineering_r3/materials 的两份屏幕文字稿对应段落。未核验运动、停留时长、合成页眉或字幕叠加，未改第三轮报告和勾选。

| 文件 | SHA-256 前 12 位 |
|---|---|
| zh_2.png | 94dae8029475 |
| en_2.png | 47e0fcdd0aed |
| zh_5.png | f28726ea9126 |
| en_5.png | b74b86162a72 |
| zh_15.png | c074879fae87 |
| en_15.png | bb6d04e4a202 |
