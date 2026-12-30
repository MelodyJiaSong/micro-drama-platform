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
with browser(root/'review/court02') as (page,version):
 log(version)
 for url in [library,library+'&space=lotus',library+'&space=lotus&instance=lotus',library+'&space=lotus.courtyard&instance=lotus',base+'/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=stonepair&instance=lotus']:
  r=page.goto(url,wait_until='domcontentloaded')
  log(r.status,page.url)
  page.wait_for_timeout(1800)
  log(page.evaluate("""()=>Array.from(document.querySelectorAll("a,button,summary")).filter(el=>el.offsetWidth&&((el.href||'').includes('lotus')||((el.href||'').includes('stonepair'))||/水月宫外长桥|首访 · 莲池长桥|桥头广场|莲座石像|长桥与莲池|下载工程/.test(el.innerText.split('\\n')[0]))).slice(0,14).map(el=>[el.tagName,el.parentElement.className,el.className,el.innerText.slice(0,35),decodeURIComponent(el.getAttribute('href')||'').slice(-150)])"""))
  if 'deck=moon' in url:
   log(page.evaluate("""()=>[...document.querySelectorAll('img')].filter(el=>(el.src||'').includes('island_pal98')||el.outerHTML.includes('stonepair')).slice(0,2).map(el=>decodeURIComponent(el.parentElement.outerHTML).slice(0,800))"""))
   log(page.evaluate("""()=>[...document.querySelectorAll('h1,h2,h3')].filter(el=>el.offsetWidth).slice(0,12).map(el=>el.innerText.slice(0,50))"""))
