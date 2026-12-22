from timing7 import *
from adr7 import patch
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.signal import butter,sosfilt
from concurrent.futures import ThreadPoolExecutor
def options():return read(cut/'notes.json')if(cut/'notes.json').exists()else{}
def blend(a,b,n):return a+(b-a)*n
def cutlist():
 total=0;opts=options();edl=[];cues=[];stamps=[];chapters=[];marks=[];music=[(0,0)]
 for k in keys:
  cfg=opts.get(k,{});first,last=edges(k);j=keyn(k)
  assert 0<=first<last<=round(read(cut/(k+'.json'))['seconds']*24)
  led=read(cash(k));assert led['status']=='stored'and sha(file(k))==led['sha']
  if not chapters or chapters[-1]['id']!=j:
   chapters.append(dict(id=j,t=total/24,title=next(c['title'].replace('第2集 · ','')for c in book['chapters']if c['id']==j)))
  n=last-first;at=total/24;stop=(total+n)/24;sp=spans[k];fx=times(k);scene=spans7(k)
  edl.append(dict(key=k,source=led['path'],source_sha=led['sha'],frames=[first,last],start=total,filter=cfg.get('filter',''),note=cfg.get('note','')))
  offset=(total-first)/24
  for c in fx:
   if not c['text']:continue
   a=max(at,offset+c['a']-.06);v=min(stop+(81/24 if k=='ep1_s10_g1' else 0),max(a+.68,offset+c['b']+.142))
   assert a<v,(k,c)
   cues.append(dict(key=k,index=c['id'],speaker=c['who'],shot=c['shot'],text=c['text'],a=a,b=v))
  ref=[(sp['start'],at)];prior=0
  for j2,i in enumerate(scene):
   if j2==0:continue
   desired=next((u['a']-.11+offset for u in fx if u['shot']==i['shot']and u['text']),None)
   if desired is None:continue
   ref.append((i['t'],desired))
  ref.append((sp['end'],stop))
  anchor=np.array(ref)
  knots=read(cut/(k+'.json'))['edits']
  prev=total-8
  for j2,i in enumerate(scene):
   t=round(np.interp(i['t'],anchor[:,0],anchor[:,1])*24);ph=i['shot']
   if ph in cfg.get('skip',[]):continue
   candidates=[round((r[0]+offset)*24)for r in knots if abs((r[0]+offset)*24-t)<10]
   if candidates and j2>0:t=min(candidates,key=lambda x:abs(x-t))
   t=max(prev+8,min(t,total+n-8*(len(scene)-j2)))
   if j2==0:t=total
   if j2>0 and ph in cfg.get('nav',{}):t=total+cfg['nav'][ph]-first
   assert t>prev and t<total+n,(k,ph,t)
   if t>total:music.append((i['t'],t/24))
   prev=t
   msg=[v for v in cues if v['key']==k and v['shot']==ph]
   line='　'.join(v['text'] for v in msg)
   detail=cfg.get('detail',{}).get(ph,'　'.join(v['speaker']+'：'+v['text']for v in msg)or i['detail'])
   title=cfg.get('title',{}).get(ph,i['title'].split(' · ')[-1])
   marks.append(dict(shot=j+'_'+ph,t=t/24,title=j.upper()+' · '+ph+' · '+title,chapter=j,detail=detail,note=detail,flag='pending',subtitle=line,photoAt=msg[0]['a']+.52 if msg else t/24+.5))
  total+=n;music.append((sp['end'],stop))
 if keys[-1]=='ep1_s16_g2':
  k='ep1_s14_g1';led=read(cash(k))
  edl.append(dict(key=k,source=led['path'],source_sha=led['sha'],frames=[4,48],start=total,filter='fade=t=out:st=0.98:d=0.84',note='逍遥看向河口，接码头远景，余晖里收束。',tail=True))
  total+=44;music[-1]=(spans[keys[-1]]['end'],total/24)
 for x,y in zip(cues,cues[1:]):
  assert x['a']<y['a'],(x,y)
  x['b']=min(x['b'],y['a']-.016);assert x['b']>x['a'],x
 for x,y in zip(marks,marks[1:]+[{'t':total/24}]):
  x['end']=y['t'];d=x['end']-x['t'];x.update(badge='%.2f 秒'%d,photoAt=max(x['t']+d*.18,min(x['photoAt'],x['t']+d*.72)))
 save(cut/'edl.json',dict(edits=edl,cues=cues,items=marks,chapters=chapters,frames=total,curve=music))
 return read(cut/'edl.json')
def piece(row):
 k=row['key'];i,j=row['frames'];src=file(k)
 part=cut/(k+'_'+hashlib.sha256(json.dumps(row).encode()).hexdigest()[:10]+'.mp4')
 vf='fps=24,trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS,'%(i,j)+(row['filter']+','if row['filter']else'')+'setsar=1,format=yuv420p'
 if not part.exists() or not part.stat().st_size:ffcmd('-y','-i',src,'-an','-filter_threads',2,'-vf',vf,'-c:v','libx264','-crf',14,'-preset','veryfast','-g',24,'-threads',4,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale',24000,part)
 stream=probe(part)['streams'][0]
 assert int(stream['nb_frames'])==j-i and stream['width']==1280 and stream['height']==720
 return part
def video(o):
 with ThreadPoolExecutor(max_workers=3)as pool:parts=list(pool.map(piece,o['edits']))
 txt=cut/'cuts.txt';txt.write_text(''.join("file '"+p.name+"'\n"for p in parts),'utf8')
 ffcmd('-y','-f','concat','-safe','0','-i',txt,'-c:v','copy','-an',cut/'picture.mp4')
 assert int(probe(cut/'picture.mp4')['streams'][0]['nb_frames'])==o['frames']
 print('picture',o['frames']/24,flush=True)
def audio(o):
 n=o['frames']*2000;voice=np.zeros((n,2),np.float32);song=np.zeros_like(voice);opts=options();gains={}
 for row in o['edits']:
  k=row['key'];i,j=row['frames'];start=row['start']*2000;need=(j-i)*2000
  if k=='ep1_s10_g1':j=600;need=(j-i)*2000
  x=patch(k,sound(k))[i*2000:j*2000].copy() if not row.get('tail')else sound(k)[i*2000:j*2000].copy()
  if len(x)<need:x=np.pad(x,((0,need-len(x)),(0,0)))
  x=sosfilt(butter(2,61,btype='highpass',fs=48000,output='sos'),x,axis=0).astype('float32')
  gain=min(12,max(-10,-20.4-mix.level(x)))+opts.get(k,{}).get('gain',0)
  if row.get('tail'):gain=-4
  x*=mix.amp(gain)
  if row.get('tail'):mix.fades(x,.12,.79)
  else:mix.fades(x,.021,.033)
  gains[k+('_out'if row.get('tail')else'')]=gain
  if k=='ep1_s11_g1':x[:81*2000]*=np.linspace(.09,.5,81*2000)[:,None]
  voice[start:start+need]+=x
 curve=np.array(o['curve']);assert all(np.diff(curve[:,0])>0)and all(np.diff(curve[:,1])>0)
 def pos(t):return int(round(48000*np.interp(t,curve[:,0],curve[:,1])))
 tracks=[];old=read(b/'mix.json')['tracks']
 fades=[(.27,1.37),(1.7,2.3),(1.85,2),(1.15,1.18),(1.28,1.23),(1.63,1.37),(1.42,1.42),(1.43,1.77),(1.05,1.5),(1.1,1.77),(1.55,1.56),(1.34,1.56),(1.44,2.41)]
 for ix,r in enumerate(old):
  st=pos(r['begin']);stop=pos(r['end']);src=root/r['file'];assert sha(src)==r['sha']
  x=mix.decode(src);off=round(48000*r['source']);size=stop-st
  y=np.take(x,np.arange(off,off+size),axis=0,mode='wrap')
  mix.fades(y,*fades[ix]);y*=mix.amp(r['gain']-.45);song[st:stop]+=y
  tracks.append(dict(r,begin=st/48000,end=stop/48000))
 gain=np.ones(n,dtype=np.float32)
 for c in o['cues']:gain[round(c['a']*48000):round(c['b']*48000)]=0.
 song*=(1+.49*uniform_filter1d(gain,47501))[:,None]
 z=voice+song;il,tp=mix.loud(z);z*=mix.amp(-16.7-il)
 mx=np.abs(z).max(axis=1);z*=uniform_filter1d(1/np.maximum(1,maximum_filter1d(mx,size=3249)/.739),2067)[:,None];mix.fades(z,.035,.142)
 il,tp=mix.loud(z);print('mix',il,tp,flush=True)
 assert -18.4<il<-15 and tp<-.95
 save(cut/'sound.json',dict(tracks=tracks,gains=gains,il=il,tp=tp))
 sf.write(cut/'audio.wav',z,48000,subtype='PCM_24')
def subtitle(o):
 lines=[]
 for c in o['cues']:
  a,b=c['a'],c['b'];msg=c['text'];units=[s for s in re.findall(r'.+?(?:[，。！、？…]+|$)',msg)if s]
  groups=[]
  for v in units:
   if groups and len(groups[-1]+v)<=17:groups[-1]+=v
   else:groups.append(v)
  if len(groups)>1 and len(groups[-1])<5:groups[-2:]=[''.join(groups[-2:])]
  dur=b-a;ptr=a
  for ix,g in enumerate(groups):
   end=ptr+dur*len(g)/len(msg)if ix!=len(groups)-1 else b
   lines.append([ptr,end,g.rstrip('，。')]);ptr=end
 mix.write_caps(lines,cut/'sub.srt')
def render():
 o=cutlist();subtitle(o)
 with ThreadPoolExecutor(max_workers=2)as pool:
  f=pool.submit(video,o);audio(o);f.result()
 f=cut/'market.mp4'
 ffcmd('-y','-i',cut/'picture.mp4','-i',cut/'audio.wav','-i',cut/'sub.srt','-map','0:v','-map','1:a','-map','2:s','-c:v','copy','-c:a','aac','-b:a','256k','-c:s','mov_text','-metadata:s:s:0','language=zho','-disposition:s:0','default','-movflags','+faststart',f)
 st=probe(f)['streams'];assert st[0]['codec_name']=='h264'and int(st[0]['nb_frames'])==o['frames']and st[1]['codec_name']=='aac'and abs(float(st[1]['duration'])-o['frames']/24)<.05 and st[2]['codec_name']=='mov_text'
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(f),'-f','null','-'],check=True)
 il,tp=mix.loud(mix.decode(f));print('final',il,tp,flush=True);assert tp<-.75 and -18.5<il<-15
 save(cut/'decode.json',dict(sha=sha(f),timing=sha(cut/'edl.json'),frames=o['frames'],mix=sha(cut/'sound.json'),loud=il,peak=tp))
if __name__=='__main__':render()
