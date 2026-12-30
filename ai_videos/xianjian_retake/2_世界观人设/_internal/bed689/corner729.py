"""用 S5/M001 实走校正朝南出镇和朝东交接的两个口子。两个状态沿用相同施工尺寸。"""
from pathlib import Path
import bpy,bmesh,random,sys,json,shutil,hashlib,math
from mathutils import Vector as V
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
from finish729 import verify,root,tag,read,centre
from revLight700 import sha,save,fingerprint
import lodge,roomlib
def attach(s):
 rng=random.Random(37412)
 roomlib.BASE=V((0,0,0));lodge.BASE=roomlib.BASE
 h=lodge.Theatre(s,s.name=='yuhang_after');h.card='inn'
 h.root=next(c for c in s.collection.children if c.name.split('.')[0]=='房间 · inn')
 h.roots['inn']=h.root;h.anchors['inn']={}
 h.group('eastjoin','东南出镇和东向街口')
 B=h.box
 south=root(s,'对巷小宅 · 檐口、院门与通街')
 east=root(s,'晒衣与沿街竹篱')
 erased=[];rails=[]
 for c,names,low,high,axis,rod in [(south,('小屋篱笆','篱墙扎绳'),9.656,12.343,0,'编篱竹'),(east,('竹篱立竿','草绳扎结'),-17.21,-14.917,1,'横竹')]:
  for o in c.objects:
   if tag(o) in names and low-.035<centre(o)[axis]<high+.035:erased.append(o)
   if tag(o)==rod:
    pts=[o.matrix_world@V(b)for b in o.bound_box]
    a=min(p[axis]for p in pts);b=max(p[axis]for p in pts)
    assert a<low<high<b
    for n,x0,x1 in [('甲',a,low-.051),('乙',high+.051,b)]:
     p=centre(o);q=centre(o);p[axis]=x0;q[axis]=x1
     h.rod('口沿横竹'+n,p,q,.039 if axis==0 else .049,o.data.materials[0],N=12)
    rails.append(o)
 assert len(erased)>34 and len(rails)==4,(len(erased),len(rails))
 n=len(erased)
 bpy.data.batch_remove(ids=tuple(erased+rails))
 bamboo=roomlib.mat('巷口旧竹','887251',.708,style='wood',axis=2)
 tie=roomlib.mat('巷口麻扎','6A5031',.827,style='rush')
 for a in (9.573,12.418):
  h.rod('南篱收头',(a,-26.582,-.03),(a,-26.582,1.529),.075,bamboo,.057,14)
  for z in (.291,.951):
   for t in (-.032,0,.032):
    h.thread('南篱绑扎',[(a+.092*math.cos(i*math.pi/12),-26.582+.092*math.sin(i*math.pi/12),z+t) for i in range(24)],.011,tie,False,True)
 for a in (-17.286,-14.829):
  h.rod('东口收头',(13.699,a,-.03),(13.699,a,1.973),.071,bamboo,.059,14)
  for z in (.441,1.414):
   for t in (-.026,0,.026):
    h.thread('东口扎箍',[(13.699+.083*math.cos(i*math.pi/12),a+.083*math.sin(i*math.pi/12),z+t) for i in range(24)],.011,tie,False,True)
 # The old proxy wing meets the side of the white gatehouse. Keep that edge, stop at the verified eastern line.
 for typ,lo,hi in [('街口侧厢',6.941,9.243),('街口侧檐',6.277,9.594)]:
  ob,=[o for o in s.objects if tag(o)==typ and o.location.x>0]
  assert ob.data.users==1 and not ob.parent
  old=ob.dimensions.x;ob.location.x=(lo+hi)*.5;ob.scale.x*=(hi-lo)/old
 # Remove individual grass or leaf clusters on the new paths. Retain connected stems outside.
 trimmed={}
 for label in ('树后密篁','巷边草和井缝草','砖隙春草'):
  obj=s.objects[label];mesh=obj.data;assert mesh.users==1
  Bm=bmesh.new();Bm.from_mesh(mesh);mx=obj.matrix_world
  hits=set()
  for q in Bm.verts:
   x,y,z=mx@q.co
   if z<2.55 and ((9.475<x<12.786 and -38.4<y<-24.207)or(12.032<x<19.31 and -17.311<y<-14.832)):hits.add(q)
  frontier=list(hits)
  while frontier:
   pt=frontier.pop()
   for edge in pt.link_edges:
    other=edge.other_vert(pt)
    if other not in hits:hits.add(other);frontier.append(other)
  trimmed[label]=len(hits)
  assert len(hits)<.68*len(Bm.verts)
  bmesh.ops.delete(Bm,geom=list(hits),context='VERTS');Bm.to_mesh(mesh);Bm.free();mesh.update()
 print('LEFT CLEAR',n,trimmed,flush=True)
 floor=[x.data.materials[0]for x in root(s,'门前青石与碎砖').objects if tag(x)=='青石街砖']
 assert len(floor)>=490
 rock=h.C['tile'];plaster=roomlib.mat('旧灰外墙','A1947B',.862,style='stone')
 B('南口路芯',11.082,-32.367,-.113,4.456,11.389,.126,rock,.005)
 B('东街压口条石',14.997,-16.04,-.053,.644,2.504,.112,rock,.008)
 # Between the last forecourt slab (y=-26.819) and cross street (y=-38.056).
 for j in range(17):
  for i in range(5):
   x=9.558+i*.682+.116*(j%2)
   B('南口路面',x,-27.151-j*.661,-.058+rng.uniform(-.001,.001),.674,.651,.109,rng.choice(floor),.007,(0,0,rng.uniform(-.005,.005)))
 for j in range(4):
  for i in range(7):
   x=15.41+i*.662
   B('东口路面',x,-15.351-j*.621,-.064+rng.uniform(-.001,.001),.653,.614,.111,rng.choice(floor),.007,(0,0,rng.uniform(-.004,.004)))
 # Continuous clay lane shoulder. The handoff line is before the proxy screen.
 B('南巷余墙',12.914,-32.504,1.455,.31,10.841,3.006,plaster,.013)
 for j in (-1,1):B('南巷小檐',12.922+.177*j,-32.512,3.041,.438,11.24,.135,rock,.013,(0,j*.319,0))
 for j in range(5):
  y=-27.617-j*2.343
  B('南巷泥墩',12.656,y,1.445,.212,.245,3.015,plaster,.012)
  B('南巷抱石',12.627,y,.216,.323,.338,.452,rock,.017)
 for j in range(18):
  B('东南收边石',12.563,-27.37-j*.602,.132,.187,.589,.267,rock,.011)
 for zz in (.453,1.281,2.134,3.817):
  B('南接侧枋',9.264,-33.859,zz,.074,5.895,.091,'旧',.008)
 for y in (-30.998,-33.9,-36.732):
  B('石巷明柱',9.306,y,2.512,.139,.163,5.072,'柱',.007)
  B('踏脚墩',9.313,y,.246,.252,.233,.494,rock,.016)
 # Film extension. Move the complete east shop front together, including steps and hardware.
 old_edge=8.4455;delta=5.68;shop=[]
 expected={'横街远铺':1,'横街远铺檐':1,'横街暗红板门':9,'铺面铺地':6,'铺窗芯':2,'铺窗棂':18,'铺窗横叶':6,'檐边柱':2,'铺门抱框':2,'铺面石墩':2,'门边横楣':2,'挂檐枋':1,'门头椽':14,'横街门阶':1,'铺门钉座':2}
 for o in list(s.objects):
  if tag(o) in expected and centre(o).x>6.45 and centre(o).y<-35.96:
   assert not o.parent
   shop.append(o.name);o.location.x+=delta
 from collections import Counter
 assert dict(Counter(n.split('.')[0] for n in shop))==expected,Counter(n.split('.')[0] for n in shop)
 print('EAST FRONT SET BACK',len(shop),delta,flush=True)
 for j in range(5):
  for i in range(19,25):
   x=-1.142+i*.624
   B('横街接缝青石',x,-38.375-j*.648,-.062+rng.uniform(-.001,.001),.614,.637,.116,rng.choice(floor),.009)
 # The former shop stood on the corner. Return its outer flank to the new wall without blocking the bend.
 B('街角短墙',13.518,-36.929,1.429,1.308,.217,2.972,plaster,.011)
 for sign in (-1,1):B('街角挑瓦',13.53,-36.929+sign*.138,2.929,1.371,.395,.115,rock,.009,(-sign*.283,0,0))
 h.light('出镇散射',(10.177,-30.871,5.812),(11.216,-31.358,.152),687,(1.,.916,.804),3.252)
 s['街口说明']='门前朝外左手为实机东南通道。向南从 X=10.95 穿篱直通横街，至 Y=-39.471 转西。向东沿 Y=-16.03 经篱门接街。西南巷只为取景补景，不能替代游戏向东南的出口。'
 return dict(removed=n,rails=4,trimmed=trimmed,south=[10.95,-26.58,0],east=[13.69,-16.03,0],setback=dict(metres=delta,objects=shop),endpoints=[[6.41,-39.471,0],[18.348,-16.03,0]],scope='穿篱与东西关系来自实机，尺度、横街和屋檐按影视搭建。')
def make(v,k):
 assert v in ('m46','m47') and k in ('yuhang','yuhang_after')
 src=R/'m44';d=R/v;d.mkdir(exist_ok=True)
 game=R/'729/east'
 evidence=read(game/'source.json')
 for key in ('101','102','103'):
  f=game/'game'/('south'+key)/'walk.json'
  assert evidence['walks'][key]==sha(f)and any(i['v']>=51 and i['u']==int(key)for i in read(f))
 for f in ('pins.json','store_pins.json','bed_module689.blend','store_module689.blend','continuous_grain.json'):
  if not (d/f).exists():shutil.copyfile(src/f,d/f)
  assert sha(src/f)==sha(d/f)
 ref=read(src/(k+'_daylight.json'));file=src/(k+'_689.blend');dest=d/file.name
 assert sha(file)==ref['project'] and not dest.exists()
 bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
 s=bpy.context.scene;bpy.context.view_layer.update()
 layout=read(src/(k+'_layout.json'))
 changes=attach(s)
 bpy.context.view_layer.update()
 for c,card in layout.items():
  for n,*pos in card['anchors'].values():assert (s.objects[n].location-V(pos)).length<.002,n
  for name,cam in card['views'].items():assert (s.objects[cam['camera']].location-V(cam['eye'])).length<.002,cam['camera']
 for f in src.glob(k+'_*.json'):
  if k=='yuhang'and f.name.startswith('yuhang_after_'):continue
  if f.name.endswith('views.json')or f.name in (k+'_delta.json',k+'_layout.json'):shutil.copyfile(f,d/f.name)
 sig=fingerprint(s);bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False);s=bpy.context.scene;bpy.context.view_layer.update()
 assert fingerprint(s)==sig and s.name==k
 packs={Path(bpy.path.abspath(lib.filepath)).name:hashlib.sha256(lib.packed_file.data).hexdigest()for lib in bpy.data.libraries}
 assert packs==ref['packs']
 changes['positions']=verify(s)
 save(d/(k+'_daylight.json'),dict(original=sha(file),project=sha(dest),objects=len(s.objects),geometry=sig,profile='东南穿篱及东向石道',program=sha(Path(__file__)),packs=packs,desk=sha(d/(k+'_layout.json')),controls=ref['controls'],changes=changes,originalWalk=sha(game/'source.json')))
 print('READY',k,sig,flush=True)
if __name__=='__main__':make(*sys.argv[sys.argv.index('--')+1:])
