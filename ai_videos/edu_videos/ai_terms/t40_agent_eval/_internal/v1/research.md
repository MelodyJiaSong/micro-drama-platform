# 事实核对
- [Yao 等，τ-bench，2024，摘要](https://arxiv.org/abs/2406.12045)用模拟用户与工具型智能体交互，比较数据库结束状态和标注目标。本文只借用核对结果的思路。
- [Anthropic，2026，评测的结构与设计](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)区分任务、单次尝试、执行记录和结果。允许多条合法路径，按需检查过程，隔离每次运行，复查失败轨迹。
- [OpenAI，评测实践](https://developers.openai.com/api/docs/guides/evaluation-best-practices)从目标、样本、指标到比较与持续评测，人工校准评分，留出验收样本。
- 日历实验是虚构的教学夹具。周五14点、时长30分钟的项目会移到15点，其他字段和其他会议不变，不发通知。模拟的写入工具默认发送通知。三条记录按回复得3/3，按完整日历相等且发送记录为空得1/3。分数只说明判分规则的差别。[本地复算](scenes/data.py)不调用在线模型。
