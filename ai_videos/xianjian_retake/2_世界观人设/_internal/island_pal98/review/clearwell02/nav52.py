from pathlib import Path
import sys,json,hashlib
x=Path(sys.argv[1]); dr=x.parents[2]; parent=x/'review'
a=parent/'clearwell02'; b=parent/'cutwell02'
def load(p):return json.loads(Path(p).read_bytes())
ca,cb=[load(x/f'kits/v2/{i}_clearwell.json') for i in ['shuiyue','shuiyue_cut']]
from playwright.sync_api import sync_playwright
import time,traceback
from urllib.parse import unquote
with sync_playwright() as w:
 for d,kit in [(a,ca),(b,cb)]:
  state=kit['instance']
  c=w.chromium.launch(channel='chrome',headless=True,downloads_path=str(d.resolve()),args=['--disable-background-networking','--disable-sync','--no-first-run'])
  p=c.new_page(viewport={'width':1440,'height':900},accept_downloads=True)
  p.route('**/*',lambda r: r.continue_() if r.request.url.startswith(('http://127.0.0.1:8766/','data:','blob:')) else r.abort())
  p.set_default_timeout(240000)
  url="http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background"
  rec={}
  def log(k,x):
   rec[k]=x;(d/'links.json').write_text(json.dumps(rec,ensure_ascii=False,indent=1),encoding='utf-8');print(k,str(x)[:160],flush=True)
  for cam,info in kit['cameras'].items():
   try:
    p.goto(url+'&space=shuiyue.clearwell&instance='+state,wait_until='domcontentloaded')
    box=p.locator('.place-grid a[href*="id='+cam+'"]').first
    box.wait_for()
    source=p.url; box.click()
    p.locator('button.er-tile:visible').first.wait_for()
    p.locator('button.er-tile:visible').first.click()
    img=p.locator('dialog.er-zoom[open] img')
    dims=img.evaluate('async e=>{await e.decode();return [e.alt,e.naturalWidth,e.naturalHeight,e.src]}')
    p.locator('dialog.er-zoom[open] button').filter(has_text='关闭').first.click()
    log(cam,[source,p.url,info['url']==p.url,dims,p.locator('button.er-proof').count(),p.locator('button.er-tile').count()])
   except Exception as e:log(cam,['error',str(e)[:200]])
  c.close()
