"""沿首访墓地成片中树干断纹像素发射射线，追踪真实来源。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,save,D
from niche import *
from collections import defaultdict,Counter
ver=sys.argv[-1];_,m,s=load(ver,'tomb')
c=s.objects['tomb_front'];dg=bpy.context.evaluated_depsgraph_get()
corners=c.data.view_frame(scene=s)
eye=c.matrix_world.translation;turn=c.matrix_world.to_3x3()
out={}
def cast(x,y):
 u=(x+.5)/1152;v=(y+.5)/648
 q=corners[0].lerp(corners[1],v)*u+corners[3].lerp(corners[2],v)*(1-u)
 vec=(turn@q).normalized();hit=s.ray_cast(dg,eye+vec*c.data.clip_start,vec)
 if not hit[0]:return None
 obj=hit[4]
 a,b=hit[1:3];n=obj.name
 return [n,obj.get('part',''),[round(z,5)for z in a],[round(z,3)for z in b],hit[3],obj.active_material.name if obj.active_material else '-']
for x,y in [(272,137),(576,141),(768,77),(954,36),(421,86),(559,114),(691,131),(495,365)]:
 arr=[cast(x,j)for j in range(max(0,y-11),y+12)]
 out[x,y]=arr
 print((x,y),[(k,a[0]if a else None,a[2]if a else None)for k,a in enumerate(arr)if k in (0,11,22)],flush=True)
classes=defaultdict(list);suspect=[]
for o in s.objects:
 if o.type!='MESH':continue
 if o.name.startswith(('树干','树身','苍树','枝桠','竹干','后林','苍松','桦','树枝','杉','林后','林间','老树','柏','原野','近树','树根','枝杈','树木','林缘'))or any(x and o.name==x[0]for arr in out.values()for x in arr):
  pts=[o.matrix_world@V(p) for p in o.bound_box]
  b=[[round(f(p[i]for p in pts),4)for i in range(3)]for f in [min,max]]
  cl=(o.name.split('.')[0],o.get('part',''),o.users_collection[0].name,o.active_material.name if o.active_material else None)
  if b[1][1]>35 and b[0][1]<85:
   classes[cl].append([o.name,b,list(o.location),list(o.scale),len(o.data.vertices),o.hide_render])
print('类',[(k[0],k[1],k[3],len(v))for k,v in classes.items()][:30],flush=True)
save(D/'reconciliation'/('forest_'+ver+'.json'),dict(samples={str(p):r for p,r in out.items()},woods=[dict(key=k,obs=v)for k,v in classes.items()]))
