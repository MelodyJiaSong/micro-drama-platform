from prep import *
import screen,editing,align,qc_edit,copy
for lib in [screen,editing,align,qc_edit]:
 lib.work=z;lib.stage=z/'edit'
align.story=read(ep/'previews/abyss_review_s1/audio_preview.json')
from editing import *
stage=z/'edit';stage.mkdir(exist_ok=True)
release=ep/'previews/s1_waterfall_cut'
movie=stage/'s1_waterfall_cut.mp4'
ed=read(delta/'edit/edl.json');mix=read(delta/'edit/mix.json')
for key in ['g4','g5','g6','g7']:
 f='ep1_s1_'+key+'.json'
 row=read(delta/'ledger'/f)
 assert row['status']=='stored' and row['sha']==ed['sources'][key]['sha256']==sha(root/row['path'])
 save(z/'ledger'/f,dict(row,reused=True))
game=rel(drama/'0_research/game_capture/_internal/G001/r01/track31.wav')
score=read(ep/'cue/_internal/s1_summit/job.json')['file']
motif=rel(ep/'cue/_internal/s1_bedside/ff50f1d6-a344-546c-af55-3e40929222cf-0.wav')
s1=read(z/'board.json')['scenes'][0];rows={int(r['id'][2:]):r for r in s1['shots']}
def mk(n,t,title=None,desc=None,at=None):
 if n in rows:
  title=title or rows[n]['point'];desc=desc or rows[n]['action']
 return dict(shot=f'st{n}',title=f'S1 · st{n} · '+title,detail=desc,t=round(t*24)/24,chapter='s1',flag='pending',photoAt=at)
def slug(C,r):
 key=r['key'];digest=hashlib.sha256(json.dumps([C.files[key],r],sort_keys=True).encode()).hexdigest()[:15]
 return Path(key).stem+'_'+digest+'.mp4'
def reuse(C,marks,cues,tracks,insert,insrc,bed):
 shift=(C.frame-992)/24
 for r in ed['edits']:
  if not 992<=r['start']<2928:continue
  if r['start']==1462:
   t=C.put(insert,insrc,insrc+.75,zoom=1.16,pan=.72,tilt=.87,comment='一点床脚，只有素木和暗缝。',grade=bed)
   tracks.append(((insert,t,insrc,.75,-28,(.09,.1)),dict(why='床沿下空响。')))
   continue
  k=r['key'];C.files[k]=copy.deepcopy(ed['sources'][k])
  v=dict(r,start=r['start']+round(shift*24),end=r['end']+round(shift*24))
  assert C.frame==v['start'];C.edits.append(v);C.frame=v['end']
  f=delta/'edit'/slug(C,r);dest=stage/slug(C,v)
  if f.exists()and not dest.exists():shutil.copy2(f,dest)
 for r in ed['marks']:
  if 41.33<=r['t']<122:
   n=int(r['shot'][2:]);m=dict(r,t=r['t']+shift,photoAt=r['photoAt']+shift)
   if n==6:m=mk(6,r['t']+shift,at=r['photoAt']+shift)
   if n==36:m=mk(36,r['t']+shift,'床沿一动','他往下一指，木头轻响。',1468/24+shift)
   marks.append(m)
 for t,u,txt in ed['subs'][2:34]:cues.append([t+shift,u+shift,txt])
 for r in mix['tracks']:
  if 41.2<=r['at']<122 and not r['file'].endswith('ep1_s1_st19_39e0e81f.mp4'):
   assert 'st19_' not in r['file']
   tracks.append(((r['file'],r['at']+shift,r['source'],r['duration'],r['adjustment'],tuple(r['fade'])),dict(manual=True,speed=r['speed'],points=r['envelope'],why=r['why'])))
 return shift
def picture(C,marks,cues,tracks,do=True):
 for m,n in zip(marks,marks[1:]+[{'t':C.total}]):
  assert m['t']<n['t'],(m,n)
  if m['photoAt'] is None:m['photoAt']=m['t']+.44*(n['t']-m['t'])
  assert m['t']<=m['photoAt']<n['t'],(m,n)
 assert len(cues)==38,(len(cues),[x[-1]for x in cues])
 for m in cues:
  m[0]=round(m[0],3);m[1]=round(m[1],3)
 print('timing',C.total,len(marks),len(cues),flush=True)
 write_caps(cues,stage/'zh.srt')
 save(stage/'edl.json',dict(edits=C.edits,sources=C.files,fps=FPS,duration=C.total,marks=marks,subs=cues))
 if not do:return
 C.picture();C.sound()
 for a,kw in tracks:C.track(*a,**kw)
 C.mix()
 ffcmd('-y','-i',stage/'picture.mp4','-i',stage/'mix.wav','-i',stage/'zh.srt','-map','0:v','-map','1:a','-map','2:s','-c:v','copy','-c:a','aac','-b:a','256k','-ar',48000,'-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0','title=简体中文','-disposition:s:0','0','-movflags','+faststart',movie)
 qc_edit.check(movie)

