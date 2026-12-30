---
worker_id: facts_assets
stage: pre_generation
role: validator
level: facts_assets
work_unit_id: t01_inside_a_chip_v10.2
status: complete
blockers:
  - "FA278-01：v7_10 当前首帧中林出现三条前臂，需在提交该镜前修正。"
confidence: high
---

# 当前事实与参考资产复核

结论：当前中英文各49句、26镜的事实边界未见重大错误；15张唯一首帧均已实际打开。资产发现1项明确阻断：`v7_10_cutaway250.png` 中林同时有上指、摊手、下指三条前臂，不能作为该镜正式生成首帧直接提交。只需修这一张的人体结构，不要求重写49句。

## 事实范围

| 范围 | 独立核对结果与原始依据 |
|---|---|
| 小开关、按接法共同计算（l10–l18） | 作为MOSFET及逻辑电路的入门描述成立。Intel原文说明用栅压控制通路，并由晶体管组成逻辑门和计算电路。[Intel：The Transistor, Explained](https://www.intel.com/content/www/us/en/newsroom/tech101/the-transistor-explained.html) |
| 分层导线、竖向连接、交叉未必接通（l16–l32） | 与互连和绝缘分层原理一致。Intel制造资料说明在绝缘层中开孔填导体，再制多层互连；Intel技术论文摘要明确14nm互连有13层金属，支持“有些芯片十几层”，不是当前手机产品的精确层数。[Intel制造资料，第12–13页](https://download.intel.com/newsroom/kits/ml50/pdfs/Sand-to-Silicon_22nm-April2015.pdf)、[Intel团队互连论文摘要](https://ieeexplore.ieee.org/abstract/document/7325600) |
| 同一颗处理芯片内分工（l34–l44） | Qualcomm官方说明CPU/GPU/NPU可集成在同一SoC；ISP官方产品说明支持白平衡、曝光、色调和低照度处理。本片用抽象功能区，不声称特定产品版图。[Qualcomm FAQ](https://www.qualcomm.com/snapdragon/what-is-snapdragon)、[Snapdragon 8 Gen 5](https://www.qualcomm.com/smartphones/products/8-series/snapdragon-8-gen-5-mobile-platform) |
| 片内缓存、片外运行内存（l45/l46/l40/l51/l57） | 台词区分成立。Arm官方有SoC内可选system-level cache，Samsung官方把AP die和DRAM分别画出，即便上下叠放仍为不同芯片；l51也明确缓存不是演示里每次必经的固定路线。[Arm SI L1](https://www.arm.com/products/silicon-ip-system/interconnect/si-l1)、[Samsung Mobile PKG](https://semiconductor.samsung.com/technologies/processor/mobile-pkg/) |
| 游戏程序、并行工作（l38/l47/l59/l61） | 是合理的简化例子，未说CPU只能判断、GPU只能画图，未说所有颜色计算都互不依赖；“有些”保留任务依赖边界。[Intel晶体管与逻辑说明](https://www.intel.com/content/www/us/en/newsroom/tech101/the-transistor-explained.html)、[IBM GPU说明](https://www.ibm.com/think/topics/gpu) |
| 制造结尾（l66–l69） | 同一硅基底上逐层图形化、需层间对准，成立；不把制造等同于逐个机械组装。画面是不同制造完成程度的示意，不证明真实制程顺序。[ASML制造说明](https://www.asml.com/en/technology/all-about-microchips/how-microchips-are-made) |

本次使用官方页面原文、Intel原始制造资料和技术论文原始摘要；IEEE文章打开失败，只读取到原始摘要检索结果，未声称阅读全文。未沿用旧审稿签名。研究档案旧数字与旧蒙太奇不是当前49句新增主张。

## 15张唯一首帧实际观察

| 首帧 | 对应当前镜头/台词与观察 |
|---|---|
| v7_01_intro225.png | l01–l02，手机游戏动机；林、凯外形与正式参考一致，未见清晰牌标。 |
| v7_02_intro225_v2.png | l03–l04，走进芯片的想象转场；非真实手机内部尺度。 |
| v7_06.png | 无对白的缩小转场；同两人，通道光迹只可作示意。 |
| v7_07_layers250.png | l10–l11，底部器件与上方连线均可辨；未冒充真实显微图。 |
| v7_09_switch250.png | l14–l15，电控通路的简化模型；本轮不能从静帧断言动态完全无机械运动。 |
| v7_10_cutaway250.png | l16–l17，器件/细线/粗线分层可辨，但林有三条前臂，FA278-01。 |
| v7_10b_device250.png | l18–l19，器件阵列与上方层线；未画为几颗封装芯片。 |
| v7_11_local250.png | l20–l21，竖柱接上下线，支持本句指代。 |
| v7_14_insulation254_blender.png | l26–l27，上下交叉导线有间隔及介质，旁边连接柱作对照，无人物。 |
| v7_15_upper250.png | l28–l29，上粗下细、层间连接可辨；光迹不是电子实际轨迹或实测速度。 |
| v7_16_stack250.png | l30–l31，多层结构，未误画成只有三层；无精确比例凭据。 |
| v7_17_vertical250_v2.png | l32–l33，平面密集连接转多高度示意；不据此认证真实结构尺寸。 |
| v7_19_single262.png | 复用于v7_18/19/20/24/21/25/27/22/23/30/31/32；外层为一块连续承载面，内部抽象区域不是独立封装芯片，没有品牌文字或模块编号；须结合计划已要求的同一块硅/功能示意及缓存非必经路线标注理解。静帧本身不提供12镜各自指向与动作的完成证据。 |
| v7_35_manufacturing250.png | l66–l67，同一底板上各完成程度的层叠结构，是制造过程概念示意，未画机械手逐件装配。 |
| v7_36.png | l68–l69，回桌面，角色一致；桌面黑色外壳是封装外观，不用它证明裸硅形状。 |

对照系列Vision：本轮能支持“里面有什么、为什么难造”的结构与分工理解；生成式首帧没有尺寸来源或可校准比例尺，不能据此给“真实尺度”通过。当前计划和science_overlays的“示意/分工示意/非固定路线”声明有效，但它们尚不是最终视频上屏证据；最终合成时核对既有标注，不为本次49句新增口播限定。

## 角色文件与来源/权利记录

林、凯的四视图均为1672×941，全身正面/四分之三/侧面/背面；林低发髻、无眼镜、灰夹克、琥珀袖条、圆表，凯棕卷发、蓝卫衣、卡其裤、斜挎包，与系列设定一致。未见清晰logo、水印或牌标。逐文件SHA、字节、音频时长见同名JSON的file_inventory。

- 林中文声样：4.2秒，48kHz单声道；凯中文声样：3.650020833秒，48kHz单声道。两份voice.json路径存在，裁切区间长度分别4.2/3.65秒，与现有WAV长度相符；各语言同角色voice_id一致。
- 图像来源：共享请求日志中林G9的结果request_id为`d05205c949f9439880605d63bdef473f`，凯K1为`ef2d0b6e43c94627b4c14f70a4cd84f9`，结果SHA与当前turnaround.png逐字节一致；prompt明确虚构人物、不模仿真实演员/公众人物。
- 声样来源：voice.json声明来自角色Seedance建立视频，现有turntable.mp4可在共享日志找到同SHA下载记录。WAV当前SHA已实测；本次没有重新提取声样，未独立证实裁切后每个采样点与源片完全相同。
- 权利记录：系列README记录虚构人物及用户选角；paid_services.md记录OpenAI图像产出商用条件，以及用户知情保留Dreamina的决定。此为现有来源/权利记录核对，不是对权利的额外担保，也未调用收费工具。

## 不足与结论边界

声音实际听感、说话人音色与整集声音本次未听，未调用本地模型、GPU或ASR，不代签通过。视频尚未生成，动态拓扑、口型、角色漂移、实际示意角标和比例尺不在本报告通过范围。原有`cast/review.json`仍提VoxCPM是历史注记，本次以当前voice.json和系列README为准，不据旧注记调用本地声音生成。

本次文件冻结后由主代理取SHA；FA278-01修复若替换该图，须只复核受影响资产并重绑新SHA，不因局部修图重写事实稿。
