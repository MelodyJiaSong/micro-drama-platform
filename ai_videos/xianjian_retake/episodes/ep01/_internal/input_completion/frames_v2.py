from base import *
from playwright.sync_api import sync_playwright
import base64
def target(k,r):return lib/'camera_refs_v2'/k/r['id']
if __name__=='__main__':
 with sync_playwright() as rt:
  br=rt.chromium.launch(channel='chrome',args=['--allow-file-access-from-files','--force-color-profile=srgb'])
  page=br.new_page();script=(w/'frame_v2.js').read_text('utf-8-sig')
  temp=w/'viewport.html';temp.write_text('<!doctype html><canvas></canvas>');page.goto(temp.resolve().as_uri())
  keys=list(read(w/'revised.json'));done=0;missing=set()
  for k in sorted(keys,key=lambda x:x not in ['s45','s46','s47','s50','s1','s2','s39']):
   for r in read(w/'layouts_v2'/k/'projection.json'):
    p=target(k,r);p.mkdir(parents=True,exist_ok=True)
    if (p/'blocking.jpg').exists() and k not in sys.argv:continue
    bg=Path(r['source']).resolve()
    if not bg.is_file():missing.add(k);continue
    files=page.evaluate(script,dict(**r,src=bg.as_uri()))
    for role,raw in files.items():
     file=(w/'layouts_v2'/k/(r['id']+'.png')) if role=='audit' else p/(role+('.png' if role=='overhead' else '.jpg'))
     file.write_bytes(base64.b64decode(raw))
    done+=1
   print(k,done,flush=True)
  br.close()
  print('missing',missing)


