# Motion Library

独立武打动作积累库。代码负责来源、切片、动作、质检和 RGB MoCap 调用；大型媒体默认写入 `C:\workspace\motion_library`，不进入 Git。

## 使用

```powershell
python -m apps.cli.main init
python -m apps.cli.main status
```

可用 `--data-root` 指向隔离测试目录。`init` 只初始化目录册并把三组既有 `wuxia_demo` 登记为未审候选，不重跑或改写旧工程。

素材入口为 `fetch`、`download`、`probe`、`sheets`、`review-source`、`cut`、`probe-clips`、`recipes` 和 `review-clips`。`fetch --url` 支持 Wikimedia Commons 文件页、含直接 MP4/WebM/Ogv 地址的普通网页，以及本机已有 yt-dlp 可读取的腾讯视频和哔哩哔哩公开视频；普通网页保留 HTML，yt-dlp 来源保留 JSON 元数据和必要下载请求头，许可未声明时只标为内部研究候选。下载核对远端字节数，短下载会失败；再次获取既有 Commons 来源时会把不完整旧文件隔离到 quarantine 后重下。切片候选统一记录 30fps、禁用 RIFE 的 `conversion_recipe`；真实 RGB MoCap 工作仍由引擎的 `RGBMoCapCLI.cmd batch` 串行执行。

`register-motions` 登记真实工作区与产物，`review-motions` 写入自动与视觉 QC。只有实际存在且 SHA 匹配的 Blender 回导、原片/3D 双屏证据，配合自动和视觉通过，才能进入 `approved`。重新提交审查会替换当前证据；已批准产物变更后重新置为视觉待审时撤回批准，旧结论归档保留，不能沿用。

`tools/blender_reimport.py` 由引擎自带的 Blender 4.5 在后台执行，按实际动作关键帧而非 Blender 默认场景范围确定时间轴，双人共享场景取两名人物都有动作的共同区间；`tools/dual_screen.py` 核对回导帧范围与原片时长后，将回导渲染与原片并排编码。含切镜的来源或重建仅覆盖前段的切片，必须在队列的 `leading_shot_clips` 中显式登记，双屏证据记录 `leading_continuous_shot` 和实际覆盖秒数，不能冒充整段覆盖。`tools/build_export_queue.py` 和 `tools/collect_reconstruction_metrics.py` 分别生成官方导出队列和逐段真实收据摘要。双人导出只选择队列中已审查的人物；双人回导预览取双方动作的共同区间。

`tools/blender_sequence.py` 按序列 manifest 的帧范围拼接同一白模，可用 `transition_frames` 对相邻动作做平滑局部骨骼过渡，总帧数必须等于 `frames`；`tools/encode_fight_sequence.py` 编码白模成片、同时间映射的原片参考双屏及转场接触表。`sequences/fight_30s/preview.html` 与 `sequences/fight_30s_v2/preview.html` 是两版 30 秒组合序列的本机播放入口，含实际动作段进度与 3D/对比切换；第二版使用不同的顺序、取帧和 13 段节奏，仍只使用已批准动作。`previews/local_dugu/index.html` 集中展示两个本机独孤九剑视频抽出的三段真实重建双屏，来源、切片、引擎收据、FBX、回导与待审状态均保留。

`tools/blender_sword_sequence.py` 在统一白模时间轴上增加独立剑刃、剑柄和护手，逐帧保存右手驱动的 prop/grip 轨迹，并用近景跟随镜头渲染；该轨迹是估计，不是原片独立物体识别。manifest 设置 `resume: true` 时保留已有帧并只补缺失帧，正常重渲染默认清空旧帧。`tools/run_sword_queue.py` 逐段生成带剑双屏，`tools/build_sword_motion_plan.py` 登记 props/grips 和待审证据，`tools/build_qc_review.py` 只在两者齐全时允许武器进入后续批准流程。`sequences/dugu_sword/preview.html` 是 9 段独孤九剑连续镜头的长串联候选，默认左 3D/右原片，支持纯 3D 和逐段跳转；未独立审、未锁片。

本机浏览入口为 `C:\workspace\motion_library\previews\library\index.html`。左侧分为“连贯成片”“动作素材”和“动作图谱”三层：动作素材按武术流派分组，只展示已有 3D 的动作，支持原片/3D 双屏、状态和类别筛选、搜索及顺序切换；连贯成片集中列出两版 30 秒编排，可在当前页切换 3D/原片对比或进入完整时间轴；动作图谱按地区与流派分组，可查看原尺寸、下载文件、追溯来源许可，武谱动作页可打开所属完整原册。长视频按真实视频流时长定点抽帧，只切连续武打段，文戏、讲解和无关混剪不进入重建。缺文件或无稳定全身段的来源不进入动作库展示；确认不再重建的无切片来源可用 `python -m apps.cli.main delete-sources <source_id...>` 删除目录记录及本仓库数据根目录内的原片、元数据和预览，已有切片的来源会被拒绝删除；切片后画面不合格或重建失败且不留动作时，用 `delete-clips <clip_id...>` 清理切片及其工程、导出和预览，已有动作的切片会被拒绝删除。

图谱用 `python -m tools.fetch_diagrams` 从 Wikimedia Commons 续跑收集，逐张登记来源、许可、本地 SHA 和失败原因；普通大图使用官方 1800 像素缩略图，原文件地址仍保留，PDF 与动态图下载原件。武谱动作用 `python -m tools.render_manual_pages <manual_id> 3,5-8` 抽取指定页并关联原册；这些图片是姿态与顺序参考，不代表已完成 3D 重建。

## 检查

```powershell
python -m pytest -q
python -m compileall -q apps libs
```

规格与验证契约见 `../../specs/development/motion_library/`。
