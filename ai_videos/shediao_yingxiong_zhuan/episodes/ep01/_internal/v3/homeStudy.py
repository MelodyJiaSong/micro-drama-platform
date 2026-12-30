"""留存可见室内几何尺寸，不改变工程。"""
from pathlib import Path
import bpy,sys,numpy as np
V=Path(__file__).resolve().parent;sys.path.insert(0,str(V))
from sitprobe import opening,save,simple
s,*_=opening('home')
def parts(o):
 m=o.data
 parent={}
 def root(i):
  while i in parent:i=parent[i]
  return i
 for edge in m.edges:
  a,b=map(root,edge.vertices)
  if a!=b:parent[b]=a
 if not m.vertices:return []
 boxes={}
 for v in m.vertices:
  p=o.matrix_world@v.co;f=root(v.index)
  boxes.setdefault(f,[]).append(tuple(p))
 info=[]
 for k,t in boxes.items():
  lo=np.min(t,axis=0);hi=np.max(t,axis=0)
  info.append(dict(n=len(t),i=k,min=lo.round(5).tolist(),max=hi.round(5).tolist(),sz=(hi-lo).round(5).tolist()))
 return info
out={}
for o in s.objects:
 if simple(o)in ('室内 · 地板与木梁','陈设 · 曲三酒店','实景校订 · 曲三酒店','木墙','屏风','格窗','前壁','桌案','矮凳','木桌')and o.type=='MESH':
  out[o.name]=parts(o);print(o.name,len(out[o.name]),o.hide_render,len(o.data.vertices))
for f in (13,152,467,643,810,1324,1411,1719,2394,2702,2815,3181):
 s.frame_set(f)
 keys={}
 for o in s.objects:
  if o.type not in ('LIGHT','MESH','EMPTY')or o.hide_render:continue
  if not any(w in o.name for w in ('量袖','尺带','格窗','杂物','垫子','面板','木头','持物','臂围','碗','灯芯','杯','酒')) and o.type!='LIGHT':continue
  keys[o.name]=dict(type=o.type,at=list(o.matrix_world.translation),d=list(o.dimensions),local=list(o.scale),size=list(o.matrix_world.to_scale()),parent=o.parent.name if o.parent else None)
 out[f]=keys
save(V/'retake/homeStudy.json',out)
