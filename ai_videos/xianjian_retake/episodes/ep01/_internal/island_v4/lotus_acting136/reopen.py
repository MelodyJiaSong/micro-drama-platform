from inventory import *
import shutil,os
qc=u/'qc';ep=qc/'ep03_136'
prior=read(qc/'runs.json')
assert not (qc/'incomplete_context.json').exists()
write(qc/'incomplete_context.json',prior)
target={}
for stage in ['cut','episode']:
 sp.run([sys.executable,'tools/review_run.py','new',str(ep),'--runner','codex','--stage',stage,'--title','仙剑 EP03 荷叶阵 · 试剪 136','--author','剪辑主会话','--known','仅审本段现有影片。影视素材按整片时间投影，未新做语音识别。不要把无证据的项目标为已通过。','--no-materials'],check=True)
 run=next(x for x in (qc/'_internal/reviews').glob('*_'+stage+'_r1') if x.as_posix()!=prior[stage])
 old=Path(prior[stage]);assert not list((old/'reports').glob('*.md'))
 for f in (old/'materials').rglob('*'):
  if f.is_file():
   g=run/f.relative_to(old);g.parent.mkdir(parents=True,exist_ok=True)
   if not g.exists():shutil.copyfile(f,g)
   assert sha(g)==sha(f)
 target[stage]=run.as_posix()
 c=read(run/'checklist.json');print(stage,c['scenes'],[(x['id'],list(x['slots']))for x in c['items']])
write(qc/'runs.json',target)

sp.run([sys.executable,str(u/'context.py')],check=True)
sys.path.insert(0,str(Path('tools').resolve()))
import review_run
for r in target.values():assert not review_run.stale_files(review_run.load(Path(r)))
print('new review fingerprint includes original character and story extracts',flush=True)