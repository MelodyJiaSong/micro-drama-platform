"""调整可见实物、石板、灯具与基准镜头。只另存副本，保留前序网格和复测证据。"""
import bpy,sys,json,hashlib,math,random,shutil
from pathlib import Path
from mathutils import Vector as V
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
from revLight700 import sha,save,fingerprint
from lens729 import tune,angles
read=lambda p:json.loads(p.read_bytes())
def root(s,name):return next(c for c in s.collection.children_recursive if name in c.name)
def tag(o):return o.name.split('.')[0]
def centre(o):
 return o.matrix_world@(sum((V(k)for k in o.bound_box),V())*.125)
def repair(s):
 courtyard=root(s,'墙角青苔、雨后瓦迹、沿阶草')
 shifted=[]
 for o in courtyard.objects:
  if tag(o)in ('提梁','提梁铆钉','提梁手握','井石苔痕'):
   assert not o.parent and centre(o).x<1.
   o.location.x+=8.24
   shifted.append(o.name)
 assert len(shifted)==5,shifted
 plant=next(x for x in courtyard.objects if tag(x)=='巷边草和井缝草')
 assert len(plant.data.vertices)%5==0
 n=0
 for i in range(0,len(plant.data.vertices),5):
  if math.dist(plant.data.vertices[i].co.xy,(-.72,-20.731))>1.35:continue
  for j in range(5):
   u=plant.data.vertices[i+j]
   u.co.x+=8.24
   u.co.z=.23*u.co.z-.009
  n+=1
 plant.data.update()
 print('WELL',shifted,n,flush=True)
 assert n>1
 g=root(s,'门前青石与碎砖')
 tiles=[a for a in g.objects if tag(a)=='青石街砖']
 fillings=[]
 for j in range(20):
  y=-12.864-j*.716
  for i in range(25):
   x=-13.51+i*1.159+.575*(j%2)
   if math.hypot(x+.72,y+20.731)>=.64:continue
   t=min(tiles,key=lambda o:math.dist(o.location.xy,(x,y)))
   if math.dist(t.location.xy,(x,y))<.03:continue
   a=t.copy();a.data=t.data.copy();g.objects.link(a)
   a.location.x=x;a.location.y=y;fillings.append(a.name)
 print('PAVING',fillings,flush=True)
 loft=root(s,'廊上盆花与竹盘')
 parts=[]
 for o in loft.objects:
  if o.type in ('LIGHT','CAMERA'):continue
  p=centre(o)
  if p.x<9.71:continue
  assert abs(p.x-10.855)<.734 and -2.84<p.y<-1.364, (o.name,list(p))
  assert not o.parent
  parts.append(o)
 assert len(parts)>=12 and len([o for o in parts if tag(o)=='斜托'])==2
 assert any(tag(o)=='花架托板' for o in parts)
 assert any(tag(o)=='陶盆' for o in parts)
 for o in parts:o.location.x-=18.237
 bpy.context.view_layer.update()
 print('TURN',len(parts),[list(centre(o))for o in parts if tag(o)in ('陶盆','花架托板')],flush=True)
 return dict(pail=shifted,blades=n,paving=fillings,planter=[o.name for o in parts])
def verify(s):
 c=root(s,'墙角青苔、雨后瓦迹、沿阶草')
 for o in c.objects:
  if tag(o)in ('提梁','提梁手握','提梁铆钉'):
   p=centre(o);assert math.dist(p.xy,(7.804,-20.041))<.215 and 1.13<p.z<1.57
  if tag(o)=='井石苔痕':assert math.dist(centre(o).xy,(7.52,-20.731))<.19
 pots=[o for o in root(s,'廊上盆花与竹盘').objects if tag(o)=='陶盆']
 assert len(pots)==3 and all(abs(x-o.location.x)<.001 for x,o in zip((-7.382,.353,8.508),sorted(pots,key=lambda a:a.location.x)))
 assert all(math.dist(centre(o).xy,o.location.xy)<.01 for o in pots)
 return [dict(name=o.name,at=list(o.location))for o in pots]
def surface(m,w):
 g=m.node_tree;L=g.links
 bs=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
 old=bs.inputs['Base Color'].links[0].from_socket
 def add(t,x,y):
  n=g.nodes.new('ShaderNode'+t);n.location=(x,y);return n
 geo=add('NewGeometry',-991,-821)
 grain=add('TexNoise',-703,-815)
 grain.inputs['Scale'].default_value=11.874 if not w else 29.124
 grain.inputs['Detail'].default_value=6.72;grain.inputs['Roughness'].default_value=.732
 L.new(geo.outputs['Position'],grain.inputs['Vector'])
 rain=add('TexNoise',-696,-1195)
 rain.inputs['Scale'].default_value=.976;rain.inputs['Detail'].default_value=6.39
 L.new(geo.outputs['Position'],rain.inputs['Vector'])
 hue=add('HueSaturation',-142,541)
 L.new(old,hue.inputs['Color']);hue.inputs['Saturation'].default_value=.281 if not w else .664
 hue.inputs['Value'].default_value=.737 if not w else .954
 patina=add('ValToRGB',-456,-822)
 e=patina.color_ramp.elements
 e[0].position=.248;e[1].position=.753
 e[0].color=(.139,.173,.148,1)
 e[1].color=(1.437,1.487,1.52,1)
 e.new(.51).color=(.781,.892,.968,1)
 L.new(grain.outputs['Fac'],patina.inputs[0])
 tone=add('MixRGB',525,580);tone.blend_type='MULTIPLY'
 tone.inputs[0].default_value=.958
 L.new(hue.outputs[0],tone.inputs[1]);L.new(patina.outputs[0],tone.inputs[2]);L.new(tone.outputs[0],bs.inputs['Base Color'])
 rough=add('ValToRGB',-250,-1156)
 e=rough.color_ramp.elements;e[0].position=.31;e[1].position=.644
 e[0].color=(.246,.246,.246,1);e[1].color=(.878,.878,.878,1)
 L.new(rain.outputs['Fac'],rough.inputs[0]);L.new(rough.outputs[0],bs.inputs['Roughness'])
 bs.inputs['Specular IOR Level'].default_value=.362
 scar=add('Bump',695,-746)
 scar.inputs['Distance'].default_value=.016 if not w else .012
 scar.inputs['Strength'].default_value=.612
 L.new(grain.outputs['Fac'],scar.inputs['Height'])
 if bs.inputs['Normal'].is_linked:L.new(bs.inputs['Normal'].links[0].from_socket,scar.inputs['Normal'])
 L.new(scar.outputs['Normal'],bs.inputs['Normal'])
def mood(s):
 mats={o.data.materials[0]:tag(o)=='叠砌井砖' for o in root(s,'房间 · inn').all_objects if tag(o)in ('青石街砖','叠砌井砖')}
 for m,w in mats.items():surface(m,w)
 print('STONE',len(mats),flush=True);assert len(mats)>=13
 for zone in ['lower','annex','loft']:
  for o in root(s,'房间 · '+zone).all_objects:
   if o.type!='LIGHT' or o.library:continue
   if zone in ('lower','annex'):
    for mark,ratio in [('床头回光',.55),('近门回光',.544),('窗前软光',.728),('窗格漫射',.74),('纸罩下光',.626),('纸窗反照',.76)]:
     if mark in o.name:o.data.energy*=ratio
   if zone=='loft' and '斜过栏杆的晨光'in o.name:
    o.data.energy=11688.
    o.data.spot_size=1.129;o.data.spot_blend=.791
    o.location=(8.24,-11.46,6.134)
    o.rotation_euler=(V((.527,-1.27,3.66))-o.location).to_track_quat('-Z','Y').to_euler()
 for o in s.objects:
  if o.type!='LIGHT' or o.library:continue
  if tag(o)in ('院中回光','门前浮光','檐口树影','井台树影','井边反光'):
   o.data.color=(1.,.919,.838)
  if tag(o)=='门前浮光':
   o.location=(-6.47,-20.41,9.05)
   o.rotation_euler=(V((3.67,-16.83,.112))-o.location).to_track_quat('-Z','Y').to_euler()
   o.data.energy=23804;o.data.spot_size=1.30;o.data.spot_blend=.638
  if tag(o)=='井台树影':o.data.energy*=1.3
 s['庭前器具']='以正门石为准，面向主楼的右侧近水井。提梁、提桶和井石苔痕一起定位。蓝布和赭布盆按角色是否带盆切换。'
 s['廊上盆栽']='小陶盆三处，西端梯口、北栏中部和东段。另有两只落地盆。'
def assemble(v,k,mode):
 src=R/'m42';d=R/v
 assert k in ('yuhang','yuhang_after') and v in ('m43','m44','m45','m46','m47')
 d.mkdir(exist_ok=True)
 file=src/(k+'_689.blend');out=d/file.name
 before=read(src/(k+'_daylight.json'));assert before['project']==sha(file)
 assert out.exists()==(mode=='verify')
 if mode=='verify':
  assert v=='m43' and not (d/(k+'_daylight.json')).exists()
  assert sha(R/'729/finish729_before_path.py')=='af2366a6e7eed416458d1e124c1aa5209cb44f94b50e62ace9d7c70660f6d9eb'
  assert 'PermissionError' in (R/f'729/finish{v}{k}.err').read_text('utf8',errors='replace')
 for f in ('pins.json','store_pins.json','bed_module689.blend','store_module689.blend','continuous_grain.json'):
  if not (d/f).exists():shutil.copyfile(src/f,d/f)
  assert sha(src/f)==sha(d/f)
 bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
 s=bpy.context.scene;bpy.context.view_layer.update();assert s.name==k
 layout=read(src/(k+'_layout.json'));views=read(src/'yuhang_innviews.json')
 changes=repair(s);changes['positions']=verify(s)
 tune(s,views);mood(s)
 bpy.context.view_layer.update()
 if k=='yuhang':
  for a in angles:
   if a in layout['inn']['views']:layout['inn']['views'][a]=views[a]
 for c,card in layout.items():
  for n,*pos in card['anchors'].values():assert (s.objects[n].location-V(pos)).length<.002,n
  for name,cam in card['views'].items():
   o=s.objects[cam['camera']]
   assert (o.location-V(cam['eye'])).length<.002,(o.name,cam['eye'])
 if mode=='preview':
  from setup_room import render
  cams={a:views[a]for a in ('wide','side','front','reverse','wash')}
  for c in ('loft','lower','annex','hall'):
   cams[c]=read(src/(k+'_'+c+'views.json'))['front']
  render(s,cams,d/'diagnostics/look',list(cams),960,12);return
 assert mode in ('save','verify')
 for f in src.glob(k+'_*.json'):
  if k=='yuhang'and f.name.startswith('yuhang_after_'):continue
  if f.name.endswith('views.json')or f.name==k+'_delta.json':
   obj=views if f.name=='yuhang_innviews.json'else read(f)
   if mode=='save':(d/f.name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),'utf8')
   else:assert read(d/f.name)==json.loads(json.dumps(obj))
 plan=d/(k+'_layout.json')
 if mode=='save':plan.write_text(json.dumps(layout,ensure_ascii=False,indent=2),'utf8')
 else:assert read(plan)==json.loads(json.dumps(layout))
 sig=fingerprint(s)
 bpy.context.preferences.filepaths.save_version=0
 if mode=='save':bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(out),use_scripts=False)
 s=bpy.context.scene;bpy.context.view_layer.update()
 assert fingerprint(s)==sig and s.name==k and verify(s)==changes['positions']
 packs={}
 for lib in bpy.data.libraries:
  name=Path(bpy.path.abspath(lib.filepath)).name
  assert name in ('bed_module689.blend','store_module689.blend')
  assert lib.packed_file and hashlib.sha256(lib.packed_file.data).hexdigest()==sha(d/name)
  packs[name]=sha(d/name)
 assert len(packs)==2
 save(d/(k+'_daylight.json'),dict(original=sha(file),project=sha(out),objects=len(s.objects),geometry=sig,profile='双门与井口、梯角花盆和日光',program=sha(R/'729/finish729_before_path.py' if mode=='verify' else Path(__file__)),checkedBy=sha(Path(__file__)),packs=packs,lens=sha(R/'lens729.py'),desk=sha(plan),controls=before['controls'],changes=changes))
 print('READY',k,sig,flush=True)
if __name__=='__main__':assemble(*sys.argv[sys.argv.index('--')+1:])
