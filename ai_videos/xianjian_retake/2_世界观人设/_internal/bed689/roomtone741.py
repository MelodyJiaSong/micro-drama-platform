"""同一版寝间和下层柴房配光。复核暗板合纹通道、拆柴年轮、几何和控制物件。"""
import bpy,sys,json,hashlib,shutil,collections
from pathlib import Path
from array import array
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
from balance741 import stain,mathinput
from revLight700 import sha,save,fingerprint
from finish729 import read
def attrsha(attr):
 f=array('f',[0.])*(len(attr.data)*3);attr.data.foreach_get('vector',f)
 return hashlib.sha256(f.tobytes()).hexdigest()
def shapes():
 def mesh(m):
  f=array('f',[0.])*(len(m.vertices)*3);m.vertices.foreach_get('co',f)
  a=array('i',[0])*len(m.loops);m.loops.foreach_get('vertex_index',a)
  return hashlib.sha256(f.tobytes()+a.tobytes()).hexdigest()
 return {o.name:[mesh(o.data),{v.name:attrsha(v)for v in o.data.attributes if v.name in ('杉板合纹','树心')}] for o in bpy.data.objects if o.type=='MESH'}
def prepare(body,folder):
 slot=body+'_module689.blend'
 base=B/'m50'
 origin=base if body=='bed'else B/'m51/wood_stage'
 src=origin/slot;dest=folder/slot
 assert dest.parent!=src.parent and not dest.exists()
 if body=='bed':
  grain=read(base/'continuous_grain.json')
  assert grain['module']==sha(src) and sha(B/'improve699.py')==grain['source']
 else:
  raw=read(B/'m51/timber.json')
  assert raw['module']==sha(src) and raw['source']==sha(base/slot)
 bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
 s=bpy.context.scene;bpy.context.view_layer.update()
 check=fingerprint(s);geo=shapes();lamps={};mats={}
 if body=='bed':
  for key,h in grain['rows']:assert '杉板合纹'in geo[key][1]
 else:
  for key in raw['changes']:assert '树心'in geo[key][1]
 floors={slot.material.name for o in bpy.data.objects if o.name.split('.')[0]==('卧 · 杉木地板' if body=='bed'else'卧 · 旧砖')for slot in o.material_slots if slot.material}
 assert len(floors)>=5
 for name in floors:
  mat=bpy.data.materials[name];tr=mat.node_tree
  bs=next(p for p in tr.nodes if p.type=='BSDF_PRINCIPLED')
  x=body=='bed'
  coef=(.654,.587,.548)if x else (.658,.684,.719)
  mathinput(tr,bs,'Roughness','MAXIMUM',.642 if x else .761,'床足磨旧' if x else '旧灰砖')
  mathinput(tr,bs,'Specular IOR Level','MINIMUM',.096 if x else .117,'退亮面')
  stain(tr,bs,coef,'旧木凹痕' if x else '背光旧灰')
  mats[name]=[coef,bs.inputs['Specular IOR Level'].default_value]
 for o in bpy.data.objects:
  if o.type!='LIGHT':continue
  factor={'卧 · 窗外天光':.357,'卧 · 院墙天光':.67,'卧 · 窗外暖阳':.542,
    '卧 · 床尾天光':.824,'卧 · 地板漫射':.581,'卧 · 西墙回光':.739,'卧 · 床足散光':.79,
    '卧 · 床前反射':.86,'卧 · 门头回光':.827,
    '卧 · 柴房地反射':.542,'卧 · 窗外散光':.642,'卧 · 柴房晨光':1.212}.get(o.name)
  if factor:
   assert not o.library
   if o.data.users>1:o.data=o.data.copy()
   d=o.data;p=d.energy;d.energy=p*factor
   d.specular_factor=.146
   if d.type=='SPOT':d.shadow_soft_size=.024
   lamps[o.name]=[p,d.energy]
 assert len(lamps)>=2
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False)
 bpy.context.view_layer.update()
 assert fingerprint(bpy.context.scene)==check and shapes()==geo
 for obj,power in lamps.items():assert bpy.data.objects[obj].data.energy==power[1]
 geometry=hashlib.sha256(json.dumps(geo,sort_keys=True).encode()).hexdigest()
 if body=='bed':
  grain.update(module=sha(dest),surfaceBase=sha(src),surfaceProgram=sha(Path(__file__)),geometry=geometry,grainRecord=sha(base/'continuous_grain.json'))
  save(folder/'continuous_grain.json',grain)
 print('TONE',body,len(geo),len(lamps),len(mats),sha(dest),flush=True)
 return dict(source=sha(src),module=sha(dest),lights=lamps,materials=mats,geometry=geometry,shape=check)
def run(dst):
 dst=Path(dst).resolve();dst.mkdir(parents=True,exist_ok=True)
 assert dst.is_relative_to(Path('.audit/adhoc_agents/2026-12-30/xianjian_yi-20261230-095713').resolve())
 records={k:prepare(k,dst)for k in ('bed','store')}
 save(dst/'roomtone.json',dict(program=sha(Path(__file__)),changes=records))
if __name__=='__main__':run(*sys.argv[sys.argv.index('--')+1:])
