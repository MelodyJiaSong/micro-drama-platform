"""测量项目内 Dan Ulrich CC0 手部网格，不改原始数据。"""
from pathlib import Path
import bpy,sys,json,numpy as np,hashlib
V=Path(__file__).resolve().parent
p=V/'source/head-hand.blend'
with bpy.data.libraries.load(str(p)) as (a,b):
 print(a.meshes[:13])
 b.meshes=[n for n in a.meshes if n=='Hand  - Realistic']
if not b.meshes:
 p=V/'source/human_base_meshes_bundle.blend'
 with bpy.data.libraries.load(str(p))as (a,b):
  b.meshes=[n for n in a.meshes if n=='Hand  - Realistic']
m=b.meshes[0]
v=np.asarray([x.co[:]for x in m.vertices])
assert np.abs(v-np.load(V/'source/Hand  - Realistic.npy')).max()<1e-7
o=dict(mesh=m.name,path=p.name,source=hashlib.sha256(p.read_bytes()).hexdigest(),f=[list(x.vertices)for x in m.polygons],e=[list(x.vertices)for x in m.edges],n=[list(x.normal)for x in m.vertices],groups=[x.material_index for x in m.polygons])
(V/'retake/hand-geo.json').write_text(json.dumps(o,ensure_ascii=False),'utf8')
print(o['mesh'],o['path'],len(o['n']),len(o['f']),set(o['groups']))
