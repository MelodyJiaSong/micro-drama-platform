import sys,bpy,json
from pathlib import Path
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V))
from sitprobe import *
s,r,p,m=opening("inn")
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
s.frame_set(796)
info={'static':[]}
for o in list(s.objects):
 r=val(o);x,y,z=r[3]
 if (a(o)==0 and (o.type=='LIGHT'or (-3340<x<-600 and -160<y<3240 and 300<z<2600 and max(r[4])>30)) or '碗'in o.name or '釉'in o.name) and not o.hide_render:info['static'].append(r)
for f in (51,112,210,314,448,506,586,713,774,785,797,801,819,849,890,963):
 s.frame_set(f);info[f]=[val(o)for o in list(s.objects)if not o.hide_render and ((o.type=='EMPTY'and (a(o)in (1,2,3,4))and simple(o)in ('躯干','掌根','肩','头颈','肘')) or o.type=='CAMERA' or o.name.startswith(('指掌','陶碗','釉陶','面碗','碗','汤面')))]
info['anchors']=m['anchors']
save(V/'retake/inninfo.json',info)
print('ready',len(info['static']))
