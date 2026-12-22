---
worker_id: researcher-03-library-schema
stage: 3
role: researcher
angle: library-schema
status: complete
blockers: []
confidence: high
---
## What this angle covers

核对真实动作库的动作覆盖、骨架与格式差异，据此提出首批 24 段的分类、最小元数据、关系建模和统一导出方案。下文“来源事实”仅陈述网页可证实内容；字段、阶段和过渡结构均为本项目设计建议，不冒充行业标准。

## Key findings

1. [ACCAD](https://accad.osu.edu/research/motion-lab/mocap-system-and-data)实际列出 Female 1 的 General/Gestures/Running/Walking，Male 2 的 Martial Arts Kicks（21）、Punches（15）、Stances（15）、Walks/Turns（22），另有 Figure Handspring、Spring 等。可作基准的映射是：Punches→拳法（掌法未证实），Kicks→腿法，Stances/Walks/Turns→架势与步法转身，Handspring/Spring→翻腾候选，走跑与 General→拼接/ locomotion 基准。该页未列倒地起身、器械或双人成套动作。ACCAD 同时提供 C3D、BVH、AMC/ASF 等，说明应保留来源格式而非只留一种导出。
2. [KinemIQ](https://kinemiq.app/free-motion-capture-data/)列出 115 条 ACCAD 武术片段，覆盖踢、拳、blocks、ducks、side steps，以及 crawling、lying down、getting up，可补格挡/闪避和倒地/起身分类；170 条 100STYLE 提供多风格走、跑、站立及倒退/侧走。页面明确这些片段已 cleaned、grounded、统一 humanoid skeleton，并可导出 BVH/FBX/GLB、root motion 或 in place，因此只能作为清理与双版本导出的实例，不能当作 raw 数据证据。
3. [CMU 数据库](https://mocap.cs.cmu.edu/)有 2605 trials、6 类、23 子类，支持 subject/关键词检索；同一 performer 可能有多个 subject number，但每个 subject 有独立校准骨架，且 toe/hand 有噪声、finger/thumb 数据应忽略。[格式说明](https://mocap.cs.cmu.edu/info.php)区分 C3D 标记点与 ASF/AMC 骨架/动作，并给出英制及比例到米的换算。这证明来源标签、骨架校准、单位转换和缺陷都必须可追溯。
4. [Khronos glTF 2.0](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#animations)规定米制、右手系、+Y 向上、+Z 向前，动画以节点 TRS channel、秒制 sampler input/output 表达。这可支撑统一 GLB 交换层，但不规定武术语义、接触或拼接规则。

## Implications for the spec

**建议最小记录**：`schema_version`、不可变 `motion_id`、`category/tags/status`，`source{url,author,license,asset_id,timecode}`，`artifacts{original,clip,project,raw,cleaned,root_motion,in_place,preview,contacts}`，`capture{subject_id,rig_id,source_fps,fps:30,frame_range}`，`space{units:m,up,forward,ground}`，`pipeline{engine,model,version,parameters}`、文件哈希及 QC 报告引用。分类标签与稳定 ID 分离，原始文件永不被规范化结果覆盖。

**建议关系结构**：双人共用 `timeline/world_space`，`participants[]`记录 actor、角色、动作轨道和初始变换，`interactions[]`按帧区间记录攻防双方、接触骨骼/目标与事件；武器用独立 `props[]`轨道，`grips[]`记录持有者、握持骨骼、生效区间和局部变换，避免把武器烘进人体骨骼。

**建议组合语义**：`phases[]`使用带起止时间的 enter/loop/exit（移动）或 anticipation/attack/contact/recovery（攻击）、support/flight/landing（翻腾）；`entry/exit`记录 root 位姿、速度、朝向、支撑脚和接触，`transitions[]`记录可接 ID、姿态条件与混合窗口。以同一份身体曲线加独立 root 轨迹派生 root-motion/in-place，GLB 作交换层、FBX 供 DCC、BVH 可选，JSON sidecar 保存上述扩展语义。

## Open questions or not researched

未逐条下载播放 ACCAD/KinemIQ/CMU 动作，具体时长、画面质量、30fps 重采样损失及翻腾可用性仍须实测；掌法、器械、双人配合不能由上述目录推定已覆盖。武器类型词表、接触容差和可拼接阈值尚未标定，不应预设通过值。
