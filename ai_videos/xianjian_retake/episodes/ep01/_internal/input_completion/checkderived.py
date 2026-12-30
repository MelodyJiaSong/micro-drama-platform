from inventory import *
from playwright.sync_api import sync_playwright
import base64
results={}
with sync_playwright() as rt:
 br=rt.chromium.launch(channel='chrome',args=['--allow-file-access-from-files','--force-color-profile=srgb'])
 page=br.new_page();page.goto((w/'viewport.html').resolve().as_uri())
 script=(w/'frame_v3.js').read_text('utf-8-sig').split('const X=x=>')[0]+ 'const audit=null, overhead=null;\n const im=window.im||(window.im=new Image());'+(w/'frame_v3.js').read_text('utf-8-sig').split('const im=window.im||(window.im=new Image());')[1].split("const plate=pack('image/jpeg');")[0]+"return pack('image/jpeg');}"
 for k,s in scenes.items():
  for pick in s['shots']:
   a=assets[pick['references'][0]['id']]
   if not a['sources']:continue
   src,geo=[assets[l['id']] for l in a['sources']]
   folder=Path(geo['path']).parent
   rows=read(folder/'projection.json');r=next(x for x in rows if x['id']==Path(a['path']).parent.name)
   raw=page.evaluate(script,dict(src=Path(src['path']).resolve().as_uri(),plane=r['plane']))
   digest=hashlib.sha256(base64.b64decode(raw)).hexdigest()
   results[a['id']]=dict(source=src['id'],sha256=src['sha256'],plate=a['sha256'],plane=r['plane'],match=digest==a['sha256'])
  print(k,sum(v['match'] for v in results.values()),len(results),flush=True)
 save(w/'derived_check.json',results)
 br.close()
