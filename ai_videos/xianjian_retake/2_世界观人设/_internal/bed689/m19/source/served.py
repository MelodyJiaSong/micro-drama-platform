"""Exercise the actual instance download links on the user's local server."""
import urllib.request as net,urllib.parse as url,urllib.error as err,json,hashlib
from pathlib import Path
import sys
root='http://127.0.0.1:8766/'
name="xianjian_retake"
r=json.load(net.urlopen(root+'api/environment-tree?drama='+name+'&spatial=true',timeout=120))
def link(k,item):
 return root+"api/environment-file?"+url.urlencode(dict(drama=name,instance=k,path=item['path'],v=item['sha256']))
sites=[q for s in r['sites']for q in s['instances']]
sites.sort(key=lambda b:not b['id'].startswith('yuhang'))
if 'short' in sys.argv:sites=sites[:2]
out=[];failed=[]
for site in sites:
 key=site["id"]
 for slot,suffix in [('project','.blend'),('layout','.json')]:
  file=site[slot]
  try:
   with net.urlopen(link(key,file),timeout=120) as response:
    disposition=response.headers.get('Content-Disposition','')
    assert 'attachment' in disposition and suffix in disposition,disposition
    h=hashlib.sha256(); size=0
    while block:=response.read(1024*1024):h.update(block);size+=len(block)
    assert file['ready']and response.status==200 and h.hexdigest()==file['sha256']
   out.append([key,slot,size,file['sha256']])
  except Exception as exc:
   failed.append([key,slot,str(exc)]);print('ERROR',failed[-1],flush=True)
  if len(failed)>=2:raise RuntimeError(failed)
 if key.startswith('yuhang'):print('verified',key,[(i[1],i[2]) for i in out if i[0]==key],flush=True)
 if len(out)%20==0:print('progress',len(out),flush=True)
# Legitimate stale pages and wrong selections never get another instance's file.
wrong=[(sites[0]['id'],sites[1]['layout']), (sites[0]['id'],dict(sites[0]['layout'],sha256='0'*64))]
for key,item in wrong:
 try:
  net.urlopen(link(key,item),timeout=120);raise ValueError('stale link was accepted')
 except err.HTTPError as e:
  assert e.code==409,e
print('checked',len(out),'bytes',sum(o[2] for o in out),'rejected changed version & cross instance','issues',len(failed))
assert not failed
Path('.audit/environment_downloads690.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
