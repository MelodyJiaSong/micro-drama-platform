from shore import *
import datetime,copy,cv2,subprocess,os
Q=I/'crossing';Q.mkdir(exist_ok=True)
old2=P/'ep02_river_soft';old3=screen
one=P/'ep01_threshold_cut';two=P/'ep02_crossing';three=P/'ep03_landfall'
a,b,c=[rd(f/'preview.json')for f in (one,old2,old3)]
m1,m2,m3=[R/m['video'] for m in (a,b,c)]
H=10;L=5680-H;K=3591;N2=L+K;N3=17607-K
assert round(c['items'][35]['t']*24)==K and c['items'][35]['title'].startswith('S31 · st2')
assert b['sha256'].startswith('71557a45') and c['sha256'].startswith('2c161489b397')
assert round(b['duration']*24)==5680 and round(c['duration']*24)==17607
def checkin():
 for z,p in zip((a,b,c),(m1,m2,m3)):
  assert z['sha256']==sha(p)
 assert sha(F/'film.mp4')==c['sha256']
 assert len(rd(F/'cues.json'))==109
 assert (T/'head/live_0.mp4').is_file()
def island():
 run(['-ss',K/24,'-i',m3,'-map','0:v:0','-map','0:a:0','-c','copy','-movflags','+faststart','03.mp4'],Q)
 print('ep03',info(Q/'03.mp4'),flush=True)
 dur(Q/'03.mp4',N3)
def subtitle():
 run(['-i',m2,'-map','0:s:0','-c:s','srt','market.srt'],Q)
 raw=(Q/'market.srt').read_text('utf-8-sig')
 head=(F/'shore.ass').read_text('utf-8-sig').split('Dialogue:')[0]
 line=[]
 for block in raw.strip().split('\n\n'):
  _,times,*txt=block.splitlines()
  def clock(x):
   h,m,s=re.split('[:]',x);return 3600*int(h)+60*int(m)+float(s.replace(',','.'))
  u,v=map(clock,times.split(' --> '));line.append([u,v,''.join(txt)])
 assert len(line)==81 and line[-1][1]<L/24
 captions('river_split',line)
 content=(W/'river_split.ass').read_text('utf-8-sig')
 (Q/'river.ass').write_text(head+'Dialogue:'+content.split('Dialogue:',1)[1],'utf-8-sig')
 save(Q/'lines.json',line+[[u+L/24,v+L/24,t]for u,v,t in rd(F/'cues.json') if v<=K/24])
def market_video():
 subtitle()
 vf=f"""[0:v]settb=1/24,setpts=N,setsar=1,subtitles=river.ass,format=yuv420p,split=2[ma][mb];
[ma]trim=end_frame={L},setpts=PTS-STARTPTS[m];
[mb]trim=start_frame={L}:end_frame=5680,setpts=PTS-STARTPTS[door];
[1:v]trim=end_frame={H},setsar=1,settb=1/24,setpts=N,format=yuv420p[bed];
[door][bed]blend=all_expr='A*(1-N/11)+B*N/11':shortest=1[j];
[2:v]trim=start_frame={H}:end_frame={K},setsar=1,settb=1/24,setpts=N,format=yuv420p[sea];
[m][j][sea]concat=n=3:v=1:a=0,settb=1/24,setpts=N,fade=out:{N2-9}:8,format=yuv420p[v]"""
 run(['-threads',4,'-i',m2,'-threads',2,'-t',.65,'-i',T/'head/live_0.mp4','-threads',4,'-t',150,'-i',m3,'-filter_complex',vf,'-map','[v]','-an','-c:v','libx264','-threads',10,'-preset','veryfast','-crf',14,'-pix_fmt','yuv420p','-g',42,'-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-progress','progress.txt','02picture.mp4'],Q)
 assert int(info(Q/'02picture.mp4')[0]['nb_frames'])==N2
 print('ep02 picture',N2,flush=True)
def market_audio():
 def decode(p,n):
  buf=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(p),'-map','0:a','-ar','48000','-ac','2','-t',str(n/24),'-f','f32le','pipe:1'])
  w=np.frombuffer(buf,dtype='<f4').reshape(-1,2)
  assert len(w)==n*B
  return w.copy()
 original=decode(m2,5680); nextpart=decode(m3,K+18)
 y=np.zeros((N2*B,2),'f')
 y[:5680*B]=edge(original,0,H/24)
 y[L*B:]+=edge(nextpart[:K*B],H/24,0)
 swell=nextpart[K*B:(K+18)*B]
 y[-18*B:]+=edge(swell,.36,.15)*gain(swell,-26)
 y[-8*B:]*=np.cos(np.linspace(0,np.pi/2,8*B))[:,None]**2
 assert np.isfinite(y).all()
 sf.write(Q/'02mix.wav',y,sr,subtype='FLOAT')
 run(['-i','02mix.wav','-af','alimiter=limit=0.776:level=false:attack=5:release=75:latency=1','-c:a','aac','-b:a','288k','02mix.m4a'],Q)
def mux():
 run(['-i','02picture.mp4','-i','02mix.m4a','-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart','02.mp4'],Q)
 dur(Q/'02.mp4',N2)
 print('ep02',N2,N2/24,'ep03',N3,N3/24,flush=True)
if __name__=='__main__':
 checkin()
 island()
 with ThreadPoolExecutor(2)as ex:
  s=ex.submit(market_video);t=ex.submit(market_audio)
  t.result();s.result()
 mux()

