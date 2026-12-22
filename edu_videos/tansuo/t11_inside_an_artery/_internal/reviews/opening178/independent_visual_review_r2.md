---
worker_id: opening178_visual
stage: subtitle_visual_recheck
role: validator
status: complete
blockers: []
confidence: medium
---

# r178 字幕修订静音样帧复核

结论：本次复核样帧中，C01 行首孤立句号已消除；V01、V03、V16、V18、V19 的可见字幕未见新截字、叠乱、压脸或出框。新增 blocker / cosmetic 均为空。

- 当前视频 SHA256：`c0d1b8409c104b90da4ed38806f612ea8098a4b15d1c0b7dea74c72ade081213`
- `visual_manifest_r2.json` SHA256：`5bba2d7c12a1d6f7c3c62e40b234a0834c264b8d49c5561ab7b257b7578d727b`
- 视频、29 张 PNG、5 张 sheet 共 35 项哈希全部匹配。实际看了 sheet 1–4，另原尺寸检查 17 张帧，完整输入与指纹见 JSON。

V01 7.4 / 9.5 / 11.6 秒只显示第一句，句号正常位于句尾；18.7 秒只显示第二句，没有行首孤立标点。左下 LDL 卡与底部字幕分开。20.7 秒和 V02 21.5 秒样帧均无字幕残留。

V03 两帧仍为清楚的一行字幕，且 PNG 与上一轮相同。V16 1 秒显示单句，9 秒显示后续完整一行；V18 两帧的两行字幕完整、行首为汉字，与顶部示意角标分开；V19 1 秒为问句，8.5 秒为“血栓可能挡住血流。”，均可读。

V01 6.6 / 14 / 20.7 秒与 V19 4.5 秒采样点无底部字幕。这只记录画面所见，不能由静帧判为漏句，也不能证明字幕已完整覆盖对白。未复查连续切换时机、读速、声音、口型或医学机制。

未改部分沿用 r1 的样帧范围结论：报告与 LDL 标签、人物与服饰、L24 / V35 卡片及纯文字结尾；对应未变样帧 SHA 已核。没有把这些旧局部结论扩为新电影全片通过。

r1 JSON / MD 指纹保持原值，未覆盖。归档旧电影 `renders/revision178/assembled/revision178_before_subtitle_fix.mp4` 的 SHA256 实核为 `3d88a9a549633db18d9901b0ca28f4e694cc7e1498ac94ed67bfdddbf5e93268`，与 r1 绑定电影相同。
