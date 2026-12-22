from setup import *
b=read('browser.py').replace("linger4","linger5").replace("'base37.png','base39.png'","'base43.png','base45.png','base48.png'").replace("41,46","51,57").replace("'article'","'article:visible'").replace("'.frame'","'.frame:visible'").replace('ZL42','ZL52').replace("'figcaption button'","'article:visible figcaption button'").replace("figcaption button{display:none}", "figcaption button,.comparebase{display:none}")
b=b[:b.index("  pg.locator('#scenes button')")]+"""
  for j,k in enumerate([43,45,48,60],1):
   pg.locator('#scenes button').nth(j).click()
   assert pg.locator('article:visible').count()==4
   assert pg.evaluate("()=>document.documentElement.scrollWidth<=window.innerWidth")
   if k!=60:
    for h in range(3):
     pg.locator('article:visible .comparebase').nth(h).click()
     pg.evaluate("()=>Promise.all([...document.querySelectorAll('#stage img')].map(i=>i.decode()))")
     assert pg.locator('#stage img').nth(0).get_attribute('src')==f'base{k}.png'
     assert pg.locator('#stage img').nth(1).get_attribute('src')==f'ZL{51+(j-1)*3+h}.png'
     assert pg.locator('dialog').evaluate("(d)=>d.scrollWidth<=d.clientWidth+2")
     if j==1 and h==0:pg.screenshot(path=str(work/f'twins{wid}.jpg'))
     pg.locator('#close').click()
   else:
    pg.screenshot(path=str(work/f'mixed{wid}.jpg'),full_page=True)
    assert pg.locator('article:visible img').last.get_attribute('src')=='ZL60.png'
  pg.locator('#scenes button').first.click()
  assert pg.locator('article:visible').count()==10
"""+b[b.index('  pg.close()'):]
b=b.replace(" pg.goto(url+'?pair=", """ for k in [43,45,48,60]:
  pg.goto(url+f'?base={k}')
  assert pg.locator('article:visible').count()==4
 pg.goto(url+'?pair=""")
write('browser.py',b)

