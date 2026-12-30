import numpy as np, json, re
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1]
def read(p):return json.loads(p.read_text('utf-8-sig'))
data=read(W/'m50_yuhang.json')
lights={}
for nm,z in data['lights'].items():
 tp,pos,axis,power,color,hide=z
 if axis[1]<=0 or pos[1]>-12.5:continue
 dist=(-12.5-pos[1])/axis[1]
 anchor=np.array(pos)+np.array(axis)*dist
 if -18<anchor[0]<18 and -1<anchor[2]<9:
  lights[nm]=dict(type=tp,location=pos,axis=axis,power=power,linear_rgb=color,hit_wall=anchor.round(4).tolist(),ray=round(dist,4),hidden=hide)
def unit(x):return x/np.linalg.norm(x)
def proj(cam,pt):
 axis=unit(np.array(cam['axis']))
 right=unit(np.cross(axis,np.array([0,0,1])))
 up=unit(np.cross(right,axis))
 x=np.array(pt)-np.array(cam['eye']);f=float(np.dot(x,axis))
 dx=np.dot(x,right)/f;dy=np.dot(x,up)/f
 mult=1440*cam['lens']/cam['sensor']
 return [round(720+dx*mult-1440*cam['shift'][0],1),round(405-dy*mult+1440*cam['shift'][1],1)]
out=dict(lights=lights,cameras={})
for angle in ['front','wide','side','reverse','wash']:
 cam=data['cameras']['inn_'+angle]
 print(angle,cam['shift'],cam['sensor'])
 points={}
 for n,v in data['objects'].items():
  if not (re.match('墙裙|水面$|汲水桶|洗衣桶|洗衣盆|横匾|庭门地槛|门石$|素纱灯|晾布|院东木桶|盆中水|井石苔痕',n) or n in ('西舍 · 南扇','西舍 · 北扇')):continue
  c=np.mean([v[0],v[1]],0)
  if np.dot(c-np.array(cam['eye']),cam['axis'])<=.001:continue
  uv=proj(cam,c)
  if not(0<uv[0]<1440 and 0<uv[1]<810):continue
  if n.startswith('墙裙') and (abs(c[1]+12.5)>.2 or c[2]<3.5):continue
  points[n]=dict(center=c.round(5).tolist(),pixel=uv,materials=v[4])
  if angle=='front' and n.startswith('墙裙'):print(n,uv,v[4])
 for name,t in lights.items():
  p=t['hit_wall']
  if np.dot(np.array(p)-np.array(cam['eye']),cam['axis'])<=0:continue
  points['beam/'+name]=proj(cam,p)
 out['cameras'][angle]=points
print({n:z['hit_wall'] for n,z in lights.items()})
(W/'projected.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf-8')
