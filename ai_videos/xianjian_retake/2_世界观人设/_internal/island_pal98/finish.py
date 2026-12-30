"""将修复落在同一底图，记录门、池、内室、岛岸的实测机位。"""
import sys,os;sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from probe import *
from foundation import mountains,blossom,border,verdure
from guardians import tableau
def framings(R,meta):
 s=R.scene
 data=json.loads((base/(R.state+'_map.json')).read_bytes())
 custom={k:g for k in data for v,g in data[k].get('views',{}).items()if 'camera'in g for k in [g['camera']]}
 R.extra.update(custom)
 for item in data.values():
  for g in item.get('views',{}).values():
   if 'camera'in g:R.extra[g['camera']]=g
 for k,v in {
  'palace':(.263,15.122,15,27.461,11.673),'palacereverse':(-8.07,15.34,14,15.472,10.22),'palaceincense':(-5.56,15.4,14,9.223,10.49),
  'stonegate':(0,2.191,18.3,25.22,11.331),'morning':(1.203,-5.77,27.8,33.236,17.812),
  'hallway':(0,5.012,15,22.164,12.64),'clearwell':(5.04,29.137,16.25,15.154,13.802),
  'poolside':(5.024,30.07,17,8.29,14.126),'pill':(-5.04,29.137,15.6,15.18,12.931),
  'pillclose':(-5.04,31.263,15,5.019,12.363),'vow':(.25,24.334,13.591,9.203,11.147)}.items():
  x,y,z,span,near=v;info=data[k]['views']['plan'];obj=s.objects[info['camera']]
  obj.data.type='ORTHO';obj.data.ortho_scale=span;obj.data.clip_start=near
  obj.location=(x,y,z);obj.rotation_euler=(0,0,0)
  info.update(eye=[x,y,z],target=[x,y,0],near=near,span=span)
 def angle(name,eye,tgt,lens):
  o=s.objects[name];o.location=eye;o.rotation_euler=(Vec(tgt)-Vec(eye)).to_track_quat('-Z','Y').to_euler()
  o.data.lens=lens;R.extra[name].update(eye=eye,target=tgt,lens=lens)
 for key in ('stonegate','morning'):
  if key=='stonegate':angle(data[key]['views']['reverse']['camera'],(-.118,2.356,1.637),(.404,-4.921,.75),23.533)
 # High oblique of the complete western burial ground.
 R.zone('cameras','23 · 宫室全貌及葬后勘景');R.group('atlas','无切墙总图与后山')
 view(R,'mounds_front',(-2.55,33.44,1.86),(-3.4,39.36,.573),22)
 view(R,'mounds_reverse',(-8.261,43.37,2.44),(-6.435,37.38,.27),21)
 view(R,'mounds_side',(3.117,36.433,1.55),(-8.42,39.41,.531),25)
 view(R,'mounds_wide',(-6.43,32.857,5.458),(-5.89,39.41,.531),15)
 view(R,'mounds_plan',(-5.61,39.38,32),(-5.61,39.38,0),30,20.51).data.clip_start=30.29
 R.extra['mounds_plan'].update(near=30.29)
 view(R,'north_range',(20.064,49.397,14.288),(-.341,19.206,1.976),26)
 view(R,'shrine_whole',(24.99,-32.515,19.13),(.605,11.244,1.103),30)
 view(R,'shrine_plan',(.064,8,101),(.064,8,0),32,101)
 view(R,'shrine_open',(.064,16,101),(.064,16,0),32,65).data.clip_start=98.347
 R.extra['shrine_open']['near']=98.347
 bpy.context.view_layer.update()
 for key,info in R.extra.items():
  o=s.objects.get(key)
  if not o:continue
  if o.type!='CAMERA':raise ValueError(key)
  info['ratio']=.5625
  info['eye']=list(o.location);info['lens']=o.data.lens;info['near']=o.data.clip_start
  info['span']=o.data.ortho_scale if o.data.type=='ORTHO'else None
  tgt=o.matrix_world.to_quaternion()@Vec((0,0,-1))
  info['target']=list(o.location+tgt*(o.location-Vec(info['target'])).length)
 meta['cameras']=R.extra
def finish(ver,k):
 out=D/ver;out.mkdir(exist_ok=True)
 file=out/(k+'.blend');assert not file.exists()
 dst,meta,s=load('v05',k)
 R=Set(s,'仙灵岛 · 林岸与镜位',k);R.extra=meta['cameras']
 for o in list(s.objects):
  if o.get('part')=='stonegate.aftermath'and o.name.startswith('枯枝'):
   o.location+=Vec((5.16,-.081,0));print('移枝',o.name,tuple(center(o)),flush=True)
 framings(R,meta)
 print('机位',len(R.extra),flush=True)
 tableau(R);mountains(R);blossom(R);border(R);verdure(R,meta)
 bpy.context.view_layer.update()
 s.camera=s.objects['stonegate_front' if not k.endswith('after') else 'after_palace_front']
 s['全景']='shrine_whole 看宫外斜面，shrine_plan 看四向完整山墙屋面，shrine_open 为相机剖视。按 Numpad 0 切换。'
 s['地形']='外岸坡地、深水和远山是低置信度的连景推断，不是新增游戏区域。'
 s['用途']='制作设计与勘景。摄影原图、审核结论和有效版本请以实例首页为准。'
 for screen in bpy.data.screens:
  for a in screen.areas:
   if a.type=='VIEW_3D':
    area=a.spaces.active;area.camera=s.camera;area.clip_start=.022;area.clip_end=750
    area.overlay.show_extras=False;area.overlay.show_floor=False
    region=area.region_3d
    region.view_perspective='CAMERA';region.view_camera_zoom=9.6;region.view_camera_offset=(0,0)
 print('存档',len(s.objects),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,check_existing=False)
 meta['parent']=meta['project'];meta['project']=digest(file);meta['count']=len(s.objects)
 save(out/(k+'_scout.json'),meta);print('完成',k,meta['project'],flush=True)
if __name__=='__main__':
 ver,*keys=sys.argv[sys.argv.index('--')+1:]
 for k in keys:finish(ver,k)
