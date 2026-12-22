from casting import *
prev=cast/'v5/_internal'
def write(name,src):
 (base/name).write_text(src,encoding='utf8',newline='\n')
def last(name):return (prev/name).read_text(encoding='utf8')
write('proof.py',last('proof.py').replace("'v5' not in s","'v6' not in s"))
src=last('publish.py').replace('X36','X46').replace('X45','X55').replace('新试镜','阳光试镜').replace('range(36,46)','range(46,56)').replace('v4/index.json','v5/_internal/index.json').replace("idx['edition']='v5'","idx['edition']='v6'").replace("f=previous.parent/","f=previous.parents[1]/").replace('余杭客栈试装 · 宽肩收腰，旧版 X28 仍在试片定妆中','阳光少年 · 看眉眼、笑意和肩腰比例 · 试片沿用 X28').replace('上轮李大娘试镜照','李大娘往期试镜照')
src=src[:src.index(" assert read(cast/'index.json')")]+""" index=cast/'index.json'
 view=read(index)
 assert view in (prior,idx)
 assert set(p['sha256']for p in ledger.values()).isdisjoint(o['sha256']for o in prior['roles'][0]['options'])
 assert len(set(p['request_id']for p in ledger.values()))==10
 h=sha(nav)
 n=read(nav)
 link=dict(scene='G001',character='c1_李逍遥',label=label)
 old=dict(scene='G001',character='c1_李逍遥',label='李逍遥 · 新试镜 X36–X45')
 assert n['casting'].get('c1') in (old,link)
 page=outfit.with_suffix('.md')
 orig=page.read_bytes()
 text=orig.decode('utf8')
 oldline='[第五轮选角 · X36–X45]('+gallery+')　这一轮比较眉眼、脸型与肩腰比例，X28 继续用于现有试片。'
 prevsheet=read(previous.parent/'webcheck.json')['archive'].replace('.zip','.jpg')
 newline='[第六轮选角 · X46–X55]('+gallery+') · [第五轮合照 · X36–X45]('+prevsheet+')　这一轮看阳光自然的笑容和挺拔的身形，现有试片沿用 X28。'
 assert oldline in text or newline in text
 assert sha(nav)==h and read(index)==view and page.read_bytes()==orig
 if view!=idx:save(index,idx)
 if n['casting']['c1']!=link:
  n['casting']['c1']=link
  assert sha(nav)==h
  save(nav,n)
 if oldline in text:
  assert page.read_bytes()==orig
  tmp=page.with_suffix('.x6.tmp')
  tmp.write_bytes(text.replace(oldline,newline,1).encode('utf8'));tmp.replace(page)
 print(gallery,flush=True)
if __name__=='__main__':publish()
"""
write('publish.py',src)
web=last('web.py').replace('X36','X46').replace('X45','X55').replace('str(i+36)','str(i+46)')
web=web.replace("  save(base/'webcheck.json'", """  sheet=download[:-3]+'jpg'
  with urlopen(sheet,timeout=15)as r:
   assert hashlib.sha256(r.read()).hexdigest()==sha(dest/'X46-X55.jpg')
  print(sheet)
  save(base/'webcheck.json'""")
web=web.replace('archive=download,pair=', 'archive=download,sheet=sheet,pair=')
write('web.py',web)

