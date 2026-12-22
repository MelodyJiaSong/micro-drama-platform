# 当前制作交接

follow-up279：用户要求字幕放大2.5倍并作为后续各剧默认。本版中文48→120、英文44→110，短边1080为基准同比缩放；唯一配置为.agents/references/project/subtitle_style.json，tools/subtitle_style.py与既有两类合成入口已读取。CONVENTIONS与频道设计指南、短剧成片交付入口均有引用，工作流目录已登记。

字幕重排41条中文／60条英文，保留全部台词与80／86秒音轨时轴；最多两行，字号未缩小。来源标注与部分底部画面信息已重新摆放，给大字幕让出空间。保留已确认的13镜、画面源、全部配音；无新的外部请求、生成或费用。旧片保存在previews/final_277_r1，旧证据保留在_internal/final_277。

当前final/cr450_jinghu_zh.mp4、英文版均1080×1920、30fps，实际剪辑在renders/subtitle_279/{zh,en}/edit_timeline.json，包含烧录时冻结ASS SHA。内部资料在_internal/subtitle_279：101条原生字幕边界、全片解码、实际编码抽帧、SRT/ASS字体大小校准、播放器双语加载播放与场镜跳转，以及独立视觉局部复核。

本次只复验字号、分段和被影响的文字位置，不重复全文创作或音频生成。完整动态观看仍缺能力，content.final／visual.final未登记通过；未锁片、未发布，保留原有完整动态审查和人工剪辑批准缺口。
