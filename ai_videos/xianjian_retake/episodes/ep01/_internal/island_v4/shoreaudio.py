from shore import *
def revised_audio():
 total=N*B
 recorded,s=sf.read(cut/'live_mix.wav',dtype='float32')
 music,s=sf.read(T/'underscore.wav',dtype='float32')
 assert len(recorded)==len(music)==17594*B and s==sr
 direct=recorded-music
 ts=positions['ep1_s38_g1']['first']/24
 paths=[]
 def section(a,b):return slice(round(a*sr),round(b*sr))
 def under(x,a,b,l,r,amount=1):
  buf=x[section(a,b)];buf*=1-amount*edge(np.ones((len(buf),1),'f'),l,r)
 def music_at(i,k,a,b,offset,db,l,r):
  f=score(i,k);part=music[section(a,b)]
  x=wav(str(f))[round(offset*sr):round(offset*sr)+len(part)]
  assert len(x)==len(part)
  part+=edge(x,l,r)*gain(x,db)
  paths.append([i,k,a,b,offset,db,sha(f)])
 under(music,114.92,129.58,2.35,1.14)
 music_at(87,'A',114.92,130.5,8.45,-29.1,2.14,2.16)
 under(music,ts+34,ts+79.43,2.61,.085)
 music_at(77,'A',ts+34,ts+55.56,40,-29.4,2.61,3.22)
 under(direct,585.82,593.47,.65,.31,.78)
 music_at(65,'B',ts+52.39,ts+79.32,0.92,-31.0,2.85,.85)
 under(direct,587.26,588.65,.12,.21,.95)
 under(direct,590.43,590.96,.09,.2,.88)
 under(direct,592.32,592.84,.09,.19,.86)
 breeze=direct[section(587.03,589.5)]
 amb=wav(str(getsource('ep1_s38_g1')))[sr:sr+len(breeze)]
 breeze+=edge(amb,.95,.96)*gain(amb,-34)
 voice=W/'performance/cuts.json'
 includes=rd(cut/'mix.json')['fightvoice']
 if voice.exists()and not includes:
  for (a,b,t),(p,u,n)in zip(subs,rd(voice),strict=True):
   assert .35<n<b-a+.20
   x=wav(str(p))[round(u*sr):round((u+n)*sr)]
   start=3905*B+round(a*sr)
   buf=direct[start:start+len(x)];buf*=1.-.66*edge(np.ones((len(buf),1),'f'),.09,.26)
   buf+=edge(x,.018,.066)*gain(x,-15.8)
   includes=True
 out=np.zeros((total,2),'f')
 out[:len(recorded)]=music+direct
 q=positions['ep1_s43_g2']
 first=q['first']*B
 original=wav(str(getsource('ep1_s43_g2')))[:total-first].copy()
 level=gain(original[:491*B],rd(cut/'mix.json')['parts'][-1][-1])
 assert len(original)==total-first
 t=round(731.85*sr)
 out[t:]=original[t-first:]*level
 out[t:len(music)]+=music[t:]
 out[-42000:]*=np.linspace(1,0,42000)[:,None]
 assert np.isfinite(out).all()
 sf.write(F/'mix.wav',out,sr,subtype='FLOAT')
 run(['-i','mix.wav','-af',f'loudnorm=I=-17.5:LRA=10:TP=-1.8,aresample=48000,alimiter=limit=0.744:level=false:attack=5:release=75:latency=1,apad,atrim=end_sample={total},asetpts=N/SR/TB','-c:a','aac','-b:a','288k','mix.m4a'],F)
 save(F/'sound.json',dict(fightvoice=includes,old=sha(cut/'live_mix.wav'),beds=paths,sha=sha(F/'mix.m4a'),voice=sha(voice)if includes else None))
 print('mix ready',includes,flush=True)
def mux():
 assert sha(F/'mix.m4a')==rd(F/'sound.json')['sha']
 run(['-i','picture.mp4','-i','mix.m4a','-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart','film.mp4'],F)
 dur(F/'film.mp4',N)
 print('muxed',sha(F/'film.mp4'),flush=True)
if __name__=='__main__':
 if 'mux'not in sys.argv:revised_audio()
 mux()

