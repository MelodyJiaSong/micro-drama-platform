from pathlib import Path
import bpy,sys,math,collections,json,hashlib
from mathutils import Vector as V
work=Path(__file__).resolve().parent
version,site,*opts=sys.argv[sys.argv.index('--')+1:]
sys.path.insert(0,str(work))
from lightbounds693 import outline
src=work/version/(site+'_689.blend')
if (src.parent/'superseded.txt').exists(): raise SystemExit('换版，保留旧复查证据')
bpy.ops.wm.open_mainfile(filepath=str(src))
s=bpy.context.scene
def skin(x,y):
 a=(x+14.794)/28.088;b=abs(y+3.25)/10.16
 return 7.183+2.751*(1-b)**1.625+((2*a-1)**20)*.57*b*b
def test():
 records=[]
 for o in s.objects:
  if o.type!='LIGHT' or o.hide_render or o.data.type!='AREA':continue
  if not(-14.79 < o.location.x < 13.29 and -13.41 < o.location.y < 6.91 and o.location.z<8.99):continue
  z=o.data.size/2;h=(o.data.size_y/2 if o.data.shape in ('RECTANGLE','ELLIPSE')else z)
  if o.data.shape in ('DISK','ELLIPSE'): pts=[(z*math.cos(i*math.pi/80),h*math.sin(i*math.pi/80)) for i in range(160)]
  else:pts=[(z*x,h*y) for t in range(40) for a in [t/20-1] for x,y in ((a,-1),(1,a),(-a,1),(-1,-a))]
  pts.extend([(x*.5,y*.5) for x,y in list(pts)])
  pts.append((0,0))
  points=[o.matrix_world@V((x,y,0))for x,y in pts];inside=[q for q in points if -14.79<q.x<13.29 and -13.41<q.y<6.91]
  if not inside:continue
  gap=min(skin(q.x,q.y)-q.z for q in inside)
  ceiling=7.004-max(q.z for q in inside)
  records.append(dict(name=o.name,box=outline(o),height=o.location.z,dim=[z*2,h*2],gap=gap,ceiling=ceiling,shape=o.data.shape,examined=len(inside),probes=len(points),extreme=list(min(inside,key=lambda q:skin(q.x,q.y)-q.z))))
  if gap<.25 or ceiling<-.08:print(o.name,'skin',round(gap,4),'ceiling',round(ceiling,3),o.data.shape,'size',z*2,h*2)
 print('coverage',len(records),min((a['gap'],a['name'])for a in records))
 return records
report=test()
if 'fix'in opts:
 obj=next(o for o in s.objects if o.name.split('.')[0]=='廊外日光')
 obj.data.shape='RECTANGLE';obj.data.size_y=1.37;obj.data.size=3.61
 bpy.context.view_layer.update()
 test()
 sys.path.insert(0,str(work))
 from setup_room import render
 cams=json.loads((work/version/(site+'_innviews.json')).read_bytes())
 target=work/version/'inspection'/'light_tests';target.mkdir(exist_ok=True)
 render(s,{'inn_roof':cams['roof']},target,['inn_roof'],1120,14)
else:
 layout=work/version/(site+'_layout.json')
 frames={}
 for code,room in json.loads(layout.read_bytes()).items():
  view=room['views']['plan'];camera=s.objects[view['camera']]
  frames[code]=dict(camera=camera.name,projection=camera.data.type,z=camera.location.z,
    span=camera.data.ortho_scale,layoutSpan=view['span'],clip=camera.data.clip_start,axis=list(camera.matrix_world.to_quaternion()@V((0,0,-1))))
 record={'site':site,'project':hashlib.sha256(src.read_bytes()).hexdigest(),'layout':hashlib.sha256(layout.read_bytes()).hexdigest(),'frames':frames,'lights':report,'tested':len(report)}
 (work/version/(site+'_light_envelope.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2),'utf8')

