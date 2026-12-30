# 热点追踪 · 目录、读者视图与接续

适用于热点相迎（edu_videos follow-up125、129、137；管理应用follow-up418、419、422）。系列是根、日期第二层、三个模块第三层。**少量精华Markdown面向读者，机器数据与完整证据统一收进 `_internal`。**

```text
热点相迎 / YYYY-MM-DD
├── 01_research
│   ├── report.md                  热点精选、推荐与覆盖缺口
│   └── _internal                  内部资料（无需阅读）
│       ├── state.json / topics.json / metrics.json
│       └── discoveries.jsonl / search_log.jsonl
├── 02_topic / tNN_<slug>
│   ├── 01_topic.md                选题、两个卖点与事实支持
│   ├── 02_audience_review.md      冷眼结论、改写对比与保留意见
│   ├── 03_handoff.md              可选内容/拍法、讨论与最终详细方案
│   ├── 04_improvements.md         模块1反馈与流程改进精华
│   ├── assets/index.md            素材逐项预览
│   ├── assets/source/01_<point>、02_<point>
│   └── _internal
│       ├── state.json / handoff_inputs.json / creative_plan.json
│       ├── selection.json / claims.json / media_ledger.json
│       ├── research               深研、日志、来源快照、抽帧、完整审稿
│       └── assets/not_selected    未采用素材及原因
└── 03_production / tNN_<slug>      独立制作输出
```

## 阅读与写入

- 模块1顶层仅report与内部目录；模块2每题顶层仅四份固定Markdown、assets与内部目录。文件名固定、标题中文。下划线目录在热点导航排最后并标“内部资料（无需阅读）”；交付精华页链接，不给用户一串JSON。
- 精华页必须自足，直接说明判断、推荐理由、关键指标、事实支持及局限、审查批评和未做项。正文优先链接原始来源、其他精华页与正式素材，不把重要失败藏进附件。完整研究和审查保留，不能为了简洁删证据或冒充已审。
- JSON/JSONL、HTML快照、检索下载日志、SHA表、探测结果、抽帧和r1/r2审稿均进入内部区。当前状态唯一入口为模块1/2各自 `_internal/state.json`；模块3仍用 `production/state.json`。
- 正式素材按两个卖点在assets/source下逐项预览，index不代替原文件。旧版未采用素材在_internal/assets/not_selected单列，台账留原因，不计正式数量。
- 台账中的媒体 `local` 仍相对于题目录，不相对于 `_internal`；内部JSON位置变化不改变媒体路径含义。新写入引用使用现路径，旧包冻结记录通过迁移清单解析。
- **交付前必跑** `python tools/hotspot_layout.py check <01_research或模块2题目录>`；失败先整理再交付。另核正文链接、导航顺序与实际媒体预览范围。该命令只检查结构和迁移SHA，不替代事实/冷眼/成片审查。次日从此结构起步，不先平铺再整理。

## 日期与模块独立性

扫描保存 `ai_videos/edu_videos/redian_xiangying/YYYY-MM-DD/01_research/`。日期取启动时会话时区；只有扫描也显示日期与模块1。**同日只有一份结果，consolidate + overwrite，report.md URL稳定；不建时间批次或第二份报告。** 跨日续同一次运行仍归原日，明确新扫描才换日。

新选题在同日02_topic/tNN_<slug>，续做更新同一题，换题另建；制作另放同日03_production/tNN_<slug>，只读研究交接。编号跨旧根目录及各日期模块2/3统一递增，同题同号。直接给topic取建包日，来自扫描则继承归档日。

系列hotspot_tracking.json声明工作流与旧期日期：t01/t02归2026-11-14，t03归2026-11-21；旧媒体与预览URL保留。缺/非法日期显示“日期未登记”，不猜、不丢项。叶子指真实文件，目录可虚拟投影；不放宽越界、符号链接或禁止暴露目录。

## 同日合并与覆盖

1. 先读report及内部五份记录，写入前核对仍为所读版本；并发变化则重新合并。
2. 同事件/问题去重且保留稳定topic ID；来源按原始URL/身份归并，观测按对象、指标、时点、口径去重，保留不同快照和冲突。
3. JSONL累计记录关联实际run ID，不重复累计请求/发现；保留观察/排除及理由。
4. 新截止时刻刷新72小时窗口和候选资格，过期/失实退出并解释；访问失败不抹掉事实、不把旧观测冒充刚采到。
5. metrics区分日累计与本轮增量，比例写分母与时点；state保留daily ID、版本、run count/时间/窗口。纯目录维护不算新research。
6. 核对读者报告、候选和统计一致，再用临时文件替换，最后写状态/输出SHA；旧版仅作审计，不增加第二份读者报告。
7. 模块2绑定具体日期版本、topic ID和SHA，必要时在_internal/research/inputs/module1冻结副本。上游更新不静默改题，只使相关依赖失效。

## 旧包迁移

先保存路径/SHA清单并核实绝对源、目标都在指定范围，再移动、核字节；保留未采用媒体与完整审稿。**不重写冻结报告或重盖通过章。** `_internal/relocations.json`记录旧路径、现路径及原SHA；旧审稿引用按旧路径+SHA解析，`tools.hotspot_layout.HotspotLayout.resolve()`核对原件，不匹配即失败。读者摘要是新视图，不代替冻结输入。

当前state活动引用改为现路径；旧状态、旧交接清单收进内部archive，只有一份当前state/handoff_inputs。模块1 report URL保持，其他精华页用新链接。接续旧期核现存材料，不补造历史批准。早期批次目录与六文件平铺规则由本页替代。
