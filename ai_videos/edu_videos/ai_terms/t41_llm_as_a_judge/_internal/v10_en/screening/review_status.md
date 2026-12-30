# 英文 V10 · LLM as a Judge

英文字幕预览共 5 章、35 镜，约 11 分 21 秒。教学顺序为定义及评测规模、组件与工作流、单一总分与位置等偏差、改进方法、完整技术案例。命令 python screen.py 启动本机 8851 预览。解压 Judge.zip 打开 atlas.html 可离线观看。map.html 是英文实验及讲稿，lab.json 是样例输入输出。示例使用模拟的候选文本与模型判决，校验和指标由 lab.py 计算。原版保留，未锁片。

口播文本及板书分别见 oral10.json、board10.md。管理端有声预览未发布。当前播放时长按英文阅读速度估计，没有音轨。媒体服务经用户批准重启，已确认 seed_audio_1.5。目录未标英文专用声音。真人播客女、沉稳解说Pro、真人播客男三种备选都没有收到试听文件。音频尚未做转写、回听或验收。三个开场任务及一个规模段任务的清单位于 audio 下。fetch.py 查询原 ID 并下载成功产物，query.py 只查原提交，人工核对服务状态后再继续。技术故障不切换供应商，不另建相同请求。

复现字幕版时，先保留 lab.json，运行 python make.py、python lab.py、python verify10.py。首次不带生成文件时，用已有 timing.json 跑 python lab.py 生成 lab.json。模板读取同目录树 V9 播放器及基础图形函数。
