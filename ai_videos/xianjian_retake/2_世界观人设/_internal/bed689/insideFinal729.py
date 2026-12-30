"""室内定装修订。冻结上一版，保持同世界坐标和既有物件，增加厨窗下的阻火砖、护板与四只黑铁锅盖。"""
import bpy,sys,math,hashlib,json,shutil
from pathlib import Path
from mathutils import Vector as V
from math import pi,sin,cos
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
import roomlib,lodge,joineryFinal729,weather729
from finish729 import verify,tag,read,centre
from finishCourtyard729 import sigrows
from revLight700 import sha,save,fingerprint
def back(h,s):
 h.card='kitchen';h.root=next(c for c in s.collection.children if c.name.split('.')[0]=='房间 · kitchen')
 h.roots[h.card]=h.root;h.anchors[h.card]={}
 wall=h.group('assembly','双联窗护壁和挡火砖',True)
 # Fixed sill, jambs and lintels sit inside the kitchen side of the original partition.
 x0,x1=-12.455,-6.091;z0,z1=0.,3.147
 def panel(n,x,r,z,w,m='柜',y=-1.165,d=.079,edge=.003):
  assert r>x and w>z
  return h.box(n,.5*(x+r),y,.5*(z+w),r-x,d,w-z,m,edge)
 panel('厨窗边护墙',x0,-11.342,z0,z1)
 panel('厨窗边护墙',-6.916,x1,z0,z1)
 panel('厨窗眉板',-11.342,-6.916,2.425,z1)
 panel('厨窗下墙',-11.342,-6.916,0.,.721)
 panel('厨窗夹梃',-9.150,-9.108,1.111,2.425,'旧')
 panel('移窗腰枋',x0,x1,2.442,2.573,'旧',-1.24,.069,.008)
 for x in (x0+.068,-11.417,-6.846,x1-.069):
  panel('厨窗边柱',x-.058,x+.058,0.,3.142,'柱',-1.243,.074,.008)
 stone=s.objects['旧窑砖'].material_slots[0].material
 panel('灶背砖缝',-11.342,-6.916,.721,1.111,stone,-1.147,.072,.002)
 for j in range(4):
  left=-11.342
  while left<-6.917:
   right=min(-6.916,left+(.158 if left<-11.34 and j%2 else .316))
   if right-left>.007:
    panel('灶背挡火砖',left+.002,right-.002,.722+j*.0975,.816+j*.0975,stone,-1.204,.042,.0021)
   left=right
 h.group('iron','灶上铸铁盖与双耳',True)
 rims=sorted([o for o in s.objects if tag(o)=='铸铁锅'],key=lambda q:q.location.x)
 assert len(rims)==4
 lid=roomlib.mat('灶用旧铸铁','45413E',.417,.712)
 for i,pot in enumerate(rims):
  x,y,z=pot.location
  z+=.124
  cover=h.lathe('锅盖',x,y,z,[(-.003,.327),(-.001,.339),(.003,.341),(.007,.338),(.009,.32),(.015,.302),(.041,.238),(.057,.177),(.068,.109),(.073,.056),(.074,.022)],lid,56)
  # Handles lie across the lid as in the hero still, small variations from use.
  cover['对应锅']=pot.name
  a=[-.127,.127,-.213,.069][i]
  h.thread('锅钮',[(x+t*cos(a),y+t*sin(a),z+v)for t,v in ((-.06,.071),(-.061,.095),(-.047,.117),(.035,.118),(.055,.107),(.061,.071))],.0094,lid,True)
  for side in (-1,1):h.lathe('锅盖铆头',x+side*.059*cos(a),y+side*.059*sin(a),z+.071,[(0,.017),(.006,.018),(.01,.012)],lid,14)
 h.group('sunspot','院侧进深处的斜光')
 h.light('厨门斜入光',(-10.961,-8.736,2.151),(-9.672,-5.264,.39),571,(1.,.712,.471),.115,kind='SPOT',angle=.861)
 return [o.name for o in wall.objects]
def lights(s):
 record={}
 def adjust(o,factor):
  before=o.data.energy
  o.data.energy*=factor
  record[o.name]=[before,o.data.energy]
 for o in s.objects:
  if o.type!='LIGHT'or o.library or o.data.library:continue
  n=tag(o);z=o.location.z
  if n=='灶台窗光':adjust(o,.812)
  elif n=='厨下软光':adjust(o,.86)
  elif n=='大堂 · 青砖返照':adjust(o,.654)
  elif n=='回廊 · 高窗漫射':adjust(o,.818)
  elif n=='窗前软光' and z<3:
   adjust(o,.724 if o.location.x<0 else .811)
  elif n=='近门回光':adjust(o,.825 if z<3 else 1.233)
  elif n=='床头回光' and z>4:adjust(o,1.263)
  elif n in ('lower · 纸窗反照','annex · 纸窗反照'):adjust(o,.842)
  elif n=='楼上反光':adjust(o,.809)
 return record
def clear_eaves(s):
 leaves=s.objects['街后深浅叶团']
 assert len(leaves.data.vertices)==776415 and leaves.data.users==1 and leaves.matrix_world.is_identity
 count=9*5*119*5
 results=[]
 for index,base,dx in [(0,(-13.209,-14.234,-.15),-6.9),(11,(-13.749,-4.25,-.15),-5.9),(12,(17.291,-4.003,-.15),1.7)]:
  trunk=s.objects['街后香樟'+('.%03d'%index if index else '')]
  assert (trunk.location-V(base)).length<.001
  pieces=[trunk]
  for i in range(9*index,9*index+9):
   for stem in ('街后老枝','街后枝梢'):
    part=s.objects[stem+('.%03d'%i if i else '')]
    assert (part.location.xy-trunk.location.xy).length<3.6
    pieces.append(part)
  for obj in pieces:
   assert not obj.parent and obj.data.users==1
   obj.location.x+=dx
  start=index*count
  xs=[]
  for vertex in leaves.data.vertices[start:start+count]:
   vertex.co.x+=dx
   xs.append(vertex.co.x)
  assert len(xs)==count and (max(xs)<-14.92 or min(xs)>13.42)
  results.append(dict(trunk=trunk.name,delta=[dx,0,0],origin=base,position=list(trunk.location),pieces=[o.name for o in pieces],leaves=[start,start+count],x=[min(xs),max(xs)]))
 leaves.data.update()
 bpy.context.view_layer.update()
 return results
def make(v,k):
 assert v in ('m50','m51') and k in ('yuhang','yuhang_after')
 d=R/v;src=R/'m48';d.mkdir(exist_ok=True)
 file=src/(k+'_689.blend');dest=d/file.name;ref=read(src/(k+'_daylight.json'))
 assert not dest.exists() and sha(file)==ref['project']
 assert all(sha(R/n)==digest for n,digest in ref['programs'].items())
 for name in ('pins.json','store_pins.json','bed_module689.blend','store_module689.blend','continuous_grain.json','selection.json','variants.json','photo729.json'):
  if not (d/name).exists():shutil.copyfile(src/name,d/name)
  assert sha(src/name)==sha(d/name)
 for p in src.glob(k+'_*.json'):
  if k=='yuhang'and p.name.startswith('yuhang_after_'):continue
  if p.name.endswith(('views.json','_layout.json','_delta.json')):shutil.copyfile(p,d/p.name)
 bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
 s=bpy.context.scene;bpy.context.view_layer.update()
 assert fingerprint(s)==ref['geometry'] and len(s.objects)==ref['objects'] and s.name==k
 before=sigrows(s)
 grove=clear_eaves(s)
 moved={name for tree in grove for name in tree['pieces']}
 after_move=sigrows(s)
 assert {n for n,row in before.items() if after_move[n]!=row}==moved
 print('GROVE',len(moved),[p['x'] for p in grove],flush=True)
 roomlib.BASE=V((0,0,0));lodge.BASE=roomlib.BASE
 h=lodge.Theatre(s,k=='yuhang_after')
 print('ORIGINAL',s.name,len(before),flush=True)
 panel=back(h,s)
 print('BACK',len(panel),flush=True)
 info=joineryFinal729.dress(s);info['lights']=lights(s);info['kitchen']=panel
 bpy.context.view_layer.update()
 after=sigrows(s)
 assert all(after[n]==row for n,row in after_move.items())
 info['grove']=grove
 added=sorted(after.keys()-before.keys());info['new']=added
 info['source']=ref['project'];info['originalGeometry']=ref['geometry']
 print('SCENE',len(added),len(s.objects),len(info['lights']),flush=True)
 layout=read(d/(k+'_layout.json'))
 assert sha(d/(k+'_layout.json'))==ref['desk']
 for c,card in layout.items():
  for label,(n,*pos)in card['anchors'].items():assert math.dist(s.objects[n].location,pos)<.002,(label,n,pos,list(s.objects[n].location))
  for name,cam in card['views'].items():assert (s.objects[cam['camera']].location-V(cam['eye'])).length<.002,cam['camera']
 sig=fingerprint(s);bpy.context.preferences.filepaths.save_version=0
 s['后厨 · 陈设']='背灶双联内窗。灶上四只黑铁盖。按锅盖的对应锅属性分组取用。铁盖与手部接触、火源交互由使用方试排。'
 print('SAVE',sig,flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False)
 s=bpy.context.scene;bpy.context.view_layer.update()
 actual=sigrows(s)
 if actual!=after:
  save(d/(k+'_mismatch.json'),{n:[actual.get(n),after.get(n)]for n in actual.keys()|after.keys()if actual.get(n)!=after.get(n)})
 assert actual==after and s.name==k and fingerprint(s)==sig
 for label,material in info['assignment'].items():assert s.objects[label].material_slots[0].material.name==material,label
 packs={Path(bpy.path.abspath(lib.filepath)).name:hashlib.sha256(lib.packed_file.data).hexdigest()for lib in bpy.data.libraries}
 assert packs==ref['packs']
 save(d/(k+'_finish.json'),info)
 changes=ref['changes'];changes['positions']=verify(s);changes['inside']={n:q for n,q in info.items()if n not in ('assignment','new','kitchen')}
 scripts={**ref['programs'],**{p.name:sha(p) for p in [Path(__file__),R/'joineryFinal729.py']}}
 save(d/(k+'_daylight.json'),dict(original=sha(file),project=sha(dest),objects=len(s.objects),geometry=sig,profile='雨后井院、厨下斜照与内景木石',program=scripts[Path(__file__).name],programs=scripts,packs=packs,desk=sha(d/(k+'_layout.json')),controls=ref['controls'],changes=changes,originalWalk=ref['originalWalk'],finish=sha(d/(k+'_finish.json'))))
 print('READY',k,sha(dest),flush=True)
if __name__=='__main__':make(*sys.argv[sys.argv.index('--')+1:])
