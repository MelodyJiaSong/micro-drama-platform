from pathlib import Path
from playwright.sync_api import sync_playwright
import time,sys
p=Path(__file__).resolve().parent/'web'
with sync_playwright() as rt:
 b=rt.chromium.launch(channel='chrome',headless=True)
 t=b.new_page(viewport={'width':1520,'height':956},device_scale_factor=1)
 t.on('console',lambda m:print(m.type,m.text[:170],flush=True)if m.type in ('error','warning') else None)
 t.on('pageerror',lambda e:print('JS ERROR',str(e)[:120],flush=True))
 t.on('response',lambda r:print('HTTP',r.status,r.url[:136],flush=True)if '/api/'in r.url and '/api/media?' not in r.url or r.status>=400 else None)
 t.on('requestfailed',lambda r:print('REJECT',r.failure,r.url[:120],flush=True) if 'blob'not in r.url else None)
 t.goto(f'http://127.0.0.1:{sys.argv[1]}/drama?drama=ai_videos%2Fxianjian_retake&deck=sets&id=bed&instance=yuhang',wait_until='domcontentloaded',timeout=60000)
 try:t.locator('.engine-review').first.wait_for(timeout=25000)
 except:pass
 print(t.url,t.locator('body').inner_text()[-460:],flush=True)
 t.screenshot(path=p/('issue'+sys.argv[1]+'.jpg'),type='jpeg',quality=92,timeout=20000)
 b.close()
