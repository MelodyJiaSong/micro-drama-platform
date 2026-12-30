# append_case_v2 独立事实审查

## 结论

- **结论：通过。Blocker：0。**
- 递进概念在技术上成立：append-only 输入历史 → SCD1 当前状态 → SCD2 当前有效历史 → 双时态记录历史 → 双截点查询与选型。
- 同一公司、同一组三员工贯穿全片；五事件、三工时、3 行 SCD1、5 版本 SCD2、7 条双时态及两个系统截点的全部归属均经独立 SQL 复算一致。
- 非阻断措辞提醒 1 项：`script.md:l03` / `script.en.md:l03` 的首次精确重现表述未在本句复述代码版本；完整条件已在 `l40`、`beats.md`、`learning.json` 明确补齐，整体没有过度承诺。

## 实际执行范围

1. 只读取本报告哈希清单所列文本、两张 contact sheet 及六张必要原尺寸帧；未读取任何台词审报告或旧 landing182 审查结论。
2. 实际运行 `python case_model.py`：退出码 0，模块内全部断言通过。
3. 另行运行 Python 行为检查：`case_model.DATA` 与 `scenes/data.json` 一致；PATCH 缺省保留姓名和状态、显式 NULL 与缺省不同；相同 `event_id` 的完全相同事件去重；投影调用前后 `EVENTS` 深度相等。
4. 独立校验未导入 `case_model`：仅把 `scenes/data.json` 的原始事件和工时装入 **内存 SQLite (`:memory:`)**，用递归 CTE 独立展开 SNAPSHOT/PATCH，按业务时间和系统截点重建版本，再用半开区间连接工时。最终输出 `INDEPENDENT_SQL_OK`；所有完整行、数量、六条截点归属、唯一匹配和边界探针均通过。未创建数据库文件。
5. 查看中英 contact sheet，并查看原尺寸 `s5_l30.png`（L1–L3）、`s6_l34.png`（三行双截点报表）、`s8_l46.png`（快照反例）；中英数据和区间一致。
6. 未运行会重写产物的 `build_storyboard.py`，未修改源文件，未调用收费服务。此次是静态事实与模型审查，不包含动态影片、配音听审或真实数据库事务故障/并发集成测试。

## 输入 SHA256

以下路径均相对于 `edu_videos/data_history/t01_scd_quant/`。

| 文件 | SHA256 |
|---|---|
| `beats.md` | `4812d11ada4f3e027ad6514c7a2807569edb5e6da473c9f40fc7a647d8175843` |
| `script.md` | `cf7d067a35d4e1eb55857fc2e7138a2e8c5444b284d6ed5617c28173e75b5b6a` |
| `script.en.md` | `bcbcca9dc41bb68831dfc20cd6878c4cc6dbc1d1fbb4f53f609a8fc2e11e653b` |
| `case_model.py` | `30e13cb5b5aae7a7f9aeb0c75374876853c461f3f1474780751ca1c8336c5b22` |
| `scenes/data.json` | `966bf9290b2c3a73686a78b653d5e5c5aaa5e928dccb24fdab8e8e74f6fa398a` |
| `claims.json` | `602e575f9f7d7ad54e93aa1025716092785fcb7af2ed6df3d1fa4e521815f13a` |
| `learning.json` | `533b72d86cad8f90e4560188b19104462008e86ed5272e52409535177ef33037` |
| `build_storyboard.py` | `f865eac93c8ccce549ae6df59c60f11d501430e71089efaf5b5d366c5b515f54` |
| `storyboard/contact_sheet.jpg` | `0cc1af855c3c4b1d46b99a5aa48bf3debc1ed7a38e96e9e911d12be4ec40d5a5` |
| `storyboard/contact_sheet.en.jpg` | `9a45a48e207bf3afffb19c2000c586646b33eb0b37c4594be54e7530dca89daa` |
| `storyboard/current_frames/zh/s5_l30.png` | `a6fd66c2e84d423c8ff60f75772c4821203090ca20cadb75de6a3fdcf30e61d6` |
| `storyboard/current_frames/en/s5_l30.png` | `f5bbf29e27641b0da89aa4b2f0168cdb0d7a7e44fb318aed4a84504682aae7a4` |
| `storyboard/current_frames/zh/s6_l34.png` | `cd51ab7a7fb5008e71fd0c310bbd13ff6657d24130b985140265d6d7967690de` |
| `storyboard/current_frames/en/s6_l34.png` | `1127b8b7d7a075c19302f3db22cac0b1e9a9ef6ce9d65cb5537bd9a2d7b6db83` |
| `storyboard/current_frames/zh/s8_l46.png` | `78ad5fe3e61cce200f1653ee430224b6ea8c1d8ae14977a64fe19a6111135cf3` |
| `storyboard/current_frames/en/s8_l46.png` | `67fbb416858871bccfa8991bbb57e9dd2f71a1b9fed228498636ef93b90f3747` |

## 逐项核对

### 1. 递进结构与同一案例：通过

- `beats.md:6-12` 和中英讲稿八场均按 append-only、案例、SCD1、SCD2、双时态、双时间查询、读表选择、源边界收束排列。
- E001 Lin、E002 Chen、E003 Wang 始终属于同一公司。Lin 提供迟到修正，Chen 提供按时变更对照，Wang 提供无后续变更对照；没有中途更换单人玩具例。
- 五种业务列始终为 `employee_id/name/dept/city/status`。三读表由同一事件层生成，未宣称从已经覆盖的 SCD1 行反推历史。

### 2. 三员工、五事件、三工时：通过

独立 SQL 得到 `employees=3, events=5, snapshots=3, patches=2, facts=3, total_hours=24`。

| 事件 | 员工 | 操作/变化 | effective_at | recorded_at |
|---|---|---|---|---|
| e1 | E001 | SNAPSHOT：Lin/Sales/Beijing/Active | 2026-01-01 | 2026-01-01 09:00 |
| e2 | E002 | SNAPSHOT：Chen/Sales/Beijing/Active | 2026-01-01 | 2026-01-01 09:00 |
| e3 | E003 | SNAPSHOT：Wang/Finance/Shanghai/Active | 2026-01-01 | 2026-01-01 09:00 |
| e4 | E002 | PATCH：city=Shenzhen | 2026-01-20 | 2026-01-20 09:00 |
| e5 | E001 | PATCH：dept=Engineering, city=Shanghai | 2026-02-01 | 2026-02-05 10:00 |

三笔工时分别为 E001/01-10/8、E001/02-03/8、E002/02-03/8；后两笔的记录时间均为 02-03 18:00，因此两个指定系统截点都包含全部三笔事实。

### 3. SCD1 三行：通过

| employee_id | name | dept | city | status |
|---|---|---|---|---|
| E001 | Lin | Engineering | Shanghai | Active |
| E002 | Chen | Sales | Shenzhen | Active |
| E003 | Wang | Finance | Shanghai | Active |

当前行直接连接会把 Lin 的 01-10 与 02-03 都归为 Engineering/Shanghai，Chen 归为 Sales/Shenzhen；讲稿正确把这描述为当前视图的归属结果，而非事实本身被修改。

### 4. SCD2 五版本：通过

| version_key | employee_id | dept/city | valid 区间 |
|---|---|---|---|
| 101 | E001 | Sales/Beijing | `[2026-01-01, 2026-02-01)` |
| 102 | E001 | Engineering/Shanghai | `[2026-02-01, ∞)` |
| 201 | E002 | Sales/Beijing | `[2026-01-01, 2026-01-20)` |
| 202 | E002 | Sales/Shenzhen | `[2026-01-20, ∞)` |
| 301 | E003 | Finance/Shanghai | `[2026-01-01, ∞)` |

按当前修正后的有效历史，三笔工时依次为 Sales/Beijing、Engineering/Shanghai、Sales/Shenzhen。迟到事件会维护旧版本的 `valid_to`，因此“保留旧版本”不表示当前 SCD2 能保留旧系统认知；后续双时态动机成立。

### 5. 双时态七条：通过

| record_key | employee_id | dept/city | valid 区间 | system 区间 |
|---|---|---|---|---|
| L1 | E001 | Sales/Beijing | `[01-01, ∞)` | `[01-01 09:00, 02-05 10:00)` |
| L2 | E001 | Sales/Beijing | `[01-01, 02-01)` | `[02-05 10:00, ∞)` |
| L3 | E001 | Engineering/Shanghai | `[02-01, ∞)` | `[02-05 10:00, ∞)` |
| C1 | E002 | Sales/Beijing | `[01-01, ∞)` | `[01-01 09:00, 01-20 09:00)` |
| C2 | E002 | Sales/Beijing | `[01-01, 01-20)` | `[01-20 09:00, ∞)` |
| C3 | E002 | Sales/Shenzhen | `[01-20, ∞)` | `[01-20 09:00, ∞)` |
| W1 | E003 | Finance/Shanghai | `[01-01, ∞)` | `[01-01 09:00, ∞)` |

L1 保留旧有效区间并关闭系统区间；L2/L3 从 2026-02-05 10:00 起成为当前记录。Chen 的 C1–C3 同理，Wang 只有 W1。数量、字段和区间均与 `beats.md`、`scenes/data.json` 和原尺寸帧一致。

### 6. 两个系统截点的所有归属：通过

独立 SQL 对每笔事实、每个截点都恰好匹配一条维度记录；没有漏配或重复匹配。

| 系统截点 | 员工/工作日 | dept/city | hours |
|---|---|---|---|
| 2026-02-03 23:00 | E001 / 01-10 | Sales/Beijing | 8 |
| 2026-02-03 23:00 | E001 / 02-03 | Sales/Beijing | 8 |
| 2026-02-03 23:00 | E002 / 02-03 | Sales/Shenzhen | 8 |
| 2026-02-06 09:00 | E001 / 01-10 | Sales/Beijing | 8 |
| 2026-02-06 09:00 | E001 / 02-03 | Engineering/Shanghai | 8 |
| 2026-02-06 09:00 | E002 / 02-03 | Sales/Shenzhen | 8 |

只有 E001/02-03 的维度归属改变，三笔工时均未改变；Chen 的对照结论成立。

### 7. PATCH、去重、半开区间与原子性：通过（原子性为概念审查）

- **PATCH：准确。** `case_model.py:36-40` 对 PATCH 使用旧状态与新 payload 合并；缺省字段保留，显式 `city=None` 则得到 NULL，二者没有混同。e5 的姓名和状态保持 Lin/Active。
- **去重：准确且有边界。** `unique` 对相同 `event_id` 的完全相同事件去重；若同 ID 内容冲突则断言失败，不会静默当成合法重复。本例没有声称这是通用生产事件处理器。
- **半开区间：准确。** `contains` 同时实现有效与系统时间的起点包含、终点不含。独立边界探针确认：02-01 命中 Engineering；02-05 09:59 命中 Sales，02-05 10:00 命中 Engineering；Chen 在 01-20 命中 Shenzhen。
- **原子操作：概念准确。** 关闭 L1 系统区间与插入 L2/L3 必须作为一个事务提交，才能避免部分修正状态；中英 `l30` 和 `claims.json:C6` 对此表述正确。`case_model.py` 是确定性内存教学模型，并未实现或验证真实数据库事务，因此本审查不把原子性标为“已做数据库集成验证”。

### 8. Append-only 不可变与完整重现边界：通过

- Append-only 的“不改不删”是本例输入协议；`beats.md:148` 和 `claims.json:C7.note` 明确它不单独提供物理不可变、完整性或确定性保证，需权限、约束、规则和实现共同保证。
- `l36` 正确区分双时态状态表更新 `system_to` 与底层事件被覆盖；实际行为检查也确认投影调用未修改 `EVENTS`。
- `l40` 明确固定事件、业务规则、处理顺序和代码版本；`l41` 及 `beats.md:69-73` 明确精确重现只针对已捕获输入，不保证现实历史绝对完整。
- **非阻断提醒：** `l03` 只列输入、规则、顺序，单句省略代码版本。由于 `l40`、学习目标和问答均补齐该条件，本期整体结论仍成立；若要求每句独立自足，可在未来修订时让 `l03` 与 `l40` 一致。

### 9. 源信息边界：通过

- e5 的 2026-02-01 来自事件显式 `effective_at`，不是由 02-05 10:00 的记录时间推断。
- 只有 01-01 与 02-05 快照而没有生效日时，02-01 和 02-04 调岗都产生相同观察；`s8_l46` 中英原尺寸帧准确显示二者在 02-03 的未知状态不同，但两端快照相同。
- `l42/l45/l46`、`learning.json:Q3` 均明确不能补造未捕获变化，不能把接收快照时间自动当业务生效时间，没有源完整性过度承诺。

## Blocker 清单

无（0 项）。
