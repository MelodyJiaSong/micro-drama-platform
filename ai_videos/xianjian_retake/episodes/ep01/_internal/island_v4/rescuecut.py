from grovelook import *
import harbourcut as old
from guestcut import loadf,fade,gain,mux,tick
import soundfile as sf
import titlecheck,shutil,copy,os
F=I/'rim/rescue/cut';F.mkdir(exist_ok=True)
oldc=C
original=rd(oldc/'next2.json')
opening=oldc/'restored2.wav'
ledger=rd(H/'ledger/ep1_s30_g1.json')
B1=9327
B2=9727
def cmd(args):return fexec(args,F)
def words(k='30_g1'):
 v=rd(VS/(k+'_words.json'))['actual_transcription']
 return [w for w in v['words']if w['text'].strip()]
def clean(a):
 import re
 return re.sub(r'[^一-鿿A-Za-z0-9]','',a)
def check_words(k):
 line=rd(H/'proposal.json')[k]['speech']if k!='ep1_s30_g1' else rd(I/'rim/rescue/proposal.json')[k]['goal']['text'].split('归属的台词，音频只定各人声线。')[-1].strip()
 expected=''.join(u.split('：')[-1]for u in line.splitlines())
 actual=''.join(w['text']for w in words(k[5:]))
 return expected,actual,clean(expected)==clean(actual)
def run(cut):
 new=video('ep1_s30_g1')
 assert ledger['status']=='stored' and sha(new)==ledger['sha']
 assert original['sha256']==sha(R/original['video'])
 l,r=cut['trim'];d=r-l;total=10150+d-400;delta=(d-400)/24
 lines=[[t-l/24,u-l/24,s]for t,u,s in cut['cues']]
 render_srt(lines,F,'rescue')
 final=[x for x in rd(oldc/'two.json')if x[0]<B1/24]+[[t+B1/24,u+B1/24,s]for t,u,s in lines]+[[t+delta,u+delta,s]for t,u,s in rd(oldc/'two.json')if t>B2/24]
 render_srt(final,F,'all')
 wr(F/'timing.json',dict(start=B1,frames=total,delta=delta,trim=[l,r],source=rel(new),parent=original['sha256']))
 # Keep the first 8889 and last 423 frames without a repeat encode. Reassemble the run from the original takes.
 take1=old.path('ep1_s29_g1');take2=old.path('ep1_s29_g2')
 vf='[0:v]trim=start_frame=6:end_frame=238,settb=1/24,setpts=N,eq=saturation=0.915:brightness=-0.008,colorbalance=rm=-0.019:bm=0.029,setsar=1,format=yuv420p[z0];[1:v]trim=start_frame=1:end_frame=207,settb=1/24,setpts=N,eq=saturation=0.966:brightness=0.011,setsar=1,format=yuv420p[z1];'
 vf+=f'[2:v]trim=start_frame={l}:end_frame={r},settb=1/24,setpts=N,'+cut.get('grade','null')+',subtitles=rescue.ass,setsar=1,format=yuv420p,settb=1/24,setpts=N[z2];[z0][z1][z2]concat=n=3:v=1:a=0,settb=1/24,setpts=N[v]'
 if not (F/'rescue.mp4').exists()or 'encode'in sys.argv:
  cmd(['-threads',3,'-i',take1,'-threads',3,'-i',take2,'-threads',3,'-i',new,'-filter_complex',vf,'-map','[v]','-an','-c:v','libx264','-r',24,'-threads',8,'-preset','fast','-crf',13,'-g',42,'-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','rescue.mp4'])
  blocks=[(oldc/'head2.mp4',8889),(F/'rescue.mp4',438+d),(oldc/'back2.mp4',423)]
  (F/'list.ffconcat').write_text(''.join(f"file '{v.as_posix()}'\nduration {q/24:.9f}\n"for v,q in blocks),'utf8')
  cmd(['-f','concat','-safe',0,'-i','list.ffconcat','-map','0:v','-c:v','copy','picture2.mp4'])
 # Head and tail music use the identical, frame-locked beds from the last release.
 src=loadf(opening);tail=src[B2*2000:].copy();head=src[:B1*2000].copy()
 z=loadf(VS/'30_g1.wav')[l*2000:r*2000].copy();z*=gain(z,cut.get('gain',-16.7))
 z=fade(z,.16,.16)
 if len(z)<d*2000:z=np.pad(z,((0,d*2000-len(z)),(0,0)))
 for t0,t1,db in cut.get('level',[]):
  s=slice(tick(t0-l/24),tick(t1-l/24));z[s]*=1+(10**(db/20)-1)*fade(np.ones_like(z[s]),.084,.084)
 head[-4800:]*=np.linspace(1,0,4800)[:,None]
 # Wave bridges preserve the geography after the question and lead into the helmsman's decision.
 wave=loadf(oldc/'water.wav')
 y=wave[tick(2.048):tick(4.38)].copy()
 y=fade(y,.38,1.22)*gain(y,-31.8)
 full=np.concatenate([head,z,tail])
 full[len(head)-tick(.63):len(head)-tick(.63)+len(y)]+=y
 carry=loadf(oldc/'cue1.wav')[:tick(3.251666667+.066)]
 at=(B1+d)*2000-tick(3.251666667)
 full[at:at+len(carry)]+=fade(carry,2.32,.066)*gain(carry,-27.8)
 y=wave[tick(2.12):tick(3.13)].copy();full[at+tick(2.24166667):at+tick(2.24166667)+len(y)]+=fade(y,.92,.07)*gain(y,-31.6)
 for off,beg,duration,level in [(6.63,.7,5.1,-36.6),(10.4,1.62,4.8,-36.8),(14.04,.31,5.8,-35.8),(18.27,1.1,5.3,-34),(22.17,.38,5.45,-35.7),(26.5,.75,5.45,-36.6),(30.62,1.1,5.2,-35.2)]:
  water=wave[tick(beg):tick(beg+duration)].copy()
  st=len(head)+tick(off)
  full[st:st+len(water)]+=fade(water,1.08,1.22)*gain(water,level)
 assert len(full)==total*2000
 sf.write(F/'mix.wav',full,48000,subtype='FLOAT')
 cmd(['-i','picture2.mp4','-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-af',f'alimiter=limit=0.733:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample={total*2000},asetpts=N/SR/TB','-c:a','aac','-b:a','288k','-movflags','+faststart','final2.mp4'])
 print('length',total/24,flush=True)
 titlecheck.C=F;titlecheck.check(2,total,final)
if __name__=='__main__':run(rd(F/'cut.json'))
