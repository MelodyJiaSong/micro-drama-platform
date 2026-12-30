from pathlib import Path
import hashlib,json,sys,os
mine=Path(os.environ['REVIEW_DIR'])
root=mine.parent.parent
proj=root.parents[2]
rel=lambda p:Path(p).resolve().relative_to(Path.cwd()).as_posix()
read=lambda p:json.loads(Path(p).read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
write=lambda name,obj:(mine/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n',encoding='utf-8',newline='\n')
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
from urllib.parse import parse_qs
import traceback
def hash_file(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
expected={q['path']:q['sha256']for q in read(mine/'inputs.json')['files'] if q['path'].endswith(('.jpg','.png'))}
proof=read(proj/'_internal/environment_surveys.json')['mercy/mercy']['files'][0]
expected[proof['path']]=proof['sha256']
result={'browser':browser.version,'at':datetime.datetime.now().astimezone().isoformat(),'origin':base,'navigation':[],'downloads':[],'zoom':[],'local_media':{},'errors':[]}
responses={}
def trace(r):
 url=urlsplit(r.url)
 if url.path!='/api/media':return
 name=parse_qs(url.query).get('path',[''])[0]
 if name in expected and r.status==200:responses[name]=r
page.on('response',trace)
page.on('pageerror',lambda err: result['errors'].append(str(err)[:160]))
page.set_default_timeout(150000)
def save():
 write('browser.json',result)
def record(step):
 title=page.locator('main h1').first.inner_text()
 page.wait_for_timeout(200)
 active=page.locator('nav.sidebar .tree-active').all_inner_texts()
 v=dict(step=step,url=page.url,heading=title,active=active,sidebar_count=page.locator('nav.sidebar').count(),links=page.locator('main a[download]').count(),labels=page.locator('nav.sidebar .tree-label').evaluate_all("""L=>L.map(a=>a.innerText).filter(t=>/^(AI Videos|仙剑奇侠传|1_资产库|场景背景|仙剑世界|仙灵岛$|水中观音|水中莲台)/.test(t))"""))
 result['navigation'].append(v)
 print(step,title,active,v['links'],flush=True);save()
def waitcard():
 page.locator('main button.er-tile img').nth(4).wait_for(state='visible',timeout=280000)
 page.locator('main button.er-proof img').nth(10).wait_for(state='visible',timeout=100000)
def click_to(label,selector,goal):
 target=page.locator('nav.sidebar .tree-label').get_by_text(label,exact=True)
 target=page.locator('nav.sidebar .tree-label').filter(has_text=re.compile('^'+re.escape(label)+'$'))
 if target.count()==1 and target.is_visible():
  method='left'
  target.click()
 else:
  method='main'
  page.locator(selector).first.click()
 try:page.wait_for_url(goal,timeout=8000)
 except Exception:
  if page.url!=goal:
   method+='/main'
   page.locator(selector).first.click()
   page.wait_for_url(goal,timeout=25000)
 print('click',label,method,flush=True)
 return method
try:
 s=page.goto(entry,wait_until='domcontentloaded',timeout=140000)
 result['status']=s.status
 page.locator('main .place-library h1').wait_for(timeout=280000)
 record('背景入口')
 click_to('仙灵岛','main .place-grid a[href$="space=isles"]',entry+'&space=isles')
 page.locator('main .place-grid a[href$="space=mercy"]').first.wait_for(timeout=240000)
 record('仙灵岛')
 click_to('水中观音 · 莲台','main .place-grid a[href$="space=mercy"]',site)
 page.locator('main .place-grid a[href$="instance=mercy"]').first.wait_for(timeout=240000)
 record('地点')
 click_to('水中莲台 · 观音独立 · 实例','main .place-grid a[href$="instance=mercy"]',inst)
 page.locator('main .place-instance a[download]').first.wait_for(timeout=230000)
 record('实例')
 result['display_version']=page.locator('.place-instance header code').inner_text()
 result['instance_content']=page.locator('main').inner_text().split('本处机位')[0][:750]
 page.locator('.place-instance details').filter(has_text='工程路径与 SHA-256').locator('summary').click()
 result['disclosed']=page.locator('.place-instance details').filter(has_text='工程路径与 SHA-256').inner_text()
 for key,label in [('layout','布局文件'),('project','下载实例 Blender 工程')]:
  a=page.locator('main .place-instance a[download]').filter(has_text=label)
  href=a.get_attribute('href')
  match=parse_qs(urlsplit(href).query)
  with page.expect_download(timeout=240000) as dl:a.click(timeout=230000)
  item=dl.value
  path=item.path()
  assert path.resolve().is_relative_to(mine)
  summary={'key':key,'text':label,'url':item.url,'name':item.suggested_filename,'bytes':path.stat().st_size,'sha256':hash_file(path),'failure':item.failure(),'param_instance':match.get('instance'),'param_path':match.get('path'),'query':match}
  summary['ok']=(summary['sha256']==kit[key]['sha256'] and summary['param_path']==[kit[key]['path']] and summary['param_instance']==['mercy'])
  result['downloads'].append(summary)
  print('download',key,summary['name'],summary['bytes'],summary['sha256'],summary['ok'],flush=True);save()
 click_to('水中观音 · 莲台 · 5/5','main .place-grid a[href*="deck=lotus"][href*="id=mercy"]',cam)
 waitcard();record('机位')
 result['camera_content']=page.locator('main').inner_text().split('实机取材对照')[0][:720]
 result['counts']={'tiles':page.locator('main .er-tile img').count(),'proofs':page.locator('main .er-proof img').count()}
 imgs=page.locator('main .er-tile img, main .er-proof img')
 for i in range(imgs.count()):
  img=imgs.nth(i)
  small=img.evaluate("""el=>[el.alt,el.src,el.getBoundingClientRect().width]""")
  name=parse_qs(urlsplit(small[1]).query)['path'][0]
  if name not in expected:continue
  img.click()
  dl=page.locator('dialog.er-zoom[open]')
  dl.wait_for(state='visible',timeout=12000)
  page.wait_for_function("""url=>[...document.querySelectorAll('dialog.er-zoom[open] img')].some(i=>i.src===url&&i.complete&&i.naturalWidth>0)""",arg=small[1],timeout=120000)
  big=dl.evaluate("""(d,url)=>{let a=[...d.querySelectorAll('img')].filter(i=>i.src===url).sort((a,b)=>b.getBoundingClientRect().width-a.getBoundingClientRect().width)[0];return [a.naturalWidth,a.naturalHeight,a.getBoundingClientRect().width,a.getBoundingClientRect().height,d.getBoundingClientRect().width,d.innerText.split('\\n')[0]]}""",small[1])
  which=parse_qs(urlsplit(small[1]).query)
  row=dict(label=small[0],path=name,srcsha=which.get('v',[''])[0],thumb_width=small[2],large=big)
  row['opens']=big[0]>0 and big[2]>0 and row['srcsha']==expected[name]
  result['zoom'].append(row)
  print('zoom',small[0],big[:3],row['opens'],flush=True)
  dl.get_by_role('button',name='关闭',exact=True).click()
  dl.wait_for(state='hidden')
  save()
 for name,expected_sha in expected.items():
  if name not in responses:result['local_media'][name]={'match':False,'error':'no response captured'};continue
  resp=responses[name]
  try:
   body=resp.body()
   h=hashlib.sha256(body).hexdigest()
   result['local_media'][name]=dict(status=resp.status,bytes=len(body),sha256=h,match=h==expected_sha)
  except Exception as exc:result['local_media'][name]={'match':False,'error':str(exc)[:120]}
 save()
 resp=page.reload(wait_until='domcontentloaded',timeout=150000)
 result['reload_status']=resp.status
 waitcard();record('机位刷新')
 page.locator('main nav a[href$="space=mercy&instance=mercy"]').first.click()
 page.locator('main .place-instance a[download]').first.wait_for(timeout=260000)
 record('回到实例')
 print('DONE',len(result['zoom']),sum(x['match'] for x in result['local_media'].values()),flush=True)
except Exception as exc:
 result['failure']=traceback.format_exc()[-1500:]
 print(result['failure'],flush=True)
 print('live',page.url,page.evaluate("""()=>document.querySelector('main')?.innerText.slice(0,150)"""),flush=True)
 raise
finally:
 result['blocked']=blocked[:8]
 result['ended']=datetime.datetime.now().astimezone().isoformat()
 save()
 stop()

