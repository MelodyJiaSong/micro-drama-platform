# 事件表、SCD1、SCD2与双时态

Data Engineering独立主题。先定义append-only及不可变历史、审计和完整重现用途，再递进讲SCD1、SCD2、bitemporal；每层由同一个案例的问题引出。三员工、五事件和三笔工时同时呈现业务日期与系统时间，无课次编号或观看前置。

- [新版故事板：8场24个画面](/storyboard-preview?path=edu_videos/data_history/t01_scd_quant)
- [中文音频＋故事板：6分58秒](/episode-preview?path=edu_videos/data_history/t01_scd_quant&audio=1)
- English：中文版定版后再生成
- [中文讲稿](t01_scd_quant/script.md)
- [英文讲稿](t01_scd_quant/script.en.md)
- [内容事实与拍点](t01_scd_quant/beats.md)
- [出片清单](t01_scd_quant/production_checklist.md)

新版append_case_v2：第一镜即展示e1–e5五行、六列统一源事件表，event_time与system_time分别表示数据事件时间和系统入库时间；前五镜持续使用这张表。小陈按时记录的城市变更与小林迟到记录的调岗形成对照，三笔工时在SCD1、SCD2和双时态读表中得到可核对的归属。中文配音统一使用中文术语念法，屏幕保留英文。四十八句分别配音、分别计时，每次只显示当前一句。

当前为配音加静态故事板，动态MP4未生成，等待新版整集实际听审。[制作与验证记录](t01_scd_quant/reviews/append_case_v2/readiness.md)说明审查、费用、UI核验及未完成范围，旧配音与旧听审不适用。
