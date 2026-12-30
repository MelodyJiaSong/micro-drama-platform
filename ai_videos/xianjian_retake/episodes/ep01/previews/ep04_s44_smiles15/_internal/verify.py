from playwright.sync_api import sync_playwright
from pathlib import Path
import hashlib,json,requests,concurrent.futures
z=Path(__file__).parent
d=json.loads((z.parent/'preview.json').read_bytes())
base='http://127.0.0.1:8766'
with sync_playwright() as rt:
 br=rt.chromium.launch(channel='chrome')
 p=br.new_page(viewport={'width':1520,'height':940});p.set_default_timeout(30000)
 p.goto(base+'/seedance-inputs?scene=xianjian_retake/ep01/s44')
 p.locator('.seed-files').first.wait_for()
 def check():
  p.wait_for_function("()=>document.querySelectorAll('.seed-page img').length===52 && [...document.querySelectorAll('.seed-page img')].every(i=>i.naturalWidth>0) && [...document.querySelectorAll('.seed-page audio')].every(a=>a.duration>0)")
  print(p.locator('main').get_attribute('data-page-lifetime'),p.locator('.seed-page').inner_text()[:170],flush=True)
 check()
 p.screenshot(path=str(z/'screen.jpg'))
 cards=p.locator('.seed-page section')
 for i in range(8):
  panels=cards.nth(i).locator('figure[data-purpose="identity"]')
  assert panels.count()==[6,2,5,2,3,2,2,6][i]
  for a in range(0,panels.count()-1,2):
   left,right=[panels.nth(j).bounding_box() for j in (a,a+1)]
   assert left['y']==right['y'] and left['x']<right['x']
 cards.nth(4).locator('.seed-files').screenshot(path=str(z/'st5.jpg'))
 print('13 pairs aligned')
 for g,txt in zip(d['seedance']['groups'],p.locator('.seed-page pre').all_text_contents(),strict=True):assert txt.encode()==Path(g['promptPath']).read_bytes()
 links=p.locator('.seed-files a[download]').evaluate_all('as=>as.map(a=>a.href)')
 def verify(pair):
  url,ref=pair
  r=requests.get(url,timeout=25)
  assert r.status_code==200 and hashlib.sha256(r.content).hexdigest()==ref['sha256'],url
 with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(verify,zip(links,[r for g in d['seedance']['groups'] for r in g['inputs']],strict=True)))
 print('verified',len(links),flush=True)
 p.get_by_role('button',name='ST8',exact=True).click()
 p.locator('#seed-7 h2').wait_for()
 p.get_by_role('button',name='返回首页').click()
 p.get_by_role('button',name='Seedance 输入',exact=True).click()
 check()
 assert p.locator('.seed-page video').count()==0
 p.goto(base+'/video-review/scenes/xianjian_retake/ep01/s44#inputs')
 print('legacy',p.locator('.shot-inputs').count())
 br.close()

