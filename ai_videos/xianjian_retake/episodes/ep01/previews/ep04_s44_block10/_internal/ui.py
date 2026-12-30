from pathlib import Path
import json,sys
from playwright.sync_api import sync_playwright
b=Path(__file__).relative_to(Path.cwd()).parent;a=b.parent;e=b.parents[2]
d=json.loads((a/'preview.json').read_bytes())
base='http://127.0.0.1:8766'
urls=['/video-review/scenes/xianjian_retake/ep01/s44','/episode-preview?path='+e.as_posix()+'&view=shots&scene=s44&part=ep04&edition=blocking10','/episode-preview?path='+a.as_posix()+'&v='+d['editVersion']]
if __name__=='__main__':
 with sync_playwright() as rt:
  br=rt.chromium.launch(channel='chrome');p=br.new_page(viewport={'width':1480,'height':900})
  p.on('pageerror',lambda er:print('ERROR',str(er)[:150]))
  for k in [0,1,2]:
   print(p.goto(base+urls[k]).status)
   p.wait_for_timeout(1600)
   print(p.locator('body').inner_text()[-430:]);print(p.locator('video').count(),p.locator('audio').count(),p.locator('summary').all_text_contents()[:8])
   p.screenshot(path=str(b/f'web{k}.jpg'))
  br.close()
