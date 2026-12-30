"""收口东墙、箍带、湿布和空间机位。按上一版独立工程逐项改动，不改变门位和室内陈设。"""
from pathlib import Path
import sys,bpy,bmesh,math,random,shutil,json,hashlib
from mathutils import Vector as V
from math import sin,cos,pi
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
from revLight700 import sha,save,fingerprint
from finish729 import verify,root,read,tag,centre
import lodge,roomlib
cams={
 'inn':{
 'front':((5.01,-25.61,2.175),(3.35,-13.857,2.118),15.55),
 'wide':((9.46,-25.309,2.769),(1.774,-17.259,1.734),15.69),
 'side':((1.134,-23.922,1.992),(5.664,-15.291,1.481),17.45)},
 'kitchen':{'front':((-10.294,-7.333,1.536),(-10.812,-1.84,1.293),15.88)}}
def fix_object(o):
 m=o.data
 assert m.users==1 and not o.library
 bm=bmesh.new();bm.from_mesh(m)
 caps=[face for face in bm.faces if len(face.verts)>4]
 assert len(caps)==2,(o.name,len(caps))
 bmesh.ops.delete(bm,geom=caps,context='FACES_ONLY')
 bm.to_mesh(m);bm.free();m.update()
 si=o.modifiers.new('薄铜箍内返','SOLIDIFY');si.thickness=.0035;si.offset=-1.;si.use_even_offset=True
 b=o.modifiers.new('铜边','BEVEL');b.width=.00082;b.segments=2
def towel(o,p,idx):
 inv=o.matrix_world.inverted()
 n=42;steps=68;vs=[];fs=[]
 curve=[(-.504,.148),(-.495,.371),(-.454,.555),(-.43,.582),(-.4,.589),(-.372,.577),(-.325,.455),(-.224,.39),(0,.333),(.216,.398),(.317,.471),(.372,.585),(.408,.59),(.445,.58),(.47,.46),(.487,.258),(.514,.161)]
 for i in range(steps+1):
  v=i/steps;t=v*(len(curve)-1);j=min(len(curve)-2,int(t));w=t-j
  r=(1-w)*curve[j][0]+w*curve[j+1][0];z=(1-w)*curve[j][1]+w*curve[j+1][1]
  for k in range(n+1):
   u=k/n-.5;a=u*(1.018 if idx==86 else .924)+.062*cos(4.72*v+idx)+.171
   wave=.008*sin(42*u+v*4.672)+.007*cos(24*u+idx-3*v)+.002*sin(86*u-v*2.3)
   x=sin(a)*max(.415,abs(r));y=cos(a)*(r+wave)
   rise=(.057*sin(pi*(u+.52))-.02)*abs(2*v-1)**8 +.006*sin(37*u+v*3)
   vs.append(inv@V((p.x+x,p.y+y,z+rise)))
   if k and i:
    q=i*(n+1)+k;fs.append((q-n-2,q-n-1,q,q-1))
 mesh=o.data;assert mesh.users==1
 mesh.clear_geometry();mesh.from_pydata(vs,[],fs);mesh.update();mesh.validate()
 for f in mesh.polygons:f.use_smooth=True
 assert len(mesh.materials)>0
 if not any(m.type=='SOLIDIFY'for m in o.modifiers):
  t=o.modifiers.new('布边','SOLIDIFY');t.thickness=.003
def change(s,layout):
 wells=root(s,'井栏与洗濯用具')
 hoops=[o for o in wells.all_objects if tag(o) in ('箍','桶箍')]
 assert len(hoops)==12,len(hoops)
 for o in hoops:fix_object(o)
 towels=[]
 for idx in (86,87):
  c=root(s,'事件'+str(idx)+' · 人物自带衣盆')
  p=next(o for o in c.objects if tag(o)=='洗衣盆').location.copy()
  o,=[o for o in c.objects if tag(o)=='洗衣布']
  towel(o,p,idx);towels.append(o.name)
  print('TEXTILE',o.name,len(o.data.vertices),len(o.data.materials),[m.type for m in o.modifiers],flush=True)
 bpy.context.view_layer.update()
 for idx in towels:
  for n,row in layout.get('inn',{}).get('anchors',{}).items():
   if row[0]==idx:row[1:]=[round(a,6) for a in s.objects[idx].location]
 for o in wells.all_objects:
  if tag(o)=='盆中水':o.location.z+=.008
 # The east verge is just outside the main building, always below grade and off the walkable floor.
 roomlib.BASE=V((0,0,0));lodge.BASE=roomlib.BASE
 h=lodge.Theatre(s,s.name=='yuhang_after');h.card='inn'
 h.root=next(c for c in s.collection.children if c.name.split('.')[0]=='房间 · inn')
 h.roots['inn']=h.root;h.anchors['inn']={}
 h.group('eastfill','东墙脚与树根地坪')
 stone=roomlib.mat('侧院砾土','584E40',.892,style='stone')
 h.box('墙脚地坪',18.922,-7.913,-.146,13.172,11.375,.217,stone,.012)
 h.box('篱后地坪',20.771,-19.539,-.131,12.231,14.421,.183,stone,.008)
 h.box('东角压脚石',13.223,-12.241,.084,1.407,.412,.173,stone,.011)
 # Shape the lowest willow whips in front of the east vantage. No trunk or root is moved.
 clipped=[]
 for o in s.objects:
  if tag(o)not in ('垂柳','柳梢'):continue
  mx=o.matrix_world;inv=mx.inverted()
  box=[mx@V(b)for b in o.bound_box]
  if max(a.x for a in box)<5.09 or min(a.y for a in box)>-21.01 or min(q.z for q in box)>4.7:continue
  def lift(co):
   p=mx@co
   scale=min(1.,max(0.,(p.x-4.9)/2.44))*min(1.,max(0.,(-p.y-20.64)/2.23))
   if p.z<4.9:p.z+=scale*max(0.,4.9-p.z)*.531
   return inv@p
  if o.type=='MESH':
   for point in o.data.vertices:point.co=lift(point.co)
   o.data.update()
  elif o.type=='CURVE':
   for spline in o.data.splines:
    for pt in spline.points:pt.co=(*lift(pt.co.xyz),pt.co.w)
    for pt in spline.bezier_points:pt.co=lift(pt.co)
  clipped.append(o.name)
 print('BANDS',len(hoops),'LEAVES',len(clipped),flush=True)
 return dict(hoops=[o.name for o in hoops],towels=towels,branches=len(clipped))
def camera(s,layout,allviews):
 for c,changes in cams.items():
  for name,(eye,aim,lens) in changes.items():
   cam=s.objects.get(c+'_'+name)
   if not cam:continue
   cam.location=eye;cam.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
   if c in layout:
    desc=allviews[c][name];desc.update(eye=list(eye),target=list(aim),lens=lens)
    assert cam.name==desc['camera']
    if name in layout[c]['views']:layout[c]['views'][name]=desc
def light(s):
 def beam(o,at,aim,power,size,angle,blend=.62):
  o.location=at
  o.rotation_euler=(V(aim)-V(at)).to_track_quat('-Z','Y').to_euler()
  o.data.energy=power;o.data.shadow_soft_size=size;o.data.spot_size=angle;o.data.spot_blend=blend;o.data.color=(1.,.843,.666)
 for o in s.objects:
  if o.type!='LIGHT'or o.library:continue
  if tag(o)=='门前浮光':beam(o,(-6.46,-22.64,9.09),(3.214,-15.458,.19),37768,.119,1.46,.574)
  if tag(o)=='井台树影':beam(o,(-3.345,-27.648,11.162),(7.584,-20.762,.017),43830,.087,1.193,.622)
  if tag(o)=='过廊窗影':beam(o,(8.114,-18.889,6.967),(1.722,-1.39,3.671),29114,.036,.948,.722)
  if tag(o)=='斜过栏杆的晨光':beam(o,(7.133,-11.763,6.338),(-.319,-1.186,3.67),12098,.07,.972,.768)
  if tag(o)=='下层东窗斜阳':o.data.energy*=1.153
  if tag(o)=='东窗格落影':o.data.energy*=1.287
  if '高窗漫射'in o.name:o.data.energy*=1.106
  if '青砖返照'in o.name:o.data.energy*=1.29
 for c in ('lower','annex'):
  for o in root(s,'房间 · '+c).all_objects:
   if o.type!='LIGHT':continue
   if '窗外斜阳'in o.name:o.data.energy*=.697
   if '窗格漫射'in o.name:o.data.energy*=.894
 def hue(o,fac,level,rough=None):
  materials=o.data.materials
  if not materials or o.library or o.data.library:return
  k=materials[0].as_pointer()
  if k not in prev:
   m=materials[0].copy();m.name='实景 · '+materials[0].name
   g=m.node_tree
   bs=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
   hue=g.nodes.new('ShaderNodeHueSaturation');hue.location=(251,420)
   hue.inputs['Saturation'].default_value=fac;hue.inputs['Value'].default_value=level
   if bs.inputs['Base Color'].links:g.links.new(bs.inputs['Base Color'].links[0].from_socket,hue.inputs['Color'])
   else:hue.inputs['Color'].default_value=bs.inputs['Base Color'].default_value
   g.links.new(hue.outputs[0],bs.inputs['Base Color'])
   if rough:
    inp=bs.inputs['Roughness']
    if inp.is_linked:
     ng=g.nodes.new('ShaderNodeMapRange');ng.location=(172,-516)
     ng.inputs['To Min'].default_value=rough[0];ng.inputs['To Max'].default_value=rough[1]
     g.links.new(inp.links[0].from_socket,ng.inputs[0]);g.links.new(ng.outputs[0],inp)
    else:inp.default_value=sum(rough)*.5
   prev[k]=m
  materials[0]=prev[k]
 for key,parts,fac,level,rough in [
 ('loft',('北廊','西廊'),.713,.834,(.238,.538)),
 ('kitchen',('厨房木板','菜案','桌面'),.773,.704,(.35,.618)),
 ('lower',('枞木',),.706,.741,(.362,.606)),
 ('annex',('枞木',),.693,.723,(.344,.607)),
 ('inn',('南檐梁','贯柱','木槛','格扇绦环板','裙板','窗棂','南山墙柱','老杉转柱','堂前护柱','南墙裙板','窗竖棂','窗横棂','额枋'),.649,.667,None)]:
  prev={};count=0
  for o in root(s,'房间 · '+key).all_objects:
   if tag(o) in parts and o.type=='MESH'and o.data.users==1:hue(o,fac,level,rough);count+=1
  print('FINISH',key,count,len(prev),flush=True)
def update(v,k,mode):
 src=R/'m43';d=R/v;d.mkdir(exist_ok=True)
 assert v in ('m44','m45','m46','m47') and k in ('yuhang','yuhang_after')
 before=read(src/(k+'_daylight.json'))
 file=src/(k+'_689.blend');out=d/file.name
 assert sha(file)==before['project'] and not out.exists()
 for f in ('pins.json','store_pins.json','bed_module689.blend','store_module689.blend','continuous_grain.json'):
  if not (d/f).exists():shutil.copyfile(src/f,d/f)
  assert sha(src/f)==sha(d/f)
 bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False);s=bpy.context.scene;bpy.context.view_layer.update()
 layout=read(src/(k+'_layout.json'))
 views={c:read(src/(k+'_'+c+'views.json'))for c in cams if c in layout}
 changes=change(s,layout);camera(s,layout,views);light(s);bpy.context.view_layer.update()
 changes['positions']=verify(s)
 for c,card in layout.items():
  for n,*pos in card['anchors'].values():assert (s.objects[n].location-V(pos)).length<.002,n
  for name,cam in card['views'].items():
   o=s.objects[cam['camera']]
   assert (o.location-V(cam['eye'])).length<.002,o.name
 if mode=='test':return
 assert mode=='save'
 for f in src.glob(k+'_*.json'):
  if k=='yuhang'and f.name.startswith('yuhang_after_'):continue
  if f.name.endswith('views.json')or f.name==k+'_delta.json':
   obj=views.get(f.name.removeprefix(k+'_').removesuffix('views.json'),read(f))
   (d/f.name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),'utf8')
 plan=d/(k+'_layout.json')
 plan.write_text(json.dumps(layout,ensure_ascii=False,indent=2),'utf8')
 sig=fingerprint(s)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(out),use_scripts=False);s=bpy.context.scene;bpy.context.view_layer.update()
 assert fingerprint(s)==sig and s.name==k and verify(s)==changes['positions']
 packs={Path(bpy.path.abspath(lib.filepath)).name:hashlib.sha256(lib.packed_file.data).hexdigest()for lib in bpy.data.libraries}
 assert packs==before['packs']
 assert all(len(s.objects[n].modifiers)>=2 for n in changes['hoops'])
 save(d/(k+'_daylight.json'),dict(original=sha(file),project=sha(out),objects=len(s.objects),geometry=sig,profile='井箍、搭布、翼墙与取景',program=sha(Path(__file__)),packs=packs,desk=sha(plan),controls=before['controls'],changes=changes))
 print('READY',k,sig,flush=True)
if __name__=='__main__':update(*sys.argv[sys.argv.index('--')+1:])
