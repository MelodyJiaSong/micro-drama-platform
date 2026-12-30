from common112 import *
from playwright.sync_api import sync_playwright
import base64
geo=read(W/'geometry.json')
maps=W/'maps';maps.mkdir(exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page()
 p.set_content('<meta charset="UTF-8"><canvas width="1920" height="1080"></canvas>')
 p.add_script_tag(content=rd(W/'atlas.js'))
 for i in range(-1,len(geo['steps'])):
  dest=maps/('atlas.jpg'if i<0 else f'{i+1:02}.jpg')
  dest.write_bytes(base64.b64decode(p.evaluate('([d,k])=>draw(d,k)',[geo,i])))
 b.close()
print(len(geo['steps']))
