from base import *
navpath=D/'2_世界观人设/_internal/review_navigation.json'
src=navpath.read_bytes()
nav=json.loads(src)
snap=Z/'navigation_original.json'
if not snap.exists():snap.write_bytes(src)
links=read(Z/'links.json')
audit=read(Z/'browser.json')
loc=next(i for i,s in enumerate(nav['sceneCuts'])if s['path']==C.as_posix())
for key,d,id,title in [('compare',P2,'s34-v132','第 3 集 · S34 ST17 · 三版试拍'),('insert',C2,'s33-s38-v132','第 3 集 · 荷叶水阵 · 褐叶穿柱')]:
 if key not in links:continue
 assert audit[key]['sha']==read(d/'preview.json')['sha256']
 if any(v['path']==d.as_posix()for v in nav['sceneCuts']):continue
 assert not any(v['id']==id for v in nav['sceneCuts'])
 nav['sceneCuts'].insert(loc,dict(id=id,part='ep03',title=title,path=d.as_posix()))
assert navpath.read_bytes()==src
if json.loads(src)!=nav:
 tmp=navpath.with_suffix('.132.new');tmp.write_bytes((json.dumps(nav,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
 assert read(tmp)==nav and src==navpath.read_bytes()
 tmp.replace(navpath)
print([item['path'] for item in read(navpath)['sceneCuts'] if 'lotus_'in item['path']][:4])