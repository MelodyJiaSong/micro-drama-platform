"""真实访问交接页，核对同一左栏、服务器登记、图文资源与每一条永久地址。"""
from walk_nav import *
import handover
from datetime import datetime
label='资产验收与交接'
route='/file/ai_videos%2Fxianjian_retake%2F2_%E4%B8%96%E7%95%8C%E8%A7%82%E4%BA%BA%E8%AE%BE%2F%E4%BB%99%E7%81%B5%E5%B2%9B%E5%8F%8A%E6%B0%B4%E6%9C%88%E5%AE%AB_%E8%B5%84%E4%BA%A7%E9%AA%8C%E6%94%B6%E4%B8%8E%E4%BA%A4%E6%8E%A5.md'
landing=handover.out
title='仙灵岛及水月宫'
count=18
if '--progress' in sys.argv:
 from urllib.parse import quote
 landing=root/'进度.md'
 title='仙灵岛与水月宫 · 资产分项验收 v2'
 label='分项进度'
 count=0
 route='/file/'+quote(landing.resolve().relative_to(Path.cwd()).as_posix(),safe='')
path=base+route
leaf=landing.resolve().relative_to(Path.cwd()).as_posix()
def review(p,rec,active=False):
 nav=shell(p)
 p.get_by_role('heading',level=1,name=title,exact=True).first.wait_for(timeout=260000)
 assert unquote(p.url)==unquote(path)
 main=p.locator('main')
 links=main.locator('a[href]').evaluate_all('ls=>ls.map(x=>[x.textContent,x.href])')
 required=catalog()
 found={v['url']for v in required.values()}|{'http://127.0.0.1:8766/xianjian-island-98/index.html'};result={v for _,v in links}
 assert found==result,(len(found),len(result),list(found-result)[:2],list(result-found)[:2])
 heads=main.locator('h2').all_inner_texts()
 assert len(heads)>20
 rec.update(hrefs=sorted(result),links=len(links),sections=len(heads),titles=heads[:9])
 if active:
  row=permanent_row(nav,leaf,label)
  rec.setdefault('rows',[]).append(row.evaluate('e=>e.outerHTML'))
  rec['active']=True
def inspect_page(tag):
 d=root/'reconciliation/navigation';rec=dict(title=label,url=path,digest=L.digest(landing),start=datetime.now().astimezone().isoformat())
 dest=d/(tag+'.json');assert not dest.exists()
 with sync_playwright()as r:
  b=r.chromium.launch(channel='chrome')
  try:
   p=b.new_page(viewport={'width':1620,'height':990})
   p.set_default_timeout(185000)
   res=p.goto(base,wait_until='domcontentloaded',timeout=200000);assert res.ok
   nav=shell(p)
   open_document(nav,leaf,rec)
   review(p,rec,True)
   rec['byClick']=True
   res=p.reload(wait_until='domcontentloaded',timeout=260000);assert res.ok
   review(p,rec,True)
   rec['byRefresh']=True
   main=p.locator('main')
   photos=main.locator('img')
   assert photos.count()==count,photos.count()
   rec['images']=[]
   for i in range(count):
    for attempt in range(4):
     try:pair=source(photos.nth(i))
     except Exception as err:
      if 'not attached to the DOM'not in str(err) or attempt==3:raise
      rec.setdefault('redraws',[]).append([i,attempt+1])
      photos.nth(i).wait_for(state='attached',timeout=36000)
      continue
     rec['images'].append(pair)
     break
   assert len(rec['images'])==photos.count()==count
   assert unquote(p.url)==unquote(path)
   rec['lifetime']='permanent';rec['shells']=p.locator('nav.sidebar').count()
   rec['urlAtEnd']=p.url
   rec['ok']=L.digest(landing)==rec['digest']
   print('登记和实点结果',rec['ok'],rec['links'],len(rec['hrefs']),rec['sections'],len(rec['images']),flush=True)
  except Exception as e:
   rec['problem']=traceback.format_exc()[-1100:]
   rec['text']=p.locator('main').inner_text(timeout=10000)[:620] if p.locator('main').count()else '未能到达'
   rec['nav']=p.locator('nav.sidebar [aria-selected=true]').all_inner_texts()
   print(rec['problem'],rec['text'][:230],flush=True);raise
  finally:
   rec['end']=datetime.now().astimezone().isoformat()
   dump(dest,rec);b.close()
if __name__=='__main__':inspect_page(sys.argv[1])
