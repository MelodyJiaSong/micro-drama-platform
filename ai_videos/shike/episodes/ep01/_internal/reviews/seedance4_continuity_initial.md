---
worker_id: seedance4_continuity
stage: pregen-local-text
role: validator
level: physics-continuity-role_c1
work_unit_id: shike_ep01_seedance4
status: complete
blockers: []
confidence: medium
---

# 七镜四秒版局部文字可拍性初审

独立 Codex 审稿；范围为本次合并动作与相邻状态依赖，未重新进行完整创作审查。未调用外部服务、未修改制作源。新首帧尚未纳入，本文不代表图片或视频验收，也不代替正式冻结单本人勾选。

## 结论

当前文字未发现 critical / major。七镜依次为 st2/st3/st9/st10/st4/st5/st6，时长 4/4/4/4/4/4/6 秒，总计 30 秒；满足每镜不少于 4 秒。无对白、无木砧板、两芦笋两红椒两黄椒三胡萝卜的约束得到保留。

Vision 对照：洗石、架板点火缩为两个动作镜，随后油膜、调味、焦壳、烤菜和切面仍占 22 秒，能接上“近看煎烤、听滋声、看到想吃”的核心。这里仅判断新增动作没有破坏该方向。

| 检查 | 证据与判断 |
|---|---|
| st2 冷石承重 | filming.action 明示岩片靠两块卵石，扶手只稳住远缘；4 秒仅完成已开始的薄水幕与最后残泥清除，不要求单手举起整石或完成从厚泥到全净。 |
| st2→st3 干燥 | story 和 st3.action/overhead.skip 均写充分清洗、完全干燥与搬运在画外完成；不把 4 秒洗石等同干燥。此处是明确时间省略，不能出成水滴未干即点火的连续动作。 |
| st3 四秒动作 | 5 厘米下放 1.2 秒、松手退开 0.5 秒、取近旁工具并斜入 0.5 秒、点木纤维 1 秒、退工具 0.8 秒。预设工具近旁、喷嘴朝目标，且仅要求纤维接住小火，不要求木枝完全燃旺，正常速度可执行。取用段紧凑，不能额外加伸手搜索、翻找或重新调握。 |
| st3 空间闭合 | 两支撑内缘 x=1.90/2.10，净跨 20 厘米。点火器握柄约 (2.22,1.70)，端部约 (2.02,1.94)，长度约 31.5 厘米，能到达木纤维平面范围 x=1.925–2.075、y=1.92–2.08。该斜向路径先从右支撑近缘外侧通过，再进支撑之间；手留在近侧，工具进入。 |
| st3 冷热与握持 | 放板时尚未点火，双手托冷石；落稳并退手后才单手取点火器，另一手无并行持重职责。火苗只点下方木纤维；st9 另有画外预热，非点火即够热。 |
| st9→st10 调味 | 薄油 4 秒独立；牛排画外放到板面。st10 撒盐 0.8 秒、移握 0.7 秒、两短转 1.5 秒、收回 1 秒；另一手从开镜就稳磨器下部，不需凭空换工具或单手悬持后自转。双手在热面上方，不碰板。 |
| st10→st4→st5→st6 | 首面煎制、配菜烹饪、熄火降温和静置分别有画外省略；不要求数秒把生肉变熟。st6 只切断预先深缝的底部连接，6 秒完成切断、退刀、叉起 3 厘米与停留合理。 |

## 实际画面待验，不作文字缺陷

1. st3 的 0.5 秒取工具段是最紧部分：实际画面须显示工具确在右前近旁、拿取后无需翻转握柄。若生成出现加速或动作不全，最小修法是开镜把点火器向退手终点靠近，或将取用/斜入扩到约 0.8 秒、从点火保持和末尾停留内调剂，不缩短镜长也不增加新镜。
2. st3 支撑前缘绕行净空较小，实际喷嘴应从支撑前下方斜入，不能穿石。坐标只证明可走通，不证明首帧已呈现通道；新图需核验。
3. st3 overhead 的 object.h=0.23 是初态顶面，落稳后顶面为 0.18；首帧须仍有约 5 厘米待下放间隙，不能已落板却继续向下穿入支撑。

## 本次输入 SHA256

相对路径均基于 C:/workspace/micro-drama-platform；以下版本之后若改动，须只对受影响项复核。

| 文件 | SHA256 |
|---|---|
| ai_videos/shike/README.md | 44e8ae54624f38f58028434951455ea0f95aad82f430984915e3916de33184ad |
| ai_videos/shike/workflow.json | 046e9e7fee0ec0ca6a02bb4d2038b06a2729e1c9562cf7929edf65b080033890 |
| ai_videos/shike/episodes/ep01/story.md | acf1322fe832d0d7c332dee2d077b27fce10f3cb68d5984cda677aa141040053 |
| ai_videos/shike/episodes/ep01/filming.json | c1f3deca321d784b7ab05081f33f735f588c011d8a8d4ea2b469d23f7db20564 |
| ai_videos/shike/episodes/ep01/scenes/s1/shots/st2/planning/overhead.toml | cae2493b5594f5616d2c127deebfc041c6062788e7f335950285c80a9436c905 |
| ai_videos/shike/episodes/ep01/scenes/s1/shots/st3/planning/overhead.toml | d666278600062bf06a1295a5e05e33e22850b583fd7c8f628043a3ae3a5b0a9f |
| ai_videos/shike/episodes/ep01/scenes/s1/shots/st9/planning/overhead.toml | 137e8baf06bce7484bf2b580a0e8b53e97b1e85e8c7376a2be9f5ebff183d5c4 |
| ai_videos/shike/episodes/ep01/scenes/s1/shots/st10/planning/overhead.toml | 549911924a2a3d066178c72ac7bf433a848c12fa3434f3901cb91f3a28800681 |
