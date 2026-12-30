from inventory import *
import shutil,os
qc=u/'qc';ep=qc/'ep03_138';rep=read(u/'verified.json')
pr=Path(rep['source'])
assert sha(pr)==rep['sha256'] and rep['timeline']==sha(u/'timeline.json')
assert not (ep/'filming.json').exists()
def put(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 if isinstance(data,str):path.write_text(data,encoding='utf8',newline='\n')
 else:write(path,data)
base=dict(source=pr.as_posix(),sha256=sha(pr),fps=24,reviewOnly=True,referenceUse='preview-only',duration=total/24)
S=[];order=[]
for c in cur['chapters']:
 sid=c['id'];shots=[];events=[]
 for r,t in zip(rows,items):
  if t['chapter']!=sid:continue
  n=r['prior'];a,b=r['timeline'];st=t['shot']
  common=dict(sourceKey=r['key'],ordinal=r['index'])
  shots.append(dict(id=st,**common,duration=(b-a)/24,frames=[a,b],cast=[] if n in (37,49,56,60,63)else ['c1'],point=t['title'].split(' · ',2)[-1],action=t['note'],dialogue=dialogue.get(n,''),beats=t['note']))
  events.append(dict(shot=st,**common,in_frame=a,out_frame_exclusive=b,source=pr.as_posix(),replacement=r['revision']!='134B',reason=r['reason']))
 S.append(dict(id=sid,location=c['title'].split(' · ')[-1],time='日外',purpose=c['title'],shots=shots))
 order.append(dict(scene=sid,cut_version=138))
 put(ep/'scenes'/sid/'edit/final/cut_v138.json',dict(**base,scene=sid,events=events))
put(ep/'filming.json',dict(**base,scope='审片投影，使用实际放映顺序。ST9 在 ST12 后。ST28 借用 M046 原景局部，非新拍。对白按原声时间线映射，未另做识别。',scenes=S))
put(ep/'edit/final/cut_v138.json',dict(**base,scenes=order,verification=(u/'verified.json').as_posix()))
sp.run([sys.executable,str(u/'context.py')],check=True)
target={}
for stage in ['cut','episode']:
 sp.run([sys.executable,'tools/review_run.py','new',str(ep),'--runner','codex','--stage',stage,'--title','仙剑 EP03 荷叶阵 · 试剪 138','--author','剪辑主会话','--known','仅审本段现有影片。影视素材按整片时间投影，未新做语音识别。不要把无证据的项目标为已通过。','--no-materials'],check=True)
 run=next((qc/'_internal/reviews').glob('*_'+stage+'_r1'))
 target[stage]=run.as_posix()
 c=read(run/'checklist.json');print(stage,c['scenes'],[(x['id'],list(x['slots']))for x in c['items']])
write(qc/'runs.json',target)
