from pathlib import Path
import sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from wetstep import *
from where import *
from levels import *
from sitepack import teach,strip,select_cam
from anchors import metric as footgrid
from array18 import Set,view,span18
def switch(s,m,opened):
 group=next(c for c in bpy.data.collections if c.name.startswith('13C ·'))
 assert len(group.all_objects)>1600,len(group.all_objects)
 assert all(o.get('part','').startswith('maze.')for o in group.all_objects)
 parent=next(c for c in bpy.data.collections if group in list(c.children))
 print('换出原阵',flush=True);bpy.data.batch_remove(ids=list(group.all_objects))
 bpy.data.collections.remove(group)
 print('移除已空集合',flush=True);bpy.data.orphans_purge(do_recursive=True);print('装入阵列',flush=True)
 from array18 import Grove,materials,platforms,veins,span18,grid
 import random
 R=Set(s,'水面桩阵 · 复原','maze');R.extra=m['cameras'];R.zone('maze','13C · 荷叶、台基与升柱')
 N=Grove(R);M=materials();random.seed(87623)
 net=grid.atlas(opened=opened,six=opened)
 pads=platforms(R,N,M);print('复建平台',len(pads),flush=True)
 catalog=veins(R,N,net,M);print('复建渡叶',len(catalog),flush=True)
 banner=span18(R,N,M)
 m['maze']=dict(pads=pads,symbol=list(banner),photoCells=[[list(pt),q]for pt,q in catalog.items()],**grid.export(net))
 bpy.context.view_layer.update()
 print('读入新柱台层',flush=True)
def trigger(s,m,kind):
 if kind in ('maze_six','maze_open'):
  actors=[o for o in s.objects if o.get('part','').startswith('maze.guard')]
  assert len({o['part']for o in actors})==6
  bpy.data.batch_remove(ids=actors)
  m['maze']['state']='19' if kind=='maze_open'else'18/6'
  for c in list(bpy.data.collections):
   if not c.objects and not c.children:bpy.data.collections.remove(c)
  m['rehearsal']=[a for a in m['rehearsal']if a['area']!='guardianward'or kind=='maze_six']
  if kind=='maze_six':
   s['机关']='实机六尊石像已消失，未触发长路。立像的踏石留在原处，石面不铺碎屑。'
  else:
   plates=[o for o in s.objects if o.get('part')=='maze.cross']
   assert len(plates)==4
   plate=min(plates,key=lambda o:o.location.x-o.location.y)
   plate.location.z-=.048;plate['状态']='机关触发后 · 压下'
   for a in m['rehearsal']:
    if a['area']=='mazepost':
     dx=a['origin'][0]-plate.location.x;dy=a['origin'][1]-plate.location.y
     if abs(dx)<.296 and abs(dy)<.296:
      for o in s.objects:
       if o.get('part')=='blocking.mazepost':o.location.z-=.048
      for vec in [a['origin'],*a['joints'].values()]:vec[2]-=.048
   s['机关']='场景19，水桩连成过湖通路。触发后北向45格柱顶接离阵石桥。未改动中央与两岸位置。'
def cloth(s,m,kind):
 c=next(c for c in bpy.data.collections if c.name.startswith('初至沐浴池'))
 c.hide_render=c.hide_viewport=kind!='island_robe'
 assert len(c.all_objects)>0
 if kind=='island_robe':s['池边衣物']='初至时，月白衣和披帛在岸边。另有收衣后的无衣物视图。'
def extra(s,m,k):
 R=Set(s,'勘景 · '+k,k)
 R.extra=m['cameras']
 R.zone('survey','32 · '+k+' 对照与变景机位');R.group('angles','场地区分与总览')
 if k.startswith('tomb'):
  view(R,'mounds_plan',(-1,38.5,29),(-1,38.5,0),33,36.2)
  view(R,'mounds_west',(6.5,34.784,1.625),(-8.202,39.526,.404),27)
  view(R,'mounds_text',(1.411,36.302,.368),(1,37.236,.319),59)
 if k.startswith('island'):
  view(R,'full_chart',(-22,-71,340),(-22,-71,0),39,446)
  view(R,'waterline',(11.186,-219.25,1.114),(-19.6,-198.46,1.3),36)
 for c,z in positions(k).items():
  for direction in dirs:
   src=c+'_'+direction;dest=z+'_'+direction
   original=s.objects[src]
   if dest==src:continue
   assert dest not in s.objects
   ob=original.copy();ob.data=original.data.copy();ob.name=ob.data.name=dest
   R.cur.objects.link(ob)
   R.extra[dest]={**R.extra[src],'camera':dest}
 m['cameras']=R.extra
def entrance(s,m):
 # Duplicate the already measured adult at the entrance to the first causeway.
 import copy
 src=next(c for c in bpy.data.collections if c.name.startswith('mazepost ·'))
 parent=next(c for c in bpy.data.collections if src in list(c.children))
 dest=bpy.data.collections.new('mazestart · 南堤回望与试步');parent.children.link(dest)
 person=copy.deepcopy(next(p for p in m['rehearsal']if p['area']=='mazepost'))
 movement=Vec((-33.67,-112.409,.0285))-Vec(person['origin'])
 for o in src.objects:
  other=o.copy();other.name='堤头 · '+o.name;other['part']='blocking.mazestart'
  other.location+=movement;dest.objects.link(other)
 assert len(dest.objects)>5
 person['area']='mazestart'
 for pt in [person['origin'],*person['joints'].values()]:pt[:]=list(Vec(pt)+movement)
 m['rehearsal'].append(person)
def export(folder,kind,draft=False):
 dst=D/folder;dst.mkdir(exist_ok=True)
 if kind=='tomb_after':
  _,m,s=load('north02','shuiyue_after')
  groups=[c for c in bpy.data.collections if c.name.startswith('新冢 ')]
  assert len(groups)==7
  for c in groups:c.hide_viewport=c.hide_render=False
  alignplants(s)
  s['状态说明']='安葬后。灵月旧墓旁增加七座未生新草的小冢。后院与横向墓道保持畅通。'
 else:
  if not draft and region(kind)!='north':
   cached='open06'if kind=='maze_open'else 'bank07'
   check=read(D/cached/'bank.json')
   assert not check['uncovered']and not any(v.get('events')for v in check.values()if isinstance(v,dict))
   _,m,s=load(cached,'maze_open'if kind=='maze_open'else'island')
   if kind=='maze_six':trigger(s,m,kind)
   entrance(s,m)
  else:
   _,m,s=load('array02','island')
   if region(kind)!='north':
    switch(s,m,kind=='maze_open');treasure(s,m);dressing(s);trigger(s,m,kind)
   alignplants(s)
  print('岸林重排与水道完成',kind,flush=True)
  if draft:
   test(s,kind,dst)
   persist(dst,kind,s,m)
   return
  if region(kind)!='all':strip(s,m,region(kind))
  if kind.startswith('island'):cloth(s,m,kind)
  teach(s)
  s['场地范围']={'all':'整座岛屿、海滩、林径、完整阵法、桃林、桥、宫中各房与后园，按实机地面方向布置。','pond':'海湾北部，含石阵、观音与上岸桥。','north':'桥池、墓道、完整水月宫和南岸桃林。'}[region(kind)]
  m['grid']={name:[[list(pt),list(pos)]for pt,pos in sorted(table.items())]for name,table in footgrid(False).items()}
 m['studyArea']=region(kind);m['site']=kind;s.name=kind
 extra(s,m,kind);bpy.context.view_layer.update()
 select_cam(s,critical(kind))
 persist(dst,kind,s,m)
if __name__=='__main__':
 folder,*names=sys.argv[sys.argv.index('--')+1:]
 import faulthandler
 with (D/(folder+'_speed.txt')).open('w')as track:
  faulthandler.dump_traceback_later(135,repeat=True,file=track)
  try:
   for k in names:export(folder,k.lstrip('~'),k.startswith('~'))
  finally:faulthandler.cancel_dump_traceback_later()