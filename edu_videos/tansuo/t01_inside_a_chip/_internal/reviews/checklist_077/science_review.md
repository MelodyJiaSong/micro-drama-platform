---
worker_id: chip077_science
stage: script
role: validator
work_unit_id: t01_inside_a_chip_077
status: complete
blockers: [independent_visual_review_pending]
confidence: high
---

# 科学设定独立审查：中文 v3

审稿人：独立 Codex 子代理；2026-11-21。初审结论：**fail，修订后复核**。最新修复结果见文末；以下初审证据保留，不冒充当前结论。只审事实与科学呈现，不把用户允许的魔法缩小当科学错误；未审动态视频或尚未提供的新版分镜。

## 输入指纹

| 输入 | SHA-256 |
|---|---|
| script.md（标题中文v3） | 74b714a910d7640d414dad934ba4e2b5a35b2df1705182e61f7c871a7238852b |
| claims.json（仍标v2.7） | 190175853c512eed9df1c170e8a136c22929698565611312829663d2ec4bf6af |
| research/dossier.md | 7f514002d881db7766ee49b5978a9b5529b263a428189e82f1228ce345d13711 |

另读 edu_videos/README.md、系列 README 与共用约定。历史事实档案只提供证据线索，旧审查不自动覆盖 v3。

## 逐项审查

| 项 | 判定 | 当前证据、问题及最低必要处理 |
|---|---|---|
| 魔法表直接缩小 | pass | 作者设定，经用户允许；不要求补现实可实现性解释。l25仍须区分科学示意与光学实拍。 |
| SCI01：l29–41 器件、偏压和电子来源 | fail / 必改 | l35只有“正电压”，未限定增强型N沟道及相对源极；没有源漏偏压，就不能把形成通道等同已出现持续电流。“硅里的电子吸到这边”容易画成孤立硅片内原有电子原地搬运。固定图注与电路可承担限定；至少一句/动画说明源端补入与两端偏压。[东芝操作说明](https://toshiba.semicon-storage.com/ap-en/semiconductor/knowledge/e-learning/discrete/chap3/chap3-7.html)明确分别施加VDS和VGS；[Thomas Lee MOS Physics讲义](https://www.ee.columbia.edu/~kinget/EE6312_S05/docs/MOS_Device_Physics_Tom_Lee.pdf)说明反型层电子由源或漏提供。 |
| SCI02：l37–41 电场、绝缘层与漏电 | fail / 必改 | l37正确；l38“不是电流穿过”得到l39绝对肯定，且l41只在关闭后说漏电，不能明确消除“栅漏电绝对为零”的含义。最小改l38为“所以，主要是电场隔着绝缘层控制电子？”；l41保留关态漏电。[东芝电气特性](https://toshiba.semicon-storage.com/info/TPCA8120_application_note_en_20230209_AKX00063.pdf?did=13415&prodName=TPCA8120)分别定义栅漏电与漏极截止电流，二者不是同一通路。不能画电子从栅穿绝缘层来补沟道。 |
| SCI03：手机实例与纳米片混指 | fail / 必改 | 开篇同一手机样品，l25只说“放大的示意”，不能说明后续换成先进纳米片结构与路线图尺寸；dossier第3、7节已要求蒙太奇声明。在首次纳米片示意醒目标“先进纳米片结构示意，非桌面手机芯片实测”；展示样品仍可保持故事连续。[IBM原始介绍](https://research.ibm.com/blog/2-nm-chip)是GAA研究器件；[IRDS 2022](https://irds.ieee.org/images/files/pdf/2022/2022IRDS_MM.pdf)是技术评估路线图，不是某手机产品拆解。 |
| l49–51：6nm、几十层 | pass（口播）/ 画面待审 | l50已明确“按这个模型、沿这个方向”，量级成立。硅金刚石结构沿[001]相邻原子面投影间距a/4；6÷(0.5431020511÷4)≈44.2。图注明确“6nm：本模型片厚，沿[001]约44层”，不可把一个球直径当a/4，也不可说所有6nm片恰44层。[NIST硅晶格参数](https://physics.nist.gov/cuu/pdf/RevModPhys.93.025010.pdf)；[IRDS路线图](https://irds.ieee.org/images/files/pdf/2022/2022IRDS_MM.pdf)。不把厚度叫制程节点或栅长。 |
| l45–48：反相器高低电平 | pass（口播）/ 画面待审 | l46明确“这一组”，不泛指单管或所有电路。画面须有互补P/N两管、电源VDD/GND、共用输入栅节点与共用输出节点；高/低指有效逻辑电平、输出在传播延迟后稳定，不能把任意中间电压画成理想立即翻转。[汉堡大学CMOS示范](https://tams-www.informatik.uni-hamburg.de/applets/cmos/)给出输入高时P关N开、输出接地，输入低时相反。 |
| l12–24：封装、焊球、互连 | pass（选定样品语境） | 可按正面朝板的封装讲，不能画成所有封装必然如此。交叉导线靠绝缘隔离，选定通孔连接，口播已准确。依据档案C04/C06及[Intel制造原始图解](https://download.intel.com/newsroom/kits/chipmaking/pdfs/Sand-to-Silicon_22nm-Version.pdf)。层数和线宽应按示意，不从旧图借历史层数当当前产品实测。 |
| l03：上百亿开关 | pass | 谨慎写“有的”，不是所有手机芯片；保持历史手机SoC实例口径即可，无需新增“最新”主张。本轮未重新获取Apple发布会原始视频，具体190亿数字沿用研究档案证据但不要求加入现稿。 |
| l25：普通可见光分不清 | pass | 语境为纳米器件细节，不否认人眼可看见整颗芯片。保留“普通”与“示意”。 |
| l56：一批一批制造 | pass | 不说逐个安装，且没有把各层工序说成一次完成，适合作为后续制造期引子。[Intel制造图解](https://download.intel.com/newsroom/kits/chipmaking/pdfs/Sand-to-Silicon_22nm-Version.pdf)。 |
| SCI04：当前事实台账 | fail / 必改 | claims.json仍标v2.7；C03 l11写头发、C10 l46写栅距，和v3对应句完全无关，且含大量已删句。须保存历史后建立当前句号与事实、来源、适用范围的对应；不能仅修改note宣称已覆盖。 |

## 最小修订包

不要求把半导体术语堆入对话，允许清晰固定图注、电路图与动画共同完成解释。

1. l35可改：“看外面包着的这一层，叫栅极。把它的电压升高，电子就会聚到里面，形成一条容易导电的通道。”画面明确“增强型N沟道示意”“VGS：栅相对源”，关态VGS=0，开启VGS>Vth，演示一直保持VDS>0。
2. l38可改：“所以，主要是电场隔着绝缘层控制电子？”
3. l39可改：“对，电子从源极这头补进来。两头已经加着电压，通道一形成，它们就能通过。”画面标源/漏，电子从S向D，若显示约定电流则D向S，不能混用箭头。这里以已指定正VDS方向为前提，不推广源漏永远只有一种角色。
4. 纳米片首现标明先进结构示意与非桌面样品实测；6nm仅标沟道片厚与晶向。
5. l41“撤掉”表现为VGS回零，不是栅悬空；不是物质、晶格或所有电子消失，只是易导电通道减弱至关态并保留微小漏电。
6. 重建claims映射；收到新图与图注后，再核上述呈现条件。本文结论只绑定以上指纹。

## 复核范围

新版分镜、science_overlays.json、英文稿均尚未审。静帧可检查器件连接与标注，不能证明电子运动方向、栅压切换、输入输出延迟等动态表现通过。


## 077修复及自检回执（当前）

本轮按主代理授权直接修复claims与科学图，因此新增图属于审稿人自改、自检，**不是独立视觉审通过**。未修改双语讲稿；初审全文备份在 `.audit/adhoc_agents/2026-11-21/chip-checklist-077/before/science_review_initial.md`。

| 问题 | 当前处理 | 结论范围 |
|---|---|---|
| SCI01 | 三张图明确增强型N沟道、VGS相对源、VDS保持正值、源端供给电子、电子与约定电流反向；当前l39明确两头已有电压 | 台词+图注设计修复，自改图待独立视觉审 |
| SCI02 | l38改成主要是电场；图中区分栅漏电和关态源漏漏电，蓝色场箭头朝硅、不画电子穿绝缘层 | 语义及图示自检通过 |
| SCI03 | 三张图均醒目标非桌面手机样品实测；overlays绑定首次示意及6nm段 | 需主代理装入当前分镜，最终播放尚未审 |
| SCI04 | 54句分别登记54条事实/对白项，保留旧台账备份 | 句号集合、重复、SHA程序核对通过 |

已实际逐张看图：off、on、field均1920×1080；减号字体缺字已修复后全部重看。检查硅连续、栅/绝缘层/硅顺序、纵向与横向剖面一致、栅场方向、源漏方向及文字无遮挡。未把示意电子点当定量分布，未声称无漏电。为完整解释而使用的技术文字较多，后续独立视觉审还应检验观众阅读负荷；这些图首先作为科学制作基准。

### 当前指纹

| 路径 | SHA-256 |
|---|---|
| script.md | 92676a8e6514e64f80bfa5e0432bd0bd0c956b44135bd9196ab90f69c455a139 |
| claims.json | 0913cf4c58c29c8a50ddd712e0d20cd9926681e349bdcdebd7306cafd88c581d |
| storyboard/science_overlays.json | 2c5484f1420a1c435d250ec6fb4392c82d431389ce8fdab18ccd78630435ed88 |
| storyboard/mechanism_v3.py | 17479ed61d7167cdb6eda7397698269bd2a75b480a45da05e6d395a38b85f7a4 |
| storyboard/frames/mechanism_off_v3.png | 462ea87cd70e3542245b37ab67ff3a771e08a5d229c90bcba3b0e2f0f7d4712e |
| storyboard/frames/mechanism_on_v3.png | 8694b34cc62a4a5e34ae719a9affd093d9a8d0acddd36d54f1e76930dcdfdcc9 |
| storyboard/frames/mechanism_field_v3.png | 78eebcb65b35c60f1de492ce2ca9f14073469b94c40ede456d95133a195dea48 |

尚未审：英文配音与双语画面适配、原子晶格图、反相器实际画面、新分镜完整播放、动态电子轨迹和传播延迟。science_overlays按line_ids绑定，分镜shot ID由主代理重建后接入。四项仓库检查已执行：配置、8项skills、工作流11组292源通过；followup报告其他会话/历史待补及本次077仍待主代理收尾，未改这些条目。
