from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 br=pw.chromium.launch(channel='chrome')
 p=br.new_page(viewport={'width':1520,'height':950})
 p.on('pageerror',lambda e:print('ERR',str(e)[:200],flush=True))
 u='http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background'
 p.goto(u,wait_until='domcontentloaded')
 p.locator('.place-library').wait_for(timeout=35000)
 print(p.locator('.place-library').inner_text()[:160],flush=True)
 p.screenshot(path=str(w/'root688.jpg'))
 def go(v):
  p.evaluate("""url=>{history.pushState(null,'',url);dispatchEvent(new PopStateEvent('popstate'))}""",v)
  p.wait_for_function("""url=>location.href===url && document.querySelector('.place-library nav a:last-child') && [...document.querySelectorAll('.place-library nav a')].at(-1).href===url""",arg=v,timeout=4000)
 nodes=read(d/'_internal/environment_spaces.json')['nodes']
 for key,n in nodes.items():
  url=u+'&space='+key
  go(url)
  assert not p.locator('.place-library [download]').count(),key
  for inst in n['states']:
   go(url+'&instance='+inst)
   link=p.locator('.place-library a[download$=".blend"]')
   assert link.count()==1 and reg['buildings'][inst]['blender']['sha256'] in link.get_attribute('href'),inst
   if key=='yuhang':
    with p.expect_download() as down:link.click()
    assert sha(down.value.path())==reg['buildings'][inst]['blender']['sha256']
 print('checked',len(nodes),'nodes and',len(reg['buildings']),'projects',flush=True)
 p.goto(u+'&site=yuhang&instance=yuhang_after&area=loft',wait_until='domcontentloaded')
 p.wait_for_url('**space=yuhang.loft&instance=yuhang_after',timeout=30000)
 p.locator('.place-grid a').first.click()
 p.locator('.engine-review').wait_for(timeout=35000)
 print('angle',p.url,flush=True)
 assert 'instance=yuhang_after' in p.url
 go(u+'&space=yuhang.bed')
 p.wait_for_timeout(800)
 p.screenshot(path=str(w/'room688.jpg'))
 print('bed OK')
 br.close()
