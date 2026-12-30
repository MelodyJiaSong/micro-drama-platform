from pathlib import Path
import sys,os,json,hashlib,traceback
from urllib.parse import urlsplit,parse_qs
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
i='shuiyue' if d.name=='hallway01' else 'shuiyue_after'
kit=json.loads((d.parents[1]/'kits'/(i+'_hallway.json')).read_bytes())
os.environ['TMP']=os.environ['TEMP']=str(d)
q={'instance':i,'shown':[],'downloads':[]}
def save():
 (d/'ui3.json').write_text(json.dumps(q,ensure_ascii=False,indent=1),encoding='utf-8')
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True,args=['--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost','--disable-background-networking','--disable-sync','--no-first-run','--disable-component-update'],downloads_path=str(d))
 try:
  page=b.new_page(viewport={'width':1512,'height':960},accept_downloads=True)
  page.set_default_navigation_timeout(500000)
  page.set_default_timeout(480000)
  q['endpoint']=[]
  def response(r):
   if 'environment-home?' in r.url:q['endpoint'].append([r.url,r.status]);save()
  page.on('response',response)
  save()
  page.goto(kit['cameras']['hallway']['url'],wait_until='domcontentloaded')
  page.wait_for_selector('.pc-page h1')
  try:page.wait_for_function("() => !!document.querySelector('.engine-review .er-tile') || performance.getEntriesByType('resource').some(x=>x.name.includes('/api/environment-home?'))",timeout=445000)
  except Exception:pass
  page.wait_for_timeout(3500)
  q['home']=page.url;q['label']=page.locator('.pc-page h1').first.inner_text();q['check']=page.locator('.pc-page').inner_text()[:900]
  q['downloads_on_room']=page.locator('a[download$=".blend"]').count()
  save()
  for tile in page.locator('.engine-review .er-tile').all():
   if tile.is_disabled():q['shown'].append([tile.inner_text(),'disabled']);continue
   tile.click();dlg=page.locator('dialog[open] img').first
   dlg.wait_for();dlg.evaluate('img=>img.decode()')
   src,w,h,screen=dlg.evaluate('e=>[e.src,e.naturalWidth,e.naturalHeight,e.getBoundingClientRect().width]')
   ps=parse_qs(urlsplit(src).query)
   alt=tile.locator('img').get_attribute('alt')
   expected=kit['cameras']['hallway']['views'][alt]
   q['shown'].append([alt,w,h,round(screen),ps['path'][0],ps['v'][0],ps['path'][0]==expected['path'] and ps['v'][0]==expected['sha256']]);save()
   page.keyboard.press('Escape')
  if page.locator('.er-instance').count():
   page.locator('.er-instance').first.click()
  else:
   q['fallback']='No formal card on current page'
   el=page.locator('.pc-page nav a[href*="space=shuiyue.hallway"]').first
   el.click()
   page.locator('.place-chips a[href*="space=shuiyue&"]').last.click()
  page.wait_for_selector('.place-instance header a[download]')
  q['page']=page.url;q['header']=page.locator('.place-instance header').inner_text()
  q['trail']=page.locator('article.place-library > nav').first.inner_text()
  save()
  for a in page.locator('.place-instance header a[download]').all():
   with page.expect_download(timeout=420000) as act:a.click()
   f=act.value;filename=f.suggested_filename;tf=f.path()
   h=hashlib.file_digest(tf.open('rb'),'sha256').hexdigest()
   q['downloads'].append([filename,tf.stat().st_size,h,h==kit['project' if filename.endswith('.blend') else 'layout']['sha256']]);save()
  page.locator('article.place-library > nav a').first.click();page.locator('.place-library h1').wait_for()
  q['root']=page.url;q['root_head']=page.locator('.place-library h1').inner_text()
 except Exception:
  q['error']=traceback.format_exc()[-900:]
  q['body']=page.locator('body').inner_text()[-1000:]
 finally:
  save();b.close();print(i,q.get('label'),len(q['shown']),q['downloads'],q.get('error','ok'))
