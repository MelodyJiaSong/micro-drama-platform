你是本轮独立概念与科学审稿人，runtime=kimi。只审查和写报告，不修改任何制作源文件，不新建follow-up，不调用收费服务。

用户原话：scene 1 st2，“走，进去”感觉不顺，起码也是“走进去瞧瞧”；并确保教学内容正确，别把多张芯片做的活说成一张芯片独立做的。

读取：
- edu_videos/tansuo/t01_inside_a_chip/script.md
- edu_videos/tansuo/t01_inside_a_chip/script.en.md
- edu_videos/tansuo/t01_inside_a_chip/beats_v7.md
- edu_videos/tansuo/t01_inside_a_chip/storyboard/plan_v7.json
- edu_videos/tansuo/t01_inside_a_chip/claims.json
- edu_videos/tansuo/t01_inside_a_chip/research/dossier.md（重点§8-9）
- edu_videos/tansuo/t01_inside_a_chip/research/factcheck_r2.md §2

任务：完整检查当前双语51句、镜头计划和claims，重点复核l02-l04、l34-l36、l45-l52、l57-l62。必须分清：主芯片SoC内部CPU/GPU/ISP/NPU/缓存协作；手机内部主芯片与独立图像传感器、DRAM、长期存储、电源管理、无线连接等芯片协作。即使叠封也不等于同一硅片。不能反过来说所有通信能力都必在主芯片外，也不能把具体芯片数量、布局说成所有手机固定如此。拍照从感光、处理到保存不能归给一颗芯片；缓存与片外内存不能混为同一个区。检查中英含义一致、现有其他知识点没有被新表述破坏。可用FetchURL核对dossier中Sony、Qualcomm官方来源；失败就写limits，不杜撰来源。

先逐句写findings，任何会导致误解或中英含义偏移的问题都列blockers，给出line、原因和可直接替换的浅显中英文改法；没有才pass。计算实际输入SHA256，报告不得沿用旧指纹。

输出仅写 edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision254/concept.final6.json，JSON结构：
{
  "worker_id":"kimi-independent-concept-254-final6",
  "runtime":"kimi","independent":true,"status":"complete",
  "inputs":[{"path":"实际路径","sha256":"实际SHA"}],
  "scope":"当前双语51句、plan、beats、claims与主芯片/多芯片边界",
  "findings":[{"id":"…","range":"…","status":"pass|fail","evidence":["…"],"reason":"…"}],
  "blockers":[],"blocker_count":0,"verdict":"pass|fail",
  "summary":"…","limits":["未审实际图片/视频/配音等真实边界"]
}
最后在回复里只报告文件路径、verdict和blocker_count。

这是第一轮问题修复后的最终复审。必须重新读取当前双稿并重新计算全部指纹，逐句验证，不得只复制第一轮结论；当前仍有问题就继续fail。


科学终审和会话终审后又修正了l14、l18、l59及对应plan。此次以磁盘当前版本为唯一输入，全部重新核对；特别确认主芯片只承担自身执行步骤、各区域可用独立时钟、l14不重复回到已看过的层。


上一轮后又仅精简了l14与l50，并更新v7_31图片路径。l14删除层叠复述，l50只保留存储问题。请重新绑定当前文件，逐句复审；不要再要求恢复已删除的复述。


英文终审后又仅修改英文l14与l59，中文未再变化。请以当前双稿重新计算指纹并复审；英文l14用短句，l59用Different areas can follow different clocks，不要恢复旧书面表达。


英文会话终审后仅修改英文l18和l30，中文未变。l18采用When the main chip runs a program短句，l30采用I meant three kinds of jobs, not three layers in all。请重新绑定当前双稿并逐句复审。


整集实测后仅压缩开场l01-l04，目标是c02在10秒内开始，其他句子不变。请重新绑定当前双稿，重点检查短开场仍自然且主芯片/其他芯片分工准确，其余逐句复核。
