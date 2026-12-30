"""静态 CC0 材质，逐项登记，限 JPEG，无插件和安装。"""
from anatomy_src import *
from PIL import Image
import io
def surface(name,ch='diff'):
 folder=base/'surfaces';folder.mkdir(exist_ok=True)
 target=folder/(name+'_'+ch+'.jpg');meta=target.with_suffix('.json')
 if target.exists()and meta.exists():assert sha(target)==get(meta)['sha256'];return
 page='https://polyhaven.com/a/'+name
 url='https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/'+name+'/'+name+'_'+ch+'_1k.jpg'
 def actual():
  loc=req.Request(url,headers={'User-Agent':'MicroDramaAssetImport/1.0 (direct JPEG; single production)'})
  with req.urlopen(loc,timeout=27)as f:
   assert f.headers['Content-Type'].split(';')[0]=='image/jpeg',f.headers['Content-Type']
   raw=f.read(8*1024*1024)
  with Image.open(io.BytesIO(raw))as im:
   im.verify();sz=im.size;assert min(sz)>=900
  target.write_bytes(raw);data=dict(license='CC0',terms='https://polyhaven.com/license',source=page,url=url,sha256=sha(target),size=sz,channel=ch)
  dump(meta,data);return data
 try:
  m=log.invoke('polyhaven_textures','GET CC0 JPEG',dict(page=page,url=url,output=rel(target)),actual)
  print(name,ch,m['size'],flush=True)
 except Exception as e:print(name,ch,str(e)[:156],flush=True)
if __name__=='__main__':
 for name in ['rough_linen','wood_planks','wood_table_001','forest_floor','dark_planks']:
  surface(name)
  if (base/'surfaces'/(name+'_diff.jpg')).exists():surface(name,'rough')
