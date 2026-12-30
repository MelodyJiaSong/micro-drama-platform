"""正殿。独立读取全表面，核查门截面、墙边低物和断栅。仅输出本工单量测。"""
import bpy
import json, os, hashlib
from pathlib import Path
from mathutils import Vector

here = Path(__file__).resolve().parent
repo = here.parents[6]
record = json.loads((here/'registry.json').read_text(encoding='utf8'))
project = repo / record['project']['path']
expected = record['project']['sha256']
def digest():
    with project.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
assert digest() == expected
bpy.ops.wm.open_mainfile(filepath=str(project),load_ui=False,use_scripts=False)
sc = bpy.context.scene
sc.frame_set(1)
ev = bpy.context.evaluated_depsgraph_get()
def shoot(a,b):
    direction=Vector(b)-Vector(a)
    found,spot,normal,idx,obj,world=sc.ray_cast(ev,Vector(a),direction.normalized(),distance=direction.length)
    if found:
        return [obj.name, [round(float(x),5) for x in spot]]
    return None
d=dict(pid=os.getpid(),sha256=expected,blender=bpy.app.version_string,door={},hallObjects=[],west={},fence={},corners={})
for y in [-.02,0,.025,.095,.126]:
    d['door'][str(y)]=[shoot((0,y,1.5),end) for end in ((-2.2,y,1.5),(2.2,y,1.5),(0,y,3.6),(0,y,-.3))]
for ob in sc.objects:
    if ob.type!='MESH' or ob.hide_render:
        continue
    coords=[ob.matrix_world@Vector(q) for q in ob.bound_box]
    lo=[round(min(v),4) for v in zip(*coords)]
    hi=[round(max(v),4) for v in zip(*coords)]
    if hi[0]<-5.47 or lo[0]>-4.6 or hi[1]<5.95 or lo[1]>7.48 or hi[2]<.03 or lo[2]>1.2:
        continue
    d['hallObjects'].append([ob.name,lo,hi])
for i in range(17):
    x=-5.41+i*.05
    for j in range(31):
        y=5.98+j*.05
        hit=shoot((x,y,1.22),(x,y,-.21))
        if hit and hit[1][2]>.035:
            d['west'][f'{x:.2f} {y:.2f}']=hit
for i in range(8):
    x=[-5.05714,-4.47143,-3.88571,-3.3,-2.625,-1.95,-1.275,-.60][i]
    heights=[.065,.1,.15,.21,.32,.52,.78]
    d['fence'][str(i+38)]={str(z):shoot((x,7.49,z),(x,8.37,z)) for z in heights}
for x,y in [(-.936,10.231),(-.936,10.35),(-1.074,10.478),(-.938,10.964),(2.554,10.988),(-4.1534,4.91689)]:
    d['corners'][f'{x} {y}']=shoot((x,y,2.55),(x,y,-.21))
assert digest()==expected
d['unchanged']=True
with (here/'local_sections.json').open('x',encoding='utf8') as f:
    json.dump(d,f,ensure_ascii=False,indent=2)
print('西侧窄带落点高于 35 mm',len(d['west']),'门截面',d['door']['0'])

