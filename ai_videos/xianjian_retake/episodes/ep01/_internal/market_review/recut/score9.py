from boards9 import *
def build():
 track=[];meta=[]
 for j in range(17,23):
  src=pg/f's{j}_review_v1/_internal'
  main,mu=[sf.read(src/(name+'.wav'),dtype='float32')[0]for name in ('scene','music')]
  dx=main-mu
  track.append(dx)
  meta.append([j,sha(src/'scene.wav'),sha(src/'music.wav')])
 dx=np.concatenate(track);music=np.zeros_like(dx);n=len(dx)
 assert n==back['duration']*48000
 def put(bus,t,x):
  start=round(t*48000);end=min(n,start+len(x))
  bus[start:end]+=x[:end-start]
 used=[];lines=[];songs=read(b/'mix.json')['tracks']
 for z in newlines:
  spot=rd/'bridges'/z['name'];clip=spot/'clip.json'
  item=dict(z,voiced=False)
  if clip.exists():
   d=read(clip);assert d['line']==z['text']and d['sha']==sha(d['path'])
   x=dec(d['path']);idx=np.nonzero(np.abs(x).max(axis=1)>.0075)[0]
   x=x[max(idx[0]-2600,0):idx[-1]+4300]
   target=z['end']-z['t']-.08
   speed=max(len(x)/(target*48000),1)
   if speed<=1.26:
    if speed>1:
     x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','2','-i','-','-af','atempo=%.5f'%speed,'-f','f32le','-'],input=x.tobytes()),np.float32).reshape(-1,2).copy()
    put(dx,z['t']+.035,smooth(gain(x,-22.8),.012,.025))
    item.update(voiced=True,source=d,speed=speed)
   else:print('too long',len(x)/48000,flush=True)
  lines.append(item)
 def play(i,t,end,offset,db,fi,fo,low=0):
  z=songs[i];assert sha(z['file'])==z['sha']
  y=dec(z['file'],offset,end-t);assert len(y)>=(end-t)*48000-4800
  if low:y=filt(y,86,low)
  put(music,t,smooth(gain(y,db),fi,fo))
  used.append([i,z['file'],z['sha'],t,end,offset,db,fi,fo])
 # Preserve the quiet theme from the vow into the first stall; leave a space before the news.
 play(2,0,9.1,21,-36,.48,4.3)
 play(3,6,36.5,202,-36.3,4.8,4)
 play(1,31.5,47.5,2,-42,2.1,4.7,1560)
 play(3,39.1,79,239,-37.1,4.5,3.4)
 play(3,75.8,102.35,52,-38,3.8,4.62)
 play(2,100,144.15,117,-35.5,4.1,4.9)
 play(2,140.67,182.4,185,-36,4.5,4)
 play(4,178.3,201.93,4,-35.7,3.3,3.1)
 play(3,201.4,214.46,176,-37.1,1.6,.89)
 play(2,218.65,229.5,238,-35.7,2.55,1.12)
 boat=have(14)
 for at,sec,how,db in [(0,2,3.46,-36),(30.8,1,4.3,-39),(98.9,.8,5.97,-39),(176.2,1,5.6,-38.8),(195.3,2.1,5.22,-40)]:
  x=dec(boat['path'],sec,how)
  put(music,at,smooth(gain(filt(x,103,6750),db),.35,.88))
 # The coins land only once on the smith's counter.
 x=sf.read(rd/'dx16.wav',dtype='float32',start=round(9.66*48000),stop=round(10.71*48000))[0]
 put(music,208.34,smooth(gain(x,-35),.03,.21))
 mask=uniform_filter1d((np.max(abs(dx),axis=1)>.007).astype('float32'),29313)
 music*=(1.0+.22*np.clip(1-2.35*mask,0,1))[:,None]
 z=dx+music;smooth(z,.02,.31);il,tp=loud(z);z*=amp(-16.95-il)
 mx=np.abs(z).max(axis=1)
 z*=uniform_filter1d(1/np.maximum(1,maximum_filter1d(mx,size=3741)/.73),1871)[:,None]
 sf.write(rd/'tail.wav',z,48000,subtype='PCM_24')
 save(rd/'tail.json',dict(inserts=lines,stems=meta,used=used,sha=sha(rd/'tail.wav'),levels=loud(z)))
 print('speech',[(j['name'],j['voiced'])for j in lines],loud(z))
if __name__=='__main__':build()
