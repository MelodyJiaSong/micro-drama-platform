from mix9 import *
from picture9 import probe
q=read(rd/'edit.json');a=read(rd/'mix.json');v=read(rd/'picture.json');back=read(pg/'ep03_arc_v1/preview.json');v3=read(pg/'ep02_arc_v3/audio_preview.json')
def tc(t):
 s=round(t*1000)
 return '%02d:%02d:%02d,%03d'%(s//3600000,s//60000%60,s//1000%60,s%1000)
def caps(q):
 entries=[]
 for z in q['cues']:
  a=z['a'];b=z['b'];msg=z['text']
  if z['id']in [38,41,52,93]:msg='（回想）'+msg
  chunks=[]
  for x in re.findall(r'.+?(?:[，。！、？…]+|$)',msg):
   if chunks and len(chunks[-1]+x)<=17:chunks[-1]+=x
   else:chunks.append(x)
  if len(chunks)>1 and len(chunks[-1])<5:chunks[-2:]=[''.join(chunks[-2:])]
  cur=a
  for i,x in enumerate(chunks):
   end=cur+(b-a)*len(x)/len(msg)if i<len(chunks)-1 else b
   entries.append(str(len(entries)+1)+'\n'+tc(cur)+' --> '+tc(end)+'\n'+x.rstrip('，。')+'\n\n');cur=end
 (rd/'cinema.srt').write_text(''.join(entries),'utf8')
def main():
 assert sha(rd/'mix.wav')==a['sha']and sha(rd/'video.mp4')==v['sha']and v['edl']==a['edl']==sha(rd/'edit.json')
 assert sha(back['video'])==back['sha256']
 src=probe(back['video'])[0]
 assert src['width']==1280 and src['height']==720 and src['r_frame_rate']=='24/1'
 caps(q)
 length=q['frames']/24;ds=back['duration'];total=length+ds
 assert abs(v3['duration']-v3['chapters'][10]['t']-ds)<.00001
 board=read(rd/'boardrender.json');tm=read(rd/'tail.json');assert board['sha']==sha(rd/'newback.mp4') and tm['sha']==sha(rd/'tail.wav')
 assert board['list']==sha(rd/'boardlist.json') and read(rd/'boardlist.json')['input']==sha(pg/'ep02_arc_v3/audio_preview.json')
 txt=rd/'join.txt';txt.write_text("file 'video.mp4'\nduration %.9f\nfile 'newback.mp4'\nduration %.9f\n"%(length,ds),'utf8')
 ff('-f','concat','-safe',0,'-i',txt,'-map','0:v:0','-an','-c','copy','-video_track_timescale',24000,rd/'long.mp4')
 voice=sf.read(rd/'mix.wav',dtype='float32')[0];tail=sf.read(rd/'tail.wav',dtype='float32')[0]
 assert len(tail)==round(ds*48000)
 il,tp=loud(tail);target=min(-17.-il,-1.55-tp);tail*=amp(target);smooth(tail,.025,.1)
 # Leave water from the departing skiff under the first quiet frame of the waterfront stall.
 boat=have(14);x=dec(boat['path'],4.92,.92);put=min(len(x),len(tail))
 tail[:put]+=smooth(gain(filt(x[:put],96,6450),-42),.12,.61)
 sf.write(rd/'long.wav',np.vstack([voice,tail]),48000,subtype='PCM_24')
 rec=dict(version='v3',front=q['frames'],tail=board['sha'],tail_sound=tm['sha'],board=sha(pg/'ep02_arc_v3/audio_preview.json'),edl=sha(rd/'edit.json'),mix=sha(rd/'mix.json'),back_gain=target)
 for key,pic,aud,duration in [('market','video.mp4','mix.wav',length),('episode','long.mp4','long.wav',total)]:
  f=rd/(key+'.mp4')
  ff('-i',rd/pic,'-i',rd/aud,'-i',rd/'cinema.srt','-map','0:v:0','-map','1:a:0','-map','2:s:0','-c:v','copy','-c:a','aac','-b:a','256k','-c:s','mov_text','-disposition:s:0','default','-metadata:s:s:0','language=zho','-movflags','+faststart',f)
  st=probe(f);print(key,[(x['codec_name'],x['nb_frames'],x['duration'])for x in st],flush=True)
  assert int(st[0]['nb_frames'])==round(duration*24) and abs(float(st[0]['duration'])-duration)<.001 and abs(float(st[1]['duration'])-duration)<.02
  ff('-xerror','-i',f,'-map','0:v:0','-map','0:a:0','-f','null','-')
  il,tp=loud(dec(f));print(il,tp,flush=True);assert -18.8<il<-15 and tp<-.7
  rec[key]=dict(sha=sha(f),duration=duration,frames=round(duration*24),lufs=il,peak=tp)
 save(rd/'decode.json',rec)
if __name__=='__main__':main()
