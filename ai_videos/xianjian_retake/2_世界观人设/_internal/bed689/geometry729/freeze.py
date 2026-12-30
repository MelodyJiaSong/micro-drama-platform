"""仅冻结 geometry 的项目版本、证据与独立意见，不改登记。"""
from inventory import *
A=repo/'.audit/adhoc_agents/2026-12-29/room729/spawns/geometry'
cp=D/'0_research/game_capture/_internal/_internal/s020_s119/ch23'
tables=[
('yuhang/inn','通过','庭内至门槛，门洞 2.005×2.467，槛高 0.056。井、洗衣位与门前空地可辨。右前路口在院外，本签不覆盖。','井边 (7.930,−19.520) 至提手 0.550。进院别把脚尖压在街砖接缝，见限制 A。广角树枝挡井桶，补看正向、洗衣位和俯图。改路口后重测入口、树与相关机位。'),
('yuhang/hall','证据不足','正门内到梯脚、柜后和厨房皆通，厅内站点净高 7.260，通厨房砖道 1.265×2.344。','广中近与反向几何成立。算盘预设站位碰罐，端盘贴柜转身受限，须依 B 补一组无碰柜内取用。'),
('yuhang/loft','通过','厅至楼面高差 3.600，20 级。上口及拐角可落脚，廊内抽点净高 3.170。','上口、转角与房门两侧有静姿，廊、梯及三扇口见 C。下梯转身避开第一级踏鼻。'),
('yuhang/west','通过','西舍门净宽保守取 0.904，高 2.234，站点净高 3.457。核旧锁 2。','核旧锁 6，复测西舍走位 177 姿和廊口 28 姿，另有双扇离散极限。外沿盆和楼下灯的变动见 E。'),
('yuhang/middle','通过','中房门 0.904×2.234，站点净高 3.197，接上层廊。','室内 171 姿、门侧廊口 28 姿和独立机位可用。门饰伸入处取保守宽，不把贴门正对伸臂列入通过。'),
('yuhang/bed','证据不足','逍遥卧房入口 1.304×2.202，站点净高 3.120。核旧锁 2。暗板通下层柴房。','白巾目标距 0.548，床前可站，跨槛用抬足姿。三屉有离散检查，南门、窗扇活动界限和暗板见 D，不能从屉柜结果外推。'),
('yuhang/store','证据不足','下层柴房门 1.068×2.143，站点净高 3.367。核旧锁 2。原版机关能回卧房。','暗板大开可容躯干，上下站点有承托。靠边踏点支撑不齐，须补核心落脚与开合检查，见 D。'),
('yuhang/sickbed','通过','病榻房位于下层，门 1.028×2.234，站点净高 3.380。核旧锁 2。','核旧锁 6，床侧走位、转身及正反机位复核。用下层门口接入，不沿用登记中直连楼上回廊的旧边。'),
('yuhang/kitchen','通过','由厅经砖道接后厨，内口保守 0.794×2.234，站点净高 3.195。','端盘路线 344 静姿，内口及砖道转向可用。杆件目标距 0.597，端盘至柜面按 B 提前转向。'),
('yuhang/lower','通过','一楼厢房口 0.929×2.234，站点净高 3.380。实机只校核相邻路线，新增室内按影视扩展审查。','95° 门扇有离散实测，跨槛用抬足静姿。正交俯图切梁仅定位，取实体透视侧位实测余量，见 F。'),
('yuhang/annex','通过','一楼附房口 1.047×2.234，站点净高 3.379。相邻路线有实机，室内按影视扩展审查。','双扇正负 92° 有离散实测。转身、进退与反向机位成立，不把俯图视作实体机位。'),
('yuhang_after/hall','证据不足','战后保留大门与梯脚通道。倒凳最高 0.285，东侧中心线至外包络最近 0.491，扣 0.340 仍余 0.151。','保留 x=3.400 进厅，不跨倒凳抄近路。战后独立查机位与静姿。柜内仍须按 B 验证，不能拿常态柜台结论代签。'),
('yuhang_after/loft','通过','战后另开工程复测 20 级、高差 3.600，栏间抽样下限 1.432。实机战后上口至大堂能切换。','另验廊口、平台和回望大堂视线。梯脚及转角沿 C 给定落点，未测下梯时序与打斗。')]
locks=J(W/'local_locks.json')
proof=J(W/'game_proof.json')
photos=J(W/'views.json')
keys=['yuhang','yuhang_after']
assert len(tables)==13 and sum(t[1]=='通过' for t in tables)==9
info={k:{'file':resolve(M/(k+'_689.blend')),'project':sha(M/(k+'_689.blend')),'layout':sha(M/(k+'_layout.json'))}for k in keys}
assert info['yuhang']['project']=='b4f56c62afc1c1839a499725d08a38130f2cba699ddaea5a4fd71ca780588586'
assert info['yuhang_after']['project']=='74caaa8bf613a6eca4ad3469dcd47634d7d7faef2692738d4741e9aa5ca0a828'
write('verdict.json',dict(revision='m43',worker_id='geometry',scope='第2项和第6项。院内截至入口，不签右前路口和动态。',sources=info,tables={key:{'2':'通过','6':s,'basis2':x,'basis6':y}for key,s,x,y in tables}))
files=set()
def add(p,expected=None):
 if expected is not None:assert sha(p)==expected,(p,expected,sha(p))
 assert p.is_file(),p
 files.add(p)
for p in W.rglob('*'):
 if p.is_file() and p.name not in ['evidence.json','independent.md'] and p.suffix.lower() in ('.log','.png','.jpg','.json','.py','.ps1','.bmp'):add(p)
for rel in ['AGENTS.md','CONVENTIONS.md','.agents/skills/ai-videos-pipeline/SKILL.md','tools/schemas/environment-spaces.schema.json','tools/schemas/drama-assets.schema.json','tools/schemas/scene-assets.schema.json','tools/environment_review.py']:add(repo/rel)
for p in [A/'prompt.md',D/'README.md',D/'workflow.json',B.parent.parent/'环境资产并行制作_场景清单与会话模板.md',OLD/'selection.json',OLD/'variants.json',OLD/'v2/acceptance.json',OLD/'yuhang_daylight.json',OLD/'yuhang_689.blend',OLD/'yuhang_layout.json']:add(p)
add(repo/'Pal98/_capture/pal_rec.exe',proof['game']);add(cp/'events.tsv',proof['log'])
for i,h in proof['supplement'].items():add(cp/f'before{i}.rpg',h)
for t in proof['grids'].values():add(repo/t['ck'],t['sha'])
for t in locks.values():
 for ref in t['refs']:add(repo/ref['path'],ref['expected'])
for rows in photos['reviewSet'].values():
 for v in rows:add(repo/v['path'],v['sha'])
for t in photos['seenRenders'].values():add(repo/t['file'],t['sha']);add(repo/t['metadata'])
for n in ('walk','scout690','pole','body691','paths729','actors692','through','motion729','gallery694','travel698','cabinet699','entryTurn701','still729'):
 p=B/(n+'.py')
 if p.is_file():add(p)
for p in list(M.glob('*.blend'))+list(M.glob('yuhang*views.json')):add(p)
for k in keys:
 for suffix in ('layout','daylight','sweep729','through','camera_clearance','gallery','joinery_first','court729','blocking_sickbed','anchors','fabric','envelopes'):
  add(M/(k+'_'+suffix+'.json'))
 for p in M.glob(k+'_actor_*.json'):add(p)
out=[dict(path=resolve(p),size=p.stat().st_size,sha256=sha(p))for p in sorted(files)]
write('evidence.json',dict(root='C:/workspace/micro-drama-platform',revision='m43',worker_id='geometry',files=out))
finger=sha(W/'evidence.json')
print('EVIDENCE',len(out),finger,flush=True)
matrix='\n'.join(f'| {n} | 通过 | {d} | {s} | {v} |'for n,s,d,v in tables)
headers='\n'.join(f"- {k} 工程 {d['project']}，布局 {d['layout']}。"for k,d in info.items())
report=f"""---
status: complete
verdict: PARTIAL
worker_id: geometry
role: validator
stage: 2
level: environment
work_unit_id: room729
blockers: ["yuhang/hall#6", "yuhang_after/hall#6", "yuhang/bed#6", "yuhang/store#6"]
confidence: high
---

# 余杭客栈 m43 空间结构和基础拍摄独立审查

第 2 项按院内至入口的测量边界通过 13 表。第 6 项通过 9 表，4 表证据不足。右前路口已确认要改，院外路网不在本签范围内。入口受改动时须重开院落第 2、6 项及相邻受影响机位。不能据本件认定整包通过。只审静态几何和基准机位，保留环境让观众认出白巾、房门、木廊和梯脚属于一个家的必要联系。未审表演、剧情效果、美术、光照、发布或其他六项。

## 冻结版本

{headers}
- 证据清单 W/evidence.json 共 {len(out)} 项，SHA-256 为 {finger}。按仓库相对路径寻址，含两版依赖、实机种子与逐帧、审查脚本、定装与实测。清单不递归签自身及此报告。W/verdict.json 为便于逐表读回的独立意见。
- B 为 {resolve(B)}，W 为 B/geometry729，M 为 B/m43。每行适用该表所属工程的项目、布局和同版 daylight 指纹。下文 k 为 yuhang 或 yuhang_after。审查人为 geometry。所有三维值用米，两轴为 Blender 世界 XY，未写 Z 的落地位置在底层。数值四舍五入，原值以记录为准。

## 逐表结果

| 空间与实例 | 第 2 项 | 结构、尺度与复测 | 第 6 项 | 机位、限制及补验 |
|---|---|---|---|---|
{matrix}

## 复玩与实测边界

用 B/walk.py、scout690.py、pole.py 调整工作目录后的私有副本启动原版，沿原始检查点的临时副本操作。W/game_proof.json 记录 11 份格网、33 条运行记录和 296 帧。W/game/walkable_*.json 与 W/game/各路线/walk.json 可回看格点和对应画面。门前局部 175 格、大堂 470、回廊 109、西舍 195、中房 147、卧房 132、柴房 129、病榻房 138、厨房 188、战后大堂 447、战后回廊 109。院外只取门前范围，卧房未走南出口，柴房格网避开机关，另跑 storeTop 第 04 至 06 帧，(66,20) 经 (59,18) 到卧房 (60,−24)。lowerAdjacent 与 annexAdjacent 只证明邻接区。实机格点不作米制换算。

hall1 东端偏到 u147，hall2 和 hallEast4 复走到 u149。战后取 ch23/events.tsv 战斗结束后的 before406 与 before409，初次 afterStairA、B 偏格，换 before408、412 在 afterStairC、D 核到楼上 (121,49) 接楼下 (131,52)。南端剧情切换另以 before419 的 afterExit 门外画面佐证，不判作实体封路。保留偏离过程，未把失败走法计为成功。

独立后台 Blender 5.2.3 以三线程顺序开 m38 常态、m43 常态和战后原工程。首轮数组哈希失败，复测见 W/blender2.log 及 W/read_geometry.py。无另存或新渲染。各工程公制比例 1，36,934 对象、141 相机，卧房和柴房另核模块。W/m43_{{k}}_base.json、mesh.json 保存注册点和几何签名。BVH 只截取 x −16.7 至 16.9、y −30 至 7.5、z −0.45 至 13 的客栈范围。W/m43_{{k}}_cross.json 以 7 深度及 14 高度检查门洞并验 7 个头顶点。表内采用实际采样较窄值，西舍和中房在门饰处仅 0.904，窄深度中心剖面 1.206 不可当全口放行宽度。两个方向都能放下等身静姿。

## 可复查的限制和修复方法

### A　鞋尖和支撑

W/m43_{{k}}_poses.json、W/{{k}}_audit.json 和 W/restrictions.json 记录独立姿态。按身高 1.77、肩宽 0.55 的原型，每态另取 2,554 个未抬足静姿，4 处接触，无整脚悬空。well[326] 在 (3.400,−15.358) 蹭街砖，hall[149] 碰首级，lower[103] 碰 0.044 门槛，bed[5] 碰 0.038 门槛。对照 M 中 inn[2495]、hall[225]、lower[116]、bed[8] 的邻近有效姿态，后两者分别留 0.046 和 0.040 的抬足量。规避失败站点，邻近姿态不等于原点修复。独立 23 处各验 36 方位共 828 姿无接触。另核 M 每态 21 条通道、含分支和病榻的 10,403 组既有走位记录，未记穿碰和失托。两套样本条件不同，不相加、不推导任意步幅无碰。

### B　柜面与战后变化

W/m43_{{k}}_poses.json 的端盘测试各 488 姿。柜沿 (−5.091,−9.651) 原地转向 36 姿有 15 姿碰台沿或果物，改在砖道 (−10.501,−8.550) 或厅内 (3.400,−8.531) 各 36 方位均清。算盘定位 (−2.880,−10.612) 直接放人碰罐。两版各补柜内偏侧站位及朝向，量算盘、账本的肩手距离并验袖、手臂、台沿、罐体和足底，仍不通则挪罐或调整台面重测。未证明柜台全域不可达。W/instance_difference.json 记 21 个几何对象差异，倒凳 11 件外包络 x 1.621 至 2.909，y −8.001 至 −7.146，z 0 至 0.285。变景机位及障碍独立复查，不把打斗路径列入结论。

### C　楼梯和门口

每级进深 0.340、高 0.180，离踏面 0.790 的栏间最窄采样 1.432，头顶最小 4.405。320 足底探点和正反 40 静姿成立。另测 5 处各 36 方向，梯脚 (−1.285,−2.835,0) 有 29 姿碰踏鼻，改用 (−1.124,−2.826,0) 全清。楼上 (−8.454,−2.835,3.600) 和转角 (−9.204,−2.835,3.600) 可落脚。M/{{k}}_gallery.json 复核 1,230 姿，包括 893 廊道、28 西舍、28 中房、29 卧房和 252 分脚踏步。楼梯双朝向记录均由低至高排列，不证明真实下行动作。M/{{k}}_sweep729.json 的西舍两扇、一楼厢房一扇、附房两扇每扇 49 点，另 12 屉每屉 37 点，共 689 点，无碰。只签被列部件及所列区间，未验多人或多屉同时操作。

### D　暗板和卧房

W/m43_yuhang_hatch.json 为临时变换后复位的常态试验。暗板在 0° 和中间 44° 不可置入通过姿，开到 −88° 两个截面可容身。z 3.411、3.495 的框口 0.900×1.000，靠上层板实测宽约 0.892。通过姿的足底位于洞内，不能当落地。柴堆 (7.570,4.916,1.3275) 与上口 (7.779,4.249,3.600) 各 24 支点成立，靠边踏点 x 9.350、9.095、8.440 部分失托。向内收脚，补各级有效脚掌覆盖、板边五金全程离散极限及两端停位。M/yuhang_joinery_first.json 仅覆盖卧房三屉 0 至 0.250 的 201 组位置。另列南门和窗扇可动范围并避开桌、床和门框。固定件应注明锁定状态。连续攀爬、翻身、抓握和打斗留给下游，无须借动作视频证明环境几何。

### E　继承范围

W/local_locks.json 对照 m38/v2/acceptance.json 和原审查回执、证据及旧工程依赖，逐项验哈希。westfinal06、sickbedfinal06 的 2 和 6，以及 bedfinal16、storefinal14 的 2 保留原限域。四处布局锚点、材质条目、视图、走位几何和相机记录可比。早期部分脚本指纹不同，m38 到 m43 复核当前轨迹及原型。卧房、柴房、病榻房的主路径邻近未检到新增几何。西舍宽包围盒覆盖盆、灯等变化，不能凭旧文件整体相同放行，另以新版站姿、廊口和实测补验。仅上述六格可沿用，其他结论取自新版实测。病榻旧登记邻接问题另交第 7、8 项维护，本审查未改登记。

### F　基准机位和定装

W/views.json 中 65 张独立图片以 m38/selection.json 和 variants.json 为底，院落换 inn8 的 front、reverse、plan、side 与 inn9 的 wide，变景换 hallAfter4 的 plan、loftAfter4 的 plan、side、wide。W/review_0 至 4.jpg 为核图索引，晚到的 loftAfter4/side.png 另开原图补核。W/proof_view_index.json、proof_views_0 和 1.jpg 核 15 张同版常态实渲及其工程、程序和图片指纹。中房和两张变景表未据此认定有同版实渲，机位用独立几何核查。

W/m43_{{k}}_cameras.json 各表核对 5 个基准视图，52 个透视中心各 45 条近场探线，0.5 内无近挡，机身以半径 0.160 测，常态最近实体透视侧位距离 0.220，战后 0.412。另用 36 毫米画幅、16 比 9 测 18 毫米广角和反向、35 毫米中景及 50 毫米近景，检查目标包围框取样可见性。俯图仅为正交剖视，一楼厢房和附房俯图虚拟中心穿梁，额外 bed_latch 余量 0.101 不可作实体机身。M/{{k}}_camera_clearance.json 每态 69 路各 3 高度，207 组中最小剩余 0.1214，见 W/{{k}}_m43Proof.json。可见性不代替镜头构图和现场器材复核。未绑定任何剧情镜头。 

四项仓库只读检查的回执保存在 W 下同名日志，未代改其他会话的既有事项。后续取新版时核对变化物、路口、邻接和其遮挡范围，只重开受影响的条目。
"""
for p in (W/'independent.md',A/'output.md'):p.write_text(report,'utf8',newline='\n')
assert sha(W/'independent.md')==sha(A/'output.md')
print('REPORT',sha(A/'output.md'),'VERDICT',sha(W/'verdict.json'),flush=True)

