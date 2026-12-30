"""余杭客栈独立审查索引。只认每项的原始证据。分数不是发布回执。"""
from pathlib import Path
from functools import lru_cache
import hashlib,json,sys,re,yaml,os
from urllib.parse import urlencode,quote
from PIL import Image
R=Path(__file__).resolve().parent
P=R.parents[1]
ROOT=Path.cwd().resolve()
DRAMA=P.parent.relative_to(ROOT).as_posix()
A='yuhang'; B='yuhang_after'
D=['原著还原度','空间结构与尺度','家具和道具','材质与光影','电影美术质量','基础拍摄可用性','环境资产完整性','页面及工程可用性']
W=[20,20,10,15,15,10,5,5]
CRIT=['实机路线、地标、相对方位与推断标注','净尺寸、楼层相邻、通道及等身比例','逐件数量、位置、朝向、使用空间与变化','同向纹理、尺度、反射、曝光及冷暖明暗','多向构图、纵深、生活细节与近景可信度','等身静姿、转身、门槛、梯段、机构极限、落点、遮挡及广中近反打','正式环境 schema、必备五向图、状态版本、证据和交接参数','主页、层级、大窗预览、实例下载、离线重开及依赖']
RETEST=['复走实机，用同向定装和项目俯视对准门与地标，区分可见事实和补景。','核对同版锚点、净高宽、落脚、楼层及门内外剖面。','用正反与俯视交叉清点可见器物，再查开合及手边净空。','以同向定装和整楼取景核查木、布、砖和受光、暗部、反射。','对照广角、侧向、反打和局部，检查透视、陈设、细部和层次。','在项目复测可疑静姿、极限开口和落点，核对通行与机位遮挡。','正式读取环境 schema，验证状态归属、清单、哈希和交接。','操作当前主页与大窗，实取对应实例下载并离线开工程核对依赖。']
NAME=dict(inn='客栈门前与院落',hall='大堂与柜台',loft='二楼回廊',kitchen='后厨',sickbed='李大娘的卧房',bed='李逍遥卧房',store='一楼柴房',west='二楼西客房',middle='二楼中客房',lower='楼下客房',annex='楼下厢房')
ROOMS=[(A,k)for k in NAME]+[(B,k)for k in ['hall','loft']]
old={
 'bed':('bedfinal16','m36',{1:'第1至3轮，图9、12、16。门、床、两架和桌沿相对位置明确。',2:'第4轮和图21对照层外木廊，352静姿及架间净空实测。'}),
 'store':('storefinal14','m36',{1:'四轮含柴堆事件与跨门。图13、25、27确认中央空地、两侧储物和大厅。',2:'出入口和大厅落脚的98及153个静姿，净空与柴堆高度均有对应。',3:'后排8坛、门边3坛及桶、地垫、柴垛位置可辨。'}),
 'sickbed':('sickbedfinal06','m36',{1:'实机A03、C05、C10，图5和10。床、门、桌、两柜关系一致。',2:'实机D01、D02与图22至24对准梯脚、北门、内室尺度。',3:'床桌椅各一、两件柜架、床头柜、盆栽和长枕可核。',6:'独立实测卧房与厅内相邻路线及脚底支撑，限取样静姿。'}),
 'west':('westfinal06','m36',{1:'实机进门、走廊和西端定位，厅房内地标相对关系成立。',2:'西门至房内的等身站位、回身和床桌间隔由实测支持。',3:'三椅、三幅画及床桌位置明确。',6:'独立复测西房、廊、梯相关静姿，限实测几何范围。'}),
 'middle':('middlefinal03','m34',{1:'门与回廊、室内地标的相对方位可对照。',3:'三幅画、两处植物和桌椅的相对位置已核。'}),
 'hall':('hallfinal02','m34',{1:'实机第1至3轮及图6、9、10、16，入口旁木梯、格扇、柜台、三桌相对位置。',3:'三席位置、桌上茶器与柜台锚点。状态变化另按打斗后表独立检查。'}),
 'kitchen':('kitchenfinal02','m34',{1:'实机3-04、图9、12和俯视，分开的两组双眼灶及步道。只继承实机与几何。'}),
 'inn':('innfinal03','m36',{}),'loft':('loftfinal02','m34',{})}
HISTORY={
 'bed':'暗口由宽黑缝改成接续木纹，补三只抽屉，门窗与抽屉分别检查。未沿用此前机构和近景结论。',
 'store':'保留实体踏面、坛桶与通厅反打。按上下开口、极限位和净空复测。连续攀爬及抓握交下游。',
 'sickbed':'调整床内窗光、地砖粗糙度和局部反射。空间与道具位置不变。',
 'west':'保持墙画和桌椅布局。关联复核西门至梯头、窗光与陈设细节。',
 'middle':'保持中门及室内陈设。中门外回廊、绕椅与转身需对应测量。',
 'hall':'柜台与木梯、柴房至大堂、灶间回看新增测位。常态、变景分表。',
 'loft':'更新梯段与廊的等身姿势样本，三扇门及上下层的映射单列。',
 'inn':'井口、晒布与分区器物单独编号。井和小屋相对正门的东西位置仍有退回意见。',
 'kitchen':'正向定装调整为 kitchen9，原图碗架差异不作通过依据。检查侧面与柜台连接。',
 'lower':'西端补景。只以实机相邻后厨为原著界限，新房内陈设为创作设计。',
 'annex':'梯后补景。只以实机相邻大堂为原著界限，补景不声称原作有该房间。'}
ISSUES={'bed':{3:'柜门及抽屉调整后需复核。',4:'闭合暗板旧版缝隙过深，需用新近景复核。',5:'从床侧检查机关隐蔽性及木纹比例。',6:'复核开合极限、上下洞口与站立落点。'},
'store':{6:'核实柴垛顶、洞口与上层落脚，连续攀爬不属本项。'},
'sickbed':{4:'旧版地面反射与床内光比偏离定装，须看修光后的同向图。',5:'床畔近景与大景光色层次待核。'},
'hall':{2:'柜台出入、灶间接口和楼梯连接须测。',6:'柜台转向和相邻通道净空。'},
'kitchen':{2:'连接大厅的通路与尺度。',3:'碗架抽屉数量与更新后正向图须复核。',6:'灶前端盘及门口转向净空。'},
'loft':{1:'实机三门需分别对应三间房。',2:'上下层落点与楼梯剖面。',6:'从转角至三门及楼梯的站姿与机位。'},
'inn':{1:'实机C05、C09所见井和小屋横向关系与定装及模型相反。',3:'核实井沿提桶、搭布盆、旁侧桶盆和东侧一组的数量和位置。'}}
STATES={'通过','待审','证据不足','未通过'}
def read(p):return json.loads(p.read_bytes())
def rel(p):return Path(p).resolve().relative_to(ROOT).as_posix()
def encode(a):return (json.dumps(a,ensure_ascii=False,indent=2)+'\n').encode('utf8')
@lru_cache(None)
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(to,data):
 v=data if isinstance(data,bytes)else data.encode('utf8')
 if to.exists()and to.read_bytes()==v:return
 temp=to.with_name(to.name+'.tmp.'+str(os.getpid()))
 temp.write_bytes(v);os.replace(temp,to)
def split(text):
 h,b=text.strip().replace('\r','').lstrip('\ufeff').split('\n---',1)
 return yaml.safe_load(h.removeprefix('---')),b.strip()
def link(c,k):return 'http://127.0.0.1:8766/drama?'+urlencode(dict(drama=DRAMA,deck='sets',id=c,instance=k))
def picurl(q):return 'http://127.0.0.1:8766/file/'+quote(rel(q),safe='')
def stamp(q):return dict(path=rel(q),sha256=sha(q))
def walkfiles(t):
 return [q for q in sorted((R/'game').glob('blind_'+t+'_[1234]*/walk.json')) if len({(s['map'],s['u'],s['v'])for s in read(q)})>=3]
def verified(t,c,legacy):
 assert re.fullmatch(c+r'final(?:after)?\d{2}',t)
 z=R/t
 a=read(z/'audit.json');r=z/'independent.md';review=ROOT/a['review']
 assert a['identity']=='yuhang.'+c and sha(r)==sha(review/'output.md')==a['report'],t
 assert len(a['walks'])>=4 and set(a['walks'])<={sha(q)for q in walkfiles(t)},t
 assert sha(z/'bundle.json')==a['bundle'] and sha(z/'evidence.txt')==a['evidence']
 assert all(sha(ROOT/r['path'])==r['sha256']for r in a['inputs'])
 if a.get('retest'):
  assert sha(z/'blender.json')==a['retest'] and read(z/'blender.json')['session']==a['thread']
 h,b=split(r.read_text('utf-8-sig'))
 assert h['worker_id']==t and h['status']=='complete'
 if not legacy:
  assert a.get('retest') and a['scope']==sha(z/'scope.json')
  spec=read(z/'scope.json')
  assert a['protocol']in {sha(d)for d in R.glob('challengeV2_*.py')}
  assert read(z/'blender.json')['project']==spec['project']
  import innReviewer698
  for q in review.glob('*/request.json'):
   if q.parent.name.startswith('_'):continue
   sid,msgs=innReviewer698.verify(q.parent,ROOT)
   assert sid==a['thread'] and (q.parent/'output.md').read_text('utf8').strip()==msgs[-1]
 return (dict(worker=t,reviewer=a['thread'],evidence=stamp(r),receipt=stamp(z/'audit.json'),walks=[rel(q) for q in walkfiles(t)],verdict=h['verdict']),h,b)
def index(ver):
 m=R/ver;out=m/'v2';out.mkdir(exist_ok=True)
 reports={};spaces={};photos=set();eng={}
 for k in [A,B]:
  f=m/(k+'_689.blend');j=m/(k+'_layout.json')
  profile=read(m/(k+'_daylight.json'))
  assert sha(f)==profile['project']==read(m/'portable.json')[k]['project'] and sha(j)==profile['desk']
  through=m/(k+'_through.json')
  check=read(through)
  assert check['project']==sha(f) and check['layout']==sha(j)
  assert not check['incomplete'] and not check['contacts']
  eng[k]=dict(project=stamp(f),layout=stamp(j),geometry=profile['geometry'],route=stamp(through),portable=stamp(m/'portable.json'),objects=profile['objects'],passages=len(check['measurements']))
 for k,c in ROOMS:
  key=k+'/'+c; label=NAME[c]+(' · 打斗后'if k==B else ' · 常态')
  selected=(read(m/'selection.json') if k==A else read(m/'variants.json')[k])[c]
  assert len(selected)==5
  current=[]
  for x in selected:
   q=R/x
   assert sha(q)not in photos
   with Image.open(q)as im:
    im.load();assert im.width>=1280 and im.height>=720
    current.append(dict(**stamp(q),size=im.size));photos.add(sha(q))
  cam=m/(k+'_'+(''if c=='bed'else c)+'views.json')
  poses={name:read(cam)[name] for name in ['front','reverse','side','wide','plan']}
  actor='blocking_sickbed'if c=='sickbed'else 'actor_'+c
  test=m/(k+'_'+actor+'.json')
  facts=read(test)
  assert facts['project']==eng[k]['project']['sha256'] and not facts['intersections']and not facts['ground']
  base=dict(card=c,instance=k,title=label,homepage=link(c,k),version=ver,photos=current,cameras=stamp(cam),poses=poses,actor=stamp(test),amount=facts['poses'],stature=facts['standing'],shoulder=facts['shoulder'],history=HISTORY[c]if k==A else '打斗后中席的倒凳、茶具与茶渍属于剧情状态，按同楼同地标核对。',dependency=eng[k],reviews=[],dimensions=[])
  valid={};owner=None;v=None
  if k==A and c in old:
   owner,v,valid=old[c];r,h,b=verified(owner,c,True)
   reports[owner]=r;base['reviews'].append(owner)
   anchors=read(R/v/'yuhang_layout.json')[c]['anchors'];present=read(m/'yuhang_layout.json')[c]['anchors']
   prev=read(R/v/('yuhang_'+actor+'.json'))
   refs=[q['sha256']for q in read(R/owner/'audit.json')['inputs']]
   excluded=[i for i,x in enumerate(current)if x['sha256']not in refs]
   delta=dict(anchors=anchors==present,actorTrace=prev['trace']==facts['trace'],actorHeight=prev['standing']==facts['standing'],referencesChanged=excluded,source=v,sourceLayout=stamp(R/v/'yuhang_layout.json'),sourcePoses=stamp(R/v/('yuhang_'+actor+'.json')))
   base['inheritance']=delta
   if valid:
    assert all(delta[z]for z in ('anchors','actorTrace','actorHeight')),c
    assert not excluded or c=='kitchen'and excluded==[0]
  for i in range(1,9):
   found=i in valid;issue=ISSUES.get(c,{}).get(i)if owner else None
   past='未通过' if c=='inn' and i in (1,3) else '证据不足'if issue else '待审'
   status='通过'if found else past
   detail=(valid.get(i)or '') if found else issue or {7:'待验证正式 schema 及交接。',8:'待验证当前主页、下载和独立重开。'}.get(i,'尚无本项独立结论。')
   basis='原报告明确覆盖，锚点、等身轨迹和通行复测对应。只沿用已核实且不受后续修改影响的范围。'if found else ''
   if c=='kitchen'and found:basis+='旧正面图不沿用，碗架另审。'
   entries=[]
   if owner and (found or issue):
    entries.append(dict(report=owner,version=v,status=status,result=detail,reason=basis or '旧版发现的问题未获独立消项。'))
   base['dimensions'].append(dict(id=i,name=D[i-1],weight=W[i-1],criterion=CRIT[i-1],status=status,locked=found,evidence=entries,detail=detail,retest=RETEST[i-1],dependsOn=['project','layout','cameras','photos','actor','route','portable']))
  spaces[key]=base
 # 只吸收有对应原始记录的分项审查。未完成和非本次提交物不参与计分。
 pending=[]
 for f in sorted(R.glob('*final*/scope.json')):
  z=f.parent;t=z.name
  spec=read(f)
  if spec['version']!=ver:continue
  key=spec['site']+'/'+spec['card'];base=spaces[key]
  if not (z/'audit.json').exists():
   pending.append(t);continue
  assert spec['project']==base['dependency']['project']['sha256'] and spec['layout']==base['dependency']['layout']['sha256']
  assert spec['reference']==[q['sha256']for q in base['photos']]
  assert spec['cameras']==base['cameras']['sha256']
  r,h,b=verified(t,base['card'],False);reports[t]=r
  labels={int(i):s for i,s in h['dimensions'].items()}
  assert sorted(labels)==spec['assess'] and set(labels.values())<=STATES
  verdict='FAIL'if '未通过'in labels.values()else 'PASS'if set(labels.values())=={'通过'}else 'INCOMPLETE'
  assert verdict==h['verdict']
  parts=list(re.finditer(r'(?m)^[ *#]*(?:第)?([1-8])(?:[.、．）)\s]|项)',b))
  content={int(o[1]):b[o.start():(parts[j+1].start()if j+1<len(parts)else len(b))].strip()for j,o in enumerate(parts)}
  base['reviews'].append(t)
  for i,status in labels.items():
   row=base['dimensions'][i-1]
   assert not row['locked'],(key,i,'锁定项需明确重开')
   if i>=7 and status=='通过':raise ValueError('交付专项必须附实测与独立签收')
   text=content.get(i,'详见原始报告第'+str(i)+'项。')
   row.update(status=status,locked=status=='通过',detail=text)
   row['evidence'].append(dict(report=t,version=ver,status=status,result=text,reason='本版独立实操，原始游戏、同版定装、审查员自选三维核验区间。'))
 # 整体签收与发布需要各自的独立原始回执，不由分数触发。
 for key,q in spaces.items():
  q['signed']=False;q['published']=False
  q['weight']=sum(v['weight']for v in q['dimensions']if v['locked'])
  q['complete']=all(v['locked']for v in q['dimensions'])
  q['reportCount']=len([f for f in R.glob(q['card']+('finalafter'if q['instance']==B else 'final')+'[0-9][0-9]/independent.md')])
 counts=[sum(q['dimensions'][i]['locked']for q in spaces.values())for i in range(8)]
 score=sum(q['weight']for q in spaces.values())/len(spaces)
 cases=lambda prop:sum(all(q[prop]for q in spaces.values()if q['card']==c)for c in NAME)
 assert len(photos)==65 and len(spaces)==13
 reviewed=sum(bool(q['reviews'])for q in spaces.values())
 cover=len({q['card']for q in spaces.values()if q['reviews']})
 status=dict(counts=counts,valid=sum(counts),denominator=8*len(spaces),weighted=round(score,4),reviewed=reviewed,covered=cover,itemComplete=sum(q['complete']for q in spaces.values()),allInstances=cases('complete'),signed=cases('signed'),published=cases('published'),model=len(NAME),photos=len(photos))
 data=dict(protocol='环境资产分项验收 v2',site=A,version=ver,summary=status,projects=eng,pendingReports=pending,reviews=reports,tables=spaces)
 file=out/'acceptance.json';payload=encode(data);save(file,payload)
 unique=out/('revision_'+hashlib.sha256(payload).hexdigest()[:12]+'.json')
 if not unique.exists():save(unique,payload)
 assert unique.read_bytes()==payload
 md=['# 余杭客栈 · 环境分项验收','',f'版本 **{ver}**　·　常态 11 处，打斗后另验大堂、回廊　·　[分项证据与依赖]({picurl(file)})','',
 f'**{score:.2f}%**　已锁定 {sum(counts)}/104 项。13 张表等权，未审表计零。每项都须通过，分数不能替代验收。','',
 f"整楼工程 {len(eng)}/2，建模 11/11，五向候选图 {len(photos)}/65（包括广角与俯视各 13 张）。独立覆盖 {reviewed}/13 表、{cover}/11 空间。八项齐备 {status['itemComplete']}/13 表、{status['allInstances']}/11 空间。独立终审 {status['signed']}/11，正式发布 {status['published']}/11。",'',
 '门槛、转身、道具、开合极限和落点属于环境验收。连续攀爬、抓握与武打留给动作设计。以下只认离散静姿、实测几何和标明的机位。正式主页与备选工程按指纹区分，尚未登记的候选不会冒充线上版本。','',
 '|验收维度|权重|锁定|完成率|','|---|---:|---:|---:|']
 for i,vv in enumerate(counts):md.append(f'|{i+1} {D[i]}|{W[i]}%|{vv}/13|{vv/13:.2%}|')
 md+=['','## 空间与状态','', '空间名链接到正式主页。表中加权进度属于本次候选，待审、证据不足和未通过均不计分。','',
 '|空间及状态|原著|尺度|陈设|材质|美术|拍摄|完整|页面|进度|','|---|---|---|---|---|---|---|---|---|---:|']
 for q in spaces.values():
  row=[v['status']for v in q['dimensions']]
  md.append(f"|[{q['title']}]({q['homepage']})|"+'|'.join(row)+f"|{q['weight']}%|")
 md+=['','## 版本与实测范围','']
 for k,v in eng.items():
  md.append(f"* {k} · 工程 {v['project']['sha256'][:14]} · 布局 {v['layout']['sha256'][:14]} · {v['objects']} 个对象 · {v['passages']} 条门槛、过渡及跨层测线。")
 md+=['','旧报告只继承有明确原文且与当前版本依赖相符的栏目。单个问题只影响有关栏目。各项测量与图像路径保存在分项证据内。','',
 '## 发布校验冲突','',
 '仅限余杭客栈的旧验收入口已退出本次计分。evidence698.py、certify.py、acceptInn698.py、handOver698.py 和 allInnUi698.py 仍保留历史轮次逻辑。共享 tools/environment_review.py 的旧版校验要求同工程末两轮通过，并固定井心等院落坐标。发布前单独记录系统校验结果，不补造轮次，不修改共享校验器。','']
 for key,q in spaces.items():
  md+=['## '+q['title'],'',f"{key} · 历史独立报告 {q['reportCount']} 份 · 等身替身 {q['stature']:.2f} 米，肩宽 {q['shoulder']:.2f} 米，{q['amount']} 个局部静姿。", '',q['history'],'',
  '机位 '+'、'.join(v['camera'] for v in q['poses'].values())+'。' ,'']
  for t in q['reviews']:
   r=reports[t]
   md.append(f"* [{t} · 报告原件]({picurl(R/t/'independent.md')})　审查会话 {r['reviewer']}　实机有效记录 {len(r['walks'])} 组")
  md+=['','|判据|结论|依据及问题|复测|','|---|---|---|---|']
  for x in q['dimensions']:
   source=x['evidence'][-1]if x['evidence']else None
   info=(source['version']+' · '+source['report']+' · ' if source else '')+x['detail']
   info=re.sub(r'\s+',' ',info).replace('|','／').replace('**','')
   if len(info)>260:info=info[:255]+'…详见原件'
   md.append(f"|{x['id']} {x['criterion']}|{x['status']}|{info}|{x['retest']}|")
  md+=['']
 save(P/'余杭客栈_分项验收.md','\n'.join(md)+'\n')
 print(ver,unique.name,status,pending,flush=True)
if __name__=='__main__':index(sys.argv[1])
