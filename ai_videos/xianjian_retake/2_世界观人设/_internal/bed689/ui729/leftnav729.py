"""从左栏逐项进入交接页和全部链接。核对刷新后的地址、唯一选中项、实例名和机位。"""
import json,sys,time,hashlib,traceback
from pathlib import Path
from urllib.parse import urlsplit
from audit_delivery import Audit,check,query,read,write,now,sync_playwright,ORIGIN,SITE,REG,HOME
root=Path(__file__).resolve().parents[1]
spec=read(root/'729/nav/targets.json')
book=read(REG/'asset_registry.json')
places=read(REG/'environment_spaces.json')['nodes']
stage=sys.argv[1]
out=root/'729/nav'/stage
out.mkdir(exist_ok=True)
records=out/'verified.json'
index=read(records) if records.exists() else dict(manifest=spec,records={})
assert index['manifest']==spec
audit=Audit(out,stage,{})
def shell():
 check(page.locator('nav.sidebar').count()==1,'左栏数量异常')
 check(not page.locator("main :is(.gc-sidebar,.shop-sellers,.map-regions-tree,.gm-list,.asset-lib aside,[data-nav-root],nav.sidebar)").count(),'出现第二左栏')
 check(audit.nav.locator("[data-nav-root]").evaluate_all("ns=>ns.map(n=>n.dataset.navRoot)")==["Eval Suite","审查单","工作流","AI Videos","_transient"],'左侧根目录错误')
def verify_body(link,obj):
 page.wait_for_url(link,timeout=150000)
 if not page.locator('main [role="alert"]').count():
  audit.nav.locator('[aria-selected="true"][data-path="'+obj['item']+'"]').wait_for(timeout=1200000)
 audit.selected(obj['item'])
 kv=query(link)
 key=kv.get('instance')
 title='余杭客栈'
 check(audit.tree(obj['item']).count()==1,'左栏目录不唯一')
 if 'id' in kv:
  env=book['environments'][kv['id']]
  ui=audit.main.locator('section[aria-label="环境实例"]')
  audit.main.locator('section[aria-label="环境实例"] .er-tile, .pc-page [role=alert]').first.wait_for(timeout=1200000)
  check(ui.count()==1,'机位页未取到数据 '+audit.main.inner_text()[:200])
  check(ui.locator('.er-tile').count()>=5,'未显示五向图')
  title=env['title']
  check(title in audit.main.locator('.pc-page').inner_text(),'机位标题错误')
  check(book['buildings'][key]['state'] in ui.locator('header').first.inner_text(),'实例状态错误')
 elif key:
  audit.library_ready(link)
  hdr=audit.library.locator('.place-instance header')
  title=book['buildings'][key]['state']
  check(title==hdr.locator('h2').inner_text(),'实例名称错误')
  check(hdr.locator('code').inner_text()==key+' · v'+book['buildings'][key]['blender']['version'],'实例工程版本错误')
 else:
  audit.library_ready(link)
  check(audit.library.locator('h1').inner_text()==title and audit.library.locator('.place-grid section').count()==2,'地点应有两个实例')
 shell()
 check(page.url==link,'刷新后地址错误')
 return dict(title=title,entry=audit.tree(obj['item']).locator('.tree-label').inner_text(),address=page.url)
def report():
 page.goto(ORIGIN,wait_until='domcontentloaded',timeout=900000)
 nav=audit.nav
 row=nav.locator('[data-nav-root="_transient"]')
 row.wait_for(timeout=900000)
 if row.get_attribute('aria-expanded')=='false':row.click()
 anchor=nav.locator('.temporary-nav a').and_(nav.get_by_role('link',name=spec['title'],exact=True))
 anchor.first.wait_for(timeout=60000)
 check(anchor.count()==1,'临时项重复')
 anchor.click()
 for n in range(2):
  page.wait_for_url(spec['url'],timeout=900000)
  page.locator('main h1').filter(has_text='余杭客栈').first.wait_for(timeout=900000)
  shell()
  actual=page.locator('main a[href]').evaluate_all('as=>as.map(a=>[a.textContent, a.href])')
  audit.event('report',reload=bool(n),url=page.url,links=len(actual))
  write(out/('hrefs'+str(n)+'.json'),actual)
  check(set(h for t,h in actual if h.startswith(ORIGIN+'/drama?'))==set(spec['links']),'交接页链接被改写')
  others=[h for t,h in actual if h not in spec['links'] and not h.startswith(spec['url']+'#')]
  check(not others,'未登记的额外跳转 '+str(others[:3]))
  check(len(actual)==len(set(h for _,h in actual)), '链接重复')
  if not n:page.reload(wait_until='domcontentloaded')
 audit.capture('report')
 index['report']=dict(time=now(),address=page.url,click=True,reload=True,links=len(actual))
 write(records,index)
def run():
 audit.begin(page)
 page.set_default_timeout(180000)
 page.set_default_navigation_timeout(600000)
 started={}
 def mark(request):
  if '/api/' in request.url and '/api/media' not in request.url:
   started[request]=time.monotonic()
   audit.event('begin',route=urlsplit(request.url).path)
 page.on('request',mark)
 def details(res):
  if res.request in started:
   audit.event('response',route=urlsplit(res.url).path,seconds=round(time.monotonic()-started.pop(res.request),2),status=res.status)
  if res.status>=400 and '/api/' in res.url:
   try:audit.event('detail',detail=res.text()[:388])
   except Exception:pass
 page.on("response",details)
 report()
 audit.expand(audit.tree('ai_videos'))
 audit.expand(audit.tree('ai_videos/xianjian_retake'))
 audit.expand(audit.nav.locator('[data-path^="ai_videos/xianjian_retake/"]').filter(has_text='1_资产库').first)
 bg=audit.nav.locator('[data-path^="ai_videos/xianjian_retake/"][data-path$="/background"]').first
 bg.wait_for(timeout=900000)
 audit.bg=bg.get_attribute('data-path')
 audit.expand(bg)
 print('ROUTE',bg.locator('.tree-label').inner_text(),[places[x]['title']for x in ['world','town','yuhang']],flush=True)
 for i,(link,obj) in enumerate(spec['links'].items(),1):
  if link in index['records']:continue
  audit.click_tree(obj['item'],link,'&id='in link)
  click=verify_body(link,obj)
  response=page.reload(wait_until='domcontentloaded',timeout=900000)
  check(response and response.ok,'刷新失败')
  reloaded=verify_body(link,obj)
  check(reloaded==click,'刷新后目标变化')
  check(not audit.network,'页面存在异常响应 '+str(audit.network[:3]))
  audit.capture('entry'+str(i).zfill(2))
  index['records'][link]=dict(time=now(),path=obj['item'],clicked=click,refreshed=reloaded)
  write(records,index)
  print('VERIFIED',i,click['entry'],flush=True)
  if stage.startswith('sample')and i==4:
   print('SAMPLED',i,flush=True)
   return
 assert len(index['records'])==16
 check(read(root/'729/nav/targets.json')==spec,'交接页在测试时发生变化')
 print('PASS',len(index['records'])+1,flush=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-background-networking','--renderer-process-limit=2'],timeout=180000)
 page=browser.new_page(viewport={'width':1512,'height':978})
 try:run()
 except Exception as exc:
  audit.event('error',why=str(exc)[:300])
  if page.locator('main').count():audit.event('body',detail=page.locator('main').inner_text()[:345])
  audit.capture('failed'+str(int(time.time())))
  raise
 finally:browser.close()

