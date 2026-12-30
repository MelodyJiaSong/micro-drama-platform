"""余杭客栈分项验收 v2。投影项目既有验收表，按独立原件确定每格。正式发布使用环境登记自身的检查。"""
from pathlib import Path
import sys,hashlib,json,re,datetime,math
from functools import lru_cache
from PIL import Image
from pages729 import pages,states,read,R,drama
from framepack729 import verify_frames
ROOT=Path.cwd().resolve()
@lru_cache(maxsize=None)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def stamp(f):
 return {'path':f.resolve().relative_to(ROOT).as_posix(),'sha256':sha(f)}
def stash(file,val):
 raw=(json.dumps(val,ensure_ascii=False,indent=2)+'\n').encode('utf8')
 if file.exists() and file.read_bytes()!=raw:
  snap=file.with_name(file.stem+'_'+hashlib.sha256(file.read_bytes()).hexdigest()[:20]+file.suffix)
  if not snap.exists():snap.write_bytes(file.read_bytes())
  assert snap.read_bytes()==file.read_bytes()
 if not file.exists()or file.read_bytes()!=raw:file.write_bytes(raw)
weights=[20,20,10,15,15,10,5,5]
statuses={'待审','通过','证据不足','未通过'}
anchors={
 'inn':'正门朝南。面朝主楼，井在右，西舍门向东。东口与东南穿篱口都可行。西南巷、横街和远檐作借景。',
 'hall':'一楼门槛北接大堂，靠西是柜台，尽头楼梯由东往西上。常态中席四杯四凳，打斗后只变南凳、一杯与茶渍。',
 'loft':'上梯转入回廊。自西向东为西客房、中客房和逍遥卧房。梯角、北栏中段和东段各有花盆。',
 'kitchen':'沿砖廊入厨。双联内窗下两座双眼灶共四口铁锅。碗柜在菜案南侧，缸在灶西，劈柴在东。灶背和锅盖按定装补足。',
 'bed':'二楼床与书桌以实机为准。窗外与背面细节为补景。暗板竖接柴房，门全开后才按已测位置通行。',
 'store':'柴堆分列、坛罐靠边，暗口垂直对应卧房，入口通大堂。上抬后再平移，斜穿口不可用。',
 'sickbed':'从一楼大堂北侧进入。床、桌椅和两侧柜架依实机关系，后窗外为补景。',
 'west':'楼梯上方由西向东第一间，床边、桌边和门前分别保留站位。开门时避开折扇。',
 'middle':'二楼自西向东第二间。床旁坐具和桌椅之间留出回转区。与西客房以帐色、陈设区分。',
 'lower':'影视补景，实机仅支持相邻厨廊。家具、色彩和开窗为设计，单扇外侧接砖廊。',
 'annex':'影视补景，实机仅支持相邻大堂。梯后双扇接过道，房内格窗、帐床和屉柜为设计。'}
fix={
 'inn':'复走后把井心校准至 X=7.52，西舍门和衣盆重新布置。东南篱缺与向东通道分开。复做苔、布、水、木窗、巷内返光与铺地。',
 'hall':'复核中席一倒三立的打斗后状态。柜台另测空手、端盘和账册站位。青砖和木框分别校色。',
 'loft':'东端多出的一盆移回梯角。打斗后回廊广角及俯视改用与大堂同向的翻杯和茶渍。另测梯口与扶栏。',
 'kitchen':'补齐灶后护壁、夹梃、挡火砖和四个锅盖。校正木料尺度、灶沿积灰、釉色与门侧斜光。',
 'sickbed':'实测卧房位于一楼，接大堂。登记须与门槛、相邻面和出门路线同时核对。砖面反光减弱。',
 'bed':'实测门扇半开时空间不足。分开记录全开、暗口的静态抬升和后续横移。',
 'store':'保留斜穿失败证据，复核直升净空、杆旁落脚和垂直开口。链接子工程随整楼打包。',
 'west':'核查折扇净宽、床尾走位与墙板。补木作使用痕迹和回光。',
 'middle':'核查椅后和门口落脚、床尾净空，校准墙板、木地板和桌面光泽。',
 'lower':'按一楼实际标高与厨廊校准登记，补窗侧照明和柜门操作范围。',
 'annex':'检查梯后过道、双扇活动范围与床边转身，复测与后厨相邻面。'}
scopes={'yard_review':('yard729',(1,3,4,5)),'interiors':('interiors729',(1,3,4,5)),'geometry':('geometry729',(2,6)),'ui_audit':('ui729',(7,8))}
def applies(person,q):
 return (q=='yuhang/inn' if person=='yard_review' else q!='yuhang/inn' if person=='interiors' else True)
def trace(v,folder,name):
 return R/folder/('return'+v[1:])/name
def accepted_reports(v,projects,rooms):
 passed={};meta={}
 for person,(folder,items)in scopes.items():
  verdict=trace(v,folder,'verdict.json')
  if not verdict.is_file():continue
  info=read(verdict);assert info['revision']==v and info['worker_id']==person,(person,v)
  for k,p in projects.items():
   for field in ['project','layout']:assert info['sources'][k][field]==p[field]['sha256'],(person,k,field)
  report=verdict.with_name('independent.md');evidence=verdict.with_name('evidence.json')
  assert report.is_file()and evidence.is_file()
  entry=dict(reviewer=person,revision=v,verdict=stamp(verdict),raw=stamp(report),manifest=stamp(evidence))
  meta[person]=entry
  for q,row in info['tables'].items():
   assert q in rooms and applies(person,q),(person,q)
   for i in items:
    col=str(i)
    if col not in row:continue
    assert row[col]in statuses and (q,i)not in passed and row.get('basis'+col,'').strip(),(person,q,col)
    passed[q,i]=dict(status=row[col],reviewer=person,version=v,report=entry['raw']['path'],sha256=entry['raw']['sha256'],result=row['basis'+col],reason=row.get('retest'+col,'核对本次变更影响及同版复测，适用边界以独立报告为准。'))
 return passed,meta
def filespec(v,k):
 d=R/v;day=read(d/(k+'_daylight.json'))
 proj=stamp(d/(k+'_689.blend'));layout=stamp(d/(k+'_layout.json'))
 assert proj['sha256']==day['project']and layout['sha256']==day['desk']
 assert all(sha(R/n)==h for n,h in day['programs'].items())
 assert all(sha(d/n)==h for n,h in day['packs'].items())
 assert len(day['packs'])==2
 return dict(project=proj,layout=layout,geometry=day['geometry'],objects=day['objects'],packed=day['packs'],receipt=stamp(d/(k+'_daylight.json')),materials=stamp(d/(k+'_finish.json')),generation=stamp(d/'photo729.json'))
def collect(v,registered=False):
 m=R/v;dest=m/'v2';dest.mkdir(exist_ok=True)
 links,reg,rooms=pages()
 baseline=R/'m38/v2/acceptance.json';old=read(baseline)
 assert len(rooms)==13 and len(links)==16
 projects={k:filespec(v,k)for k in states}
 if registered:
  for k in states:
   b=reg['buildings'][k]
   for kind,field in [('blender','project'),('layout','layout')]:
    ref=b[kind];entry=next(a for a in reg['assets']if a['id']==ref['id'])
    assert ref['sha256']==projects[k][field]['sha256']==entry['sha256'] and Path(entry['path']).resolve()==(ROOT/projects[k][field]['path']).resolve()
    projects[k][field]['ref']=ref
 selected={'yuhang':read(m/'selection.json'),**read(m/'variants.json')}
 pics=read(m/'photo729.json')
 assert len(pics)==len({p['pixels']for p in pics})==len({p['sha256']for p in pics})==65
 manifest={p['path']:p for p in pics}
 assert len(manifest)==65
 reviews,meta=accepted_reports(v,projects,rooms)
 overall=dest/'overall.json';signed=False;final=None
 if overall.exists():
  final=read(overall)
  assert final['revision']==v
  for k in states:
   assert all(final['sources'][k][f]==projects[k][f]['sha256']for f in ('project','layout'))
  assert all(final['verdicts'][key]==info['verdict']['sha256']for key,info in meta.items())
  assert final['report']['sha256']==sha(ROOT/final['report']['path'])
  signed=final['status']=='通过'
  if signed:assert registered and len(reviews)==104 and all(q['status']=='通过'for q in reviews.values())
 tables={};fingerprints=set();checks=[];counts=[0]*8
 for q,base in rooms.items():
  k,c=base['instance'],base['card'];assert q==k+'/'+c
  layout=read(m/(k+'_layout.json'))[c]
  project=projects[k]['project']['sha256']
  angles=m/(k+'_'+(''if c=='bed'else c)+'views.json');poses=read(angles)
  axes=['front','reverse','side','wide','plan'];assert set(layout['views'])==set(axes)
  for a in axes:assert poses[a]['camera']==layout['views'][a]['camera']
  assert len(selected[k][c])==5
  photos=[]
  for name,filename in zip(axes,selected[k][c],strict=True):
   p=manifest[filename];f=R/filename;fp=stamp(f)
   assert p['instance']==k and p['room']==c and fp['sha256']==p['sha256'] and f.stem==name
   with Image.open(f)as im:assert list(im.size)==p['size'] and im.width>=1440 and im.height>=800
   assert p['pixels'] not in fingerprints
   fingerprints.add(p['pixels']);photos.append(dict(**fp,angle=name,size=p['size'],pixels=p['pixels'],request=p['id']))
  technical=verify_frames(m,k,c,project,registered)
  actor=m/(k+'_actor_'+c+'.json')
  if c=='sickbed' and not actor.is_file():actor=m/(k+'_blocking_sickbed.json')
  amount=height=shoulder=samples=None;actor_ref=None
  if actor.exists():
   body=read(actor)
   assert body['project']==project and body['layout']==projects[k]['layout']['sha256']and body['space']=='yuhang.'+c and body['site']==k
   assert body['poses']>0 and not body['intersections']and not body['ground'],actor
   amount,height,shoulder,samples=body['poses'],body['standing'],body['shoulder'],body['samples']
   actor_ref=stamp(actor)
  route=m/(k+'_camera_clearance.json');extra=[stamp(p)for p in (route,m/'portable.json',m/(k+'_anchors.json'),m/(k+'_state.json'),m/(k+'_sweep729.json'),m/(k+'_through.json'),m/(k+'_measure.json'),m/(k+'_fabric.json'),m/'production_lod'/(k+'.json'),dest/'registered.json')if p.is_file()]
  if registered:assert actor_ref and len(extra)>=9,(c,len(extra))
  dependency=dict(**projects[k],photos=photos,cameras=stamp(angles),actor=actor_ref,checks=extra,survey=technical)
  dimensions=[];worked=set();active=0
  for i,criterion in enumerate(base['dimensions'],1):
   assert weights[i-1]==criterion['weight']
   item=reviews.get((q,i));status=item['status']if item else '待审'
   if i in (7,8)and not registered:assert status!='通过'
   if item:worked.add(item['reviewer'])
   if status=='通过':counts[i-1]+=1;active+=weights[i-1]
   relevant=['project','layout','cameras','photos','survey']
   if i in (2,3,6,7,8):relevant+=['actor','checks']
   if i in (4,5,7,8):relevant+=['materials','generation']
   dimensions.append(dict(id=i,name=criterion['name'],weight=criterion['weight'],criterion=criterion['criterion'],status=status,locked=status=='通过',version=v,reviewer=item['reviewer']if item else None,dependsOn=relevant,evidence=[item]if item else [],detail=item['result']if item else '尚未取得本版对应分项的独立结论。',retest=item['reason']if item else criterion['retest'],previous=criterion['status']))
  tables[q]=dict(card=c,instance=k,title=base['title'],homepage=base['homepage'],leftNav=links[base['homepage']]['item'],version=v,photos=photos,cameras=stamp(angles),poses=layout['views'],anchors=layout['anchors'],actor=actor_ref,amount=amount,stature=height,shoulder=shoulder,samples=samples,history=fix[c],research=anchors[c],dependency=dependency,reviews=sorted(worked),dimensions=dimensions,inheritance=dict(source='m38',record=stamp(baseline),history=base['reviews'],note='上轮仅做追溯。逐格按独立审查确认的改动范围和复测证据入账。'),signed=signed,published=False,weight=active,complete=active==100,reportCount=len(worked))
 assert len(fingerprints)==65
 group={c:[q for q,t in tables.items()if t['card']==c]for c in selected['yuhang']};assert len(group)==11
 summary=dict(counts=counts,valid=sum(counts),denominator=104,weighted=round(sum(t['weight']for t in tables.values())/13,4),reviewed=sum(any(d['status']!='待审'for d in t['dimensions'])for t in tables.values()),covered=sum(all(tables[q]['reviews'] for q in g)for g in group.values()),assessed=sum(d['status']!='待审'for t in tables.values()for d in t['dimensions']),itemComplete=sum(t['complete']for t in tables.values()),allInstances=sum(all(tables[q]['complete']for q in g)for g in group.values()),signed=11 if signed else 0,published=0,model=11,photos=len(fingerprints),formal=registered,survey=sum(len(t['dependency']['survey'])for t in tables.values()),actor=sum(t['actor']is not None for t in tables.values()))
 result=dict(protocol=old['protocol'],site='yuhang',version=v,summary=summary,projects=projects,prior=stamp(baseline),reviews=meta,tables=tables,final=final)
 stash(dest/'acceptance.json',result)
 print(v,summary,flush=True)
 return result
if __name__=='__main__':collect(sys.argv[1],'--registered'in sys.argv)
