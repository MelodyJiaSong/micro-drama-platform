---
worker_id: t21_visual_259
stage: 6
role: validator
status: complete
blockers: []
resolved_in_sample: [EN_V05_CHINESE_LABEL, EN_V05_RIGHT_BLOOD_FLOW_EXPOSED, EN_V05_CELL_REPAIR_EXPOSED]
confidence: medium
candidate: en-9b872c0865d6
---

# 英文 v3 最终编码独立静态复核

独立 Codex，2026-12-06。实际核算视频 `renders/exports/english270/t21_h_pylori.en.english270.v3.mp4` SHA256：`9b872c0865d6be0dcdcf2b28f931635ef619a58c44ee94ec9d81142c78c37f88`，与派单及新 summary 一致。本报告保留先前 41bb 失败报告和 v2 片段报告，不改写其版本结论。

## 结论

本次指定静态范围通过，无 blocker。V05 原「黏液」、右侧 Blood flow 上沿露字及 Cell repair 下沿露字，在实际 v3 编码取样中均未再见；标签完整，未与底部对白字幕叠压。45 个激活字幕时点未见中文残留、可辨乱码、英文标签拼写异常、新增字幕出框或盖脸。字幕重排后在已看画面中未出现新增布局问题。

此结论仅为实际静帧视觉验收；没有听音轨或播放连续视频，不把 ASR 对齐、后期时钟修正或字幕重排记录视为声音／同步已验收。

## 实际看过范围

- `verification_v3/contact_1.jpg` 至 `contact_5.jpg` 全部看完，共 45 个激活字幕单元格；另原尺寸补看 `08_V05.jpg`、`09_V05.jpg`、`28_V17.jpg`。
- `V05_v3_final_contact.jpg` 全 8 格，以及对应 8 张 1280×720 单帧：本镜局部 0.1、3.5、4.65、5.25、11.2、11.8、12.8、14.1 秒。
- `_internal/reviews/native_media/en-9b872c0865d6/` 下 `V04_0.jpg`、`V04_2.jpg`、`V06_0.jpg`、`V06_2.jpg`，4 张 640×360 边界抽帧。

合计实际打开 21 个图片文件、覆盖 57 个取样时点（45＋8＋4；原尺寸复看与 contact 对应时点不重复计数）。未宣称逐张打开其余 42 张激活字幕原尺寸图；它们的取样画面通过 contact 逐格检查。

## 逐页／关键位置证据

| 范围 | 实际观察 |
|---|---|
| contact_1；cue1–9；全片 3.590–68.120 秒；V01–V05 | 诊室字幕在人物下方，未盖脸；胃壁／黏液层字幕完整。cue8 58.720 秒原尺寸确认 Mucus 上部标签和下部对白分离；cue9 68.120 秒原尺寸确认 Cell repair、两处 Blood flow 与下部问句分离，无中文漏字。 |
| contact_2；cue10–18；77.280–135.570 秒；V06–V10 | 细菌、平台及炎症图上的字幕均留在画内；人物主要在左侧或画边，未见字幕压面部。画内词 urease 可辨，未见乱码或混入中文。 |
| contact_3；cue19–27；143.440–223.440 秒；V11–V16 | 胃壁／检测机制与诊室字幕均完整；H. pylori 可辨，未见中文标签。画内图形及人物没有新增文字叠压。 |
| contact_4；cue28–36；231.410–289.680 秒；V17–V21B | 药物机制、细菌、地图画面的字幕完整。cue28 231.410 秒原尺寸可见字幕覆盖一排白圆点的一部分，黑描边仍可读；圆点不是文字，未形成标签叠字，此为此前记录过的非 blocker 拥挤点。其余该页未见出框／盖脸。 |
| contact_5；cue37–45；303.060–374.170 秒；V22–V26 | 症状小图、黑便分叉图和复查机制图与字幕分离；下部英文对白未压到面部，未见中文残留或乱码。V26 后段取样字幕在桌面下部，没有撞到上方胃→药品→日历→呼气袋机制图。 |
| V05 局部 0.1、3.5、4.65 秒 | Mucus 覆盖原中文，框边未见原中文字残笔；有对白时上下分开。 |
| V05 局部 5.25 秒 | 原标签已撤，未留下孤立覆盖框或可辨中文。 |
| V05 局部 11.2、11.8、12.8、14.1 秒 | 逐张原尺寸查看 Cell repair 和右 Blood flow 的所有框边。此前 11.8 秒右框上沿、12.8 秒右框上沿及 Cell repair 下沿的露底已不见；英文文字完整落框，字幕出现时保持下部独立区域。12.8 秒无对白字幕，按句间空档处理，不判缺字幕。 |
| V04／V06 边界 4 帧 | V04 为酸性区域、黏液层及表面细胞；V06 为两人和细菌。未见 V05 补丁带入相邻镜、黑帧或破图；V04_2、V06_0、V06_2 可见英文字幕均未盖脸或角标。没有连续观看转场。 |

## 校验与限制

`_internal/english_delivery270/verification_v3/summary.json` SHA256：`877b028d34b4faadeb71ecdef62f452bcf8a21e32b083af5b6ff40a05fb19a80`。45 张激活字幕单帧的实际 SHA 全部与该冻结 summary 一致；时点和完整逐帧哈希清单可由该文件追溯。下表另外列出所有本次实际打开图片的 SHA，避免用旧图替代 v3。

未逐帧穷举，也未检查所有字幕的入出场过程、实际停留时长、是否与声音同步、语音／术语读法、口型或连续运动。V27 片尾卡不在此次给定激活字幕／边界取样范围，本报告不新增其验收。取样范围无问题不能改写为全片每一帧无中文的证明，或声音／动态／发布已通过。没有改时间线、字幕或素材。

## 实际打开图片 SHA256

路径均相对本期 `edu_videos/tansuo/t21_h_pylori/`。

| 文件 | SHA256 |
|---|---|
| `_internal/english_delivery270/verification_v3/contact_1.jpg` | `12524bf140bcfcf016e7590b7c0f3a1b23b7e403c7fa49082e871799a2cb3681` |
| `_internal/english_delivery270/verification_v3/contact_2.jpg` | `53f5e6b7fe0248d14fc9821d1ebb798c2f59020d10f8ca4cf516763b242d8fca` |
| `_internal/english_delivery270/verification_v3/contact_3.jpg` | `65e8e05979266e197abbfc1a6995372f316440f07aecc7e52b1f7180705fda77` |
| `_internal/english_delivery270/verification_v3/contact_4.jpg` | `e8f486befbb3d490deaa8a4221848207ebf3c5b424fbcaadbcabf1f35828e71f` |
| `_internal/english_delivery270/verification_v3/contact_5.jpg` | `25d0937219e5009bda2ecdf02e88444874de6af5720961fb54eba3042a931798` |
| `_internal/english_delivery270/V05_v3_final_contact.jpg` | `c88c848ade2eea8870a647affb87035fde389de0cec8d609c1b54e2f2c1f5029` |
| `_internal/english_delivery270/V05_v3_final_0.1.jpg` | `52d2e48ed3a9f5735eeb92f91e195c08ea50687efd59e7b0a40479a1177d6b3d` |
| `_internal/english_delivery270/V05_v3_final_11.2.jpg` | `2de798aeec8cbbb4b7ea00f9f6ddebf16966f5ecfe200a2fb1a7998161c87f09` |
| `_internal/english_delivery270/V05_v3_final_11.8.jpg` | `9cdbc658e522f6efea12e35430e398e902aff81617012b80a05490ec11fe7638` |
| `_internal/english_delivery270/V05_v3_final_12.8.jpg` | `e01a3cc089bd418ae6b594bb62b791a42a9cc43cf6540056395afc4148e27d7f` |
| `_internal/english_delivery270/V05_v3_final_14.1.jpg` | `4385663378d95ab7b33acb3015c347f01812fdf247fde7aabbbb3c00b46b7113` |
| `_internal/english_delivery270/V05_v3_final_3.5.jpg` | `49a5ff596668ca96521fdde197c490d5c984d9c4562d76169600d311e6cfb1ad` |
| `_internal/english_delivery270/V05_v3_final_4.65.jpg` | `0e2a860035e5bc97c84b1cbe065b422762295cbf2b3cb4ae3fc132d908fc48b6` |
| `_internal/english_delivery270/V05_v3_final_5.25.jpg` | `b758cd10a287d3fafc8612cf81bd70f95ce201a1b3b0addc4b3057c53747b489` |
| `_internal/reviews/native_media/en-9b872c0865d6/V04_0.jpg` | `851fc331d805f9743ddf36f2fee2b0e35250253b3785ec02882004d8d04d6f37` |
| `_internal/reviews/native_media/en-9b872c0865d6/V04_2.jpg` | `47b9e4b8e7a1c7fe0bd16af11028734095d841e11af4aae56363ea1464ee632d` |
| `_internal/reviews/native_media/en-9b872c0865d6/V06_0.jpg` | `836713cc1b4eb24b8639cda37064b6b60492f2f968c0b26089294487650bc833` |
| `_internal/reviews/native_media/en-9b872c0865d6/V06_2.jpg` | `6cd436700d0b3c5f027c94935a2eaf9cb17d577b049b879b0de742d60afa3b4f` |
| `_internal/english_delivery270/verification_v3/08_V05.jpg` | `bd83083a1c0f2a201e2c149b6d621e57e59dffdb207bf97e2cdf29c6d4272532` |
| `_internal/english_delivery270/verification_v3/09_V05.jpg` | `7c70b97683f6ffc0c2689b840cc5a7953480c2e9816a3cbd36accb98f1a21fa6` |
| `_internal/english_delivery270/verification_v3/28_V17.jpg` | `3e9a23bfae3f7885228ddec0df9dfc6f0323b41dd5132e2c16eaf9f667a1c565` |
