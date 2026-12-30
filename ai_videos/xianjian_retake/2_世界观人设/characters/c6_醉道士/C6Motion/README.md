# 酒剑仙 C6Motion

J43 比例替身，Unity 6000.7.1f1，内置渲染管线，1 单位为 1 米。打开 Assets/Scenes/C6.unity，或点 C6 → Open stage。选中层级中唯一的 Motion desk，在 Game 视图按 16∶9 看。点动作名、帧号和小按钮即可换动作与关键姿势。Play 从当前位置播放。Unity 顶部进入播放模式会从首帧开始。

- Master 是固定全景。Front、Side、Back、ThreeQuarter 和 Top 是场地五机。Detail 和 Contact 跟随脸和接触点。
- 展开 Layers。White 切换成中性哑光，保留核心运动并收短下摆看脚。Bare 只看身体和实物，关闭装饰与飞剑。Body、Props、Weapon、Source、Paths、Fx、Partner、Response、Stage 可单独检查。云中和落水分别有转场。
- 调整 Arc Radius、Blade Scale。或设 Offset Time 为动作局部秒数，Falloff 为影响半径，Adjustment 设为 1，可在该点附近改左右手和视线。手位用米，视线用角度。点 Rebuild pose 重算，修改后另存副本。
- 动作源在 Assets/C6。Score 给出顺序、时长、峰值和时码。Performance、Acting 控制骨架。Stage、Lesson、Encounter、Business 处理空间和反馈。替身由 Tailor 与 Props 生成。工程不读贴图、外部 FBX 或烘焙缓存。所有曲线都由帧号计算，改变播放速度不改输出 fps。
- 导出需本机安装含 libx264 的 FFmpeg 并加到 PATH。选中动作并恢复所需层，C6 → Export selected，选择新空目录。会顺序写无声 color.mp4、white.mp4、分解图与姿态 CSV。原始素材和教学时间线另见角色目录，均不随工程上传。

## v009 局部改动作

原双版保留导出版本。v009 保留手位与视线修正，导出后也恢复预览帧、播放速度、循环开关与暂停状态。先存副本，用 Frame 停在目标帧。Offset Time 填帧号除以 30，Falloff 填影响半径，单位是秒。Adjustment 从 0 推到 1，Hand Offset 调右掌，Left Offset 调左掌。偏移按角色局部方向以米计，先试 0.02。只调整视线用 Gaze Offset，单位为度。关掉 Adjustment 或将时间拖出窗口，姿势应恢复原样。

先算完姿势、翻身和接触，再从这一帧的最终掌心移动。肘部跟随，距离受臂长限制。主动挪开承重手或贴嘴的酒具会改变接触，改完要用 Contact 与侧面检查。不要用偏移代替修改足底、受方或道具轨道。空偏移和单调视线都不应使双掌跳位。导出时保留自选的局部修改。

## 本机打开

在已安装 Unity CLI 和对应编辑器的 Windows 电脑上执行下列命令。下载包解压后把参数改为解压得到的 C6Motion 文件夹。

```powershell
unity open "C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\2_世界观人设\characters\c6_醉道士\C6Motion"
```

## 排演台

七项技能占第一至第七位，其后是 a611 至 a624。Inspector 里的 Frame 滑块可以拖动，−1 和 +1 各走一帧。动作以局部帧号 U0 起计，每秒 30 帧。Master 是彩色和白模共用的固定机位。推荐先按 Peak 再开关 White，随后回到 U0 看完整过程。副本初次打开需重建 Library。

| 动作 | 建议停帧 | 复用界限 |
|---|---|---|
| k6001 御剑术 | 38 / 331 / 347 / 428 / 533 / 652 / 670 / 682 / 703 | 同一人演示。U428 数十六柄朝天，U533 查二十个入地落点。最后一剑先升出、空场再落。 |
| k6002 醉仙封魔大法 | 82 / 444 / 520 / 609 / 744 / 960 | 三段舞剑速度不同。接 a617 前先核对案、酒壶、剑与姿势。 |
| k6003 空中落剑救场 | 114 / 120 / 199 / 215 / 250 | 剑先、人后。蜘蛛退去后留剑等人，触地处看 Contact。 |
| k6004 飞仙术 | 54 / 288 / 561 / 647 / 650 | 乘具与三人一起移动，地面和云中由转场分开。云中五机跟随载具。 |
| k6005 酒神 | 136 / 166 / 195 / 210 / 239 | 两只赠壶分两次交到对方手中。只演赠酒与叮嘱。 |
| k6006 醉仙望月步 | 51 / 78 / 129 / 163 | 看承重、移步与回位。雪地试步为排演补足。 |
| k6007 仙风云体术 | 86 / 122 / 148 / 214 | 提腕、沉掌、吐气、回正。传授时的呼吸节拍为排演补足。 |

Side 在 a622、a623 和 k6005 隔离同伴，后两项 Detail 也隔离同伴。交接双方在 Master、俯视和 Contact 中保留。a613、a614、a624 和 k6006 的 Contact 缩短袍摆便于核足。a624 的 U0–164 是背身叹别，U165–251 是再次交谈时的回身，分开取用。U 帧与原版游戏的变帧时钟 F 各自计数。原版没有提供关节曲线。每条可用版本及复审结果以人物目录的交付核对为准。
