"""m46 静态独立审查定案。原样保留上轮和现有工程。"""
from source46 import *
keys=['yuhang','yuhang_after'];fg=set()
def add(p,expected=None):
 assert p.is_file(),p
 if expected:assert sha(p)==expected,p
 fg.add(p)
def recorded(d):add(repo/d['path'],d['sha256'])
for p in [G/'evidence.json',G/'independent.md',G/'verdict.json',G/'views.json',G/'local_locks.json',A/'prompt.md',repo/'AGENTS.md',repo/'CONVENTIONS.md',D/'README.md',D/'workflow.json',B.parent.parent/'环境资产并行制作_场景清单与会话模板.md',repo/'.agents/skills/ai-videos-pipeline/SKILL.md',T/'selection.json',T/'variants.json',T/'photo729.json']:add(p)
assert sha(G/'evidence.json')=='fc1a2d2c4fbdfece6a9f8648191cc86394fbd0162571a9564b40b848edb82d96'and sha(G/'independent.md')=='14dd04b6b1782e1563537862a458d9ae8819938eb78ab2c812c13a9f1ca670e2'
old={v['path']:v['sha256']for v in J(G/'evidence.json')['files']}
game=J(W/'source_game.json')
for q in ('engine','seed','grid'):recorded(game[q])
photos=J(W/'source_photos.json')
for r in photos['photos'].values():recorded(r)
for d in photos['renders'].values():recorded(d['file']);recorded(d['record'])
assert len(photos['photos'])==65 and len(photos['same'])==58 and len(photos['renders'])==15
east=B/'729/east';sourceGame=J(east/'source.json');add(east/'source.json')
for tag in ('101','102','103'):
 p=east/'game'/('south'+tag)/'walk.json';add(p,sourceGame['walks'][tag]);assert any(t['u']==int(tag)and t['v']>=51 for t in J(p))
for n in ['walk','pole','scout690','corner729','actors692','body691','paths729','pathsFine729','pathsCorner729','desk729','through','travel698','motion729','gallery694','cabinet699','entryTurn701','still729','handhold698','bridge698','door695','hatch693','fitThrough698','ascend698','detailcheck','clearance','counter694','deskReach729','furnitureCheck699','yard729proof','streets729']:add(B/(n+'.py'))
sources={};archive={}
for k in keys:
 x=J(T/(k+'_daylight.json'));add(T/(k+'_689.blend'),x['project']);add(B/'m44'/(k+'_689.blend'),x['original']);add(T/(k+'_layout.json'),x['desk']);add(B/'corner729.py',x['program']);add(east/'source.json',x['originalWalk'])
 for n,v in x['packs'].items():add(T/n,v);add(M/n,v)
 sources[k]=dict(file=ref(T/(k+'_689.blend')),project=x['project'],layout=x['desk'])
 for n in ('base','mesh','cross','cameras'):
  p=G/f'm43_{k}_{n}.json';add(p,old[ref(p)])
 for n in ('689.blend','layout.json','daylight.json','camera_clearance.json'):
  p=M/(k+'_'+n);add(p,old[ref(p)])
 for p in T.glob(k+'_actor_*.json'):
  add(p);add(M/p.name,old[ref(M/p.name)])
 for p in T.glob(k+'*views.json'):add(p)
 for n in ('blocking_sickbed','through','camera_clearance','sweep729','gallery','joinery_first','details','leaves','desk729','desk729_pending_4afa5b08','counter','daylight','state','slot','court729','anchors','measure'):add(T/(k+'_'+n+'.json'))
 add(M/(k+'_blocking_sickbed.json'),old[ref(M/(k+'_blocking_sickbed.json'))])
 a=J(W/(k+'_accept46.json'));v=J(W/(k+'_optics46.json'));rd=J(W/(k+'_road46.json'))
 assert a['project']==v['project']==x['project'] and not v['invalid']and all(t['count']==4 for t in v['rig'].values())
 assert all(q['confirmedMesh']for q in a['desk']['reach'].values())and all(t['basePart']and t['baseSole']for t in a['actors'].values())
 assert all(not rd[r][h]['issues']for r in ('south','east')for h in ('walk','turn'))
 assert len(a['camera']['new'])==2 and a['camera']['lines']==71
for n in ('aperture_first','ascent_first','clearance','westrow_v1','grip_v2','tie_v1'):add(T/('yuhang_'+n+'.json'))
for p in (T/'traces729').glob('*.json'):add(p)
for e in (T/'checks729').glob('*.json'):
 if not e.name.startswith(('ascend698_','deskReach729_','counter694_','cabinet699_','door695_','handhold698_','bridge698_','furnitureCheck699_','travel698_','motion729_','fitThrough698_','hatch693_','pathsFine729_','pathsCorner729_','gallery694_','through_','detailcheck.','clearance.','streets729_','still729_','yard729proof_')):continue
 if 'yuhang_after' in e.name and e.name.startswith(('ascend698_','handhold698_','bridge698_','furnitureCheck699_','fitThrough698_')):continue
 u=J(e)
 for n,digest in u['source'].items():add((B if n.endswith('.py')else T)/n,digest)
 add(e);q=e.parent/u['log'];add(q,u['digest']);archive[e.name]=doc(q)
sa=J(W/'yuhang_aperture46.json')
assert len(sa['yuhang_tie_v1']['traces'])==3 and all(not t['hits']and t['low']>=8 for t in sa['yuhang_tie_v1']['traces'].values())
assert not sa['hand']['hits']and not sa['hand']['plateHits']and not sa['hand']['failed']and not sa['joinery']['clashes'] and all(not q[2]for q in sa['joinery']['hits'])
assert all(not h['hits'] for h in sa['stack']['runs'])and not sa['stack']['overlap']and all(not t[1]for t in sa['joinery']['draws'])
table=[
('yuhang/inn','重开复测，客栈门口净宽 2.005、高 2.467，南篱口宽 2.699，东口宽 2.274。两路至横街和东石道落点见 A。','重开复测，绕井走 x≈9.95，避开 x≈10.33 根须。东南和东路均有双向站姿及机位。院落正向、侧向、广角换机位，见 A、B。'),
('yuhang/hall','沿用内厅，新增东角构件复验。门内至梯脚、柜后仍通，柜西窄点 0.7895。','补证复测，柜后偏西可近账册和算盘。禁占瓮位，端盘提前转身，见 C。'),
('yuhang/loft','沿用。全梯 20 级，高差 3.600，栏间最窄采样 1.432，扶栏、落点与梯身未变。','沿用并核门扇。上口 (−8.454,−2.835,3.6) 可用，卧房前廊只按门全开验证，见 D。'),
('yuhang/west','沿用，门饰处 0.904×2.234，门侧与主站位周边网格不变。','沿用，177 姿、廊口 28 姿和双扇极限重核。无多人同时通过结论。'),
('yuhang/middle','沿用，保守净口 0.904×2.234，接楼上木廊。','沿用，室内 171 姿、廊口 28 姿和正反机位复查。'),
('yuhang/bed','沿用，卧房入口 1.304×2.202，柜间 1.076。暗板与下层落点复核。','补证复测，南门、窗扇、抽屉、白巾、柜前与上口衔接可用，按 D、E 限制。'),
('yuhang/store','沿用，门口 1.068×2.143。六级柴堆接上层暗板，位置一致。','补证复测，脚掌核心、竖杆、板边及上下站点有静态证据。脚跟有悬边，禁止把直斜路径用于交接，见 E。'),
('yuhang/sickbed','沿用，门口 1.028×2.234，在下层进入，未改接廊方向。','沿用，床侧转身、门口和机位重核。旧登记的跨层边不作几何依据。'),
('yuhang/kitchen','沿用，砖道口 1.265×2.344，内口 0.794×2.234。','端盘和转向沿用，重开正面机位。最近为扇挺.037，半径 0.160 机身只余 0.04062，避开大支架。'),
('yuhang/lower','沿用，门口 0.929×2.234，新增影视空间的实机依据仍限相邻区。','沿用，95° 单扇和柜屉可在各自区间内用。跨槛留抬足量，正交俯图只定位。'),
('yuhang/annex','沿用，门口 1.047×2.234，新增影视空间的实机依据仍限相邻区。','沿用，双扇 92°、柜屉、入口与反向机位复验，正交俯图只定位。'),
('yuhang_after/hall','沿用战后室内并核东角。倒凳外缘至东侧路线最短 0.491，沿 x=3.400 进入，不跨凳。','补证复测，战后独立柜台、站位和反向机身证据齐备，按 C 操作。'),
('yuhang_after/loft','沿用战后梯身、楼层与平台。实测门口和 20 级踏点与原版签署范围一致。','沿用并核替换侧图和广角图。战后实测相机参数、各视场采样未变。保留梯脚与卧房门全开的限制。')]
assert len(table)==13 and set(n for n,d,e in table)==set(J(G/'verdict.json')['tables'])
save('verdict.json',dict(worker_id='geometry',revision='m46',scope='仅第2、6项，静态使用条件见报告。',sources=sources,tables={n:{'2':'通过','6':'通过','basis2':d,'basis6':e}for n,d,e in table}))
for p in W.rglob('*'):
 if p.is_file() and p.name not in ('evidence.json','independent.md')and p.suffix in ('.py','.log','.json','.jpg','.png'):add(p)
manifest=[dict(**doc(p),size=p.stat().st_size)for p in sorted(fg)]
save('evidence.json',dict(root='C:/workspace/micro-drama-platform',revision='m46',worker_id='geometry',files=manifest))
proof=sha(W/'evidence.json')
print('EVIDENCE',len(manifest),proof,flush=True)
body='\n'.join(f'| {n} | 通过 | {d} | 通过 | {e} |'for n,d,e in table)
hdr='\n'.join(f"- {k} 工程 {v['project']}，布局 {v['layout']}。"for k,v in sources.items())
report=f"""---
status: complete
verdict: PASS
worker_id: geometry
role: validator
stage: 2
level: environment
work_unit_id: room729
blockers: []
confidence: high
---

# 余杭客栈 m46 空间结构与基础拍摄增量定案

常态 11 表、战后 2 表的第 2 项和第 6 项均通过，合计 26 格。仅限以下坐标、开度和姿态。卧房与柴房按常态审查。战后验收限大堂与回廊。白巾、房门、木廊、梯脚到门外水井的空间联系仍成立。未签其他六项、整包、表演、安全承重或镜头绑定。

{hdr}

B 为 {ref(B)}，T 为 B/m46，G 为 B/geometry729，W 为 G/return46。证据清单 W/evidence.json 共 {len(manifest)} 项，SHA-256 为 {proof}。清单逐文件记录路径、长度和哈希，排除自身与报告。逐表数据见 W/verdict.json。G/independent.md 和 G/evidence.json 的冻结指纹已复核。以下 k 代表对应工程名。尺寸是 Blender 米制，格点只用于原版相对路径。

| 表 | 第 2 项 | 结构、尺寸和沿用范围 | 第 6 项 | 拍摄条件和复测 |
|---|---|---|---|---|
{body}

## 版本核对与证据边界

独立用 Blender 5.2.3 LTS 后台三线程依次打开两份工程，禁用自动脚本，不保存、不另渲染。重建常态与战后世界空间三角网分别为 7,558,476 和 7,558,412 个三角形，范围 x −16.7 至 22.6、y −44 至 7.5、z −0.65 至 13。两工程各 37,103 个场景对象，长度比例 1，卧房与柴房打包模块指纹未变。T 的 daylight 和布局、两份 m44 输入、源脚本、旧工程和送审回执分别对号，审查基准仍为 m43。见 W/blender46.log、m46_{{k}}_base.json、mesh.json、cross.json、{{k}}_delta46.json。

局部比较使用同一截取范围和对象矩阵、求值顶点、三角索引指纹，校正重命名。两态西舍、中房、卧房、柴房、暗口、病榻、厢房、附房、后厨、楼梯、回廊和柜台没有新增或消失的几何签名。大堂大包围盒含变动的庭前草、东墙脚地坪与东角压脚石。新增两件在 x≥12.336，复测内厅、柜台和大门均通。院落搭布外包络有变，锚点未移。各表门口按 7 片 14 个高度复核，十个截面过人宽高和楼梯落点与前版相符。原梯脚不得贴踏鼻原地转身，选 (−1.124,−2.826,0)。原先卧房与一楼厢房跨槛需抬足的限制保留。

两态 T/{{k}}_actor_inn.json 均核为 pathsFine729 现行结果。先前版本在根须.012 有 5 处左靴碰撞，已保留反例。每态原 10,403 姿和鞋底记录均能在当前版对齐，新增 1,822 姿，总计 12,225，含院落 4,384。T/{{k}}_through.json 的 21 组、gallery 的 1,230 组、sweep729 的 5 扇和 12 屉共 689 个独立开合样本均无报告碰撞。不同数据集有重叠，未累加为动作次数。逐态见 W/{{k}}_accept46.json。旧报告中未改位置的使用限制继续有效。

## A　两条出口、支撑和障碍

重新用 walk.py、scout690.py 私有副本和 before370 临时存档复玩，原始存档与记录器 SHA 均已核。W/source_game.json 与 game 下原始帧记录 732 个可达格、54 个阻挡格、4 个切场触发。{len(game['runs'])} 条记录共 {sum(len(t['trace'])for t in game['runs'].values())} 帧，6 条按键和逐站状态完全吻合并回到 (95,17)。east、east2 分别到 (119,18)、(117,19)，gate1、gate2、approach 穿过南篱，far103 第 15 帧到 (103,51)，第 30 帧回客栈。south 首次回程偏格，far101、far102 在 42 附近出现偏格，未计作独立成功。另验 B/729/east/source.json 三份送审路线的哈希和 51 格记录。只由实机确认相对开口方向。街道铺装、横街尺度和转角均属影视空间。

独立沿门前 (3.4,−13.65) 起步，另选相近控制点，以不大于 0.089 的间隔双向放置身高 1.77、肩宽 0.55 的衣靴替身，转向比原样本偏 5°。每态南路 429 点 858 姿和 468 转姿，东路 184 点 368 姿和 216 转姿，无身体穿碰。W/m46_{{k}}_routes.json、{{k}}_road46.json 和 {{k}}_feet46.json 可查。

- 南路沿井东、篱口 (10.95,−26.58) 至 (10.95,−39.471) 向西至 (6.41,−39.471)。全线最窄抽样 1.216，位于 (9.957,−19.809) 离地 0.114 的桶箍与根须之间。南篱口净高 4.122，全线最低 2.647。旧路径向东偏到约 10.33 会踩树根。保持井旁约 9.95 的路线。
- 东路沿 (13.69,−16.03) 至 (18.348,−16.03)。最窄 2.274 在两侧扎箍，最低头顶 4.844。未外推至布景边界以外。
- 单足探点最大高差约 57 毫米。离差超过 43 毫米的南路 240 姿、东路 248 姿，低点都落在庭前灰缝或南口路芯。双足共 24 探点，低点以外分别最少 19、20 点，两脚最高支撑差分别至多 3.27、7.10 毫米。未发现整脚悬空，不能把缝底高度当成整块地面落差。

## B　机位和视场

W/source_photos.json 核选图 65 张，58 张指纹不变，另查院落 5 张及战后廊侧图、广角图。W/contact_0 至 3.jpg 复查替换照片和已有 15 张同版勘景，包括街口正反方向。广角改低后提桶和井栏可辨。南巷树阴重，转身和站位依据净空实测，未签亮度或材质。

W/m46_{{k}}_cameras.json 与 W/{{k}}_optics46.json 检查 65 个登记位的平移、轴线和焦距或正交跨度。52 个透视位各 45 条近场射线，无 0.5 内近挡。常态院落 front、side、wide 和后厨 front 四机变动，其余原始相机几何不变，战后无机位改动。院落 reverse 和 plan 视场随外景变动，均已重测。广角中心至主枝.030 为 0.531。俯图是定位剖视，仍禁用虚拟穿梁位置和 bed_latch 辅助位作实体机身。

每态另测 23 个站点的 18 毫米广角与反向、35 毫米中景、50 毫米近景，包括两个路口、两端、井边和南转角。T/{{k}}_camera_clearance.json 的 13 个来源指纹与当前结果对应，71 段各 3 个高度均清，半径 0.160 后最小余量 0.1214。新南路最小余量 0.19789，东路 0.94078。旧 69 段只有门前至井两侧、井东经晾衣架回门两段的最小余量变动。仅签小型机身及离散视线。

## C　常态与战后柜台

两态各查 T/{{k}}_desk729.json、counter.json 和 actor_hall.json，复算指尖至投点、肩至投点距离并查对应网格包围盒。柜后沿第 605 姿 (−3.599,−10.660) 进入。柜西 117 剖样最窄处在方木斗与柜身间。另验 132 个走位索引、24 转向、24 个账册探手和 6 机位 12 目标。deskReach729 的两组各 37 姿，每足 12 点，均无环境碰撞。账册末位 (−3.646,−10.551) 朝 94°，手离旧册 4.848 毫米，肩至落点 0.637。算盘末位 (−3.506,−10.528) 朝 74°，手离珠 17.209 毫米，肩至落点 0.656。左肩后转 26°、外展 17.5°，跨过 84° 阈值时相邻样本角度有跳变，不能直接插值。

(-2.880,−10.612) 放人 36 方向均碰瓮，旧垂臂探手不可用。(-5.091,−9.651) 端盘 36 姿有 15 姿碰台沿或果物。端盘在 (−10.501,−8.550) 或 (3.400,−8.531) 转向，各 36 姿均清。未签拨珠、翻页、端盘同时探手。

## D　卧房门、窗和柜前

见 W/yuhang_aperture46.json 与 T 的 yuhang_leaves、details、westrow_v1、joinery_first。双扇 0 至 ±172° 共 173 挡无非铰链接触。全开 297 条剖面最窄 1.00883，90° 时 0.537 小于替身肩宽，先开足再过人。四窗各 157 挡，0 至 78° 无非五金碰撞。另有 81°、84° 稀疏抽样，本签限密测区间。实体三屉按 joinery_first 的 201 组 0 至 0.250 行程复核，westrow 的屉面检查仅作补充。57 毫米掌部包络最小余量 0.094。柜前 183 姿无穿碰，早期每脚单点射线有 3 姿落空，按 tie_v1 的每脚 12 点复查，任一足至少 10 个有效支点。

## E　柴堆、机关与跨层交接

W/m46_yuhang_hatch.json、W/yuhang_aperture46.json 与 T/yuhang_ 下列同前缀证据逐一核对。旧三角度检查复开。aperture_first 的板扇 0 至 88° 再归零，半度采 353 姿，无碰撞。ascent_first 沿 y=4.916，从 (9.668,4.916,0.013) 至 (7.570,4.916,1.3275)。六级双脚核心每足均为 18/18，x=9.350、9.095、8.440 的全足分别 21、18、21 点有托，缺少后跟边缘。左右先行各 1,981 姿无碰，离地接入的 260 姿仅测体积。

grip_v2 的 291 姿包含转向 65、扶杆 49、托板 177。实测左手 226、右手 177，手部间距约 2 毫米，离散逆解通过，无报告碰撞。直接向楼面斜穿 340 姿中有 105 姿衣摆或靴碰板，禁用。改走 aperture_first 第二条，脚底参考点先到世界 z≈3.728，再横移到 (7.779,4.249)，落至 z≈3.603。436 姿无碰，上靴口以上抽检最近约 0.078。离地阶段无支点，未签抓握强度、攀爬时序或负重。

tie_v1 的 6 份来源逐项对齐。柴房走位 161 到首踏 158 姿，上口至卧房走位 313 共 339 姿，柜前 183 姿，均无碰。每脚 12 点的有效下限依次 10、8、10，上层路径有 270 条射线落空，不把局部板缝计为整脚失托。握杆、托盖与穿口只确认相接的静态姿态及边界。连续动作、打斗和真实表演交下游。

## 跨版重开

本轮止于 m46。下一版若改路面、树根、植被或远景，重开院落第 2、6 项，复查井东、篱口、两路终点、门槛、转身与接缝，核同版两态院落走位和机身来源，复查面向庭院的大堂、回廊等相邻机位。纯材质改变另交第 4、5 项。室内沿用需确认求值网格、锚点、控制件、打包模块、入口脚点、机位及遮挡无受影响变化。未自动把本结论转签下一版。

工作区和工程只读，未改登记或用户存档。仓库四项检查退出码均为 0，其他会话历史提示保留。证据清单含运行日志与对应检查输入。
"""
for q in (W/'independent.md',A/'output.md'):q.write_text(report,'utf8',newline='\n')
assert sha(W/'independent.md')==sha(A/'output.md')
print('REPORT',sha(A/'output.md'),'VERDICT',sha(W/'verdict.json'),flush=True)

