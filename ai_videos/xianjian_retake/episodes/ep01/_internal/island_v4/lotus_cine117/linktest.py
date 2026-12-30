from pathlib import Path
import bpy,json,hashlib,math
from mathutils import Vector as V
H=Path(__file__).resolve().parent
track=json.loads((H/'track.json').read_bytes())
s=bpy.context.scene
def hd():return hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert hd()==track['layout']
for g in s.collection.children:g.hide_viewport=False
c=bpy.context.view_layer
checks=[]
for label,f,d in [('少年 · 落点',178,(.31,.21,0)),('莲子·主控制',478,(.024,0,.023)),('裂柱·地标',478,(.80,-.03,.08)),('渡叶·主控制',516,(-.65,.317,.026)),('锤头主控',946,(.08,.05,.101)),('武士06',924,(.25,0,0)),('白柱00',1428,(0,0,-.88))]:
 s.frame_set(f);c.update();o=bpy.data.objects[label]
 children=[ch for ch in o.children_recursive if ch.type=='MESH']
 counts=[sum(tag in ch.users_collection[0].name for ch in children)for tag in ['电影预演','位置参考']]
 assert all(counts),(label,counts)
 old={ch:ch.matrix_world.translation.copy() for ch in children}
 o.delta_location=V(d);c.update()
 errors=[(ch.matrix_world.translation-a-V(d)).length for ch,a in old.items()]
 print(label,counts,max(errors),flush=True)
 assert max(errors)<.00002,(label,counts,max(errors))
 o.delta_location=(0,0,0);c.update()
 assert all((ch.matrix_world.translation-a).length<.00002 for ch,a in old.items())
 checks.append(dict(root=label,frame=f,move=d,counts=counts,error=max(errors)))
assert hd()==track['layout']
(H/'linktest.json').write_text(json.dumps(dict(layout=hd(),checks=checks),indent=2,ensure_ascii=False),'utf8')
print('LINK OK')
