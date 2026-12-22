from publish import *
from playwright.sync_api import sync_playwright
t=(work/'gallery.html').read_text(encoding='utf8').replace('DATA',json.dumps({k:v[0]for k,v in options.items() if k.startswith('A')},ensure_ascii=False))
t=t.replace('六个角度与六种表情，搭配第七轮正面原照。','六个角度，正中为第七轮 ZL75 原照。').replace('ZL75.png',base.as_uri())
(work/'pre.html').write_text(t,encoding='utf8')
with sync_playwright() as pl:
 b=pl.chromium.launch(channel='chrome',headless=True)
 pg=b.new_page(viewport=dict(width=1900,height=760),device_scale_factor=2)
 pg.goto((work/'pre.html').as_uri());pg.evaluate("()=>Promise.all([...document.images].map(i=>i.decode()))")
 pg.add_style_tag(content='aside,.controls,footer,header p,figure button,#faceSet{display:none} header{padding:14px 0;border:0}h1{font-size:34px}main{padding:10px 26px 22px}.heading{margin-top:2px}figcaption{margin-top:4px;font-size:16px}')
 pg.locator('main').screenshot(path=str(pub/'turn.jpg'),quality=97)
 b.close()
import requests
assert hashlib.sha256(requests.get('http://127.0.0.1:8779/linger8/turn.jpg').content).hexdigest()==sha(pub/'turn.jpg')
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',pub/'turn.jpg','-vf','scale=1180:-2',work/'turn.jpg'],check=True)
