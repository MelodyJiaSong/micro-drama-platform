from base import *
from playwright.sync_api import sync_playwright
import base64
dest=w/'numbered'
mapping=read(w/'mapping.json')
def numbers():
 c=collections.Counter()
 for k,s in scenes.items():
  part=s['part'];c[part]+=1
  yield k,part+'_s'+str(c[part]),s
if __name__=='__main__':
 with sync_playwright() as rt:
  br=rt.chromium.launch(channel='chrome')
  page=br.new_page();page.set_content('<canvas></canvas>')
  js=(w/'frame_v3.js').read_text('utf-8-sig')
  for old,new,s in numbers():
   if old=='s44':continue
   geo=next(iter(mapping[old].values()))[-1]
   loc=Path(assets[geo]['path']).parent
   for i,(pick,r) in enumerate(zip(s['shots'],read(loc/'projection.json'),strict=True),1):
    assert pick['id']==r['id']
    r.update(key=new.split('_')[-1]+'_st'+str(i),id='st'+str(i))
    folder=dest/new/r['id'];folder.mkdir(parents=True,exist_ok=True)
    if (folder/'audit.png').exists():continue
    for label,uri in page.evaluate(js,r).items():
     (folder/(label+'.png')).write_bytes(base64.b64decode(uri.split(',')[-1]))
   print(new,flush=True)
  br.close()

