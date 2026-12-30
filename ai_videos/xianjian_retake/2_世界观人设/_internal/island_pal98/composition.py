"""到场检查。读取场景边界与面数，形体抽样与全部集合归属印证。"""
import sys,os;sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from probe import *
def inspect(s):
 groups={};counts=Counter();types=defaultdict(Counter);polys=Counter();draw=Counter();c=defaultdict(set);sizes={};verts=Counter()
 bboxes={}
 coll_of=defaultdict(list)
 for col in bpy.data.collections:
  for obj in col.objects:coll_of[obj].append(col)
 for o in s.objects:
  key=o.get('part','')
  types[key][o.name.split('.')[0].split(' · ')[0]]+=1;counts[key]+=1
  for coll in coll_of[o]:c[key].add(coll.name)
  if o.type!='MESH':continue
  m=o.data;draw[key]+=len(m.polygons)
  if m.name not in sizes:
   sizes[m.name]=len(m.polygons);polys[key]+=len(m.polygons);verts[key]+=len(m.vertices)
  bbox=bboxes.setdefault(key,[[1e4]*3,[-1e4]*3])
  for v in o.bound_box:
   for i,vv in enumerate(o.matrix_world@Vec(v)):
    bbox[0][i]=min(vv,bbox[0][i]);bbox[1][i]=max(vv,bbox[1][i])
 names={}
 def refs(t):
  names[t.name]=dict(hidden=t.hide_render,root=[k.name for k in t.children],n=len(t.objects))
  for k in t.children:refs(k)
 refs(s.collection)
 return dict(name=s.name,cameras=len([o for o in s.objects if o.type=='CAMERA']),polys=sum(polys.values()),draw=sum(draw.values()),objects=len(s.objects),meshes=len(sizes),vertices=sum(verts.values()),images=sum(bool(im.packed_file)for im in bpy.data.images),collections=names,parts={key:dict(n=counts[key],p=polys[key],draw=draw[key],bbox=bboxes.get(key),collections=sorted(c[key]),names=dict(t.most_common()))for key,t in types.items()})
if __name__=='__main__':
 ver,*kinds=sys.argv[sys.argv.index('--')+1:]
 for k in kinds:
  dst,meta,s=load(ver,k)
  obj=inspect(s)
  save(dst/(k+'_inventory.json'),obj)
  print(k,obj['polys'],obj['draw'],obj['objects'],flush=True)
