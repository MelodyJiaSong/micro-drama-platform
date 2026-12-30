from grovelook import *
from guestcut import fade,gain,loadf,tick
from inkbank import stock
import soundfile as sf, math
from scipy.signal import resample_poly
import titlecheck
out=VS/'edit';out.mkdir(exist_ok=True)
def ff(args):fexec(args,out)
def main(cut):
 d=rd(H/'proposal.json');matrix={};offsets={};cursor=0
 for v in cut['parts']:
  k=v[0];src=video('ep1_s'+k)
  assert sha(src)==info('ep1_s'+k)['sha']
  vpar=rd(VS/f'{k}.json');bos=v[1];eos=v[2]
  if eos<0:eos+=vpar['n']
  assert 0<=bos<eos<=vpar['n']
  name=v[5]if len(v)>5 else k
  offsets[name]=(cursor-bos)/24
  matrix[name]=dict(k=k,source=rel(src),trim=[bos,eos],t=cursor/24,end=(cursor+eos-bos)/24,process=v[4]if len(v)>4 and v[4]else 'null',gain=v[3])
  cursor+=eos-bos
 def sec(x):return offsets[x[0]]+x[1]
 dur=cursor/24
 lines=sorted([[offsets[p]+u,offsets[p]+v,s]for p,u,v,s in cut['speech']])
 assert min(a for a,b,c in lines)>=0 and max(b for a,b,c in lines)<=dur
 render_srt(lines,out,'grove')
 wr(out/'timeline.json',dict(entries=matrix,frames=cursor,duration=dur,lines=lines,revision=sha(VS/'edit.json')))
 if not (out/'vid.mp4').exists()or 'encode'in sys.argv:
  inputs=[];vf=''
  for j,(nm,m)in enumerate(matrix.items()):
   inputs+=['-threads',2,'-i',R/m['source']]
   l,r=m['trim']
   vf+=f'[{j}:v]trim=start_frame={l}:end_frame={r},settb=1/24,setpts=N,{m["process"]},scale=1280:720:flags=lanczos,setsar=1,format=yuv420p,settb=1/24,setpts=N[c{j}];'
  vf+=''.join(f'[c{j}]'for j in range(len(matrix)))+f'concat=n={len(matrix)}:v=1:a=0,settb=1/24,setpts=N,subtitles=grove.ass,format=yuv420p[v]'
  ff([*inputs,'-filter_complex',vf,'-map','[v]','-an','-c:v','libx264','-r',24,'-threads',9,'-preset','fast','-crf',14,'-g',48,'-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-progress','picture.log','vid.mp4'])
 y=np.zeros((cursor*2000,2),'f');room=np.zeros_like(y);music=np.zeros_like(y)
 def mix(bus,when,s,level,l=.025,r=.094):
  at=tick(when);q=s.copy()
  if q.ndim==1:q=np.stack([q,q],1)
  if at<0:q=q[-at:];at=0
  buf=bus[at:at+len(q)];q=q[:len(buf)]
  if len(buf)<420:return
  buf+=gain(q,level)*fade(q,min(l,len(q)/110000),min(r,len(q)/110000))
 for name,m in matrix.items():
  l,r=m['trim'];raw=loadf(VS/(m['k']+'.wav'))
  pad=4320 if name not in ['31_g1','31_g2']else 1560
  i=max(0,l*2000-pad);j=min(r*2000+pad,len(raw))
  mix(y,m['t']-(l*2000-i)/48000,raw[i:j],m['gain'],(l*2000-i)/48000+.034,(j-r*2000)/48000+.067)
 def level(bus,controls):
  for k,t,e,db in controls:
   piece=bus[tick(offsets[k]+t):tick(offsets[k]+e)]
   if len(piece)>3000:piece*=1+(10**(db/20)-1)*fade(np.ones_like(piece),min(.085,len(piece)/124000),min(.11,len(piece)/124000))
 level(y,cut.get('volume',[]))
 log=[]
 for fx,k,t,lvl in cut['fx']:
  sig=stock(fx)
  mix(room,offsets[k]+t,sig,lvl,.006,.057);log.append([fx,offsets[k]+t,lvl])
 lib={r['n']:r for r in rd(I/'rim/score.json')['score']}
 def song(n):
  f=R/lib[n]['file'];assert sha(f)==lib[n]['sha']
  q,r=sf.read(f,dtype='float32',always_2d=True)
  if q.shape[1]==1:q=q.repeat(2,axis=1)
  return resample_poly(q,48000,r,axis=0)
 boat,fight,stop,lotus=map(sec,cut['score'])
 mix(music,boat,song(70)[:tick(fight-boat)],-26,.018,2.85)
 piece=song(37);start=fight
 while start<stop-.3:
  q=piece[:tick(stop-start)]
  mix(music,start,q,-23.65,.009 if start==fight else .056,1.7 if start+len(q)/48000>=stop-.04 else .057)
  start+=len(piece)/48000-.057
 mix(music,lotus,song(77)[:tick(dur-lotus)],-23.4,.054,1.84)
 level(music,cut.get('duck',[]))
 sf.write(out/'sync.wav',y,48000,subtype='FLOAT')
 sf.write(out/'score.wav',music,48000,subtype='FLOAT')
 sf.write(out/'effects.wav',room,48000,subtype='FLOAT')
 wr(out/'score.json',dict(original=lib,marks=[boat,fight,stop,lotus],fx=log))
 sound=y+music+room
 for j in cut.get('patch',[]):
  f,k,t,l,r,lv=j;src=loadf(R/f)
  mix(sound,offsets[k]+t,src[tick(l):tick(r)],lv)
 sf.write(out/'mix.wav',sound,48000,subtype='FLOAT')
 ff(['-i','vid.mp4','-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-af',f'loudnorm=I=-17.9:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.738:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample={cursor*2000},asetpts=N/SR/TB','-c:a','aac','-b:a','288k','-movflags','+faststart','final3.mp4'])
 print('rendered',cursor,dur,flush=True)
 titlecheck.C=out;titlecheck.check(3,cursor,lines)
if __name__=='__main__':main(rd(VS/'edit.json'))
