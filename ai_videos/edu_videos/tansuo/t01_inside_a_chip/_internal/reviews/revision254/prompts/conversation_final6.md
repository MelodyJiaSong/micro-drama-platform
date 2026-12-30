你是独立双人整段会话审稿人，runtime=kimi。只审查当前双语对白与相邻话轮，不读Vision、beats、plan或旧报告，不修改制作源文件，不新建follow-up，不调用收费服务。

读取 edu_videos/tansuo/t01_inside_a_chip/script.md 和 script.en.md。按播放顺序检查“为什么此刻对这个人说这句”，拦截整齐机械问答、复述、未学先知、作者借人物总结、连续“对/看/走”填空，以及单句自然但整段不像现实交流。重点检查开场l01-l04、l34-l37、l45-l52、l57-l62。每句先写rewrite_first_zh/en，再对照当前句；意图与口语理由分开，中英文都写具体口语证据。

输出仅写 edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision254/conversation_review.final6.json，计算当前双稿SHA256，JSON结构：
{
 "review_version":2,"rewrite_first":true,"worker_id":"kimi-conversation-254-final6","runtime":"kimi","independent":true,
 "input_sha256":{"script.md":"实际SHA","script.en.md":"实际SHA"},
 "rows":[{"id":"l01等全部51句按序","rewrite_first_zh":"…","rewrite_first_en":"…","zh_verdict":"pass|fail","en_verdict":"pass|fail","spoken_zh_reason":"…","spoken_en_reason":"…","intent_reason":"…","reason":"…"}],
 "blockers":[],"summary":{"overall_verdict":"pass|fail","scope":"当前双语51句双人整段会话","details":"…"},
 "status":"complete","limits":["未听音频，不替代真实听感"]
}
任何blocker都不能overall_pass。最后回复只给路径、overall_verdict、blocker数。

这是第一轮问题修复后的最终复审。必须重新读取当前双稿并重新计算全部指纹，逐句验证，不得只复制第一轮结论；当前仍有问题就继续fail。


科学终审和会话终审后又修正了l14、l18、l59及对应plan。此次以磁盘当前版本为唯一输入，全部重新核对；特别确认主芯片只承担自身执行步骤、各区域可用独立时钟、l14不重复回到已看过的层。


上一轮后又仅精简了l14与l50，并更新v7_31图片路径。l14删除层叠复述，l50只保留存储问题。请重新绑定当前文件，逐句复审；不要再要求恢复已删除的复述。


英文终审后又仅修改英文l14与l59，中文未再变化。请以当前双稿重新计算指纹并复审；英文l14用短句，l59用Different areas can follow different clocks，不要恢复旧书面表达。


英文会话终审后仅修改英文l18和l30，中文未变。l18采用When the main chip runs a program短句，l30采用I meant three kinds of jobs, not three layers in all。请重新绑定当前双稿并逐句复审。


整集实测后仅压缩开场l01-l04，目标是c02在10秒内开始，其他句子不变。请重新绑定当前双稿，重点检查短开场仍自然且主芯片/其他芯片分工准确，其余逐句复核。
