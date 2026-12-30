"""仅在 Blender 后台打开主工程，测量机位、落点并输出核对投影。"""
from pathlib import Path
import bpy,sys,math,hashlib,json,os
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import D,E,R,H,Z,get,put,sha,ref
sys.path.insert(0,str(H.resolve()))
from walkcheck import BV
site=sys.argv[sys.argv.index('--')+1]
registry=get(R)
env=registry['environments'][site]
table={a['id']:a for a in registry['assets']}
project=table[env['blender']['id']]
if '--m11' in sys.argv:
 version='m11'
 def candidate(rel,kind):
  found=next((a for a in registry['assets'] if a.get('path')==rel.as_posix() and a.get('sha256')==sha(rel)),None)
  return found or {'id':f'slt135_{site}_m11_{kind}','version':version,'path':rel.as_posix(),'sha256':sha(rel)}
 project=candidate(H/version/(site+'.blend'),'project')
 layout0=candidate(H/version/(site+'_layout.json'),'layout')
 table[layout0['id']]=layout0
 env={**env,'blender':ref(project),'layout':ref(layout0)}
studio=Z/'survey'/env['blender']['version']/site
studio.mkdir(parents=True,exist_ok=True)
path=Path(project['path']).resolve()
assert sha(path)==env['blender']['sha256']
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.frame_set(1)
for item in s.objects:
 if item.type=='CAMERA':item.hide_render=True
bpy.context.view_layer.update()
if site=='temple' and '--hero' in sys.argv:
 from s58_set import pack
 pack()
ground,hard=BV('walk'),BV('hard')
surveys=get(H/'camera_survey.json')
out={'engine':bpy.app.version_string,'site':site,'project':ref(project),'layout':env['layout'],'shots':{}}
s.render.resolution_x=960
s.render.resolution_y=540
s.render.resolution_percentage=100
s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.film_transparent=False
s.render.use_compositing=False
s.render.use_sequencer=False
s.render.engine='BLENDER_WORKBENCH'
s.display.render_aa='FXAA'
sd=s.display.shading
sd.light='STUDIO'
sd.color_type='MATERIAL'
sd.show_cavity=True
sd.cavity_type='WORLD'
sd.show_specular_highlight=False
s.view_settings.view_transform='Standard'
s.view_settings.exposure=0
s.view_settings.gamma=1
s.render.use_border=False
def floor(x,y,g):
 z,support=ground.floor(x,y,g)
 return [round(float(z),4) if z is not None else None,support]
def dist(pt):
 hits=[q.near(pt,5) for q in (hard,ground)]
 return min([[round(v[2],4),v[1]] for v in hits if v]+[[5,'5m+']])
def sight(pt,tgt):
 d=V(tgt)-V(pt)
 ordered=[b.ray(pt,d.normalized(),max(.001,d.length-.040)) for b in (hard,ground)]
 return [ [v[1],round(v[2],3)] for v in ordered if v]
layout=get(table[env['layout']['id']]['path'])[site]
if '--trace' in sys.argv:
 from csv import DictReader
 key='ep05_s6_st5'
 assert site=='temple'
 prior=get(studio/'measured.json')
 assert prior['project']==out['project'] and prior['layout']==out['layout']
 p=Z/'assets'/key
 rows=list(DictReader((p/'camera.csv').open(encoding='utf-8-sig')))
 assert len(rows)==720
 samples=[]
 for row in rows:
  eye=V([float(row[k])for k in ('x','y','h')])
  aim=V([float(row[k])for k in ('tx','ty','th')])
  pos=V([float(row[k])for k in ('c6hipsX','c6hipsY','c6hipsH')])
  samples.append({'frame':int(row['frame']),'clearance':dist(eye),'blocked':sight(eye,aim),'sightToActor':sight(eye,pos)})
 marks=[]
 for n,x,y,z in [('approach',.127,-1.96,-.1796),('landing',.127,-3.70,-.1965),('witness',-.154,-7.124,-.3525),('bow',-1.006,-4.008,-.19),('bottle',.081,-2.125,-.185)]:
  hit=ground.ray(V((x,y,1.65)),(0,0,-1),4)
  marks.append([n,x,y,z,round(hit[0][2],5) if hit else None,hit[1] if hit else None])
 collisions=0
 for row in DictReader((p/'steel.csv').open(encoding='utf-8-sig')):
  pt=V((.127-float(row['tipZ']),-3.7+float(row['tipX']),-.1965+float(row['tipY'])))
  if hard.near(pt,.012):collisions+=1
 print('TRACE',min(x['clearance']for x in samples),sum(bool(x['blocked'])for x in samples),sum(bool(x['sightToActor'])for x in samples),collisions,marks)
 put(p/'clearance.json',dict(scene=out['project'],csv=sha(p/'camera.csv'),hardSurfaceCloseTips=collisions,ground=marks,frames=samples))
 info={**prior['shots'][key]['camera'],'target':[.127,-1.96,1.5995]}
 surveys={key:dict(shot=key,camera=info,instance=site,camTravel=[0,0,0])}
 studio=studio/'moving'
 studio.mkdir(exist_ok=True)
for row in surveys.values():
 key=row['shot']
 if row['instance']!=site:continue
 info=row['camera']
 camdata=bpy.data.cameras.new(key)
 cam=bpy.data.objects.new(key,camdata)
 s.collection.objects.link(cam)
 cam.location=eye=V(info['eye'])
 target=V(info['target'])
 cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler()
 camdata.sensor_fit='HORIZONTAL'
 camdata.sensor_width=info['sensorMm']
 camdata.lens=info['lensMm']
 camdata.clip_start=.018
 camdata.clip_end=1800.
 camdata.dof.use_dof=False
 s.camera=cam
 bpy.context.view_layer.update()
 def screen(p):
  c=world_to_camera_view(s,cam,V(p))
  return [round(c.x,5),round(1-c.y,5),round(c.z,4)]
 center=screen(target)
 assert max(abs(.5-center[i]) for i in (0,1))<.0002
 samples=[dist(eye+V(row['camTravel'])*(j/30-.5)) for j in range(31)]
 check=dict(camera=info,centre=center,clearance=dist(eye),travel=row['camTravel'],minimumClearance=min(samples),foreground=sight(eye,target),anchors={k:screen(v[1:]) for k,v in layout['anchors'].items()})
 near=ground.ray(target+V((0,0,0.15)),(0,0,-1),8)
 check['floor']=[round(near[0][2],4),near[1]] if near else None
 f=studio/(key+'.png')
 if not f.is_file() or '--force' in sys.argv:
  s.render.filepath=str(f.resolve())
  bpy.ops.render.render(write_still=True)
 check['projection']={'path':f.as_posix(),'sha256':sha(f)}
 out['shots'][key]=check
 put(studio/'measured.json',out)
 print('PROJECTION',key,check['floor'],check['clearance'],check['foreground'],flush=True)
 bpy.data.objects.remove(cam,do_unlink=True)
assert sha(path)==env['blender']['sha256']
