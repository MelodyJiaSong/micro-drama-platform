"""第一集声音复剪。保留D版底稿。修改剪辑点、环境声和配乐包络，不生成新声音。"""
from fields import *
import fields
from pathlib import Path
DUB=E/'cue/_internal/v3/mixE';DUB.mkdir(exist_ok=True,parents=True)
source=V/'bed.wav';target=V/'soundtrack_E.m4a'
def selected():
 # Bypass tonal cord squeals originally cut as arrows. Featherlike rustle, real bow and wood impacts.
 B['挥']=('rope',12.005,.512,.96,4500)
 B['掠']=('rope',11.97,.51,1.34,6800)
 B['箭羽']=('page',1.624,.777,2.91,13000)
 B['拂袖']=('rope',12.009,.582,1.13,4400)
 B['衣料']=('rope',12.635,.411,.91,3600)
 B['利风']=('rope',12.124,.405,1.61,6600)
 B['短锋']=('page',1.831,.548,1.682,5400)
 def remap(sid,t,k,lev,p=0,spd=1):
  if k not in ('掠','挥','箭羽'):return spot(sid,t,k,lev,p,spd)
  v=[.88,1.046,.96,1.20,1.017,.879][(int(t*100)+ord(sid[-1]))%6]
  if k=='箭羽':
   spot(sid,t-.014,k,lev-1.6,p,v*spd)
   spot(sid,t-.072,'利风',lev-5.4,p,v*spd)
  else:
   spot(sid,t-.066,k,lev-1.45,p,v*spd)
   if k=='挥' and sid in ('d28','b23','c08','e14'):spot(sid,t+.018,'短锋',lev-6.4,p,v*.92)
 fields.spot=remap
def render():
 selected();tracks.update({k:np.zeros((frames,2),'f')for k in ('spot','field')})
 make_field()
 env('余火里的长风','leaf','d30','d38',2,-38,.21,.12,-.23,1.1,1.18,2480)
 env('帐外漏风','inside','e27','e33',56,-44,.16,.23,.24,1.42,.53,1150)
 do_spots((V/'spot.txt').read_text('utf8'))
 do_spots('''d32 .362/踩/-22/-.34 .732/扯/-24/-.21
d33 .62/木闷/-15/.21 1.026/后步/-24/-.25
d34 .481/扯/-22/.3 1.691/铁坠/-24/.28
d35 .5/衣料/-25/-.05 2.413/拂袖/-30/-.09
d36 .391/扯/-23/-.14 1.686/擦身/-29/.03 3.54/衣料/-30/-.12
d37 .244/落枝/-34/.22 1.428/闷/-26/-.15''')
 events.sort(key=lambda r:r['time'])
 used=sorted(set(q['file']for q in events))
 dump(DUB/'sources.json',{k:M[k]for k in used});dump(DUB/'edits.json',events)
 for k in tracks:
  peak=getpeak(tracks[k]);assert peak<1
  print('轨',k,db(float(peak)),len(events),flush=True)
  edit_wav(tracks[k],DUB/(k+'.wav'))
 music=read_audio(source);assert len(music)==frames
 anchors={0:-1.9,duration:-11.7}
 for sid,before,base,hold,target,after in [
  ('a02',.43,-2.54,.63,-4.66,.62),('a05',.43,-2.73,.95,-4.27,.88),('a13',.94,-2.75,1.93,-4.09,1.25),
  ('a18',.73,-2.31,1.16,-5.9,.68),('a28',.51,-2.45,.57,-6.39,1.2),('a31',.45,-2.35,2.78,-4.43,.62),
  ('b01',.82,-2.39,1.94,-5.81,.72),('b16',.33,-2.36,1.64,-7.47,.78),('b24',.65,-2.5,.89,-8.72,.75),
  ('c01',1.29,-2.6,6.81,-5.27,.99),('c12',.8,-1.9,1.98,-3.35,.57),('c19',.55,-2.37,2.8,-5.31,1.38),
  ('c31',.55,-2.31,2.1,-3.43,.56),('c35',.45,-2.33,1.6,-4.69,.96),('c40',1.02,-1.94,1.67,-6.03,.82),
  ('d04',.79,-2.39,1.32,-5.94,1.01),('d09',1.03,-2.46,3.7,-5.31,1.01),('d13',.59,-2.4,1.9,-4.13,.67),
  ('d25',.61,-2.06,2.35,-5.43,1.2),('d30',.85,-2.19,1.99,-6.68,1.11),('d37',1.3,-1.9,2.45,-4.24,.6),
  ('e14',.43,-2.16,4.36,-3.78,.45),('e16',.39,-2.87,1.44,-8.6,1.08),('e22',1.18,-2.1,2.67,-6.47,1.12),
  ('e30',.64,-2,2.11,-5.71,1.16),('e36',.6,-2.43,2.3,-5.15,.86),('f06',.91,-2.34,2.38,-4.77,.79),
  ('f12',1.41,-2.17,2,-3.18,.9),('f20',.75,-2.8,2.21,-7.93,.82)]:
  t=start[sid]
  anchors.update({t-before:base,t:target,t+hold:target,t+hold+after:base})

 # Let the pyre die down around the brothers and the last bowl. Attack: pull low, no jaunty return.
 for t in list(anchors):
  if start['d30']-.34<=t<=start['d38']+.35 or start['f19']-.29<=t<duration:del anchors[t]
 anchors.update({start['d30']-.35:-3.53,start['d30']+.16:-22,start['d31']:-120,start['d38']-.194:-120,start['d38']+.49:-3.61,start['e22']-.17:-2.94,start['e22']+1.472:-11.3,start['e25']+.3:-10.8,start['e26']+.65:-6.47,start['e27']+.6:-9.4,start['e29']+.18:-5.3,start['e30']+1.44:-11,start['e31']+.64:-5.6,start['f19']-.37:-4.62,start['f19']+1.007:-18,start['f20']-.25:-120,duration:-120})
 dump(DUB/'music.automation.json',sorted(anchors.items()))
 total=tracks['spot']+tracks['field'];total+=music*smooth(anchors)[:,None]
 print('峰',db(float(getpeak(total))),flush=True)
 edit_wav(total*.70,DUB/'premix.wav')
 meters=loud(DUB/'premix.wav','field-E0')
 change=min(-2.43-float(meters['input_tp']),-21.15-float(meters['input_i']))
 ff('-i',DUB/'premix.wav','-af',f'volume={change:.3f}dB,afade=t=in:d=0.103,afade=t=out:st={duration-.45:.8f}:d=0.442','-ar',48000,'-c:a','pcm_s24le',DUB/'mix.wav')
 target=V/'soundtrack_E.m4a'
 ff('-i',DUB/'mix.wav','-c:a','aac','-b:a','288k','-movflags','+faststart',target)
 final=loud(target,'field-E1')
 check=read_audio(target);assert frames<=len(check)<frames+2049,(frames,len(check))
 assert float(final['input_tp'])< -1.79 and -24<float(final['input_i'])< -19.6
 dump(DUB/'binding.json',dict(files={rel(p):sha(p)for p in [V/'fields.py',V/'earE.py',V/'spot.txt',source,V/'score-sources.json',V/'timeline.json',DUB/'sources.json',DUB/'edits.json',DUB/'music.automation.json',DUB/'field.wav',DUB/'spot.wav',DUB/'premix.wav',DUB/'mix.wav',target]},index=sha(V/'voices.json'),voices=0,foley=len(events),used=len(used),sampleCount=frames,rate=A,channels=2,meter=final))
 print('OK',sha(target),flush=True)
if __name__=='__main__':render()
