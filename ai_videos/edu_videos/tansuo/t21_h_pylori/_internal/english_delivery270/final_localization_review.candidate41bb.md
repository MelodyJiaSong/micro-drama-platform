---
worker_id: t21_visual_259
stage: 6
role: validator
status: complete
blockers: [EN_V05_RIGHT_BLOOD_FLOW_EXPOSED, EN_V05_CELL_REPAIR_EXPOSED]
confidence: medium
candidate: en-41bb4510d28b
---

# 英文 V05 修复候选独立静态复核：未通过

独立 Codex，2026-12-06。审查绑定视频 `renders/exports/english270/t21_h_pylori.en.english270.mp4`，实际核算 SHA256：`41bb4510d28bc9b4dd34fc88b893a0ed8a871735fcb07bdffb462bda064708dc`，与派单一致。

## 结论

当前候选未通过本地化。原「黏液」在已看时点已被 Mucus 遮净，但 V05 局部 11.8 秒、12.8 秒的右侧 Blood flow 上沿仍露原中文字残笔；12.8 秒的 Cell repair 下沿也露原文字残笔。不能因为标签增加了移动轨迹而记为中文已全覆盖。

所有已看取样中，英文标签与底部 60px 字幕没有直接叠压，也没有盖脸。V04/V05/V06 的指定边界静帧未见黑帧、破图、英文框带入相邻镜或明显人物畸变；这不抵消上述露底 blocker。

## 具体证据

V05 时间为本镜局部秒。坐标基准为 1280×720、左上原点，人工估读 `(x1,y1,x2,y2)`。

| 时点／文件 | 实际可见证据 | 结论 |
|---|---|---|
| 0.1、3.5、4.65 秒；`V05_final_对应时间.jpg` | Mucus 覆盖黏液层原标签；4.65 秒原先「黏液」的位置已只见英文框，没有可见中文残笔。 | 此处修复在取样中有效。 |
| 5.25 秒；`V05_final_5.25.jpg` | 黏液层上无 Mucus 框，也没有原中文残留；底部英文字幕单独显示。 | 未见标签撤下后留下孤立补丁。 |
| 11.2 秒；`V05_final_11.2.jpg` | Cell repair、左 Blood flow、右 Blood flow 三框均可读，未见中文字从边缘露出；底部字幕分离。 | 该取样没有露底。 |
| 11.8 秒；`V05_final_11.8.jpg` | 右 Blood flow 框约 `(810,398,1024,489)`；其上方约 `(856,383,970,399)` 仍有原中文字的白色上部笔画。 | `EN_V05_RIGHT_BLOOD_FLOW_EXPOSED`，必改。 |
| 12.8 秒；`V05_final_12.8.jpg` | 右 Blood flow 框约 `(810,364,1024,455)`；约 `(844,344,977,365)` 的原「血流」上部残笔露在框上方。Cell repair 框约 `(802,8,1030,87)`；约 `(831,86,1009,97)` 又露出其原中文字的下部笔画。 | 同一 Blood flow blocker 复现，并新增 `EN_V05_CELL_REPAIR_EXPOSED`，必改。 |
| 14.1 秒；`V05_final_14.1.jpg` | 三框可读，未见可辨中文露底；底部无对白字幕。 | 尾段这一时点没有露底，但不能代表 11.8／12.8 秒已解决。 |

最小修正：分别修正右侧 Blood flow 与 Cell repair 的遮罩边界／位置轨迹，覆盖源中文字在运镜中的完整包围框并留少量边距；英语字的位置可以独立保持可读。先在 11.8、12.8 秒及这些位置前后取样，确认源笔画都在遮罩内，再输出整片。无需因本问题改声音、对白或其他镜头。主代理已提供下一次调整计划，但本报告不把尚未看图的新参数当成通过证据。

## 前后镜与字幕检查范围

已完整看 `_internal/reviews/native_media/en-41bb4510d28b/` 下 V04/V05/V06 各 `_0`、`_1`、`_2.jpg`，共 9 张 640×360 抽帧：

- V04：黏液层／细胞画面与英文字幕、Schematic 角标；无 V05 英文补丁穿入。
- V05：早段 Mucus，中段无标签，尾段三框均可见；这些三个抽样本身没有显示 11.8／12.8 秒的露底问题，因此不能只凭首中尾三帧放行。
- V06：两人和细菌机制图，底部英文字幕未盖脸，没有 V05 标签带入。

相邻图像中的黏液层／表面细胞可作为共同视觉参照。未播放切镜过程，不声明转场、标签跟踪、口型或动作连续自然。

## 所看图片与保存

实际看过 V05_final_contact 全部 8 格、对应 8 张 1280×720 单帧及上述 9 张相邻镜抽帧，共 18 个图片文件、17 个取样时点（contact 是同 8 时点的重复排版）。图内 V05 时间为 0.1、3.5、4.65、5.25、11.2、11.8、12.8、14.1 秒；相邻镜三时点按文件 `_0/_1/_2` 定位，未获取其秒数，不编造时间。

为防后续修复覆盖同名素材，这 18 个实际看过的图片已按原字节复制到仓库根目录 `.audit/adhoc_agents/2026-12-06/t21-english270/spawns/localization/candidate41bb_frames/`；下表文件名即对应归档名。原始路径分组：V05_final 系列在 `_internal/english_delivery270/`，其余在上述 native_media 目录。没有修改源图像。

本候选失败报告另存为 `final_localization_review.candidate41bb.md`，与当前报告及审计 `output_final.candidate41bb.md` 同文；后续新候选不得覆盖这份失败原件。

本结论只覆盖列出的静态时点。没有听音频、播放连续视频、核验口型／声音同步或每条字幕停留时长，不冒记动态或声音通过。

## 图片 SHA256

下表为实际查看文件的本地 SHA256，归档副本与原图已核对一致。

| 文件／归档名 | SHA256 |
|---|---|
| `V05_final_contact.jpg` | `5f6a3902111b05285028220a53b122354037d4fef9f1e3b16539d27ccbb74dee` |
| `V05_final_0.1.jpg` | `fd3c60b03f6a81b06eb9b1f8564f305ef1e56c76685a26b83244ba3d0e365fb3` |
| `V05_final_11.2.jpg` | `425873aee7730c6c3423ad01e566f492c03b3f5732e6fb1ad779ad5b0c6604d6` |
| `V05_final_11.8.jpg` | `429f26ed20bc1213921e5bdf0db7662cd7896c2601b5c425c1d19acbd65d2606` |
| `V05_final_12.8.jpg` | `c4a5732886c89724d7ba7871ab826afc774ee249836175322bc55737b1268eb3` |
| `V05_final_14.1.jpg` | `b6af0226dffe11fad9b484b9c9481f39d5f76e3a24cc2762b237a43f764d91d8` |
| `V05_final_3.5.jpg` | `262d4c8344e48cc2bf2e48605c3f663a28967c1bd2b8e348ba6f57567f29485e` |
| `V05_final_4.65.jpg` | `53a9cebbaf9ba750a40b7ef045c42e860fa10fb7573e8513167f6388bb18c9af` |
| `V05_final_5.25.jpg` | `e393a24a442f141df82f3884ea4a6b6b2f69172e3f108a7cc3eec51d8b015a0b` |
| `V04_0.jpg` | `069156047e3e9d6e8b7752cb2c9f612b00a64452e0845caa66ffe736c53a65fe` |
| `V04_1.jpg` | `469f52649a1d65c30560a029ffda7bd90618bee659b4689d6f7d6fa7e7cf7418` |
| `V04_2.jpg` | `5e0ed79fb37d3b6ba9a1ddd270cdaf1128d4164ef6be821e3b86cf4a3a7a1b28` |
| `V05_0.jpg` | `00bfce6b664a84b98d493d9897057a48f7dcaf86bb3beca13d1130aee14728ee` |
| `V05_1.jpg` | `34146343c180f39b0931da9c76cbbed9936c6b42b94dee6f5613024df48d9965` |
| `V05_2.jpg` | `452c87bc01263d1ac2e89e86bda15ee338d8997399311f216be5cb29a0ac3eff` |
| `V06_0.jpg` | `699bf57cd273c1c3a1bc000fcee96bc0eb5f727d83974faeea34633dcd3a2711` |
| `V06_1.jpg` | `cd9a29264176ca08198ab0e11079c54479a38726e5a2c8700a78661dbeb3c310` |
| `V06_2.jpg` | `3622ffd92f8054f20493f102dec03d9e22514bb91f69ddf08cfdd9674f6a8ee9` |
