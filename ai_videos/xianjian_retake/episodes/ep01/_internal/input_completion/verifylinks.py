from code import *
p=Path(__file__).with_name('allhomes.py')
edit(p,('  assert len(s','  assert len(s["survey"]["files"])==3 and all(z["fileState"]=="ready" for z in s["survey"]["files"].values()),k\n  assert len(s'))
p=Path(__file__).with_name('webstage.py')
edit(p,('  assert s.locator(\'.er-tile\')','''  assert s.locator('.er-proof').count()==4
  for im in s.locator('.er-proof img').all():assert im.evaluate('async e=>{await e.decode();return e.naturalWidth>100}')
  s.locator('.er-proof').first.click();assert s.locator('dialog').is_visible();p.keyboard.press('Escape')
  assert s.locator('.er-tile')'''))
