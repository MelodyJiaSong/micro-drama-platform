## k1005 飞龙探云手 · hand05

work_unit_id: c1_k1005_hand05_r1

结论 k1005 hand05 动作=通过 美术=未审

本项证据目录 `k1005_hand05/`。正式 Web 未审，用户未确认。电影整组未齐，单张核查意见仅绑定下列图。

- 被审 ZIP `skills/k1005_飞龙探云手/Unity/hand05/k1005_hand05_Unity.zip`，SHA-256 `b74dd154cd40538a3a39e4ed51a3f2df360a358e9e43fe2fd8a66e6946ce3abf`
- SHA256SUMS SHA-256 `146ee5139e31fa1fb9a9f35a11b14c4ce9ba1acc8a409653228d554175d3d3d0`，实核 134 项，坏项 0。
- 冻结文件 `k1005_hand05/冻结.md`，SHA-256 `3ed07e84d2b18378e491b73b720648859b9bbd5e2b2bb2db3ebeffc607d0f75a`
- 电影 `skills/k1005_飞龙探云手/cinema/g01/Wide_0068.png`，SHA-256 `7f1da65485842e0143b2780d30ccee1aaf99cb00dbad6490730899b24cc5327d`
- U0 对应 long_base 的 4030 毫秒。每帧映射核对无错，彩色与灰白的动作表相同。

### 分支与画面判断

- 原作还原通过。long_base、long_measure、probe128_close 对应同一近位。U28 小步、U38 提手、U60 抢入、U68 贴腰，U70–71 仅近位闪白，U72 退亮。无伤害、回飞物或远程手形。原片 F133 已回位，替身 U78 起退、U93 足跟稳住，填补跳帧后仍赶在下一次对手动作前。具体手指、腰袋与退步均为表演补全。
- 分支通过。long_four 四次无框、酒、酒、无框，long_cliff 中次为钱，long_back 和 probe128_back 第二次金刚符，long_middle 第二次还神丹，duel_base 单人取龙泉剑。item、coin、far 各 110 帧均保持单体探手和闪白。道具名称、奖框停留、单挑人数及第三敌外形没有逐一另拍，这些样本用于验证共同行为，不能据此声称每个站位都有独立场景。
- 额外反证。若只换亮点，far 仍会碰近位。实测 U68 主轨指端 (−0.851,0.929,−0.192) 对腰点 (−0.855,0.960,−0.164)，far 指端变为 (−1.119,0.929,0.582)，新腰点 (−1.115,0.960,0.610)。各自间距约 42 毫米，far 指端离旧腰点约 0.79 米。主轨根节点 x 从 1.375 到 −0.012 再到 1.367。Hand、Side、Top 可辨绕过对方肘下接近袋口。腰点是空间参考，不能据此认定皮肤或手指精确接触。
- Unity 替身动作及核心效果通过。两版 U56–93 的前俯、近位闪白、撤回均清楚，灰白版也无需颜色提示。轻微衣摆偏硬不挡手，保留即可。工程可复用通过。
- 电影单图可用。石院中三人分层，束发、麻色短衫与护腕可辨，右手在近位肘下抵向袋口，左手收腰，后位未受影响。此时尚未亮，不能据单图推断闪白范围与撤回。

### 双版和开包实测

- k1005_Wide_Composite.mp4，SHA-256 `f6db0f66f080b5f5f5eaaaf17bf4fa96f4f3a54c6345ca303f0b1f6d41f2dcbf`。1920×1080，50 fps，无声，原速及四分之一速各 110 帧，播放完整通过，画面动作通过。

- k1005_Wide_White.mp4，SHA-256 `36c9afa107d6396175cccfccf45b6283f97c1c420e65edb83dbb0c40b4082121`。1920×1080，50 fps，无声，原速及四分之一速各 110 帧，播放完整通过，画面动作通过。

- 私有工程 `_internal/performance/runtime/blind_trail128_1005_hand05/C1Motion`。日志 `_internal/performance/runtime/blind_trail128_1005.log` 正常退出。本轮重开实测 `_internal/performance/runtime/blind_trail128_1005_hand05/_internal/performance/renders/proof/k1005/reopen.txt`，SHA-256 `c33c7f0eba72b685390bb7c820ca10565ff1cc9d1a3c7212c77d555b0550a5e7`。
- 场景 Assets/C1/LibraryC1/k1005/k1005.unity，GUID `37e9c09fc4df1f90997631873629da13`，18 条曲线，逐采 U0..109，缺失 0。U43 改步长后量得 0.01416589 米，复位误差 0，核心关闭 True。衔接 184 样本，施受双方和衔接的臂限、腿伸长记录均为 0。转向 42 度漂移 8.42937E-08 米，改接触点 0.2599886 米，姿态响应 0.2579219 米。

- 本轮 15 份表与原包逐字节一致。七幅校准重绘有 7 幅字节相同。

- checkproof 通过，七图和三份主表均一致。

### 阶段一实际原片绑定

| 原片 | 实机 PID | 全幅帧数 | F0 时间 → 首幅@时间 | 原片 SHA-256 |
| --- | --- | --- | --- | --- |
| long_base/frames.dat | 65796 | 768 | 4550 → F110@4590 | a65bf17ef83f261ac1a9f009a77e6985856a42d7a279a51cc82647b987ccb454 |
| long_measure/frames.dat | 12252 | 768 | 4550 → F110@4590 | a65bf17ef83f261ac1a9f009a77e6985856a42d7a279a51cc82647b987ccb454 |
| long_four/frames.dat | 21692 | 773 | 4550 → F110@4590，8190 → F178@8230，14650 → F276@14690，18830 → F332@18870 | cdaf6f561827b6bec938c3e9a386d3883d5c5c1b9f93d6e980457ae7baf53f5b |
| long_cliff/frames.dat | 15148 | 1100 | 2690 → F95@2730，7370 → F177@7410，13350 → F260@13390 | fbfb30ebd298200e1d44f25476e96c7752dd1dfe5cff60668f34ca9a2148d593 |
| long_back/frames.dat | 47788 | 1009 | 2730 → F96@2770，7450 → F177@7490 | 0c6b24c5ee3077e8a474e966f3e9c7ea2ab0610f51d88f13550ac90c6e741344 |
| long_middle/frames.dat | 14628 | 1012 | 2770 → F97@2810，7530 → F180@7570 | 62680d70b51fed2aecb78d11ae3bc27e048553d6e50baed08b7c771e2270ec8b |
| duel_base/frames.dat | 32644 | 4147 | 92846 → F2125@92886 | f89f6d8cb9b28e939cbbd84004763ff3b7cb339ab4523c92021b7a45dd12e2da |
| probe128_close/frames.dat | 55752 | 768 | 4550 → F110@4590 | a65bf17ef83f261ac1a9f009a77e6985856a42d7a279a51cc82647b987ccb454 |
| probe128_back/frames.dat | 40344 | 1009 | 2730 → F96@2770，7450 → F177@7490 | 0c6b24c5ee3077e8a474e966f3e9c7ea2ab0610f51d88f13550ac90c6e741344 |

