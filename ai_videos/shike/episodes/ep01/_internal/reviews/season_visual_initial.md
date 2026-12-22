---
worker_id: season_visual
stage: pregen
role: validator
work_unit_id: followup006_framing_prompt_text
status: partial
blockers: []
confidence: high
---

# follow-up006 局部视觉初审

独立 Codex 审稿。范围为四张新增首帧、油盐胡椒与九件配菜，以及相邻源取景与动作；尚未冻结、统一编译，不以旧编译暂态判正式缺陷。本记录不代替冻结单本人 tick。

## 实际看图

- st5：两根完整绿芦笋在后右，2红2黄椒、3根胡萝卜，共9件；夹口位于前右黄椒，握持手从画右入。盐晶与黑胡椒可辨，牛排有焦壳与油光，无木板。
- st6：后排两根完整芦笋，2红2黄椒、3根胡萝卜，共9件；近侧左叉右刀，切缝与浅粉切面可读，盐晶、胡椒仍可见；同一岩片作操作面，无木板或板下明火。
- st10：画左手撒盐、画右手握研磨器，盐粒落向生肉；上方留有换握空间。薄油与接触边细泡表现已加热初态，肉面尚无焦壳。第一帧无需已落黑胡椒；随后移握、两次短转与退手按3秒节拍可排下，动态落料仍待视频核验。
- st9 v2：右上握玻璃油瓶，细油线落向中央，板面仅少量油滴；完整岩片与两支撑、板下余火可见，初态没有预先铺满油膜。2秒结尾才完成薄膜不构成图文矛盾。

画面保留冷绿森林与自然手肤色，暖色食物与油光足以支撑“近距离看煎烤、看到最后想吃”的 Vision。本次未听实际声音或审视频，不替 ASMR 听感与动态图质检结论。

## 待编译前对齐

初读 st9 的 filming.camera 仍写“近距离特写”“岩片只见局部”，而 v2 为完整岩片和两支撑入画；建议将源 camera、overhead 的景别及 geometry 说明与新首帧统一后冻结。油线本身清楚，不需因此再出图。已向协调者报告。其余四图未发现 critical / major。

## 图像指纹

路径均相对本集 `scenes/s1/shots/`。

| 文件 | 像素 | SHA256 |
|---|---|---|
| st5/planning/st5_first_frame_season.png | 941×1672 | E5578E3772E336C88C4C85559A9FA11E821F65334CF31DC252C4BA620C14C2EB |
| st6/planning/st6_first_frame_season.png | 941×1672 | 147B0ABF69D022A47C3107B2758C9E8629F64B137777627D24C457EED867E75A |
| st10/planning/st10_first_frame_season.png | 940×1672 | 576DCB7988031C923074914D7726C59533C3377AE27053397EF8529D6293FCF8 |
| st9/planning/st9_first_frame_season_v2.png | 941×1672 | BA3C4D4005270469A290F4B2C15B2EDF4E16AA40D1F396C7AEB22EDC662ABD00 |

均约9:16，比例相对误差小于0.06%。旧 st9_first_frame_season.png 未纳入现行通过候选；设计相机参数不冒称 AI 图像真实内参或摄影测量标定。
