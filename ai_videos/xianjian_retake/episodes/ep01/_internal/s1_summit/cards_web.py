from setup import *
url='http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake'
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome')
 page=b.new_page(viewport={'width':1422,'height':900});page.set_default_timeout(12000)
 for suffix,needle in [('&deck=dreamland&id=drealm','瀑布洞口'),('&deck=locals&id=c34','已选 A'),('&deck=cast&id=c1','已选 B')]:
  page.goto(url+suffix,wait_until='domcontentloaded')
  page.wait_for_function('(word)=>document.body.innerText.includes(word)',arg=needle)
  if 'drealm'in suffix:
   for label in ['崖边起飞','穿越峡谷','瀑布洞口','岩洞急弯']:
    page.get_by_role('button',name=label,exact=True).last.click()
    page.wait_for_function('(word)=>Array.from(document.querySelectorAll("img")).some(i=>i.alt===word&&i.naturalWidth>0)',arg=label)
  print(suffix,needle,'ok',flush=True)
 b.close()

