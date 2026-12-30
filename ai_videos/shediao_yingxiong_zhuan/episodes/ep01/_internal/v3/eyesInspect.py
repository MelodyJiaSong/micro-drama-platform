from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sitprobe import *
s,d,p,m=opening('deal')
face=next(o for o in s.objects if o.get('portrait','')=='8')
h=face.parent
for n in ('巩膜','目光'):
 for eye in h.children:
  if simple(eye)!=n:continue
  for piece in [eye]+list(eye.children):
   if piece.type!='MESH':continue
   mat=piece.data.materials[0]
   bs=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
   print('眼',piece.name,mat.name,tuple(mat.diffuse_color),list(bs.inputs[0].default_value)if bs else '-')
for f in (1,177,230,283,359,382):
 s.frame_set(f)
 print(f, [p.rotation_euler[:]for p in h.children if simple(p)=='目光'])
B=face.data.shape_keys.key_blocks[0]
A=np.asarray([q.co[:]for q in B.data])
ed={}
for e in face.data.edges:ed[tuple(sorted(list(e.vertices)))]=0
for pol in face.data.polygons:
 for k in pol.edge_keys:ed[k]+=1
vertices=set(j for edge,v in ed.items() if v==1 for j in edge)
for n,key in enumerate(face.data.shape_keys.key_blocks):print(n,key.name)
print(face.matrix_local)
print('eye',len(vertices),len(B.data))
print('rim',[(i,np.round(A[i]*1000.,1).tolist())for i in vertices if .01<A[i,0]<.061 and .065<A[i,2]<.09])
save(V/'retake/lid.json',{'pos':A.tolist(),'edges':[list(x)for x in ed],'bound':[list(x)for x in ed if ed[x]==1],'keys':{k.name:[v.co[:]for v in k.data]for k in face.data.shape_keys.key_blocks}})
