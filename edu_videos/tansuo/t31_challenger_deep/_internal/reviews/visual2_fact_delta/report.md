---
worker_id: v2_fact_delta
stage: research
role: validator
level: scientific-fact-delta
work_unit_id: t31_visual2_VIS01_VIS03
status: complete
blockers: [B1]
confidence: high
---

# t31视觉v2新增事实独立核查

结论：VIS01 supported；VIS02 qualified；VIS03 supported。B1仅针对VIS02“原片未记录成功捕获”的全片否定断言。区域地形数据和3倍显示参数可用；动态可读性仍待验收。本报告不是最终讲稿、配音或动态成片的放行。

## 材料与绑定

对象为`claims_frozen.json`内VIS01–VIS03完整原文及visual/do_not_say边界，不是正在修改的对白。读取指定四项输入，另经父代理补充读取渲染源、静帧回执、现行网页源、原始栅格/派生数组及Crossota SD视频；未读其他口语/画面审报告。逐文件SHA见`manifest.json`，逐项规范化JSON SHA见`receipt.json`。经验读回无匹配，未作为科学依据。

## VIS01 — supported

NOAA说明支持扇形多波束、往返时间与水中声速换算、处理得到二维/三维水深图；也明确深水船载分辨率降低，极高分辨率需声呐靠近海床。声波不是可见蓝光，图上颜色和揭示过程属于可视化。[NOAA多波束说明](https://oceanexplorer.noaa.gov/technology/sonar-multibeam/)

近底局部调查与已有区域底图应分开呈现。由这些尺度限制可推得，一次局部扫测不能代表整片海沟即时精测；这是制作场景的推论，不是实际航次复现。官方原始多波束点云示例不能赋予本项目栅格点阵“原始回波”身份。[NOAA原始多波束示例](https://oceanexplorer.noaa.gov/multimedia/edu-themes-seafloor-mapping-media-multimedia-raw-sonar/)

可用表达：“声呐发出声波，再测回声返回的时间。把多次测量处理起来，就能建立海底地形图。这里先看已有区域底图，近底调查再补局部细节。”精确算法还含定位、波束方向与声速处理；本句是科普概括。Blocker：无。

## VIS02 — qualified

2016年4月24日、Enigma海山、约3700米、Crossota属、长短两组触手均获原说明支持。停悬与触手伸展只提示可能的伏击方式，不等于确认捕获。地点、深度必须标清，不能移到挑战者深渊10.9公里底部。[NOAA原说明](https://www.noaa.gov/stories/beauty-in-motion-jellyfish-thats-turning-heads)

B1：官方文字没有确认捕获成功，也没有宣称全片未发生捕获。本次检查42.752秒SD视频的每秒抽帧，未见可辨识抓捕；这不能替代逐帧或连续完整观看。因此冻结claim中的“原片未记录成功捕获”证据不足。删去这一否定断言，可保留其他事实与可能性描述。禁止反向改成确认抓捕。

可用表达：“这是另一次调查在Enigma海山约三千七百米拍到的Crossota水母。它停在那里，把触手伸开，这种姿态提示它可能在伏击猎物。”

颜色边界：官方描述伞内红、黄结构，没有将它们解释为自发光。ROV确有人工照明；不能凭画面明亮判定为自发光，也不能由这些资料证明该属绝不发光。可标“科学重建／人工灯照下观察”，不画无来源的主动闪烁。[NOAA ROV说明](https://oceanexplorer.noaa.gov/technology/subs-deep-discoverer/)

## VIS03 — supported（事实与数据适用性）

ETOPO2022是综合地形栅格，有官方15角秒产品；用户指南第2.1节列WGS84经纬度及EGM2008米制高程，第4节明确可免费用于私人、学术和商业用途，第6节保留海底综合数据精度限制。引用使用NOAA/NCEI、2022、DOI 10.25921/fd45-gt74与访问日期。[官方产品](https://www.ncei.noaa.gov/products/etopo-global-relief-model)、[官方用户指南](https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/docs/1.2%20ETOPO%202022%20User%20Guide.pdf)

独立复核：TIFF为240×360，86400个有限负值，最低−10581.133789米；native JSON逐值一致，30角秒mesh确为每隔一行一列抽样，米制mesh的Z未改。可作区域地形依据，不能作米级最深点精测、原始回波或本项目实时测量。未核Source ID逐像元来源，也未与原NetCDF逐值复核，不能宣称全区域直接实测覆盖。

prepared.json的纵向1倍指米制数据；render_stills.py将X/Y/Z统一为公里后，用Z范围×3设置显示长宽高。still_receipt.json记录3倍并与三张静帧SHA一致，二者无矛盾。现行网页源R02/R03/R12/R18/R19均含中英3倍标注。这里只核源代码与数据绑定，不证明动态中标注持续可见、未遮挡或可读。

约10581米是该导出栅格最低高程样本，不能改写成10935米；后者来自另一精测研究，2021年原研究摘要报告10935±6米（95%置信区间、平均海面下）。两者尺度、处理方法与高程/水深基准须分清。[Greenaway等原研究摘要](https://repository.library.noaa.gov/view/noaa/33477)

可用标注：“ETOPO2022区域地形／由栅格派生的点阵／纵向×3”。可用表达：“这张区域地形图来自已有资料，纵向放大了三倍。图上的采样点不等于原始声呐回波。”Blocker：事实与数据适用性无；动态验收未做，保持候选。

## 收尾与限制

免费浏览核实，未调用收费服务、未生成音视频、未委派。Crossota官方网页由浏览工具完整读取，另用urllib存HTML返回403，已保留；未将403误写为未查到。视频只抽帧，未做连续播放和逐帧行为鉴定。

四项仓库检查均已显式运行：MCP一致；8项技能通过；工作流11组260源编号连续；followup本子任务无待收尾，但提示其他会话历史待补及父任务284进行中。未处理无关改动。
