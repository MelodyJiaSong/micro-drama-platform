# append_case_v2 新画面时间列与模型事实核对

## 结论

- **通过；Blocker：0。**
- 开场事件表固定为 **5 行 × 6 列**，五事件顺序、员工、操作、两套时间及本次提供字段均与 `EVENTS` / `scenes/data.json` 一致。
- 改名没有改变含义：画面 `event_time` 直接取 `effective_at`，表示业务生效日期；`system_time` 直接取 `recorded_at`，表示本表系统入库时间戳。
- payload 摘要准确：e1–e3 是完整五列 SNAPSHOT，e4 仅 `city`，e5 仅 `dept + city`；PATCH 缺省字段保留旧值发生在应用事件时，未被误画成事件实际携带完整字段。
- 此前独立 SQL 核对仍然适用：`case_model.py` 和 `scenes/data.json` 的 SHA256 与此前模型核对时相同，数据模型未变；本次是画面字段及讲述映射修订。

## 当前相关文件 SHA256

路径相对于 `edu_videos/data_history/t01_scd_quant/`。

| 文件 | SHA256 |
|---|---|
| `build_storyboard.py` | `d8e42e06ae0620ee4cda51cfd2a6067f48a9b69ec2d81034090720c33d3b1175` |
| `case_model.py` | `30e13cb5b5aae7a7f9aeb0c75374876853c461f3f1474780751ca1c8336c5b22` |
| `scenes/data.json` | `966bf9290b2c3a73686a78b653d5e5c5aaa5e928dccb24fdab8e8e74f6fa398a` |
| `script.md` | `0a2d76e9feae8da941586e49784d616ce18eaa791f99f1d0e187cf0567204362` |
| `beats.md` | `64699cad27e1f53bc88c05017586a61e071b2df82674ce75d8ac29981e4a654d` |

## 字段映射核对

`build_storyboard.py:99-104`：

| 画面列 | 实际取值 | 含义 | 结果 |
|---|---|---|---|
| Event | `event_id` | e1–e5 | 一致 |
| Employee | `employee_id` | 员工标识 | 一致 |
| Operation | `op` | SNAPSHOT / PATCH | 一致 |
| event_time | `short_time(e["effective_at"])` | 数据事件时间，即业务生效日期 | 一致 |
| system_time | `short_time(e["recorded_at"])` | 本表系统入库时间戳 | 一致 |
| Payload | 按 event_id 给出的本次提供字段摘要 | 完整五列或局部 PATCH 字段 | 一致 |

`short_time` 只去掉显示值开头的 `2026-`，属于展示缩写，不改变日期/时间含义或先后关系。`event_table(events=EVENTS)` 默认使用完整五事件；`frames()` 开场五处均调用 `event_table()`，没有过滤成两事件或改换案例。

## 5 行 × 6 列逐值核对

下表采用画面实际显示的短日期/时间；括注说明对应的完整模型值。

| Event | Employee | Operation | event_time | system_time | 本次提供字段 |
|---|---|---|---|---|---|
| e1 | E001 | SNAPSHOT | 01-01（2026-01-01） | 01-01 09:00（2026-01-01 09:00） | 完整五列 |
| e2 | E002 | SNAPSHOT | 01-01（2026-01-01） | 01-01 09:00（2026-01-01 09:00） | 完整五列 |
| e3 | E003 | SNAPSHOT | 01-01（2026-01-01） | 01-01 09:00（2026-01-01 09:00） | 完整五列 |
| e4 | E002 | PATCH | 01-20（2026-01-20） | 01-20 09:00（2026-01-20 09:00） | city=深圳 / city=Shenzhen |
| e5 | E001 | PATCH | 02-01（2026-02-01） | 02-05 10:00（2026-02-05 10:00） | dept=研发 · city=上海；英文标明 dept + city |

完整五列均为 `employee_id/name/dept/city/status`：e1 为 Lin/Sales/Beijing/Active，e2 为 Chen/Sales/Beijing/Active，e3 为 Wang/Finance/Shanghai/Active。e4 payload 只有 `city=Shenzhen`；e5 payload 只有 `dept=Engineering,city=Shanghai`。画面摘要没有增添 payload 中不存在的字段。

## 讲稿与 beats 语义一致性

- `script.md:l05` 的“五行、前三行初始快照、后两行后续变更”与 EVENTS 一致。
- `script.md:l06` 将 event_time 定义为变化何时生效、system_time 定义为系统何时收到，分别对应 `effective_at/recorded_at`。
- `script.md:l07-l10` 的 Chen 01-20 当天入库、Lin 02-01 生效而 02-05 10:00 入库、PATCH 缺省姓名和状态保留，均与模型一致。
- `beats.md:79` 明确固定展示 e1–e5 五行六列；`beats.md:91` 对两个新列名的定义与画面实现相同。
- `beats.md:70` 继续明确 e5 的 02-01 来自源消息生效日，不是从入库时间推断，因此改名没有混淆业务时间与系统时间。

## Blocker 清单

无（0 项）。
