# Interview — motion_library

Run: motion_library-20261129-222738

## Categories probed

- Functional scope — 确定首批规模与本批不做的事项。
- Data model & integration — 确定数据位置、溯源、骨架与 RGB MoCap 的边界。
- Success criteria & operations — 确定质量闸门、拼接验证和串行续跑要求。

## Round 1

### Functional scope

**Q:** 首轮是大量下载，还是完成 24 段覆盖八类动作的可验收基准集？
- A: 24 段基准集（Recommended）— 用户明确批准代理提出的完整方案；本批不开发完整浏览器、不批量处理整部电影。

**Q:** 动作库是否服务于某一部具体短剧？
- A: 独立工具类资产库 — 用户原始需求明确“不为具体某个剧做”。

**Q:** 当前是否设置商业用途准入闸门？
- A: 不设置 — 用户明确说明只积累内部库、不考虑商业应用；仍保留来源和许可用于溯源。

### Data model & integration

**Q:** 数据是否与 RGB MoCap 源码混放？
- A: 分离（Recommended）— 用户批准 `C:\workspace\motion_library` 数据根目录，引擎保持独立。

**Q:** 是否只保留清理后的统一骨架文件？
- A: 否，保留原始工程与结果（Recommended）— 原始、清理、正式候选分层，避免无法回查和重定向。

**Q:** 武器和双人动作是否按普通单人 FBX 处理？
- A: 否（Recommended）— 武器轨迹单独记录；双人保留共享时间线、世界坐标与配对关系。

### Success criteria & operations

**Q:** 导出成功是否即可进入 approved？
- A: 否，需机器检查与人工视觉验收（Recommended）— 未实际检查只能保持候选状态。

**Q:** 如何验证未来能组合成动作片？
- A: 首批完成约 10 秒拼接（Recommended）— 检查位移、朝向、接触和过渡，而不只看单条播放。

**Q:** GPU 批处理如何运行？
- A: 官方 CLI 串行、逐段落盘、可续跑（Recommended）— Automatic 与 Resource Safety 保持开启，不并行争抢 GPU。

## Team consensus

所有类别均已由用户在原始需求、补充说明及对推荐方案的整体批准中回答，无剩余实质歧义；未虚构额外问答。All categories marked clear after 1 round.
