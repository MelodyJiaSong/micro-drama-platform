## k1011 灵葫咒 · trail04

work_unit_id: c1_k1011_trail04_r1

结论 k1011 trail04 动作=通过 美术=未审

本项证据目录 `k1011_trail04/`。正式 Web 未审，用户未确认。电影整组未齐，单张核查意见仅绑定下列图。

- 被审 ZIP `skills/k1011_灵葫咒/Unity/trail04/k1011_trail04_Unity.zip`，SHA-256 `53dc19bd0a9d57150db96c1ba49e6d85beea77a77aafbda45161100fdfb2b334`
- SHA256SUMS SHA-256 `415300b40c0cc5337e6cea0d95cacdccab80bf8869375e248d553d3caeb9ad4f`，实核 192 项，坏项 0。
- 冻结文件 `k1011_trail04/冻结.md`，SHA-256 `cab7bb86da891bb1cd016e8821fb888c7985a6874c8846ab1d731811ebcaa4a3`
- 电影 `skills/k1011_灵葫咒/cinema/g01/Wide_0117.png`，SHA-256 `d9da3e18b06eaf309c0f39dfe59033e790da7825cadc72650b7fe0bee991028e`
- U0 对应 hu_forest 的 19800 毫秒。每帧映射核对无错，彩色与灰白的动作表相同。

### 分支与画面判断

- 原作还原通过。hu_forest、hu_forest_recheck、probe128_vessel 中第一次 17 归零，第二次 15 归零。主轨 U60 指出，U70–93 桃色短影聚在近位身上，U104–117 先右上拔长再向左上弯，三股间能见两道空隙。U123–138 断尾收圆，U157 退尽。U160 是源片数字拍，U162 才闪白，U175–212 单体渐隐，U233–249 收回。未加飞向施术者的横束，地上的旧剑也未变成本术。
- 分支通过。second 252 帧只剩后位，尾迹从后位升起，独自闪白退出。failure 250 帧仍走上升与散尾，两人不闪不退。hu_fail、hu_checked_fail、probe128_failed 两人仍各 540。hu_success 虽名 success，实为 26 和 162 留场的失败，不能把低血或看见光尾当成成功。失败文字框停留属游戏界面。
- Unity 替身动作及核心效果通过。两版 U107–138 可见头部转向、根部离开目标及尾部缩短，成功与失败在尾迹之后分开。初段光团略圆，读向清楚，非阻断。工程可复用通过，像素复现例外见下。
- 电影单图可用。林中三人，前位肩胸生出浅杏色三股带尾与亮头，逆向内弯，未连到李的手，后位保持防守。李的高束发、粗布层次、腰带及平指清楚。此帧二敌仍完整，未提前消失。

### 双版和开包实测

- k1011_Wide_Composite.mp4，SHA-256 `c574cfb84efb3e744b460cd9001ebd9dd367a33fb9cd690d7b455443e623b491`。1920×1080，50 fps，无声，原速及四分之一速各 252 帧，播放完整通过，画面动作通过。

- k1011_Wide_White.mp4，SHA-256 `bf717ee881f7f754c588f2ffccf4f632585cfd7ed7106130fde18fd62f75e34e`。1920×1080，50 fps，无声，原速及四分之一速各 252 帧，播放完整通过，画面动作通过。

- 私有工程 `_internal/performance/runtime/blind_trail128_1011_trail04/C1Motion`。日志 `_internal/performance/runtime/blind_trail128_1011.log` 正常退出。本轮重开实测 `_internal/performance/runtime/blind_trail128_1011_trail04/_internal/performance/renders/proof/k1011/reopen.txt`，SHA-256 `fd4cc38c3e8853d66c3d5e7af4476654a3477b505cc8a8b4dee55e9dd256c908`。
- 场景 Assets/C1/LibraryC1/k1011/k1011.unity，GUID `aa58aa1432adc60b6fbd784d93e18b8d`，17 条曲线，逐采 U0..251，缺失 0。U117 改步长后量得 0.01500003 米，复位误差 0，核心关闭 True。衔接 184 样本，施受双方和衔接的臂限、腿伸长记录均为 0。转向 42 度漂移 8.42937E-08 米，改接触点 0.2760549 米，姿态响应 0.0752678 米。

- 本轮 11 份表与原包逐字节一致。七幅校准重绘有 1 幅字节相同。

- 自动 checkproof 未过，首先报 Hero U117。另行核满七张，共 17 个不同像素。差异图名、不同像素数及通道最大差为 Hand_Composite_0117.png 2/4、Hero_Composite_0117.png 2/53、Side_Composite_0117.png 1/5、Wide_Body_0117.png 4/45、Wide_Composite_0117.png 4/45、Wide_White_0117.png 4/17。放大见 pixels.png，差异零散分布于发肤衣物边缘，没有姿态或轨迹变动。人工判作非阻断，自动项保留失败。

### 阶段一实际原片绑定

| 原片 | 实机 PID | 全幅帧数 | F0 时间 → 首幅@时间 | 原片 SHA-256 |
| --- | --- | --- | --- | --- |
| hu_forest/frames.dat | 4676 | 876 | 20320 → F409@20360，28166 → F614@28206 | 6d92316703cbdfffee5e6059f7fa5b0398dd937e7a3715b7bb8a209ee60b7e2c |
| hu_forest_recheck/frames.dat | 44252 | 876 | 20320 → F409@20360，28166 → F614@28206 | 6d92316703cbdfffee5e6059f7fa5b0398dd937e7a3715b7bb8a209ee60b7e2c |
| hu_fail/frames.dat | 38720 | 780 | 4590 → F111@4630 | 9481c299270ce2b24e120a8899e94e8c15ef724b62e5af245a960eb33109338c |
| hu_checked_fail/frames.dat | 46388 | 780 | 4590 → F111@4630 | 9481c299270ce2b24e120a8899e94e8c15ef724b62e5af245a960eb33109338c |
| hu_success/frames.dat | 40600 | 822 | 16910 → F352@16950 | 1a4cc4bb2dd0e636bfb1ac0fcb9c884dfb0560f33074e1e71b5a796ccf5fb2e0 |
| probe128_vessel/frames.dat | 59652 | 876 | 20320 → F409@20360，28166 → F614@28206 | 6d92316703cbdfffee5e6059f7fa5b0398dd937e7a3715b7bb8a209ee60b7e2c |
| probe128_failed/frames.dat | 10936 | 780 | 4590 → F111@4630 | 9481c299270ce2b24e120a8899e94e8c15ef724b62e5af245a960eb33109338c |

