import os,time,sys,hashlib,json,urllib.parse as U
from pathlib import Path
from contextlib import contextmanager
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2]
base='http://127.0.0.1:8766'
library=base+'/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background'
def log(*a):print(*a,flush=True)
@contextmanager
def browser(folder):
 tmp=folder/'pwlocal';tmp.mkdir(exist_ok=True)
 os.environ['TEMP']=os.environ['TMP']=os.environ['TMPDIR']=str(tmp)
 os.environ['PLAYWRIGHT_BROWSERS_PATH']=str(tmp)
 def filter_local(r):
  q=r.request
  path=U.unquote(q.url).lower()
  if (q.url.startswith(base+'/') and q.method in ('GET','HEAD') and q.resource_type!='media' and not any(g in path for g in ('/episodes/','/shots/','.mp4','/seedance-inputs','/review/','/episode-preview'))):r.continue_()
  else:r.abort()
 with sync_playwright() as pw:
  chrome=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,downloads_path=tmp,chromium_sandbox=True,timeout=165000,args=['--disable-background-networking','--disable-component-update','--disable-default-apps','--disable-sync','--disable-extensions','--disable-breakpad','--disable-crash-reporter','--no-first-run','--no-proxy-server','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--disable-gpu','--renderer-process-limit=2','--disable-dev-shm-usage','--no-pings'])
  ctx=chrome.new_context(viewport={'width':1520,'height':1050},accept_downloads=True,service_workers='block',locale="zh-CN")
  ctx.route('**/*',filter_local)
  ctx.set_default_navigation_timeout(210000)
  ctx.set_default_timeout(95000)
  page=ctx.new_page()
  try: yield page,chrome.version
  finally:ctx.close();chrome.close()
import traceback
import re
def main(folder,tag):
 reg=json.loads((folder/'registration.json').read_bytes())
 doc={'space':reg['node']['area'],'sha':reg['building']['blender']['sha256'],'breadcrumbs':[],'downloads':{},'pages':{},'errors':[],'start':time.strftime('%Y-%m-%d %H:%M:%S %z')}
 def save():
  assert not (folder/'receipt.json').exists()
  (folder/(tag+'.json')).write_text(json.dumps(doc,ensure_ascii=False,indent=1),encoding='utf8')
 def fail(where,e):
  exc=type(e).__name__+' '+str(e)[:380]
  log('ERROR',folder.name,where,exc);doc['errors'].append([where,exc]);save()
 with browser(folder) as (page,ver):
  page.set_default_navigation_timeout(260000)
  page.set_default_timeout(175000)
  doc['browser']=ver
  def trace(kind):
   active=page.locator('.tree-active').all_inner_texts()
   rec={'level':kind,'url':page.url,'active':active[:2],'project_links':page.locator('a[download$=".blend"]').count()}
   doc['breadcrumbs'].append(rec); log(folder.name,kind,rec);save()
  def visit(q):
   r=page.goto(q,wait_until='domcontentloaded');log(r.status,q)
  def follow(css):
   page.locator(css).first.click()
  def grid(q):return '.place-library .place-grid a[href*="'+q+'"]'
  def await_grid(q):page.locator(grid(q)).first.wait_for()
  def download(label,suffix,key):
   el=page.locator('.place-instance a[download$=".'+suffix+'"]')
   href=el.get_attribute('href')
   with page.expect_download(timeout=235000) as ev:el.click(timeout=180000)
   down=ev.value
   fp=Path(down.path())
   with fp.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
   row={'href':U.unquote(href),'filename':down.suggested_filename,'size':fp.stat().st_size,'sha256':actual,'expected':reg['building'][key]['sha256'],'match':actual==reg['building'][key]['sha256'],'failure':down.failure()}
   doc['downloads'][label]=row;log(label,row);save()
  def zoom(button,expected):
   button.scroll_into_view_if_needed(timeout=25000)
   label=button.locator('img').get_attribute('alt',timeout=12000)
   thumb=button.locator('img').get_attribute('src')
   dialog=page.locator('dialog.er-zoom[open]')
   try:
    button.click(timeout=35000);dialog.wait_for(timeout=25000)
    big=dialog.locator('img')
    big.wait_for(timeout=35000)
    big.evaluate('el=>el.decode()',timeout=70000)
    info=big.evaluate("""el=>{let u=new URL(el.currentSrc);return {alt:el.alt,complete:el.complete,w:el.naturalWidth,h:el.naturalHeight,displayW:el.getBoundingClientRect().width,displayH:el.getBoundingClientRect().height,path:u.searchParams.get('path'),v:u.searchParams.get('v'),src:el.getAttribute('src')}}""")
    info['thumbW']=round(button.locator('img').bounding_box()['width'],3)
    info['same']=thumb==info.pop('src')
    info['match']=info['complete'] and info['w']>0 and info['path']==expected['path'] and info['v']==expected['sha256'] and label==info['alt'] and info['displayW']>info['thumbW'] and info['same']
    return info
   finally:
    if dialog.count():dialog.get_by_text('关闭',exact=True).click(timeout=20000)
  def camera(nick,mode):
   row=reg['photo_views'][nick]
   pg=doc['pages'].setdefault(nick,{'zooms':[]})
   title=row['card']['title']
   if mode=='grid':follow(grid('id='+nick+'&'))
   elif mode=='direct':visit(row['urls'])
   else:
    leaf=page.locator('.tree-item').filter(has_text=title)
    if leaf.count()==1 and leaf.is_visible():leaf.click(timeout=20000)
    else:follow(grid('id='+nick+'&'))
   page.locator('article.pc-page h1').filter(has_text=title).wait_for()
   page.locator('.engine-review .er-tile').first.wait_for()
   pg['originalUrl']=page.url;pg['url_ok']=U.unquote(page.url)==U.unquote(row['urls'])
   trace(nick)
   if nick==list(reg['photo_views'])[0]:
    resp=page.reload(wait_until='domcontentloaded')
    page.locator('article.pc-page h1').filter(has_text=title).wait_for()
    page.locator('.engine-review .er-tile').first.wait_for()
    pg['refresh']=[resp.status,page.url];trace(nick+' reload')
   pg['project_link']=page.locator('.engine-review .er-instance').get_attribute('href',timeout=7500) if page.locator('.engine-review .er-instance').count() else None
   pg['breadcrumb']=page.locator('article.pc-page > nav').first.inner_text()
   pg['summary']=page.locator('.engine-review h3').filter(has_text='高清环境图').all_inner_texts()
   pg['labels']=page.locator('.engine-review section[aria-label="勘景对照"] button b').all_inner_texts()
   pg['missing']=page.locator('.engine-review .asset-checklist').all_inner_texts()
   pg['nav']=page.locator('.tree-item').evaluate_all("""els=>els.filter(el=>el.offsetWidth&&/^(仙剑奇侠传|1_资产库|场景背景|仙剑世界|仙灵岛$|水月宫外长桥|首访 · 莲池长桥|桥头广场|长桥与莲池|莲座石像|长桥尽头|宫外莲池|过桥回望)/.test(el.innerText.trim().split('\\n').at(-1))).map(el=>el.innerText.slice(-90))""")
   save()
   items=[]
   for name,q in row['card']['views'].items():
    r=reg['record_check'][q['id']]; items.append(('.er-tile',name,{'path':r['file'],'sha256':r['sha256']}))
   for q in row['survey_files']:
    items.append(('section[aria-label="勘景对照"] .er-proof',q['label'],q))
   for cls,label,ref in items:
    try:
     btn=page.locator('.engine-review '+cls).filter(has=page.locator('img[alt="'+label+'"]'))
     if btn.count()!=1:raise ValueError('expected one zoom button, found '+str(btn.count()))
     result=zoom(btn,ref)
     pg['zooms'].append(result);save()
     if not result['match']:log('CHECK',result)
    except Exception as e:fail(nick+' '+label,e)
   log('previews',nick,len(pg['zooms']),sum(a['match'] for a in pg['zooms']),pg['labels'])
   if page.locator('article.pc-page > nav a[href*="space=lotus.'+doc['space']+'"]').count():
    follow('article.pc-page > nav a[href*="space=lotus.'+doc['space']+'"]')
    await_grid('id='+nick+'&')
   else:visit(library+'&space=lotus.'+doc['space']+'&instance=lotus')
  try:
   visit(library);await_grid('space=isles');trace('场景背景')
   follow(grid('space=isles'));await_grid('space=lotus');trace('仙灵岛')
   follow(grid('space=lotus'));await_grid('space=lotus&instance=lotus');trace('水月宫外长桥')
   follow(grid('space=lotus&instance=lotus'));page.locator('.place-instance').wait_for();trace('首访 · 莲池长桥')
   doc['projectVersion']=page.locator('.place-instance header code').inner_text()
   for label,ext,key in [('layout','json','layout'),('project','blend','blender')]:
    try:download(label,ext,key)
    except Exception as e:fail(label,e)
   follow(grid('space=lotus.'+doc['space']))
   await_grid('id='+next(iter(reg['photo_views']))+'&')
   trace(reg['node']['title'])
   doc['links']=page.locator('.place-library .place-chips a').all_inner_texts()
   doc['cards']=page.locator('.place-library .place-grid a').all_inner_texts()
   doc['spaceSpecs']=page.locator('.place-library .space-spec code').all_inner_texts()
   save()
  except Exception as e:fail('nav',e)
  for i,nick in enumerate(reg['photo_views']):
   try:camera(nick,'tree' if i>0 else 'grid')
   except Exception as e:
    fail(nick+' from area',e)
    try:camera(nick,'direct')
    except Exception as e2:fail(nick+' direct',e2)
  doc['end']=time.strftime('%Y-%m-%d %H:%M:%S %z'); save()
if __name__=='__main__':
 for folder in sys.argv[2:]:
  assert folder in ('court02','pond02')
  try:main(root/'review'/folder,sys.argv[1])
  except Exception:traceback.print_exc()
