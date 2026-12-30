from nav_probe import *
from hashlib import sha256
import traceback
with sync_playwright()as p:
 browser,page=start(p)
 page.set_default_timeout(150000)
 for inst,folder in [('tomb','tomb01'),('tomb_after','buried01')]:
  out=own.parent/folder
  pack=json.loads((kit/(inst+'_tomb.json')).read_bytes())
  d={'root':library,'instance':inst,'downloads':{},'route':[],'errors':[]}
  def save():
   (out/'download.json').write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8')
   print(inst,d['errors'][-1:]if d['errors']else '',len(d['route']),list(d['downloads']),flush=True)
  def checkpoint():
   d['route'].append([page.url,page.locator('[role=treeitem][aria-selected=true]').all_inner_texts(),page.locator('.place-library').first.inner_text()[:780],page.locator('a[download$=".blend"]').count()])
   save()
  def wait(selector):
   for i in range(3):
    try:
     page.locator(selector).first.wait_for(state="visible",timeout=120000);return
    except Exception as e:
     d['errors'].append([page.url,str(e)[-220:],page.locator('body').inner_text()[-100:]])
     save()
     page.reload(wait_until='domcontentloaded',timeout=170000)
   raise RuntimeError(selector)
  try:
   page.goto(library,wait_until='domcontentloaded',timeout=155000)
   wait('.place-library .place-grid')
   checkpoint()
   for key in ['world','isles','tomb']:
    a=page.locator('.place-grid a[href$="space='+key+'"]')
    if a.count():
     a.first.click()
     page.wait_for_url('**space='+key,timeout=35000)
     wait('.place-library .place-grid')
     checkpoint()
   if 'space=tomb'not in page.url:
    page.goto(library+'&space=tomb',wait_until='domcontentloaded',timeout=150000)
    wait('.place-library .place-grid')
    checkpoint()
  except Exception as e:
   d['errors'].append(str(e)[-300:]);save()
  try:
   q=page.locator('.place-grid a[href*="instance='+inst+'"]').first
   if q.count() and 'space=tomb'in page.url:q.click()
   else:page.goto(library+'&space=tomb&instance='+inst,wait_until='domcontentloaded',timeout=150000)
   wait('a[download="'+inst+'.blend"]')
   checkpoint()
   for k,suffix in [('layout','json'),('project','blend')]:
    a=page.locator('a[download="'+inst+'.'+suffix+'"]')
    with page.expect_download(timeout=170000)as dl:
     a.click(timeout=160000)
    copy=dl.value
    local=Path(copy.path()); h=sha256(local.read_bytes()).hexdigest()
    d['downloads'][k]=[copy.suggested_filename,copy.url,local.stat().st_size,h,h==pack[k]['sha256']]
    save()
   page.locator('.place-grid a[href*="deck=moon"]').first.click(timeout=40000)
   page.wait_for_url('**deck=moon**',timeout=50000)
   d['camera']=page.url
   save()
  except Exception:
   d['errors'].append(traceback.format_exc()[-630:]);save()
 browser.close()
