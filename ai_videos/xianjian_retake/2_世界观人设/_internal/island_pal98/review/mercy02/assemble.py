from pathlib import Path
import hashlib,json,sys,os
mine=Path(os.environ['REVIEW_DIR'])
root=mine.parent.parent
proj=root.parents[2]
rel=lambda p:Path(p).resolve().relative_to(Path.cwd()).as_posix()
read=lambda p:json.loads(Path(p).read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
write=lambda name,obj:(mine/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n',encoding='utf-8',newline='\n')
kitpath=root/'kits/v2'/f"{os.environ['KIT_NAME']}.json"
import datetime, re, yaml
from collections import Counter
from PIL import Image
k=read(kitpath)
def local(name):return read(mine/name)
sources=local('inputs.json')
registry=local('registry.json')
g=local('geometry.json')
c=local('contact.json')
poses=local('poses.json')
fine=local('support.json')
xcheck=local('crosscheck.json')
app=local('appearance.json')
browser=local('browser.json')
zoom=local('zoom.json')
inventory=local('inventory.json')
journal=local('journal.json')
ticket=local('ticket.json')
S=Path(k['project']['path']).parent
scout=S/'mercy_scout.json'
anchors=S/'mercy_anchors.json'
eventpath=proj/'0_research/game_capture/_internal/_internal/s020_s119/ch22/events.tsv'
frame_meta=local('source_frames.json')
comp=read(k['measurements']['evaluation']['path'])['mercy']
survey=registry['mercy']['survey']['files'][0]
display=Path(survey['path'])
proof=proj/'0_research/game_capture/_internal/_internal/palace_survey_v2/lotus/view027.png'
acceptpath=mine/'acceptance_v2.json'
assert not (mine/'receipt.json').exists() and not (mine/'bundle.json').exists()
assert sha(mine/'baseline.md')==journal['baseline']=='6f1c0ea3e29175f05b6e4fd471b2ede0f11b75e37e385195cd70ac39031486e6'
assert k['space']==k['instance']==ticket['identity']=='mercy'
assert k['project']['sha256']==g['source_sha256']==read(anchors)['project']==read(scout)['project']==browser['downloads'][1]['sha256']==c['project']['sha256']==fine['project']['sha256']
assert comp['projection']==sha(scout) and read(scout)['莲台叶路']==comp['莲台叶路']
assert sha(anchors)=='d68f92185d941ae2755ab5999d63b703064af1075d954a7bf87e38e521489e91'
assert sha(eventpath)==frame_meta['events_sha256']
assert not registry['errors'] and all(registry['validation'].values()) and all(v[4]for v in registry['lod'])
assert len(sources['files'])==22 and all(row['actual']==row['sha256']for row in sources['files'])
assert len(browser['downloads'])==2 and all(t['ok']for t in browser['downloads'])
for r in (browser,zoom):
 assert len(r['zoom'])==17 and all(q['opens']and q['large'][2]>q['thumb_width'] for q in r['zoom'])
 assert len(r['local_media'])==16 and all(p['match']for p in r['local_media'].values())
 assert not r.get('failure') and r['reload_status']==200 and all(t['sidebar_count']==1 for t in r['navigation'])
assert [e['links']for e in browser['navigation']]==[0,0,0,2,0,0,2]
assert inventory['threads']==g['threads']==c['threads']==fine['threads']==3
assert len(fine['feet'])==5 and all(len(tests)==24 and all('resolved' in a and not any(a['overlaps'])for a in tests)for tests in fine['feet'].values())
assert all(not fine['facing'][key]['scene_contacts']for key in ('41_shift','40_shift'))
assert xcheck['gap']==dict(n=288,angles=72,clear_radials=72,gap_sizes=[.011])
assert xcheck['observed_unique']==29 and not xcheck['outer_check']['own_absent']
assert c['axis_40']['浮行叶.004']['vertices']==sum(c['axis_40']['浮行叶.004']['occluded_by_platform'].values())==194
assert xcheck['raw_match']['opening_rgb_same_as_5518'] and xcheck['raw_match']['opening_file_same']
ref='mercy/mercy · votive09 · LOD0 022b20a4cfc1 · 布局 1cf7b7865427'
game='章22 before225 c3cea84f0e4a · 地图18 · PAL 76d6797bb908 · 独立基线 6f1c0ea3e291'
photos='正反 hd12 9da286b76c26/b4ad23330da0，侧广俯 hd16 dbac5a3050c5/d8ff0733cbd0/adc469e42301'
tech='技术 ca3e1c271345 · 评测 2f14a20e91dc · 投影 a690b572e414'
sigs='本轮唯一复测人 mercy02，证据均据本份 report.md 的路径表及 inputs.json 全长 SHA-256。'
items=[]
def item(status,evidence,issue,retest,dep):
 items.append(dict(status=status,evidence=evidence,issue=issue,retest=retest,depends=dep))
item('未通过',
 'baseline.md A–D，route1/00000.png、00012.png、00013.png，route2/00001.png、00019.png、00027.png、00041.png，source_frames.json 5518–5542，crosscheck.json leaf_pixel，contact.json axis_40。俯视 mercy_plan、广角 mercy_wide 及 arrays_west。29/29 自走点有支承，最近一格承托种类改变。',
 '原帧 (40,-11) 为贴台绿叶，工程浮行叶.004 的 194/194 顶点上方有石，实站台心。抵像末步由踏叶变成登台，未见此改动的推断标注。路线折向、侧枝、柱列和题字另已核实。',
 '从 (41,-11) 向 1 走一格，按 A、B 与俯视对照。核最西步叶可见且承脚、台缘不吞叶，再复查折角、侧枝及柱口。',
 f'{ref} · {game} · 勘测 f216ee71ed7e · {tech} · 锚点 d68f92185d94 · {photos}。')
item('待审',
 '本轮任务只列 1、3、4、5、6、7、8。此位仅为八项定序，未调阅旧审、未复测、未改锁。第 6 项局部净空实测只用于拍摄可用性。',
 '无本轮判定。待审仅表示本增量文件未签此项，不指示主表回退或重开。',
 '主线按既有锁定记录合并，忽略本位。只有独立重开时才另作判定。',
 'mercy/mercy，第 2 项未纳入本次委托。旧版本、证据、状态由主线原记录保留，本人不作推定。')
item('未通过',
 '原图 front、side、wide 与 mercy_front、mercy_side、mercy_wide，course_grace、course_letters。geometry.json hand_boxes/objects，contact.json gap_checks/other_occluders/framing，source_frames.json 5528、5542。',
 '三幅定装右手举印、左手托瓶。实际左手高举、右手下垂，无托瓶，手势和物件配置不一致。另有莲座底 Z=0.038 与台心 Z=0.027 之间 11 mm 无支承空隙。题字字义成立。',
 '统一同实例举手侧与瓶的有无、承接关系。修正莲座落地或建实承托。四侧和顶部验收，重复 72 方位剖面并核东向题字、像侧站位。',
 f'{ref} · {game} · {photos} · {tech}。')
item('未通过',
 'appearance.json views，geometry.json materials，inventory.json lights/worldNodes。五向同名原图和工程对照全看，另核 course_grace、course_arrival、course_letters。8 位编码亮度分区见报告。',
 '反向定装中衣背亮于水面，工程中衣背比水面显著暗。侧向水面从亮灰蓝变为低亮暗绿，俯视浅分缝石台变为暗色连续台面。主材和光照层次跨角度失配。没有大面积剪白或死黑。',
 '固定五机位、曝光与色管，重对石灰岩漫反射、衣背补光、湿台分缝及水面反射。比较反向衣水明暗次序、侧向暗部可辨性与俯视石台分层。数值作定位，不设自创达标线。',
 f'{ref} · {photos} · Cycles/AgX Medium High Contrast · 复测版本及每对图完整摘要见 inputs.json。')
item('未通过',
 'mercy_front、mercy_reverse、mercy_side、mercy_wide、mercy_plan，arrays_west、course_grace、course_arrival、course_letters 和五向定装。support.json visual_edges/water 按 1152×648 原对照投影。',
 '读字近景中石质衣带末端如薄片截断，左下三片浮叶呈直边切口和方形叶心。造像近景交领在腰部有裸露截边。问题在指定近景可见，影响石雕体量与近水真实感。',
 '优先补足会入画的衣带转折、收口厚度及三片小浮叶的轮廓、卷边与叶心。按原分辨率逐对复看 course_arrival、course_grace 和侧背轮廓，保留清晰阴文。',
 f'{ref} · {photos} · 近景 bdf3002a88e3/83c5c258d1d3/9113c46750ee · 取景矩阵取自工程。')
item('通过',
 'geometry.json grid/edges/static/real_feet/sight，poses.json camera_rays，support.json feet/facing，contact.json visible_ink/framing。practice_mercy_1152/mercy_front.jpg、广中近、反打及台侧读字特写。1.74982 m 实际替身，五处各 24 个静态朝向可落脚，实测朝西读字点无场景相交。',
 '无阻塞。原台前替身站位反打被像身遮挡，改用东侧实测位置。course_arrival 仅见衣袂，题字使用 course_letters。原始格心不可机械套站位。无门楼梯、床椅、必须拾取物或活动机关。',
 '在报告给出的 40、41 两点重做双足按面接触与转身，查五机位的头肩胯足视线及题字特写。若调整台缘或立像，复查受影响支承和遮挡。动态动作未验。',
 f'{ref} · {game} · {tech} · 实摆 a61ab69b295a · Blender 5.2.3 后台三线程。')
item('通过',
 'inputs.json 22/22，registry.json validation/pointers/lod/mercy/survey_files，source_frames.json、crosscheck.json。正式资产、空间模型及关联校验，五向图与来源、四档 LOD、技术数据、投影、替身及实机对照均能绑定。共 24 项校验无报错。',
 '无独立缺件或失效引用。第 1 项的末格实物偏差仍须修正，叶网格原点不可直接当作足底标高。签核待本轮和后续流程，未计缺件。',
 '对新版本重跑两种登记模型、指针及原件检查。核五向图回执、四档工程与投影、锚点、测量和 11 份对照，改动处须同步换版，不能复用旧签名。',
 f'{ref} · {photos} · {tech} · LOD 核验 88b608f8600f · 空间指纹 9e0034078389 · 登记快照见 registry.json。')
item('通过',
 'browser.json、zoom.json、inventory.json、geometry.json camera_setup。127.0.0.1:8766 从背景入口进地点、实例、机位，刷新和回跳正常。两个浏览器各 17/17 个大窗、16/16 份不同响应。实例下载两份并核 SHA-256，Blender 5.2.3 实开、35 图打包、无丢失外链。',
 '无阻塞。实例显示 vvotive09 多一个 v；登记、请求、下载和实开均为同一 votive09。大文件下载等待较长，已完整收完。',
 '新浏览器从场景背景重走左栏，检查层级和刷新，逐个放大，下载后比字节和摘要，用 Blender 5.2 -b -t 3 打开检查图像和外链。',
 f'{ref} · {photos} · 8766 · Chrome {browser["browser"]} · 真实页面地址和两个下载 URL 见 browser.json。')
assert len(items)==8
accept={'instance':'mercy','space':'mercy','items':items}
write('acceptance_v2.json',accept)
ah=sha(acceptpath)
interests=[kitpath]+[Path(v['path'])for v in sources['files']]+[anchors,scout,display,proof,eventpath]
for route in ('route1','route2'):
 d=mine/route
 interests += [d/'request.json',d/'walk.json']+[d/q['frame']for q in read(d/'walk.json')]
interests += [mine/q for q in ('ticket.json','observations.md','baseline.md','source_frames.json','inputs.json','registry.json','appearance.json','inventory.json','objects.json','geometry.json','contact.json','poses.json','support.json','crosscheck.json','browser.json','zoom.json','acceptance_v2.json')]
seen=list(dict.fromkeys(map(rel,interests)))
assert all(Path(v).is_file() for v in seen)
assert all('/review/'not in v or ('/review/mercy02/' in v) for v in seen)
write('seen.json',seen)
assert all(row['path'] in seen for row in sources['files'])
print('bindings',len(seen),'baseline',journal['baseline'],'acceptance',ah,flush=True)
source_lines='\n'.join(f"{e['key']}  {e['actual']}  {e['size']} B  {e['path']}" for e in sources['files'])
files=['inventory.json','objects.json','geometry.json','poses.json','support.json','contact.json','source_frames.json','appearance.json','crosscheck.json','inputs.json','registry.json','browser.json','zoom.json','seen.json','acceptance_v2.json']
result_lines='\n'.join(f"{name}  {sha(mine/name)}"for name in files)
codefiles=['inventory.py','measure.py','contact.py','poses.py','support.py','original.py','appearance.py','crosscheck.py','verify_inputs.py','registry_check.py','browser_test.py','zoom.py']
code_lines='\n'.join(f"{name}  {sha(mine/name)}"for name in codefiles)
report_sha=ah
epath=rel(mine)
evidence=f"""mercy02 | 环境资产分项验收 v2 | stage 3
会话 {ticket['thread']}，执行者即本审查目录持有人。本轮确认第 1、3、4、5、6、7、8 项，未复测第 2 项。未查往轮结论。
仓库 {Path.cwd().as_posix()}
目录 {epath}
清单 {rel(kitpath)}  {sha(kitpath)}
工程 {k['project']['path']}
.blend SHA-256 {k['project']['sha256']}
原始存档 SHA-256 {ticket['checkpoint']['sha256']}
引擎 SHA-256 {ticket['engine']['sha256']}
盲基线 SHA-256 {journal['baseline']}
分项表 SHA-256 {ah}
实机日志两次 {xcheck['routes'][0]['hash']}  {xcheck['routes'][1]['hash']}
现场观察 {sha(mine/'observations.md')}
本机游戏数据共用只读，试走加载未改的 trial.py。仅在 Python -B 进程内把 TemporaryDirectory 的 .audit/island_pal98 临时位置改为本目录，键序和落盘、锁定与关闭仍走原工具。全程未改共享脚本。
章 22 原档 {frame_meta['src']} 只解读索引 5518、5519、5528、5542。原像素 SHA 和帧头见 source_frames.json。事件文件 {frame_meta['events']}  {frame_meta['events_sha256']}。5518 与首轮初帧 RGB 相同，5519 出字，5528 及 5542 明示苦海无涯、回头是岸。5543 标存档 225。选择性解码使用项目 unpack.dll，内存显示，无新渲染。
游戏原帧 {rel(display)}  {sha(display)}
机位页实机对照 {rel(proof)}  {sha(proof)}
外接锚点 {rel(anchors)}  {sha(anchors)}
评测所引投影 {rel(scout)}  {sha(scout)}
登记选取指纹 {registry['independent_source_fingerprint']}
正式空间指纹 {registry['spatial_fingerprint']}
当前环境指纹 {registry['fingerprint']}

实测方法与结果
1  原始试走分别 44/66 个方向、1/2 次调查，40/62 帧，14/28 个落点，合计 29。现场实际逐一看全 102 帧。地图 18 全程未切换。本轮采样仅到西侧柱道，未实走登记中另外 24 点。后者仅作勘测文件和几何投影核验。
2  Blender 5.2.3 LTS。命令包含 -b --factory-startup --offline-mode --disable-autoexec -t 3，工程直接读入，未保存、未生成渲染。命令明细见 inventory.json argv。METRIC 1.0，Cycles，AgX Medium High Contrast，曝光 +0.999，gamma 1。28,847 对象，225 机位，35/35 图像打包，外链库 0，未打包缺失路径 0。实际验收五向及四个补充视角，未把其余机位算为逐个验收。
3  inventory.py 原始场景矩阵在禁用的勘景集合上可为单位矩阵。measure.py 取没有父物体、约束或变形修改器的 23 个替身部件 matrix_basis 世界位置。13 个关节与技术资料最大差 {max(g['actor_basis_error'].values()):.9f} m。台、像及题字 30 件 275853 面，替身 2240 面。原始对象包围盒只作筛选，实际尺寸以变换顶点、命中面和投影为准。
4  台心 (-65.085,-74.059)，X 东、Y 北，Z 向上，单位米。工程实测 X=-64.170+0.610(u−40)，Y=-74.059−0.650(v+11)。地面逐点向下打射线，包含台心、台身、八块边石、承重叶、接驳叶、叶脉和柱面。水体不当支承。53/53 有面，66 段×31 样本无空，33 段两端均为亲走点，1023 个样本最大相邻高差 0.11202 m。此处统计图上相邻边，不视为本人逐一走完每条边。
5  40 格叶网格原点 -0.081178 m，194 顶点上方为台身 110、台心 49、包石 35。台面 +0.027 m。东侧题字向 +X，石额外面 X=-64.681 m，字面范围 0.432×0.046574 m。阴刻墨层偏移约 2.88–3.18 mm。每 0.5 mm 采样原正投影墨点，再发视线到目标点，分数仅代表首碰墨层比例。41 格眼位 2636/10401，低机位 7916/10401，文字可辨性以 course_letters 原图为准。
6  莲座底最低 Z=0.038，台心顶部 Z=0.027，72 方位×四半径（0、0.18、0.35、0.36 m，中心重复）均差 0.011 m。间隙中 0.028、0.0325、0.037 m 三层水平射线半径 0.6 m，未中任何承托。候选远林和碎砾在核查小盒内无顶点，交叉射线亦未命中。裸边仅作定位，结合现成近景判断，未把边数当硬门槛。
7  替身实高 1.749820，宽 0.592209，深 0.378227 m，绕轴最大径向 0.340424 m。试摆原点 (-65.085,-74.869,0.027)，足底距台面各 0.180 mm。初筛按固定高度、顶点间距（geometry.json），再移点并按足部顶点找支承（poses.json），最后双足逐三角面二分求接触高度，加 0.18 mm 间隙复测（support.json）。后二者数值有差异，以最后的整面检测为准。五点 120 个静态脚位均无穿插，最大两足高度差 3.902 mm。40、41 格调整后朝西全人交叠为零。其余角度只做足面和近像体检，不外推动态行为。
8  投影以图像左下为 (0,0)，取头、肩、胯、左右足的几何中心，正交使用平行射线。两处移位正、反、侧、广、俯均实测 5/5 能入画且直视无阻，使用 poses.json 的初解，最终 41 站高修正约 1.37 mm。原试摆反打头部被裙裾挡，不能直接沿用。视线射线不等于自然阅读。题字要切专用特写。本处不用门、楼梯、室内起居或抓取。
9  8766 Chrome {browser['browser']} 本地新浏览器和复测各 17 个按钮、16 个独立文件，媒体返回全量 SHA 均与登记吻合。工程和布局实下分别为 377772431 和 3306 字节，详见 browser.json downloads。实测期间下载等待较长。未点击本机启动或签核类控件。
10  所有原始依赖和当前签核状态的选取见 registry.json。文件检查按正式模型及本实例调用 verify_file、verify_photo_pixels、check_spatial_files、check_grid 和 check_walk，仅检查当前依赖。预期待签核列在 release_gaps，不调用旧轮次发版流程。

送审清单实核（键、实际 SHA-256、字节数、仓库相对路径）
{source_lines}

本轮测量与证据 SHA-256
{result_lines}

仅本目录的取证脚本 SHA-256
{code_lines}
"""
(mine/'evidence.txt').write_text(evidence,encoding='utf8',newline='\n')
report=fr"""---
status: complete
level: environment
role: validator
stage: 3
work_unit_id: mercy
worker_id: mercy02
verdict: FAIL
blockers:
  - "1 原著还原度。像侧末格 (40,-11) 的绿叶完全被石台覆盖，最近一格变成台面。"
  - "3 家具和道具。举印方向、净瓶与在用定装不一致，莲座底与台面实测悬空 11 mm。"
  - "4 材质与光影。反向衣水明暗关系反转，侧向水色和俯视台面与定装明显失配。"
  - "5 电影美术质量。近景可见石衣薄片截边及三片有直边切口的低细节浮叶。"
---

# 水中观音 · 莲台｜环境分项增量复审

**本轮未通过。** 对 mercy 空间、mercy 实例「水中莲台 · 观音独立」复测 7/7 项，通过 3/7 项。最先要解决的是抵像时究竟踩在叶上还是石台上，以及三幅正侧定装和工程能否呈现同一尊像。现有工程有可用的站位和机位，不能据此替代还原度或美术验收。

- 仅本轮审查者 Codex · mercy02，真实会话 `{ticket['thread']}`。独立试走与盲基线在先，随后才读送审清单。未读其他审查结论，未委派、代签或改送审原件。未调用外部服务、生成美术图或视频、审查影片或既有镜头。按独立性要求不读跨会话经验。主线处理委派及仓库收尾。
- `acceptance_v2.json` SHA-256 `{ah}`
- `baseline.md` SHA-256 `{journal['baseline']}`。两条原路、观察和基线见本目录 `route1/`、`route2/`、`observations.md`、`journal.json`。
- 本增量的第 2 行用「待审」保留八项顺序。该行不参与合并，不读取、不替换也不回退主表已锁定结论。仅本轮覆盖权重 80/100，已通过权重 20/80。全表总分由主线合并，未签整体终审或发布。
- 本次实例建模实开 1/1，定装原件 5/5，工程五向 5/5，细节与试摆 5/5，正式登记结构校验 1/1。分项表增量覆盖 1/1，本轮受审七项全通过 0/1，独立整体终审本轮 0/1，正式发布本轮 0/1。只统计本表，无全组推算。
- 观众能否认出从荷叶折路抵像、看到刻字并理解回头的关系，是本处可核的体验。现有路形与题字能支撑这一点，最后落脚面和造像连续性有偏差。剧 README 的 Vision 和核心限定于 G001 试片，不把客栈场景目标外推成此处硬条件。

## 版本和判据

本表各行均绑定以下同一批依赖，审查人均为 mercy02。下文短路径对应本次清单和本审查目录，完整仓库路径、SHA-256、像素及大小见 `inputs.json`、`evidence.txt`。依模板九、十、十三，先按基线 A–D 固定判据，再以实际同名机位取证。相同方向允许摄影取舍，不要求两张图像素重合。

|依赖|本次取值|
|---|---|
|批次|{rel(kitpath)}，SHA-256 `{sha(kitpath)}`|
|LOD0|{k['project']['path']}，ID `xl98_mercy_set_022b20a4cfc1`，版本 votive09，SHA-256 `{k['project']['sha256']}`|
|空间与实测|mercy_map 1cf7b7865427，mercy_technical ca3e1c271345，mercy_evaluation 2f14a20e91dc，mercy_scout a690b572e414，mercy_anchors d68f92185d94，lotus225/survey f216ee71ed7e|
|定装|正、反 hd12（9da286b76c26、b4ad23330da0），侧、广、俯 hd16（dbac5a3050c5、d8ff0733cbd0、adc469e42301）。五图均 1672×941，主视觉为正向|
|工程对照|votive09/renders_mercy_1152 中 mercy_front、mercy_reverse、mercy_side、mercy_wide、mercy_plan 及 arrays_west、course_grace、course_arrival、course_letters。替身见 practice_mercy_1152/mercy_front.jpg。均为随包 1152×648 原件|
|实测条件|Blender 5.2.3 LTS，独立后台 `-b --factory-startup --offline-mode --disable-autoexec -t 3`。米制 1.0，Z 向上。以求值网格、世界顶点、BVH、相机投影和随包对照交叉核实，无另渲、未回存|

## 逐项结论与复测

|项及权重|结论|基准、条件和实际结果|问题及复测入口|
|---|---|---|---|
|1 原著还原度 20%|未通过|A–D 原帧、地图 18、mercy_plan / wide、arrays_west。29/29 自走点能落脚，折角、侧枝及柱列方向吻合。见 crosscheck.json、contact.json|末格由踏叶变成登台。修正后在 (41,-11) 按 1，核 (40,-11) 可见叶面、足部支承及与台边相对位置。|
|2 空间结构与尺度 20%|待审|未重开。本轮局部尺寸只用于道具与拍摄核查|保留原锁，主线合并时跳过此位。|
|3 家具和道具 10%|未通过|A、正侧广定装，工程正侧广、造像近景、阴文近景。geometry.json 的 hand_boxes 及 contact.json 的 gap_checks|统一手势与持物，消除悬空，再核 72 方位承托、东侧读字和站位。|
|4 材质与光影 15%|未通过|五对同向视图，geometry.json 的 materials、inventory.json 的灯光、appearance.json 的取样框|反向衣水明暗反转，侧水、俯台缺少定装层次。重核固定曝光、补光、材质与多角度反射。|
|5 电影美术质量 15%|未通过|五向全图加三处特写，support.json 的 visual_edges、water|石衣收口和近叶轮廓在特写中露出。修后按原机位原尺寸对照，具体像素见下。|
|6 基础拍摄可用性 10%|通过|A–D、实摆与五机位、阴文特写。geometry.json、poses.json、support.json、contact.json|静态有解。原试摆反打受遮，换到实测东侧点。改造像或台缘后重测两点及反打，不能沿用旧碰撞结果。|
|7 环境资产完整性 5%|通过|registry.json 校验、inputs.json 原件、source_frames.json 状态证据。四档工程、五图、布局与测量齐全|无独立缺件。末格是第 1 项的实物偏差，接驳表物件原点不可当足底。改动后重绑工程、测量、说明和图组。|
|8 页面及工程可用性 5%|通过|browser.json、zoom.json、inventory.json、geometry.json。新浏览器实操、逐件摘要、实际打开|无阻塞。实例标签多一个 v，摘要有效。换版后重复下载、放大、刷新和后台实开。|

## 1 · 原作路线和状态

章 22，before225，PAL98 地图 18。首次 44 个方向键、1 次调查、40 帧、14 个不同落点。看完后重新读档，第二次 66 个方向键、2 次调查、62 帧、28 个不同落点。实看 102 帧。两次合计 29 个落点，均在随包 53 个勘测点内。其余 24 个仅核勘测和工程，未充作亲走。

- A/B。首帧 (41,-11)，沿 1 到像侧 (40,-11)，再沿 3 到 (45,-11)。上伸至 (45,-12)。自折点沿 +v 经 (45,-8) 可侧入 (44,-8)。C/D。到 (45,-3) 后可沿柱行至 (50,-3)，绕到 (51,-6)，沿 v=-4 折回。原作像前、路口、柱侧均能转向。画面下缘的柱列会遮脚，不能凭图判断该格不可走。
- `route1/00000.png` 中 (40,-11) 的投影约为 (144,104)，00012 与 00013 依次移到 (128,96)、(112,88)。相同 16×12 窗口在七帧均有 104/192 个绿色占优像素，可看到贴台绿叶。工程端 `浮行叶.004` 的 194 个顶点向 +Z 检测，台身 110、台心 49、包石 35，全部被覆盖。该格实际站在 Z=0.027 的石面。邻格 .006 仅遮 33/194。此差异改变抵像最后一步。台心侧仍能站人，不能据此判通道封死。
- 原史料与复走分列。用项目解码器直接读章 22 游戏原始帧。5518 与首帧 RGB 相同，5519 的 search 237 与 msg 1785 在 (41,-11)，5528、5542 显示「苦海无涯　回头是岸」。5543 才标记 225。工程繁体「苦海無涯　回頭是岸」语义吻合，实机不确定石额尺寸和朝向，随包明确将东向列为推断。本人重进没有重触发，未以此否定文字。
- 观音单独一尊。六个守阵像是水阵邻景，最近一尊与像心平距约 8.40 m。反向图可见守阵像并不等于观音被重复放置。本表未对其他阵态、全阵开闭或场景 19 作签收。花苞、背面雕饰、远山天色和水深不由存档精确断定，复原小花可提升辨识度。

## 3 · 造像与座台

- 主集合「水中白衣观音 · 不计守阵像」30 件，275,853 面。正向、侧向、广角定装均为像自身右手举印、左手托瓶。工程「雕 · 左手印」Z=1.822–2.119 m，正向画面右侧。「雕 · 右手印」Z=1.042–1.302 m，画面左侧下垂。结合 30 件清点、多角度图和近景，不见托瓶。游戏像素不足以独立裁定净瓶，阻塞依据是正式定装与工程相互矛盾。可以统一设计后再核，勿靠水平翻图掩盖持物差异。
- 「莲座底.007」底 Z=0.038，「台心.016」顶 Z=0.027。每 5° 测中心及半径 0.18、0.35、0.36 m，合计 288 组含重复中心，均空 11 mm。在夹层三高度向外检测 0.6 m，无承托。候选碎砾与树干也未占此处。应使座底落台或补出实际承接。调整座高需连带核石额和阴文。
- 台心约 (-65.085,-74.059)，像顶 Z=2.644。东侧石额 0.474 m 宽、0.093 m 高，阴文约 0.432×0.0466 m，朝 +X。原作是读字，未见须取下的净瓶、供物或活动机关。无室内家具可作数量比对。

## 4–5 · 同向对照与近景

五机位实测眼位与布局一致，最大朝向向量差小于 0.000001。正、反、侧、广分别为 30.730、32.030、31.164、29.160 mm，俯视正交宽 9.860 m。以下均为图像内容对应区的 8 位编码亮度中位数，先定装后工程，原始坐标和 RGB 见 `appearance.json`。取样用于定位可见差异，不能换算为实景照度，也未设像素硬阈值。

|方向|定装与当前工程|判断|
|---|---|---|
|正向|水 149→145，胸腹 118→98|头像和倒影可辨。台面由分缝砌石换为连续湿面，衣纹更暗。|
|反向|后衣 118→52，邻水 96→125|定装背衣亮于水，工程中背衣落成显著暗形，背部褶饰和层次减弱。|
|侧向|水 170→57，侧衣 111→75|亮灰蓝水面变暗绿，贴近的绿坡占掉天水层次。局部碎光仍成立。|
|广角|胸腹 94→92，远景 138→43|左像右折路关系清楚。远山变成近树和阵台，影响分层。单独的树种、粉花和雾量只列偏好。|
|俯视|水 55→52，台面 132→73|水面亮度相近，台面亮度、拼缝和叶面纹理层次明显不同。原图省略部分支叶，恢复路线以实机为先。|

工程具备材质链。水 IOR 1.333，粗糙度 0.109。台面粗糙度映射 0.31–0.63。石像含 mossy_rock 漫反射、粗糙和高度贴图，世界坐标倍率 0.5848，约 1.71 m 一次映射，末级凹凸距离 3.18 mm。太阳强度 0.483，西岸折光、石刻侧光分别约 244、192 W。五张工程图近黑像素最多约 0.161%，未见大范围纯白剪切。第 4 项问题在不同机位下主体与环境的明暗关系、石台表面及颜色衔接。复测应先对齐衣背和湿石，再看侧向反射，避免全局硬提亮。

第 5 项的依据是能在随包原图直接指出的细节。以下像素从左上计，单位为 1152×648 工程图的原生像素。

- `course_grace.jpg` 头冠、面部和手势可识别，交领在 (540,565) 一带呈片状截边，腰际衣纹突止。`course_arrival.jpg` 右上 (641–740,221–252) 的石质袖带末端像薄片，能直接看到截口。该处「雕 · 左袂」有 45 条单面边的中点在此机位可见，长边定位在 (717,245) 附近。边数只用于复核定位，孤立开放边不单独判退。
- 同图左下三片浅绿叶分别投影到约 x=110–256、227–355、384–466。每片局部 30 面，最大一片在画面横跨约 146 px，直线切口、角折轮廓与方形叶心清晰可见。复测应看这些近景里的形体、叶脉和贴水关系。阴文特写字形清楚，保留这一优点。

## 6 · 静态拍摄边界

以 `mercy · 独立观音周围的观望位置` 集合内 23 件水蓝替身实测。父集合默认隐藏，初查世界矩阵不可靠，改取无父级、无约束部件的自身变换核顶点，技术记录 13 关节最大差不到 0.001 mm。身高 1.74982 m、宽 0.59221 m、深 0.37823 m、最大扫转半径 0.34042 m。原位两脚各测 146 顶点，最小间隙均为 0.18 mm，台前原位每 15° 共 24 个姿态未撞像。

|实测|结果和使用条件|
|---|---|
|坐标与动线|X=-64.170+0.610(u−40)，Y=-74.059−0.650(v+11)，+Z 向上。29 个亲走点投影到 22 叶面含叶脉、6 柱顶和 1 台面。两端均为亲走点的 33 个邻接段合计 1,023 个中心线样本，无空落点，最大相邻跃高 0.112 m。只说明静态支持，未做水体浮力或连续步态。|
|读字与站转|按格心直接套原试摆朝向转至面西，(41,-11) 左足顶点可低于台边约 18 mm。可用原点为 (-63.485,-74.059,-0.04594)，向东移 75 mm。按实际三角面二分求支承，双足落差约 0.55 mm，整人无交叠。另一个可用点为 (-64.270,-74.059,0.027)，已在台上。角度为相对原摆位绕 +Z 旋转 270°。|
|小范围试转|两处调整点、(45,-11)、(44,-8)、(45,-3) 合计 5×24 个角度。逐姿按足底与表面首次接触校正 Z，额外留 0.18 mm，双足无穿插，最大双足支承高差 3.90 mm。全身复核限两处面西姿态。原位初筛和修正结果分见 geometry.json、poses.json、support.json，以最后的整面交叠为准。|
|广中近与反打|台前原位可拍正、侧、广、俯，正反轴的反向头部被「雕 · 立像裙裾」遮挡。东侧两点改为面西，按初解位测头肩胯双足，各五向均入画无遮挡。最终 41 点足底高度修正约 1.37 mm。人物中近可在 40 侧点利用 course_grace 的头肩取景，非全身。|
|读字视线|41 修正点眼位到石额中心 1.761 m，俯角 53.1°，首碰石额。course_arrival 的字面归一化纵坐标 -0.146 至 -0.121，在画外。course_letters 专用近景横向 0.158–0.862，能看清八字。格心眼位对 10,401 个正投影墨点仅约 25% 首碰墨层，专用机位约 76%。阴刻槽遮自视角，不能宣称站姿自然读全。|
|不适用和未测|本处是露天折路、矮台与石像。无室内门洞及门扇、跨层楼梯、床椅、开闭机关或取物要求。进门净宽净高、坐卧、跨层落点和抓取不适用。未做攀爬、打斗、动画、连续上下渡叶、复杂表演或 Unity 验收。|

## 7–8 · 完整性与可用性

- 以正式 `Registry`、`SpatialCatalog` 及其关联规则检查。对应的 drama-assets、environment-spaces、environment-review 三份 schema 与模型定义核对无差异。12 个相关资产引用含原始基图，共 24 次结构、文件、回执、像素、空间和路线检查无报错。LOD0–3 实物摘要与 inspection 一致，只有 LOD0 由本人实开。场地无子房间，passages 未列独立通道，接邻由同图叶路、柱阵与接驳资料支持。没有室内门洞可要求补录。
- 主视觉、五向、空间五锚、四档、状态、量尺与交接文件齐全。投影文件与 evaluation 引用相同，附录的「读字叶 40,-11」及「普通步叶」是叶网格标记。实际最上层为石，禁止把叶原点 -0.081178 m 当作足底。修正第 1 项时必须重测并同步接驳和标高。未将同一处遮盖再记为缺图、缺文件。当前为 pending，外观与空间、共享实例工程与布局、环境定装及实机复核仍待签。本次签收范围不含这些发布动作。
- Chrome {browser['browser']} 无头实测，左栏唯一。路径为 AI Videos → 仙剑奇侠传 → 1_资产库 → 场景背景 → 仙剑世界 → 仙灵岛 → 水中观音 · 莲台 → 水中莲台 · 观音独立 · 实例 → 水中观音 · 莲台 · 5/5。当前场地自身就是区域。新开指定背景入口，实点仙灵岛，再从左栏实点地点、实例、机位，机位刷新 HTTP 200 后选中项保持，再从面包屑返回实例。
- [背景入口]({browser['navigation'][0]['url']}) · [地点]({browser['navigation'][2]['url']}) · [实例]({browser['navigation'][3]['url']}) · [机位]({k['cameras']['mercy']['url']})。实例显示高清图 5/5、实机复核 0/1、正式验收 0/1，机位原件 7/7。两个新浏览器各点开 17 个大窗入口，含一张实机、五向对照、五张补图和五向定装，广角有第二个入口。每次 16 份不同图像响应 SHA-256 全匹配。地点和机位的下载入口均为零。
- 仅实例提供下载。布局 3,306 B，工程 377,772,431 B，二者实际下载摘要均匹配。28,847 个场景对象、225 台摄像机、35/35 图像已打包，未发现外链库或缺路径。页面显示 `mercy · vvotive09`，工程标签多一个 v，属于显示问题，未发现取错工程。下载等待长，最终成功。未点击启动用户桌面 Blender 的控件。
- 复开命令（独立后台）
```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --offline-mode --disable-autoexec -t 3 '{Path(k['project']['path']).resolve()}'
```

## 交还主线

按本表保留四个阻塞项。优先处理台边末格、莲座接触和定装手势，再复看反向、侧向及三个特写。修复时按受影响依赖重开，尤其要复查台边读字和遮挡。版本前缀、补花和雾量属可选改良。未发现本批清单原件缺失。未提供全部邻阵阶段的独立实测，也未对历史镜头、整体验收、发布或后续签核作推断。

本次原始证据清单和文件全摘要见 `seen.json`、`evidence.txt`、`inputs.json` 及冻结后的 `audit.json`。本轮收据为 `receipt.json`。
"""
header=yaml.safe_load(report.split('---',2)[1])
assert header['stage']==3 and len(header['blockers'])==4 and header['verdict']=='FAIL'
assert ah in report and k['project']['sha256'] in report
(mine/'report.md').write_text(report,encoding='utf8',newline='\n')
print('verdict',header['verdict'],[v['status']for v in items])
print('hashes',[(q,sha(mine/q))for q in ('report.md','acceptance_v2.json','evidence.txt','seen.json')])

