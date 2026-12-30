from base import *
import cv2,numpy as np,onnxruntime as ort
from PIL import Image
lab=Path('C:/workspace/XianjianEnvironmentLab')
directory=art/'_internal/environment_lab'
data=read(art/'_internal/continuity.json')
rows=[]
for g in data['groups']:
 if g['kind']!='background':continue
 for c in g['cards']:
  f=next((i for i in c['images'] if '影视构图' in i['label']),c['images'][0]) if c['id'] not in reg['environments'] else c['images'][0]
  path=Path(f['path'])
  rows.append(dict(id=c['id'],deck=g['id'],title=c['name'],src=path.resolve().as_posix(),out=(directory/c['id']).resolve().as_posix(),sha256=sha(path),label=f['label']))
rows.sort(key=lambda r:r['id'] not in ['palace','kitchen','forest','inn'])
save(lab/'grid.json',dict(rows=rows));save(directory/'index.json',dict(rows=rows))
if __name__=='__main__':
 so=ort.SessionOptions();so.intra_op_num_threads=5
 session=ort.InferenceSession(str(lab/'depth.onnx'),so,providers=['CPUExecutionProvider'])
 inp=session.get_inputs()[0];print(inp.name,inp.shape,flush=True)
 for r in rows:
  folder=Path(r['out']);folder.mkdir(exist_ok=True,parents=True)
  dst=folder/'mesh.f32'
  if dst.exists():continue
  im=np.asarray(Image.open(r['src']).convert('RGB'))
  height,width=(inp.shape[-2:] if type(inp.shape[-1])==int else (420,742))
  rgb=cv2.resize(im,(width,height),interpolation=cv2.INTER_AREA).astype('f')/255
  a=((rgb-np.array([.485,.456,.406],dtype='f'))/np.array([.229,.224,.225],dtype='f')).transpose(2,0,1)[None]
  f=session.run(None,{inp.name:a})[0].squeeze()
  f=cv2.resize(f,(321,181),interpolation=cv2.INTER_CUBIC)
  f=cv2.GaussianBlur(f,(0,0),1.55);lo,hi=np.percentile(f,[1,99]);f=np.clip((f-lo)/max(hi-lo,1e-5),0,1)
  dist=(1/(.075+.136*f)).astype('<f')
  assert np.isfinite(dist).all() and dist.ptp() > 1 if hasattr(dist,'ptp') else np.ptp(dist)>1
  dst.write_bytes(dist.tobytes())
  print(r['id'],flush=True)

