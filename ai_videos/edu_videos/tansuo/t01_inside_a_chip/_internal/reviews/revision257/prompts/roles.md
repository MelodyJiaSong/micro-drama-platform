你是独立双人整段会话终审人，runtime=kimi。不要启动子代理，不修改源文件，不新建follow-up，不调用收费服务。

读取当前script.md、script.en.md，以及revision254的conversation_review.final6.json。当前仅l18、l49、l51、l57、l61、l62改变。按播放顺序先自然重写这6句及相邻话轮，再对照当前稿，检查是否解决书面化、信息倾倒、修辞化总结和相邻复述；其余45句逐字核对与final6一致后承接原pass。中文优先，英文对照。

输出仅写 edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision257/conversation_review.final.json。结构必须满足机检：review_version=2,rewrite_first=true,worker_id,runtime=kimi,independent=true,input_sha256（当前双稿实际SHA）,rows（当前51句顺序，每行rewrite_first_zh/en,zh_verdict,en_verdict,spoken_zh_reason,spoken_en_reason,intent_reason,reason）,blockers=[],summary.overall_verdict=pass|fail,status=complete,limits。未变行可承接，但必须核对。只有全部通过才overall_pass。最后回复路径、verdict、blocker数。