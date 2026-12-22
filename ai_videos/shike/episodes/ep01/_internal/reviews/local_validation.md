# EP01 出片前材料 ready · 局部验证结论

状态：**ready，待用户最终review；未授权提交视频。** 版本：故事v1、修订分镜、28秒、6镜、9:16。

用户在推荐的“局部验证后ready”与“重新完整验证”中选择“那你推荐的来”，并要求“好了之后给我preview url”。本次只局部复核及一致性核对，没有第二次完整validation。

## 已完成

- 首轮完整审查9项，保留原报告、原评分与旧版不可出片结论。
- 本轮独立复核physics、continuity、framing、prompt_text、role_c1的修复及依赖；character、dialogue、native_ear、era仅由原审稿人核对范围和证据沿用，不冒称新fresh-context重审。独立观众对不变故事主线的结论沿用。
- 三张烹饪首帧补回左右支撑，st4上面为浅色未形成焦壳的状态；手部入画方向与镜间时间省略已统一。
- 翻面抬离板12厘米再绕中心短轴旋转，设计最低净空约4.16厘米。按独立framing补算，机位斜距改0.90米，肉块上缘14.034333°小于半视角14.420773°。st3板底0.20米、板顶/瞄高0.23米统一；行为档案同步。
- 局部机检：6图画幅与媒体哈希、6镜角度、28秒时长、故事/镜序/人物/对白范围一致；6份资料包、现行俯视图、故事板和分镜机检通过。
- 浏览器实测管理页显示1场、6镜、首帧6/6、28秒，当前图可完整放大；每镜有分拍与资料包链接。

本轮9项均本人tick后收轮。末尾三处小修复按审稿人明确补算和现行机检落实，以工具 `conclude --accept-fixes` 绑定当前材料；没有第三轮独立复审。原评分、N/A和模板风险完整保留。不适用的英文对白、庞贝时代和完整人物画高等维度没有改成高分，按本系列已定范围排除。

## 证据

- 首轮：`ai_videos/shike/reviews/ep01_20261122-214018_pregen_r1/`。
- 本轮局部验证：`ai_videos/shike/reviews/ep01_20261122-220118_pregen_r2/结果.md`、各项reports与framing透视补算work。
- 机检：`.audit/adhoc_agents/2026-11-22/shike-ready/local_machine.json`。
- 沿用范围哈希：`.audit/adhoc_agents/2026-11-22/shike-ready/carry_evidence.json`。
- 本次媒体服务中文辅助任务 `ae329afb-b07c-497e-86cf-1cac92461b33` 最后状态unknown，没有最终正文，未采用其结果；保留原ID，不重新提交。辅助失败不新增放行门槛，主流程验证继续按已有独立审查与机检完成。

## 用户review与之后的边界

用户review入口：`http://127.0.0.1:8766/drama?drama=ai_videos%2Fshike&episode=ep01&module=filming`。这是**生成视频前的图片故事板**，含6张首帧、动作分拍、参考与Prompt，符合本次用户指定的review阶段；不是已生成成片。

全片无对白，28秒静音预览仅用于节奏定位，未作为ASMR听感通过证据。真实煎烤/溪流声、动态手指、夹具接触、食物形变与声画同步在视频生成后审查。夹柄无实测尺寸，须保持工具同框并在出片后核对。石材适用性不由AI图片证明，本片非烹饪安全教程。

ready不替代用户最终review、真实听审/范围确认或Seedance人点；production_checklist中的audio与release仍待用户，不代签、不提交视频。
