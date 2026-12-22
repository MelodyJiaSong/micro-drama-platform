from sheet import *
from urllib.parse import quote
home='http://127.0.0.1:8766'
url=home+'/drama?drama=ai_videos/xianjian_retake'
def check(pg,fem,final=True):
 code='c34'if fem else'c1'
 prefix='&deck=locals&id=c34' if fem else '&deck=cast&id=c1'
 pg.goto(url+prefix,wait_until='domcontentloaded')
 pg.set_default_timeout(9000)
 pg.wait_for_timeout(1450)
 try:pg.locator('.pc-studies').wait_for()
 except:
  print(pg.locator('body').inner_text()[-440:]);raise
 detail=pg.locator('.pc-studies')
 detail.scroll_into_view_if_needed()
 pics=pg.locator('.pc-study-grid img')
 def loaded():
  pg.wait_for_function('()=>document.querySelector(".pc-study-grid img")&&[...document.querySelectorAll(".pc-study-grid img")].every(i=>i.complete&&i.naturalWidth>0)')
 loaded()
 print(code,detail.inner_text()[:205])
 detail.screenshot(path=str(Path(os.environ["TEMP"])/(code+'_web.jpg')),type='jpeg',quality=89)
 pg.locator('.pc-study-grid button').first.click()
 pg.wait_for_function('()=>document.querySelector("dialog[open].pc-dialog img")?.naturalWidth>0')
 pg.locator('.pc-dialog button').click()
 movie=pg.locator('.pc-actor video').first
 current=movie.evaluate('(v)=>{v.muted=true;v.play();return v.src}')
 pg.wait_for_function('()=>document.querySelector(".pc-actor video")?.currentTime>0')
 span=movie.evaluate('(v)=>{v.pause();return v.duration}')
 print('movie',current[-55:],span)
 if fem:assert 'ZL10_turntable.mp4'in current and abs(span-7)<0.15
 if not final:return
 tabs=pg.locator('.pc-studies button[aria-pressed]')
 assert tabs.count()==9
 allimages=[]
 for tab in tabs.all():
  tab.click()
  pg.wait_for_timeout(80)
  print(pg.url,pg.locator('.pc-studies').count(),pg.locator('body').inner_text()[-85:])
  loaded()
  print(repr(tab.text_content()),pics.count(),tab.get_attribute('aria-pressed'))
  assert pics.count()==(4 if not fem and tab.text_content()=='原照与三版'else 3)
  assert all(x.get_attribute('alt')for x in pics.all())
  allimages+=pics.evaluate_all('els=>els.map(i=>i.src)')
 pg.set_viewport_size({'width':390,'height':844})
 tabs.first.click()
 loaded()
 print('mobile',detail.evaluate('e=>[e.scrollWidth,e.clientWidth,document.documentElement.scrollWidth]'))
 assert detail.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
 pg.set_viewport_size({'width':1410,'height':910})
 z=work/'compare/ZL10_ABC.zip' if fem else eye/'X48_ABC.zip'
 r=pg.request.get(home+'/api/media?path='+quote(rel(z)),headers={'Range':'bytes=0-15'})
 print('zip',r.status,r.body()[:4])
 save(Path(os.environ['TEMP'])/(code+'_browser.json'),dict(time=ts(),url=url+prefix,movie=current,seconds=span,images=allimages,zipStatus=r.status,zipOK=r.body()[:2]==b'PK',source=sha(cc)))
if __name__=='__main__':
 with sync_playwright()as pw:
  br=pw.chromium.launch(channel='chrome')
  pg=br.new_page(viewport={'width':1410,'height':910})
  pg.on('framenavigated',lambda fr: print('navigate',fr.url[:130]))
  pg.on('pageerror',lambda err:print('error',str(err)[:140]))
  pg.on('response',lambda r: print(r.status,r.url[-98:]) if r.status>=400 and 'api/media'in r.url else None)
  if 'zhao' not in sys.argv:check(pg,False)
  if 'li'not in sys.argv:check(pg,True,'first'not in sys.argv)
  br.close()

