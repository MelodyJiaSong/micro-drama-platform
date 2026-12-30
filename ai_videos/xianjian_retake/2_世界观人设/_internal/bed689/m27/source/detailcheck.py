"""Read geometry from disk. Exercise every moving casement and verify continuity-critical distances."""
from pathlib import Path
import sys
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from roomlib import *
from mathutils.bvhtree import BVHTree
from sash import pose
m=p/sys.argv[sys.argv.index('--')+1]
def envelope(obs):
 v=[o.matrix_world@V(c)-BASE for o in obs for c in o.bound_box]
 return [[round(fn(a[i]for a in v),5)for i in range(3)]for fn in (min,max)]
def bvh(obs):
 verts=[];faces=[]
 for o in obs:
  ix=len(verts)
  verts.extend([o.matrix_world@v.co for v in o.data.vertices])
  faces.extend([tuple(ix+j for j in f.vertices)for f in o.data.polygons])
 return BVHTree.FromPolygons(verts,faces)
def inspect(k):
 f=m/(k+'_689.blend')
 bpy.ops.wm.open_mainfile(filepath=str(f));s=bpy.context.scene
 def select(label):
  return [o for o in s.objects if o.type=='MESH'and o.name.split('.')[0]=='卧 · '+label]
 a,b=sorted(select('书架顶'),key=lambda o:o.location.x)
 first=envelope([a]);second=envelope([b])
 axis=abs(first[1][1]-second[1][1])
 assert axis<.0001 and .96<second[0][1]-first[0][1]<1.08
 seat=envelope(select('椅座'));table=envelope(select('书案面'))
 clearance=round(table[0][1]-seat[1][1],5)
 assert .410<clearance<.440
 levels={}
 for row,shelf in enumerate([first,second]):
  # Each bound volume uses a single inner paper block under its cover.
  papers=[o for o in select('线装册') if o.active_material and o.active_material.name.startswith('逍 · 书芯')and shelf[0][0]<o.location.x-BASE.x<shelf[1][0]]
  levels['long' if not row else 'short']=[sum(1 for o in papers if .111+j*.309<=o.location.z-BASE.z<.111+(j+1)*.309)for j in range(5)]
  assert all(z>=6 for z in levels['long' if not row else 'short'])
 sides=sorted([x for x in s.objects if '外推角'in x],key=lambda o:o.location.x);assert len(sides)==4
 casing=bvh(select('窗台')+select('窗楣')+select('窗梃')+select('窗间柱')+select('竖壁板')+select('北横枋'))
 sweeps=[];collisions=[]
 # Test solid frame and all other casements, except hinge-to-pivot contacts.
 children=[list(o.children)for o in sides]
 for angle in [0,1,2,3,4,6,8,10,12,15,20,25,30,40,50,60,70,78,81,84,0]:
  pose(s,'开窗',angle)
  leaves=[bvh(v)for v in children]
  for j,leaf in enumerate(leaves):
   for i,other in [(0,casing)]+[(i+1,u)for i,u in enumerate(leaves[:j])]:
    places=leaf.overlap(other)
    if places:collisions.append([angle,j+1,i,len(places)])
  sweeps.append([angle,[round(o.matrix_world.to_euler().z*180/pi,3)for o in sides]])
  assert all(abs(abs(abs(a))-angle)<.003 for a in sweeps[-1][1])
 assert not collisions,collisions
 gap=round(min(envelope([o])[0][1]for o in select('柴顶平木'))-envelope(select('灰褐矮方物'))[1][1],5)
 assert .3<gap<.5
 fabric=envelope(select('灰褐矮方物'))
 hem=[o for o in s.objects if o.name.split('.')[0]=='卧 · 草编包角']
 woven=[o for o in s.objects if o.name.split('.')[0] in ('卧 · 横编','卧 · 细织条')]
 assert .019<fabric[1][2]-fabric[0][2]<.029 and len(hem)==4 and len(woven)>=100
 bed=envelope(select('床榻'))
 frames=envelope([o for o in select('窗扇边框') if o.matrix_world.translation.x<9.654])
 before=round(frames[0][0]-bed[1][0],5)
 assert .24<before<.39 and frames[1][0]<4.5
 rows=sorted(envelope([o]) for o in select('柴顶平木'))
 assert len(rows)==24
 assert max(abs(rows[0][0][1]-r[0][1])for r in rows[::4])<.003
 pots=sorted(select('陶酒坛'),key=lambda a:a.name)
 assert len(pots)==11
 jars=[]
 for a in pots:
  bounds=envelope([a]);r=max(bounds[1][j]-bounds[0][j]for j in [0,1])/2
  jars.append([a.name,*[round((bounds[1][j]+bounds[0][j])/2,5)for j in [0,1]],round(r,5)])
 out=dict(jars=jars,project=digest(f),frame='卧房西南角为原点，东与北为正向，单位米',long=first,short=second,northDelta=axis,
    freePassage=round(second[0][0]-first[1][0],4),books=levels,chair=seat,table=table,chairGap=clearance,
    timber=rows,matSpace=gap,footGap=before,window=frames,bed=bed,fabric=fabric,hem=len(hem),woven=len(woven),openings=sweeps,intersections=collisions,limits='窗扇按原始木构网格测静态角度，排除转轴五金接触，未分析材料力学。')
 save(m/(k+'_details.json'),out)
 print('checked',k,clearance,first,second,levels,'mat',gap,'sweeps',len(sweeps),flush=True)
for k in ('yuhang','yuhang_after'):inspect(k)
