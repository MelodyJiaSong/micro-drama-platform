from ui import *
import requests,hashlib,concurrent.futures
with sync_playwright() as rt:
 br=rt.chromium.launch(channel='chrome')
 ctx=br.new_context(permissions=['clipboard-read','clipboard-write'],viewport={'width':1440,'height':950})
 p=ctx.new_page();p.set_default_timeout(10000)
 p.goto(base+urls[0]+'#inputs')
 sections=p.locator('.shot-inputs')
 assert sections.count()==8
 links=[]
 for n,g in enumerate(d['seedance']['groups']):
  q=sections.nth(n)
  assert q.locator('pre').is_visible()
  assert q.locator('pre').text_content()==Path(g['promptPath']).read_text('utf8')
  assert q.locator('figure').count()==len(g['inputs'])
  links+=list(zip(q.locator('a[download]').evaluate_all('ls=>ls.map(l=>l.href)'),g['inputs'],strict=True))
  q.locator('button').click()
  q.get_by_text('已复制',exact=True).wait_for()
  assert p.evaluate('navigator.clipboard.readText()').replace('\r\n','\n')==q.locator('pre').text_content()
  print(q.locator('h3').inner_text(),q.locator('.stamp').last.inner_text(),flush=True)
  if n==1:
   for obj in [q.locator('audio'),q.locator('video')]:
    if obj==None:continue
    if obj.evaluate('el=>el.tagName')=='VIDEO':q.locator('summary').click()
    obj.evaluate('el=>el.play()');p.wait_for_timeout(350)
    print(obj.evaluate('el=>[el.currentTime,el.duration,el.paused]'));obj.evaluate('el=>el.pause()')
 def check(pair):
  url,r=pair
  assert hashlib.sha256(requests.get(url,timeout=20).content).hexdigest()==r['sha256']
 with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(check,links))
 print('hashes',len(links))
 p.set_viewport_size({'width':390,'height':844})
 print('mobile width',p.evaluate('[document.documentElement.scrollWidth,innerWidth]'))
 br.close()

