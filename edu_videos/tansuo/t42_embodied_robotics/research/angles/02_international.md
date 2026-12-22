# 角度二：国外路线——模型、平台、制造与工业集成

研究核对日：2026-12-19。

## 美国：前沿模型与全栈平台突出，但同样要过制造与运维关

| 证据 | 能说明什么 | 不能说明什么 |
|---|---|---|
| Gemini Robotics 2.5 超过200种任务测试；Apollo 2 在 Mercedes-Benz 两条汽车产线配料验证达96%成功率 | 模型、任务学习和真实工厂验证开始连接 | 96%是特定任务与场景的验证，不是通用机器人总成功率，也不是无人监督证明 |
| Figure Helix 的 S1/S2 架构；Figure 03 为感知、触觉、家庭和制造重新设计 | 模型、传感器与硬件共同迭代 | 技术架构先进不证明长期可靠性或商业回报 |
| Figure 到2026年4月累计交付超过350台 Figure 03，展示1台/小时节拍；用真实车队暴露长尾故障 | 制造、运维、数据回流形成闭环；量产开始带来真实故障分布 | 350是累计交付，1台/小时是展示节拍，不等于全年持续平均产量或客户自主工作量 |
| NVIDIA Cosmos / Isaac / GR00T / Jetson 连接仿真、模型、边缘计算和工业伙伴 | 美国有强平台与开发生态，可服务全球机器人公司 | 平台存在不等于每个部署都有效 |
| Agility Digit 在 GXO 累计搬运超过10万料箱，宣布扩至更多站点，预计2027年初开始部署 | 真实任务量与商业部署存在 | GXO同时说尚未实现人形机器人ROI；任务量不等于单位经济性 |

来源：[Google](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/)、[Figure量产](https://www.figure.ai/news/ramping-figure-03-production)、[NVIDIA](https://nvidianews.nvidia.com/news/nvidia-and-global-robotics-leaders-take-physical-ai-to-the-real-world)、[GXO分析](https://www.therobotreport.com/agility-robotics-expands-gxo-logistics-partnership-expand-digit-humanoid-deployment/)。

## 欧洲：不是“落后”，而是工业集成、客户验证与安全话语权较强

- Mercedes-Benz 与 Google/Apptronik 的验证发生在德国 Sindelfingen 与匈牙利 Kecskemét 的真实生产线。[Google](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/)
- BMW 在美国 Spartanburg 工厂使用 Figure 02 支持超过30,000辆 BMW X3 的生产，Figure 03 接着进入物流排序场景。正确表述是“支持这些车辆的生产”，不是“机器人独立制造3万辆车”。[BMW](https://newsroom.bmwgroup.com/global/bmw-group-advances-the-use-of-physical-ai-in-production-with-figure-03-project-in-spartanburg/)
- FANUC、ABB、YASKAWA、KUKA、Universal Robots 等现有工业机器人企业正在把 NVIDIA 仿真和边缘计算接入虚拟调试与控制器，传统自动化与具身智能不是替代关系。[NVIDIA](https://nvidianews.nvidia.com/news/nvidia-and-global-robotics-leaders-take-physical-ai-to-the-real-world)
- IFR 2026数据：德国2025年工业机器人安装不足25,000台，欧盟内部占41%；德国机器人密度为每万名制造业员工469台，全球第三。欧洲总量增长较慢，但存量与集成深度不能忽略。[安装量](https://ifr.org/ifr-press-releases/news/five-million-robots-now-operate-in-factories-globally)、[密度](https://ifr.org/ifr-press-releases/news/robot-density-highest-in-south-korea-singapore-and-germany)

## 日本：精密制造、工业机器人与“教人技能”路线

- Toyota Research Institute 2023年公布的 Diffusion Policy 研究通过示范学习新技能，强调相机、触觉、几十次示范以及安全控制，不把大模型当成取消工程约束的理由。[Toyota](https://pressroom.toyota.com/toyota-research-institute-unveils-breakthrough-in-teaching-robots-new-behaviors/)
- 日本2025年安装36,219台工业机器人，全球第三；机器人密度452台/万人，全球第四。安装量下降不等于技术能力弱，也不能用少数消费级演示概括日本路线。[IFR](https://ifr.org/ifr-press-releases/news/five-million-robots-now-operate-in-factories-globally)

## 对比结论

国外也不是单一“软件强”：

- 美国同时在做制造、供应链、现场运维和客户ROI，Figure 与 Agility 都是例子。
- 欧洲与日本在真实工厂、精密控制、工业集成和安全上有深积累；许多最新具身智能验证本来就是跨美欧亚合作。
- 具身智能不是中美两国赛，真正有效的比较单位是**任务闭环与产业生态**，不是国家标签。
