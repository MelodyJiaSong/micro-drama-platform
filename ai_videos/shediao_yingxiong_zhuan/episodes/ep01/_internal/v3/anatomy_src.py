from edition import *
import urllib.request as req, urllib.parse as parse
sys.path.insert(0,str(R))
from tools.service_request import RequestLog
base=V/'source';base.mkdir(exist_ok=True)
log=RequestLog(base)
src='https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.2.0.zip'
name='Head_(Sculpting)_-_Realistic_by_Dan_Ulrich_(CC0).stl'
h=hashlib.md5(name.encode()).hexdigest();web='https://commons.wikimedia.org/wiki/File:'+name
url='https://upload.wikimedia.org/wikipedia/commons/'+h[0]+'/'+h[:2]+'/'+parse.quote(name)
def request(loc,rg,tag):
 p=base/tag
 def call():
  headers={'User-Agent':'ProductionReference/1.0 (public CC0, non-automated download)'}
  if rg:headers['Range']='bytes='+str(rg)
  with req.urlopen(req.Request(loc,headers=headers),timeout=45)as resp:
   expected=int(resp.headers.get('Content-Length',0))
   if expected>100*1024*1024:raise ValueError('range not returned')
   raw=resp.read(101*1024*1024)
   if expected and len(raw)!=expected:raise ValueError('length')
   p.write_bytes(raw);m=dict(url=loc,status=resp.status,range=resp.headers.get('Content-Range'),ctype=resp.headers.get('Content-Type'),length=len(raw),sha256=sha(p))
   dump(p.with_suffix('.receipt.json'),m)
   return m
 if p.exists():return get(p.with_suffix('.receipt.json'))
 return log.invoke('commons_media'if'wikimedia'in loc else 'blender_media','GET reference geometry',dict(url=loc,range=rg,target=rel(p)),call)
if __name__=='__main__':
 for u,rg,tag in [(src,'-65400','central.tail'),(url,'0-4095','head.first'),(web,'','head.html')]:
  try:print(tag,request(u,rg,tag),flush=True)
  except Exception as ex:print(tag,str(ex)[:180],flush=True)
