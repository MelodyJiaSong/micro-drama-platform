---
worker_id: chip078_science
stage: scientific-review
role: validator
status: complete
blockers: []
confidence: high
---

# follow-up 078 独立科学终审

审稿人：独立 Codex 子代理 chip078_science，2026-11-21。仅提出意见及写报告，没有修改作者讲稿、台账或画面；无收费服务调用。旧过程报告保留在 `science_review.partial.md`。

**结论：当前双语46句、事实台账、29镜动作契约及下列11张实际看过的静图，在本轮范围内没有未处理的科学 blocker。** 这是文字与静态构图审查完成，不是音频、动画、最终叠字或成片通过；没有逐张复审整套旧封装、人物和互连图库。

## 实际审阅与结论

| 范围 | 复核证据与结论 |
|---|---|
| 双语 l01–l15 | 上百亿限定为部分手机芯片；封装内硅、焊球供电/信号、导线层间绝缘与指定位置跨层连接成立。没有宣称所有焊球用途相同。 |
| 双语 l16–l32 | 普通光分不清纳米细节后进入示意；固体不机械开合，电子分布随栅调压改变，源端补入并通过；两端供电保持，关闭有少量漏电。增强N沟道、栅相对源、VDS>0及非悬空控制留在制作契约，足以限定实例，无须把工程符号搬回观众画面。 |
| 双语 l24–l25 | 英文已改为回形针在玻璃另一侧，去除了through glass的穿越歧义；下一句明确实际晶体管使用电场。只比喻隔层作用，不把磁力与沟道形成等同。 |
| 双语 l34–l38 | 当前以手机屏幕作为协作结果的例子；明确有整套电路及屏幕端控制，不再用一个反相器冒充整次计算，也不声称所看单管直驱一个像素。 |
| 双语 l39–l47 | 6nm仅量模型硅片厚度，几十层明确是模型说明；直接在硅上批量制作而非逐个塞入，作为制造下集入口合理。 |
| claims与动作契约 | l28已明确漏相对源为正；l36/l38补显示主源；l41已分清44层、43间距与44.2个间距。磁铁两侧关系、观察窗展开/收起及后期标记已写入plan和sidecar。 |

## 实际看图

- `off_state_r1.png`：硅片连续，栅/绝缘剖面存在，少量暖点没有形成机械断口。
- `electrons_gather_r1.png`：单片剖面中暖电子在硅侧，未画成穿过绝缘层注入。与三片器件切换须执行计划中的局部放大，不能把器件形变成另一种结构。
- `insulator_r1.png`：完整浅色隔层包住硅、外侧深色栅，适合逐层指示。
- `nanosheet_r1.png`：三片连续硅连接两端，环绕栅与隔层用剖切显露。
- 双语 `nanosheet_thickness_screen`：6nm尺跨硅片上下表面，并标结构示意、非桌面样品实测；不是栅长或工艺节点。
- `atoms_public_v4.png`：换Noto字体后已再看；44层位置点阵，球不是硬原子尺寸。代码四层basis与金刚石硅[001]投影位置相符；44平面中心跨43间距约5.84nm，与约6nm及“几十层”的数量级说明一致，不能当精确实测。
- `public_overpass_v4r2.png`：短联想窗口内两条道路上下交叉，实际导线背景与窗口可分；桥墩不等于通孔，汽车不等于电子，计划已约束。
- `public_teamwork_v4r2.png`：多组实体器件及互连，局部亮区可作为协作示意，不是逻辑真值图或已经验证的实际电路布线。冷色局部光是提示关注区域；不能据此新增“同一公共栅下三片纳米片分别独立开关”的解说。
- `public_magnet_v4.png`：一块玻璃、一枚回形针与磁铁；静构图的两侧关系仍不够直观，须按已补契约拍成两侧贴近对齐、沿面跟随，不能悬浮、穿玻璃或搭链桥。本报告认可其作为带执行约束的关键构图，不声称静帧已证明隔层动作。
- `public_pixels_v4.png`：彩色点组成叶形，未画单管直连像素。厚边框有现场挂屏的观感，当前已用强制腕表开/关观察窗、观察窗字幕约束最终表达；不能取消这些动作后沿用本结论。

## 主源与推导边界

1. [Toshiba：MOSFET结构与工作](https://toshiba.semicon-storage.com/ap-en/semiconductor/knowledge/e-learning/discrete/chap3/chap3-7.html)：本轮重新查阅，支持栅源电压形成沟道、源漏偏压另外维持导电条件。磁铁比喻是教学设计，不声称厂家推荐该比喻。
2. [Samsung Display：Display Driver IC](https://global.samsungdisplay.com/29091)：已打开原页；支持l36的图像信号经驱动到面板子像素，以及l38的子像素共同生成画面。所示处理器GAA管与面板TFT不被说成同一器件。
3. [Analog Devices：TFT LCD、OLED与Micro-LED显示基础](https://www.analog.com/en/resources/analog-dialogue/articles/automotive-displays-part-1.html)，Display Panel Architecture及Pixel Drivers：已打开原页，支持像素/子像素的颜色亮度组合、面板驱动电路；不同面板发光或调光方式不同。当前台词没有断言所有屏幕都自行发光。
4. [Princeton：金刚石晶体结构](https://www.princeton.edu/~maelabs/mae324/glos324/crystalstructure.htm)与[NIST CODATA2018](https://physics.nist.gov/cuu/pdf/RevModPhys.93.025010.pdf)：本轮重新查阅；a/4投影层间距由FCC加(1/4,1/4,1/4)基元推导，结合硅晶格常数求数量级。claims只列NIST，完整推导来源补在本报告；NIST不直接给出“44层”。

## 留待动态与成片验证

保持源漏供电、仅调栅、电子不穿介质、关态漏电、三片到单片局部匹配、比喻退出、观察窗开关及字幕、原子固定位置扫光，都只是已审执行契约，仍须在实际视频中验证。状态亮起不代表所有器件同时翻转；不追踪一颗电子从芯片飞到屏幕。原子扫光也不表示晶格剥离。

四项仓库检查已显式执行：配置同步、skills、工作流目录通过；follow-up check通过并提示其他会话/历史及进行中条目，未把提示称为全部已收尾。

## 实际输入 SHA-256

以下为本次审阅后冻结指纹；修改相应输入则该范围需复核。只绑定本轮实际阅读或看图文件，不绑定未审音频、视频或派生时间轴。

- `script.md`: `8416671a1ec2e2423cfe3d6784b56f92d8880d6dcb99d4f6039ee143e6a8fcdf`

- `script.en.md`: `147307bf22e17caa5f09e1941ee9390db8cd5c172bcdf00dda771034e4fb0a00`

- `claims.json`: `a5f3475bd3ab3ef98f8bd8a975cf2818e82da817659fc6e66bde4ded6e916d65`

- `storyboard/plan_v4.json`: `643c938f45cbaa2c50e7cfe48e06d96974260b15015fdac45734c0ad0724c737`

- `storyboard/science_overlays.json`: `79d7c050a7d1a5a9584f25d9fb176b3ae8a8611ffd98d06d72e992996ffc6c47`

- `storyboard/atoms_public078.py`: `dea863c4cdcdfb27a8d4f0274a4c828708a5c4436960609b83dcc4111c93bb15`

- `storyboard/frames/off_state_r1.png`: `25f026838a3d11222f0f304165f47069cac9724f66dd561b3e9537a51a7e08b7`

- `storyboard/frames/electrons_gather_r1.png`: `673e1f3427ddfd3a5dbae92a22bbaf3b29bca397e9c4a7fdf106580320d2a9d5`

- `storyboard/frames/insulator_r1.png`: `f67dd02191a5a62928ecb1ed7be4dc78391949686a2998f63a36dc5fe5ceb4a0`

- `storyboard/frames/nanosheet_r1.png`: `51a22d69f8b5c054053d6c960916d53aaf2c3dd6a2b14e12a58a91e9a4d8173a`

- `storyboard/frames/atoms_public_v4.png`: `0d04db196e2f8df949b8e2cc6069a4085948a0dc8f997856f7d80c82f921cdb3`

- `storyboard/frames/nanosheet_thickness_screen_zh.png`: `37509839d5eceb98e11b50ab6deaee94f393511a1d4e8887bd1f0e114c6d0ed9`

- `storyboard/frames/nanosheet_thickness_screen_en.png`: `26e999e8c14296135394a75fd238546a2400af0814a0d24243f350e829aea2f9`

- `storyboard/frames/public_overpass_v4r2.png`: `9ba0fcda373d5bc92a16e896cafd62ad52face927790dfed04b9060531f540c0`

- `storyboard/frames/public_teamwork_v4r2.png`: `3511329612707449e98b5f6c63fc6edf362f94e3df32508b9e917a032cf94a13`

- `storyboard/frames/public_magnet_v4.png`: `e25b0e5e933de6e743415bb2bc21e3280dffb25e2122b2f4d2e35f6e0321b565`

- `storyboard/frames/public_pixels_v4.png`: `e88e077cce151d2ed4e35455e74d10c80083b4709c5d21e9352e7920630a2407`
