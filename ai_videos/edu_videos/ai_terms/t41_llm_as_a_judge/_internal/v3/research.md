# 三行登录记录，怎么评一条代码评论？

这段 SQL 取自虚构的需求单。登录表只包含同一天的成功登录，每行一次，每人对应唯一且非空的用户编号，排除时区、匿名访问与多账号等干扰项。小林两次，小周一次。若需求改为登录次数，原查询的结果三就正确。若需求是登录人数，三就多算了一人。

## 可以复现的部分

从仓库根目录运行 `python edu_videos/ai_terms/t41_llm_as_a_judge/scenes/data.py`。脚本创建内存表，执行两条 SQL 并断言原查询返回三、按用户编号去重后返回二，再让关键词检查分别处理三条评论。旧版评论会被拦下，含否定的评论会被误放，换种说法的正确解释会被误拦。[SQLite 聚合函数](https://www.sqlite.org/lang_aggfunc.html)解释了两种计数方式。这个测试只覆盖当前输入。

三条评论、八分和模型判定都是教学示例。未用真实模型测准确率。二元标准限定本题，要求同时解释重复计算的机制和对人数的影响。是否建议修改表名、是否写出修复代码不在本次范围。第一步只评审评语，工程师再决定代码如何改。

## 延伸阅读

- [Zheng 等，MT-Bench 第 3 节](https://arxiv.org/pdf/2306.05685)介绍让模型评估回答的方法。本集选择单条评判。
- [Hamel Husain，Using LLM-as-a-Judge](https://hamel.dev/blog/posts/llm-judge/)讨论从专家实际判断提炼标准，起步用通过和不通过。
- [OpenAI，Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)建议用人工反馈校准自动评分。本集区分改裁判时用的样例与验收样例。
