# 审稿项 continuity（连续性 · 整集）

范围：s33、s34、s35、s36、s37、s38。单审：全新上下文，按本位报告定分，不对比、不裁决。

## a 位 · codex · codex
- 任务书：`C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_acting135\qc\_internal\reviews\ep03_135_20261227-202333_episode_r1\items\continuity__a.md`
- 报告：`C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_acting135\qc\_internal\reviews\ep03_135_20261227-202333_episode_r1\reports\continuity__a.md`
- 打勾：`python tools/review_run.py tick "C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_acting135\qc\_internal\reviews\ep03_135_20261227-202333_episode_r1" continuity --slot a --report "C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\episodes\ep01\_internal\island_v4\lotus_acting135\qc\_internal\reviews\ep03_135_20261227-202333_episode_r1\reports\continuity__a.md" --by "codex/continuity__a"`

## 评分维度
- **K1** 道具状态表：逐镜列出每件道具进、出场状态，前后接得上
- **K2** 钱账：每次付钱前后的枚数和种类，全集账平
- **K3** 服装与发型：衣服、腰带、布包、头发干湿与发型，镜与镜一致
- **K4** 光与时间：光向、时段、天色随时间推进合理，同场一致
- **K5** 站位接续：上一镜结束的位置、朝向接下一镜开始
- **K6** 环境接续：同一地点的建筑、陈设、路人、动物在各镜一致，没有凭空出现。按地点跨场列基准与每次回切的场镜和画面证据。核对人物相对位置、坐高、接触物身份及门外固定景物。沿肩背追到支撑物底部，辨别邻近物，换机位、遮挡或有移位动作不误报。无动作换支撑物、布景冲突判未通过，证据不足补同段全景后再判。
- **K7** 跨场引用：台词或画面提到前面的事（面包、方向、钱），前面确实发生过
- **K8** 镜间接点：逐条核对 junctions.md 及实际剪辑接点，含镜组边界、补拍两端。接点表逐人写出末帧与首帧的位置、肩线和手位、承重、视线、持物、情绪音量及动作阶段。逐侧标注原文、参考或帧号，列可用时间和两状态是否兼容的理由。只摘抄或只有模型结论按证据不足处理。换机位按人物自身判断。同人同刻姿势互斥退回，遮挡或缺关键端点补证，明确省时、过渡或换人注明依据。（**关键维度**：≤1 分即严重问题）
- **K9** 视角来源：每镜是谁在拍（自拍 / 跟拍 / 架着的相机 / 主观）；同一刻里来源切换（尤其她正对着一台相机说话，下一镜换成另一台）有没有交代（拿起、放下、架好、递给），或符合本剧视角约定（bible）；和「重新开场」一起出现的一律 ✗