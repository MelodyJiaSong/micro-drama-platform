from nav_probe import *
from hashlib import sha256
import traceback
from urllib.parse import urlsplit,parse_qs
def run(page,inst,out):
 pack=json.loads((kit/(inst+'_tomb.json')).read_bytes())
 cam=pack['cameras']['tomb']
 path=out/'page.json'
 data={'instance':inst,'root':library,'attempts':[],'downloads':{},'preview':{}}
 def save():
  path.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
  print(inst,list(data.keys()),list(data['downloads']),list(data['preview']),flush=True)
 def select():return page.locator('[role=treeitem][aria-selected=true]').all_inner_texts()
 def goto(url,selector):
  for attempt in range(3):
   try:
    page.goto(url,wait_until='domcontentloaded',timeout=90000)
    page.locator(selector).first.wait_for(state='visible',timeout=70000)
    return True
   except Exception as e:
    data['attempts'].append([url,str(e)[:260],page.locator('main').inner_text()[:180]])
    save()
  return False
 try:
  if goto(library,'.place-library'):
   data['rootReady']=page.locator('.place-library').inner_text()[:120]
   for term in ['仙剑世界','仙灵岛','灵月墓']:
    candidate=page.locator('.place-grid a').filter(has_text=term).first
    if candidate.count():
     candidate.click()
     page.locator('.place-library h1').filter(has_text=term).first.wait_for(timeout=25000)
   save()
  if 'space=tomb'not in page.url:goto(library+'&space=tomb','.place-library .place-grid a')
  data['site']=[page.url,select(),page.locator('.place-grid').first.inner_text()[:490],page.locator('a[download]').count()]
  save()
  page.locator('.place-grid a[href$="instance='+inst+'"]').first.click()
  page.locator('a[download="'+inst+'.blend"]').wait_for(timeout=60000)
  data['project']=[page.url,select(),page.locator('.place-library').inner_text()[:1024]]
  save()
  for k,suffix in [('layout','json'),('project','blend')]:
   a=page.locator('a[download="'+inst+'.'+suffix+'"]')
   with page.expect_download(timeout=120000)as dl:
    a.click(timeout=80000)
   d=dl.value
   local=Path(d.path());h=sha256(local.read_bytes()).hexdigest()
   data['downloads'][k]=[d.suggested_filename,d.url,local.stat().st_size,h,h==pack[k]['sha256']]
   save()
  page.locator('.place-grid a[href*="deck=moon"]').first.click()
  page.locator('.engine-review').wait_for(timeout=80000)
 except Exception:
  data['navError']=traceback.format_exc()[-650:]
  save()
  goto(cam['url'],'.engine-review')
 try:
  data['cam']=[page.url,select(),page.locator('.engine-review').inner_text()[:480],page.locator('a[download$=".blend"]').count()]
  data['tree']=page.locator('[role=treeitem][data-path*="/isles/tomb"]').evaluate_all('els=>els.map(e=>[e.getAttribute("aria-level"),e.getAttribute("aria-selected"),e.innerText])')
  data['gallery']=page.locator('.engine-review button img').evaluate_all('els=>els.map(e=>[e.alt,e.getAttribute("src")])')
  save()
  for name,ref in cam['views'].items():
   q=page.locator('.engine-review button').filter(has=page.locator('img[src*="'+ref['sha256']+'"]')).first
   if not q.count():data['preview'][name]='未列出';continue
   q.click()
   large=page.locator('dialog[open] img[src*="'+ref['sha256']+'"]').first
   large.wait_for(timeout=45000)
   values=large.evaluate("""async e=>{await e.decode();const a=await fetch(e.src); const hash=await crypto.subtle.digest('SHA-256',await a.arrayBuffer());return [e.naturalWidth,e.naturalHeight,e.width,e.height,e.src,[...new Uint8Array(hash)].map(n=>n.toString(16).padStart(2,'0')).join('')]}""")
   data['preview'][name]=[values,values[-1]==ref['sha256']]
   page.keyboard.press('Escape')
   save()
  data['testPaths']={k:any(s['sha256']in file for _,file in data['gallery']) for k,s in {**pack['details'],**cam['comparisons']}.items()}
  save()
 except Exception:
  data['camError']=traceback.format_exc()[-700:]
  save()
if __name__=='__main__':
 with sync_playwright()as p:
  browser,page=start(p)
  for inst,folder in [('tomb','tomb01'),('tomb_after','buried01')]:run(page,inst,own.parent/folder)
  browser.close()
