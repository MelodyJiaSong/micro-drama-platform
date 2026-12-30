from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 br=pw.chromium.launch(channel='chrome')
 p=br.new_page()
 base='http://127.0.0.1:8766'
 u=base+'/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background'
 sites=p.request.get(base+'/api/environment-tree?drama=xianjian_retake').json()
 p.goto(u,wait_until='domcontentloaded')
 p.locator('.place-library').wait_for()
 assert p.locator('.place-library [download]').count()==0
 def go(url,selector='.place-library'):
  p.evaluate("""url=>{history.pushState(null,'',url);dispatchEvent(new PopStateEvent('popstate'))}""",url)
  p.locator(selector).wait_for(timeout=12000)
  p.wait_for_function('''() => document.querySelector('.place-library nav')?.innerText.split('/').length === 1+['site','instance','area'].filter(k=>new URLSearchParams(location.search).has(k)).length''',timeout=3500)
 count=[0]*4
 for site in sites:
  s=u+'&site='+site['id'];go(s)
  assert p.locator('.place-library [download]').count()==0,(s,p.url,p.locator('.place-library').inner_text()[:200])
  count[0]+=1
  for i in site['instances']:
   v=s+'&instance='+i['id'];go(v)
   link=p.locator('.place-library a[download$=".blend"]')
   assert link.count()==1 and i['project']['sha256'] in link.get_attribute('href'),v
   count[1]+=1
   if site['id']=='shuiyue':
    with p.expect_download() as down:link.click()
    assert sha(down.value.path())==i['project']['sha256']
   for a in i['areas']:
    go(v+'&area='+a['id'])
    assert p.locator('.place-library [download]').count()==0,a
    count[2]+=1
    for c in a['cards']:
     if site['id'] in ['shuiyue','yuhang'] and a==i['areas'][0] and c==a['cards'][0]:
      p.locator('.place-grid a').first.click()
      p.locator('.engine-review').wait_for(timeout=20000)
      assert p.locator('.engine-review [download]').count()==0
      assert p.locator('nav a').filter(has_text='实例工程').count()>=1
      count[3]+=1
 print(count,flush=True)
 k='yuhang_after'
 p.goto(base+'/asset-library?drama=xianjian_retake&category=背景&asset='+reg['buildings'][k]['blender']['id'],wait_until='domcontentloaded')
 p.locator('.place-instance a[download$=".blend"]').wait_for()
 assert 'instance='+k in p.url
 print('redirect OK',p.url)
 br.close()

