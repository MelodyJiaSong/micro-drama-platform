# 素材与使用确认

- 数据使用：用户在当前对话明确回复“允许使用”（2026-12-25），同意影片只展示可复算事实、计数和 question 159 的短例，不重新分发完整原始 MT-Bench 数据。证据与限制见 `research.md`「素材与权利」。
- 远程音色：`edu_videos/_shared/voice.json` 声明频道统一 `voice_id` 与审核备用音色，正式配音经 `tools/media_audio.py` 和 media_generation_service，不使用本地声音模型。
- 术语读音：`pronunciation.json` 登记 GPT-4、MT-Bench、LLM-as-a-Judge 的中英文读法与代表句。
- 画面：七段网页场景均有源码，数据由 `scenes/data.py` 计算，无第三方插图或生成式视频素材。
- 当前配音原任务 `ee64687d-d0e6-5e78-97b0-97be88bcac94` 仍在服务端运行，未收到完成回执；素材完成确认不代表配音生成完成。
