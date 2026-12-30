from airmedia import *
from playwright.sync_api import sync_playwright
with sync_playwright()as pw:
 br=pw.chromium.launch(channel='chrome',headless=True)
 page=br.new_page(viewport={'width':1580,'height':940});page.set_default_timeout(30000)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)[:226]))
 for sid,st in [(38,11),(33,3)]:
  page.goto(f'http://localhost:8766/drama?drama=ai_videos/xianjian_retake&deck=board&scene=s{sid}&shot=st{st}',wait_until='domcontentloaded')
  page.wait_for_selector('.dr-shot[aria-current=step]')
  page.wait_for_function("([a,b])=>document.querySelector('.dr-shot[aria-current=step]')?.getAttribute('aria-label')?.includes('第 '+a+' 场 st'+b+' ')",arg=[sid,st])
  res=page.locator('.dr-rail .dr-shot').evaluate_all("""els=>els.map(x=>[x.disabled,decodeURIComponent(x.querySelector('img')?.src||'')])""")
  print(len(res),sum(x[0]for x in res),sum('ep03_leaf_wind' in x[1]for x in res),sum('ep03_spring_ly45'in x[1]for x in res),flush=True)
  assert len(res)==424 and not any(x[0]for x in res)
  assert sum('ep03_spring_ly45'in x[1]for x in res)==64 and sum('ep03_leaf_wind'in x[1]for x in res)==26
  print(page.locator('.dr-shot[aria-current=step]').get_attribute('aria-label'),flush=True)
  which="ep03_spring_ly45" if sid==38 else "ep03_leaf_wind"
  page.wait_for_function("which=>Array.from(document.querySelectorAll('.sr-picture img')).some(x=>decodeURIComponent(x.src).includes(which)&&x.naturalWidth>0)",arg=which,timeout=17000)
  print('image',page.locator('.sr-picture img').first.evaluate("x=>decodeURIComponent(x.src)"),flush=True)
  page.screenshot(path=str(W/f'loaded{sid}.jpg'),type='jpeg',quality=72)
  if sid==38:
   print(page.locator('.dr-left button').evaluate_all("e=>e.slice(0,12).map(x=>x.innerText.slice(0,20))"),flush=True)
   ref=page.locator('.dr-left button').filter(has_text='模型参考').first
   if ref.count():
    ref.click()
    page.wait_for_function("()=>Array.from(document.querySelectorAll('.dr-left img')).some(x=>decodeURIComponent(x.src).includes('LY45.png')&&x.naturalWidth>0)")
    print('LY45 reference decoded',flush=True)
  page.screenshot(path=str(W/f'screenboard{sid}.jpg'),type='jpeg',quality=70)
 print(errors);assert not errors
 br.close()
