from pathlib import Path
p=Path(__file__).parent/'verify.py'
s=p.read_text('utf-8-sig')
s=s.replace(" p.screenshot(path=str(z/'screen.jpg'))",""" p.screenshot(path=str(z/'screen.jpg'))
 cards=p.locator('.seed-page section')
 for i in range(8):
  panels=cards.nth(i).locator('figure[data-purpose="identity"]')
  assert panels.count()==[6,2,4,2,2,2,2,6][i]
  for a in range(0,panels.count(),2):
   left,right=[panels.nth(j).bounding_box() for j in (a,a+1)]
   assert left['y']==right['y'] and left['x']<right['x']
 cards.nth(4).locator('.seed-files').screenshot(path=str(z/'st5.jpg'))
 print('13 pairs aligned')""")
p.write_text(s,'utf8')
