from canopyreview import *
from inkmix import read as decode
def cut():
 rows=rd(W/'mix.json')['voice']
 assert len(rows)>=8 and sum(x['inner']for x in rows)>=5
 titles=[(7.897,10.036,rows[0]['text']),(15.82,17.393,'总算靠岸了。'),(17.48,20.365,'逍遥老弟，你可要早去早回啊！'),(20.396,21.608,'谢谢啦！')]
 for x in rows[3:]:
  titles.append((x['at']-.062,max(x['at']+1.135,x['stop']+.031),'（心声）'+x['text']))
 assert all(b<c0 for (a,b,_),(c0,*_) in zip(titles,titles[1:]))
 fmt=lambda t:f'0:{int(t//60):02d}:{t%60:05.2f}'
 def ass(name,base):
  pre=(I/'first_light/speech.ass').read_text('utf-8-sig').split('Dialogue:')[0]
  for a,b,t in titles:
   if a<base:continue
   pre+=f'Dialogue: 0,{fmt(a-base)},{fmt(b-base)},Main,,0,0,0,,{t}\n'
  (W/(name+'.ass')).write_text(pre,'utf8')
 for k,offset in [('sequence',0),('fight',intro)]:
  ass(k,offset)
  chain=(f"file 'shore.mp4'\nduration {intro}\n"if not offset else '')+''.join(f"file '{i}/frames.mp4'\nduration {p['frames']/24:.8f}\n"for i,p in M.items())+"file 'after.mp4'\nduration 48\n"
  (W/(k+'.txt')).write_text(chain,encoding='utf8')
  n=N-offset*24
  inputs=(['shore.mp4']if offset==0 else [])+[k+'/frames.mp4'for k in M]+['after.mp4']
  files=sum([['-threads',2,'-i',file] for file in inputs],[])
  fx=''.join(f'[{i}:v]setsar=1,settb=1/24,setpts=N[v{i}];'for i in range(len(inputs)))+''.join(f'[v{i}]'for i in range(len(inputs)))+f'concat=n={len(inputs)}:v=1:a=0,settb=1/24,setpts=N,subtitles={k}.ass,format=yuv420p[v]'
  run(['-filter_complex_threads',3,*files,'-ss',offset,'-i','review.wav','-filter_complex',fx,'-map','[v]','-map',str(len(inputs))+':a','-r',24,'-threads:v',7,'-c:v','libx264','-preset','veryfast','-crf',15,'-g',24,'-af',f'loudnorm=I=-18.5:TP=-2.2:LRA=12,aresample=48000,apad,atrim=end_sample={n*2000},asetpts=N/SR/TB','-c:a','aac','-b:a','224k','-movflags','+faststart',k+'.mp4'])
  print(k,'finished',flush=True)
def validate():
 inspect()
 checks=rd(W/'mechanical.json')
 checks['fight']=check(W/'fight.mp4',N-intro*24,True)
 wr(W/'mechanical.json',checks)
 spoken=sf.read(W/'dialogue.wav',dtype='float32')[0]
 report=[]
 for name,ts in [('sequence',0),('fight',intro)]:
  path=W/(name+'.mp4')
  sound=np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',path,'-ar',sr.__str__(),'-ac','2','-f','f32le','-']),np.float32).reshape(-1,2)
  for item in rd(W/'mix.json')['voice']:
   if item['at']<ts:continue
   lo,hi=round(item['at']*sr),round(item['stop']*sr)
   u=spoken[lo:hi].astype('d').flatten();v=sound[lo-ts*sr:hi-ts*sr].astype('d').flatten()
   direct=u*(u*v).sum()/(u*u).sum()
   db=float(10*np.log10(np.mean(direct**2)/np.mean((v-direct)**2)))
   rms=float(10*np.log10(np.mean(direct**2)))
   score=float(np.corrcoef(u,v)[0,1]);print(name,item['text'],round(db,2),round(score,4),flush=True)
   assert db>(5.95 if item['inner']else 2.44)and score>.79 and rms>-32
   report.append(dict(version=name,text=item['text'],at=item['at']-ts,relativeDb=db,signal=score,rms=rms))
 wr(W/'listen_proof.json',dict(audio=report,sha=checks['all']['sha']))
if __name__=='__main__':
 if 'check'not in sys.argv:cut()
 validate()
