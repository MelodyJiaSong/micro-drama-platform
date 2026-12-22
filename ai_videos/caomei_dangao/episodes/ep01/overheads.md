# ep01 镜头平面图（overhead）索引

> 生成物：`python tools/shot_overhead.py --all ai_videos/caomei_dangao/episodes/ep01`。改走位 ＝ 改各镜 `planning/overhead.toml` 重跑。
> 这一层只定「镜头与人各自在哪、往哪走、几秒到」；动作细节与形状在 shot blend 层。**这里点头之后才做 shot blend。**
> 每镜两张：`_overhead.png` 给人审，`_overhead_ref.png` 给 Seedance。默认所有镜头 **previz 免**，`_ref` 图直接当运动与几何参考上传；只有 `[meta] previz = true` 单独要的镜才渲 previz MP4（复杂镜判据只作提示，见 `previz_triggers`）。

| 镜 | 状态 | 审阅图 | Seedance 图 | previz |
|---|---|---|---|---|
| scenes/s1/shots/st1 | ✅ | [st1_overhead.png](scenes/s1/shots/st1/planning/st1_overhead.png) | [st1_overhead_ref.png](scenes/s1/shots/st1/planning/st1_overhead_ref.png) | 免：默认不做 previz，overhead 图足够 |
| scenes/s1/shots/st2 | ✅ | [st2_overhead.png](scenes/s1/shots/st2/planning/st2_overhead.png) | [st2_overhead_ref.png](scenes/s1/shots/st2/planning/st2_overhead_ref.png) | 免：默认不做 previz，overhead 图足够 |
| scenes/s1/shots/st3 | ✅ | [st3_overhead.png](scenes/s1/shots/st3/planning/st3_overhead.png) | [st3_overhead_ref.png](scenes/s1/shots/st3/planning/st3_overhead_ref.png) | 免：默认不做 previz，overhead 图足够 |
| scenes/s1/shots/st4 | ✅ | [st4_overhead.png](scenes/s1/shots/st4/planning/st4_overhead.png) | [st4_overhead_ref.png](scenes/s1/shots/st4/planning/st4_overhead_ref.png) | 免：默认不做 previz，overhead 图足够 |
