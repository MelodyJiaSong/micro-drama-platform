# append_case_v2 l06 终审修订针对性事实复核

## 结论

- **通过；当前 Blocker：0。**
- 当前中英 `l06` 已只承诺：员工标识、本次提供的字段、业务生效时间和本表记录时间；不再暗示每条事件都携带姓名、部门、城市、状态的完整集合。
- 该表述与三条完整 SNAPSHOT、两条局部 PATCH 的事件 payload 完全一致，也与 `l05/l09/l10` 和 `beats.md` 的定义一致。
- 此前独立 SQL 核对**仍然适用**：`case_model.py` 与 `scenes/data.json` 的 SHA256 和此前 SQL 核对时相同，事件、工时及投影数据模型均未变化；本次仅修订讲述与对应事实拍点，不需要重跑 SQL。

## 实际复核范围

只重读两版 script 的 `l01–l10`、`beats.md:6-24,83-95`、`case_model.py:1-52` 的事件/payload/合并逻辑，以及 `scenes/data.json` 的事件和三笔工时。未读取旧审查报告，未修改 `facts.md` 或任何源文件。

## 当前输入 SHA256

路径相对于 `edu_videos/data_history/t01_scd_quant/`。

| 文件 | SHA256 |
|---|---|
| `script.md` | `07cee9733bc4a7a5d2d65fa800353cdf8485133412eeb22c64a999087623e0f2` |
| `script.en.md` | `e2f40b8f35680e74e3c5a22f98d25ac6a83c59fbb96a7dc26590bc7e9ced494c` |
| `beats.md` | `fa930188ebd3ec574e3f47305657ea3fab2b61a35782f8f5d30d422b6cb3bac0` |
| `case_model.py` | `30e13cb5b5aae7a7f9aeb0c75374876853c461f3f1474780751ca1c8336c5b22` |
| `scenes/data.json` | `966bf9290b2c3a73686a78b653d5e5c5aaa5e928dccb24fdab8e8e74f6fa398a` |

## 逐项结果

### l06 中英定义：通过

- 中文：“标明员工号，带上这次提供的字段，还有业务生效时间和本表记录时间。”
- 英文：“identifies the employee and carries the fields supplied for that change, plus the business effective time and our recording time.”
- 两句语义一致。“fields supplied”按本次事件实际提供的字段理解，既适用于初始完整快照，也适用于后续局部 PATCH。
- `beats.md:90` 进一步明确“初始快照是完整字段，后续PATCH只带变更字段”，与模型一致。

### 五条事件 payload：通过

| 事件 | 操作 | 员工标识 | payload 本次提供字段 | effective_at | recorded_at |
|---|---|---|---|---|---|
| e1 | SNAPSHOT | E001 | `employee_id,name,dept,city,status` 完整五列 | 2026-01-01 | 2026-01-01 09:00 |
| e2 | SNAPSHOT | E002 | 完整五列 | 2026-01-01 | 2026-01-01 09:00 |
| e3 | SNAPSHOT | E003 | 完整五列 | 2026-01-01 | 2026-01-01 09:00 |
| e4 | PATCH | E002 | 仅 `city=Shenzhen` | 2026-01-20 | 2026-01-20 09:00 |
| e5 | PATCH | E001 | 仅 `dept=Engineering,city=Shanghai` | 2026-02-01 | 2026-02-05 10:00 |

事件另有 `event_id/op/source_seq` 元数据；这与 l06 不冲突，l06 并未声称事件只有上述内容。PATCH payload 本身不含缺省业务字段；`case_model.py:36-40` 在应用事件时才将 payload 与旧状态合并，得到完整状态，不能把合并后的状态误称为事件实际携带的字段。

### l01–l10 内部一致性：通过

- `l05/l10`：三条初始完整快照加两条变更，数量正确。
- `l07/l08`：Chen 当天记录，Lin 02-01 生效、02-05 10:00 记录，与事件时间一致。
- `l09/l10`：Lin 的 PATCH 只提供部门和城市，缺省姓名、状态按协议保留；每条事件的员工及两套时间可逐行核对。
- `l01–l04` 未因 l06 修订产生新的事实矛盾。

## 沿用 SQL 核对的适用性

**适用。** 数据模型两个输入哈希未变，因此此前的三员工、五事件、三工时、3 行 SCD1、5 版本 SCD2、7 条双时态，以及 2026-02-03 23:00 / 2026-02-06 09:00 两个系统截点的全部归属结论继续有效。本次没有把“沿用既有 SQL 结果”冒充为重新执行 SQL。

## Blocker 清单

无（0 项）。
