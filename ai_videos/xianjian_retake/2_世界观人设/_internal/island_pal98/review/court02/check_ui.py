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
def show(page):
 log(page.evaluate("""()=>Array.from(document.querySelectorAll("a,button,summary,[role=treeitem]")).filter(el=>el.offsetWidth&&((el.getAttribute('href')||'').includes('lotus')||((el.getAttribute('href')||'').includes('stonepair'))||/水月宫外长桥|首访 · 莲池长桥|桥头广场|莲座石像|长桥与莲池|下载工程|仙灵岛/.test(el.innerText.split('\\n')[0]))).slice(0,20).map(el=>[el.tagName,el.parentElement.className,el.className,el.innerText.slice(0,35),decodeURIComponent(el.getAttribute('href')||'').slice(-150)])"""))
 log(page.evaluate("""()=>[...document.querySelectorAll('h1,h2,h3')].filter(el=>el.offsetWidth).slice(0,12).map(el=>el.innerText.slice(0,48))"""))
with browser(root/'review/court02') as (page,ver):
 page.on("pageerror",lambda e: log("page err",str(e)[:180]))
 page.on("requestfailed",lambda req: log("failed",req.method,req.failure,req.url.split('?')[0][:100]))
 page.on("response",lambda r: log('response',r.status,r.url.split('?')[0][:120]) if r.request.resource_type in ('fetch','xhr') or r.status>399 else None)
 log(ver)
 for url,selector in [(library,'水月宫外长桥'),(library+'&space=lotus&instance=lotus','下载'),(base+'/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=stonepair&instance=lotus','莲座石像')]:
  r=page.goto(url,wait_until='domcontentloaded')
  log(r.status,page.url)
  try:page.wait_for_function('v=>document.body.innerText.includes(v)',arg=selector,timeout=115000)
  except Exception as e:log(type(e).__name__,page.title(),page.locator('body').inner_text()[:220])
  page.wait_for_timeout(2000);show(page)
  if 'deck=moon' in url:
   log(page.evaluate("""()=>[...document.querySelectorAll('img')].filter(el=>(el.src||'').includes('island_pal98')||el.outerHTML.includes('stonepair')).slice(0,2).map(el=>decodeURIComponent(el.parentElement.outerHTML).slice(0,800))"""))
