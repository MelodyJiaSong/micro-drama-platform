---
worker_id: facts_final
stage: 3
role: validator
level: data-engineering
work_unit_id: event176-final
status: complete
blockers: []
confidence: high
---

# 终稿技术与教学复核

结论：本次实际验收范围通过，真实 blocker 为 0，没有必须修改的事实错误。中英终稿、模拟数据、程序查询及最终二维静帧一致；一次迟到的调岗通知足够连接四种关注点，不需要增加业务情节。

## 实际验收范围

- 同一位独立 Codex 数据工程审查者接续本轮；没有阅读其他审稿报告。
- 完整核读中英讲稿各 18 条、`claims.json`、`learning.json`、`build_storyboard.py`、`scenes/data.json`。
- 实际查看中英 `storyboard/contact_sheet{,.en}.jpg` 的 18 镜总览，以及 `storyboard/current_frames/{zh,en}/s5_l13.png`、`s5_l14.png` 四张最终大图。
- `reviews/event176/bitemporal_phases.jpg` 是任务所指 r2 阶段辅证，未纳入本次验收；尝试指定完整路径时图像工具返回非文件，本地检查为 `exists=True, is_file=False`。最终二维图的结论来自上列四张 current_frames，不从 r2 图推定。
- 运行构建模块的顶层断言，并作只读的数据一致性和日期组合检查；没有调用 build、capture、publish，没有重新生成或修改源文件。
- 不审真实音频、真实视频、配音发音、动态节奏或真人学习效果。`learning.json` 的 `human_test_status=not_run` 与本次范围一致。

## 冻结输入 SHA256

以下路径均相对本期目录 `edu_videos/data_history/t01_scd_quant/`，哈希针对文件实际字节。

| 输入 | SHA256 |
|---|---|
| script.md | `2b74c93ae9d026255acaf10294046aa177f9c755bd484abca7c7498a6c2ae263` |
| script.en.md | `49d4683f74da3b0d81154f9c5b05a614faaf65777abadc70d124697317f2cdfe` |
| claims.json | `0739655bbc69089711d828dffd9687be67dcd722f63f214c172345bc940865be` |
| learning.json | `f6ddea569bd503d197e1d48a9f052225af3a8e671fca22531df279c90bbc701c` |
| build_storyboard.py | `b4854f1017755173ed575b152721bbd31ef66ba5e766b0009cfc78f95599ed61` |
| scenes/data.json | `f445a9682e87284e466b1f48d2e3b9c8ccd7ad6cbc76a9126a0d0ca394ba4494` |
| storyboard/contact_sheet.jpg | `aa5e9eec30833212d5f355fd690bdfc9d78390f45fe0d133a870460919423c29` |
| storyboard/contact_sheet.en.jpg | `32dee61c7558e2a52f312ddfce85c6a93e1c926ea749251cadc52c7078f86efa` |
| storyboard/current_frames/zh/s5_l13.png | `459b6769b6c5242fbf75c0af8f455b8298b8cead602b59ceb374b997d04a4c22` |
| storyboard/current_frames/zh/s5_l14.png | `f287331874d5f56a756e7e410584157e6e0e99de398199f84bac8d1dc8d49730` |
| storyboard/current_frames/en/s5_l13.png | `92ca0a052e6c8c08eb31ca1f17d001124f7d8f1551b12cf578122acf971b3953` |
| storyboard/current_frames/en/s5_l14.png | `94db56e1f3a156e3bc1ebe75674d3b90df72eac4e39d6e0b36cdb81565fd1f0f` |

## 讲述、数据与图形的一致性

1. **SCD1 / SCD2（l01、l04–06、l12、l18）**：覆盖后“单看这一行”无旧值，限定准确。本例 SCD2 明确采用业务有效期，销售终点和研发起点均为 02-01；01-20 为销售、02-03 为研发。五日回填正确有效历史后，单靠这张单轴表不能恢复三日尚未获知的旧认知。图中“单轴 SCD2”保留了此限制。没有把所有 SCD2 实现或系统日志都排除在外。
2. **事件分步（l07–09）**：事件数据保留 e1 和 e2：e1 生效/记录均为 01-01；e2 生效 02-01、记录 02-05。画面按步骤展示 e1 后转到 e2，并以“e1 保留 / e1 kept”和原事件不覆盖的说明表达存储保留；切换屏幕展示对象不等于改写存储中的 e1。假设通知有错时，更正引用原事件；没有给本例增加第二次真实调岗。重放须完整变更、去重和明确规则，两版讲述均有说明。
3. **Event Sourcing 边界**：终稿把事件表描述为变更来源，把 SCD1/SCD2 描述为查询投影，没有声称一张追加表已构成完整 Event Sourcing 架构。无需为了边界而额外加入架构术语。
4. **双时态数据（l10–15、l17）**：三行分别是旧销售认知 `[01-01,∞) × [01-01,02-05)`、新销售历史 `[01-01,02-01) × [02-05,∞)`、新研发历史 `[02-01,∞) × [02-05,∞)`；前项为 valid，后项为 system。两版都强调同一业务日、不同系统截点，并限定为本表的记录视角。
5. **最终二维图实际目验**：四张最终图均以横向有效时间、纵向系统/记录时间构图。上方整块销售区域保留五日前认知；下方在 valid=02-01 处分为销售与研发，表示五日起采用的新业务历史。l14 两点横坐标均为 02-03；上点纵坐标为系统 02-03，落在销售；下点为系统 02-06，落在研发。没有把三行画成同一有效轴上的三次业务调岗。图为示意轴而非按日等比例轴，l13 页脚已明确。
6. **状态表与 append-only（l13、l15）**：两版均说清更新旧行的系统终点，保留旧有效期，再加入两行新认知；这些写入同一事务。l15 明确这种区间状态表本身不是只追加表。原事件可以只追加，并用于重建该状态视图；两者没有混称。
7. **教学目标与自测**：O1 对应 l01、l04–09，O2 对应 l03、l10–12，O3 对应 l13–17。Q1 的有效起点为 02-01，Q2 为销售/研发，Q3 区分一轴两端点与两个时间维度，答案均与数据一致。l16 先提问、l17 再揭示，形成一次可操作的双日期检索练习。没有把四个概念排成升级序列。

## 程序实测

使用 `runpy.run_path(..., run_name='facts_final_review')` 执行顶层断言，禁用字节码写入；没有以 `__main__` 执行模块。结果：

- 模块原有断言全部通过。
- `DATA == json.loads(scenes/data.json)` 通过。
- 2026-01-01 至 2026-03-01 共 60 个日期各有且仅有一个当前业务有效版本。
- 上述 60 个业务日与 60 个系统截点形成 3,600 组查询：每组恰有一个双时态匹配，且其部门均与本例事件重放结果相等。

核心实测结果：

| valid | system | 唯一结果 |
|---|---|---|
| 02-03 | 02-03 | Sales / 旧销售认知 |
| 02-03 | 02-06 | Engineering / 新研发历史 |
| 02-03 | 02-05 | Engineering / 系统边界归新认知 |
| 02-01 | 02-06 | Engineering / 有效边界归研发 |

`contains` 使用 `start <= day and (end is None or day < end)`，两条轴均为半开区间。`replay` 只验证本例两次“部门设为”的完整消息序列；不把它当成任意更正和并发冲突的通用重放器。

## 一手依据与修正结论

沿用本人前轮实际核读的同内容来源：[Kimball Type 1](https://www.kimballgroup.com/2008/08/slowly-changing-dimensions/)、[Kimball Type 2](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-2/)、[Microsoft Event Sourcing](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing)、[Fowler Bitemporal History](https://martinfowler.com/articles/bitemporal-history.html)、[PostgreSQL Transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html)。本轮未新增超出这些来源的技术主张。

必须修正：无。可选建议：无须为通过本轮增加内容。范围外的音频、视频和真人效果未审，不以本报告替代其验收。

本人已实际看图、核对全文、运行并检查上述断言；结论只对应所列冻结输入。
