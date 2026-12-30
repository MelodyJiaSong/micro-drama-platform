from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json
base=Path(sys.argv[1])
with sync_playwright() as gui:
 b=gui.chromium.launch(channel='chrome',headless=True,args=['--disable-gpu','--disable-dev-shm-usage'])
 for inst,w in [('shuiyue','palace01'),('shuiyue_after','afterpalace01')]:
  j=json.loads((base/'kits/v2'/(inst+'_palace.json')).read_bytes())
  with (base/'review'/w/'gallery_labels.txt').open('w',encoding='utf8') as log:
   for k,cam in j['cameras'].items():
    p=b.new_page()
    try:
     p.goto(cam['url'],wait_until='domcontentloaded',timeout=200000)
     p.locator('.pc-page h1').first.wait_for(timeout=330000)
     raw=p.locator('.pc-visuals .pc-view').first
     raw.wait_for(state='visible',timeout=90000)
     data=raw.evaluate("""d=>[d.querySelector('section h2')?.innerText, d.querySelector('section button img')?.getAttribute('src'),d.querySelector('section p')?.innerText, d.closest('details')?.querySelector('summary')?.innerText, d.querySelector('section button')?.getAttribute('aria-label')]""")
     print(k,cam['url'],data,flush=True)
     print(k,cam['url'],'可见图库外区',data,file=log,flush=True)
    except Exception as ex:
     print(k,str(ex)[:230],flush=True)
     print(k,'未核实',str(ex)[:230],file=log,flush=True)
    finally:p.close()
 b.close()