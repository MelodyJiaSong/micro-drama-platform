"""只取自然物的 CC0 glTF，显式校验附件路径和格式，不加载可执行脚本。"""
from pbr_sources import *
from urllib.parse import urljoin
import re
def model(label,res='1k'):
 assert re.fullmatch(r'[a-z0-9_]+',label)
 folder=pool/label
 folder.mkdir(parents=True,exist_ok=True)
 uri=f'https://dl.polyhaven.org/file/ph-assets/Models/gltf/{res}/{label}/{label}_{res}.gltf'
 main=folder/uri.split('/')[-1]
 items=[]
 def get(u,f):
  if not f.exists():RequestLog(f).download('Poly Haven',u,f,timeout=127)
  items.append(dict(name=f.relative_to(pool).as_posix(),url=u,sha256=sha(f),bytes=f.stat().st_size))
 get(uri,main)
 scene=json.loads(main.read_bytes())
 assert scene['asset']['version']=='2.0'
 for a in scene['buffers']+scene.get('images',[]):
  f=a['uri']
  assert re.fullmatch('(?:textures/)?[A-Za-z0-9_.-]+[.](bin|png|jpg|jpeg)',f),f
  get(urljoin(uri,f) if f.endswith('.bin') else 'https://dl.polyhaven.org/file/ph-assets/Models/jpg/'+res+'/'+label+'/'+Path(f).name,folder/f)
  if f.endswith('bin'):assert (folder/f).stat().st_size==a['byteLength']
  else:
   with Image.open(folder/f)as im:im.verify()
 if label=='fern_02':
  extra=label+'_alpha_'+res+'.jpg'
  get('https://dl.polyhaven.org/file/ph-assets/Models/jpg/'+res+'/'+label+'/'+extra,folder/'textures'/extra)
 dump(folder/'origin.json',dict(site='https://polyhaven.com/a/'+label,license='https://polyhaven.com/license',usage='CC0',files=items))
 print(label,len(scene['meshes']),len(items),flush=True)
if __name__=='__main__':
 for name in sys.argv[1:]:
  try:model(name)
  except Exception as exc:print(name,str(exc)[:160],flush=True)
