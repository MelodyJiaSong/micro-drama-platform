from pathlib import Path
from hashlib import sha256
import json, math, sys
root=Path(__file__).resolve().parent.parent.parent.relative_to(Path.cwd())
def get(p):return json.loads(p.read_bytes())
def put(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def sha(p):
 with p.open('rb')as f:return __import__('hashlib').file_digest(f,'sha256').hexdigest()
def one(folder):
 after=folder=='buried01'
 who='tomb_after'if after else'tomb'
 d=root/'review'/folder
 kitPath=root/'kits'/'v2'/(who+'_tomb.json')
 kit=get(kitPath)
 camera=kit['cameras']['tomb'];pose='funeral_tomb'if after else'tomb'
 checks=get(d/'checks.json')
 reg=get(d/'registry_read.json')
 dl=get(d/'download.json')
 pg=get(d/'page.json')
 models=get(d/'fileview.json')
 eng=get(d/'blender_read.json')
 geo=get(d/'geometry.json')
 ticket=get(d/'ticket.json')
 technical=get(Path(kit['technical']['path']))
 ev=get(Path(kit['measurements']['evaluation']['path']))['tomb']
 ps=kit['project']['sha256']
 assert who==kit['instance']==reg['env']['instance']==eng['scene']==geo['scene']
 assert eng['sha256']==ps==technical['project']==dl['downloads']['project'][3]
 assert dl['downloads']['layout'][3]==kit['layout']['sha256']
 assert len(checks['inputs'])==19 and all(j['ok']for j in checks['inputs']+list(checks['lod'].values()))
 assert not eng['libraries'] and not eng['dependencies'] and len(eng['images'])==32 and all(a[2]for a in eng['images'])
 assert dl['camera']==pg['cam'][0]==camera['url'] and len(pg['preview'])==5 and all(q[-1]for q in pg['preview'].values())
 assert len(models)==7 and all(q['same']for q in models.values())
 assert not any(pg['testPaths'].values())
 assert all(v['delta']<.00002 for v in eng['anchors'].values())
 assert all(not v[1] for v in geo['floor'].values())
 assert all(not any(not s.startswith('叶片')for s in objs)for objs in geo['block'].values())
 assert len(geo['cast'])==46
 assert all(abs(c-b)<.00001 for k,p in enumerate(technical['cast']['people'])for c,b in zip(geo['cast']['头部.0'+str(22+k)]['center'],p['joints']['头部']))
 assert len(ev['graveOrigins'])==(8 if after else 1)
 for k,(u,v,x,y) in enumerate(ev['graveOrigins']):
  pt=eng['anchors']['新冢'+str(k)if k else '旧墓覆土']['pos']
  assert math.dist(pt[:2],[x,y])<.00002
 extra=checks['validated']['extra']
 assert all(v>-15 for u,v in extra)
 assert sha(kitPath)==checks['kitHash']
 for q in checks['inputs']:
  assert sha(Path(q['path']))==q['sha256']
 a=geo['stone']['碑心'][0][1]
 b=geo['stone']['墓碑阴文'][1][1]
 assert a>b and '树皮'in geo['stone']['墓碑阴文'][2]
 head=geo['camera']['front']
 nviews=[sum(1 for name,(x,y,z)in v['frame'].items()if name.startswith('新碑')and 0<x<1 and 0<y<1)for k,v in eng['cameras'].items()if k!='default']
 assert not after or nviews==[2,1,0,7,4]
 heading='安葬后 · 七座新冢'if after else'首访 · 仅灵月旧墓'
 route='路线一 19 落点、21 种画面，路线二 41 落点、42 种画面。近碑、石坪、林间新冢和崖缘见 route1/00000.png、00011.png、00016.png 及 route2/00009.png、00020.png、00022.png、00030.png。'if after else'路线一 17 落点、17 种画面，路线二 25 落点、28 种画面。碑丘、林缘、石坪与宫顶见 route1/00005.png、00007.png、00016.png 及 route2/00007.png、00020.png、00022.png。'
 viz='前、侧、反向定装都将七座新冢散在旧碑两侧，俯视也呈环绕状。工程的七座新冢全在旧墓以西，旧墓 x=1.00，新墓 x 从 −12.42 到 −0.83。正、反、侧、广、俯五机位内的新碑中心数依次为 2、1、0、7、4，侧向左边缘可见局部碑身。补充 mounds_plan.jpg 可见完整一旧七新。'if after else'一座低碑土冢在石坪以北，屏幕右侧可抵花丛和土崖。工程有通往宫后两侧的草径及朝南的碑。反打实渲可见铺石与宫墙，符合从石坪向宫后接近的实机关系。'
 viewissue='广角定装 wide.png 中，旧墓以外可辨八个新碑，碑心横像素约 210、638、666、845、871、1008、1090、1235，合计九墓。其余定装和工程为一旧七新。'if after else''
 scope='状态切换正确，实机与工程的旧一新七位置可逐座核对；正式多角度图未维持同一方位。' if after else '墓前宽碎石坪接草地，旧碑面向来路，墓后林缘与宫后通行关系成立。'
 mat=checks['inputs']
 def mean(target):return next(j['rgbMean'] for j in mat if j['path']==target)
 p1=mean(camera['views']['正向']['path']);p2=mean(camera['comparisons']['正向']['path'])
 tests='、'.join(kit['details'])
 support=sum(x[0]for x in geo['floor'].values())
 leaf='，'.join(f'{k} 有 {sum(z.values())} 处叶片命中'for k,z in geo['block'].items()if z) or '采样内无叶片命中'
 fronts=geo['camera']['front']
 deps=f'{who} / marsh01 / {ps[:12]} / 布局 {kit["layout"]["sha256"][:12]} / 版本与完整摘要见 checks.json'
 evbase=f'{kitPath.as_posix()}'
 steps=[('原著还原度',20,'图 20 的实走路线、墓群相对方位、与水月宫交界及推断标记','未通过' if after else'通过',f'baseline.md、observations.md、route1/walk.json、route2/walk.json、registry_read.json、{who}_evaluation.json、blender_read.json。{scope}', '定装俯视把原作西侧的七座新冢画到旧墓两侧，一座新墓还出现在旧墓右下。正式状态图偏离实机及登记方位。'if after else'无','保留实机坐标和墓群工程，按实际取景更新定装，逐座对照实机帧、俯视和全墓图。'if after else'锁定。墓址、路网或边界变化时重走并核实新投影。','PAL98 存档、实走、场景 20、布局、定装俯视、测绘'),
 ('空间结构与尺度',20,'墓前实距、人体比例、地坪、两侧回转口与连续承托','通过',f'blender_read.json 的 anchors、samples 及 geometry.json 的 floor、block。旧碑 0.434 × 0.114 × 0.526 m，两侧各有 4.08 m 宽草径基面。{support} 次地表采样未见空洞。','无','锁定。地形、入口、树位或碑冢尺度变化时重测往返净空和转身。','实测主工程、米制地形、碑冢、两侧回转草径'),
 ('家具和道具',10,'碑冢数量与状态、碑朝向、刻字实物及靠近空间','未通过',f'geometry.json 的 stone、blender_read.json 的 anchors、{tests}、正向、广角与实渲。碑前可站跪。','锚点登记“阴刻碑文”，字形与碑心却最小间隙约 1.5 mm，浮在碑外。'+viewissue,'对石面作实际凹刻或采用贴合凹刻效果，放大复量刻面和字形，核对视角下的高光和投影。'+('同时复数广角、俯视与七个新碑锚点。'if after else''),'碑心、墓碑阴文、覆土及状态图'),
 ('材质与光影',15,'同向定装与实渲的纹理尺度、石面反射、草土质感、明暗与色调','未通过',f'checks.json 图像统计、blender_read.json 的 surfaces、lights，正侧反向及广角原图与同名实渲。正向 RGB 均值 {p1} 与 {p2}，只作观察辅助。','定装是湿润暗青灰林地、斑驳石面和低矮苔草。实渲黄绿草地占据主要画面，旧碑像均匀亮面贴板，刻字调用深褐树皮。新旧土壤与地面缺少湿润过渡。'if after else'定装是湿润暗青灰林地、斑驳石面和低矮苔草。实渲黄绿草地与浅灰平整碑板反差明显，近看刻字调用深褐树皮，石面缺少定装的磨蚀与苔迹。','在相同镜位比较碑心纹理、凹刻阴影、石坪、草土、林下主光及暗部。用实渲核对光色，不对均值设阈值。','PBR 节点、灯光、定装五向与同机位实渲'),
 ('电影美术质量',15,'多角度构图和空间连续性、写实层次、树石与地表近看可信度','未通过',f'正、反、侧、广、俯五组对照，{tests}。机位和投影见 blender_read.json。','反向定装的背景是远林小径，同机位工程为整面宫墙和石坪。正、侧、广角实渲树干多处整圈横断和黑缝，近处碎石呈齐厚多边形薄片，无法衔接定装。','保留宫后空间关系，按同一空间校准反向与俯视，近看树干接缝、石块落地和碑边磨损，再逐角复核。','工程树、铺石、宫后墙、五机位、定装和细节'),
 ('基础拍摄可用性',10,'真人替身站、跪、静态转身、墓前接近、遮挡、正反与广景覆盖','通过',f'geometry.json 的 cast、camera、floor 及 block，{who}_technical.json 的 cast、turns、survey，practice_{who}_1152/{pose}_front.jpg。正向留出碑文，反向与广角均容纳两头。','无','锁定。改动机位、替身、碑位、地形及邻接树石时，复测各视线和包络。','46 件替身集合、实测机位、静态站转跪和通道'),
 ('环境资产完整性',5,'正式 schema、主视觉与五图、工程与布局、层级、版本、状态、证据与交接','通过','registry_read.json、checks.json、baseline.md、两次 walk.json。正式登记和清单一致。主图沿用正向，五图各自不同。LOD0–3 均核验实文件。','无','锁定。更新图组、主工程或衍生层级后比对登记、版本、来源和全部摘要。','Registry、SpatialCatalog、送审清单、主工程与 LOD、实机存档和路测'),
 ('页面及工程可用性',5,'管理页跳转、大窗、实例专属下载、后台打开、资源依赖及下载摘要','通过','download.json、page.json、fileview.json、blender_read.json。实测两个下载，5 张定装和 7 张测试图均按原件校验，工程贴图 32/32 已打包。','无','锁定现版。变更链接或替换工程、图片后重测跳转和下载。签核后另验机位页对照区是否显示。','8766 资产库、实例、机位、文件页及 Blender 5.2.3')]
 score=sum(v[1]for v in steps if v[3]=='通过')
 issues=[x[0]+'，'+x[5]for x in steps if x[3]=='未通过']
 items=[dict(status=st,evidence=ev+' 送审路径索引 '+evbase,issue=iss,retest=re,depends=deps+' / '+dep)for name,w,rule,st,ev,iss,re,dep in steps]
 put(d/'acceptance_v2.json',dict(instance=who,space='tomb',items=items))
 receipt=sha(d/'acceptance_v2.json')
 defs='\n'.join(f'|{i}. {name} {w}%|{rule}|{st}|{evidence}|{iss}|{re}|{dep}|'for i,(name,w,rule,st,evidence,iss,re,dep)in enumerate(steps,1))
 aview='hd01，反向为 hd02'if after else'hd01'
 principal=[t for t in eng['lights']if t[1]=='SUN' or t[0]=='墓前天光']
 visits=checks['validated']['positions']
 extras=len(extra)
 allsha='\n'.join(f'{q["sha256"]}  {q["path"]}'for q in checks['inputs'])
 measured=f"""Blender {eng['version']} 后台 -t 3，场景 {who}，{eng['objects']} 对象，米制 1，{eng['engine']}，外链和未打包路径均为空。
主工程 {ps}  {kit['project']['path']}
旧墓中心 (1, 38, −0.041)，上表面 z=0.471。碑锚点 (1, 37.277, 0.241)，碑尺寸 0.434 × 0.114 × 0.526 m。双草径中心 x=±14.05，宽 4.08 m。
碑心前表面 y={a:.6f}，字形后缘 y={b:.6f}，间隙约 {(a-b)*1000:.3f} mm。字材质 {geo['stone']['墓碑阴文'][2]}。
灯具 {principal}
场景实测锚点 {len(eng['anchors'])}，相对布局最大偏差 {max(q['delta']for q in eng['anchors'].values()):.8f} m。投影内新碑中心数 {nviews}。
站跪替身头部实测 {geo['cast']['头部.022']['center']}、{geo['cast']['头部.023']['center']}。5 向投影详见 geometry.json。
承托 [采样次数, 缺失次数, 最低, 最高] {geo['floor']}。障碍探测 {geo['block']}。
本地页面工程下载 {dl['downloads']['project'][2]} 字节，与已实开文件相同。定装大窗 5/5，测试图文件页 7/7。同一实例层的布局下载亦吻合。
清单 {sha(kitPath)}  {kitPath.as_posix()}
{allsha}
"""
 (d/'evidence.txt').write_text(measured,encoding='utf8')
 notes=f"""---
status: complete
stage: 3
level: environment
role: validator
work_unit_id: tomb
worker_id: {folder}
verdict: FAIL
confidence: high
blockers: {json.dumps(issues,ensure_ascii=False)}
---

# 灵月墓 · {heading} · 分项验收 v2 首审

本次独立审查由 Codex {folder} 执行，会话 {ticket['thread']}。空间 tomb，实例 {who}。已完成八项检查，{8-len(issues)} 项通过，权重 {score}/100。独立整体终审 0/1，正式发布 0/1。仅通过项在本页依赖范围内锁定，待修复项须按表复测。

**acceptance_v2.json SHA256** `{receipt}`

**观众体验。** 项目 README 的 Vision 与核心只限定 G001 的客栈试片。就本场景，观众应能沿宫后石坪辨出低碑及其背后的林地。{'当前广角多出一座新墓，前后切换时还会误读墓群的位置。'if after else'当前反打从林径变成宫墙，定装与工程无法共同说明来路。'}

## 分项结论

全表对应 {deps}。定装 {aview}，实渲 {pose}，真实路径和每项完整摘要见 `{evbase}`、`checks.json` 和 `evidence.txt`。复测列为本轮发现后的检查方法，尚未承接修复版。所有判断均为本审查者实查。

|分项|判据|状态|实测证据|问题|复测|依赖|
|---|---|---|---|---|---|---|
{defs}

## 实机与工程

- 调用 PAL98 的 {kit['chapter']} 章 before{kit['before']}.rpg 两次，地图 20。{route} 按键和每帧哈希由各路线 walk.json 固定。先写实机笔记并锁定两份基线，才查阅送审件。
- 共 {visits[0]} 个不同实机落点，其中 {visits[1]} 个与送审 survey.json 的 seen 重合。其余 {extras} 个均为往宫后延伸的 v 大于 −15 区段，未宣称送审测绘覆盖延伸段。游戏投影不直接替代真人碰撞。送审记录的地表检查覆盖 {ev['standing']} 个站点、{ev['neighbours']} 条邻接、{ev['blocked']} 个阻点及 {ev['sampled']} 次采样。
- {viz} 墓群实测原点在 {who}_evaluation.json 内的 graveOrigins，旧冢游戏点 (71.5, −23.5)，工程点 (1, 38)。地势、草高、刻深和石材属于推断。
- 父层 isles，场地原点 (0,20,3.5)，Z 轴旋转 0，范围 37 × 57 × 18 m。场地直接容纳机位，单层室外无需虚设室内房间。工程坐标为东 X、北 Y、上 Z，单位米。东西回转口 x=±14.05、y=15。主要地表采样 z 约 −0.0255 至 −0.005。
- 本人用 Blender 5.2.3 LTS 后台两次打开同一交付件，第一次检查实体、镜头、材质节点和资源，第二次在内存中显示替身并测量，未保存工程。原始脚本位于 review/tomb01 目录的 read_blend.py、measure.py。主工程 SHA256 `{ps}`。共 {eng['objects']} 个场景对象，32 张贴图打包，外部依赖与链接库为空。
- 矮碑外框高 0.526 m，厚 0.114 m。土冢最大水平尺寸 1.062 × 1.386 m，主体部分埋土，顶面 z=0.471。向南的碑心最前端 y={a:.6f}，碑文几何最后端 y={b:.6f}，字形整体处在碑外。旧碑与土冢组均可逐物核对。
- AgX，曝光 −0.071，透林阳光强度 {principal[0][2]:.4f}，墓前天光 {principal[1][2]:.1f}。石材节点已接粗糙度、法线及多层凹凸，图像对照中的石面与林地差异仍可复现。树叶的具体品种和雾的浓淡仅属可选美术处理。

## 人体、通道与镜位

- 替身集合共 46 件。标称身高 1.61 m 的蓝色跪姿与 1.76 m 的红色站姿，工程实测头部中心分别为 {geo['cast']['头部.022']['center']}、{geo['cast']['头部.023']['center']}，与技术记录相符。跪位原点距碑心前表面纵向约 1.06 m，立位与跪位平距约 1.33 m。
- 在两端回转口进入草坪处、横向接近、前趋、跪位以及半径至 0.45 m 的转身圆上抽查。从地面上方垂直向下探测支撑面，另自 z=1.8 向下查至 0.115 的实体。{support} 次探测均有地表承托，{leaf}，未发现硬质阻断。这里只查局部竖向抽样，送审技术记录另有两侧全程采样。详见 geometry.json。
- 正向 33 mm、反向 25 mm、侧向 35 mm、广角 22 mm，俯视正交宽 18 m。正向保留蓝色头部和碑文，站者头部超出画框，正向和侧向均不宜充作双人全景。反向头部中心归一化位置 (0.543,0.717) 与 (0.322,0.877)，广角为 (0.421,0.517) 与 (0.479,0.593)。结合替身实渲，广景、近碑及反打均有可用位置。
- 无室内进门净空、跨层楼梯、机关、取物和坐卧家具要求。只验证静态摆位与通路，未将跑动、表演、跪起、手部触碰或复杂动作判为通过。未查历史影片及分镜。

## 登记与页面

- 正式 Registry、SpatialCatalog 及 validate_assets 通过，模型导出的 schema 与 tools/schemas/drama-assets.schema.json、environment-spaces.schema.json 除顶层草案声明外一致。19/19 送审件和 4/4 LOD 文件校验一致，未另行打开简化层。旧 environment_surveys.json 的 tomb/tomb 明示相邻实机画面，未作同机位证据。实际状态按本轮存档与路线核对。
- [背景库]({dl['root']}) → 仙灵岛 → 灵月墓 → [本实例]({dl['route'][-1][0]}) → [机位页]({camera['url']})。选中项与实例一致，地点和机位层无工程下载，实例下载 {dl['downloads']['project'][2]} 字节及布局 {dl['downloads']['layout'][2]} 字节，均与送审原件一致。首次读取有超时，重试后实测成功。原件状态显示 7/7，待签核与本轮语义判定分开。
- Chrome 大窗逐张打开五视图并按响应字节验哈希。ProductionCards.tsx 仅在 field.passed 后向机位页挂出测试对照。本次实测机位页尚无这些按钮。直接导航媒体接口触发下载，改经管理站 /file/ 文件页逐张验看 7/7 测试图，1152 × 648，哈希均一致。入口未挂载单列为签核后复测项，不代签。page.json、download.json 和 fileview.json 保留操作证据。
- 系统发布未执行。tools/environment_review.py 仍有末两轮检查及影片核对分支，本轮不以旧轮次或历史影片作为资产首审要求。不改共享校验器。独立整体终审须待八项均通过后另行执行。
"""
 (d/'report.md').write_text(notes,encoding='utf8')
 seen=[q['path']for q in checks['inputs']]+[kitPath.as_posix()]+[(d/f).as_posix()for f in ('checks.json','registry_read.json','page.json','fileview.json','download.json','geometry.json','blender_read.json','acceptance_v2.json')]
 put(d/'seen.json',seen)
 print('ready',folder,score,receipt,sha(d/'report.md'),leaf,principal,flush=True)
if __name__=='__main__':
 for arg in sys.argv[1:]:one(arg)
