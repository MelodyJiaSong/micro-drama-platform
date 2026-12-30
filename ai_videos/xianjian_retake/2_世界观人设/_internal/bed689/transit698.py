"""同一栋客栈两个楼层和三个上房入口。只改变正交裁切，所有结构与工程坐标保持一致。"""
from pathlib import Path
import sys,json,math
root=Path(__file__).parent;sys.path.insert(0,str(root))
from through import *
from bpy_extras.object_utils import world_to_camera_view
SPECS={
 'hall_floor':(-.76,-3.28,36.211,1.632,'一层全景'),
 'loft_floor':(-.76,-3.28,36.211,5.239,'二层全景'),
 'loft_three':(1.257,.323,25.266,5.239,'北廊三间房与楼梯'),
 'loft_locwest':(-6.352,1.826,16.317,5.239,'梯口与西厢'),
 'loft_locmiddle':(1.151,1.952,16.203,5.239,'中客房和北廊'),
 'loft_locbed':(8.657,1.921,16.338,5.239,'逍遥卧房和廊端'),
 'hall_kitchenturn':(-7.919,-5.487,17.78,1.632,'从账台沿后廊转进厨房'),
 'hall_under':(4.99,1.393,19.931,1.632,'梯下至李大娘房与柴房'),
 'hall_outrooms':(-7.563,1.752,16.862,1.632,'底层两间补景和通路')}
PORTALS={
 'west':(-7.59,-.5,3.622),'middle':(.355,-.5,3.622),'bed':(7.75,-.5,3.619),'landing':(-8.30,-2.814,3.60),
 'hatch':(7.75,5.695,3.6),'sickbed':(1.52,-1.,.022),'store':(9.629,-.965,.02),'annex':(-4.15,-1.,.022),
 'lower':(-13.239,-1.,.022),'kitchen':(-10.503,-7.60,.022),'turn':(-6.,-8.552,.02),
 'stair':(-1.62,-2.835,.14),'entry':(3.4,-12.5,.028),'pole':(7.395,5.487,1.312)}
TAGS={'hall_floor':'sickbed store annex lower kitchen turn stair entry pole','loft_floor':'west middle bed landing hatch',
 'loft_three':'west middle bed landing hatch','loft_locwest':'west middle','loft_locmiddle':'middle bed',
 'loft_locbed':'bed hatch','hall_kitchenturn':'kitchen turn','hall_under':'sickbed store stair pole','hall_outrooms':'lower annex'}
def cameras(axes):
 for name,(x,y,span,cut,_)in SPECS.items():
  card,view=name.split('_',1)
  axes[card][view]=((x,y,15.868),(x,y,3.6 if card=='loft' else 0.),28,span)
def install(cam,nm):
 if nm not in SPECS:return
 x,y,span,cut,note=SPECS[nm]
 cam.data.clip_start=cam.location.z-cut
 cam['包含区域']=note
 cam['取景方法']='正交机位，取景上边朝北，仅使用近裁面。切回正向机位可查看原构件。'
 cam['裁切高度']=cut
def evaluate(v,k,mode,*extra):
 d=root/v;file=d/(k+'_689.blend');out=d/'inspection'/('house_'+k)
 bpy.ops.wm.open_mainfile(filepath=str(file))
 s=bpy.context.scene;pre='after_'if k.endswith('_after')else ''
 s.render.resolution_x=1616;s.render.resolution_y=909;s.render.resolution_percentage=100
 cams={};proof={};digestfile=digest(file)
 layout=d/(k+'_layout.json');index=json.loads(layout.read_bytes())
 links={'west':'房门','middle':'房门','bed':'门槛','hatch':'暗板','store':'柴房门','pole':'竖杆','turn':'廊门帽','kitchen':'厨房门','landing':'转角地槛','entry':'堂门槛','stair':'梯脚','sickbed':'房门','lower':'房门','annex':'房门'}
 check={}
 for name,tag in links.items():
  unit=dict(hatch='bed',pole='store',turn='kitchen',stair='hall',landing='loft',entry='hall').get(name,name)
  if unit not in index:continue
  rec=index[unit]['anchors'][tag]
  here=s.objects[rec[0]].matrix_world.translation
  assert (here-V(rec[1:])).length<.003 and math.dist(here[:2],PORTALS[name][:2])<.003
  check[name]=[rec[0],*list(here)]
 wanted=list(SPECS)if not extra else extra
 for nm in wanted:
  cam=s.objects[pre+nm]
  x,y,span,cut,note=SPECS[nm]
  assert cam.data.type=='ORTHO' and abs(cam.data.ortho_scale-span)<.0001 and abs(cam.location.z-cam.data.clip_start-cut)<.0001
  assert math.dist(cam.location[:2],(x,y))<.0002 and abs(cam.matrix_world.to_quaternion().angle)<.001
  points={t:[round(a,6)for a in world_to_camera_view(s,cam,V(PORTALS[t]))]for t in TAGS[nm].split()}
  print('CLIP',nm,note,points,flush=True)
  assert all(.003<u<.997 and .003<w<.997 and z>cam.data.clip_start for u,w,z in points.values())
  proof[nm]=dict(camera=cam.name,eye=list(cam.location),span=span,plane=cut,positions=points)
  cams[nm]=dict(camera=cam.name)
 if mode=='render':
  from setup_room import render
  render(s,cams,out,wanted,1824,14)
  for nm in wanted:proof[nm]['image']=digest(out/(nm+'.jpg'))
  assert digestfile==digest(file)
  if not extra:save(d/(k+'_sections.json'),dict(site=k,project=digestfile,layout=digest(layout),anchors=check,views=proof,program=digest(Path(__file__)),description='同楼正交剖面，只裁掉高处遮挡。上方为北，西客房、中客房、李逍遥卧房自西向东。下层两间补景为影片延伸。'))
if __name__=='__main__':evaluate(*sys.argv[sys.argv.index('--')+1:])

