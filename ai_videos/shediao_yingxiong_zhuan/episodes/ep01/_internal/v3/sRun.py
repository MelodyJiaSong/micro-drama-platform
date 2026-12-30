import sys,bpy,json
from pathlib import Path
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V))
from sitprobe import *
s,r,p,m=opening("shed")
def a(o):
 p=o
 while p.parent:p=p.parent
 return int(p.name[2:4]) if p.name.startswith("演员")else 0
def val(o):
 piv=o.matrix_world
 if o.type in ['MESH','CURVE']:
  bd=np.array([piv@Vector(v)for v in o.bound_box]);ct=(bd.max(0)+bd.min(0))*.5;ex=(bd.max(0)-bd.min(0))
 else:
  ct=np.array(piv.translation);ex=np.array(piv.to_scale())
 return [o.name,a(o),o.parent.name if o.parent else None,np.round(ct*1000).astype(int).tolist(),np.round(ex*1000).astype(int).tolist(),o.hide_render]
s.frame_set(109)
info={'static':[]}
for o in list(s.objects):
 r=val(o);x,y,z=r[3]
 if (a(o)==0 and (o.type=='LIGHT'or (-1600<x<1900 and -1990<y<3000 and 0<z<2600 and max(r[4])>30)) or '碗'in o.name or '釉'in o.name) and not o.hide_render:info['static'].append(r)
for f in (1,61,73,92,113,137,165,178,247,322,366,404,458,513):
 s.frame_set(f);info[f]=[val(o)for o in list(s.objects)if not o.hide_render and ((o.type=='EMPTY'and (a(o)in (6,8))and simple(o)in ('演员06','演员08','躯干','掌根','肩','头颈','肘')) or o.type=='CAMERA' or o.name.startswith(('指掌','陶碗','釉陶','面碗','碗','汤面')))]
info['anchors']=m['anchors']
save(V/'retake/shedinfo.json',info)
s.frame_set(113)
for o in s.objects:
 if '喂'in o.name or '汤'in o.name or '陶碗'in o.name or '饮'in o.name:print(o.name,o.parent,o.location)
print('ready',len(info['static']))
