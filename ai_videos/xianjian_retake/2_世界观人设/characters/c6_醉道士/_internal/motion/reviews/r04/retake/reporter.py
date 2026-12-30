from evidence import *
from datetime import datetime
batch=js(x/'inputs.json');edits=js(x/'edited.json');dual=js(x/'dual.json');reopen=js(x/'reopen.json');ch=js(x/'changes.json')
assert len(batch)==200 and sha(x/'inputs.json')=='36eb806aa8ea0131fa1e5addf8cca77a2e00ffae47caef33357497edde1b67c9'
assert sha(x/'edited.json')=='cd72e90c6d11311e042e3f91a9cfde43df51a93d3f7b70a9d0ba1eb6dd5d21e9'
assert len(edits)==21 and all(a['good'] for a in edits.values()) and sum(a['frames'] for a in edits.values())==6252
assert sum(a['stageCount'] for a in edits.values())==792
assert sum(len(a['preflight']) for a in edits.values())==24
assert all(row['loopAfter']=='False' and float(row['speedAfter'])==1 for a in edits.values() for row in a['preflight'])
assert all(all(v['same'].values()) for v in reopen.values())
assert len(dual)==6 and sum(a['frames'] for a in dual)==4248
assert not list((x/'edit8').rglob('*.mp4'))
rows=["---\nworker_id: r04\nstage: 2\nrole: validator\nlevel: motion\nwork_unit_id: k6002\nstatus: complete\nblockers: []\nconfidence: high\n---\n\n# 酒剑仙剧情技能 v008 独立局部复测\n\n2026-12-30，Codex r04。原轮四项退回原因在本次送审版本中均已消除。表内“通过”仅指本组第 10 节的独立复审，工程按替身预演、可重算轨道及导出预检评定。正式 Web 入口及刷新由统筹另核，未代签 Web 或人工批准。\n\n| 技能 | 原作 | 动作 | 彩色 | 白模 | 工程复用 | 电影主视觉 | 整套电影图 |\n|---|---|---|---|---|---|---|---|\n| k6002 醉仙封魔大法 | 通过，沿用 | 通过，轨道复对 | 通过，重看 | 通过，重看 | 通过，重测 | v5 通过，重看 | 9 张通过，重审 |\n| k6003 空中落剑救场 | 通过，沿用并对照上轮复玩 | 通过，重审 | 通过，重看 | 通过，重看 | 通过，重测 | v4 通过，沿用 | 9 张通过，重核落人图与新帧号 |\n| k6004 飞仙术 | 通过，沿用上轮复玩 | 通过，轨道复对 | 通过，同文件重看 | 通过，同文件重看 | 通过，重测 | v1 通过，沿用 | 6 张通过，沿用 |\n\n## 复测范围\n\nC 指 c6_醉道士，M 指 C/_internal/motion，R 指 M/reviews/r04，T 指 R/retake。原轮 R/blind.md、report.md、inputs.json 指纹相符。逐文件复核旧取证清单，旧正文回查 M/history/v007/各技能号/r04/，三份旧正文和原包装订均与上一轮相符。本次另将现行正文、M/checks/v008/各技能号/pack.json、电影图、证据条、双片、机位与轨道等 200 个文件的实算指纹保存于 T/inputs.json。仅按正文当前分解列入电影图，保留的早期试作未计入现役组图。\n\n原片 altar、sleep、forest，J43 依据及六条证据图没有换源。沿用本人原轮盲审及本人此前为争议亲自补玩的 r04extra/forest。上轮盲记对白曾误读，原轮已从 F5691 与新 F5692 的完整画面核实为“飞仙术”。此次对屏幕上缘、竖剑的等待、双脚先入无新增争议，保留旧证据，未重写盲记，也未把上轮复玩记为本轮新采。F 为本段实机变化帧，U 为 30 帧制的 Unity 帧号。\n\n## k6002 醉仙封魔大法\n\n**原作与改编。** 原片先见持壶两度仰饮，F289 已有一剑，接着叮嘱、三次不同节奏的身剑起伏，F446–449 扑案。sleep 独立睡态与 forest 回述同上轮。没有可见的独立元神飞行路线。左右握持、脚底高度、末段壶身由案面承托属舞台设计，实机遮挡处仍不作确证。剧情技能的归属未变。\n\n**默认动作和双片。** v008 的动作、彩白导出表、落点接触、屏幕包围框、剑轨六份表与 v007 相同。两个 MP4 的文件指纹已变，均重新全程实播、解码和看双版关键帧。U61 与 U214 仰饮，U223 见剑，三次横过案面的高度与上轮相符，U935–961 先屈身再压住案面，未新增抛接或脱手。双版收势一致。\n\n**电影组图重审。** 7 张 v06 新图与主图 v5、v05 斜前角组成 9 张。逐张对照过同侧空间、发髻和旧袍、左右持物、剑势、支撑和案面。\n\n- wine 在 U61 左壶贴口，右手空。raise 在 U275 左手降壶，右剑举过案沿。U520 主图和 ember 既能见右鞋离地也能读出横剑走烟，重算左、右踝高分别 0.079、0.154 米。\n- second 在 U625 前后右脚承重、左足跟松动，剑尖重新高到约 2.073 米。third 在 U824 附近重新下沉，右膝起，左壶向身后走，剑尖约 1.102 米。back 在 U870 附近收腕竖剑，接 break 在 U946 的屈腰前栽，双脚仍在地上。上一轮缺的二、三转与扑案卸力有了独立的真人分解。\n- sleep 对应 U962–1061，手、壶与袖口压在桌布上，只有红绳垂下。剑从烛后横出，尖端略高。右掌、左掌、剑尖分别高 0.930、0.924、1.063 米。上一轮壶悬在桌下、剑大幅竖起的两图已退出当前分解，现役图为相同红烛。对应的两项主要问题均复测通过。\n\n**工程。** U61、82、214 左掌高分别为 1.599162、1.605173、1.598352 米。零修改、远处右手修改、仅视线、仅右手局部改动、还原五种情况下左掌位移均为零，消除了上轮约 19–22 厘米的误移。U520 和 U0 写入 1 厘米编辑值，预检、重算、返回均保留。详见 T/edit8/k6002/。\n\n## k6003 空中落剑救场\n\n**原作与推断。** 沿用 forest 和原轮个人复玩。战场较早的多剑不算给酒剑仙。后续一剑落向蜘蛛，F1945–1991 只留竖剑，F1992（基线 98.954 秒，个人复玩 100.454 秒）先见脚，随后才见全身。把天空和林中画面的剑连为同一把属合理推断。招名是检索用语。右脚、左脚、右掌依次承重和收短剑身都是排演补足。\n\n**停顿及入画重审。** 剑轨文件与旧版逐字节相同。人物未显时的预置高度也改过，pose 和 contact 的差异在 U0–241，实际屏幕包围框差异仅在 U215–241。U177–214 共 38 帧约 1.27 秒仅见立剑，剑柄与剑尖始终是同一组坐标。白模缩小后的灰度帧有 29 对相邻完全相同，均在这段等待内。彩版还可见余尘，停顿有剧情依据。\n\n- 对 U214、215、216 及之后的实际彩白帧逐格复查。U214 未见人，U215（7.167 秒）两版均只见顶部鞋尖与鞋底。以 U214 为底图对画面右上局部做差，U215 两版差异均在第 0–20 行。Unity 身体下缘归一化纵坐标为 0.9733，约露 2.67% 画高，取代旧版整人突现的 46.69%。U216 下缘 0.9441，U227 上缘仍在框外，U228 上缘 0.9997，全身刚入框。至 U242 下缘逐帧下降，最大单帧变化 0.0393 画高。见 T/k6003_vid1.jpg 至 vid3.jpg、两份 *_actor.json 和 M/takes/r04_open8/k6003/screen.csv。\n- U242 右脚落稳，U249 左脚落稳，U250 右掌贴地，左臂后展开，U255–264 逐渐起身，U287 剑退尽。已逐帧看 U212–265 的彩白配对和前后动作。未见脚穿地或身体与竖剑交换位置。原退回的动作与双版问题已消除。\n- 电影主视觉与其余 8 张的文件指纹相符。重查 arrival.png，三格分别是仅剑、全人在空中、右足着地。中格已从旧 U223 改绑至 U229，前后取 U201、U243，与此版动作相符。\n\n**工程。** U250（8.333 秒）手掌默认高 0.028688 米。零偏移、时段外、仅视线、仅左手、还原时，右掌均保持 0.028688 米。视线独改转过 4.898410°。右手沿局部坐标改 (0.045, 0.033, −0.019) 米，掌高 0.061688 米，位移 0.058949 米。半窗掌高 0.045188 米、位移 0.029475 米。上轮 0.520528 米的非预期位移已消除。U250 及 U0 的预检均保留输入并可重算。见 T/edit8/k6003/。\n\n## k6004 飞仙术\n\n**原作、改编和沿用。** 原片一立两坐，同乘口向画左的大葫芦，由近及远后切雪地。没有直接画出的上下乘过程，交臂受力及衣风属于视觉设计。主图 v1、六图全组、两条 MP4、默认六份表与原轮指纹一致。重播双片与配对核对可见 U85 同时进入云行，U288 乘坐顺序、U648 远景及 U649 硬切同步，未把切场判为视频损坏。U85–648 两脚间距约 0.355 米，站位随载具移动，未见剑轨。沿用原作及电影图结论。\n\n**工程重测。** U288 右掌默认高 3.387728 米，零、时段外、单独视线和左手调整均不带动右掌。右手局部调整和半窗位移分别 0.058949 和 0.029475 米。峰值及 U0 的 1 厘米编辑量均保留，不再出现峰值报错或 U0 静默清空。见 T/edit8/k6004/。\n\n## 实播、重新打开和共用轨道\n\n从本次归档解包至 r04_copy8/C6Motion，在首次原样重开前复核压缩包。独立进程运行 verify，输出 M/takes/r04_open8。Unity 6000.7.1f1，Direct3D 11，Assets/Scenes/C6.unity 依赖标识 8fe16b62b001adae6328dd5dbc7dc392。三项均有 DONE 与 FINISH。默认重算共 2124 帧，重开的姿势表分别与本版彩、白、原 pose 逐字节相同，contact、screen、swords 亦同。33 张重开图中四张共 33 个 RGB 分量差一级，其余一致，未见姿势改变。日志有过时的遮挡剔除接口和静态成员清理警告，本次无编译错误。\n\n六条本地原件均通过离线 Edge 从头 1 倍速实播至末尾。设备存在掉帧，另用单线程 OpenCV 完整解码 4248 帧并配对核图。全部无音轨、H.264、1280×720、30 帧每秒、U0 起。未发现损坏或黑帧。下表为每条实际播放与解码结果，峰值差为解码图与独立重开图的平均绝对色阶差。\n"]
def putrow(s=''):rows.append(s)
putrow('| 技能 | 版本 | 解码帧数 | 秒 | 实播掉帧数 | 峰值差 |')
putrow('|---|---|---|---|---|---|')
for a in dual:
 rep=js(x/(a['cue']+'_'+a['ver']+'_play.json'))
 stream=a['stream']
 assert len(stream)==1 and stream[0]['codec_name']=='h264' and int(stream[0]['nb_frames'])==a['frames']
 assert rep['rate']==1 and rep['played']==[0,rep['duration']]
 putrow(f"| {a['cue']} | {a['ver']} | {a['frames']} | {rep['duration']} | {rep['dropped']} | {a['peak_mae']:.3f} |")
putrow("""
在完成原样重开后，只对私有临时副本加入 T/Probe8.cs.txt 的独立测量，见 T/instrument.py、injected.json。v008 的 Stage.ApplyEdits 在已含接触的最终姿态上移动所选一侧，零值与时段外不再重解整身。Export.Process 把试改与当前层分离并恢复，RenderSelected 保存原层和机位。下述实测同时验证了这三点。

1. 逐帧对 k6001–k6007 和 a611–a624 共 21 项、6252 帧调用原动作求值和编辑函数。检查零值、窗口以外、单改眼神、单侧手掌、两手半窗、肘到肩及掌的长度、未改侧和髋脚。另用真实 Stage 在首末、峰值及本组三项的接触点采 792 条状态。各项未出现旧版的编辑层误移、关节越界或另一侧跟动。其余 18 项仅检查共用编辑与重算，不评价其表演、美术或剧情。
2. 共 24 次调用原 RenderSelected 至编码前的预检，本组三条各测峰值和 U0，其余各测峰值。初始设为侧机位、白模和裸动作，关闭 fx、response，保留自定义种子与编辑参数。本组右手另加 0.01 米。观察副本禁用图片写出，用编码前的层快照替代 Video 调用，未生产新视频。比较调用前后的层、姿势、角度、当前帧，编码入口的参数与预期设置相同。逐条检查预检轨道长度及按首、末、峰值、编辑中心和邻近帧回算的彩白姿势，均一致。未触发 Mode drift。实际重新编码与异常注入未做，不计为本次已测。
3. T/edit8/各动作号/independent.csv、stage.csv、preflight.tsv 和 pre-帧号/ 含测量原始值。T/edited.json 逐条记录范围、文件指纹和检查结果。共用轨道运行有 21 条 DONE 及 FINISH。

## 非阻断事项

- **轻微，k6002 v008 图组与索引。** U61、U275、U520、U824 附近，期待同场香案小物完全一致，实见香枝在两、三根之间变化，斜前角的符纸与供果摆位也有差别。未影响持剑、持壶、案面接触及转折判断。下次美术调整时统一。原有原片对照行仍止于 F272（10.120 秒），宜补第二次饮酒 F282–285（11.620–12.220 秒）及前后画面。两项未改，未复测。
- **轻微，k6003 v008 U214→215（7.133→7.167 秒）。** 身体已从上沿渐入，右下方投影在露鞋同帧整体出现。建议在人物位于画外时先建立投影，或使其连续进入地面。未挡住人物、剑和落点，未改未复测。
- **轻微，共用 v008 编辑预览。** 三项 U520、U250、U288 及各自 U0 和其余峰值，24 次均在预检返回后把 0.25 倍、循环开启变成 1 倍、循环关闭。期望恢复预览设置。此项没有改变动作层、当前帧或送审视频。建议使 RenderSelected 的 finally 同时还原 playbackSpeed 和 loop，再测回到编辑面板后的预览。未改未复测。

## 指纹与复核边界

下表为 SHA-256，送审文件按 C 的相对路径。主图计入组图，三页指实际送审 Markdown。前轮摘要、实机原片、本版包、取证时的三页、双片和全部现役电影图均单列。
""")
putrow('| 文件 | SHA-256 |')
putrow('|---|---|')
paths=[r/'blind.md',r/'report.md',r/'inputs.json',A]+[m/'replay/baseline'/v/'play.mp4' for v in ('altar','sleep','forest')]
for s in S:
 key=s.name[:5]
 paths+=[s/(s.name+'.md'),m/'checks/v008'/key/'pack.json']+[s/'ref/unity/v008'/(v+'.mp4') for v in ('color','white')]+[s/v for v in ch[key]['active']]
assert len(paths)==43
drift=[]
for p in paths:
 n=p.relative_to(c).as_posix();h=batch[n]
 putrow(f'| {n} | {h} |')
 if not p.exists() or sha(p)!=h:drift.append(n)
for p in [r/'extra-compare.json',m/'replay/r04extra/forest/play.mp4',x/'inputs.json',x/'changes.json',x/'dual.json',x/'reopen.json',x/'Probe8.cs.txt',x/'instrument.py',x/'injected.json',x/'edited.json',x/'analyze.py',*sorted(x.glob('*_play.json')),*sorted((m/'takes/r04_open8').glob('*.log')),*sorted((x/'edit8').glob('*.log'))]:
 putrow(f'| {p.relative_to(c).as_posix()} | {sha(p)} |')
putrow()
putrow('交卷重核，取证后已变化的文件为 '+'、'.join(drift)+'。此处只绑定表内版本，不延伸至变动后的文件。' if drift else '交卷重核，前轮三个冻结文件、三份实机原片、本版工程包及三项的页面、送审清单、彩白双片和 24 张现役电影图均仍与表内指纹相符。')
putrow('冻结时间 '+datetime.now().astimezone().isoformat(timespec='seconds')+'。')
raw=('\n'.join(rows)+'\n').encode('utf8')
a=x/'report.md'
b=Path.cwd()/'.audit/adhoc_agents/2026-12-29/c6-motion-129/spawns/r04/retake/output.md'
assert not a.exists() and not b.exists() and b.parent.exists()
for p in (a,b):
 with p.open('xb') as f:f.write(raw)
assert a.read_bytes()==b.read_bytes()==raw
print('identical',len(raw),sha(a),'drift',drift,rows[-1])
