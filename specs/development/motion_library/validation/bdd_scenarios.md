---
worker_id: level-specialist-02-bdd
stage: 5
role: level-specialist
level: bdd
status: complete
blockers: []
confidence: high
---

# BDD scenarios — motion_library

依据 `../final_specs/spec.md` 与 `../findings/dossier.md`，从动作库维护者角度补足验收中的高风险行为。本文是验证策略，不是已执行结果；示例 ID、时间码和哈希仅用于明确测试数据。所有场景均以文件、状态记录、命令结果和实际画面为证据，不涉及 UI。

真实 RGB MoCap 续跑与真实 300 帧拼接不得用 mock、静帧或合成占位结果代替。其余去重、状态和阻塞边界可用可复核的文件夹具构造。

```gherkin
Feature: 来源去重而不丢失溯源

  Scenario: BDD-01 重复 URL 不新增来源
    Given 已登记来源 src_0001，其原始文件 URL 为 https://example.org/a.mp4，内容哈希为 sha256:AAA
    When 维护者再次登记相同页面 URL 和原始文件 URL
    Then sources 中仍只有一个 src_0001
    And 不生成第二个 source ID 或第二份相同原片
    And 本次登记留下命中 src_0001 的去重证据
    And 首次登记的原始响应、查询时间和内容哈希仍可读取

  Scenario: BDD-02 不同 URL 的相同内容仍归并到同一来源
    Given src_0001 的原片内容哈希为 sha256:AAA
    When 维护者从 https://mirror.example/b.mp4 下载到内容哈希同为 sha256:AAA 的文件
    Then 不产生新的正式 source
    And 新 URL 和本次响应作为 src_0001 的补充获取证据保留
    And 后续 clip 只引用 src_0001 和 sha256:AAA

Feature: 候选画面经观看后才形成完整动作切片

  Scenario: BDD-03 从真实候选中切出一个完整动作
    Given 一个 7 秒 tricking 候选已下载并保存技术探测和接触表
    And 维护者尚未观看画面
    When 系统生成候选记录
    Then 全身性、遮挡和稳定性均为 pending
    And 该候选不计为合格动作或 approved 资产
    When 维护者实际观看后确认 00:01.200 至 00:04.800 包含一次翻腾的预备、发力、腾空、落地和回收
    And 该区间只有一名可稳定追踪的人物
    Then 可保存一个引用 src_0001 及上述时间码的 acrobatic clip
    And clip 记录完整动作阶段、人数和实际画面检查结论

  Scenario: BDD-04 数帧身份碎片不能成为正式动作
    Given 一段 30 秒柔道视频中只有连续 6 帧能辨认一名人物
    And 这 6 帧不包含完整预备、发力和回收
    When 维护者尝试将其登记为正式动作切片
    Then 切片被标为不合格并记录“动作阶段不完整”
    And 不产生可进入重建队列的正式 motion
    And 该片段不占首批 24 个切片的完成配额

Feature: 队列部分失败后可逐单元续跑

  Scenario: BDD-05 一个 clip 失败不破坏前后结果
    Given clip_A、clip_B、clip_C 各有独立 workspace 和相同输入版本的有效记录
    And 队列通过官方 RGBMoCapCLI.cmd 串行执行，Automatic 与 Resource Safety 均开启
    When clip_A 成功落盘、clip_B 返回失败、clip_C 尚未完成
    Then clip_A 的 receipt、产物和哈希保持有效
    And clip_B 明确记录失败阶段、错误和实际耗时，不写成完成
    And clip_C 不被伪造为成功，也不因 clip_B 而损坏
    And 任意时刻最多一个 GPU 推理任务运行
    When 维护者以相同输入版本续跑该队列
    Then clip_A 因完成 receipt 被跳过且其产物哈希不变
    And 只重试 clip_B 并继续未完成的 clip_C
    And clip_B 或 clip_C 后续成功时分别原子落盘，不覆盖其他单元

Feature: 原片和原始重建始终不变

  Scenario: BDD-06 派生处理不改写上游
    Given 原片哈希为 sha256:SRC，raw 重建哈希为 sha256:RAW
    When 系统执行接触修正、地面修正、重定向并派生 root-motion 与 in-place
    Then 原片哈希仍为 sha256:SRC
    And raw 重建哈希仍为 sha256:RAW
    And cleaned、root-motion 和 in-place 分别写为新产物并记录各自哈希
    And 两个空间版本都引用同一 raw 身体曲线及其 cleaned 版本
    And 任一版本都能追溯原片、切点、模型参数和当次产物哈希

Feature: 双人动作共享世界与时间线

  Scenario: BDD-07 推手双人不被拆成两条错位动作
    Given 一段 4.1 秒、30fps 的推手 clip，共 123 帧
    And 参与者为 person_A 与 person_B
    When 完成双人重建和统一导出
    Then 两人记录相同的 00:00.000 至 00:04.100 时间范围和同一 timeline
    And 两人使用同一 world_space、米制尺度、地面和朝向定义
    And 导出保存包含两人的共享场景，以及各自的 participants 记录
    And 一次发生在共享第 60 帧的接触，在两人 interactions 中均指向第 60 帧
    And 不用两个独立世界或存在帧偏移的单人结果冒充双人交互
    And 双人时序经原片/3D 对照实际视觉审查后才可 approved

Feature: 武器拥有独立道具轨道

  Scenario: BDD-08 武器握持区间与人体动画对齐但不烘入骨架
    Given 一个 90 帧的 weapon motion，持有者为 person_A
    And 武器从第 15 帧到第 74 帧由 hand_r 握持
    When 导出人体动作和武器数据
    Then 人体骨架与武器 prop track 分别保存
    And props/grips 记录 prop ID、person_A、hand_r 和生效区间 15–74
    And 武器与人体共享同一时间线和世界空间
    And 人体骨骼中不新增冒充武器的骨骼，武器轨迹也不覆盖 raw 人体曲线
    And 修改握持修正只产生新的派生版本
    And 未实际重建或审查的武器区间保持缺失或待审，不自动补造结果

Feature: QC 证据绑定版本且状态可回退

  Scenario: BDD-09 自动检查通过不等于 approved
    Given motion_001 的文件、哈希、帧数、有限数值、骨架、骨长和 Blender 重导入检查均通过
    And 尚无双屏原片/3D 对照、关键阶段、重心和接触的实际视觉审查
    When 保存本轮 QC 结果
    Then motion_001 最多处于 cleaned/待视觉审查状态
    And 不进入 approved
    And 没有通用依据的脚滑或穿地阈值不被写成已通过标准

  Scenario: BDD-10 已批准动作的新版本必须退回待审
    Given motion_001 的 cleaned 版本 sha256:OLD 已凭完整证据 approved
    When 接触修正生成新产物 sha256:NEW 并替换当前派生版本引用
    Then 当前版本退出 approved，回到 cleaned/待视觉审查
    And 旧 approved 报告仍绑定 sha256:OLD，仅作为历史证据保留
    And 新产物必须重新通过自动检查、Blender 重导入和视觉审查才能 approved
    When 新版本的实际视觉审查发现不可接受的错误身份或不可见姿态
    Then 当前版本按证据标为 rejected 或 reference_only
    And 不用接触修正掩盖该失败，也不沿用旧版本的 approved 状态

Feature: 拼接预览由真实动作组成且逐切点可审

  Scenario: BDD-11 三段 approved 动作生成真实 300 帧预览
    Given motion_A、motion_B、motion_C 均为当前产物哈希对应的 approved 版本
    And 三段选取的有效动画分别为 96、90、114 帧，均为 30fps
    When 按 A→B→C 无填帧拼接并导出预览
    Then 序列配置保存三个 motion ID、版本哈希、源帧区间、顺序和根位移/朝向处理
    And 输出可重导入或解码验证为 30fps、300 帧、10.000 秒，帧编号为 0–299
    And A、B、C 分别占据帧 0–95、96–185、186–299
    And 每个输出帧都来自所列真实动作，不用静帧、黑帧或重复片段凑足时长
    And 检查报告分别覆盖第 96 帧和第 186 帧两个切点
    And 每个切点均记录姿态、根位移、朝向、速度和支撑状态的实际检查结论
    And 任一切点未审或失败时，拼接结果不得标为通过

Feature: 素材和能力缺口显式阻塞首批完成

  Scenario: BDD-12 不足 24 个合格切片时如实报告缺口
    Given 首批目标为 24 个切片
    And 实际只有 22 个具有完整动作阶段和画面检查的切片
    And grapple_fall 尚缺 1 个合格切片，acrobatic 尚缺 1 个合格切片
    When 汇总首批状态
    Then 结果为 22 个完成、2 个显式 blocked
    And 每个 blocked 项列出类别、缺口数量和“无合格素材”的原因
    And 不用其他类别、同一来源的重复切点或数帧身份碎片补足 24
    And 首批总体状态不得写成全部完成

  Scenario Outline: BDD-13 其他必要条件缺失也保持阻塞
    Given 一个已完成合格切片的候选任务
    When 必要条件出现“<缺口>”
    Then 对应单元状态为“<状态>”
    And 缺口原因和受影响 ID 被明确记录
    And 不以文件存在或未经审查的结果冒充通过

    Examples:
      | 缺口                 | 状态                 |
      | RGB MoCap 模型未安装 | blocked/无法重建     |
      | 视觉审查尚未执行     | cleaned/待视觉审查   |
      | 导出或重导入失败     | failed/不可 approved |
```
