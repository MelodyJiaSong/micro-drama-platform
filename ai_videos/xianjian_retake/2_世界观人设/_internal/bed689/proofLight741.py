"""本轮门里门外同场试光，工程只读。不能用于登记，不改定装、机位或图像。"""
import bpy,sys,json,hashlib,math,os
from pathlib import Path
from mathutils import Vector as V
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
def digest(p):
 with Path(p).open('rb')as s:return hashlib.file_digest(s,'sha256').hexdigest()
def apply(scene,mode):
 # 收回直接打到二楼杉木的强窗影和门框前反光，保留西南方向的日轮与散射。
 factors={'过廊窗影':.061,'门内借光':.065,'门廊回光':.18,'院中回光':.51,'楣间返光':.44,'檐外柔光':.768,'门前浮光':.821,'大堂天光':.49,'侧边采光':.684,'东面斜阳':.684,'斜过栏杆的晨光':.408,'东窗格落影':.49,'下层东窗斜阳':.507,'木梯侧光':.707,'柴门落光':.588,'楼梯散光':.71,'楼上反光':.654,'红扇反光':.81,'门前树影':1.224,'对街日光':1.133}
 grouped={'回廊 · 高窗漫射':.57,'大堂 · 青砖返照':.418,'侧廊 · 纸窗反照':.671}
 stain=.68;spec=.17
 if mode=='honey':
  factors.update({'过廊窗影':.022,'门内借光':.042,'门廊回光':.09,'院中回光':.278,'门前浮光':.87,'门前树影':1.32})
  grouped['回廊 · 高窗漫射']=.38
  stain=.52;spec=.126
 assert mode in ('eave','honey')
 changes={};materials={};indoor={}
 for o in scene.objects:
  if o.type!='LIGHT' or o.hide_render or o.data.library or o.library:continue
  key=o.name.split('.')[0]
  if o.name in factors:factor=factors[o.name]
  elif key in grouped:factor=grouped[key]
  else:continue
  old=o.data.energy
  if o.data.users>1:o.data=o.data.copy()
  o.data.energy*=factor
  changes[o.name]=[old,o.data.energy]
 assert all(x in changes for x in ('门内借光','过廊窗影','门廊回光','东面斜阳'))
 for mat in bpy.data.materials:
  if mat.library or not mat.node_tree:continue
  if not any(mat.name.startswith('院落实景 · '+family+' · ')for family in ['门面旧杉','横梁旧木','窗格']):continue
  tree=mat.node_tree
  bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
  if not bs.inputs['Base Color'].is_linked:raise ValueError(mat.name)
  base=bs.inputs['Base Color'].links[0].from_socket
  w=tree.nodes.new('ShaderNodeMixRGB');w.label='檐下杉木 · 旧油色';w.blend_type='MULTIPLY'
  w.inputs[0].default_value=1;w.inputs[2].default_value=(stain,stain*.955,stain*.904,1)
  w.location=bs.location+V((-252,770))
  tree.links.new(base,w.inputs[1]);tree.links.new(w.outputs[0],bs.inputs['Base Color'])
  bs.inputs['Specular IOR Level'].default_value=spec
  rc=bs.inputs['Roughness']
  if rc.is_linked:
   floor=tree.nodes.new('ShaderNodeMath');floor.operation='MAXIMUM';floor.inputs[1].default_value=.583
   floor.location=bs.location+V((-204,-472));floor.label='旧油收光 · 保留木纹起伏'
   tree.links.new(rc.links[0].from_socket,floor.inputs[0]);tree.links.new(floor.outputs[0],rc)
  materials[mat.name]=[stain,spec]
 assert len(materials)>=9
 return dict(name=mode,lights=changes,wood=materials)
def trial(target,mode,names):
 f=B/'m50/yuhang_689.blend';dest=Path(target).resolve()/'trial'/mode
 dest.mkdir(exist_ok=True,parents=True)
 bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False)
 s=bpy.context.scene
 check=apply(s,mode);check.update(prototype=digest(f),script=digest(Path(__file__)))
 (dest/'scene.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),'utf8')
 print('patched',len(check['lights']),len(check['wood']),flush=True)
 s.cycles.device='CPU';s.render.use_persistent_data=True
 s.render.resolution_x=896;s.render.resolution_y=504;s.render.resolution_percentage=100
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
 s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.064
 for key in names:
  c,p=key.split('_',1)
  views=json.loads((B/('m50/yuhang_'+c+'views.json')).read_bytes())
  s.camera=s.objects[views[p]['camera']]
  file=dest/(key+'.jpg')
  if file.exists():continue
  s.render.filepath=str(file);bpy.context.view_layer.update()
  bpy.ops.render.render(write_still=True)
  print('test',key,digest(file),flush=True)
if __name__=='__main__':trial(*sys.argv[sys.argv.index('--')+1:][:2],sys.argv[sys.argv.index('--')+3:])

