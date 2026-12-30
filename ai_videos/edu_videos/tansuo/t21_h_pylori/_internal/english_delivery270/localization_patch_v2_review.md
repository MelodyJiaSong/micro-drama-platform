---
worker_id: t21_visual_259
stage: 6
role: validator
status: complete
blockers: []
resolved_in_sample: [EN_V05_RIGHT_BLOOD_FLOW_EXPOSED, EN_V05_CELL_REPAIR_EXPOSED]
confidence: medium
scope: V05.v2_segment_static_samples_only
---

# V05.v2 片段静态修补复核

独立 Codex，2026-12-06。实际核算片段 `renders/english270/localized/V05.v2.mp4` SHA256：`2cb438b26552044d0fed0b5440c0acf6e87584e1232bf1e2cfdc6bf925583c3a`，与派单一致。仅只读看图，没有改素材。

结论：本次 8 个取样时点的后段标签修补通过，无静态 blocker。原先右侧 Blood flow 上沿露字及 Cell repair 下沿露字，在 v2 的相同时点未再观察到。此为片段结论，未绑定尚未交审的新整片；41bb 失败报告独立保留，不因 v2 通过改写。

## 实际覆盖与证据

完整看 `V05_v2_contact.jpg` 八格，并逐张看对应 8 张 1280×720 原尺寸单帧。局部时间：11.1、11.5、11.8、12.2、12.8、13.2、14.1、14.8 秒。合计 9 个图片文件、8 个取样时点。

| 时点 | 原问题位置与实际观察 |
|---|---|
| 11.1、11.5 秒 | 取样范围起端：Cell repair 与左右 Blood flow 均完整落框，框外未见可辨中文字。 |
| 11.8 秒 | 逐一看右 Blood flow 的上沿与两侧，原先露出的中文字上部残笔已不见；Cell repair 边缘也没有可辨中文露出。 |
| 12.2 秒 | 原修补区域随画面位置变化仍完整遮挡，没有新增残字。 |
| 12.8 秒 | 对照此前失败时点：右 Blood flow 上方及 Cell repair 下沿均未再见原中文字残笔。英文 Cell repair 与 Blood flow 完整可读。 |
| 13.2、14.1 秒 | 左右 Blood flow 和 Cell repair 边缘未见中文露出，指引线为可见细线／端点，不当作文字残留。 |
| 14.8 秒 | 取样范围末端三标签均在画内，没有文字裁切或新增可辨中文残留。 |

本次图像中没有人物，也没有最终整片的底部对白字幕／Schematic 角标，因此不据此宣称合成后标签与 60px 字幕已经复核。没有检查本镜前段 Mucus，也没有看相邻镜的新整片边界。

## 限制

未播放连续视频，不能保证取样间所有帧均无露底，也不判断标签运动是否平顺。未听声音、审口型或核验音轨。本片段 8 时点结果支持进入整片编码；新整片须另绑定最终视频哈希，复查修补处与字幕合成，不能直接给未交审整片通过章。

## 图片 SHA256

以下文件均相对 `_internal/english_delivery270/`，均已实际看图并核算本地 SHA256。

| 文件 | SHA256 |
|---|---|
| `V05_v2_11.1.jpg` | `79f5e0e641ef547487638b1a3dfae2bcafddfd8297ed00da20ee7a09ddaa07d4` |
| `V05_v2_11.5.jpg` | `8f245be9936ff7c03a72779da0fc93375730c39ca63f8ef6993b4b091365ab4d` |
| `V05_v2_11.8.jpg` | `fbeb25875363ebb1cbae948e60eef911f04e57fe7f1d8b2761cf94936f7996ff` |
| `V05_v2_12.2.jpg` | `15ae031199b34b6b8d7d4e319536f4cff92777cfa51cf0f965b3dfec4e7e37be` |
| `V05_v2_12.8.jpg` | `54ae7861acda51753ec4bd9b0cc22c2f1729d8704c697bc89fe68ef454d3f60d` |
| `V05_v2_13.2.jpg` | `0f7156021e12162fd90ed47adebfe37c01093bbcfe0e92b54045cedc42d80b70` |
| `V05_v2_14.1.jpg` | `db7f2d220f0ed442dedfeeda21e4adb0e29d8b71b72889403538d58c3fb08444` |
| `V05_v2_14.8.jpg` | `5a52e5b6f728d3678b5f54fd5cdae6722b3126b7f3112fb4c15a1971e9bf139e` |
| `V05_v2_contact.jpg` | `c21d2f62f2606a177f7b7c4ec407af0fd35a08c86313b017f999a1c1ccf563d8` |
