from pathlib import Path
import hashlib,json,sys,os
mine=Path(os.environ['REVIEW_DIR'])
root=mine.parent.parent
proj=root.parents[2]
rel=lambda p:Path(p).resolve().relative_to(Path.cwd()).as_posix()
read=lambda p:json.loads(Path(p).read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
write=lambda name,obj:(mine/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
kitpath=root/'kits/v2'/f"{os.environ['KIT_NAME']}.json"
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit,unquote
import re, time,datetime
kit=read(kitpath)
base='http://127.0.0.1:8766'
entry=base+'/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background'
cam=kit['cameras']['mercy']['url']
site=entry+'&space=mercy'
inst=site+'&instance=mercy'
pw=sync_playwright().start()
chrome='C:/Program Files/Google/Chrome/Application/chrome.exe'
browser=pw.chromium.launch(executable_path=chrome,headless=True,downloads_path=str(mine),args=['--disable-background-networking','--disable-sync','--disable-extensions','--disable-default-apps','--disable-crash-reporter','--disable-crashpad','--no-first-run','--no-default-browser-check','--disable-component-update','--disable-features=MediaRouter,OptimizationHints,Translate,MediaEngagementBypassAutoplayPolicies,AutofillServerCommunication', '--disable-gpu','--renderer-process-limit=3'])
ctx=browser.new_context(accept_downloads=True,viewport={'width':1500,'height':1080},locale='zh-CN',service_workers='block')
blocked=[]
def guard(route):
 u=urlsplit(route.request.url)
 if (u.hostname=='127.0.0.1' and u.port==8766 and route.request.method in ('GET','HEAD','OPTIONS') and route.request.resource_type!='media') or u.scheme in ('data','blob'):
  return route.continue_()
 blocked.append([route.request.method,u.netloc,route.request.resource_type])
 return route.abort()
ctx.route('**/*',guard)
page=ctx.new_page()
page.set_default_timeout(22000)
page.set_default_navigation_timeout(90000)
def go(url):
 resp=page.goto(url,wait_until='domcontentloaded')
 print('visit',resp.status,page.url,flush=True)
 try: page.locator('body').get_by_text(re.compile('水中观音|水中蓮台|水中莲台')).first.wait_for(state='attached',timeout=22000)
 except Exception:pass
 page.wait_for_timeout(800)
def stop():
 ctx.close()
 browser.close()
 pw.stop()
try:
 api=[]
 page.on('pageerror',lambda err: print('page error',str(err)[:240],flush=True))
 page.on('response',lambda r: api.append([r.status,r.url.split('?')[0].split('/')[-1]]) if '/api/' in r.url or r.status>399 else None)
 page.on('requestfailed',lambda r: print('failed',r.url.split('?')[0][:95],r.failure,flush=True) if 'api' in r.url else None)
 go(inst)
 for i in range(10):
  screen=page.evaluate("""()=>({head:document.body.innerText.slice(0,170),active:[...document.querySelectorAll('main,aside,[role=main],nav,h1,h2')].slice(0,12).map(v=>[v.tagName,v.className,v.innerText.slice(0,60)]),err:[...document.querySelectorAll('[role=alert], [class*=error], [class*=loading]')].map(v=>v.innerText.slice(0,90)).slice(-4),mercy:[...document.querySelectorAll('a,button')].filter(a=>/mercy/.test(a.href||'')||/水中观音|水中莲台|下载.*工程|下载.*[Bb]lender|下载.*布局/.test(a.textContent)).slice(-18).map(a=>[a.className,a.innerText.slice(0,50),a.getAttribute('href')?.slice(0,150),a.getAttribute('download')])})""")
  print('state',i,screen if i==0 or screen['mercy'] else [screen['head'][:45],screen['err']],api[-12:],blocked[:1],flush=True)
  if screen['mercy']:break
  page.wait_for_timeout(10000)
finally:stop()

