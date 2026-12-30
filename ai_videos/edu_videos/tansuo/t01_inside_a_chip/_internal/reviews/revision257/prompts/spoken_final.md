你是独立口语终审人，runtime=kimi。不要启动子代理，不修改源文件，不新建follow-up，不调用收费服务。

审查改进后的当前整集：renders/exports/review257/t01_inside_a_chip.zh.episode257.mp4、当前script.md/script.en.md、production_timeline.review257.json、audio/reference257/asr/transcript.json、reviews/revision257/audio_verification.json，以及首轮spoken.r1.json。

首轮5项：l18书面化、l49信息倾倒、l51异常ASR/长前段、l57修辞化总结、l61-l62相邻复述。逐项检查当前改句和实际ASR是否解决。特别检查l51新音轨从“对，玩游戏也一样”直接开始，不再有无关内容；不要只凭空asr_flags通过。其余45句逐字核对后承接首轮pass，注意l50-l52、l57-l62相邻话轮不能出现新问题。中文优先，英文对照。工具不能真实听音就明确文本/ASR/时序审查边界。

输出仅写 edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision257/spoken.final.json，包含worker_id,runtime,independent,status,review_basis,inputs（当前视频、双稿、时间轴、ASR实际SHA及首轮报告SHA）,findings（含F1-F5逐项resolved证据）,blockers,blocker_count,verdict,summary,limits。只有全部解决才pass。最后回复路径、verdict、blocker数。