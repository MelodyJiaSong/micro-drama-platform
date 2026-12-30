"""余杭客栈原位校光。按真实的灯、漆面、潮石调节，所有镜头共用一场。"""
import sys,json,math,bpy
from pathlib import Path
from mathutils import Vector as V
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
import proofLight741

def mathinput(tree,bs,name,op,x,label):
 a=bs.inputs[name];v=a.default_value
 if not a.is_linked:
  a.default_value={'MULTIPLY':v*x,'MAXIMUM':max(v,x),'MINIMUM':min(v,x),'ADD':v+x}[op]
  return
 b=tree.nodes.new('ShaderNodeMath');b.operation=op;b.label=label
 b.location=bs.location+V((-360,80-100*list(bs.inputs).index(a)))
 b.inputs[1].default_value=x
 tree.links.new(a.links[0].from_socket,b.inputs[0]);tree.links.new(b.outputs[0],a)
def stain(tree,bs,rgb,label,attr='Base Color'):
 a=bs.inputs[attr]
 if not a.is_linked:
  a.default_value=(*[v*f for v,f in zip(a.default_value,rgb)],1);return
 q=tree.nodes.new('ShaderNodeMixRGB');q.label=label;q.blend_type='MULTIPLY';q.inputs[0].default_value=1
 q.inputs[2].default_value=(*rgb,1);q.location=bs.location+V((-280,610))
 tree.links.new(a.links[0].from_socket,q.inputs[1]);tree.links.new(q.outputs[0],a)
def adjust(s):
 info=proofLight741.apply(s,'eave')
 # 日照的室内反差和院坪干湿区别。井边仅收高光，不抹去湿边。
 extra={'大堂天光':.63,'大堂 · 青砖返照':.555,'门廊回光':.52,'斜过栏杆的晨光':.562,'侧边采光':.792,'东窗格落影':.966,'东面斜阳':.886,'下层东窗斜阳':.81,'过廊窗影':.84,'门内借光':.44,'东座窗光':.731,'楼梯散光':.657,'楣间返光':.435,'门前树影':1.36,'门前浮光':1.042,'井台树影':1.224,'井边反光':1.18,'地面斜光':1.549,'西舍墙脚反光':1.211,'西墙返照':1.147,'对街日光':1.097}
 info.update(name='雨歇 · 杉木檐下与潮石',courtyard=[],hall=[])
 for o in s.objects:
  if o.type!='LIGHT'or o.hide_render or o.library or o.data.library:continue
  key=o.name.split('.')[0]
  if key not in extra:continue
  if o.data.users>1:o.data=o.data.copy()
  old=o.data.energy;o.data.energy=old*extra[key]
  info['lights'][o.name]=[info['lights'].get(o.name,[old])[0],o.data.energy]
 for mat in bpy.data.materials:
  if mat.library or not mat.node_tree:continue
  tr=mat.node_tree;n=mat.name
  bs=next((q for q in tr.nodes if q.type=='BSDF_PRINCIPLED'),None)
  if not bs:continue
  if n.startswith('院落实景 · 雨后院坪'):
   mathinput(tr,bs,'Roughness','MAXIMUM',.299,'潮湿石面 · 稍退水光')
   mathinput(tr,bs,'Coat Weight','MULTIPLY',.652,'板缝余水')
   mathinput(tr,bs,'Coat Roughness','MAXIMUM',.239,'保留倒影')
   stain(tr,bs,(1.49,1.456,1.39),'青石露底')
   info['courtyard'].append(n)
  if n.startswith('余杭内景 · 厅砖'):
   stain(tr,bs,(.68,.682,.715),'旧砖背光')
   mathinput(tr,bs,'Roughness','MAXIMUM',.45,'脚底哑光')
   info['hall'].append(n)
  if n.startswith('余杭内景 · 楮纸'):
   mathinput(tr,bs,'Emission Strength','MULTIPLY',.632,'旧楮纸传光');info['hall'].append(n)
 return info
def pivot(s,view,eye,aim,lens):
 o=s.objects[view['camera']]
 assert not o.parent and not o.constraints and o.data.type=='PERSP' and not o.library
 if o.data.users>1:o.data=o.data.copy()
 o.location=eye;o.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler();o.data.lens=lens
 view.update(eye=list(o.location),target=list(V(aim)),lens=lens)
CAM={
 'hall_wide':((-6.92,-3.46,4.397),(2.196,-7.568,1.249),19.89),
 'loft_side':((-8.873,-8.886,5.224),(-3.965,-3.269,3.428),17.095),
 'hall_wide2':((-7.049,-3.96,4.745),(.196,-7.467,1.31),20.4),
 'loft_side2':((-8.557,-7.178,5.486),(-4.673,-3.738,3.527),16.778),
 'hall_wide3':((-5.386,-2.975,3.981),(2.011,-7.616,1.264),17.77),
 'loft_side3':((-8.667,-6.582,5.337),(-4.199,-3.519,3.784),18.9)}
def trial(dest,sub,k,extras,keys):
 out=Path(dest).resolve()/'trial'/sub;out.mkdir(parents=True,exist_ok=True)
 f=B/('m50/'+k+'_689.blend');bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False)
 s=bpy.context.scene
 check=adjust(s)
 if extras!='-':
  for fmodule in extras.split(','):
   mod=__import__(fmodule)
   check[fmodule]=mod.adjust(s)
   CAM.update(getattr(mod,'CAM',{}))
 check['project']=proofLight741.digest(f)
 (out/'scene.json').write_text(json.dumps(check,indent=2,ensure_ascii=False),'utf8')
 print('applied',len(check['courtyard']),len(check['hall']),flush=True)
 if sub.startswith('gpu'):
  from setup_room import gpu
  gpu(s)
 else:s.cycles.device='CPU'
 s.render.resolution_x=896;s.render.resolution_y=504;s.render.resolution_percentage=100
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
 s.render.use_persistent_data=True;s.cycles.samples=12;s.cycles.use_denoising=True
 s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.071
 for key in keys:
  file=out/(key+'.jpg')
  if file.exists():continue
  if key in ('south','east','north'):
   car=json.loads((B/'m50/inspection/streets_yuhang'/(key+'.json')).read_bytes())
   camera=bpy.data.objects.new(key,bpy.data.cameras.new(key));s.collection.objects.link(camera)
   view={'camera':camera.name};pivot(s,view,car['eye'],car['aim'],car['lens'])
  else:
   c,p=key.rstrip('1234567890').split('_',1)
   view=json.loads((B/('m50/'+k+'_'+(''if c=='bed'else c)+'views.json')).read_bytes())[p]
   if key in CAM:pivot(s,view,*CAM[key])
  s.camera=s.objects[view['camera']];bpy.context.view_layer.update();s.render.filepath=str(file)
  bpy.ops.render.render(write_still=True)
  print('test',key,proofLight741.digest(file),flush=True)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:];trial(*args[:4],args[4:])
