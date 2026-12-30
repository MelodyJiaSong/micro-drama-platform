"""实测大堂格窗采光。回传遮挡物名称，核对机位到目标视线。"""
from pathlib import Path
import sys,bpy,math,collections,json
from mathutils import Vector as V
root=Path(__file__).parent;sys.path.insert(0,str(root))
from lighting697 import axes
def run(v,k):
 p=root/v
 bpy.ops.wm.open_mainfile(filepath=str(p/(k+'_689.blend')))
 s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
 def trace(a,b,skip=True):
  pt=V(a);q=V(b)
  for _ in range(12):
   ray=q-pt
   ok,x,n,i,o,t=s.ray_cast(dg,pt,ray.normalized(),distance=ray.length-.001)
   if not ok:return ['CLEAR',list(b),0]
   if not skip or o.visible_shadow:return [o.name,[round(t,3)for t in x],round((x-V(a)).length,3)]
   pt=x+.044*ray.normalized()
  raise ValueError('bad loop')
 lights=[o for o in s.objects if o.type=='LIGHT' and any(t in o.name for t in ['落影','斜阳','过廊窗影'])]
 tests={o.name:list(o.location) for o in lights}
 tests.update(dict(east1=[15.37,-8.350,2.911],east2=[16.271,-8.734,7.413],east3=[15.404,-5.336,2.88],east4=[14.092,-6.774,6.228]))
 data={}
 for n,eye in tests.items():
  row=[]
  for i in range(42):
   for j in range(23):
    q=(-4.84+i*.406,-11.779+j*.445,.04)
    hit=trace(eye,q)
    row.append([list(q),*hit])
  hist=collections.Counter(t[1].split('.')[0]for t in row)
  print(n,eye,hist.most_common(7),hist['CLEAR'],flush=True)
  data[n]=row
 for n in ['hall_front','hall_reverse','hall_corner','hall_ledgerfoot','hall_ledgerout','hall_port','loft_fromdoor']:
  a,b,mm=axes[n]
  print(n,trace(a,b,False),flush=True)
 print('paper',[(o.name,list(o.location),o.visible_shadow)for o in s.objects if o.name.startswith('透色绵纸')and o.location.x>=12.38 and o.location.y< -1.1][:3])
 (p/'windows698.json').write_text(json.dumps(data,ensure_ascii=False),'utf8')
if __name__=='__main__':run(*sys.argv[sys.argv.index('--')+1:])

