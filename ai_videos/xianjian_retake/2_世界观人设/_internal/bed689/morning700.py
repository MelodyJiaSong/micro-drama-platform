"""余杭客栈，试算李大娘卧房北窗进光。只对内存中的工作副本做光学实验。"""
from pathlib import Path
import sys,json,math,hashlib,bpy
from mathutils import Vector as V
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def daylight(scene,profile):
 # Each lamp is scoped to the rear first-floor chamber.
 floor=[m for m in bpy.data.materials if m.name.startswith('大娘房 · 哑光旧砖')]
 assert len(floor)==7
 for m in floor:
  graph=m.node_tree;bs=graph.nodes['Principled BSDF']
  if m==floor[0]:print('stone',[(k,bs.inputs[k].default_value,len(bs.inputs[k].links))for k in ('Specular IOR Level','Roughness')],flush=True)
  rough=bs.inputs['Roughness']
  if rough.links:
   factor=graph.nodes.new('ShaderNodeMapRange')
   factor.inputs['To Min'].default_value=.785;factor.inputs['To Max'].default_value=.952
   factor.location=(111,-241)
   graph.links.new(rough.links[0].from_socket,factor.inputs['Value']);graph.links.new(factor.outputs[0],rough)
  bs.inputs['Specular IOR Level'].default_value=.071
  tone=bs.inputs['Base Color'].links[0].from_node
  tone.inputs[0].default_value=.025
  tone.inputs[2].default_value=(.54,.54,.556,1.)
 lamp={}
 for o in scene.objects:
  if o.library or o.type!='LIGHT':continue
  name=o.name.split('.')[0]
  if name=='后院日光' or (-2<o.location.x<7.08 and -.8<o.location.y<7.6 and .1<o.location.z<3.4):
   if name in ('窗前软光','窗楣余光','床头回光','近门回光','后院日光','榻侧 · 纱帐漫反射'):lamp[name]=o
 assert len(lamp)==6,list(lamp)
 for name,power in {'窗前软光':418,'窗楣余光':790,'近门回光':212,'床头回光':56,'榻侧 · 纱帐漫反射':27}.items():
  lamp[name].data.energy=power
 lamp['窗前软光'].data.color=(1.,.952,.855)
 lamp['窗前软光'].data.size=3.241;lamp['窗前软光'].data.size_y=1.245
 lamp['近门回光'].data.color=(1.,.942,.88)
 sun=lamp['后院日光']
 sun.location=(4.594,8.27,3.437)
 sun.rotation_euler=(V((.782,2.923,.052))-sun.location).to_track_quat('-Z','Y').to_euler()
 sun.data.color=(1.,.799,.569);sun.data.spot_blend=.515;sun.data.spot_size=1.353
 sun.data.shadow_soft_size=.018;sun.data.energy=9814
 if profile=='amber':
  lamp['窗前软光'].data.energy=590
  lamp['近门回光'].data.energy=316
  sun.location=(3.606,7.71,3.26)
  sun.rotation_euler=(V((1.891,3.421,.052))-sun.location).to_track_quat('-Z','Y').to_euler()
  sun.data.energy=17680;sun.data.spot_size=1.52
 print('LIGHT',profile,[k for k in lamp],flush=True)
def trial(v,profile,*names):
 file=R/v/'yuhang_689.blend';before=digest(file)
 bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
 scene=bpy.context.scene
 daylight(scene,profile)
 from setup_room import render
 cams=json.loads((R/v/'yuhang_sickbedviews.json').read_bytes())
 folder=R/v/'diagnostics'/('light_'+profile)
 render(scene,cams,folder,list(names)or['side','wide','front'],1152,16)
 assert before==digest(file)
if __name__=='__main__':trial(*sys.argv[sys.argv.index('--')+1:])
