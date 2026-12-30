from base import *
from playwright.sync_api import sync_playwright
links=read(Z/'links.json')
out={}
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 for key,path in [('compare',P2),('insert',C2)]:
  if key not in links:continue
  p=b.new_page(viewport={'width':1450,'height':910});issues=[]
  p.set_default_timeout(45000)
  p.on('pageerror',lambda e:issues.append(str(e)[:100]))
  p.on('response',lambda r:issues.append([r.status,r.url[-120:]]) if r.status>=400 and r.status!=416 and 'filming.json' not in r.url else None)
  doc=read(path/'preview.json')
  assert p.goto(links[key],wait_until='domcontentloaded').ok
  v=p.locator('.ep-player video').first;v.wait_for(state='attached')
  p.wait_for_timeout(1200)
  print(key, p.locator('.ep-seg').count(),p.locator('body').inner_text()[:170],flush=True)
  assert p.locator('.ep-seg').count()==len(doc['items'])
  st=v.evaluate('v=>[v.currentTime,v.duration,v.videoWidth,v.videoHeight]')
  if not st[1]:p.wait_for_timeout(2200);st=v.evaluate('v=>[v.currentTime,v.duration,v.videoWidth,v.videoHeight]')
  print(st,flush=True)
  assert st[2:]==[1280,720] and abs(st[1]-doc['duration'])<.06
  if key=='insert':assert abs(st[0]-doc['items'][16]['t'])<2
  v.evaluate('async v=>{v.muted=true;await v.play()}')
  p.wait_for_timeout(4300 if key=='insert' else 1550)
  p.screenshot(path=str(Z/(key+'.png')))
  a=v.evaluate('v=>v.currentTime')
  assert a-st[0]>1 and not v.evaluate('v=>v.paused')
  p.get_by_role('button',name='Seedance 镜头与参考',exact=True).click()
  p.wait_for_timeout(230)
  sel=p.locator('.sd-select select').first;sel.wait_for(state='attached')
  v=p.locator('.ep-player video').first
  bb=v.evaluate('v=>[v.currentTime,v.paused]')
  print('toggle',key,a,bb,sel.input_value(),flush=True)
  assert not bb[1] and -.1<bb[0]-a<2
  v.evaluate('v=>v.pause()')
  for m,g in enumerate(doc['seedance']['groups']):
   if key=='insert' and m not in [7,8,9]:continue
   sel.select_option(g['id'])
   p.wait_for_timeout(370)
   shown='\n'.join(p.locator('.sd-text p').all_text_contents())
   assert shown==Path(g['promptPath']).read_text('utf8'),(g['id'],shown[:76])
   assert p.locator('.sd-files button').count()==len(g['inputs'])
   assert all(sha(f['path'])==f['sha256'] for f in g['inputs'])
   if g['id'].startswith('M020'):
    assert '这荷叶自己会动！' in shown and '我没动' not in shown
    p.wait_for_timeout(450)
    print(g['id'],len(g['inputs']),v.evaluate('v=>v.currentTime'),flush=True)
  if key=='compare':v.evaluate('v=>{v.currentTime=0;return v.play()}');p.wait_for_timeout(12600);assert v.evaluate('v=>v.ended')
  print(issues[:4],flush=True)
  out[key]=dict(sha=doc['sha256'],streams=st,mode=[a,bb],issues=issues,shots=len(doc['items']))
  p.close()
 b.close()
write(Z/'browser.json',out)