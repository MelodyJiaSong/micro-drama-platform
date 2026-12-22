# EP01 出片前事实核查 · v7

## 用户决定

- 方案 A：整侧打开直接登车；闭合悬浮安静离站。
- 画幅 9:16，时长 4＋10＋4＝18 秒，无对白、无旁白；悬浮约 10 厘米为概念设定。
- 视频授权原话：「好的，出片吧直接720p」。

## 当前材料

- `story.json`、`filming.json`、`storyboard_v7.png` 为同一版。
- 三位乘客三视图：`characters/c1_赭黄旅人/views/`、`c2_背包旅人/views/`、`c3_拄杖老人/views/`；逐张看图确认人物、服装、方向与手杖。
- 空车站：`background/future_city_ep01/bg1_未来高架车站/` 与 `bg1-1_登车视角/`；逐图确认无列车、无人、无文字。
- 列车锚点：`props/p1_未来概念高铁/p1-1_正面.png`。
- 三镜首帧、overhead、prompt 与资料包已生成；`shot_pack.py check` 为 `ok 3`。

## 机检

- `audience_check.py --module story|filming`：齐全。
- `filming_lint.py`：通过。
- `shot_junctions.py`：2 个接点，0 个疑点。
- `shot_overhead.py --all`：3 镜，0 blocker、0 warning、previz 要 0。
- 总时长：4＋10＋4＝18 秒，符合 12–30 秒；st1 因 Seedance 最短 4 秒由 3 改为 4，st2 由 11 改为 10。

## 音频

- `audio_preview.py from-filming` 已生成 18 秒静音时间轴；没有台词，不调用声音模型。
- 文件：`audio/preview/en/preview.m4a`，浏览器实测可加载，时长 18.1 秒，音量检测均值与峰值均约 −91 dB。
- 页面：`/episode-preview?path=ai_videos/weilai_keji/episodes/ep01&audio=1&lang=en`。
- 用户明确豁免本次音频听审：「不用管音频了，直接出片吧」；不生成额外声音，也不使用本地GPU或本地模型。

## 独立审查

- 冷眼观众 `decisions/audience_v7.md`：结论可出片。
- 第 2 轮出片前审查单 `reviews/ep01_20261122-200429_pregen_r2/`：11 项完成，35 条问题均已登记处理，`conclude --accept-fixes` 收轮为可出片，并已记录用户720p正式条授权。
- 默认审查轮次已改为最多 2 轮，本集不再开第 3 轮。
- 用户已确认 720p 正式条，音频项按「不用管音频了」放行。
