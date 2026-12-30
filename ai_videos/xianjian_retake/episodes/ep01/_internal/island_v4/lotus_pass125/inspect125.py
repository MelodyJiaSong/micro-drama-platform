from pathlib import Path
import bpy, json
from mathutils import Vector as V
H=Path(__file__).parent
O=bpy.data.objects
s=bpy.context.scene
for g in s.collection.children:g.hide_viewport=False
def obs(o):
 return [o.parent.name if o.parent else None,[round(n,4)for n in o.location],[round(n,4)for n in o.matrix_world.translation],[round(n,4)for n in o.dimensions],[round(n,3) for n in o.rotation_euler]]
d={}
for f in [2323,2340,2357,2410,2857,2871,2876,2880,3510,3517,3521,3523,3524,3525,3529,3538,3548,3560]:
 s.frame_set(f)
 if f<2500:oo=[O[x]for x in ['少年 · 落点','武士04','武士05','渡叶·主控制','CAM.055']]
 elif f<3000:oo=[O['五符主控'],*O['五符主控'].children]
 else:oo=[O[x]for x in ['少年 · 落点','靴底','靴底.001','Boot1','Boot-1','引路·玉.001','四方机关','CAM.086']]
 d[f]={v.name:obs(v)for v in oo}
d['roots']=[(o.name,o.parent.name if o.parent else '')for o in O if o.name.startswith(('灵符','符角','朱砂.007','B.五','B.符','B.纸','符片'))]
(H/'initial.json').write_text(json.dumps(d,ensure_ascii=False),'utf8')
