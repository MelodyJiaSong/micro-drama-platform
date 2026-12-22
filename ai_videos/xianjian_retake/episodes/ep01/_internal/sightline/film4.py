from cutlib import *
from current import *
q=l
from editing import frames,write_caps,Cut,ffcmd
from functools import lru_cache
from difflib import SequenceMatcher
from copy import deepcopy
import numpy as np
full='ep01_gaze_cut';inn='s2_gaze_cut'
titles=['第 1 集 · 三更之约','S1 · 木头剑 · 追影与梦醒','S2 · 五百文 · 客栈来客','S3 · 门槛上的醉汉','S4 · 余杭桂花酒','S5 · 只喝一口','S6 · 十里坡之约']
def stg(n):return d/'edit1' if n==1 else (q if n in (0,2) else oldq)/('edit'+str(n))
def prep(n):
 st=stg(n);st.mkdir(exist_ok=True)
 for lib in editing,screen,qc_edit:lib.stage=st;lib.work=t
 return st
def movie(n):return stg(n)/((full if not n else inn if n==2 else 's'+str(n))+'.mp4')
@lru_cache(None)
def source(u):
 k=key(u);old=k in skip
 row=read((d if old else oldq/'seated' if u=='s6g1' else q if k in keys2 else oldq)/'ledger'/(k+'.json'));assert row['status']=='stored'
 f=root/row['path'];assert sha(f)==row['sha'];return row['path']
def makewords(u):
 lines=[x.split('：',1)[1]for x in jobs()[key(u)]['text'].splitlines()if x.startswith(('李逍遥','李大娘','苗人头领','蓝巾随从','青衣随从','醉道士'))]
 return lines
def hz(t):return re.sub('[^一-鿿]','',t)
def speech(u,report=False):
 v=(d/'transcripts'/(u[2:]+'.json')if key(u) in skip else (q if key(u) in keys2 else oldq)/'transcripts'/(u+'.json'))
 if u=='s6g1':v=oldq/'seated/transcripts/s6g1.json'
 lines=makewords(u)
 if not lines:return []
 if not v.exists():print('missing',u);return []
 tr=read(v)['actual_transcription'];words=[w for w in tr['words']for ch in hz(w['text'])]
 orig=hz(''.join(lines));new=hz(''.join(w['text']for w in tr['words']))
 diff=SequenceMatcher(None,orig,new,autojunk=False);idx={i+a:i+b for a,b,n in diff.get_matching_blocks()for i in range(n)}
 j=0;allc=[];summary=[]
 for x in lines:
  rg=range(j,j+len(hz(x)));j=rg.stop;ii=[idx[i]for i in rg if i in idx]
  if not ii:print('line missing',u,x);continue
  l=ii[0];r=ii[-1]
  a=max(0,words[l]['start']-.07);b=words[r]['end']+.09;allc.append((a,b,x));summary.append('%.2f-%.2f'%(a,b))
 if report:
  print(u,' '.join(summary),round(diff.ratio(),3),tr['text']if orig!=new else '')
 return allc
game=read(base1/'mix.json')['tracks'][11]['file']
wood=rel(next((ep/'cue/_internal/wood').glob('*.wav')))
guest,promise=[rel(next((ep/'audio/music/ep01_master720/_internal'/u).glob('*.wav')))for u in ['guest','promise']]
ori=page(src01)
board={(i['chapter'],i['shot']):i for i in ori['items']}
class Scene:
 def __init__(self,n):
  self.st=prep(n);self.c=Cut();self.n=n;self.g={};self.ma=[];self.sub=[];self.voice=[]
 def clip(self,g,begin=0,end=None,db=-21,grade='eq=saturation=.93:contrast=1.01',cuts=None,fade=(.09,.115),env=None,delay=0,change=None,times=None):
  u='s%dg%d'%(self.n,g);f=source(u);c=self.c
  lim=next(float(m['duration'])for m in probe(root/f)['streams']if 'width'in m)
  if end is None:end=lim
  rows=cuts or [(begin,end,act[u][1][:26])]
  seg=[]
  for a,b,why,*info in rows:
   cfg=info[0]if info else {}
   t0=c.put(f,a,b,grade=cfg.pop('grade',grade),comment=why,**cfg)
   seg.append((t0,frames(a)/24,frames(b)/24,c.total))
  def at(x):
   for a,b,d0,e in seg:
    if x<d0-.00001:return a+(max(b,x)-b)*(e-a)/(d0-b)
   return c.total
  self.g[g]=(seg[0][0],c.total,at)
  self.voice.append((f,seg,db,fade,env,delay,change))
  captions=speech(u)
  if times:captions=[(a,b,x)for (a,b),x in zip(times,makewords(u))]
  assert len(captions)==len(makewords(u)),(u,captions)
  for a,b,x in captions:
   self.sub.append([max(at(a),seg[0][0]),min(at(b),c.total),x])
 def marks(self,g,pairs,alts=None):
  st='s'+str(self.n);uid=st+'g'+str(g);shots=jobs()[key(uid)]['shots']
  assert len(shots)==len(pairs),(uid,shots,pairs)
  start,end,at=self.g[g];alts=alts or {}
  for ix,(suf,pair)in enumerate(zip(shots,pairs)):
   s0=suf.split('_')[-1];v=board[(st,s0)];name,desc=alts.get(int(s0[2:]),(v['title'].split(' · ')[-1],v['detail']))
   self.ma.append(dict(shot=s0,title=st.upper()+' · '+s0+' · '+name,detail=desc,t=start if ix==0 else at(pair[0]),photoAt=at(pair[1]),chapter=st,flag='pending'))
 def sound(self):
  c=self.c;c.sound()
  for f,seg,db,fade,env,delay,change in self.voice:
   if change:change(self,f,seg);continue
   if all(abs(s[2]-n[1])<.001 for s,n in zip(seg,seg[1:])):
    seg=[(seg[0][0],seg[0][1],seg[-1][2],seg[-1][-1])]
   for j,(at,l,r,end)in enumerate(seg):
    c.track(f,at+delay,l,r-l,db,(fade[0]if not j else .034,fade[1] if j==len(seg)-1 else .036),points=env,why='同期对白、呼吸、脚步和现场声')
  return c
 def save(self,quick=False):
  c=self.c
  for i,(x,y,z)in enumerate(self.sub):
   if i:self.sub[i-1][1]=min(x-.012,self.sub[i-1][1])
  for i,(a,b,s0) in enumerate(self.sub):assert b-a>.21,(a,b,s0)
  if quick:print('ready',self.n,c.total,len(self.ma));return
  if self.n==5:
   oldfade=editing.fades
   editing.fades=lambda y,a,b:oldfade(y,a,.012)
  finish(self.st,c,self.ma,self.sub,movie(self.n))
def assemble():
 st=prep(0);ma=[];sub=[];ed=[];files={};tracks=[];offset=0;chap=[];parts=[]
 for i in range(1,7):
  x=stg(i);e=read(x/'edl.json');qc=read(x/'qc.json')
  assert not any(qc[k]for k in ['freeze','silence','black'])and sha((x/(name1+'.mp4'))if i==1 else movie(i))==qc['sha']
  off=offset/24;chap.append(dict(id=f's{i}',t=off,title=titles[i]))
  files.update(e['sources'])
  for r in e['edits']:ed.append(dict(r,start=r['start']+offset,end=r['end']+offset))
  for m in e['marks']:ma.append(dict(m,t=m['t']+off,photoAt=m['photoAt']+off,shot=f"s{i}_"+m['shot']))
  sub.extend([[a+off,b+off,z]for a,b,z in e['subs']])
  for r in read(x/'mix.json')['tracks']:tracks.append(dict(r,at=r['at']+off))
  parts.append(x);offset+=frames(e['duration'])
 for filename in ('picture.mp4','mix.wav'):
  li=st/(filename+'.txt');li.write_text(''.join("file '"+(s0/filename).as_posix()+"'\n"for s0 in parts),encoding='utf8')
  ffcmd('-y','-f','concat','-safe',0,'-i',li,'-c','copy',st/filename)
 assert len(sub)==84 and len(chap)==6
 save(st/'edl.json',dict(fps=24,duration=offset/24,sources=files,edits=ed,marks=ma,subs=sub,chapters=chap))
 save(st/'mix.json',dict(tracks=tracks,scenes=[rel(x/'mix.json')for x in parts]))
 write_caps(sub,st/'zh.srt')
 ffcmd('-y','-i',st/'picture.mp4','-i',st/'mix.wav','-i',st/'zh.srt','-map','0:v','-map','1:a','-map','2:s','-c:v','copy','-bsf:v','setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000','-c:a','aac','-b:a','256k','-ar',48000,'-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0','title=简体中文','-disposition:s:0','0','-movflags','+faststart',movie(0))
 qc_edit.check(movie(0));print('film',offset/24,len(ma),flush=True)
if __name__=='__main__':
 if sys.argv[1:]==['all']:assemble()
 else:
  for u in (sys.argv[1:] or [part(k) for k in jobs()]):speech(u,True)


