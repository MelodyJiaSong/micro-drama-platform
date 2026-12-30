from pathlib import Path
import bpy,sys,math,collections
from mathutils import Vector as V
work=Path(__file__).resolve().parent;k='yuhang'
version=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=str(work/version/(k+'_689.blend')))
s=bpy.context.scene;graph=bpy.context.evaluated_depsgraph_get()
def skin(x,y):
 a=(x+14.794)/28.088;b=abs(y+3.25)/10.16
 return 7.183+2.751*(1-b)**1.625+((2*a-1)**20)*.57*b*b
cam=s.objects['inn_roof'];s.render.resolution_x=1080;s.render.resolution_y=608
def at(u,v):
 corners=cam.data.view_frame(scene=s)
 L,R=sorted(set(q.x for q in corners));B,T=sorted(set(q.y for q in corners))
 ray=(cam.matrix_world.to_quaternion()@V((L+u*(R-L),T+v*(B-T),corners[0].z))).normalized()
 hit,pt,no,idx,obj,_=s.ray_cast(graph,cam.matrix_world.translation,ray)
 print('hit',obj.name,[round(t,4)for t in pt],round(pt.z-skin(pt.x,pt.y),3))
 return pt
pt=at(323/1080,275/608)
for x,y in [(310,271),(327,277),(320,278)]:at(x/1080,y/608)
o=sorted((o for o in s.objects if o.type=='LIGHT'and not o.hide_render),key=lambda o:(o.matrix_world.translation-pt).length)
for l in o[:8]:
 print('near',l.name,l.data.type,round(l.data.energy,1),[round(t,2)for t in l.matrix_world.translation],round(getattr(l.data,'size',0),2),round(getattr(l.data,'size_y',0),2),round((l.matrix_world.translation-pt).length,2))

