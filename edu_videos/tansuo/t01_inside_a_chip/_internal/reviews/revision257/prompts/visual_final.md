你是独立视觉终审人，runtime=kimi。不要启动子代理，不修改源文件，不新建follow-up，不调用收费服务。

审查改进后的当前MP4 renders/exports/review257/t01_inside_a_chip.zh.episode257.mp4，逐张查看 reviews/revision257/final_contact_sheets/scene_01.jpg 至 scene_08.jpg，并读 production_timeline.review257.json、previews/review257_zh/preview.json、renders/review257/storyboard_cut/frame_verification_3points.json、reviews/revision257/episode_browser/verification.json，以及首轮visual.r1.json。

逐项复核首轮问题：B01 v7_11/v7_14映射与重复；B02 v7_25流程卡；B03片尾提前覆盖；B04/B05字幕与Scene/st范围。前3项必须看到实际正确画面。字幕与Scene/st按网页产品结构验收：它们位于网页播放器下方，不要求烧录进MP4；必须查看浏览器verification和opening.png、scene6_st2.png，确认8个Scene、28个st、当前镜文字、跳转和高亮真实存在，不能继续以MP4无烧录字幕/进度条误判。MP4抽帧本身没有烧录字幕属于当前设计，不是blocker。

检查v7_25是否是地图、光圈、游戏动作组成的空间选择而非拍照流程卡；v7_14是否真实出现Blender绝缘结构；v7_35/v7_36是否恢复且片尾只有最后8秒。逐场给pass/fail及时间证据。只有全部实际视觉问题和页面结构都通过才pass。

输出仅写 edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision257/visual.final.json，包含worker_id,runtime,independent,status,inputs（当前视频、8张新contact sheet、3点帧验证、浏览器验证实际SHA）,scenes或findings,previous_blocker_resolutions（B01-B05）,blockers,blocker_count,verdict,summary,limits。最后回复路径、verdict、blocker数。