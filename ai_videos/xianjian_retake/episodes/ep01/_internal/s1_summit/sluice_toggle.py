from sluice_views import *
from urllib.parse import unquote
def test():
 base='http://127.0.0.1:8766'
 url=base+'/episode-preview?path='+rel(reel)+'&audio=1'
 report={}
 cfg=read(reel/'audio_preview.json')
 with sync_playwright()as play:
  browser=play.chromium.launch(channel='chrome')
  pg=browser.new_page(viewport={'width':1424,'height':908})
  pg.set_default_timeout(25000)
  errors=[]
  pg.on('pageerror',lambda e:errors.append(str(e)[:260]))
  pg.goto(url,wait_until='domcontentloaded')
  pg.wait_for_function('()=>document.querySelector(".sr-stage audio")?.duration>130')
  def switch(on):
   pg.locator('.sr-views').get_by_role('button',name='模型参考'if on else '故事板',exact=True).click()
   if on:pg.wait_for_function('()=>[...document.querySelectorAll(".sr-reference-grid img")].length>0&&[...document.querySelectorAll(".sr-reference-grid img")].every(i=>i.naturalWidth)')
   else:pg.wait_for_function('()=>document.querySelector(".sr-picture img")?.naturalWidth>0')
  audio=pg.locator('.sr-stage audio')
  audio.evaluate('async el=>{el.muted=true;el.currentTime=11.8;await el.play()}')
  switch(True);now=audio.evaluate('el=>[el.currentTime,el.paused]')
  assert not now[1] and now[0]>11.7
  switch(False);then=audio.evaluate('el=>{const val=[el.currentTime,el.paused];el.pause();return val}')
  assert not then[1] and then[0]>=now[0]
  print('live',now,then,flush=True)
  switch(True)
  checked=0
  for item in cfg['items']:
   at=item['t']+.17;audio.evaluate('(e,t)=>e.currentTime=t',at)
   pg.wait_for_function('(s)=>document.querySelector(".sr-current")?.textContent===s',arg=item['title'])
   for i,l in enumerate(item['referencePacks']):
    pg.locator('.sr-pack-row button').nth(i).click()
    pg.wait_for_function('(n)=>{let a=Array.from(document.querySelectorAll(".sr-reference-grid img"));return a.length===n && a.every(i=>i.complete&&i.naturalWidth)}',arg=len(l['images']))
    got=pg.locator('.sr-reference-grid img').evaluate_all('els=>els.map(i=>decodeURIComponent(i.src))')
    assert all(r['path'] in p for r,p in zip(l['images'],got)),(got,l)
    checked+=len(got)
    if item['shot']=='st24'and i==0:
     pg.locator('.sr-stage').screenshot(path=str(delta/'refs_web.png'))
     pg.locator('.sr-reference-grid button').first.click()
     assert pg.locator('.sr-reference-grid img').count()==1
     pg.locator('.sr-reference-grid button').first.click()
  print('refs',checked,flush=True)
  pg.goto(url+'&view=references&shot=st25&scene=s1',wait_until='domcontentloaded')
  pg.wait_for_function('()=>document.querySelector(".sr-reference-grid img")?.naturalWidth>0&&document.querySelector(".sr-stage audio")?.currentTime>28')
  assert pg.locator('.sr-views button').last.get_attribute('aria-pressed')=='true'
  switch(False)
  pg.wait_for_function('()=>decodeURIComponent(document.querySelector(".sr-picture img").src).includes("board_25")')
  pg.goto(base+'/drama?drama=ai_videos/xianjian_retake&deck=board&scene=s1&shot=st24',wait_until='domcontentloaded')
  pg.wait_for_function('()=>document.querySelector(".sr-stage audio")?.duration>130')
  switch(True)
  for shot in ['st24','st25','st6','st19','st21']:
   t=next(x for x in cfg['items']if x['shot']==shot)['t']
   audio.evaluate('(el,t)=>el.currentTime=t',t+.13)
   pg.wait_for_function('(s)=>document.querySelector(".sr-current").textContent.includes(s+" ")',arg=shot)
  pg.set_viewport_size({'width':420,'height':780})
  pg.wait_for_timeout(450);pg.locator('.sr-stage').screenshot(path=str(delta/'small.png'))
  report=dict(images=checked,shots=len(cfg['items']),errors=errors,clock=[now,then],url=url)
  print(report,flush=True)
  save(delta/'toggle.json',report)
  assert not errors
  browser.close()
if __name__=='__main__':test()

