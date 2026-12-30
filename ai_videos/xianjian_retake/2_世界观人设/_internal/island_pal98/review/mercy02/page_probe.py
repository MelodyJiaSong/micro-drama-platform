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
browser=pw.chromium.launch(executable_path=chrome,headless=True,downloads_path=str(mine),args=['--offline','--disable-background-networking','--disable-sync','--disable-extensions','--disable-default-apps','--disable-crash-reporter','--disable-crashpad','--no-first-run','--no-default-browser-check','--disable-component-update','--disable-features=MediaRouter,OptimizationHints,Translate,MediaEngagementBypassAutoplayPolicies,AutofillServerCommunication', '--disable-gpu','--renderer-process-limit=3'])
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
 for url in [entry,inst,cam]:
  go(url)
  print('title',page.title(),'url',page.url,'asides',page.locator('aside').count(),'nav',page.locator('nav').count(),flush=True)
  print('target',page.evaluate("""()=>Array.from(document.querySelectorAll('a,button,[role=button]')).filter(a=>/mercy|水中观音|水中莲台/i.test(a.getAttribute('href')||'')||/水中观音|水中莲台|下载.*工程|下载.*[Bb]lender|下载.*布局/.test(a.textContent)).slice(-24).map(a=>[a.tagName,a.className,a.textContent.slice(0,52),a.getAttribute('href')?.slice(0,190),a.getAttribute('download')])"""),flush=True)
  print('imgs',page.evaluate("""()=>[...document.querySelectorAll('img')].filter(a=>/mercy|lotus225/i.test(a.src)).map(a=>[a.className,a.alt,a.parentElement.tagName,a.parentElement.className,decodeURI(a.src).slice(-70)])"""),flush=True)
  print('main',page.evaluate("""()=>[...document.querySelectorAll('main,h1,h2,section')].filter(a=>a.tagName=='H1'||a.tagName=='H2'||/水中观音/.test(a.innerText)).slice(0,10).map(a=>[a.tagName,a.className,a.innerText.split('关联镜头')[0].split('关联画面')[0].slice(0,120)])"""),flush=True)
 print('blocked',blocked[:3])
finally:stop()

