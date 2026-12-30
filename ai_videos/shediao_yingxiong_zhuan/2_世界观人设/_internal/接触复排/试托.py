import bpy,sys,json,hashlib,base64
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import numpy as np
base=Path(__file__).resolve().parent
dest=base/'读回';dest.mkdir(exist_ok=True)
def tree(ob):
 return BVHTree.FromPolygons([v.co for v in ob.data.vertices],[p.vertices[:]for p in ob.data.polygons])
def gap(x,T):
 v,n,_,d=T.find_nearest(x)
 return d if (x-v).dot(n)>0 else -d
bpy.ops.wm.open_mainfile(filepath=str(base/'k077.blend'),load_ui=False)
s=bpy.context.scene;s.frame_set(29)
blade=bpy.data.objects['铁剑·平托'];bt=tree(blade);A=blade.matrix_world.inverted()
pts=[(ob.name,ob.matrix_world@v.co)for ob in s.objects if 'thumb' not in ob.name and ob.name.endswith('.L')and ob.name.startswith(('掌面','thumb','index','middle','ring','little'))for v in ob.data.vertices]
for y in (.078,.082,.086,.09,.094):
 def worst(z):return min((gap(A@(p+V((0,y,z))),bt),n)for n,p in pts)
 l=-.027;u=.036
 for _ in range(14):
  mid=.5*(l+u)
  if worst(mid)[0]<0:u=mid
  else:l=mid
 print(y,l,worst(l),worst(0))
