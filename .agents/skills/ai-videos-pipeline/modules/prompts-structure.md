# Prompt 结构

按 [Prompt](../../../../tools/schemas/seedance-prompt.schema.json) 写 `promptSpec`。原文由 [唯一渲染器](../../../../tools/seedance_schema.py) 生成。预览、审核和提交核对同一份原文及摘要。

| 层级 | 内容 |
|---|---|
| 镜组 | `id`、`mode`、`seconds`、`ratio`、`shots`、`style`、`negatives`、`requirements` |
| 镜头 | `key`、定位参考、`actors`、`scene`、`frameZero`、`positions`、`beats`、`camera`、`light`、`sound`、`dialogue`、`endFrame` |
| 人物 | `name`、`marker`、`appearance`、`performance`。从所选整卡识别人，从动作看出目标和反应 |
| 动作 | `startMs`、`endMs`、`movement`、`action`。从组内零毫秒连续覆盖到生成时长 |
| 台词 | `startMs`、`endMs`、`speaker`、`delivery`、`words`。画外发言显式设 `voiceOver`。无对白写空列表 |

## 写作示例

两人隔桌递信。第零秒写桌沿到人物的距离、信在哪只手、谁在画面近侧。第一拍递信人沿桌面推信，第二拍对方手指压住信角，第三拍递信人才松开手。末帧写接信人抬眼的方向和信封停在哪里。把对白放在说话者能完成发音的动作区间，下一镜从末帧姿态接起。

录入时把上述动作分到各自字段，逐一核对所选机位能否看到交接。不得根据示例编造资产编号、标签、时长或审核记录。
