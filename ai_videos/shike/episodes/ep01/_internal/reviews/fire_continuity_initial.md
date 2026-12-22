---
worker_id: fire_continuity
stage: pregen-local-initial
role: validator
level: physics-continuity-role_c1
work_unit_id: followup005
status: complete
blockers: ["FIRE-GEO-01：点火路径未明确绕开右支撑"]
confidence: high
---

# follow-up005 文字与几何初查

独立 Codex 审稿人；仅审文字与几何，未看本轮正在生成的三张图，未审视频、声音或完整 validation。初查发现一项 major，待作者修订后按正式冻结单复核。

## 材料指纹

SHA256 按本次实际文件字节计算，不用 JSON 内的 approved_revision 代替文件指纹。

| 文件（相对本集目录） | SHA256 |
|---|---|
| filming.json | 895f0b8fa2b24d29675f2d39113a3410717786dfae9e7c08246c93bb548103e4 |
| story.json | b35c8212a47ffbeffe766e4bcea82001cf5a2862fe778863eb3f3eeea3b49cd3 |
| scenes/s1/shots/st8/planning/overhead.toml | fa421ab460a195f618f67e0074d6ada8c400d918f3f9205b63ac75958d75221a |
| scenes/s1/shots/st6/planning/overhead.toml | f3730dedbe17b8e3e530aabf17d2a0a7a880f445f11cd41d48f1ae577d23cb73 |

同时读取本剧 README Vision、workflow.json、st3/st4/st5 overhead、bg1 场景卡与 plan、c1 人物卡与 behavior，作为相邻上下文。

## major：FIRE-GEO-01

位置：`filming.json content.scenes[0].shots[id=st8].action/blocking`，以及 st8 overhead 的 `meta.note`、`actor.note`。

当前只约定火柴从画右进入中央木纤维。几何中右支撑的接触带中心为 (2.13,2.0)，尺寸 0.06×0.28 米，即 x=2.10–2.16、y=1.86–2.14；顶部高 0.15 米。引火物顶高 0.04 米，若从画右直向中心伸入，火柴路径会穿过右支撑。现有文字没有绕前缘的约束，不能确认工具可达。

最小改法：明确手从画右前方进入，火柴从右支撑的近侧前缘绕入板下，原路退回；固定燃烧端与握持端路径。例如燃烧端 (2.0,1.96,0.04)，握持端 (2.23,1.73,0.07)，火柴越过 x=2.13 时 y≈1.83，避开 y≥1.86 的右支撑，手离火端超过 0.15 米。以同一约束同步 filming 与 overhead，再编译 Prompt/核对首帧。坐标只是最小可行示例，不要求额外运镜或延长镜头。

## 本次其余结论

- Vision：焦壳钩子、点火、翻肉、配菜和切面仍围绕“看食物煎烤、听滋滋声，看到最后想吃”，点火有动作和声音回报，未变成人物剧情。
- 来源链：已点燃长火柴→干木纤维火点→小火舌→三根细枝；不是凭空出现火。火柴点燃本身作为镜前状态，可接受。
- 热状态：st7 明确清洗与干燥等待；st3 冷板落架；st8 只拍引火成功；st4 明确预热及首面煎制已省略；st5 配菜已充分烹饪；st6 明确烹饪、熄火、降温和静置均经画外时间。不存在文字层面的几秒即熟要求。
- 去砧板：st6 食物保留在同一不规则岩片上，V 缺口、钝尖、支撑高度和肉块尺寸有约束；七件配菜与前镜一致，未要求绿色装饰。st5 到 st6 的肉和配菜位置调整属于已说明的画外时间，未构成连续动作跳位。
- 动作时长：st8 初态火柴已距纤维 1 厘米，4 秒仅表现纤维起火并接触细枝；st6 初态已有深切缝，6 秒仅断底部连接并叉起 3 厘米；均不要求完整生火或整块切片过程挤进短时长。st4 的 5 秒翻面与 st5 的 4 秒单片翻椒可按正常速度完成。
- 人物：仅必要手和短前臂，袖口、工具、近远侧操作关系与 c1 卡一致；FIRE-GEO-01 修复后需再核火柴路径与退手。

本报告不确认野外捡石的材质、食品接触或受热安全；这些不在本轮文字/几何局部任务范围，也未作外部查证。
