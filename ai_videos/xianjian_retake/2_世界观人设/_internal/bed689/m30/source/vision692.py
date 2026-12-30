"""Check camera frusta on the actual 3-D set. Never mistake a wall/column for a usable take."""
from pathlib import Path
import sys,math,statistics,collections
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from through import *
v,k,*cards=sys.argv[sys.argv.index('--')+1:]
folder=work/v;project=folder/(k+'_689.blend')
bpy.ops.wm.open_mainfile(filepath=str(project))
s=bpy.context.scene
s.render.resolution_percentage=100;s.render.resolution_x=1440;s.render.resolution_y=810
tree,labels=world(s,exterior=True)
def cast(eye,r,up,forward,a,b):
 loc,n,idx,length=tree.ray_cast(eye,(r*a+up*b+forward).normalized(),24.)
 return (length,labels[idx]) if idx is not None else (24.,'')
def test(key):
 c=s.objects[key];matrix=c.matrix_world
 eye=matrix.translation
 corners=[matrix.to_3x3()@item for item in c.data.view_frame(scene=s)]
 centre=sum(corners,V((0,0,0)))/4;right=(corners[0]-corners[3])/2;up=(corners[0]-corners[1])/2
 rays=[]
 for i in range(-14,15):
  for j in range(-8,9):
   a=i/14.5;b=j/8.5
   d,tag=cast(eye,right,up,centre,a,b)
   rays.append((a,b,d,tag))
 focus=[row for row in rays if abs(row[0])<.35 and abs(row[1])<.42]
 n=len([t for t in rays if t[2]<.54]);nf=len([t for t in focus if t[2]<.65])
 middle=focus[len(focus)//2]
 front=collections.Counter(x[3]for x in rays if x[2]<.76)
 reason=n/len(rays)>.22 or nf/len(focus)>.14 or middle[2]<.65
 detail=key in ('bed_latch','after_bed_latch') and .46<middle[2]<.57 and middle[3]=='卧 · 床脚内藏木舌'
 row=dict(camera=key,eye=list(eye),rays=len(rays),width=s.render.resolution_x,height=s.render.resolution_y,lens=c.data.lens,
   near=n,center=len(focus),blocked=nf,axis=middle[2:],nearest=front.most_common(3),nearSubject=detail,needsReview=reason and not detail,
   median=round(statistics.median(x[2] for x in rays),4))
 if reason and not detail:print('REVIEW',key,n,nf,middle[2:],row['nearest'],flush=True)
 return row
result={}
for card in cards or ['bed','store','sickbed','hall','loft','kitchen','west','middle','annex','lower','inn']:
 path=folder/(k+'_'+(''if card=='bed'else card)+'views.json')
 if path.exists():src=json.loads(path.read_bytes())
 else:
  assert k.endswith('_after')
  pref='after_'+card+'_'
  src={o.name[len(pref):]:{'camera':o.name}for o in s.objects if o.name.startswith(pref)and o.type=='CAMERA'}
  assert all(i in src for i in ('front','side','reverse','wide'))
 for pose,data in src.items():
  name=data['camera']
  c=s.objects.get(name)
  if not c or c.data.type!='PERSP':continue
  result[card+'_'+pose]=test(name)
save(folder/(k+'_visibility.json'),dict(site=k,project=digest(project),layout=digest(folder/(k+'_layout.json')),frusta=result))
print('inspected',len(result),'flagged',sum(k['needsReview'] for k in result.values()),flush=True)

