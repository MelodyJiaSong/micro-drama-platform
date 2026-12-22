from rain_tools import *
def load(name):
 exec(compile((work/name).read_text(encoding='utf8'),name,'exec'),globals())
load('framework.py')
def at(t):return round(t*24)/24
def offset_after(sec):return C.total-at(sec)
def m(n,t,photo=None,head=None,text=None):
 src=next(r for r in originshots if r['id']=='st'+str(n))
 mark(n,max(0,at(t)),head or src['point'],text or src['action'],photo)
def caption(k,b,idx=None,shift=0,override=None):
 for j,(x,y,t) in enumerate(markers(k,verbose=False)):
  if idx is not None and j not in idx:continue
  if override and j in override:x,y=override[j]
  assert x!=None and y!=None,(k,j,t)
  cues.append([round(b+x-.045+shift,3),round(b+y+.09+shift,3),t])
def cap(t,u,s):cues.append([round(t,3),round(u,3),s])
originshots=read(ep/'storyboard/storyboard.json')['scenes'][0]['shots']
for segment in ('departure','chase','cave','awake','repair','family','joke','kerchief'):
 f=work/(segment+'.inc')
 if not f.exists():
  if 'partial'in sys.argv:
   print('preview prepared',segment,round(C.total,3),len(cues));C.picture();sys.exit(0)
  raise OSError(f)
 load(f.name)
 print(segment,round(C.total,4),len(C.edits),len(marks),len(cues),flush=True)
for x,y in zip(cues,cues[1:]):x[1]=min(x[1],y[0]-.019)
for point,following in zip(marks,marks[1:]+[{'t':C.total}]):
 if point['photoAt']==None:point['photoAt']=round(point['t']+.47*(following['t']-point['t']),4)
 assert point['t']<=point['photoAt']<following['t'],(point,following['t'])
assert [t['shot']for t in marks if int(t['shot'][2:])<26]==[h['id']for h in originshots]
assert len(set(t['shot']for t in marks))==len(marks)
expected=[r['text']for r in story['cues']]
assert len(cues)==len(expected)==38
print('sub changes',[(i,y[2],x)for i,(x,y)in enumerate(zip(expected,cues))if x!=y[2]],flush=True)
assert cues[-1][1]<C.total and cues[0][0]>0
for x,y in zip(cues,cues[1:]+[[C.total]]):x[1]=max(x[1],round(min(y[0]-.05,x[0]+.84),3))
write_caps(cues,stage/'zh.srt')
save(stage/'edl.json',dict(edits=C.edits,sources=C.files,fps=FPS,duration=C.total,marks=marks,subs=cues))
if 'check'in sys.argv:sys.exit(0)
if 'mix'not in sys.argv:C.picture()
C.sound()
for args,kw in layers:C.track(*args,**kw)
track=C.track
game='ai_videos/xianjian_retake/0_research/game_capture/_internal/G001/r01/track31.wav'
motif=rel(ep/'cue/_internal/s1_bedside/ff50f1d6-a344-546c-af55-3e40929222cf-0.wav')
score=read(ep/'cue/_internal/s1_summit/job.json')['file']
load('score.inc')
C.mix()
movie=stage/'s1_storm_cut.mp4'
ffcmd('-y','-i',stage/'picture.mp4','-i',stage/'mix.wav','-i',stage/'zh.srt','-map','0:v','-map','1:a','-map','2:s','-c:v','copy','-c:a','aac','-b:a','256k','-ar',48000,'-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0','title=简体中文','-disposition:s:0','0','-movflags','+faststart',movie)
print('movie',sha(movie),flush=True)
qc_edit.check(movie)

