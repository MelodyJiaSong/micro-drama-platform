# 英文 YouTube / TikTok 发布资料 · follow-up275

用户原话：“好的，帮我准备英文的publish page，我要cover youtube和tiktok”。按此选用当前英文v3制作双平台手动发布资料，没有重新生成或改动视频。

- 页面：`http://127.0.0.1:5174/publish?path=edu_videos%2Ftansuo%2Ft21_h_pylori&lang=en&platform=youtube`。同页可切换TikTok；直接打开TikTok可将末尾平台值改为`tiktok`。链接仅本机访问，不是平台公开视频地址。
- 视频SHA256：`9b872c0865d6be0dcdcf2b28f931635ef619a58c44ee94ec9d81142c78c37f88`，115831856字节，386.784秒。
- YouTube沿用已审16:9英文封面，JPG为1280×720，SHA256 `20248f122006d254ffe3d3593633ffc91c3ccdeb9fb57c55fb2750a660300307`。
- TikTok新增独立9:16构图，JPG为1080×1920，SHA256 `6c9a542b98c43802386a9888252f81d6a5e53aa249b15994ade5281596f6ec74`。不是裁切横版。图片生成经`tools/codex_image.py`及媒体服务审计，仅1次订阅出图，具体费用/积分未返回。
- 两个平台分别配置英文标题、完整简介与话题、合集、首评草稿和发布设置；YouTube另含7章节、来源与标签。提供视频、双封面、整份/当前平台TXT及英文SRT下载。未发出评论，未设置发布日程。
- 使用项目已安装Playwright及已存在Chromium1228，启动独立无界面上下文，未操作用户浏览器。双平台按钮切换、标题/完整文案内容、真实剪贴板复制（Windows CRLF归一后全文一致）、TXT下载、MP4/JPG完整浏览器下载SHA及SRT内容均通过；双封面正常解码；视频静音播放及120/227.05/380秒跳转通过，readyState=4，无页面异常。见`browser_verification.json`及两张页面截图。
- 独立封面审图结果见`cover_review.md`。未把浏览器静音播放当作声音听辨或连续动态QC。
- 原英文实际听审、bismuth转写疑点、锁片记录保持原结论。用户选用当前版本准备资料不冒记逐项QC通过。`manual_only=true`、`published=false`；未执行YouTube/TikTok上传或发布。
- 发布资料唯一入口为`publishing/manual_en/package.json`；本轮构建脚本为`_internal/publishing275/build.py`。旧单平台资料已在本轮`package.before.json`保留。
