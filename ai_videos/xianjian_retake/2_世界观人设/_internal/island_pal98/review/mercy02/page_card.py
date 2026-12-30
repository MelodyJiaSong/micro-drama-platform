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
 page.wait_for_function("""()=>document.querySelector('main') && /水中观音|水中莲台|加载失败|无效|无法读取|校验失败|重试/.test(document.querySelector('main').innerText)""",timeout=180000)
 page.wait_for_timeout(500)
def stop():
 ctx.close()
 browser.close()
 pw.stop()
try:
 page.on('response',lambda r:print('app',r.status,r.url.split('?')[0].split('/')[-1],flush=True) if '/api/' in r.url and ('environment' in r.url or 'asset-' in r.url or r.status>=400) else None)
 go(cam)
 page.wait_for_function("""()=>[...document.querySelectorAll('main img')].filter(a=>/mercy|lotus225/.test(a.src)).length>=16||/无法读取|读取失败|缺少登记/.test(document.querySelector('main').innerText)""",timeout=240000)
 print('UI',page.evaluate("""()=>[...document.querySelectorAll('main img')].filter(a=>/mercy|lotus225/.test(a.src)).map(a=>[a.className,a.alt,a.parentElement.tagName,a.parentElement.className,a.naturalWidth,decodeURIComponent(a.src).split('&')[0].slice(-49)])"""),flush=True)
 print('sidebar',page.evaluate("""()=>[...document.querySelectorAll('nav.sidebar *')].filter(a=>(a.innerText||'').length<35 && /水中观音|仙灵岛|观音独立|场景背景|仙剑奇侠传/.test(a.innerText)).slice(0,21).map(a=>[a.tagName,a.className,a.innerText,a.getAttribute('href')])"""),flush=True)
 print('card',page.evaluate("""()=>document.querySelector('main').innerText.split(/关联镜头|分镜|关联画面|历史镜头|关联拍摄/)[0].slice(0,510)"""),flush=True)
 a=page.locator('main img[src*="mercy"]').first
 print('html',a.evaluate("i=>i.parentElement.outerHTML.slice(0,720)"))
 b=page.locator('main img[src*="lotus225"]').first
 print('htmlex',b.evaluate("i=>i.parentElement.outerHTML.slice(0,720)"))
 a.click()
 page.wait_for_timeout(750)
 print('open',page.evaluate("""()=>[...document.querySelectorAll('dialog,[role=dialog], [class*=overlay],[class*=lightbox],[class*=zoom], [class*=modal]')].slice(-12).map(a=>[a.tagName,a.className,a.innerText.slice(0,60),a.querySelector('img')?.naturalWidth,a.getBoundingClientRect().width])"""),flush=True)
 print('pages',len(ctx.pages))
finally:stop()
