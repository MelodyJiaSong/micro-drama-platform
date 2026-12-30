你是独立中英文口语终审人，runtime=kimi，worker_id=kimi-independent-spoken-254-final6。不得启动子代理，自己完成；不修改制作源文件，不新建follow-up，不调用收费服务。

读取当前 script.md、script.en.md，以及上一轮已通过报告 _internal/reviews/revision254/spoken.final5.json 和 talkstyle-skill。当前版本相对上一轮只改开场l01-l04。先独立写这四句natural_zh/natural_en，再对照current，逐句检查D1-D6、英文自然度、相邻话轮；四句短开场必须自然、准确、能在10秒节奏内说完。l01“手机为啥什么App都能跑？”，l02“主芯片跑程序，其他芯片配合。”，l03“主芯片是啥？”，l04“硅片装满小开关。咱们走进去瞧瞧。”英文以当前文件为准。不要为了更长而打回，除非句子确实不自然或含义错误。

其余47句必须逐字确认与final5完全一致，只有完全一致才承接该轮pass/flag及理由；不得抄写已变化句。最终lines仍按当前双稿51句顺序完整输出，每行保留required字段：id,natural_zh,natural_en,current_zh,current_en,intent_reason,spoken_reason,D1-D6(status/reason),english_checks,adjacent_turns,verdict。可复用未变行内容，但必须实际核对。

计算当前双稿SHA256，输出仅写 edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision254/spoken.final6.json，结构沿用final5：worker_id,runtime,independent,review_basis（注明targeted opening及47句承接核对）,inputs（当前双稿及final5报告实际SHA）,lines,blockers,verdict,status,summary,limits。任何确实需要改才能出口的句子都fail并列blocker；否则pass。最后回复只给路径、verdict和blocker数。