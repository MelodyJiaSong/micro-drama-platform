---
worker_id: season_continuity
stage: pregen
role: validator
level: physics_continuity_role_c1
work_unit_id: followup006
status: complete
blockers: []
confidence: medium
---

# follow-up006 局部文字初审

独立 Codex 审稿；2026-11-22。结论：本次已读文字范围无 critical / major，存在两项 minor 建议。此报告不是当前新图、编译后 Prompt、视频或正式审查单的通过结论；四张新图尚未查看。

对照 Vision「近距离看食物煎烤、听滋滋声，看到最后想吃」及食材变一餐的核心，新增薄油、盐晶、现磨胡椒与两根绿色芦笋均直接服务食欲兑现，没有人物露脸或额外叙事。

## 核查证据

| 范围 | 当前证据与判断 |
|---|---|
| 时长与顺序 | filming 为 st1/st2/st7/st3/st8/st9/st10/st4/st5/st6；2/2/2/2/3/2/3/4/4/6 秒，共30秒。各缩短镜头从动作已经准备好的状态起拍，没有要求用正常速度完成整套准备。 |
| st9 薄油与热状态 | 岩片明确充分清洗、完全干燥并画外预热，板下小炭火；空板上的几滴初始油与随后3–5毫升细油线一致。0–1.1秒倒油、1.1–2秒回正退出，少量铺展可执行；未把点火3秒写成预热完成。 |
| st10 双手与换握 | 左手初态持盐，右手已稳住研磨器；0–0.6秒松盐，0.6–1秒左手移握上部，1–2.3秒两次短转，2.3–3秒收出。0.4秒换握偏紧，但两手已在相邻操作空间，无取新器具、放盐罐或额外动作，未构成必然超时。两只手各有任务，未出现第三手或单手固定并旋转两个部件。 |
| 放肉及受热省略 | st9空板→st10明确「已在画外平放到中央」；st10浅色上表面→st4明确首面煎制画外完成，再翻出底面焦壳。没有肉在同镜凭空出现或三秒煎熟的文字要求。 |
| st8 点火缩短 | 已燃长火柴端初态距纤维1厘米，0–0.5秒触火、0.5–1.5秒起小火舌、1.5–2.3秒退手、2.3–3秒接住细枝。路径绕右支撑前缘，手与火端保持距离，缩至3秒仍只表达引燃。 |
| st4 翻肉缩短 | 夹口初态已夹牢，0.4–1.4秒抬高12厘米、1.4–2.4秒翻半圈、2.4–3.4秒落回、末0.6秒退夹。短轴翻转和脂肪边留在画右可兼容。 |
| 九件配菜 | st5/st6同为2红彩椒+2黄彩椒+3胡萝卜条+2完整芦笋；st5翻一片黄彩椒，其余八件原位，不增减或切断芦笋。st6切的是牛排，九件配菜保持。 |
| st6 收尾动作 | 初态已有深切缝，只切断底部剩余连接，刀退出后叉起3厘米并停留。六秒正常速度成立；镜前已省略烹饪结束、熄火降温与静置。 |
| overhead 相邻一致性 | st9/st10机位、板顶0.18米、70mm与远近操作侧没有文字冲突；st10允许完整牛排及上方撒料空间。st5近景可局部裁切，九件的实际可见性仍须看图及成片。 |

## Minor 建议

1. st4 overhead 的 `skip` 仍是「省略清理、预热、生火及首面煎制」。生火现已由st8明确呈现。最小修法：改成「省略st10之后继续首面煎制的时间」，避免冻结包把已拍事件重新记成未拍。
2. st5牛排在左后、胡萝卜前左和彩椒前右，st6牛排回中央、九件配菜在后部；有烹饪完成与静置的时间省略，允许人工整理，但未明写整理动作。最小修法：在st6的skip补「省略将牛排移回中央、配菜归到后部的整理」。无需增加镜头或改变食材数量。

## 已读文件 SHA256

以本报告读取时实际字节为准，后续冻结变化须重新核对，不把本报告自动绑定新版本。

```text
story.md 5b04a6e17ca0ef7c64f9daab3fd6fee65ba3fa4b0527753ad167a6c3677458f4
story.json 3242cb8d9dcef7bbc42a81d37642949af3a68cda811deee0cb24dcdc62c9cbca
filming.json 66afb1d69304b241be1747d46ee243c2e011e7ce409969c1c652bab094d16c66
scenes/s1/shots/st8/planning/overhead.toml 4a10c5771977f9cc2b09e4fcdc1edf905c77781b80cf48d4057f1b624396a06d
scenes/s1/shots/st9/planning/overhead.toml 71ec6d9b311cd4ed62518fe7afefd534d5824f6f469bac8c33d9f672691a2609
scenes/s1/shots/st10/planning/overhead.toml 778854729cd81e6f25ee88ff65ab94b5f490fc15743edefdec5db1786d49fcd8
scenes/s1/shots/st4/planning/overhead.toml 490462f4a190beb945d7446c1e1461ec2d824ef69dbb30e7ca3b9458a9b9e97a
scenes/s1/shots/st5/planning/overhead.toml 6fbef0652edc02feb97dc46bfa8c929a30600e4645239771876dfe41e4d51832
scenes/s1/shots/st6/planning/overhead.toml f3730dedbe17b8e3e530aabf17d2a0a7a880f445f11cd41d48f1ae577d23cb73
```

未调用外部服务，未修改制作源；等正式冻结单后再按允许材料复核 physics / continuity / role_c1 并本人 tick。
