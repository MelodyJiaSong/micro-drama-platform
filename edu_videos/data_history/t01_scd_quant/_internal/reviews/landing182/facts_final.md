---
worker_id: facts_final
stage: 3
role: validator
status: complete
blockers: []
---

# landing182 最终技术与教学复核

审查日期：2026-11-28。同一位独立数据工程专家复核；只读任务指定的十份输入及下列九张关键原尺寸图，没有读其他审稿报告、改源、生成媒体、收费调用、委派或全仓检查。

**结论：本次冻结范围通过，blocker为0。上一轮B1已关闭。** 本结论覆盖文字事实、示例模型、学习目标及静态故事板中的技术表达，不代表已经完成配音听审、实际字幕节奏、动态影片验收或真人学习测试。

## B1闭环与历史保留

旧 `reviews/landing182/case_expert.md` 的SHA256为 `990D1F23844137D3328D246D79662DC8AB3D6BF09FE1AC0B3C13480E65AB489C`，对应旧beats输入 `E4986F6E59B4B7A0403CD3A4E7476C2969CE8745D8E902F7CC0E63702963298C`，原有“事实可见性前提缺失”结论保留，不修改或覆盖。本次引用的是本人前轮已冻结值，没有读取该旧报告作为当前事实依据。

现行beats明确唯一工时事实 `work_date=2026-02-03 / recorded_at=2026-02-03 / hours=8`，当天已入本系统、以后不改，并限定只变化维度记录视角。两版l22均已口头明确当天到达且不再改；模型、data.json、学习题Q2与s8_st1图注相互一致。B1所需前提已进入观众实际听到的句子，而非只写在幕后备注。

因此本例可以固定该工时事实，比较02-03截点的销售／北京8小时与02-06截点的研发／上海8小时。声明按天示意，不展开日内提交顺序，故此处不额外要求新增事实版本或业务情节。此结论不推广成“任意事实表都无需保留可见历史即可重现全报表”。

## 技术与教学核对

| 范围 | 结果 |
| --- | --- |
| 来源与append-only | 通过。快照e1含五列；PATCH e2只带部门城市、有效02-01、记录02-05；事件保留与多种读表分开。中英l09–10、l39–40、l45–46明确源信息边界，不声称追加即可完整。 |
| PATCH、NULL与重复 | 通过。name/status由快照恢复，遗漏不清空；英文l05明确显式NULL须另定语义。模型的显式NULL断言仅测试局部合并函数，不加入正式业务事件；重复e2被同一事件编号识别，结果不重复变化。 |
| CDC与周期快照 | 通过。l08不把提交时间当业务有效日；l37说明有效日来自消息字段。反例图给两条可能历史，同样01-01销售、02-05研发，但02-03归属不同，确实证明观察快照不足以确定调岗日。 |
| SCD1 | 通过。完整当前行为E001／Lin／Engineering／Shanghai／Active。通讯录是具体消费者；旧事实关联当前属性是另一合法口径，讲稿没有把它贬为通用错误。 |
| SCD2 | 通过。101与102完整恢复全部业务字段，有效区间分别[01-01,02-01)、[02-01,∞)。按工作日归属是具体消费者。正文以本例展开，没有声称所有生产事实都必须做区间连接。 |
| 双时态 | 通过。b1原有效区间保持[01-01,∞)，系统区间在02-05关闭；b2、b3在新系统区间表达修正有效历史。l27–30讲清两个时间轴、各自区间和同事务写入；l36区分状态表更新终点与事件不覆盖。 |
| 同一来源分别投影 | 通过。l18、l35、l44及分叉图表明读表分别从保留输入构建，不是从丢失旧值的SCD1自动升级恢复全部历史。 |
| 三种下游及取舍 | 通过。通讯录、按工作日的工时分析、当时记录归属分别有输入及结果；日志的增长重放、SCD1的旧值丢失、SCD2的更多版本和区间维护、双时态的两轴复杂度均明确。 |
| 48句结构 | 通过。两版均8场48条、每场6条；可见文本中文最长44字符、英文最长23词，均未越本期硬上限。逐层讲数据如何进入与消费者如何使用，结构有实际案例链条，不是只给四种定义。 |

两条边界不构成blocker：模型是此两事件教学流的确定性投影，未承诺为任意多次迟到、同日冲突、删除或复杂schema实现通用处理器；双时态“两个日期说清楚”指查询口径，生产界面可以有默认值，不要求观众每次手输两次日期。

## 实际执行的核验

执行 `case_model.py` 全部断言，未执行会写媒体或故事板的builder。模型DATA序列化后与 `scenes/data.json` 逐项相等。

另用内存SQLite从冻结JSON装载双时态与事实，独立写员工键联接、两套半开区间和事实可见性谓词，而非调用模型的contains函数：

- 02-02截点：工时尚未入本系统，SQL返回空。
- 02-03、02-04截点：销售／北京8小时。
- 02-05、02-06截点：研发／上海8小时。
- 8个业务日期×6个系统日期共48组独立预期核对，包括开始前无记录、01-01起点、02-01有效边界、02-05系统边界，均与SQL及模型一致，无重复或错误命中。

## 实际读图范围与画面结论

两张contact sheet均完整看过，每张24镜，合计48个缩略画面；另实际打开九张1920×1080原图：

| current_frames相对路径 | SHA256 |
| --- | --- |
| zh/s1_l04.png | 4E7FF6A10C84452E12A92EE656B2E7B29CCBACFFA255D9BEE65C10C90CD00118 |
| en/s1_l06.png | 0D70F4A6B23A86EA16037A5319DCF3441B2B0C8ABA47ED8BCB6605523E318EF6 |
| en/s4_l20.png | A5C1C8D6B624BA0D0CE1FCCD91E291CCD01D7F6752AE2B4D69C2258B56FD9184 |
| zh/s5_l30.png | 3C83C1CA82D9FEFF7A8E05750A60C4F3B3C646544BABE56B1C5815789C3DC6DF |
| en/s6_l32.png | D61FB67AFB3CE3F7DFDB497324CB8DD255E64B7D5DB192FB34C3B19BA0BB573A |
| en/s6_l34.png | 8C8549D487FAD222551B736C5E5F21D100FE63EDE17E6086DAB38F8CFFE4B747 |
| en/s7_l38.png | C5CC1A3F0742B00A2AD2D07A18DECF5C0B279F109C47A53872DCDB011AB248F2 |
| en/s7_l40.png | 09D859F29BEA82531EBB5FED7D925C2292A03BB0182906F5DB9FD3EF99154548 |
| zh/s8_l44.png | 1B9B3AC9447B17E35928EEF471FC670C2E307B5F03BECC94CEAB39D7A7085702 |

五业务字段确实保存在模型及完整行示例中。版本画面将公共员工号移至图注，以版本／记录键连接业务属性和另屏区间；没有削成单一部门列玩具表。所看表格均至多五列、三数据行，正文数据可读，未见裁切或错误值。builder中数据字级中文34px、英文32px、列头26px，与本期局部标准一致，不套旧整图总字数上限。

SCD2版本表、有效区间表、三份双时态行、双时态区间及归属结果均为中性行，没有将“最新记录”高亮误读成历史查询已选择结果。当前行/事件变化图的暖色突出新状态，双时态示意图颜色表示部门且有图注明示，两个查询点落在正确区域。已看的是静态图；逐句动态高亮、字幕同步与播放时的可读性未在本任务冒充验收。

## 来源及证据边界

同一专家前轮已经实际打开的 [Microsoft事件溯源](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing)、[Debezium官方教程](https://debezium.io/documentation/reference/stable/kc-tutorial.html)、[Kimball Type 1](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-1/)、[Kimball Type 2](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-2/)、[Fowler双时态](https://martinfowler.com/articles/bitemporal-history.html)用于本次语义核对；没有把前轮403的Debezium flattening正文算作已读。本轮新增实际打开 [PostgreSQL事务说明](https://www.postgresql.org/docs/current/tutorial-transactions.html)，核对l20/l30的多步原子提交。PATCH具体缺省规则、合成日期及8小时结果依据本例协议和独立计算，不伪装成文档原例。

## 本次冻结输入

下表路径均相对 `edu_videos/data_history/t01_scd_quant/`；报告结论只对这些字节及上述关键图SHA成立。

| 输入 | SHA256 |
| --- | --- |
| beats.md | D6F56E3FFD0BD81827EA33C6094D39825CF0CDD42C9A290C4AC5A28B2CCF4FEA |
| script.md | 27EE10FECF54A02FDF75895E9B394E0281B0E0385269E938BC0388CE7B6731F4 |
| script.en.md | F781486F72863C24332C36ECA999924D755F3D4105FC89F06594854414D93272 |
| case_model.py | D0105575C634FDE2A65B791C2A6FDCB3013CD183248E8AFE62AFC23C11FA9C08 |
| scenes/data.json | 67CB7C815BA2511F148615BB6331CE54B9FAAE847542C839C1BB3F02E3EDAF44 |
| claims.json | B841637F9AC9F5AA226D3BD462B628F53C7C3710E3A2F7D2AD0552361B610AD2 |
| learning.json | 915860476979D332B466624B2E0D6ED5277EC40960D5697D20C227C40BDC9F86 |
| build_storyboard.py | E760F9297553473D9BFC5C5DB298E860E0D17ADFDEB5116838020E3398995E42 |
| storyboard/contact_sheet.jpg | AA091FA90E58F6DC648F55F151800ED9C450CF941F3CE90A52B2A9D4BE3C2F09 |
| storyboard/contact_sheet.en.jpg | E93C95333910E239F41C936FFC93601D5ECDE93545EAF96D74077B567BCAD659 |
