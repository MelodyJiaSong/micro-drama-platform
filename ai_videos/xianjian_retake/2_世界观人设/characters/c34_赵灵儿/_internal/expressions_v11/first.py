from publish import *
from playwright.sync_api import sync_playwright
import requests
pub.mkdir(exist_ok=True,parents=True)
html=(work/'gallery.html').read_text(encoding='utf8').replace('DATA',json.dumps(options,ensure_ascii=False))
html=html.replace("nums.forEach((i,j)=>{","nums.forEach((i,j)=>{if(i===75||i===80)return;").replace('filter(0);refresh();','refresh();').replace('五种鼻形设计，各搭配两种唇形。','首批八张试妆。')
(work/'first.html').write_text(html,encoding='utf8')
with sync_playwright()as pl:
 b=pl.chromium.launch(channel='chrome',headless=True)
 pg=b.new_page(viewport=dict(width=1600,height=1280),device_scale_factor=1.35)
 pg.goto((work/'first.html').as_uri())
 pg.evaluate("()=>Promise.all([...document.images].map(i=>i.decode()))")
 pg.add_style_tag(content='aside,.toolbar,footer,header p{display:none}header{padding:10px 0;border:0}main{padding:10px 24px 25px}#grid{grid-template-columns:repeat(4,minmax(0,1fr))}.note{display:inline;margin-left:12px;font-size:15px}')
 for n in ('early','close'):
  pg.locator('main').screenshot(path=str(pub/f'{n}.jpg'),quality=96)
  pg.evaluate("()=>zoom(true)")
  assert hashlib.sha256(requests.get('http://127.0.0.1:8779/linger7/'+n+'.jpg').content).hexdigest()==sha(pub/f'{n}.jpg')
  subprocess.run(['ffmpeg','-v','error','-y','-i',pub/f'{n}.jpg','-vf','scale=900:-2',work/f'{n}.jpg'],check=True)
 b.close()
