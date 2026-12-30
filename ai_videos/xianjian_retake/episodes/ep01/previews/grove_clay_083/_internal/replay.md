# 林道遇袭 · 白模动作试片

两台摄影机使用同一个三维场景和动作时钟。每条 43 秒，1280 × 640，60 fps，画面无字，整条静音。白色是持剑关节人，圆形和尖角分别标识两只小怪。后来入场的大怪有可以张开的甲片、一根长藤和浅色核心。动作编排参考本集林战第 27–55 镜的攻防顺序。没有调用在线出片服务，也没有改动正式场镜。

## 观看与调整

在浏览器打开 [动作复看页](../review.html)。空格控制播放，A 切换机位，左右键逐帧，Shift 加方向键跳到相邻招式，L 循环当前一招。离线迁移时，解压 [双机位复看包](bae09b513945/duel_review_bae09b513945.zip) 并打开其中的 review.html。

- 4.32–6.64 秒，从俯视看圆怪穿越背后，再看白模追尖怪时为什么斩空。
- 7.88–13.70 秒，从侧面看格挡、低头、回挑、劈落、转身和正蹬怎么衔接。
- 20.65–25.39 秒，先挡住第一鞭，连续俯身避高、收膝避低、侧跨避纵劈。
- 32.39–40.33 秒，顶风后滑，接助跑、跳劈、落地、撤步和横斩。第 37.68 秒触甲，第 40.12 秒横切核心。

## 本地复现

使用支持 OpenGL 4.3 的环境，Python 需安装 NumPy、SciPy、Pillow、OpenCV 和 ModernGL。FFmpeg 和 ffprobe 需能从命令行运行。以下命令从本目录依次执行。前两条将两条视频输出到仓库的 `.cache/grove_clay_083`，后两条更新本地预览与离线复看包。

```powershell
python export.py --mode track --width 1280 --ss 1.32 --spp 3 --name motion
python export.py --mode top --width 1280 --ss 1.32 --spp 3 --name overhead
python publish_local.py
python review_page.py
```

`choreo.py` 和 `exchange.py` 定义身体、脚步和持剑手的运动。位置用米，时间用秒。关节求解在 `body.py`。两只小怪与大怪的运动在 `targets.py`，藤鞭和风在 `vines.py`。摄影机由 `stage.py` 控制。移动碰撞时刻后同步调整 `publish_local.py` 里的分段和缩略图采样时刻。

## 验证范围

- `analyze.py` 检查关节速度、腿长、剑尖到地面和身体的距离。`focus.py` 检查投影位置和近身间距。
- `contact_test.py` 以每秒 240 次采样，计算剑刃线段与几何模型的相交区间。第 15 秒刻意扫空。
- `check_media.py` 对两条交付视频逐帧检查时间戳、色度和相邻画面，另核对分段、缩略图及文件版本。
- `check_web.py` 在本地管理页跑完整播放和节点跳转。`check_review.py` 检查离线页的切换、变速、逐帧、循环和重播。网页测试需要 Playwright 与 Chrome。
- 试片使用关键姿势、连续插值和逆向运动学，受击和击退按动作时序编排。此处只验证动作与播放，未作正式成片审定。

