# 定向最终科学复核 · science.final

## 结论

- **总体：`passed`**
- **科学 blockers：0**
- **最低修法：无**
- 本轮只重开 `l19`、`l54`、`v7_29` 及对应 claims / overlays；未重开无变化段，不代替实际动态画面复核。

## 当前输入与 SHA256

| 输入 | 当前实际 SHA256 |
|---|---|
| `edu_videos/tansuo/t01_inside_a_chip/script.md` | `7903abbe1dcf4ad85dab442bdc6f5d3da914b79831450975e8d936932b66d9d0` |
| `edu_videos/tansuo/t01_inside_a_chip/storyboard/plan_v7.json` | `a1f1c68e851657e5b0dfef6d715a53f6b7aaf7101adddadb8d5b967fde332bea` |
| `edu_videos/tansuo/t01_inside_a_chip/claims.json` | `ce07175b25fa284ea9221c6512f9e4ef5f73752dfbbb828da3d0611834410ca6` |
| `edu_videos/tansuo/t01_inside_a_chip/storyboard/science_overlays.json` | `1d8de26a6414591715e38d2da5e96e1788f8ab6f538a5c23c62b78fe5103820b` |

`claims.json:script_sha256` 与 `science_overlays.json:script_sha256` 均等于当前 `script.md` 实际 SHA256。`C_l19`、`C_l54` 的 `text` 和 `claim` 均与当前讲稿逐字一致。

## 定向证据

### `l19`：只改操作者与观察分工 · `passed`

当前句：

> 那我不找接点了。你调控制端，我盯着这条路。

- `l18` 已由林说明“我只动控制端，你盯着这条路”，`l20` 继续由林把控制端调到“开”，因此 `l19` 的“你调、我看”与前后操作者一致。
- 改动只把凯从亲自试控制端改为观察林操作；电压改变电子分布、晶体管无机械接点等科学规则没有变化。
- **科学 blocker：无；最低修法：无。**

### `l54`：逐次观察个位两路 · `passed`

当前句依次给出：

1. 甲一乙零，个位亮；
2. 甲零乙一，个位也亮；
3. 两个都是一，两条路都断，个位灭。

这与 `l53` 的两条路径及 overlay 完全对应：

- 甲一乙零路径：`A∧¬B`；
- 甲零乙一路径：`¬A∧B`；
- 两种异输入分别只有对应路径接通，个位为 1；`11` 时两路各有一个互补接点断开，个位为 0。
- 新句只是把抽象归纳改成凯逐次操作和观察，没有改变 XOR 规则，也没有把机械接点说成晶体管内部结构。
- **科学 blocker：无；最低修法：无。**

### `v7_29`：已补齐 `0＋1` · `passed`

当前 `plan_v7.json:v7_29.action` 明确写道：

> 完整走一次1＋1：两条个位路径都断开，进位路径接通；再快速核对0＋0、1＋0和0＋1，四种输入全部覆盖。

- `0＋1` 已补齐，和 `0＋0`、`1＋0`、`1＋1` 共同覆盖一位加法全部四种输入。
- `science_overlays.json:v7_29` 仍要求实际展示 `1＋1` 时两条个位路径各断在哪里、进位为何接通，不得只给最终灯况；机制证据没有被结果灯替代。
- `l53` overlay 保留两条候选路径，`l55` overlay 保留 `1＋1` 时个位两路均断、进位路通，彼此一致。
- **科学 blocker：无；最低修法：无。**

## 科学 blockers

**无。** 本轮三个定向项均为 `passed`，当前四份输入无需科学修稿。
