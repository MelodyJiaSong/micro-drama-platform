import hashlib,sys,json,re,yaml
from pathlib import Path
d=Path(__file__).resolve().parent
s=d.name
assert s in ('hallway01','afterhall01')
normal=s=='hallway01'
i='shuiyue' if normal else 'shuiyue_after'
subject='常态' if normal else '遇袭后、安葬前'
imgs='正反侧 hd02，广俯 hd01' if normal else '五向 hd01'
base=d.parents[1];root=Path.cwd()
def read(p):return json.loads(Path(p).read_bytes())
def digest(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def relative(p):return Path(p).resolve().relative_to(root).as_posix()
kit=read(base/'kits'/(i+'_hallway.json'))
t=read(d/'journal.json');ui=read(d/'ui3.json');ms=read(d/'retest.json');details=read(d/'independent.json');cat=read(d/'schema.json')
assert normal==(kit['before']==277) and i==ui['instance']==cat['card']['instance']
assert ms['hash']==details['sha256']==kit['project']['sha256']
assert not ui.get('error') and ui.get('root') and ui['downloads_on_room']==0 and len(ui['shown'])==5 and len(ui['downloads'])==2
assert all(a[-1] for a in [*ui['shown'],*ui['downloads']])
assert all(a[0]=='ok' and a[1] and a[2] for a in cat['verify'].values())
assert all(x['count']==599 and not x['conflicts'] for x in ms['motion'].values())
assert t['baseline']==digest(d/'baseline.md')
assert not (d/'receipt.json').exists()
report=(d/'report.md').read_text(encoding='utf-8-sig')
if '## v2 首轮分项验收' in report:raise RuntimeError('report already converted')
hdr,body=report.split('\n---\n',1)
heading,rest=body.split('\n',1)
hdr=hdr.replace('stage: 0','stage: 0\ninstance: '+i+'\nreview_type: 首轮独立全审\nreviewer: '+t['thread'])
ui_line=f"实开[甬道主页]({ui['home']})，核对仙剑世界 → 仙灵岛 → 水月宫 → 甬道与剧情状态。主页显示原件 7/7、待验收，五张大图逐一打开到 1397 px 宽，文件路径与版本参数 5/5 相符，房间无工程下载。转到[实例页]({ui['page']})，下载 {ui['downloads'][0][0]}（{ui['downloads'][0][1]} 字节）和布局（{ui['downloads'][1][1]} 字节），摘要与已开原件均相符。由面包屑回到场景背景根页。两次短等待曾超时，延长等待后功能通过，保留 ui.json、ui2.json、ui3.json。"
rest=rest.replace('__UI__',ui_line)
rest=re.sub(r'^- \*\*K\*\*.*?\n','',rest,flags=re.M)
rest=rest.replace('（K、L、N、O）','（L、N、O）').replace('接戏与复用','登记、页面与复用').replace('（F–K）','（F–J）')
rest=rest.replace('原件含独立场景 after_hallway 五向相机组','原件含独立场景 shuiyue_after 与 after_hallway 五向相机组').replace('三轴摄影机位移动','三条近轴线的相机移动')
rest=rest.replace('清单 23 项摘要一致。','环境清单文件摘要一致。')
rest=rest.replace('M 按要求取消。','')
issues=(
 ['二道梁消失，直廊取代前后缩窄，两翼不见。逐向比对七格到五格和殿内转向。','毯尾在摄影视图越过门脚，俯视又删去西侧供案、鼎和横毯。复测毯尾至门轴及可见陈设。','砂岩与双细金线变为深色小砖和单宽边，前段增亮窗。复核相同机位下的纹理、入光位置与两侧窗列。','广角虚构穿墙可见的坐像，反打外景换成近树林路。以视线和反打来路复验。']
 if normal else
 ['原版两段缩窄未保留，前后开口、殿门与来路冲突。复核入口、横殿和两翼。','绿叶从南端跳至北端，鞋印与工程未对齐，毯尾越过门脚。固定南段落叶及真实毯尾后五向复核。','俯视熄烛、广角亮烛，铺地与入光位置跳变。按同一残烛状态、高窗位置和砂岩反射重查。','广角坐像穿墙可见，反向门外树线突变。复验梁框遮挡及回看来路。'])
rows=[
 ('原著还原度',20,'未通过','实机地标和相对方位，区分推定','第'+str(kit['chapter'])+'章 before'+str(kit['before'])+'，'+imgs,'observations.md、baseline.md、route1/walk.json、route2/walk.json、visual-check.json',issues[0]+' 未修。'),
 ('空间结构与尺度',20,'通过','净空、相邻门洞和人体尺度','north02，宫门、内殿及替身','independent.json、retest.json、schema.json','三个断面与两道连接已量，清除隐藏组误判后复测通过。'),
 ('家具和道具',10,'未通过','道具数量、位置、方向、使用空间和状态','north02，'+imgs,'corridor-objects.json、visual-check.json、shrine_open.jpg 及五向图',issues[1]+' 未修。'),
 ('材质与光影',15,'未通过','同向纹理、反射、曝光和采光关系','north02 的石板、朱绒、高窗和灯光，'+imgs,'independent.json、retest.json、schema.json 的 luma、正反侧及广角',issues[2]+' 未修。'),
 ('电影美术质量',15,'未通过','多向构图、前后景与近处表面可信','north02，'+imgs+'，门外及西侧供区','visual-check.json、广角与反向对照、侧向原图',issues[3]+' 未修。'),
 ('基础拍摄可用性',10,'通过','站位、转身、通行、遮挡与广中近及反打','north02 布景、两具等身替身、原件相机','retest.json、framing.json、independent.json、前向排演图','三道净空复测通过，广角、反向及补测中近景可容纳。仅静态和几何。'),
 ('环境资产完整性',5,'通过','正式强模型、有效引用、必备视图和交接','north02，'+imgs+'，本实例登记及 LOD','schema.json、checks.json、evidence.txt','正式引用与原图来源 7/7，四档 LOD 摘要有效。外观与审查签收另列。'),
 ('页面及工程可用性',5,'通过','主页预览、分层下载、工程实开和依赖','8766，本实例当前图、布局与工程','ui3.json、blender.log、blender2.log、independent.json','前两次超时，延长等待后放大 5/5、下载 2/2、摘要相符，实开通过。')]
preamble=f"""
## v2 首轮分项验收

**对象**　shuiyue.hallway · {i} · {subject}。独立审查人 Codex {s}，会话 {t['thread']}。两次原著实走和盲基准先于清单，当前工程、图组与登记摘要未变，沿用本次已完成的实测与开图证据。未以其他人的报告计分。历史影片、镜头绑定和复杂动作不纳入本表。

**版本与判据**　以本目录 evidence.txt 所列 SHA 锁定 north02、{imgs}、正反侧广俯相机和对应工程原件。原作只决定可见地标和相对关系，实景化尺度以原件为准。表内短文件名均为本目录或 seen.json 中本实例对应项。只把可复现的冲突列为阻断。下列四项通过后按版本锁定，后续只重开变更涉及的项。

| 验收项 | 权重 | 状态 | 判据 | 版本与依赖 | 实证 | 审查人 | 问题、复测与处置 |
|---|---|---|---|---|---|---|---|
"""
for j,(name,weight,status,test,dep,files,result) in enumerate(rows,1):
 preamble+=f'| {j} {name} | {weight}% | {status} | {test} | {dep} | {files} | {s} | {result} |\n'
preamble+="""
**进度**　首审覆盖 8/8，分项通过 4/8，权重合计 40%。本实例此空间建模 1/1，多向原图 5/5，正式登记结构 1/1。整表通过 0/1，独立整体终审未启动、通过 0/1，正式发布 0/1。无需重复全审。替换图组后只复核第 1、3、4、5 项及第 7、8 项中的新引用和显示，若工程及相邻结构未变，保留第 2、6 项几何结论。

**基础拍摄补证**　按 36 × 20.25 mm 画幅从原件世界包围盒投影。在 (0.435,3.65,1.28) 朝北用 46 mm 检查水蓝替身胯、肩、头，在 (-0.423,6.95,1.548) 朝南用 50 mm 检查赭黄替身肩、头。24 和 16 条角点连线均未与室内硬布景或对方外包框相交，纵向画幅分别为 0.089–0.811、0.102–0.913。室外林岸合并网格的整个包围盒横跨宫内，保留初扫 framing-all.json，以去除这类室外大包围盒的 framing.json 判定室内遮挡。普通走位与宽度可用，没有楼梯、跨层、门扇机关或需操纵的廊内家具。服装和连续动作由下游处理。

**工具与发布**　当前 tools/environment_review.py 的 Study.rounds 最少两轮，validate 对最后两轮均传入 last=True，check_round 强制整轮 PASS。该旧发布条件不会保存 v2 中首轮失败报告内的独立通过项。这里只核对静态条件和当前登记，未运行发布、未宣称已有发布失败回执，也未修改校验器。若发布沿用该条件，须由系统维护方另行对齐。权重、首审和终审互不替代。

## 实测与问题明细
"""
rest=rest.replace('**修复后复验**','**修复后复验**')
out=hdr+'\n---\n'+heading+'\n'+preamble+rest
assert not any(k in out for k in ['__UI__','试剪','第 12662 帧','试剪 04'])
(d/'report.md').write_text(out,encoding='utf-8')
refs=[]
for path,size,h,valid in read(d/'checks.json'):
 if '/film/' in path:continue
 assert valid and Path(path).stat().st_size==size and digest(path)==h,path
 refs.append(path)
for name in ('observations.md','baseline.md','independent.json','retest.json','framing.json','visual-check.json','schema.json','ui3.json','corridor-objects.json','blender.log','blender2.log'):
 refs.append(relative(d/name))
assert len(refs)==len(set(refs))
(d/'seen.json').write_text(json.dumps(refs,ensure_ascii=False,indent=1),encoding='utf-8')
lines=[f'{s} · shuiyue.hallway · {i}',f'Codex {t["thread"]}',f'PAL98 引擎 {t["game"]}',f'原著存档 {t["checkpoint"]["path"]}  {t["checkpoint"]["sha256"]}',f'盲基准 {t["baseline"]}',f'Blender {details["version"]} · {details["scene"]} · 单位 {details["unit"]} · 对象 {details["objects"]}',f'核验工程 SHA-256 {ms["hash"]}',f'布局 SHA-256 {kit["layout"]["sha256"]}',f'卡片 {cat["card"]["title"]} · {imgs}',f'版本 {i} 与 {s} 复核材料对应。前次观察已锁定，v2 无历史影片依赖。',f'独立实测南门、前廊、二道梁、后廊与殿口 z=1.2 m 净宽 {[(y,details["sections"][y]["1.2"][0]) for y in ("0","1","4.4","5.35","8.96")]}','毯体 '+str(details['anchors']['金边长毯']),'活动场景复测 '+str({key:{k:v for k,v in item.items() if k!='surface'} for key,item in ms['motion'].items()}),'布景射线 '+str(ms['rig']),'原件相机 '+str({key:[v['eye'],v['dir'],v['lens'],v['type'],v['near'],v['span']] for key,v in details['views'].items()}),'网页 '+ui['home'],'实例 '+ui['page'],'放大 '+str(ui['shown']),'下载 '+str(ui['downloads']),'环境证据路径及 SHA-256']
for ref in refs:lines.append(f'{digest(ref)}  {ref}')
(d/'evidence.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(s,len(refs),digest(d/'report.md'),yaml.safe_load(hdr)['verdict'])
