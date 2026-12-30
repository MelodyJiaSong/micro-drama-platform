你是独立角色审稿人，只代入“凯”，runtime=kimi，worker_id=kimi-kai-254-final6。不得替林签通过，不修改制作源文件，不新建follow-up，不调用收费服务。最终口语审稿人与历史即兴者分开：记录improv_worker_id=agent-40，你不是该即兴者。

只读当前 edu_videos/tansuo/t01_inside_a_chip/script.md 与 script.en.md。凯是聪明的普通观众，不知道尚未教过的内部结构。按播放顺序先写natural_zh/natural_en，再对照当前spoken_zh/spoken_en。每句写第一人称heard_or_seen、intent、reason及独立具体的spoken_reason、spoken_zh_reason、spoken_en_reason。重点重审l03、l35、l46、l50、l52、l58、l60、l62与相邻林话轮：凯是否未学先知、复述作者总结，是否真能从“主芯片＋其他芯片”形成自己的理解。其余凯句也全覆盖，中英都审。

有问题该句verdict=fail并在blockers给替换句；全部自然才pass。计算当前双稿SHA256。输出仅写 edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision254/kai_role.final6.json，结构：
{
 "character":"凯","worker_id":"kimi-kai-254-final6","improv_worker_id":"agent-40","runtime":"kimi","independent":true,"status":"complete",
 "review_materials":["script.md","script.en.md"],"rewrite_first":true,
 "scope":"只代入凯，覆盖凯全部25句及相邻林话轮，不代林审",
 "input_sha256":{"script.md":"实际SHA","script.en.md":"实际SHA"},
 "rows":[{"id":"凯自己的句号","speaker":"凯","coverage":"self_detailed","heard_or_seen":"…","intent":"…","natural_zh":"…","natural_en":"…","spoken_zh":"当前中文","spoken_en":"当前英文","reason":"…","spoken_reason":"…","spoken_zh_reason":"…","spoken_en_reason":"…","verdict":"pass|fail"}],
 "opponent_coverage":[{"id":"林26句逐句","heard_or_seen":"…","response_connection":"…"}],
 "blockers":[],"verdict":"pass|fail","summary":"…","limits":["文字代入不等于真实听审"]
}
rows只能含凯25句，不能混入林；opponent_coverage含林26句。最后回复只给路径、verdict和blocker数。

这是第一轮问题修复后的最终复审。必须重新读取当前双稿并重新计算全部指纹，逐句验证，不得只复制第一轮结论；当前仍有问题就继续fail。


科学终审和会话终审后又修正了l14、l18、l59及对应plan。此次以磁盘当前版本为唯一输入，全部重新核对；特别确认主芯片只承担自身执行步骤、各区域可用独立时钟、l14不重复回到已看过的层。


上一轮后又仅精简了l14与l50，并更新v7_31图片路径。l14删除层叠复述，l50只保留存储问题。请重新绑定当前文件，逐句复审；不要再要求恢复已删除的复述。


英文终审后又仅修改英文l14与l59，中文未再变化。请以当前双稿重新计算指纹并复审；英文l14用短句，l59用Different areas can follow different clocks，不要恢复旧书面表达。


英文会话终审后仅修改英文l18和l30，中文未变。l18采用When the main chip runs a program短句，l30采用I meant three kinds of jobs, not three layers in all。请重新绑定当前双稿并逐句复审。


整集实测后仅压缩开场l01-l04，目标是c02在10秒内开始，其他句子不变。请重新绑定当前双稿，重点检查短开场仍自然且主芯片/其他芯片分工准确，其余逐句复核。
