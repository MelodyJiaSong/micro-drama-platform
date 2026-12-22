你是独立口语三审审稿人，runtime=kimi。不要启动子代理，不修改制作源文件，不新建follow-up，不调用收费服务。

材料：当前MP4 edu_videos/tansuo/t01_inside_a_chip/renders/exports/review254/t01_inside_a_chip.zh.teamwork254.mp4、当前script.md/script.en.md、production_timeline.review254.json、audio/reference254/asr/transcript.json、reviews/revision254/audio_verification.json。用ReadMediaFile查看视频；如果工具不能真实听到音频，必须明确只做了文本/ASR/时序审查，不冒充听审。

按播放顺序检查当前双人51句及相邻话轮：开场是否短而自然；是否还有机械复述、作者式总结、术语堆叠、长句信息倾倒；l14/l18/l30/l49-l52/l57-l62是否自然；10秒入芯是否成立；实际ASR与时间轴是否出现错句、漏句、角色错配或异常语速。遵循talkstyle-skill D1-D6，英文只作对照，本轮中文整集优先。给具体line/shot/时间、原因和可直接出口的替换句；没有才pass。

输出仅写 edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision257/spoken.r1.json，包含worker_id,runtime,independent,status,review_basis（真实听音能力边界）,inputs（路径SHA）,lines或findings,blockers,blocker_count,verdict,summary,limits。最后回复路径、verdict、blocker数。