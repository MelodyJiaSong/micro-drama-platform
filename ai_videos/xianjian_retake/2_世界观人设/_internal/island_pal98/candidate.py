"""以在用强类型目录为准。默认离线验算，只有 --apply 可以增量登记本区域。"""
from stock import *
from increment import *
import northinfo as north
import argparse
get=north.get
def address(f):return f.resolve().relative_to(Path.cwd()).as_posix()
def writeonce(f,obj):
 if f.exists():
  if get(f)!=obj:raise RuntimeError('发布凭证不可覆盖，使用新版本 '+str(f))
 else:dump(f,obj)
def ref(f):return dict(path=address(f),sha256=sha(f))
def safeappend(rows,obj,allow_modify=False):
 key=obj['id']
 for row in rows:
  if row['id']==key:
   if row!=obj and not allow_modify:
    assert row['sha256']==obj['sha256']and row['path']==obj['path'] and row.get('photo')==obj.get('photo') and row['sources']==obj['sources'],key
   if allow_modify and row!=obj:
    assert row['status']=='candidate'and obj['status']=='candidate'and key.startswith('xl98_'),key
    assert row['sha256']==obj['sha256']and row['path']==obj['path']
    row.update(obj)
   return link(row)
 rows.append(obj)
 return link(obj)
class Editing:
 def __init__(self,label,instances,require_all=True):
  self.tag=label;_,self.raw=read_live();self.original=[json.loads(a)for a in self.raw]
  self.library,self.tree=copy.deepcopy(self.original)
  assert self.library==reg,'读取期间发生变化，请复算'
  self.docs=self.library['buildings'];self.env=self.library['environments'];self.nodes=self.tree['nodes']
  self.inst=instances;self.allowed={'isles'};self.cards=set()
  self.test=retry_locked(stock,instances);assert not self.test['errors']
  self.views=self.test['byInstance']
  for k in instances:
   for c,views in self.views[k].items():
    self.cards.add(c)
    if require_all:assert all(views.values()),(k,c,[v for v in views if not views[v]])
    assert views['正向'],c
  for img in self.test['assets']:safeappend(self.library['assets'],img)
  self.coords={};self.projects={};self.lods={};self.evidence={}
 def add(self,f,role,subject,title,sources,kind='plan',rev=None):
  assert f.exists() and f.stat().st_size
  target=f.resolve()
  assert target.is_relative_to(root)
  record=ref(f);identifier='_'.join(['xl98',subject,role,record['sha256'][:12]])
  prev=next((r for r in self.library['assets']if r['id']==identifier),None)
  if prev and prev['path']!=record['path']:
   assert prev['sha256']==record['sha256']and rev and rev!=prev['version']
   identifier+='_'+rev
  sources=list({v['id']:v for v in sources}.values())
  obj=dict(id=identifier,version=rev or self.tag,category='背景',subject=subject,title=title,kind=kind,slot=kind,status='candidate',sources=sources,**record)
  return safeappend(self.library['assets'],obj,True)
 def package(self,inst,folder,cams,doc,layout,comment,environment,base=None):
  parent=official(inst);title=self.docs[parent]['title'];zone=self.nodes[parent]
  cards=members(inst);assert set(cams)==set(cards)==set(doc)==set(self.views[inst])
  lead=title+' · '+comment
  control=folder/(inst+'_technical.json');test=get(control)
  assert 'cast' in test and not test['issues']and not test.get('dependencies'),str(control)
  lp=folder/'lod'/inst/'inspection.json';lod=get(lp)
  ident=lod['levels']['0'];scene=ident['scene']
  assert not lod['issues']and not ident['libraries']and not ident['unpacked']and lod['project']==test['project']==ident['sha256']
  assert all(v in test['verifiedCameras']for v in cams.values())
  anchors=get(folder/(inst+'_anchors.json'))
  assert anchors['project']==test['project']and anchors['scene']==scene
  for card,row in doc.items():
   for v in row['views'].values():assert v['camera']in anchors['cameras']
  m=[self.views[inst][card]['正向']for card in cards]
  if base:m+=[base]
  blender=self.add(folder/(inst+'.blend'),'set',inst,lead+' · 连续勘景工程',m,'geometry',folder.name)
  assert blender['sha256']==lod['project']
  self.projects[inst]=blender
  plan=self.add(layout,'layout',inst,lead+' · 陈设及机位实测',[blender],rev=folder.name)
  refs={'LOD0':blender}
  for i in (1,2,3):
   row=lod['levels'][str(i)]
   z=self.add(Path(row['file']),'lod'+str(i),inst,lead+' · 分级 LOD'+str(i),[blender],'geometry',folder.name)
   assert z['sha256']==row['sha256']
   refs['LOD'+str(i)]=z
  seen=self.add(lp,'levels',inst,lead+' · 四档实开与比对',list(refs.values()),rev=folder.name)
  self.lods[inst]=refs
  self.allowed.add(parent)
  zone['states'][inst]=dict(project=blender,inherits=parent if parent!=inst else None,lod=refs,evidence=seen)
  self.docs[inst]=dict(site=parent,title=title,state=comment,layout=plan,blender=blender,cameras=cams,scene=scene)
  for c in cards:
   e=self.env[c];l=self.views[inst][c]
   fields=dict(instance=inst,layout=plan,inspection=None,deck=e['deck'],card=c,title=e['title'],master=l['正向'],views=l,materials=doc[c]['materials'],anchors=list(doc[c]['anchors']),blender=blender,simulation='已校准',limitations=environment,status='pending')
   if parent==inst:
    assert e['instance']==inst
    prev=e
   else:
    assert e['instance']==parent
    prev=e.setdefault('variants',{}).setdefault(inst,{})
    fields['title']=e['title']+' · '+comment
   if prev.get('status')=='current'or prev.get('inspection'):raise RuntimeError('不改动已验收的 '+c)
   prev.update(fields)
  print(inst,'核实模型与视角',len(cams),scene,flush=True)
 def locate(self,frames,notes):
  self.coords.update(frames)
  for key,(center,span)in frames.items():
   self.allowed.add(key)
   n=self.nodes[key];up=n['parent']
   xyz=self.coords[up][0] if up!='world'else [0,0,0]
   n['placement']=dict(origin=north.distance(center,xyz),size=span,yaw=0)
   if key in notes:
    n['observed'],n['design'],n['built'],n['reference']=notes[key]
 def passage(self,left,right,kind,xyz,width,height,proof):
  local=[north.distance(xyz,self.coords[n][0])for n in (left,right)]
  new=dict(start=left,end=right,kind=kind,startPoint=local[0],endPoint=local[1],width=width,height=height,evidence=proof)
  for v in self.tree['passages']:
   if ids('passages',v)==ids('passages',new):
    if not v['evidence']['id'].startswith('xl98_'):raise RuntimeError('不覆盖其他通路')
    v.update(new);return
  self.tree['passages'].append(new)
 def retain_history(self):
  # Replaced state masters and their unused edit trees remain in the catalogue.
  # Never change art, sources, existing approvals, or anything from another package.
  active={r['id']for r in self.test['assets']}
  stale=set()
  rows=self.library['assets']
  for row in rows:
   p=row.get('photo')or {}
   if p.get('instance')not in self.inst or row['subject']not in self.cards or row['status']=='retired':continue
   if p.get('stateSource')and p['stateSource']!=self.env[row['subject']]['views'][p['view']]:stale.add(row['id'])
   if p.get('cameraSource'):
    source=next(a for a in rows if a['id']==p['cameraSource']['id'])
    if p['cameraSource']!=self.env[source['subject']]['master']:stale.add(row['id'])
  while True:
   prev=len(stale)
   for row in rows:
    p=row.get('photo') or {}
    if not p or row['status']=='retired':continue
    if any(r['id']in stale for r in row['sources'])or (p.get('basis')or {}).get('id')in stale:stale.add(row['id'])
   if len(stale)==prev:break
  if not stale:return
  assert not active & stale,(active & stale)
  for row in rows:
   if row['id'] not in stale:continue
   assert row['status']=='candidate' and not row.get('inspection') and row['id'].startswith('xl98_')and row['photo']['instance'] in self.inst and row['subject']in self.cards
   assert Path(row['path']).resolve().is_relative_to(root/'photos')
   row['status']='retired'
  print('换稿保留旧状态原件及原始来源',len(stale),flush=True)
 def finish(self,publish):
  self.retain_history()
  documents=[self.library,self.tree]
  restrict(self.original,documents,set(self.inst),self.cards,self.allowed)
  return apply(self.raw,documents,publish,self.tag)
def palace(doctag,versions,commit=False,strict=True):
 inst=list(versions);edit=Editing(doctag,inst,strict)
 assert set(edit.nodes['shuiyue']['states']).issubset(inst)
 a={};summary={};controls={}
 for k,v in versions.items():
  parent=root/v;cards=members(k)
  measure=a[k]=get(parent/(k+'_anchors.json'))
  tech=get(parent/(k+'_technical.json'));s=get(parent/(k+'_scout.json'))
  assert tech['project']==s['project']==measure['project']
  cams={c:key_of(k,c)for c in cards}
  layout=parent/(k+'_map.json')
  doc=north.mapdata(layout,k,cards,measure,cams)
  evals=north.checkgrid(parent,k,tech,s,layout)
  label={'shuiyue':'首访 · 宫内尚安','shuiyue_after':'遇袭后 · 安葬前','shuiyue_cut':'借药 · 临时陈设','shuiyue_wedding':'喜房 · 临时陈设'}[k]
  comment=north.limits+{'shuiyue_after':north.after,'shuiyue_cut':'临时布置为美术推定，实机原状另存于常态。池北挂临时药板，铜镜改挂南墙。三组双层药架的总数是根据丹房样式所作的推断。','shuiyue_wedding':'夜间陈设方案加设红幔与烛台，榻、硬枕、通门与侧室一致。整幅帷帐与烛台为美术推定，实机原状另存于常态。'}.get(k,'')
  edit.package(k,parent,cams,doc,layout,label,comment,None if k=='shuiyue'else edit.projects['shuiyue'])
  controls[k]=tech['opening']
  summary[k]=dict(project=tech['project'],measure=ref(parent/(k+'_technical.json')),coordinates=ref(parent/(k+'_anchors.json')),survey=ref(parent/(k+'_evaluation.json')),openings=tech['opening'])
  for area,c in north.coll.items():assert c in measure['collections']
 sub='inner.level1';nodes=edit.nodes
 nodes.setdefault(sub,dict(parent='inner',title='内殿地面层',site='shuiyue',area=None,kind='楼层',modules=[],collections={},states={}))
 for zone,c in north.coll.items():
  n=nodes['shuiyue.'+zone]
  if n['kind']=='房间':n['parent']=sub
  n['collections']={k:c for k in inst}
 edit.locate(north.origin,north.notes)
 fixed=root/'measurements';fixed.mkdir(exist_ok=True)
 proof=fixed/('portals_'+doctag+'.json')
 writeonce(proof,dict(units='m',origin='正门槛',axis='东 X，北 Y，上 Z',projects=summary,links=north.door))
 loc=edit.add(proof,'portals','shuiyue','水月宫 · 各实例门洞实测',list(edit.projects.values()))
 for name,ends in north.door.items():
  refdoor=controls['shuiyue'][name]
  assert all(m[name]['at']==refdoor['at']and abs(m[name]['width']-refdoor['width'])<.002 and abs(m[name]['height']-refdoor['height'])<.002 for m in controls.values())
  edit.passage('shuiyue.'+ends[0],'shuiyue.'+ends[1],'门',refdoor['at'],refdoor['width'],refdoor['height'],loc)
 return edit.finish(commit)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--wedding');p.add_argument('--dressing');p.add_argument('version');p.add_argument('--apply',action='store_true');p.add_argument('--test-partial',action='store_true')
 p.add_argument('--after')
 args=p.parse_args()
 assert not(args.apply and args.test_partial)
 versions={'shuiyue':args.version,'shuiyue_after':args.after or args.version}
 if args.dressing:versions.update(shuiyue_cut=args.dressing,shuiyue_wedding=args.wedding or args.dressing)
 palace(args.version+''.join('_'+n for n in [args.after,args.dressing,args.wedding]if n),versions,args.apply,not args.test_partial)
 if args.apply:
  current=get(root/'deliveries.json')
  current.update(versions)
  dump(root/'deliveries.json',current)
