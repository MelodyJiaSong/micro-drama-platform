"""Place the measured production set at the game threshold. This is a film coordinate system."""
from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'episodes/ep01/_internal/input_completion'))
from base import *
from tools import asset_registry as ar
R=art/'_internal/bed689';m=R/sys.argv[1];treepath=d/ar.SPACES;t=read(treepath);n=t['nodes'];before=sha(treepath);meta=sha(regpath)
x=read(m/'yuhang_extent.json');y=read(m/'yuhang_after_extent.json')
for a in ('yard','main','threshold','overlap','windowGap','deskWindow'):assert x[a]==y[a]
for a in (x,y):assert a['blender']==reg['buildings'][a['site']]['blender']['sha256']
front=read(R/'game/street/frontage.json')['paths'];walk=read(R/'game/inn_exit/walk.json')
assert [v['map']for v in walk]==[5,5,4,4,4,4,4,4,5]
assert [v['u']for v in walk]==[95,95,137,137,137,137,137,137,95]
assert [v['v']for v in walk]==[17,16,71,70,70,71,72,73,17]
portals=sorted([int(k)+95 for k,v in front.items()if v[-1][0]==4]);assert portals==[94,95]
wall=sorted([int(k)+95 for k,v in front.items()if v[-1][2]==17]+portals)
assert wall==list(range(88,102))
# Geometry origin and PAL origin are both determined at the centre of the two-cell doorway.
game=[94.5,16];design=20/len(wall);translation=[-i for i in x['threshold']]
seen=set()
acq=d/'0_research/game_capture/_internal/_internal/s020_s119'
for f in (acq).glob('ch*/visits.jsonl'):
 for s in f.read_text('utf8').splitlines():
  row=json.loads(s)
  if row['s']==5:
   a,b=row['xy'];seen.add(((a+2*b)/32,(2*b-a)/32))
for v in front.values():
 for zone,a,b in v:
  if zone==5:seen.add((a,b))
def envelope(b):
 lo,hi=b
 return [round((i+j)/2,6)for i,j in zip(lo,hi)],[round(j-i,6)for i,j in zip(lo,hi)]
def delta(a,b):return [round(i-j,6)for i,j in zip(a,b)]
def add(a,b):return [round(i+j,6)for i,j in zip(a,b)]
def frame(center,size):return dict(origin=center,size=size,yaw=0.)
# The town box encloses the currently surveyed backlot, never a claim about the size of the original map.
lod=read(m/'lod/yuhang.json')
assert all(a['maxError']<=.0003 for a in lod['levels'])
yard=[add(v,translation)for v in x['yard']];building=[add(v,translation)for v in x['main']]
points=[[(u-game[0])*design,(game[1]-v)*design,0] for u,v in seen]+yard
bounds=[[math.floor(min(z))for z in zip(*points)],[math.ceil(max(z))for z in zip(*points)]]
town,ts=envelope(bounds);site,ss=envelope(yard);main,ms=envelope(building)
n['town'].update(placement=frame(town,ts),observed='客栈南面入门。实机地图 5 的两格门洞通往地图 4，同路可往返。',design='以客栈门槛中心为拍摄原点。边界只包围已实测街段和布景，不代表全镇的历史尺寸。')
n['yuhang'].update(placement=frame(delta(site,town),ss),built='门前两柱内侧距中线各 1.023 米。客栈与庭院范围由两套工程回读，排除院外远景和窗外布光的延伸物。')
n['main'].update(placement=frame(delta(main,site),ms),built='客栈门中为拍摄原点。主楼从基础至屋脊，坐标由两份工程的可见几何回读。')
for level,z in [('f1',1.8),('f2',5.4)]:
 n[level]['placement']['origin']=delta(add([1.25,0.,z],translation),main)
n['yuhang.inn']['placement']=frame([0.,0.,0.],ss)
p=next(p for p in t['passages']if p['start']=='yuhang.bed'and p['end']=='yuhang.store')
p.pop('frame',None)
def world(key,start):
 while n[key]['parent']:
  frame=n[key]['placement'];assert frame['yaw']==0
  start=add(start,frame['origin']);key=n[key]['parent']
 return start
opening=world('yuhang.bed',p['startPoint']);assert opening==world('yuhang.store',p['endPoint'])==[7.75,11.2,3.6],opening
assert world('yuhang.bed',[-1,-3.25,-1.8])==[7.75,5.5,3.6]
proof=dict(format='yuhang-location/v1',buildings=[x,y],reference=[{'path':f.as_posix(),'sha256':sha(f)}for f in (R/'game/inn_exit/walk.json',R/'game/street/frontage.json',*sorted(acq.glob('ch*/visits.jsonl')))],origin=game,wall=wall,door=portals,streetScale=design,measurement='按原主立面 20 米跨 14 格确定街段工作范围。室内为另一张地图，独立换算。加宽的东翼不平移原门。',mapVisits=sorted(seen),scope=bounds,blenderToWorld=translation,opening=opening,frames={k:n[k]['placement']for k in ('town','yuhang','main','f1','f2','yuhang.bed','yuhang.store','yuhang.inn')})
catalog=ar.Registry.model_validate(reg);spatial=ar.SpatialCatalog.model_validate(t);spatial.validate_assets(catalog)
print('site/local',site,main,'opening',opening,'cities',bounds,'gaps',spatial.gaps('yuhang.bed','yuhang'))
assert not spatial.gaps('yuhang.bed','yuhang')and not spatial.gaps('yuhang.store','yuhang')
assert sha(treepath)==before and sha(regpath)==meta
if '--apply' in sys.argv:
 save(m/'site.json',proof);save(treepath,t)
