from pathlib import Path
w=Path(__file__).resolve().parent
s=(w/'browser.py').read_text('utf-8-sig')
s=s[:s.index(' assert len(blends)')].replace("  link=box.locator('a[download]').get_attribute('href')","  assert box.locator('a[download]').count()==0;link=info['projects'][site]['blender'].get('path')").replace("if site.startswith('yuhang'):blends.add(link)","if site=='yuhang':blends.add(link)")
s+="""
 assert len(blends)==1
 links=set()
 for site in ['yuhang','yuhang_after']:
  url=base+'/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=yuhang&instance='+site
  p.goto(url)
  a=p.locator('a[download$=".blend"]');a.wait_for()
  link=a.get_attribute('href')
  assert hashlib.sha256(p.request.get(base+link).body()).hexdigest() in link
  links.add(link)
  print('verified',url,flush=True)
 assert len(links)==2
 b.close()
"""
exec(s)
