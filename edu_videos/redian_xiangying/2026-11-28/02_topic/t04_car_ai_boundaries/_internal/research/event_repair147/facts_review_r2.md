---
worker_id: /root/hotspot_event_fit_audit147
stage: 2
role: validator
level: facts_and_commitment_boundaries
work_unit_id: hotspot-repair147-m2-v4-facts-r2
status: complete
blockers: []
confidence: high
---

# M2定点事实复核 r2

**结论：passed；r1三项必改已清零（0项未解决）。** 本结论只覆盖当前M2事实与承诺边界及指定素材角色/拟用区间，不代表M2全部审查完成，不表示M3剧本、音频或成片通过。

真实身份为同一Codex独立worker `/root/hotspot_event_fit_audit147`；未参与作者修复，未改原件、follow-up或r1。作者adoption仅作待核清单，本轮逐项核实际文件而非接受其自报。

| 原问题 | 本轮实核 | 结论 |
|---|---|---|
| MF01旧机器合同 | 当前selection的selling_points、selling_point_contract.points、event_contract.selling_points完全一致，均为两个本次事件卖点；旧L2/SOS/IIHS合同及M05/M10等旧素材承诺退出当前selection，旧审核不继承字段已明确；event_contract路径SHA实际匹配。 | resolved |
| MF02“不存在”越证据 | event_contract与claims中F03限语均改为“本次所查材料未提供完整逐项差分表”，同时保留“将采用”和非独立性能/安全实测；未把有限缺证改成全域不存在或已采用。 | resolved |
| MF03 M22切点错误 | 交接、台账限制及M22.planned均采用同一本地原件11.0—14.5秒。新精确帧清单9项SHA均吻合，原件SHA吻合；实看11—15秒逐0.5秒拼图，并独立用ffmpeg从本地原件取11.0/14.5/15.0秒，均见展台宽景，无原记者自拍大脸。旧拼图保留为历史且明确不作切点依据。 | resolved |

## 本轮实际输入与来源承接

本轮完整重读01_topic、03_handoff、event_contract、claims、selection、media_ledger、selling_points以及修复记录/准确帧元数据；实看M22_exact_contact，并从M22原件独立精确抽帧。对r1已审来源P19—23、查询记录、下载记录、7项媒体及旧拼图重新核SHA：除交接、event_contract、claims、selection、media_ledger这5份文本外，r1的22份实际输入未变。来源内容/媒体身份沿用同一审稿人已做的r1检查，不假称本轮重新外部检索或重看了6张未变原图。

r1报告与其输入指纹保留原样，本轮保存新的实际输入SHA清单及变化分类，不把r1旧章重绑到新文件。作者修复记录内4项路径SHA也与当前磁盘吻合；仍以本轮JSON的实际全清单为准。

## F01—F08持续适用的事实边界

- F01：26日广州生态大会发布；F04：26日已宣布首批车型，27日车展开幕/L07上市和专访，不能说27日首次宣布；只指对应S07/L07 AI激光版，首批不改唯一。
- F02/F03：ADS“未来”方向、星驰“将采用”同源基础；同源不是同功能，也不是当下全部ADS已自动驾驶。
- F05：当前辅助功能为房楠具名声明，交付即可使用不等于本片实测；不能说当前软件空白或已经OTA为正式星驰。
- F06/F07：2027升级是计划；免费OTA/不收订阅费承诺限所谈已售AI激光版，不扩大到所有深蓝老车或所有未来买家永久免费。
- F08：超过10款为2027预计数量，不是已经交付或性能口碑证明。准确OTA日、版本、完整新增差分和独立道路表现仍未知。

## 原件与切点方法、尚未覆盖部分

本轮独立方法：`ffmpeg -v error -i <实际M22原件> -ss <11.0|14.5|15.0> -frames:v 1 -f image2pipe -vcodec mjpeg pipe:1`，逐时刻取帧并看图，未写额外抽帧文件。作者准确帧清单记录separate -ss，文件逐项SHA已核；新拼图含11.0至15.0共9个0.5秒间隔样本。M22实际原件SHA：`8a4a6c817688b521671b2da9021a8907919fed29cbfbbab095464994da8aa775`。本轮未逐帧观赏整段动态，也未把静帧抽样称作动态成片验收。

新片段仅作当届展台环境，不作实测、房楠专访视频或发布会原声。源片仍有新闻字幕/原声，正式剪辑的字幕去留、来源标注、配音与原声关系和最终切点须在实际M3画面中检查；本轮未读M3讲稿、分镜或成片。逐项浏览器预览、观众吸引力、排重状态和其他审批亦不在本项定点事实复核范围。没有外部/付费调用或ASR/声音模型。

冻结时间UTC：`2026-11-28T08:56:13.337756+00:00`。实际输入、来源不变证明、三项逐项结论与r1引用SHA见`facts_review_r2.json`。冻结后变动应按受影响范围另留复核版本。
