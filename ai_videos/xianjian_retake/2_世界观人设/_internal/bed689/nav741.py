"""只读验收，浏览器直接操作正式左栏，保留打开和刷新后的选中路径与链接。"""
import sys,json,time,re,hashlib,datetime
from pathlib import Path
from urllib.parse import quote
from playwright.sync_api import sync_playwright
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B/'ui729'))
from audit_delivery import Audit,check,query,read,write,now,ORIGIN,SITE,REG,HOME
t=read(B/'729/nav/targets.json')
stage=sys.argv[1]
out=B/'729/nav'/stage
out.mkdir(parents=True,exist_ok=True)
a=Audit(out,stage,{})
log=out/'nav741.json'
records=read(log)if log.exists()else dict(checked={},target=t)
if 'all'in sys.argv:
 assert records['target']==t
d='ai_videos/xianjian_retake'
common=d+'/2_世界观人设/'
deck=d+'/stages/continuity/library/background'
def tick(label):
 print(now(),label,flush=True)
def shell():
 assert nav.count()==1
 assert nav.locator('[data-nav-root]').evaluate_all('xs=>xs.map(x=>x.dataset.navRoot)')==['Eval Suite','审查单','工作流','AI Videos','_transient']
 assert not page.locator('main :is(.gc-sidebar,.shop-sellers,.map-regions-tree,.gm-list,.asset-lib aside,[data-nav-root],nav.sidebar)').count()
def click(labels):
 for i,name in enumerate(labels):
  obj=nav.locator('[data-nav-root="AI Videos"]') if not i else nav.get_by_text(name,exact=True)
  obj.first.wait_for()
  assert obj.count()==1,(name,obj.count())
  row=obj.locator('xpath=ancestor-or-self::*[@aria-expanded][1]')
  if i<len(labels)-1 and row.count():
   if row.get_attribute('aria-expanded')!='true':
    arrow=row.locator(':scope > .tree-disclosure:is(button)')
    (arrow if arrow.count() else row).click()
  else:obj.click()
def verify_doc(name,labels,index):
 path=common+name+'.md'
 link=ORIGIN+'/file/'+quote(path,safe='')
 page.goto(ORIGIN,wait_until='domcontentloaded')
 click(['AI Videos','仙剑奇侠传','1_资产库']+labels)
 page.wait_for_url(link)
 for r in range(2):
  page.locator('main h1').first.wait_for()
  shell()
  target=nav.locator('[data-path="'+path+'"]')
  target.first.wait_for(timeout=120000)
  result=dict(url=page.url,click=not r,reload=bool(r),selected=nav.locator('[aria-selected="true"][data-path]').evaluate_all('xs=>xs.map(x=>x.dataset.path)'),lifetime=page.locator('main').get_attribute('data-page-lifetime'),title=page.locator('main h1').first.inner_text(),count=target.count(),nav=target.first.evaluate('e=>e.outerHTML.slice(0,390)'))
  if index=='report':
   assert link==t['url']
   result['links']=page.locator('main a[href]').evaluate_all('xs=>xs.map(x=>x.href)').copy()
   assert set(h for h in result['links'] if h.startswith(ORIGIN+'/drama?'))==set(t['links']) and len(result['links'])==16
   assert 'm50' in page.locator('main').inner_text()
  tick((name,result['selected'],result['lifetime'],result['title']))
  write(out/(index+str(r)+'.json'),result)
  target.first.scroll_into_view_if_needed()
  page.screenshot(path=str(out/(index+str(r)+'.png')))
  assert result['url']==link and target.count()==1 and result['selected']==[path] and result['lifetime']!='transient',result
  if not r:
   response=page.reload(wait_until='domcontentloaded')
   assert response and response.ok
 records['checked'][link]=dict(path=path,via=labels,clicked=True,refreshed=True,time=now())
 write(log,records)
def verify_asset(i,url,obj):
 if url in records['checked']:return
 a.click_tree(obj['item'],url,'&id='in url)
 q=query(url)
 key=q.get('instance')
 for j in range(2):
  page.wait_for_url(url)
  nav.locator('[aria-selected="true"][data-path="'+obj['item']+'"]').wait_for(timeout=1200000)
  a.selected(obj['item'])
  shell()
  if 'id' in q:
   hdr=a.main.locator('section[aria-label="环境实例"]')
   hdr.locator('.er-tile').first.wait_for(timeout=1200000)
   assert hdr.locator('.er-tile').count()>=5
   assert book['environments'][q['id']]['title'] in a.main.locator('.pc-page').inner_text()
   assert book['buildings'][key]['state'] in hdr.locator('header').first.inner_text()
  else:
   a.library_ready(url)
   if key:
    hdr=a.library.locator('.place-instance header')
    assert hdr.locator('h2').inner_text()==book['buildings'][key]['state']
    assert hdr.locator('code').inner_text()==key+' · v'+book['buildings'][key]['blender']['version']
   else:
    assert a.library.locator('h1').inner_text()=='余杭客栈'and a.library.locator('.place-grid section').count()==2
  assert page.url==url
  if not j:
   response=page.reload(wait_until='domcontentloaded')
   assert response and response.ok
 a.capture('entry'+str(i).zfill(2))
 records['checked'][url]=dict(item=obj['item'],time=now(),clicked=True,refreshed=True)
 write(log,records)
 tick((i,obj['item']))
with sync_playwright()as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-background-networking','--renderer-process-limit=2'],timeout=300000)
 page=browser.new_page(viewport={'width':1550,'height':980})
 a.begin(page);nav=a.nav
 page.set_default_timeout(390000)
 page.set_default_navigation_timeout(600000)
 try:
  verify_doc('余杭客栈_分项验收',['场景背景 · 120 空间','仙剑世界','余杭镇','余杭客栈','分项验收与交接'],'report')
  verify_doc('环境资产并行制作_场景清单与会话模板',['制作指南与模板','环境资产制作指南与模板'],'template')
  if 'all' in sys.argv:
   book=read(REG/'asset_registry.json')
   a.bg=deck
   a.expand(a.tree(deck))
   for i,(url,obj) in enumerate(t['links'].items(),1):verify_asset(i,url,obj)
   assert len(records['checked'])==18
   assert read(B/'729/nav/targets.json')==t
  tick(('PASS',len(records['checked'])))
 except Exception:
  page.screenshot(path=str(out/'failed.png'))
  raise
 finally:browser.close()
