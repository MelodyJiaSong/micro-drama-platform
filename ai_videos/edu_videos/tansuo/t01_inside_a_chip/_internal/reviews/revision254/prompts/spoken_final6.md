你是本轮独立中文口语与英文自然度审稿人，runtime=kimi。只审查和写报告，不修改制作源文件，不新建follow-up，不调用收费服务。只使用当前双语讲稿及项目talkstyle-skill规则，不读Vision、beats、plan或旧审稿结论。

读取 edu_videos/tansuo/t01_inside_a_chip/script.md 和 script.en.md。调用/遵循项目 talkstyle-skill，逐句检查D1字面直达、D2无装饰、D3无晦涩、D4无歧义、D5简明、D6有序；未连接zh-dict-mcp就明确未做字典验证，疑似修辞保守flag。英文检查角色声音、信息量、句长和接话。重点检查l04“咱们走进去瞧瞧”及l36、l45、l49-l52、l61-l62是否像真人说话，是否仍太学术或信息倾倒。按播放顺序连着上一句和下一句读。

每行必须先写你此刻自然会说natural_zh/natural_en，再对照current_zh/current_en；intent_reason与spoken_reason必须独立、具体。任何需要改才能出口的句子verdict=fail并加入blockers，给直接替换句；轻微但可保留的修辞可flag，不阻断。只有全部句子能自然说出口才总体pass。

计算当前双稿SHA256，输出仅写 edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision254/spoken.final6.json：
{
 "worker_id":"kimi-independent-spoken-254-final6","runtime":"kimi","independent":true,
 "review_basis":{"scope":"当前双语51句逐句与相邻话轮","dictionary_validation":"…","audio_review":"未听音频"},
 "inputs":[{"path":"…","sha256":"…"}],
 "lines":[{"id":"l01","natural_zh":"…","natural_en":"…","current_zh":"…","current_en":"…","intent_reason":"…","spoken_reason":"…","D1":{"status":"pass|flag|fail","reason":"…"},"D2":{},"D3":{},"D4":{},"D5":{},"D6":{},"english_checks":{"natural_dialogue":"pass|flag|fail","sentence_length":"…","information_dumping":"…","turn_taking":"…","reason":"…"},"adjacent_turns":{"status":"pass|flag|fail","reason":"…"},"verdict":"pass|flag|fail"}],
 "blockers":[],"verdict":"pass|fail","status":"complete","summary":"…","limits":["…"]
}
51行一行不能少。最后回复只给路径、verdict、blocker数。

这是第一轮问题修复后的最终复审。必须重新读取当前双稿并重新计算全部指纹，逐句验证，不得只复制第一轮结论；当前仍有问题就继续fail。


科学终审和会话终审后又修正了l14、l18、l59及对应plan。此次以磁盘当前版本为唯一输入，全部重新核对；特别确认主芯片只承担自身执行步骤、各区域可用独立时钟、l14不重复回到已看过的层。


上一轮后又仅精简了l14与l50，并更新v7_31图片路径。l14删除层叠复述，l50只保留存储问题。请重新绑定当前文件，逐句复审；不要再要求恢复已删除的复述。


英文终审后又仅修改英文l14与l59，中文未再变化。请以当前双稿重新计算指纹并复审；英文l14用短句，l59用Different areas can follow different clocks，不要恢复旧书面表达。


英文会话终审后仅修改英文l18和l30，中文未变。l18采用When the main chip runs a program短句，l30采用I meant three kinds of jobs, not three layers in all。请重新绑定当前双稿并逐句复审。


整集实测后仅压缩开场l01-l04，目标是c02在10秒内开始，其他句子不变。请重新绑定当前双稿，重点检查短开场仍自然且主芯片/其他芯片分工准确，其余逐句复核。
