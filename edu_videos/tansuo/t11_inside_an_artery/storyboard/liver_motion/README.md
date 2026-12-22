# t11 肝脏段动态预演 v5（详细版，待审）

follow-up067 起，正式画面路线改为 Codex 写实关键帧 → Seedance 动态视频 → 后期网页标注；本目录 v5 仅保留为科学结构、空间关系和运动参考，不再作为正式首帧或成片候选。新首帧与提示词分别在 `../keyframes/`、`../keyframe_prompts/`、`../video_prompts/`，生成状态以 `../keyframe_manifest.json` 为准。收费 Seedance 视频未提交，仍须用户人点。

follow-up065：按用户要求扩展为18镜、150秒的本地Blender无声机制预演。中文标签 `v5/liver_journey_v5.mp4`，英文标签 `v5/liver_journey_v5.en.mp4`。详细对白在期目录 `script.md` / `script.en.md`；无声视频压缩了动作时间，不能直接用它的150秒去卡讲稿或加速配音。

| 镜头 | 秒数 | 连续动作 |
|---|---:|---|
| L01–L03 | 23 | ApoB与加脂配合装配、颗粒单层剖面、运输囊泡经高尔基至分泌 |
| L04–L06 | 24 | 毛细血管LPL卸脂、IDL分叉、LDL异质性比较 |
| L07–L11 | 43 | 表面蛋白识别、内吞、受体回膜与货物分路、溶酶体拆包、后续利用/储存/肝胆去向 |
| L12–L14 | 25 | HDL形成与成熟、SR-BI选择性卸货、CETP交换 |
| L15–L18 | 35 | 他汀抑制合成、细胞反馈与受体增多、PCSK9相关受体降解、持续循环 |

来源与不能省略的限定在 `../../research/liver_deep_dossier.md`；镜头源 `sequence_v5.json`，原动画 `render_v5.py`。颜色、数量、时间和几何形状均是功能示意；剖切线框不是细胞真实开口，疏水核心小珠不是精确分子计数。L03、L05、L10的膜转运使用过程省略，不构成人体分子结构或完整膜融合重建。正式科学画面仍须独立审查。英文版本只翻译屏幕标签，无中英配音。

1280×720，本地12个运动采样帧/秒，编码24fps；重复帧不冒充24个独立运动采样。四镜扩大取景，并修正LDL剖面的载荷配色，见 `reframe_v5.py`（L04/L06/L07/L08构图、L06/L10载荷）；原帧保留，修正帧在 `v5/reframed/`，正式当前编码优先使用完成的修正帧。`*.encode.json`记录实际帧目录、源指纹、标签与视频SHA。

在仓库根目录重建（可按镜号续跑）：

```powershell
python edu_videos/tansuo/t11_inside_an_artery/storyboard/liver_motion/build_v5.py render
python edu_videos/tansuo/t11_inside_an_artery/storyboard/liver_motion/build_v5.py reframe
python edu_videos/tansuo/t11_inside_an_artery/storyboard/liver_motion/build_v5.py refine-pcsk9
python edu_videos/tansuo/t11_inside_an_artery/storyboard/liver_motion/build_v5.py refine-transport
python edu_videos/tansuo/t11_inside_an_artery/storyboard/liver_motion/build_v5.py encode
python edu_videos/tansuo/t11_inside_an_artery/storyboard/liver_motion/build_v5.py concat
python edu_videos/tansuo/t11_inside_an_artery/storyboard/liver_motion/qc_v5.py
python edu_videos/tansuo/t11_inside_an_artery/storyboard/liver_motion/qc_v5.py sheets
```

修改渲染源后禁止直接混用旧帧；先把受影响输出移到同目录历史区，核对目标确在本期目录内，再重建。当前独立研究审因Kimi额度失败，详见 `../../reviews/liver_v5/research_review_attempt.json`；技术检查、作者抽帧检查与独立科学/台词/画面放行是不同状态。未提交收费视频生成。

作者运动抽查另修复了搬运小点缺失出发位置关键帧的问题：`refine_transport_v5.py` 对 L01/L04/L11–L15 补齐运动路径，完成帧存 `v5/refined_motion/`，编码优先于 `reframed/` 与原帧；每个对象的出发、到达帧和位置写入对应 `render.json`。`refine_pcsk9_v5.py` 为L17补上随受体转运的包膜示意。旧输出仅用于追溯，不作当前画面依据。

## v4历史版本（以下描述仅适用于旧40秒方案）

五镜共40秒，无声。正式配音尚未校准；本产物用于审运动、构图和讲解顺序，不是最终成片。

| 镜头 | 秒数 | 镜内运动 |
|---|---:|---|
| V23 | 7 | 镜头接近肝脏定位模型，尺度涟漪扩展 |
| V24 | 7 | 他汀作用标记接近酶，合成产物出现间隔加长 |
| V25 | 9 | 沿膜移动，受体位点逐渐增多，LDL持续经过 |
| V26 | 7 | 跟随一颗LDL结合、膜内陷、囊泡分离 |
| V27 | 10 | 时间省略后拉远，较少颗粒仍在循环 |

成品为 `liver_motion_v4.mp4`；分镜使用五张 `Vxx_poster.png`，由对应动态帧提取。`Vxx.mp4`、`.blend` 与 `frames_eevee/Vxx/` 可追溯。旧 `frames/` 是早期Cycles试验，不进入当前视频。

深色环境、暖金LDL、青色膜、折叠曲线受体均是功能示意。肝脏定位与细胞尺度之间有剪辑省略；不把LDL放大到器官尺度。受体不是原子结构重建；V26前侧为剖切、囊泡线框代表包膜，实际细胞膜没有展示用的缺口。颗粒数量、颜色和时间均不作定量证据，V27也不表示所有脂质被清空。

本地Blender EEVEE渲染960×540、12个运动采样帧/秒，FFmpeg封装为24 fps。无外部收费生成请求。顶部短标题及功能图例用于识别，不使用机制流程卡替代运动。

重建：仓库根目录运行 `python edu_videos/tansuo/t11_inside_an_artery/storyboard/liver_motion/build.py render`，再运行同脚本 `concat`。`encode V24 V26` 可单独更新叠字。渲染器会跳过已存在的帧；改模型或动画后必须先将受影响镜头帧目录移到本目录内单独的历史目录，再重渲，不能将旧帧混入新版。

原预览入口不变。全片台词、知识口径与323秒估算不因本次美术改版改变。最终音频听审、正式科学模型质量与成片审查仍属于后续阶段。
