# 具身智能与机器人：高质量视听素材候选

核对日：2026-12-20。v3预览使用16张经目检的厂商/发布方reference图，全部**未清权、未认定可直接商用**；路径、原图URL、SHA和rejected状态见 `references/references.json`。Apollo奔驰官方视频已下载作reference并抽帧核对，其他分镜视频仍须完整审核。正式素材按使用区间另建 `media_ledger.json`。

## v3预览图片与缺陷处理

- 24镜全部改用 `references/` 中的厂商/发布方图片，不再使用主持人情景图。
- 用户指出的重复人物已定位：旧 `concepts/s2.png` 林出现两次、`s4.png` 凯出现两次、`s5.png` 林出现两次。三张图均退出预览和分镜，不再修补后继续冒用。
- 其余旧概念图也不进入v3；新机制图若需要，另行生成、看图验收并标“原理示意/非实测”。

## A. 真实任务与部署证据

|ID|素材与用途|原始来源|拟用方式与边界|权利状态|
|---|---|---|---|---|
|A01|Apollo 2 × Mercedes-Benz 汽车配料|[Google官方页](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/) · [WebM](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/pPHeHBnghKMv10yl/GR_Apptronik_x_Mercedes_v1_1000k.webm)|开“真实任务”而非跳舞；旁白限定proof-of-concept与96%口径|待核|
|A02|BMW × Figure 03 物流排序|[BMW官方页](https://newsroom.bmwgroup.com/global/bmw-group-advances-the-use-of-physical-ai-in-production-with-figure-03-project-in-spartanburg/) · [Figure视频](https://www.youtube.com/watch?v=tv90GFM9RAo)|展示零件到排序车；另用Figure 02支持超过3万辆X3生产的文字证据，不说独立造车|待核|
|A03|Agility Digit × GXO 真实部署与ROI争议|[The Robot Report](https://www.therobotreport.com/agility-robotics-expands-gxo-logistics-partnership-expand-digit-humanoid-deployment/)|搬运料箱画面与“超过10万但尚未ROI”并置|本地已确认文章图片；视频、拟用时间段和许可待核|
|A04|智元 X2 进入100家ASD门店|[官方页及图集](https://agibot.com/news/newsroom/post-124)|接待、询问需求、推荐后交给员工；保留每天10小时直播与人工交接|待核|
|A05|智元便利店24小时试验|[ShanghaiEye](https://www.youtube.com/watch?v=VWpBLTymEis)|补足门店动态与长时间工作；第三方报道，不代替官方经营数据|待核|
|A06|优必选 Walker S2 自主换电|[官方页](https://www.ubtrobot.com/en/humanoid/products/walker-s2) · [MP4](https://dwebsite.ubtrobot.com/resources/video/2025/07/23/700933010092101.mp4) · [官方YouTube](https://www.youtube.com/watch?v=mHP1WGlw5Wk)|连续展示换电，切回“在线≠自主完成任务”|待核|
|A07|智元工业任务与Genie Studio|[官方页](https://agibot.com/news/newsroom/post-130)|BMS装配、仿真、异常回流与Monitor；成功率与节拍只绑定特定产线|待核|

## B. 模型、硬件与数据闭环

|ID|素材与用途|原始来源|拟用方式与边界|权利状态|
|---|---|---|---|---|
|B01|Gemini Robotics 2.5 多任务与跨本体|[Google官方页](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/) · [任务网格](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/tgi8ld6tPlccJ_Rt/Gemini-robotics-2-5_figure_video-grid-16x9_3x3-apollo-updated-videos-light.webm)|快速建立“同一模型处理多任务”，随后切入真实部署|待核|
|B02|Gemini Robotics 跨本体|[Google官方页](https://deepmind.google/blog/gemini-robotics-brings-ai-into-the-physical-world/) · [MP4](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/media/Gemini_Robotics_-_cross-embodiment_2.mp4)|解释不同身体共享经验仍需适配|待核|
|B03|Figure Helix 多机器人杂货收纳|[官方页](https://www.figure.ai/news/helix) · [VLA视频](https://videos.ctfassets.net/qx5k8y1u9drj/2a4YQTPs9dnzYKWZQ6c2ni/78812ae00c3232d684e6e5e7ef748a36/VLA_Full_Quality_MASTER_21925A.mp4)|对照S2高层语义与S1快速控制；训练含约500小时遥操作|待核|
|B04|Figure 03 感知、手掌相机与触觉|[官方页](https://www.figure.ai/news/introducing-figure-03) · [ReveaI](https://videos.ctfassets.net/qx5k8y1u9drj/2FsKoPhahw4jCqElCqxAJO/87e96ae171bf821df42ecd190a46e870/F03_Reveal_MP4_Compressed.mp4) · [手掌视角](https://videos.ctfassets.net/qx5k8y1u9drj/5l4qb4dVZqbGwTjuhJo58S/53574b3b498a01a37df23d3cf982059c/F03_Head_Camera_Laundry_Loading_10825B.mp4)|解释遮挡、接触、滑动与反馈，不把传感器当自主证明|待核|
|B05|Physical Intelligence π0 多本体与家务|[官方页](https://www.pi.website/blog/pi0) · [折叠衣物](https://website.pi-asset.com/v2/upload/processed_folding_single_shorts_success.mp4) · [UR5e](https://www.pi.website/videos/UR5e_60fps_hb.mp4)|家庭泛化与异构数据；保留失败与人工干扰|待核|
|B06|Toyota 2023年教机器人新行为研究|[Toyota官方页](https://pressroom.toyota.com/toyota-research-institute-unveils-breakthrough-in-teaching-robots-new-behaviors/) · [官方YouTube](https://www.youtube.com/watch?v=w-CGSQAO5-Q)|示范→模型→动作；用于日本/精密操作与数据效率|Toyota页面注明editorial use only，禁广告/营销/其他商业用途；具体使用方式待权利审核|
|B07|Figure BotQ 制造与车队数据|[官方页](https://www.figure.ai/news/ramping-figure-03-production) · [BotQ](https://videos.ctfassets.net/qx5k8y1u9drj/59u30ZVjgqN7kSlNMSLCel/ec847b99b6cf00206976b91b107ab237/BotQ_MP4__1_.mp4) · [200 Bots](https://videos.ctfassets.net/qx5k8y1u9drj/1N8gzz76mrZGp3EBkKfU6t/ec5ab20b854e65b0778b44686860899a/200_Bots.mp4)|解释“量产让长尾故障暴露”，1台/小时只作展示节拍|待核|
|B08|智元创新日全片|[AGIBOT官方YouTube](https://www.youtube.com/watch?v=TH9LQdHWw3A)|硬件、模型、工作场景；另用Worken公式解释有效工作|待核|
|B09|NVIDIA 仿真与工业生态|[官方页](https://nvidianews.nvidia.com/news/nvidia-and-global-robotics-leaders-take-physical-ai-to-the-real-world)|做“仿真分支→真实部署”，不做空泛芯片广告|待核|

## C. 硬件可及性、人物对照与反例

|ID|素材与用途|原始来源|拟用方式与边界|权利状态|
|---|---|---|---|---|
|C01|Unitree R1|[官方页](https://www.unitree.com/R1) · [官方视频](https://www.youtube.com/watch?v=mTMYfVD4zCw)|硬件价格与开发生态；价格不含集成/维护/监督|待核|
|C02|Unitree H2|[官方页](https://www.unitree.com/H2) · [官方视频](https://www.youtube.com/watch?v=eUdBIFkMh-M)|比较本体、算力与负载，不用功夫镜头证明工作智能|待核|
|C03|Unitree H2-X|[官方视频](https://www.youtube.com/watch?v=Y3zb4o47yqA)|v3不用于正片；保留为研究备查，不展示跳舞或表演|待核|
|C04|北京人形机器人创新中心|[官方页](https://www.x-humanoid.com/) · [视频](https://www.x-humanoid.com/uploads/upload/video/20261207/91537678508476ea4724f35603938fdc.mp4)|天工、慧思开物、数据与中试平台；平台能力待第三方验证|待核|
|C05|具身智能跨学科审思|[中国社科院](https://www.cass.cn/tupianxinwen/202612/t20261217_6084901.shtml)|给“商业闭环有限、技术经济时滞、伦理责任”提供反方框架|文字依据|
|C06|“机器人握手，得先学会松手”|[北京政府转载](https://www.beijing.gov.cn/fuwu/lqfw/gggs/202612/t20261216_4995293.html)|拍人类靠近、停止、人工接管，不做抽象安全口号|文字与图片待核|

## D. 必须由原创/Seedance完成的镜头

1. 仅在真实reference无法解释时，补“感知—计划—动作—反馈—恢复”机制图，明确“示意”，不使用主持人情景图。
2. 同一机器人遭遇遮挡、物体滑动、人员靠近：真实动作机制重建，明确“示意”。
3. 遥操作员与机器人同框：告诉观众后台有人，不把遥操作包装成全自主。
4. 世界模型的多个模拟分支：同一动作预演不同后果，再接回真实执行；标明仿真与现实差异。
5. 失败恢复与安全停止优先使用核验后的真实视频；无法取得时才做明确标注的机制重建。
