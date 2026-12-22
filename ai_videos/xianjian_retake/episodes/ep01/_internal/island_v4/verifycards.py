from scout import *
from playwright.sync_api import sync_playwright
with sync_playwright()as pw:
 br=pw.chromium.launch(channel='chrome',headless=True)
 pg=br.new_page(viewport={'width':1460,'height':940})
 pg.set_default_timeout(16500)
 err=[];pg.on('pageerror',lambda m:err.append(str(m)[:150]))
 for deck,key,txt in [('islefoes','leafimp','伏低扑咬'),('islefoes','leafspirit','卷藤横扫'),('sets','sickbed','门口看床'),('moon','courtyard','正桥'),('props','knife','长身佩刀')]:
  pg.goto('http://127.0.0.1:8766/drama?drama='+rel(D)+'&deck='+deck+'&id='+key,wait_until='domcontentloaded')
  try:
   pg.get_by_text(txt,exact=False).first.wait_for()
   pg.wait_for_timeout(450)
   info=pg.evaluate('()=>Array.from(document.images).filter(x=>x.getBoundingClientRect().width>90).map(x=>x.naturalWidth)')
   print(key,info[:13],flush=True)
  except Exception as e:print(key,str(e)[:108])
  pg.screenshot(path=str(I/('ui_'+key+'.jpg')),type='jpeg')
 print('errors',err)
 br.close()
