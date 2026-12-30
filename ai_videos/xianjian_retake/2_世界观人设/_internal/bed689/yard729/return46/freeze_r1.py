from basis import *
z=rd(e/'proof.json')
out={}
for f in [b/'inspection/court_yuhang/yard.jpg',b/'inspection/court_yuhang/yard.json',e/'m43_snapshot.md',e/'proof.json',e/'inspect.log',e/'report_r1.md',e/'grid.txt',e/'yuhang.json',e/'yuhang_after.json']:
    out[str(f)]=sha(f)
m=rd(b/'inspection/court_yuhang/yard.json')
assert m['project']==z['states'][0]['sha256'] and m['image']==sha(b/'inspection/court_yuhang/yard.jpg')
photos=rd(b/'photo729.json')
for p in rd(b/'selection.json')['inn']:
    assert any(q['path']==p and q['sha256']==sha(d/p)for q in photos)
for row in z['states']:
    assert sha(b/('yuhang_689.blend' if row==z['states'][0]else 'yuhang_after_689.blend'))==row['sha256']
print('verified',len(z['states'][0]['snap']['objects']),sha(e/'report_r1.md'))
(e/'frozen_r1.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')

