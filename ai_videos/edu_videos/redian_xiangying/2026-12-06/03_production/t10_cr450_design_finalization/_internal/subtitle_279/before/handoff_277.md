# 当前制作交接

follow-up277：用户“好的，出正片把，注意我们做的是9：16视频，字幕不要出边界”批准当前京沪版音轨并要求出片。保持模块2交接v7／creative_plan revision8和双语讲稿，不讲正式开行日期。

已生成并下载4个Seedance2.5竖屏1080p任务，共53秒原始动态画面，回执credit_count合计3392，无重提任务。FX03/04合为连续22秒制动示意。实际采用中文46秒／英文53秒AI视频、18／16秒历史新闻视频、16／17秒真实图片，来源音轨全部移除；只使用已批准旁白。素材采用区间、任务ID、源与成片SHA在_internal/final_277/adopted_media.json及renders/final_277/{zh,en}/edit_timeline.json。

final/cr450_jinghu_zh.mp4为80秒，英文为86秒；均1080×1920、30fps、SAR1:1、H264/AAC。字幕在原生尺寸烧入，中文18条、英文25条；逐条实际libass渲染边界检查通过，短尾标点/词组已重分配。机器检查见_internal/final_277/machine_validation.json，完整43条边界见subtitles/rendered_bounds.json。

preview.json／preview.en.json为实际整片视频入口，保留5场13镜进度导航。已用Chrome实测视频加载、1080×1920、80／86秒、播放推进与10个镜头跳转、高亮，双语桌面／手机页面截图与回执在_internal/final_277/preview_checks/。

不能把抽帧当连续动态观看。独立内容与视觉当前只审实际编码帧、字幕和时轴，完整动态／声画关系、远程ASR与代理实际回听未做，content.final／visual.final尚未登记通过。delivery闸门应保持未通过；候选可供用户观看，未锁片、未发布，仍需完整动态审查和人工剪辑批准。保留旧设计／试听及失败与更正审计。
