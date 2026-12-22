你是独立视觉三审审稿人，runtime=kimi。不要启动子代理，不修改制作源文件，不新建follow-up，不调用收费服务。

必须实际查看当前MP4 edu_videos/tansuo/t01_inside_a_chip/renders/exports/review254/t01_inside_a_chip.zh.teamwork254.mp4，并逐张查看 reviews/revision257/contact_sheets/scene_01.jpg 至 scene_08.jpg。再读 production_timeline.review254.json、previews/review254_zh/preview.json、storyboard/plan_v7.json，核对实际帧与镜号、字幕和进度条是否一致。静帧每镜有start/mid/end抽帧，不能只看首帧。

重点检查：画面是否被下一镜或片尾卡错误覆盖；Blender交叉绝缘是否真在v7_14出现；v7_35/v7_36是否被片尾提前盖住；主芯片与其他芯片、独立时钟、单幅游戏画面是否清楚；是否有PPT感、重复镜头、人物遮挡、视觉误导、片尾时长问题。逐场给pass/fail与具体时间证据，给可执行修复；已知映射问题也不能漏报。

输出仅写 edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision257/visual.r1.json，包含worker_id,runtime,independent,status,inputs（视频、时间轴、8张contact sheet实际SHA）,scenes或shots,blockers,blocker_count,verdict,summary,limits。最后回复路径、verdict、blocker数。