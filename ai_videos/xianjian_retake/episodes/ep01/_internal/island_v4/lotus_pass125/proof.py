from core import *
src=(D/'0_research/game_capture/_internal/fidelity').resolve()
sys.path.insert(0,str(src))
import report as r
orig=r.WORK
r.WORK=src/'lotus125';r.WORK.mkdir(exist_ok=True)
r.ARCHIVE=r.ROOT/'.audit/adhoc_agents/2026-12-25/lotus125c'
r.PREVIEW=U.resolve();r.LAYOUT=H.resolve()
put(orig/'raw.json',r.WORK/'raw.json')
notes=read(orig/'notes.json')
updates={
 'signal':('保留','同一座八角台上，只有西北一格反复闪白，另三格灰暗。预演连续 53 帧测到两次亮起，相隔 29 帧。位置图用青色指示这一格。','先由远处一闪吸引他回来。踏实后短暂亮起的金纹是机关反馈，和引路闪光分开。'),
 'float':('改编','预演近景能看清一片褐叶褪灰、缩小、消失，旁边的固定青叶保留。另两片活动叶没有在同一镜头里被逐片拍到。','实机中浮物消隐与柱列显现部分重叠。这里先让观众看清叶片变化，再切水面升柱。'),
 'arrival':('保留','先让载人的褐叶靠近，少年经过一片固定青叶，后脚离开绿叶后双脚才落上石台。','保留两次换支撑，缩短游戏中的等待。'),
 'cause':('保留','整锤碎后仍是水面。最后一脚落在西北那块闪光砖上，金纹闪过后消退，随后石柱露出水面。','保留脚踩在前、通路出现在后的关系。未把落脚的某个像素设定为实机的必要条件。'),
 'bridge':('改编','水线近景先看第一根八棱柱，随后才是整列分隔的白色柱顶。远景里柱身不高，看上去像贴水的踏石。','以低出水的独立石柱替代平板桥。原作的灰白柱列在预演里做成八棱，水下部分未拍到。'),
 'statue':('改编','石身、双脚和底座一起崩散，原地只余碎石。原作接近全部消隐。','保留落地的碎石交代碎裂。再次经过时，已破的石像不能重新站起来。'),
}
for item in notes:
 if item['id'] in updates:
  item['state'],item['screen'],item['decision']=updates[item['id']]
write(r.WORK/'notes.json',notes)
items=[r.GAME/'preview.json',r.PREVIEW/'preview.json',r.WORK/'raw.json',r.LAYOUT/'validation.json',r.LAYOUT/'masters/index.json',r.LAYOUT/'check.json',r.LAYOUT/'sound.json']
items+=list(r.ARCHIVE.glob('prev*.jpg'))+list(r.ARCHIVE.glob('*.txt'))+list(r.ARCHIVE.glob('*.jsonl'))
for name,d in read(orig/'review-lock.json').items():
 if '/lotus123/frame' in name or name.endswith('/lotus123/original.txt'):
  assert sha(Path(name))==d
  items.append(r.ROOT/name)
for g in read(r.PREVIEW/'preview.json')['seedance']['groups']:
 for f in [*g['inputs'],dict(path=g['promptPath'],sha256=g['promptSha256'])]:
  assert sha(Path(f['path']))==f['sha256'];items.append(r.ROOT/f['path'])
write(r.WORK/'review-lock.json',{r.rel(p):sha(p)for p in items})
d=r.build()
target=r.WORK/'report.json'
print(d['signal']['measured'],d['alerts'],d['frames'],len(d['evidence']))
assert d['alerts']==[]
write(target,d)
raw=r.NAV.read_bytes();nav=json.loads(raw)
entry=dict(id='lotus125',title='荷叶水阵 · 125 原作对照',path=r.rel(target),digest=sha(target))
nav['fidelity']=[entry]+[e for e in nav['fidelity']if e['id']!=entry['id']]
tmp=r.NAV.with_suffix('.nav125')
tmp.write_bytes((json.dumps(nav,ensure_ascii=False,indent=2)+'\n').encode())
assert r.NAV.read_bytes()==raw
tmp.replace(r.NAV)
