from cut15 import *
def score(o,levels,adjust=None,settings=None):
 check(o);n=o['frames']*2000;split=start*2000;st=start/24;dur=n/48000;settings=settings or {}
 def mark(key):return next(r['t']for r in o['items']if r['shot']==key)
 def prior_bus(name,extra=0):
  v=np.zeros((n,2),'float32');x=sf.read(prior/(name+'.wav'),dtype='float32',stop=split+round(extra*48000))[0]
  v[:len(x)]=x;return v
 d=prior_bus('dialogue');foley=prior_bus('location',1.22);music=prior_bus('score',2.3)
 # Do not import any temporary voices from either of the storyboard scenes.
 assert not np.any(d[split:])
 def put(bus,start,y):
  pos=round(start*48000);length=min(len(y),n-pos);assert pos>=0 and length>0
  bus[pos:pos+length]+=y[:length]
 def align(y,amt=.04):
  return smooth(y,amt,amt)
 batch=[];xfiles=[]
 for i in range(5):
  key=keys[i];meta=ledger(i);assert meta['status']=='stored' and sha(meta['path'])==meta['sha']
  x=sf.read(raw/f'{i}.wav',dtype='float32')[0];xfiles.append(x)
  if adjust:adjust(i,x)
  il,tp=loud(x);new=x*amp(levels[i]-il)
  aa=[z for z in o['audio']if z['ix']==i+18]
  for j,z in enumerate(aa):
   a,h=z['a']*2000,z['b']*2000
   y=new[a:h].copy()
   if len(y)<h-a:
    assert h-a-len(y)<5500;y=np.pad(y,((0,h-a-len(y)),(0,0)))
   y=smooth(y,(.06 if not j else .014),(.078 if j==len(aa)-1 else .018))
   put(d,z['at']/24,y)
  batch.append(dict(key=key,original=il,target=levels[i],input=meta['sha'],parts=aa))
 def bed(i,a,h,at,db,attack=.4,fade=.4):
  y=filt(xfiles[i][round(a*48000):round(h*48000)].copy(),94,7900)
  put(foley,at,smooth(gain(y,db),attack,fade))
 if settings.get('beds'):
  for params in settings['beds']:bed(*params)
 # Carry the quay air and the last street cry across the change of camera, then let the approaching footsteps take over.
 cut=mark('s22_st1');entrance=mark('s22_st6')
 river=xfiles[2][607*2000:624*2000].copy()
 put(foley,cut-.014,smooth(river*amp(-2.4),.045,.57))
 put(foley,cut-.53,smooth(gain(xfiles[0][round(3.01*48000):round(4.52*48000)].copy(),-42),.38,.49))
 put(foley,entrance-.86,smooth(gain(filt(dec(rd/'dx13.wav',.01,1.81),120,6100),-42.3),.53,.71))
 put(foley,entrance-.06,smooth(gain(filt(xfiles[3][350*2000:359*2000].copy(),90,7000),-33.8),.046,.19))
 # Continue the market theme across the fishing stall cut; let it resolve before the urgent news.
 z=read(prior/'mix.json');tracks=z['tracks'][:6]
 cut=mark('s22_st1');entrance=mark('s22_st6')
 music[split:split+round(2.3*48000)]=smooth(music[split:split+round(2.3*48000)],0,1.94)
 mask=np.ones(n,'float32')
 for c in o['cues']:
  if c['a']<st:continue
  mask[round((c['a']-.12)*48000):round((c['b']+.16)*48000)]=0
 mask=.79+.36*uniform_filter1d(mask,58903)
 def cue(path,a,h,off,db,attack,fade,hi):
  y=dec(path,off,h-a);assert len(y)>=(h-a)*48000-60
  if hi:y=filt(y,66,hi)
  y=smooth(gain(y,db),attack,fade)
  cur=round(a*48000);put(music,a,y*mask[cur:cur+len(y),None])
  tracks.append([rel(path),sha(path),a,h,off,db])
 wood=read(b/'mix.json')['tracks'][3]
 assert sha(wood['file'])==wood['sha']
 music_file=ep.parents[1]/'_internal/music';songs=read(music_file/'catalog.json')
 game=next(x for x in songs['scenes']if x.get('scene')=='s22')
 assert [c['track']for c in game['cues']]==[49,0,87]
 tracks[5]=tracks[5].copy();tracks[5][4]=st+2.3
 cue(Path(wood['file']),st+.74,cut+settings.get('music_end',-.22),settings.get('wood_in',157.6),settings.get('river_db',-39.4),3.3,2.24,settings.get('river_lp',8100))
 # End breath, then the first notes of the cue that continues in the sickroom.
 marker=entrance+settings.get('return_in',1.55)
 cue(music_file/'arrangements/087/B/music.wav',marker,dur,.0,settings.get('return_db',-33.8),.58,.60,4900)
 combined=d+foley+music;smooth(combined,.012,.31)
 il,tp=loud(combined)
 combined*=amp(-16.86-il)
 peak=np.abs(combined).max(axis=1);combined*=uniform_filter1d(1/np.maximum(1,maximum_filter1d(peak,size=3751)/.73),1961)[:,None]
 print('overall',loud(combined),flush=True)
 for name,data in [('all',combined),('production',d),('score',music),('ambience',foley)]:sf.write(out/(name+'.wav'),data,48000,subtype='PCM_24')
 save(out/'mix.json',dict(edl=sha(out/'edit.json'),all=sha(out/'all.wav'),sources=batch,game=game,tracks=tracks,settings=settings,first_part=sha(prior/'dialogue.wav'),first_end=split))
