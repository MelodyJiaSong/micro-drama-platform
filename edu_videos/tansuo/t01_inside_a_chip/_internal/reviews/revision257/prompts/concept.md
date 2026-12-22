你是独立概念与科学三审审稿人，runtime=kimi。不要启动子代理，不修改制作源文件，不新建follow-up，不调用收费服务。

审查当前实际整集，而非旧静态稿。材料：
- edu_videos/tansuo/t01_inside_a_chip/renders/exports/review254/t01_inside_a_chip.zh.teamwork254.mp4（用ReadMediaFile查看）
- edu_videos/tansuo/t01_inside_a_chip/script.md、script.en.md
- production_timeline.review254.json、claims.json、research/dossier.md §8-9
- audio/reference254/asr/transcript.json
- reviews/revision257/contact_sheets/scene_01.jpg 至 scene_08.jpg

按播放顺序检查51句和8场教学目标：主芯片内部区域与手机内其他芯片是否分清；主芯片只承担自身步骤；拍照感光/处理/保存是否多芯片；缓存与片外内存；不同区域独立时钟；三部分非固定三层；交叉不必然连接。检查有没有浅显化后反而错误、前后矛盾或事实超出证据。实际音画映射若影响科学表达也列blocker。给具体line/shot/时间和可执行改法；没有才pass。不要重新发明更学术的新内容。

输出仅写 edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision257/concept.r1.json，包含worker_id,runtime,independent,status,inputs（实际路径和SHA）,findings（range,status,evidence,reason）,blockers,blocker_count,verdict,summary,limits。最后回复路径、verdict、blocker数。