from ovalstory import *
d=rd(U/'selection.json')
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport=dict(width=1460,height=996))
 p.set_default_timeout(14500)
 p.goto('http://127.0.0.1:8766'+d['main'],wait_until='domcontentloaded')
 try:
  p.locator('[role=treeitem]').filter(has=p.get_by_text(title,exact=True)).last.click()
  p.locator('.ep-player audio').first.wait_for(state='attached')
  z=p.locator('.ep-timeline button');print(z.count(),flush=True)
  assert z.count()==16
  p.wait_for_function("()=>document.querySelector('.ep-player audio')?.readyState>=2")
  for n,m in enumerate(rd(U/'index.json')):
   z.nth(n).evaluate('x=>x.click()');p.locator('.ep-player audio').evaluate('e=>e.pause()')
   p.wait_for_function("f=>[...document.querySelectorAll('.ep-player img')].some(x=>x.naturalWidth===1280 && decodeURIComponent(x.currentSrc).includes(f))",arg=m['image'])
   if n==3:p.screenshot(path=str(U/'live.jpg'))
  p.get_by_role('button',name='模型参考',exact=True).first.click()
  for r in d['candidates']:
   z.nth(int(r['id'][1:])-1).evaluate('e=>e.click()')
   p.wait_for_function("f=>[...document.querySelectorAll('.sr-reference img')].some(x=>x.naturalWidth===1280 && decodeURIComponent(x.currentSrc).includes(f))",arg=r['src'])
  wr(U/'tested.json',dict(images=16,candidates=5,nav=True,board=d['board']));print('16 and 5 ok',flush=True)
 finally:p.screenshot(path=str(U/'latest.jpg'));b.close()
