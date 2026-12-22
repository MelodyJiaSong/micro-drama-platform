---
worker_id: concept190
stage: 6
role: validator
level: concept
work_unit_id: t04_three_review190_final_r2
status: partial
scope_status: passed
full_status: incomplete
blockers: []
confidence: high
---

# final_r2 局部一致性复核：scope-pass / full-incomplete

本人 `/root/concept190` 沿 final_r1 同链，仅复核本轮当前文件与上一轮已通过文本范围的一致性，以及 l23–l24 新抽帧中的标题答案。没有重做全面审查或选题兴趣评分，旧报告未修改。

## 当前文件与概念链

当前双语脚本 SHA 与已审 R2 保持一致。中文 74、英文 69 个字幕 cue 的 ID、所属句号、起止、显示文字及 `spoken` 字段，逐项与 final_r1 完全一致；两种语言仍为 l01–l25、l29、l30 共 27 句，顺序不变。影片总时长仍为中文 211 秒、英文 207 秒。

当前 SRT 及 ASS 的 Caption 层去除样式、空白、换行后，与当前时轴字幕文本逐项一致。时轴声明的唯一显示换行变化是英文 `l23_c1`：现在两行分别为 “The concrete options here are” 和 “Deepal's two AI LiDAR editions,”，AI LiDAR 留在同一行。没有改变概念、句段数量或时序。

l17 的否定仍与被否定的说法处于同一 cue：中文 `l17_c4` 127.358–132.880 秒，英文 `l17_c4` 118.391–122.940 秒，文本与换行均未改变。其初轮实际帧结论保留为 final_r1 证据；本轮没有重新看 l17 新帧，不能宣称本轮另做了 l17 动态审查。

## l23–l24 新抽帧

中文抽看 170.272、173.199、175.577、177.267、181.800、185.533 秒；英文抽看 163.194、166.585、170.457、175.100、178.983、182.750 秒，共 12 张当前成片抽帧。

双语可见具体两款 AI 激光版、限时 14.99 万元 / 149,900 元起、厂商所称交付领航和泊车辅助、正式星驰软件以后升级、免费升级与免订阅费承诺、后续收费细则未知。中文本轮抽帧直接可见 2027 年；英文相应 2027 cue 的文本及时序与上一轮一致，本轮抽样没有恰好覆盖该 cue，因此只做文本继承，不宣称英文 2027 这一新帧已另看。

英文 163.194 秒实际可见 AI LiDAR 在同一行，标题答案未被拆坏或替换成旧版泛泛核对指令。已抽看范围没有发现新增概念必改。

## 当前版本与结论边界

已核对双语当前影片、脚本、时轴、ASS 与派发 source bindings 的 SHA。12 张所看新帧与 frame proofs 的 SHA 一致，详细绑定见本人 record。

- 中文当前影片 `renders/exports/three-review190-r2/video.zh.mp4`，SHA256 `f15d346f9249e4b9bcd657246fb9a9da3786315528423a6020b101682c1105cf`。
- 英文当前影片 `renders/exports/three-review190-r2/video.en.mp4`，SHA256 `afa587419896c2b47fb099c49d2d61da558dc67f94100824c3657d842e861934`。

当前字幕文本、顺序与重点可见标题答案的局部范围 passed，无该范围 blocker；完整成片仍 incomplete。未验实际听声、发音、混音、声画同步、连续动态和全片逐帧字幕可见性；没有将价格画面或重复机位修复扩展成本人新的全面视觉通过。未向工具登记 `content.final`。未改成片、字幕、时轴或脚本。
