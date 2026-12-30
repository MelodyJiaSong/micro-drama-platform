import sys
from pathlib import Path
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V))
from sitprobe import *
for pl,f,x in [('inn',779,2),('deal',173,9),('deal',360,8)]:
 s,_,_,_=opening(pl);s.frame_set(f)
 out={}
 for face in s.objects:
  if int(face.get('portrait',0))!=x:continue
  for sh in sorted([o for o in face.parent.parent.children if simple(o)=='肩'],key=lambda a:-a.location.x):
   me=[]
   for obj in sh.children_recursive:
    r={'name':obj.name,'parent':obj.parent.name,'src':obj.type,'loc':[round(c,4)for c in obj.location],'scale':[round(c,4)for c in obj.scale]}
    if obj.type in ('CURVE','MESH'):
     r['bounds']=[[round(c,4)for c in pt]for pt in obj.bound_box[::6]];r['material']=obj.material_slots[0].material.name
     if obj.parent.name.startswith('肘')and obj.type=='MESH':
      v=np.array([obj.matrix_local@v.co for v in obj.data.vertices])
      r['sections']=[(round(z,3),round(float(np.linalg.norm(v[np.abs(v[:,2]-z)<.012,:2],axis=1).max()),4)) for z in np.arange(-.39,.15,.02)if np.any(np.abs(v[:,2]-z)<.012)]
    me.append(r)
   out[sh.name]=me
 save(V/'retake'/('fore'+pl+str(x)+'.json'),out)
 print(pl,x,len(out))