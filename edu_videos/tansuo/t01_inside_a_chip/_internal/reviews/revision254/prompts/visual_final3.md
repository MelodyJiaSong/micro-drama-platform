你是独立视觉审稿人，runtime=kimi。只审查和写报告，不修改制作源文件，不新建follow-up，不调用收费服务。

读取当前：
- edu_videos/tansuo/t01_inside_a_chip/script.md
- edu_videos/tansuo/t01_inside_a_chip/storyboard/plan_v7.json
- edu_videos/tansuo/t01_inside_a_chip/storyboard/science_overlays.json
- edu_videos/tansuo/t01_inside_a_chip/storyboard/image_prompts/v7/manifest_layers250.json
- edu_videos/tansuo/_shared/cast/lin/turnaround.png
- edu_videos/tansuo/_shared/cast/kai/turnaround.png

按plan逐镜用ReadMediaFile实际看全部27张当前image，不能只看文件名或旧报告。重点检查v7_19_map254_v2.png、v7_24_cache254.png、v7_26_photo254.png、v7_27_game254_v2.png、v7_32_recap254.png：
1) 主芯片与周边独立芯片边界是否清楚，不能把多芯片工作画成一颗芯片独立完成；
2) v7_24必须区分主芯片内缓存与主芯片外独立内存；v7_26必须有独立感光、主芯片处理、存储与显示路径；v7_27只能一幅游戏画面且有片外内存；v7_32同时看见主芯片分层分区和周边芯片；
3) 全片不得新增三联画、分屏、PPT卡、文字或品牌，人物不遮挡关键结构，沿用镜不得与新台词冲突。
逐镜给pass/fail和具体视觉证据。只有实际看清且无问题才pass，看不清写limits，不冒充通过。任何科学误导、分屏卡、多游戏画面或区域混乱都列blocker并给可执行修复。

计算plan、script、science、manifest和27张图实际SHA256。输出仅写 edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision254/visual.final3.json：
{
 "worker_id":"kimi-independent-visual-254-final3","runtime":"kimi","independent":true,"review_round":"r1",
 "inputs":{"plan":{"path":"…","sha256":"…"},"script":{},"science_overlays":{},"manifest":{},"images":[{"shot":"…","path":"…","sha256":"…"}]},
 "shots":[{"shot":"v7_01等27镜","status":"pass|fail","evidence":"具体看到什么","reason":"…"}],
 "blockers":[],"blocker_count":0,"verdict":"pass|fail","status":"complete","summary":"…","limits":["静帧审不等于动态表演、口型或真实听审"]
}
最后回复只给路径、verdict和blocker数。

第一轮v7_14中央金属相接已打回。最终复审必须额外读取侧面证据 edu_videos/tansuo/t01_inside_a_chip/renders/revision254/blender/v7_14_insulation254_side.png 和 render_report.json，核对当前Blender主图的X形空间交叉、上下高度差、透明绝缘和右侧独立连接柱；当前人物退出本镜属于plan明确安排。重新检查当前全部输入并计算SHA，不复制第一轮结论。


第一轮视觉终审已通过v7_14 Blender图，仅v7_31统一方波被退回。本轮额外查看当前v7_31_clock254.png，必须看到不同区域各自不同节奏，不能一道统一方波横贯；重新计算当前输入SHA。


仅开场l01-l04台词压缩，27张图片未变。重新核对当前script指纹并逐镜确认图片与新台词仍一致，特别检查开场多芯片表述没有画面冲突。
