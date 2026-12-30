"""在独立副本内修正实机院落、两间补景房和二层采光。"""
import bpy,sys,random,math,json,shutil,hashlib
from pathlib import Path
from mathutils import Vector as V
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
import guest701 as guest, lodge,roomlib
from revLight700 import fingerprint,sha,save
read=lambda f:json.loads(f.read_bytes())
def cottage(s,layout):
 h=lodge.Theatre(s,s.name=='yuhang_after')
 h.card='inn';h.root=next(c for c in s.collection.children if c.name.split('.')[0]=='房间 · inn')
 h.roots['inn']=h.root;h.anchors['inn']={}
 h.group('cottage','西侧民居 · 地图10交接')
 B=h.box
 rng=random.Random(5189)
 a=-8.441;y=-18.238
 # Keep the existing opening and remove only the old continuous coping.
 trim=[o for o in h.root.all_objects if o.name.split('.')[0] in ('西墙瓦檐','西墙檐头灰瓦','墙上瓦脊')]
 bpy.data.batch_remove(ids=tuple(trim))
 boards=[guest.timber('西舍杉板'+str(i),col,2,.73)for i,col in enumerate(['5A402B','684C37','73553D','815F42','63482F'])]
 for sign in (-1,1):
  for j in range(15):
   B('西舍外墙板',a+.157,y+sign*(.893+.191*j),1.747,.055,.188,2.816,rng.choice(boards),.004)
  for j in range(11):
   B('西舍山墙板',a-.102-.191*j,y+sign*3.668,1.54,.187,.101,3.152,rng.choice(boards),.004)
  B('西舍穿枋',a+.195,y+sign*2.282,2.63,.122,2.92,.134,'柜',.009)
  B('西舍檐柱',a+.225,y+sign*3.67,1.61,.137,.156,3.22,'旧',.01)
  B('墙帽瓦',a,(-14.18 if sign==1 else -23.39),3.231,.605,2.73,.14,h.C['tile'],.014)
 B('西舍后壁',a-2.137,y,1.55,.134,7.352,3.2,boards[2],.005)
 B('西舍地台',a-1.19,y,-.02,1.886,7.325,.076,'柜')
 B('门前青石',a+.463,y,-.018,.517,1.78,.063,h.C['tile'],.011)
 grove=next(c for c in s.collection.children_recursive if '15 借景 · 街巷和树影' in c.name)
 shifting=False
 for o in grove.objects:
  if o.name.startswith('巷尾乔木'):shifting=o.name=='巷尾乔木1'
  if shifting:o.location.x-=2.73
 layout['inn']['anchors']['巷尾乔木1'][1]=round(s.objects['巷尾乔木1'].location.x,6)
 straw=[roomlib.mat('苫草'+str(i),v,.922,style='rush') for i,v in enumerate(['907449','77613A','695132','9E7C4C','7D6947'])]
 for i in range(24):
  Y=y-3.65+i*.317
  h.rod('苫檐椽',(a-1.04,Y,4.037),(a+.62,Y,3.025),.062,'柜',N=9)
 for sign in (-1,1):
  for i in range(128):
   Y=y-3.953+i*.062
   end=a-1.04+sign*rng.uniform(1.784,1.89)
   h.rod('草苫束',(a-1.04,Y,4.174),(end,Y,3.08+rng.uniform(-.036,.042)),.106,rng.choice(straw),.142,9)
   if sign==1:
    for j in range(3):
     h.rod('檐下散稻',(end-.29,Y+j*.021,3.21),(end+.122,Y+rng.uniform(-.04,.04),2.868+rng.random()*.101),.012,rng.choice(straw),.005,5)
 h.rod('屋脊压杆',(a-1.04,y-4.05,4.28),(a-1.04,y+4.05,4.28),.084,'旧')
 import bmesh
 grass=s.objects['砖隙春草']
 bm=bmesh.new();bm.from_mesh(grass.data)
 trim=[v for v in bm.verts if (-10.68<v.co.x<-5.85 and -22.05<v.co.y<-14.57)or (-6.32<v.co.x<10.77 and -24.25<v.co.y<-17.88)]
 bmesh.ops.delete(bm,geom=trim,context='VERTS')
 bm.to_mesh(grass.data);bm.free()
 for o in s.objects:
  if o.name.split('.')[0] not in ('柳梢','垂柳'):continue
  mx=o.matrix_world;inv=mx.inverted()
  bounds=[mx@V(p)for p in o.bound_box]
  if min(p.z for p in bounds)>2.41 or max(p.x for p in bounds)<3.65 or min(p.y for p in bounds)>-14:continue
  def lift(pt):
   p=mx@pt
   if p.x>3.45 and -25.21<p.y<-14 and p.z<3.32:
    p.z=2.176+p.z*.34458
   return inv@p
  if o.type=='MESH':
   for point in o.data.vertices:point.co=lift(point.co)
   o.data.update()
  if o.type=='CURVE':
   for spline in o.data.splines:
    for pt in spline.points:pt.co=(*lift(pt.co.xyz),pt.co.w)
    for pt in spline.bezier_points:pt.co=lift(pt.co)
 for sign in (-1,1):
  leaves=[o for o in h.root.all_objects if not o.parent and o.name.split('.')[0]=='西门厚板' and (o.location.y-y)*sign>0]
  assert len(leaves)==5
  for o in leaves:
   o.scale.x*=.46
   dist=abs(o.location.y-y)
   o.location.y=y+sign*(.011+.972*dist)
   o.scale.y*=.972
  if sign<0:
   for name in ('扣座','西门扣'):
    o=s.objects[name];o.location.x-=.055;leaves.append(o)
  assert len(leaves)>=5,len(leaves)
  ctrl=guest.control(h,'西舍 · '+('北'if sign>0 else '南')+'扇',(a+.052,y+sign*.724,0),2,sign*math.pi/2)
  guest.parent(ctrl,leaves)
 # Forecourt props are a collection with two independent groups.
 well=next(c for c in s.collection.children_recursive if '井栏与洗濯用具'in c.name)
 laundry={code:bpy.data.collections.new('事件'+code+' · 人物自带衣盆')for code in ['86','87']}
 for c in laundry.values():well.children.link(c)
 for o in well.objects:
  assert not o.parent
  pt=o.matrix_world@(sum((V(v)for v in o.bound_box),V())/8)
  if pt.x>5:continue
  dx=8.24
  if o.name.split('.')[0] in ('洗衣布','洗衣盆','桶缝','桶箍','盆中水'):
   if math.dist(pt.xy,(.715,-20.953))<.63:dx-=2.835;o.location.y-=.678;laundry['86'].objects.link(o)
   elif math.dist(pt.xy,(-2.187,-20.047))<.63:dx+=3.047;o.location.y+=.296;laundry['87'].objects.link(o)
  if o.name.split('.')[0] in ('洗衣桶','桶板缝','箍') and math.dist(pt.xy,(-1.242,-19.504))<.42:dx-=1.128;o.location.y-=.557
  o.location.x+=dx
 for name,data in layout['inn']['anchors'].items():
  obj=s.objects[data[0]]
  if obj.name in well.objects:data[1:]=[round(z,6)for z in obj.location]
 assert abs(layout['inn']['anchors']['井心'][1]-7.52)<.002
 for c in laundry.values():
  print(c.name,len(c.objects),flush=True)
  assert len(c.objects)==28
  for o in list(c.objects):well.objects.unlink(o)
 for o in s.objects:
  if o.type=='LIGHT'and o.name.startswith('井台树影'):
   o.rotation_euler=(V((7.52,-20.73,.23))-o.location).to_track_quat('-Z','Y').to_euler()
 s['前院布置']='面向正门右侧井心 X7.52 Y−20.731。两洗衣盆西蓝东褐属事件86、87，井后木桶，井沿提桶为补景。西舍双门朝东，接场景10地图013。南面粉墙为远景延伸。'
 extra=read(R/'m38/yuhang_innviews.json')
 s['井台与晾衣架']='门石为基准，向东4.12米；位次依实机，尺寸及晒衣为推断和补景。'
 for key,eye,aim,lens in [('front',(2.38,-25.87,2.05),(3.74,-12.76,3.06),18.8),('wash',(4.21,-23.88,1.715),(7.63,-20.61,.61),28),('side',(-1.446,-23.636,1.703),(4.452,-15.36,1.999),16.9),('wide',(3.54,-34.88,13.11),(2.6,-16.31,1.24),24.5)]:
  info=layout['inn']['views'].get(key,extra[key])
  if s.name=='yuhang':
   cam=s.objects[info['camera']];cam.location=eye;cam.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
  info.update(eye=eye,target=aim,lens=lens)
 return h,extra
def light(h,s):
 h.group('bounce','堂与回廊 · 高窗反照')
 for j,x in enumerate((-6.25,-.3,5.65)):
  h.light('回廊 · 高窗漫射',(x,-5.316,5.918),(x+.644,-1.776,4.188),387,(1.,.819,.652),4.35,2.37)
  h.light('大堂 · 青砖返照',(x,-7.21,3.214),(x,-6.643,5.654),193,(1.,.792,.617),4.35,3.14)
 for x in (-11.83,-5.66):
  h.light('侧廊 · 纸窗反照',(x,-2.51,2.54),(x,-1.27,.761),96,(1.,.867,.73),2.07,1.14)
 h.light('梯顶 · 南窗',( -7.88,-8.64,5.72),(-8.38,-3.33,4.391),326,(1.,.868,.736),3.15,2.13)
 for o in s.objects:
  if o.type=='LIGHT'and o.name.startswith('过廊窗影'):o.data.energy*=1.72
  if o.type=='LIGHT'and '窗外斜阳'in o.name:o.data.energy*=.609
  if o.type=='LIGHT'and '窗格漫射'in o.name:o.data.energy*=.68
def build(ver,k):
 src=R/'m38';dst=R/ver
 assert ver in ('m42','m43','m44')
 dst.mkdir(exist_ok=True)
 for f in ['pins.json','store_pins.json','bed_module689.blend','store_module689.blend','continuous_grain.json']:
  if not (dst/f).exists():shutil.copyfile(src/f,dst/f)
  assert sha(src/f)==sha(dst/f)
 origin=src/(k+'_689.blend');dest=dst/origin.name
 assert sha(origin)==read(src/'portable.json')[k]['project'] and not dest.exists()
 cache=R/'m39'/(k+'_rooms.blend')
 bpy.ops.wm.open_mainfile(filepath=str(cache if cache.exists() else origin),use_scripts=False)
 s=bpy.context.scene;layout=read(src/'yuhang_layout.json')
 for lib in bpy.data.libraries:
  matches=[n for n in ('bed_module689.blend','store_module689.blend') if sha(dst/n)==hashlib.sha256(lib.packed_file.data).hexdigest()]
  assert len(matches)==1,lib.filepath
  name=matches[0]
  lib.filepath='//'+name
 if cache.exists():
  roomlib.BASE=V((0.,0.,0.));lodge.BASE=roomlib.BASE
  layout,controls=read(cache.with_suffix('.json'))
 else:
  controls={c:guest.alter(s,layout,c,'warm')for c in ('lower','annex')}
  save(cache.with_suffix('.json'),[layout,controls])
  bpy.ops.wm.save_as_mainfile(filepath=str(cache),compress=True,relative_remap=False,copy=True)
 bpy.context.view_layer.update()
 for room in controls.values():
  for tag,(pivot,axis,end) in room.items():
   if axis==2:continue
   ctrl=s.objects[tag]
   face,=[o for o in ctrl.children if o.name.split('.')[0]=='屉面']
   face.scale[1-axis]*=.955
 h,extra=cottage(s,layout)
 light(h,s)
 bpy.context.view_layer.update()
 if k=='yuhang_after':layout=read(src/'yuhang_after_layout.json')
 for c,card in layout.items():
  for name,*pos in card['anchors'].values():assert (s.objects[name].location-V(pos)).length<.002,name
 for f in src.glob(k+'_*.json'):
  if k=='yuhang'and f.name.startswith('yuhang_after_'):continue
  if f.name.endswith('views.json')or f.name==k+'_delta.json':
   obj=read(f)
   if f.name=='yuhang_innviews.json':obj=extra;obj.update(layout['inn']['views'])
   (dst/f.name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),'utf8')
 plan=dst/(k+'_layout.json')
 plan.write_text(json.dumps(layout,ensure_ascii=False,indent=2),'utf8')
 sig=fingerprint(s)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False)
 s=bpy.context.scene;bpy.context.view_layer.update()
 assert fingerprint(s)==sig and s.name==k
 save(dst/(k+'_daylight.json'),dict(original=sha(origin),project=sha(dest),objects=len(s.objects),geometry=sig,profile='庭院与补景',program=sha(Path(__file__)),settings=sha(R/'guest701.py'),desk=sha(plan),controls=controls))
 print('DONE',k,sha(dest),flush=True)
if __name__=='__main__':build(*sys.argv[sys.argv.index('--')+1:])
