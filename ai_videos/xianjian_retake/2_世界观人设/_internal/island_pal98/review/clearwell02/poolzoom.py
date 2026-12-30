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
 for d,kit in [(a,ca)]:
  state=kit['instance']
  c=w.chromium.launch(channel='chrome',headless=True,downloads_path=str(d.resolve()),args=['--disable-background-networking','--disable-sync','--no-first-run'])
  p=c.new_page(viewport={'width':1440,'height':900},accept_downloads=True)
  p.route('**/*',lambda r: r.continue_() if r.request.url.startswith(('http://127.0.0.1:8766/','data:','blob:')) else r.abort())
  p.set_default_timeout(600000)
  url="http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background"
  rec={}
  def log(k,x):
   rec[k]=x;(d/'pool_zoom.json').write_text(json.dumps(rec,ensure_ascii=False,indent=1),encoding='utf-8');print(k,str(x)[:160],flush=True)
  for cam,info in [('poolside',ca['cameras']['poolside'])]:
   try:
    p.goto(info['url'],wait_until='domcontentloaded')
    tiles=p.locator('button.er-tile')
    tiles.first.wait_for()
    log(cam,[p.url,tiles.all_text_contents(),p.locator('.er-proof').all_text_contents()[:20],p.locator('a[download$=".blend"]').count()])
    for i in range(tiles.count()):
     if tiles.nth(i).is_disabled():continue
     tiles.nth(i).click()
     modal=p.locator('dialog.er-zoom[open] img')
     modal.wait_for()
     dim=modal.evaluate('async e=>{await e.decode();return [e.alt,e.naturalWidth,e.naturalHeight,e.src]}')
     n=dim[0]
     assert n in info['views'],n
     log(cam+n,dim+[info['views'][n]['path'] in unquote(dim[3])])
     p.locator('dialog.er-zoom[open] button').filter(has_text='关闭').first.click()
    log(cam+'extra',p.locator('.er-proof:not(:disabled) img').evaluate_all('els=>els.map(e=>[e.alt,e.src.slice(-100)])')[:20])
   except Exception:
    log(cam+'error',[traceback.format_exc()[-850:],p.url,p.locator('body').inner_text()[-380:]])
  c.close()
