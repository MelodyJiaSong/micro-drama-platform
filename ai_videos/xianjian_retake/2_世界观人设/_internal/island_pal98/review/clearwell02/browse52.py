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
   rec[k]=x;(d/'web.json').write_text(json.dumps(rec,ensure_ascii=False,indent=1),encoding='utf-8');print(k,str(x)[:160],flush=True)
  try:
   p.goto(url,wait_until='domcontentloaded')
   p.locator('.place-library input[type=search]').fill('shuiyue')
   p.locator('.place-grid a[href$="space=shuiyue"]').first.click()
   p.locator('.place-grid a[href$="instance='+state+'"]').first.wait_for()
   log('site',[p.url,p.locator('article.place-library').inner_text()[:320],p.locator('a[download$=".blend"]').count()])
   p.locator('.place-grid a[href$="instance='+state+'"]').first.click()
   p.locator('section.place-instance').wait_for()
   log('instance',[p.url,p.locator('section.place-instance').inner_text()[:300]])
   for ext,key in [('blend','project'),('json','layout')]:
    with p.expect_download(timeout=240000) as data:p.locator('.place-instance a[download$=".'+ext+'"]').click()
    f=data.value; path=f.path()
    with path.open('rb') as h:sha=hashlib.file_digest(h,'sha256').hexdigest()
    log(ext,[f.suggested_filename,path.stat().st_size,sha,sha==kit[key]['sha256'],f.url])
    f.delete()
   p.locator('.place-library input[type=search]').fill('shuiyue.clearwell')
   p.locator('.place-grid a[href*="space=shuiyue.clearwell"]').first.click()
   p.locator('.place-grid a[href*="id=clearwell"]').first.wait_for()
   log('room',[p.url,p.locator('article.place-library').inner_text()[:840],p.locator('a[download$=".blend"]').count()])
   for cam,info in kit['cameras'].items():
    if cam=='poolside':p.go_back(wait_until='domcontentloaded')
    p.locator('.place-grid a[href*="id='+cam+'"]').first.click()
    p.locator('dialog.pc-dialog').wait_for(state='attached')
    log(cam,[p.url,p.locator('a[download$=".blend"]').count(),p.locator('article img:visible').evaluate_all('els=>els.map(e=>[e.alt,e.src.slice(-98),e.parentElement.className]).slice(0,20)')])
    for label,v in info['views'].items():
     pic=p.locator('article img[src*="'+Path(v['path']).stem+'.png"]:visible')
     if pic.count()==0:continue
     pic.first.click(timeout=10000)
     modal=p.locator('dialog[open] img')
     if not modal.count():
      pic.first.click(timeout=10000)
     if not modal.count():continue
     dim=modal.first.evaluate('async e=>{await e.decode();return [e.naturalWidth,e.naturalHeight,e.src]}')
     log(cam+label,dim)
     p.locator('dialog[open] button').first.click()
  except Exception:
   log('failure',[traceback.format_exc()[-1200:],p.url,p.locator('body').inner_text()[:700]])
  finally:c.close()
