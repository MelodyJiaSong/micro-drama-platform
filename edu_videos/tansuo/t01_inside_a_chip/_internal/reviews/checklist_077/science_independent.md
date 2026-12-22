---
worker_id: chip077_final_fact
stage: scientific-review
role: validator
status: complete
blockers: []
confidence: high
---

# follow-up 077 独立科学终审

审稿人：独立Codex子代理chip077_final_fact；非图像或讲稿作者。2026-11-21。只写本报告，未改图、讲稿或台账，无收费调用。

结论：本次范围内无科学blocker。双语54句全文、claims、科学叠字契约、当前plan及指定14张静态科学图通过科学审查。六张机制简图更新后已再次逐张view_image复看；已实际增加增强型N沟道、栅压相对源、S=0/D正。以下结论不代表音频、动态、整片或最终叠字已审。

## 检查证据

- l27–l41：增强型N沟道语境正确。VGS是栅相对源，保持VDS>0；源向漏的琥珀电子箭头正确，约定电流应反向。蓝色电场从正栅指向硅，电子受力相反；绝缘层完整，未把电子画成从栅穿层注入。关态硅连续，没有机械断口。l41明确漏电非零。详图补充栅漏电非零但非主要通路，不与口播冲突。
- 当前plan v3_13要求保持两端电压、只升栅压，先展示开态再接l32反应；v3_18明确栅驱动回零而非悬空。其物理条件正确。静帧没有证明这些动作已经发生。
- inverter_math_r1：P接VDD、N接地，公共输入接两个栅、公共输出接两个漏；高输入P关N开输出低正确。array_signal_math_r1：前级输出接后级两栅，稳态1→0→1正确。开缝表示等效通断，不是器件材料机械移动。plan要求同一输入高低双状态、输出稳定后比较，合理。
- nanosheet_thickness_screen双语图：6nm尺确实跨硅片上下表面，不是栅长或源漏间距。当前plan v3_23先量厚度再在l50显示晶格局部窗，不提前显示答案。旧atom_thickness_math_r1注明Si[001]及a/4。金刚石硅沿[001]的原子平面投影间距a/4≈0.1358nm；6/(a/4)≈44.19个间距，“几十层/约44层”可作模型数量级说明，不等于精确44个球直径或d001=a。
- 先进纳米片模型必须保持示意、非桌面样品实测语境。l25及八张简图有对应标注；并未断言桌面手机样品经实测采用该结构。魔法表按用户设定直接进入，无须解释幻想。
- l03“有的手机芯片上百亿”正确，本轮另核Apple官方A15近150亿作为实例；未重新验证台账历史A17的精确数量。
- l12–l24是所选倒装BGA展示模型语境；有源面朝板、互连绝缘与选定通孔在文本和计划中合理。本次没有逐张复审所有旧封装/角色图，不能将本报告当作全图库通过。

## 必须保留的最小语境

1. 增强型N沟道、栅压相对源、两端电压保持以及S零/D正。六张更新简图已落实；后续不得因减字删除。
2. 关态漏电由l41口播承担；制作保持源漏供电回路，栅回零不悬空。不得将蓝电场画成粒子流或让电子从栅穿介质进入沟道。
3. 6nm仅本模型片厚；晶格局部窗保留[001]方向与模型限定，先进结构非样品实测。旧原子图“44层”应在最终呈现中理解为约数。
4. CMOS仅比较有效逻辑高低和输出稳定后的结果。传播延迟、通断时序和最终声音均未审。

当前材料满足文本/静图科学条件；动态及最终合成仍需另验。后续若改图或删必要限定，本报告相应范围失效。

## 非阻断建议

claims C_l39的“正源漏偏压”宜写成“漏相对源为正（VDS>0）”，避免VSD误读；同条check和实际图当前已明确VDS，非口播blocker。

## 本轮核验主源

- Toshiba MOSFET结构与工作，VGS与VDS不同作用：https://toshiba.semicon-storage.com/ap-en/semiconductor/knowledge/e-learning/discrete/chap3/chap3-7.html
- T. H. Lee MOS物理原讲义：https://www.ee.columbia.edu/~kinget/EE6312_S05/docs/MOS_Device_Physics_Tom_Lee.pdf
- Hamburg大学CMOS教学：https://tams-www.informatik.uni-hamburg.de/applets/cmos/
- CODATA 2018原论文Table XXXIII，硅a=0.5431020511nm：https://physics.nist.gov/cuu/pdf/RevModPhys.93.025010.pdf
- Princeton硅金刚石结构教学，结合FCC与basis坐标推导a/4（不是NIST直接声称44层）：https://www.princeton.edu/~maelabs/mae324/glos324/crystalstructure.htm
- IEEE IRDS 2022技术路线，而非本桌面产品测量：https://irds.ieee.org/images/files/pdf/2022/2022IRDS_MM.pdf
- Apple A15官方历史实例：https://www.apple.com/newsroom/2021/09/apple-introduces-iphone-13-and-iphone-13-mini/

## 实际审阅输入SHA-256

14张图均实际view_image；六张重生成机制简图另复看。绑定下列当前文件，不扩大到音频/动态/未列图像。

- `script.md`：`92676a8e6514e64f80bfa5e0432bd0bd0c956b44135bd9196ab90f69c455a139`
- `script.en.md`：`16a7333357077211e160ccff0afb408e27d75ff101a69bc84ea0a7f26dfd5a38`
- `claims.json`：`0913cf4c58c29c8a50ddd712e0d20cd9926681e349bdcdebd7306cafd88c581d`
- `storyboard/science_overlays.json`：`b9a601e5abdee23a3ef88b8fab0502cb31fedce83be7d41ef6fcc396fc11bb4d`
- `storyboard/plan_v3.json`：`9e41daa6b494ce772660692aedbae4e72a7757ba6de885dbd3bb394c95b6c234`
- `storyboard/frames/mechanism_off_v3.png`：`462ea87cd70e3542245b37ab67ff3a771e08a5d229c90bcba3b0e2f0f7d4712e`
- `storyboard/frames/mechanism_on_v3.png`：`8694b34cc62a4a5e34ae719a9affd093d9a8d0acddd36d54f1e76930dcdfdcc9`
- `storyboard/frames/mechanism_field_v3.png`：`78eebcb65b35c60f1de492ce2ca9f14073469b94c40ede456d95133a195dea48`
- `storyboard/frames/atom_thickness_math_r1.png`：`43902c8ad5a8473414206d6a9337ea63d5e7da34b2e6b80603b54386c66938e6`
- `storyboard/frames/inverter_math_r1.png`：`73b6ea45d3fbf3fa929a71b7bf3ed7300bef9274aab04e8d59348765a405047c`
- `storyboard/frames/array_signal_math_r1.png`：`380b71901e90040fea8d91346b20a1a6d897caa40b88c7486cafbab6179e59b2`
- `storyboard/frames/mechanism_off_screen_zh.png`：`238bc0ce07acd5b3144721ce71ca699aed760dbe5405a3b6246aceaf350d54e7`
- `storyboard/frames/mechanism_off_screen_en.png`：`04c1984e85d742f7c7a3490136e40a7ac201882a473fdb1685d937eae962b2d2`
- `storyboard/frames/mechanism_on_screen_zh.png`：`b5e6cf9760503bd58649ff4974a0eaaa3321f17d935426c2fa53e383a8fad0ec`
- `storyboard/frames/mechanism_on_screen_en.png`：`2edf59143c9c1ed3b442eec2a31f28c481ebc73e280696c358130efbb8cbf772`
- `storyboard/frames/mechanism_field_screen_zh.png`：`9bf328018cc8da39010d937e4a7b0c80eea629fa7f63730ee5e483e97a91bb09`
- `storyboard/frames/mechanism_field_screen_en.png`：`f6f555337109e57a6b0d19622b4f489d7f78e98ee32280204dc296477d4419a5`
- `storyboard/frames/nanosheet_thickness_screen_zh.png`：`37509839d5eceb98e11b50ab6deaee94f393511a1d4e8887bd1f0e114c6d0ed9`
- `storyboard/frames/nanosheet_thickness_screen_en.png`：`26e999e8c14296135394a75fd238546a2400af0814a0d24243f350e829aea2f9`

## 计划局部补审（2026-11-21）

已复核v3_03、v3_04、v3_11当前action：同一书房/托盘连续性无科学冲突；到达纳米示意时不提前显示电子流，把首次通断留给v3_13，与先认结构再观察开关的科学顺序一致。无新增blocker。仅更新上表plan_v3.json指纹；其他所列文件逐一复算SHA未变，沿用此前实际审查，未声称重新审阅未变内容或完成动态制作。

## 最终资产路径绑定补记（2026-11-21）

核对v3_03引用frames/watch_depart_v3.png、v3_04引用frames/shrink_tray_v3.png；对应科学动作与既审文本要求一致。本次仅重绑plan指纹以记录两处资产路径替换；新图连续性由观众独立审查，本审稿人未将这两张新图冒充已完成科学看图。其他已绑定科学输入逐一复算SHA均未变，沿用冻结结论，不重审或扩大其范围。
