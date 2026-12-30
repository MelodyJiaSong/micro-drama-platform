"""Project game routes into set coordinates. This file never edits a scene."""
from pathlib import Path
import sys,math,collections,json
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from through import *
def mapping(card,u,v):
 if card=='sickbed':
  # Two game squares span one entrance, v=10 at the sill. Keep western aisle and desk spacing.
  xs=[-1.18,-.839,-.287,.248,.707,1.296,1.744,2.574,3.552,4.046,4.449,4.791,5.138,5.484]
  # Interpolate from the near edge of the tea table to the lamp at the canopy post.
  if v==0:xs[7:]=[2.47,2.88,3.274,3.701,4.115,4.541,4.952]
  if v==1:xs[7:]=[2.544,2.991,3.404,3.848,4.227,4.621,5.021]
  ys=[5.529,4.887,3.796,3.285,2.768,2.166,1.676,1.183,.679,.232,-.127,-.499,-.999]
  x=xs[u-81];y=ys[v+2]
  # A person turning along the southern wall follows the inner edge of
  # the two 0.59 m leaves. Taper this offset smoothly over the threshold
  # approach only; outside the aperture retain the table and cabinet aisles.
  if 4<v<=9:
   lip=max(0.,min(1.,(2.00-abs(x-1.52))/.90))
   y+=.482*lip*(v-4)/5
  return (x,y,0.)
 from points692 import projection
 return projection(card,u,v)
def calc(card,tree,labels,sitepath,k,out):
 survey='apron' if card=='inn'else card
 grid=work/'game'/('walkable_'+survey+'.json');g=json.loads(grid.read_bytes())
 seen={tuple(q)for q in g['seen']};edges=[(a,(a[0]+du,a[1]+dv))for a in sorted(seen)for du,dv in ((1,0),(0,1))if(a[0]+du,a[1]+dv) in seen]
 if card=='sickbed':
  points={a:mapping(card,*a)for a in seen}
 else:
  table=json.loads((out/'study'/(k+'_walkchart.json')).read_bytes())[card]
  points={tuple(a):tuple(v)for a,v in table['positions']}
  if set(points)!=seen or len(points)!=len(table['positions']):raise ValueError('Incomplete survey '+card)
  if table['minTriangle']<=0 or table['heading']<=0:raise ValueError('Folded projection '+card)
  if any(len(q)!=3 or not all(math.isfinite(x)for x in q) or abs(q[2]-(3.6 if card in ('loft','west','middle')else 0))>.01 for q in points.values()):raise ValueError('Bad floor '+card)
 checks=[(a,a)for a in sorted(seen)]+edges
 problems=collections.defaultdict(set);contacts=[];floor=[];n=0;minD=(1.,'',None)
 rays=[V((math.cos(j*pi/8),math.sin(j*pi/8),0))for j in range(16)]
 def ray(u,v,r):
  hit,normal,idx,d=tree.ray_cast(V(u),v,r)
  return (r,'') if idx is None else (d,labels[idx])
 for a,b in checks:
  p,q=points[a],points[b];steps=math.ceil(math.dist(p,q)/.055)
  for t in range(1 if not steps else steps-1):
   factor=(t+1)/steps if steps else 0
   chart=tuple(round(x+(y-x)*factor,3)for x,y in zip(a,b))
   x,y,z=[i+(j-i)*factor for i,j in zip(p,q)]
   n+=1
   gap,name=ray((x,y,z+.18),V((0,0,-1)),.32)
   if not name or abs(gap-.18)>.075:floor.append((chart,name,gap))
   crown,head=ray((x,y,z+.25),V((0,0,1)),1.63)
   if head:problems[head].add((a,b))
   for h in [.078,.173,.253,.369,.425,.486,.559,.651,.765,.819,.915,1.07,1.17,1.266,1.376,1.463,1.574,1.665,1.765,1.817]:
    for vec in rays:
     d0,key=ray((x,y,z+h),vec,.415)
     if d0<minD[0]:minD=(d0,key,chart)
     if d0<.205-1.e-5:
      problems[key].add((a,b));contacts.append([chart,key,round(d0,5),h])
 bad={k:sorted(v) for k,v in problems.items()}
 print(card,n,len(floor),'contacts',len(contacts),'nearest',minD,flush=True)
 print('ground issues',floor[:6],flush=True)
 for tag,rows in bad.items():print(tag,len(rows),rows[:6],flush=True)
 result=dict(site=k,project=digest(sitepath),layout=digest(out/(k+'_layout.json')),space='yuhang.'+card,grid=digest(grid),standing=len(seen),neighbours=len(edges),blocked=len(g['blocked']),issues=sorted(problems),obstructions=bad,hits=contacts,floor_issues=floor,narrow=contacts[:5],min_radius=.18,buffer=.025,min_distance=minD,samples=n,points=[[list(a),points[a]] for a in sorted(points)])
 save(out/(k+'_survey_'+card+'.json'),result)
if __name__=='__main__':
 ver,k,*cards=sys.argv[sys.argv.index('--')+1:];out=work/ver
 path=out/(k+'_689.blend');bpy.ops.wm.open_mainfile(filepath=str(path));s=bpy.context.scene
 tree,names=world(s,exterior='inn'in cards)
 for card in cards:calc(card,tree,names,path,k,out)

