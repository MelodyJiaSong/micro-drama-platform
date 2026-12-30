---
worker_id: /root/hotspot_event_fit_audit147
stage: 2
role: validator
level: final_M2_facts_and_package_bindings
work_unit_id: hotspot-repair147-m2-facts-r3
status: complete
blockers: []
confidence: high
---

# 最终模块2事实包核对 r3

**结论：passed；本项剩余必改0。** 这是当前M2事实、承诺边界、素材角色和记录绑定的核对，不代替冷眼观众的吸引力结论、全系列重新盘点、浏览器重演或成片验收。旧R1/R2及资格澄清原样保留，本轮新绑实际SHA，不覆旧章。

## 事实合同F01—F08

| 项 | 当前结论 | 依据与边界 |
|---|---|---|
| F01 | passed | P19正文块21，26日广州乾崑生态大会/靳玉志发布；不是27日车展开幕同一场。 |
| F02 | passed | P19块22，未来主要面向自动驾驶/星驰辅助驾驶；未来限定保留。 |
| F03 | passed | P19块23—24，将采用同源WEWA/资源共享且具体功能体验差异；只说本次材料未提供差分，不断言不存在。 |
| F04 | passed_with_existing_date_limit | P21块59—68为26日首批宣布，P22块60/70为27日车展开幕，P20块33—41与P23块56为27日专访/上市；限制已要求分清两日、只对应AI激光版，不改唯一。 |
| F05 | passed_as_attributed_statement | P20块35—39当前硬件、城区领航/循迹倒车/窄车位停车与交付可用，均具名归属、未路测。 |
| F06 | passed_as_plan | P20块35/39，2027正式升级计划，不作已兑现；推送日/版本/完整差分未知。 |
| F07 | passed_with_cutoff_unknown | P20块35/39，已售AI激光版免费OTA/无订阅费；当前event_contract/claims limits、topic/handoff/selection/selling_points明确购买截止未明，不补采访当日或2027开通日，不保证或否定未来批次。 |
| F08 | passed_as_forecast | P19块21/M17预测页为2027超10款预计，不是已交付。 |

## 关键包一致性

- **资格截止未知已进入正文和机器合同**：F07的event_contract/claims限语、01_topic、03_handoff、selection未知、selling_points补充均不再把“已售”确定解释成采访日或2027开通前。免费更新/无订阅费仍是房楠的未来承诺；不扩所有旧车、不为未来批次保证或否定资格。
- **只保留本次两个卖点**：selection.selling_points、selling_point_contract.points、event_contract.selling_points与dedup.candidate.points完全一致；当前selection绑定event_contract实际SHA，旧L2/SOS/IIHS机器合同已移出。资料页提到旧素材“退出”是历史说明，不是继续采用。
- **7件素材角色正确且记录对应**：M15/M16发布会与技术分工屏幕；M17为2027数量预测页，非“双07首批清单”或已交付；M18静态产品图、M19专访人物配图，均非功能实测；M20是当届入口装置，非开幕式舞台/能力验证；M22是新出行展台报道，不是房楠专访或道路演示。所有本体SHA与台账、逐项预览记录均一致，index当前链接指向对应实际文件。M17移至01_xingchi_brand后字节SHA不变。
- **M22时轴保持正确**：原件SHA仍为8a4a6c817688b521671b2da9021a8907919fed29cbfbbab095464994da8aa775；拟用11.0—14.5秒，与同一审稿人R2实核原件准确帧相同。旧箱中心拼图不作切点；原声与新闻字幕不能未经后续实际剪辑检查直接当本片配音/字幕。
- **预览证据逐件绑定**：preview_checks记录7/7通过，包含7个ID、实际路径、SHA、图像尺寸及M22播放/跳到12秒信息，均与本体/台账一致。本轮是核这些记录与文件的对应，未自己再操作浏览器；不以这条记录宣称动态成片/主观回听通过。

## AE只承担它实际证明的事

AE08为一个抖音同题讨论串的两个检索可见片段，Q03中两句原文均存在；这是目的性片段，不是代表性观众调查或点击意愿实验。AE09的首搭亮点/日常功能/交付三次记者提问在P20实录存在，是媒体采访问题而非观众民调。

AE10的AAA 2020原网页、已提取报告第7页摘要、第14页方法及对应两张页面图已核：90名DC地区驾驶员、两种品牌/信息强调×三种训练方式、六条件随机分配有据；招募是便利样本，随机分配不等于随机抽样。“信息影响理解/信心、能力强调产生部分过度信心”有原文支持，但不能只归因名字，不能用作本期星驰钩子效果、中国受众比例、CTR或留存证据。当前AE10明确历史相邻用途，M13不在正式片内素材中。英文平台精确查询无结果/TikTok受限只证明该查询结果/访问限制，不能推断没有内容或兴趣。

## 本轮发现并修正的排重输入指纹

初读topic_dedup时，其candidate已是当前两点，inputs仍含旧selection SHA和t04自身旧M3包装/学习/状态/脚本SHA。本worker提出后，作者把原版保留到dedup_before_final_input_correction.json，在当前记录添加input_correction：保留另外三期7份历史输入，候选改绑当前selection和event_contract，移出明确self_excluded的t04旧M3输入。

本worker在作者完成后重新全文读当前topic_dedup，实际核9项SHA全部匹配，candidate points与当前合同相同；同时核原版备份SHA与记录相符、comparisons与status未变。该指纹问题已解决，不必要求重做无关历史比较。这里未重新读三期全文或重扫系列，故不将本次事实审夸为独立重新排重。当前dedup SHA为`a92139af3517907f3ce515924ce08663dcee0a5401be99c069b3a5623ada58a8`。

## 实际范围与冻结

真实审稿人为同一独立Codex worker `/root/hotspot_event_fit_audit147`。读当前精华页、机器合同/claims/selection、证据/台账/排重/预览记录，重取P19—23原文及Q01—03，并补核AAA摘要/方法。02_audience_review按用户允许范围看作者精华，评分内容未作为本事实判断依据，未进入他人语言/视觉/内容评分报告。原先泛称audience_evidence的实际源按selection解析为`_internal/research/audience_evidence.json`，没有另造文件。

本轮仅写本报告md/json。没有收费或外部调用，没有改作者原件或旧报告。M3双语讲稿事实审另存独立报告，不能把本结论扩成成片已通过。逐项输入SHA与已解决问题保留在同名JSON。

冻结时间UTC：`2026-11-28T10:07:25.489915+00:00`。任何后续实质变化按受影响项另留复核，旧结论不重绑新SHA。
