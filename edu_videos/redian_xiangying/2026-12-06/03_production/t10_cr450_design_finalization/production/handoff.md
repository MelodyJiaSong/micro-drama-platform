# 当前制作交接

follow-up280：“缩小20% 然后整体上移，现在太贴近bottom了”。最新共用基准为中文96／英文88、短边1080同比缩放、底部锚点距边260。相对279版字号×0.8、y1780→1660，上移120像素。共用配置与SRT/ASS实际渲染字号和垂直位置标定均已核对。

保留101条字幕原文和每条起止端点，13镜剪辑、所有源视频/图片、已批准音轨不变；只重新换行、调整字幕字号和位置。为避免遮挡，制动三镜条件文字及相关图尺标签轻微上移，未改事实或限定。本轮无新增收费请求或生成。

实际时间轴在renders/subtitle_280/{zh,en}/edit_timeline.json，绑定烧录时ASS SHA与新成片SHA。机器验证、原生边界、SRT/ASS校准、播放器与场镜跳转、独立视觉局部复核在_internal/subtitle_280。旧279片保存在previews/subtitle_279_r1并核对SHA；旧审查不继承为新片的完整动态通过。

当前是可review候选，完整动态观看、最终声画关系与人工剪辑批准仍未完成；content.final／visual.final未登记通过，未锁片、未发布。用户可在原预览URL查看当前两语影片。

## follow-up282 · 发布文件已备

用户“好的，帮我准备publish 文件吧”同意当前字幕版用于打包。publishing/manual_zh与manual_en保存正式文案源和本次视频副本；中文UI目前读取manual/package.json，它是manual_zh的生成投影，不独立维护。两语视频SHA均与subtitle_280原片一致，未重渲影片或生成声音。

中文适配B站／抖音，英文适配YouTube Shorts／TikTok；封面4:3、3:4、16:9、9:16分别排版，使用已验证的中新视频样车历史帧和原生SVG文字排版，无新增图像合成。全部素材来源、CC署名、AI使用事实、可选章节和设置在package.json、publish.txt与sources_and_credits.txt；每语完整ZIP可从原生publish页下载。

当前manual_only=true、published=false。未调用发布服务prepare/execute，不把未完成的完整动态QC标为approved；用户手动投稿前应看到保留缺口。实际Chrome检查通过4个平台完整文案复制、两语视频1080×1920/80与86秒/播放推进、4张封面、16下载及ZIP内视频/封面SHA。证据在_internal/publishing_282。ZIP曾被接口白名单拒绝，随ai_video_management follow-up443补为有界附件下载；相关8后端、6前端测试通过，原开发API已恢复并验证实际下载。
