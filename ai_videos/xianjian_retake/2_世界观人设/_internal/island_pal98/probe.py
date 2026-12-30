"""只读分析新勘景工程，枚举实际名称、空间范围、材料、导入依赖。"""
import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from ecology import *
from collections import Counter
def load(ver,k):
 dst=D/ver;f=dst/(k+'.blend');meta=json.loads((dst/(k+'_scout.json')).read_bytes())
 assert digest(f)==meta['project']
 bpy.ops.wm.open_mainfile(filepath=str(f))
 s=bpy.context.scene
 bpy.context.view_layer.update()
 from identity import inspect as inspect_instance
 inspect_instance(s,k,ver,meta)
 return dst,meta,s
def stats(ver,k):
 dst,meta,s=load(ver,k)
 gr=defaultdict(lambda:defaultdict(list))
 for o in s.objects:
  if o.type not in ('MESH','CURVE','FONT','SURFACE'):continue
  box=list(zip(*[o.matrix_world@Vec(b) for b in o.bound_box]))
  gr[o.get('part','')][o.name.split('.')[0]].append([*[round(min(z),3)for z in box],*[round(max(z),3)for z in box],o.get('circulation',False),o.get('support',False),o.hide_render,o.data.materials[0].name if o.data.materials and o.data.materials[0]else None,o.name])
 save(dst/(k+'_inspect.json'),dict(parts=gr,project=meta['project'],cameras=[o.name for o in s.objects if o.type=='CAMERA'],libraries=[i.filepath for i in bpy.data.libraries],external=[i.filepath for i in bpy.data.images if i.filepath and not i.packed_file],lights=[o.name for o in s.objects if o.type=='LIGHT']))
if __name__=='__main__':
 ver,*kinds=sys.argv[sys.argv.index('--')+1:]
 for k in kinds:stats(ver,k)
