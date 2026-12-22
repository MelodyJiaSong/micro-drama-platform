from common_s import *
from playwright.sync_api import sync_playwright
from urllib.parse import unquote,quote
home='http://127.0.0.1:8766'
results={}
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':1500,'height':915})
 errors=[]
 p.on('pageerror',lambda t:errors.append(str(t)[:120]))
 p.set_default_timeout(17000)
 p.goto(home+'/drama?drama=ai_videos/xianjian_retake&deck=board',wait_until='domcontentloaded')
 p.locator('.dr-shot').first.wait_for()
 print('shots',p.locator('.dr-shot').count(),p.locator('.sb-legend').first.inner_text(),flush=True)
 assert p.locator('.dr-shot').count()==399
 assert p.locator('.dr-shot .sb-thumb-label').count()==399
 test=[]
  # The insert quartet is deliberately outside numerical order.
 q=read(ep/'audio_preview.json')
 seen=[unquote(k) for k in p.locator('.dr-shot img').evaluate_all('a=>a.map(i=>i.src)')]
 assert len(seen)==len(q['items'])
 for src,frame in zip(seen,q['items']):
  assert frame['image'] in src, (src,frame['title'],frame['image'])
 print('399 aligned thumbnails',flush=True)
 for i in [0,2,3,8,25,92,93,398]:
  shot=p.locator('.dr-shot').nth(i)
  shot.click()
  p.wait_for_function("i=>document.querySelectorAll('.dr-shot')[i].getAttribute('aria-current')==='step'",arg=i)
  thumb=shot.locator('img').first
  thumb.scroll_into_view_if_needed()
  p.wait_for_function("i=>document.querySelectorAll('.dr-shot img')[i].naturalWidth>1",arg=i)
  src=unquote(thumb.get_attribute('src'));assert 'blocking_v3' not in src
  refs=[unquote(t)for t in p.locator('.dr-detail .sb-packs img').evaluate_all('imgs=>imgs.map(i=>i.src)')]
  assert all('/资料包/upload/' in t for t in refs)
  if i<93:assert refs
  if i==2:
   print('layout',p.get_by_text('白模 · 空间备选，未上传').count())
   p.screenshot(path=str(work/'board.jpg'))
  test.append([i,len(refs),src[-54:]])
 print(test,flush=True);results['sample']=test
 for key in ['x48_review_s1','x48_review_s1_s6','x48_review_s47']:
  url=home+'/episode-preview?path='+rel(ep/'previews'/key)+'&audio=1'
  p.goto(url,wait_until='domcontentloaded')
  p.wait_for_function("()=>[...document.querySelectorAll('audio,video')].some(a=>a.duration>1)")
  print(key,p.locator('audio,video').evaluate_all('els=>els.map(a=>a.duration)'),p.locator('.ep-timeline button').count(),flush=True)
 z=drama/'2_世界观人设/characters/_internal/casting/G189/v10'
 for img in ['Z75-vs-ZB.jpg','ZB1.png','ZB10.png','Z75-ZB1-ZB10.zip']:
  url=home+'/api/media?path='+quote(rel(z/img))
  response=p.request.get(url,headers={'Range':'bytes=0-15'})
  print(img,response.status,response.headers.get('content-type'),flush=True);assert response.ok
 for k in ['TC-0006','TC-0007']:
  p.goto(home+'/evals/dataset/'+k,wait_until='domcontentloaded')
  p.wait_for_function("()=>[...document.querySelectorAll('img.case-evidence')].filter(i=>i.naturalWidth>0).length===2")
  print(k,p.locator('h1').first.inner_text())
 print('errors',errors,flush=True);assert not errors
 save(work/'verify_pages.json',results)

