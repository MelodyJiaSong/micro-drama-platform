"""Bake the near field of the measured set. Keep the author's meshes, cell coordinates and packed texture bytes."""
import bpy,struct,sys,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import H,A,Z,get,put,sha,collections
sys.path.insert(0,str(H.resolve()))
from walkcheck import raw,bbox
def pack():
 out=A/'temple_direct'
 out.mkdir(parents=True,exist_ok=True)
 project=H/'m11/temple.blend'
 snapshot={'file':project.as_posix(),'source':sha(project),'layout':sha(H/'m11/temple_layout.json'),'textures':{},'roles':{},'examples':{}}
 tex={x['sha256']:x['file'] for x in get(H/'m11/temple_included.json') if 'diff' in x['file'] or 'nor_gl' in x['file']}
 import hashlib
 for im in bpy.data.images:
  if im.packed_file is None:continue
  data=im.packed_file.data; pin=hashlib.sha256(data).hexdigest()
  if pin in tex:
   (out/tex[pin]).write_bytes(data)
   snapshot['textures'][tex[pin]]=pin
 lut={}
 with (A/'temple.bytes').open('rb') as f:
  for i in range(struct.unpack('<i',f.read(4))[0]):
   name=f.read(struct.unpack('<i',f.read(4))[0]).decode()
   r,g,b,n,m=struct.unpack('<3fii',f.read(20));f.seek((n+m)*12,1)
   lut[name.split('.',1)[-1]]=(r,g,b)
 deps=bpy.context.evaluated_depsgraph_get()
 mats=collections.defaultdict(list);hist=collections.Counter()
 for obj in bpy.context.scene.objects:
  if obj.type!='MESH' or obj.hide_render:continue
  role=obj.get('功能','none')
  if role in ('border','ridge','none','reference','sky','fog','distant'):continue
  lo,hi=bbox(obj)
  if lo[0]>10 or hi[0]<-27 or lo[1]>20 or hi[1]<-18 or hi[2]<-9 or lo[2]>36:continue
  v,t=raw(obj,deps)
  if not len(t):continue
  if len(t)>5000:
   u=v[t].mean(1)
   t=t[(u[:,0]>-31)&(u[:,0]<13)&(u[:,1]>-21)&(u[:,1]<23)&(u[:,2]>-11)&(u[:,2]<36)]
   if not len(t):continue
   idx,inv=np.unique(t.ravel(),return_inverse=True)
   v=v[idx];t=inv.reshape(-1,3)
  mat=obj.active_material
  suf=(mat.name if mat else obj.name.split(' · ')[-1]).split('.')[0]
  rgb=lut.get(suf,lut.get(obj.name.split(' · ')[-1],tuple(mat.diffuse_color[:3]) if mat else (.13,.17,.09)))
  if role=='canopy' and '树皮' not in obj.name:rgb=(.064,.147,.072)
  if role in ('roots','sand','litter','grass','bush'):rgb=(.111,.162,.074)
  key=(role+'.'+suf,tuple(rgb))
  mats[key].append((v[:,[0,2,1]],t[:,::-1]))
  hist[role]+=len(t)
  examples=snapshot['examples'].setdefault(role,[])
  if len(examples)<6:examples.append([obj.name,suf,len(t)])
  if len(mats)%90==0:print('Extract',key,flush=True)
 snapshot['roles']=hist
 dest=out/'temple.bytes'
 with dest.open('wb') as f:
  f.write(struct.pack('<i',len(mats)))
  for (name,rgb),models in mats.items():
   n=name.encode('utf8');vt=[];tt=[];offset=0
   for v,t in models:
    vt.append(v);tt.append(t+offset);offset+=len(v)
   v=np.concatenate(vt).astype('<f4');t=np.concatenate(tt).astype('<i4')
   f.write(struct.pack('<i',len(n))+n+struct.pack('<3fii',*rgb,len(v),len(t)))
   f.write(v.tobytes());f.write(t.tobytes())
 snapshot.update(bytesSha=sha(dest),bytes=dest.stat().st_size,parts=len(mats))
 put(out/'snapshot.json',snapshot)
 print('ACTUAL',dict(hist),len(snapshot['textures']),snapshot['bytes'],flush=True)
if __name__=='__main__':pack()
